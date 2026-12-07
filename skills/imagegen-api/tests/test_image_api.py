"""JSON-only client tests: no external provider requests or real credentials."""
import base64
import builtins
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import Mock, patch

import requests
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import image_api

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
KEY = 'local-test-credential'

def args_for(*flags):
    return image_api.parse_args(['--prompt', '只修改天空', *flags])

class ProtocolTests(unittest.TestCase):
    def test_generation_uses_json_generations_endpoint(self):
        args = args_for()
        payload = image_api.build_payload(args, args.prompt, 'png')
        url, body = image_api.build_request('https://relay.example/v1/', payload, args)
        self.assertEqual(url, 'https://relay.example/v1/images/generations')
        self.assertNotIn('image', body)
        self.assertNotIn('output_format', body)
        self.assertNotIn('response_format', body)
        self.assertEqual(args.max_retries, 0)

    def test_local_image_selects_json_edit_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            reference = Path(directory) / '图片.png'
            reference.write_bytes(PNG)
            args = args_for('--image', str(reference), '--model', 'god-default/gpt-image-2')
            url, body = image_api.build_request('https://relay.example/v1', {'model': args.model}, args)
        self.assertEqual(url, 'https://relay.example/v1/images/generations')
        self.assertEqual(body['model'], 'god-default/gpt-image-2')
        self.assertEqual(image_api.decode_image_data_uri(body['image'][0]), PNG)
        self.assertNotIn('images', body)

    def test_multiple_url_and_data_references(self):
        data_uri = 'data:image/png;base64,' + base64.b64encode(PNG).decode()
        args = args_for('--image', 'https://cdn.example/ref.png', '--image', data_uri)
        _, body = image_api.build_request('https://relay.example/v1', {}, args)
        self.assertEqual(body['image'], args.image)

    def test_explicit_json_flag_kept_for_compatibility(self):
        args = args_for('--edit-mode', 'generations-json', '--image', 'https://cdn.example/ref.png')
        image_api.validate_args(args)
        with self.assertRaisesRegex(ValueError, 'requires at least one'):
            image_api.validate_args(args_for('--edit-mode', 'generations-json'))

    def test_removed_options_are_rejected_before_network(self):
        for flags in [('--backend', 'system'), ('--backend', 'auto'), ('--backend', 'direct'),
                      ('--edit-mode', 'multipart'), ('--mask', 'mask.png'), ('--image-field', 'image'),
                      ('--fallback-edit-mode', 'generations-json'), ('--system-cli', 'file.py'), ('--max-retries', '1')]:
            with self.subTest(flags=flags), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                args_for(*flags)

    def test_invalid_references_rejected(self):
        for value in ('data:image/png;base64,!!', 'data:image/jpeg;base64,' + base64.b64encode(PNG).decode(),
                      'https://user:pass@cdn.example/image.png', 'https:///missing-host.png', 'missing.png'):
            with self.subTest(value=value[:40]), self.assertRaises(ValueError):
                image_api.reference_image_value(value)

    def test_invalid_local_image_bytes_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'not-image.png'
            path.write_bytes(b'not an image')
            with self.assertRaises(ValueError):
                image_api.reference_image_value(str(path))

    def test_dry_run_never_reads_input_or_credentials(self):
        args = args_for('--image', 'nonexistent.png', '--dry-run', '--base-url', 'https://relay.example/v1')
        with patch.object(image_api, 'parse_args', return_value=args), patch.object(image_api, 'resolve_api_key') as resolver, \
             patch.object(image_api, 'reference_image_value') as reader, contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(image_api.main(), 0)
        resolver.assert_not_called()
        reader.assert_not_called()
        report = json.loads(out.getvalue())
        self.assertEqual(report['content_type'], 'application/json')
        self.assertEqual(report['payload']['image'], ['<reference image 1>'])
        self.assertNotIn('backend', report)

    def test_optional_fields_and_output_names(self):
        args = args_for('--quality', '2k', '--response-format', 'url', '--out', 'result.jpg', '--n', '2')
        body = image_api.build_payload(args, args.prompt, image_api.infer_output_format(args))
        self.assertEqual(body['quality'], '2k')
        self.assertEqual(body['output_format'], 'jpeg')
        self.assertEqual(body['response_format'], 'url')
        self.assertEqual(image_api.output_paths(args, 'jpeg'), [Path('result-1.jpg'), Path('result-2.jpg')])

    def test_argument_bounds(self):
        for flags in [('--timeout', '-1'), ('--quality', ' '), ('--n', '0'), ('--n', '11'),
                      ('--output-compression', '5'), ('--output-format', 'jpeg', '--output-compression', '101')]:
            with self.subTest(flags=flags), self.assertRaises(ValueError):
                image_api.validate_args(args_for(*flags))
        with self.assertRaises(ValueError):
            image_api.validate_args(args_for(*(['--image', 'x.png'] * 17)))

    def test_base_url_rejects_credentials_query_fragment(self):
        for value in ('ftp://relay.example', 'https:///missing', 'https://user:pass@relay.example/v1',
                      'https://relay.example/v1?key=secret', 'https://relay.example/v1#fragment'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                image_api.clean_base_url(value)

class CredentialTests(unittest.TestCase):
    def test_resolver_precedence_same_for_both_transports(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'auth.json').write_text(json.dumps({'OPENAI_API_KEY':'file-key','PROVIDER_KEY':'provider-file-key'}), encoding='utf-8')
            provider = {'base_url':'https://config.example/v1','env_key':'PROVIDER_KEY'}
            for transport in ('requests','curl'):
                args = args_for('--transport',transport,'--codex-home',str(root))
                with patch.dict(os.environ, {'OPENAI_API_KEY':'env-key','OPENAI_IMAGE_API_KEY':'image-env',
                                             'OPENAI_IMAGE_BASE_URL':'https://image-env.example/v1',
                                             'OPENAI_BASE_URL':'https://env.example/v1'}, clear=True):
                    self.assertEqual(image_api.resolve_api_key(args,root,provider)[0],'env-key')
                    self.assertEqual(image_api.resolve_base_url(args,provider),'https://image-env.example/v1')
                with patch.dict(os.environ, {'PROVIDER_KEY':'provider-env-key'}, clear=True), patch.object(image_api.Path,'home',return_value=root):
                    self.assertEqual(image_api.resolve_api_key(args,root,provider)[0],'file-key')
                    self.assertEqual(image_api.resolve_base_url(args,provider),'https://config.example/v1')

    def test_explicit_key_env_fails_closed_and_does_not_fallback(self):
        args = args_for('--api-key-env','MY_IMAGE_KEY')
        with patch.dict(os.environ, {'OPENAI_API_KEY':'other-key'}, clear=True):
            with self.assertRaisesRegex(ValueError, 'missing or empty'):
                image_api.resolve_api_key(args,Path('unused'),{})
        with patch.dict(os.environ, {'MY_IMAGE_KEY':'explicit-key','OPENAI_API_KEY':'other-key'}, clear=True):
            self.assertEqual(image_api.resolve_api_key(args,Path('unused'),{})[0],'explicit-key')

    def test_explicit_auth_file_and_nested_auth(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            auth = root / 'chosen.json'
            auth.write_text(json.dumps({'auth':{'OPENAI_IMAGE_API_KEY':'explicit-file-key'}}),encoding='utf-8')
            (root / 'auth.json').write_text(json.dumps({'OPENAI_IMAGE_API_KEY':'default-file-key'}),encoding='utf-8')
            args = args_for('--auth-file',str(auth),'--codex-home',str(root))
            with patch.dict(os.environ,{},clear=True), patch.object(image_api.Path,'home',return_value=root):
                self.assertEqual(image_api.resolve_api_key(args,root,{})[0],'explicit-file-key')

    def test_provider_env_then_auth_field_and_missing_key(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'auth.json').write_text(json.dumps({'PROVIDER_KEY':'provider-file-key'}),encoding='utf-8')
            args = args_for('--codex-home',str(root))
            with patch.dict(os.environ,{'PROVIDER_KEY':'provider-env-key'},clear=True), patch.object(image_api.Path,'home',return_value=root):
                self.assertEqual(image_api.resolve_api_key(args,root,{'env_key':'PROVIDER_KEY'})[0],'provider-env-key')
            with patch.dict(os.environ,{},clear=True), patch.object(image_api.Path,'home',return_value=root):
                self.assertEqual(image_api.resolve_api_key(args,root,{'env_key':'PROVIDER_KEY'})[0],'provider-file-key')
                with self.assertRaisesRegex(ValueError,'No API key'):
                    image_api.resolve_api_key(args,root,{})

    def test_explicit_base_url_precedence(self):
        with patch.dict(os.environ,{'CHOSEN_URL':'https://chosen.example/v1','OPENAI_BASE_URL':'https://env.example/v1'},clear=True):
            self.assertEqual(image_api.resolve_base_url(args_for('--base-url-env','CHOSEN_URL'),{}),'https://chosen.example/v1')
            self.assertEqual(image_api.resolve_base_url(args_for('--base-url','https://explicit.example/v1','--base-url-env','CHOSEN_URL'),{}),'https://explicit.example/v1')
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(image_api.resolve_base_url(args_for(),{}),'https://api.openai.com/v1')

    def test_active_provider_toml_quoted_sections_and_comments(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'config.toml'
            path.write_text('model_provider = "custom" # comment\n[model_providers."custom"]\nbase_url = "https://relay.example/v1"\nenv_key = "MY_KEY"\n[other]\nbase_url = "https://wrong.example"\n',encoding='utf-8')
            self.assertEqual(image_api.read_active_provider(path),{'base_url':'https://relay.example/v1','env_key':'MY_KEY'})

    def test_key_control_characters_rejected(self):
        for transport in ('requests','curl'):
            with self.subTest(transport=transport), self.assertRaises(ValueError), patch.object(image_api,'send_request_requests') as sender:
                image_api.send_request('https://relay.example/v1',KEY+'\nInjected: header',{},args_for('--transport',transport))
            sender.assert_not_called()

class RequestSafetyTests(unittest.TestCase):
    @patch('requests.post')
    def test_python_request_is_json_and_never_calls_curl(self, post):
        response = Mock(status_code=200)
        response.json.return_value = {'data':[]}
        post.return_value = response
        with patch.object(image_api.subprocess,'run',side_effect=AssertionError('Python must not use curl')):
            image_api.send_request('https://relay.example/v1/images/generations',KEY,{'prompt':'x'},args_for())
        self.assertEqual(post.call_count,1)
        self.assertEqual(post.call_args.kwargs['json'],{'prompt':'x'})
        self.assertFalse(post.call_args.kwargs['allow_redirects'])
        self.assertNotIn('files',post.call_args.kwargs)

    @patch('requests.post')
    def test_http_errors_are_never_retried(self, post):
        for status in (301,400,401,403,404,405,415,429,500,502,503,504):
            response = Mock(status_code=status,content=b'{"error":{"message":"reject local-test-credential"}}')
            post.reset_mock()
            post.return_value = response
            with self.subTest(status=status), self.assertRaises(RuntimeError) as raised:
                image_api.send_request('https://relay.example/v1/images/generations',KEY,{},args_for())
            self.assertEqual(post.call_count,1)
            self.assertNotIn(KEY,str(raised.exception))

    @patch('requests.post')
    def test_timeout_disconnect_are_never_retried(self, post):
        for error in (requests.Timeout,requests.ConnectionError,requests.exceptions.ChunkedEncodingError):
            post.reset_mock()
            post.side_effect = error(KEY)
            with self.subTest(error=error), self.assertRaises(RuntimeError) as raised:
                image_api.send_request('https://relay.example/v1/images/generations',KEY,{},args_for())
            self.assertEqual(post.call_count,1)
            self.assertNotIn(KEY,str(raised.exception))

    @patch('requests.post')
    def test_http_200_application_error_is_failure(self, post):
        response = Mock(status_code=200)
        response.json.return_value = {'error':{'message':'Unsupported content type: application/json '+KEY}}
        post.return_value = response
        with self.assertRaisesRegex(RuntimeError,'Unsupported content type') as raised:
            image_api.send_request('https://relay.example/v1/images/generations',KEY,{},args_for())
        self.assertEqual(post.call_count,1)
        self.assertNotIn(KEY,str(raised.exception))

    @patch('requests.post')
    def test_malformed_success_is_not_retried(self, post):
        response = Mock(status_code=200)
        response.json.side_effect = ValueError('not-json')
        post.return_value = response
        with self.assertRaisesRegex(RuntimeError,'JSON response'):
            image_api.send_request('https://relay.example/v1/images/generations',KEY,{},args_for())
        self.assertEqual(post.call_count,1)

    def test_redacts_nested_errors_before_truncation(self):
        result = {'error':{'message':'reject '+KEY,'code':{'nested':KEY},'param':{'nested':KEY}}}
        with self.assertRaises(RuntimeError) as raised:
            image_api.validate_provider_response(result,KEY)
        self.assertNotIn(KEY,str(raised.exception))
        error = image_api.provider_failure(('x'*1199+KEY).encode(),KEY,400)
        self.assertNotIn(KEY[:8],str(error))

    def test_curl_key_stdin_only_body_removed_and_no_retry(self):
        body_path = []
        def fake_run(command, **kwargs):
            self.assertNotIn(KEY,' '.join(command))
            self.assertEqual(command[1],'--disable')
            self.assertNotIn('--retry',command)
            self.assertNotIn('--location',command)
            self.assertIn(KEY,kwargs['input'].decode())
            body = Path(command[command.index('--data-binary')+1][1:])
            body_path.append(body)
            self.assertNotIn(KEY,body.read_text(encoding='utf-8'))
            return subprocess.CompletedProcess(command,0,b'{"data":[]}\n__IMAGE_API_STATUS__200',b'')
        real_import = builtins.__import__
        def blocked_import(name,*args,**kwargs):
            if name == 'requests':
                raise AssertionError('curl must not import requests')
            return real_import(name,*args,**kwargs)
        with patch.object(image_api.subprocess,'run',side_effect=fake_run) as run, patch('builtins.__import__',side_effect=blocked_import):
            self.assertEqual(image_api.send_request('https://relay.example/v1/images/generations',KEY,{'prompt':'x'},args_for('--transport','curl')),{'data':[]})
        self.assertEqual(run.call_count,1)
        self.assertFalse(body_path[0].exists())

    def test_curl_failure_never_retries(self):
        for outcome in (subprocess.TimeoutExpired(['curl'],1),
                        subprocess.CompletedProcess(['curl'],7,b'',('failure '+KEY).encode()),
                        subprocess.CompletedProcess(['curl'],0,b'{"error":{"message":"quota"}}\n__IMAGE_API_STATUS__429',b'')):
            kwargs = {'side_effect':outcome} if isinstance(outcome,Exception) else {'return_value':outcome}
            with self.subTest(outcome=type(outcome).__name__), patch.object(image_api.subprocess,'run',**kwargs) as run:
                with self.assertRaises(RuntimeError) as raised:
                    image_api.send_request('https://relay.example/v1/images/generations',KEY,{},args_for('--transport','curl'))
                self.assertEqual(run.call_count,1)
                self.assertNotIn(KEY,str(raised.exception))

class SavingTests(unittest.TestCase):
    def test_base64_and_data_uri_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            for field in ('b64_json','url'):
                encoded = base64.b64encode(PNG).decode()
                value = encoded if field == 'b64_json' else 'data:image/png;base64,'+encoded
                output = Path(directory)/(field+'.png')
                image_api.save_response({'data':[{field:value}]},[output],False,5)
                self.assertEqual(output.read_bytes(),PNG)

    def test_missing_or_invalid_images_are_not_success(self):
        for result in ({'id':'response','status':'completed'},{'data':[]},{'data':[{}]},
                       {'data':[{'b64_json':'invalid!'}]},{'data':[{'b64_json':base64.b64encode(b'not image').decode()}]}):
            with self.subTest(result=result), tempfile.TemporaryDirectory() as directory:
                output = Path(directory)/'result.png'
                with self.assertRaises((RuntimeError,ValueError)):
                    image_api.save_response(result,[output],False,5)
                self.assertFalse(output.exists())

    def test_existing_output_preflight_before_credentials_or_request(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/'keep.png'
            output.write_bytes(PNG)
            args = args_for('--out',str(output))
            with patch.object(image_api,'parse_args',return_value=args), patch.object(image_api,'resolve_api_key') as resolver, \
                 patch.object(image_api,'send_request') as sender, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(image_api.main(),1)
            resolver.assert_not_called()
            sender.assert_not_called()
            self.assertEqual(output.read_bytes(),PNG)

    def test_invalid_input_preflight_before_credentials_or_request(self):
        args = args_for('--image','nonexistent.png')
        with patch.object(image_api,'parse_args',return_value=args), patch.object(image_api,'resolve_api_key') as resolver, \
             patch.object(image_api,'send_request') as sender, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(image_api.main(),1)
        resolver.assert_not_called()
        sender.assert_not_called()

    def test_save_failure_does_not_repeat_api_request(self):
        with tempfile.TemporaryDirectory() as directory:
            args = args_for('--out',str(Path(directory)/'result.png'))
            with patch.object(image_api,'parse_args',return_value=args), patch.object(image_api,'resolve_api_key',return_value=(KEY,'test')), \
                 patch.object(image_api,'send_request',return_value={'data':[]}) as send, \
                 patch.object(image_api,'save_response',side_effect=OSError('disk error')), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(image_api.main(),1)
            self.assertEqual(send.call_count,1)

class LoopbackTests(unittest.TestCase):
    """Actual requests and curl traffic; only a local HTTP fixture."""
    @classmethod
    def setUpClass(cls):
        cls.records=[]
        owner=cls
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):
                pass
            def do_POST(self):
                body=self.rfile.read(int(self.headers['Content-Length']))
                owner.records.append(('POST',self.path,dict(self.headers),body))
                reply=json.dumps(owner.reply).encode()
                self.send_response(owner.status)
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(reply)))
                if owner.status == 307:
                    self.send_header('Location',owner.base+'/redirect-target')
                self.end_headers()
                self.wfile.write(reply)
            def do_GET(self):
                owner.records.append(('GET',self.path,dict(self.headers),b''))
                self.send_response(200)
                self.send_header('Content-Length',str(len(PNG)))
                self.end_headers()
                self.wfile.write(PNG)
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.base='http://127.0.0.1:%d/v1'%cls.server.server_port
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
    def setUp(self):
        self.records.clear()
        self.__class__.reply={'data':[{'b64_json':base64.b64encode(PNG).decode()}]}
        self.__class__.status=200
    def transports(self):
        self.assertIsNotNone(shutil.which('curl.exe' if os.name=='nt' else 'curl'),'curl required for complete verification')
        return ('requests','curl')
    def test_generation_and_edit_payload_equivalent_on_both_transports(self):
        with tempfile.TemporaryDirectory() as directory:
            reference=Path(directory)/'reference.png'
            reference.write_bytes(PNG)
            for edit in (False,True):
                bodies=[]
                for transport in self.transports():
                    flags=['--transport',transport,'--model','god-default/gpt-image-2']
                    if edit:
                        flags+=['--image',str(reference)]
                    args=args_for(*flags)
                    url,body=image_api.build_request(self.base,image_api.build_payload(args,args.prompt,'png'),args)
                    result=image_api.send_request(url,KEY,body,args)
                    output=Path(directory)/(transport+str(edit)+'.png')
                    image_api.save_response(result,[output],False,5,transport)
                    self.assertEqual(output.read_bytes(),PNG)
                    _,path,headers,sent=self.records[-1]
                    self.assertEqual(path,'/v1/images/generations')
                    self.assertEqual(headers['Content-Type'],'application/json')
                    self.assertEqual(headers['Authorization'],'Bearer '+KEY)
                    bodies.append(json.loads(sent))
                self.assertEqual(bodies[0],bodies[1])
                self.assertEqual('image' in bodies[0],edit)
    def test_http_200_error_is_failure_once_on_both_transports(self):
        self.__class__.reply={'error':{'message':'Unsupported content type: application/json '+KEY}}
        for transport in self.transports():
            before=len(self.records)
            with self.subTest(transport=transport), self.assertRaisesRegex(RuntimeError,'Unsupported content type') as raised:
                image_api.send_request(self.base+'/images/generations',KEY,{},args_for('--transport',transport))
            self.assertEqual(len(self.records)-before,1)
            self.assertNotIn(KEY,str(raised.exception))
    def test_http_errors_and_redirects_never_repeat_on_both_transports(self):
        for status in (307,401,403,429,500,502):
            self.__class__.status=status
            self.__class__.reply={'error':{'message':'reject'}}
            for transport in self.transports():
                before=len(self.records)
                with self.subTest(status=status,transport=transport), self.assertRaises(RuntimeError):
                    image_api.send_request(self.base+'/images/generations',KEY,{},args_for('--transport',transport))
                self.assertEqual(len(self.records)-before,1)
    def test_output_url_download_has_no_bearer_credential(self):
        with tempfile.TemporaryDirectory() as directory:
            for transport in self.transports():
                output=Path(directory)/(transport+'.png')
                image_api.save_response({'data':[{'url':self.base+'/download.png'}]},[output],False,5,transport)
                self.assertEqual(output.read_bytes(),PNG)
                self.assertEqual(self.records[-1][0],'GET')
                self.assertNotIn('Authorization',self.records[-1][2])

if __name__=='__main__':
    unittest.main()