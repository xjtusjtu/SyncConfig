#!/usr/bin/env python
"""Image API client with shared configuration and requests/curl transports."""
from __future__ import print_function

import argparse
import base64
import json
import os
import re
import subprocess
import tempfile
import urllib.parse
import sys
from pathlib import Path


DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-image-2"
DEFAULT_OUT = "outputs/image.png"
ENV_KEY_NAMES = ("OPENAI_API_KEY", "OPENAI_IMAGE_API_KEY")
ENV_BASE_URL_NAMES = ("OPENAI_IMAGE_BASE_URL", "OPENAI_BASE_URL")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Generate or edit images through an OpenAI-compatible Image API provider.")
    parser.add_argument("--prompt", help="Image prompt; required unless --list-models is used.")
    parser.add_argument("--prompt-file", help="UTF-8 file containing the prompt.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Model ID (default: gpt-image-2).")
    parser.add_argument("--transport", choices=("requests", "curl"), default="requests",
                        help="HTTP transport: Python requests (default) or system curl/curl.exe.")
    parser.add_argument("--max-retries", type=int, choices=(0,), default=0,
                        help="Compatibility option; only 0 is supported. No retries or fallback.")
    parser.add_argument("--out", default=DEFAULT_OUT, help="Output image path.")
    parser.add_argument("--size", default="auto", help="Requested size, such as auto or 1024x1024.")
    parser.add_argument("--quality", default="medium", help="Provider quality value, e.g. medium, high, or 2k.")
    parser.add_argument("--n", type=int, default=1, help="Number of variations, 1-10.")
    parser.add_argument("--image", action="append", default=[], help="Reference image: local path/HTTP URL/data URI; repeatable. Uses JSON image[] on /images/generations.")
    parser.add_argument("--edit-mode", choices=("generations-json",),
                        help="Optional compatibility flag; --image already selects relay JSON editing.")
    parser.add_argument("--response-format", choices=("url", "b64_json"), help="Send only if required by the selected provider.")
    parser.add_argument("--background", choices=("auto", "opaque"), help="Output background mode; transparent is not supported here.")
    parser.add_argument("--output-format", choices=("png", "jpeg", "webp"), help="Output format; inferred from --out when omitted.")
    parser.add_argument("--output-compression", type=int, help="0-100 for JPEG or WebP.")
    parser.add_argument("--timeout", type=int, default=600, help="Request timeout in seconds; 0 disables the client timeout.")
    parser.add_argument("--base-url", help="Explicit API base URL; overrides environment and local provider settings.")
    parser.add_argument("--base-url-env", help="Environment variable containing an explicit API base URL.")
    parser.add_argument("--api-key-env", help="Check this environment variable before the standard key chain.")
    parser.add_argument("--auth-file", help="Check this auth.json before the default search paths.")
    parser.add_argument("--codex-home", help="Codex root containing config.toml and auth.json.")
    parser.add_argument("--dry-run", action="store_true", help="Print the planned endpoint and payload; no key lookup or network call.")
    parser.add_argument("--list-models", action="store_true", help="Print image model candidates from image-model-catalog.json.")
    parser.add_argument("--force", action="store_true", help="Allow overwriting existing output files.")
    return parser.parse_args(argv)


def read_prompt(args):
    if bool(args.prompt) == bool(args.prompt_file):
        raise ValueError("Provide exactly one of --prompt or --prompt-file.")
    if args.prompt_file:
        prompt = Path(args.prompt_file).expanduser().read_text(encoding="utf-8-sig").strip()
    else:
        prompt = args.prompt.strip()
    if not prompt:
        raise ValueError("Prompt must not be empty.")
    return prompt


def codex_root(args):
    raw = args.codex_home or os.environ.get("CODEX_HOME")
    return Path(raw).expanduser() if raw else Path.home() / ".codex"


def strip_toml_comment(line):
    quote = None
    escaped = False
    for index, char in enumerate(line):
        if escaped:
            escaped = False
            continue
        if char == "\\" and quote == '"':
            escaped = True
            continue
        if quote:
            if char == quote:
                quote = None
            continue
        if char in ('"', "'"):
            quote = char
        elif char == "#":
            return line[:index]
    return line


def toml_scalar(raw):
    value = raw.strip()
    if not value:
        return None
    if value.startswith('"'):
        try:
            return json.loads(value)
        except Exception:
            return None
    if value.startswith("'") and value.endswith("'") and len(value) >= 2:
        return value[1:-1]
    if value.lower() in ("true", "false"):
        return value.lower() == "true"
    return value


def read_active_provider(config_path):
    """Read only model_provider, model_providers.<name>.env_key/base_url; no TOML dependency."""
    if not config_path.is_file():
        return {}
    try:
        lines = config_path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return {}

    active_name = None
    for line in lines:
        clean = strip_toml_comment(line).strip()
        if clean.startswith("["):
            break
        match = re.match(r"^model_provider\s*=\s*(.+?)\s*$", clean)
        if match:
            candidate = toml_scalar(match.group(1))
            if isinstance(candidate, str):
                active_name = candidate
            break
    if not active_name:
        return {}

    possible_sections = {
        "[model_providers." + active_name + "]",
        '[model_providers."' + active_name + '"]',
        "[model_providers.'" + active_name + "']",
    }
    in_provider = False
    provider = {}
    for line in lines:
        clean = strip_toml_comment(line).strip()
        if clean.startswith("[") and clean.endswith("]"):
            if in_provider:
                break
            in_provider = clean in possible_sections
            continue
        if not in_provider or "=" not in clean:
            continue
        key, value = clean.split("=", 1)
        key = key.strip()
        if key in ("env_key", "base_url"):
            parsed = toml_scalar(value)
            if isinstance(parsed, str) and parsed.strip():
                provider[key] = parsed.strip()
    return provider


def auth_paths(args, root):
    candidates = []
    explicit = args.auth_file or os.environ.get("OPENAI_AUTH_FILE")
    if explicit:
        candidates.append(Path(explicit).expanduser())
    candidates.append(root / "auth.json")
    candidates.append(Path.home() / ".codex" / "auth.json")
    unique = []
    seen = set()
    for item in candidates:
        marker = os.path.normcase(os.path.abspath(str(item)))
        if marker not in seen:
            seen.add(marker)
            unique.append(item)
    return unique


def read_auth_files(paths):
    data = {}
    readable = []
    for path in paths:
        try:
            if not path.is_file():
                continue
            parsed = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(parsed, dict):
                for source in (parsed, parsed.get("auth")):
                    if isinstance(source, dict):
                        for key, value in source.items():
                            if key not in data:
                                data[key] = value
                readable.append(str(path))
        except (OSError, ValueError, UnicodeError):
            continue
    return data, readable


def api_key_from_value(value):
    return value.strip() if isinstance(value, str) and value.strip() else None


def resolve_api_key(args, root, provider):
    if args.api_key_env:
        value = api_key_from_value(os.environ.get(args.api_key_env))
        if value:
            return value, "environment variable " + args.api_key_env
        raise ValueError("Requested API-key environment variable is missing or empty: " + args.api_key_env)

    # Both Codex and Claude Code use: environment -> auth.json -> local provider.
    for name in ENV_KEY_NAMES:
        value = api_key_from_value(os.environ.get(name))
        if value:
            return value, "environment variable " + name

    auth, readable = read_auth_files(auth_paths(args, root))
    for name in ENV_KEY_NAMES:
        value = api_key_from_value(auth.get(name))
        if value:
            return value, "auth.json field " + name

    provider_env_key = provider.get("env_key")
    if isinstance(provider_env_key, str):
        value = api_key_from_value(os.environ.get(provider_env_key))
        if value:
            return value, "active provider env_key"
        value = api_key_from_value(auth.get(provider_env_key))
        if value:
            return value, "active provider auth.json field " + provider_env_key
    value = api_key_from_value(provider.get("experimental_bearer_token"))
    if value:
        return value, "active provider experimental_bearer_token"

    locations = ", ".join(readable) if readable else "no readable auth.json found"
    raise ValueError("No API key found in environment, " + locations + ", or active provider configuration.")


def clean_base_url(value):
    base = value.strip().rstrip("/")
    parsed = urllib.parse.urlparse(base)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("API base URL must be an HTTP(S) URL with a host.")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("API base URL cannot contain credentials, query parameters, or a fragment.")
    if any(character in base for character in ("\r", "\n", "\x00")):
        raise ValueError("API base URL contains unsafe characters.")
    return base


def resolve_base_url(args, provider):
    if args.base_url:
        return clean_base_url(args.base_url)
    if args.base_url_env:
        value = os.environ.get(args.base_url_env, "").strip()
        if not value:
            raise ValueError("Requested base-URL environment variable is missing or empty: " + args.base_url_env)
        return clean_base_url(value)
    for name in ENV_BASE_URL_NAMES:
        value = os.environ.get(name, "").strip()
        if value:
            return clean_base_url(value)
    local_url = provider.get("base_url")
    if isinstance(local_url, str) and local_url.strip():
        return clean_base_url(local_url)
    return DEFAULT_BASE_URL


def read_catalog():
    path = Path(__file__).resolve().parent.parent / "image-model-catalog.json"
    return json.loads(path.read_text(encoding="utf-8-sig"))


def infer_output_format(args):
    if args.output_format:
        return args.output_format
    suffix = Path(args.out).suffix.lower()
    return {".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}.get(suffix, "png")


def validate_args(args):
    if args.list_models:
        return
    if args.timeout < 0:
        raise ValueError("--timeout must be zero or greater.")
    if not args.quality.strip():
        raise ValueError("--quality must not be empty.")
    if args.edit_mode and not args.image:
        raise ValueError("--edit-mode generations-json requires at least one --image.")
    if args.n < 1 or args.n > 10:
        raise ValueError("--n must be between 1 and 10.")
    if args.max_retries != 0:
        raise ValueError("Retries are disabled; --max-retries must be 0.")
    if len(args.image) > 16:
        raise ValueError("At most 16 --image inputs are supported.")
    if args.output_compression is not None:
        if infer_output_format(args) not in ("jpeg", "webp"):
            raise ValueError("--output-compression requires --output-format jpeg or webp.")
        if args.output_compression < 0 or args.output_compression > 100:
            raise ValueError("--output-compression must be between 0 and 100.")


def build_payload(args, prompt, output_format):
    payload = {
        "model": args.model,
        "prompt": prompt,
        "n": args.n,
        "size": args.size,
        "quality": args.quality,
    }
    # PNG is the API default. Avoid optional GPT-specific fields unless requested.
    if args.output_format or Path(args.out).suffix.lower() in (".jpg", ".jpeg", ".webp"):
        payload["output_format"] = output_format
    if args.response_format:
        payload["response_format"] = args.response_format
    if args.background:
        payload["background"] = args.background
    if args.output_compression is not None:
        payload["output_compression"] = args.output_compression
    return payload


def image_mime(data):
    """Recognize the supported image containers from bytes, not a filename."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("Image bytes are not PNG, JPEG, or WebP.")


def decode_image_data_uri(value):
    match = re.fullmatch(r"data:(image/(?:png|jpeg|webp));base64,(.+)", value, flags=re.DOTALL)
    if not match:
        raise ValueError("Expected a base64 PNG, JPEG, or WebP data URI.")
    try:
        data = base64.b64decode(match.group(2), validate=True)
    except ValueError:
        raise ValueError("Invalid image data URI base64.")
    if image_mime(data) != match.group(1):
        raise ValueError("Image data URI media type does not match its bytes.")
    return data


def reference_image_value(raw):
    """Pass relay URL references unchanged, or encode validated local image bytes."""
    if raw.startswith(("http://", "https://")):
        parsed = urllib.parse.urlparse(raw)
        if not parsed.netloc or parsed.username or parsed.password or any(c in raw for c in ("\r", "\n", "\x00")):
            raise ValueError("Reference image URL must have a host and no embedded credentials or unsafe characters.")
        return raw
    if raw.startswith("data:"):
        decode_image_data_uri(raw)
        return raw
    path = Path(raw).expanduser()
    if not path.is_file():
        raise ValueError("Input file does not exist: " + str(path))
    data = path.read_bytes()
    return "data:" + image_mime(data) + ";base64," + base64.b64encode(data).decode("ascii")


def build_request(base_url, payload, args, dry_run=False):
    """Generation and relay reference editing share one JSON endpoint."""
    body = dict(payload)
    if args.image:
        body["image"] = (["<reference image %d>" % (i + 1) for i in range(len(args.image))]
                         if dry_run else [reference_image_value(raw) for raw in args.image])
    return base_url.rstrip("/") + "/images/generations", body


def provider_error_message(body):
    try:
        parsed = json.loads(body.decode("utf-8", errors="replace"))
        error = parsed.get("error", parsed)
        if isinstance(error, dict):
            message = error.get("message") or error.get("detail") or error.get("title") or json.dumps(error, ensure_ascii=False)
            code = error.get("code")
            if code:
                return "%s (%s)" % (message, code)
            return str(message)
    except Exception:
        pass
    text = body.decode("utf-8", errors="replace").strip()
    return text if text else "empty error response"


def redact_secret(text, secret):
    """Remove the resolved credential if a provider unexpectedly echoes it."""
    if secret:
        text = text.replace(secret, "[REDACTED]")
    text = re.sub(r"Bearer\s+[^\s,;\"']+", "Bearer [REDACTED]", text, flags=re.IGNORECASE)
    return re.sub(r"\bsk-[A-Za-z0-9_-]+", "[REDACTED]", text)


def provider_failure(body, api_key=None, status=None):
    """HTTP 200 may contain a provider error; redact before truncating the message."""
    message = redact_secret(provider_error_message(body), api_key)[:1200]
    prefix = "Provider returned HTTP %s: " % status if status is not None else "Provider returned an error JSON: "
    return RuntimeError(prefix + message)


def validate_provider_response(result, api_key=None):
    """Surface application errors even when a relay wraps them in HTTP 200."""
    if not isinstance(result, dict):
        raise RuntimeError("Provider returned an unexpected JSON value.")
    if result.get("error") is not None:
        raise provider_failure(json.dumps(result, ensure_ascii=False).encode("utf-8"), api_key)
    return result


def curl_request(command, config, timeout, api_key=None):
    try:
        result = subprocess.run(command + ["--write-out", "\n__IMAGE_API_STATUS__%{http_code}"],
                                input=config.encode("utf-8"), stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("Image API curl request failed: %s" % error)
    if result.returncode:
        detail = redact_secret(result.stderr.decode("utf-8", errors="replace"), api_key)[:500].strip()
        raise RuntimeError("Image API curl failed (exit %d): %s" % (result.returncode, detail))
    marker = b"\n__IMAGE_API_STATUS__"
    if marker not in result.stdout:
        raise RuntimeError("Image API curl response missing HTTP status.")
    body, status = result.stdout.rsplit(marker, 1)
    try:
        status_code = int(status)
    except ValueError:
        raise RuntimeError("Image API curl returned an invalid HTTP status.")
    if not 200 <= status_code < 300:
        raise provider_failure(body, api_key, status_code)
    try:
        return json.loads(body.decode("utf-8"))
    except (UnicodeError, ValueError) as error:
        raise RuntimeError("Could not parse Image API response: %s" % error)


def send_request_curl(url, api_key, payload, args):
    # The key goes to config stdin, never command arguments or the temporary body.
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = ["Authorization: Bearer " + api_key, "Content-Type: application/json",
               "Accept: application/json", "User-Agent;"]
    config = "".join("header = " + json.dumps(header) + "\n" for header in headers)
    timeout = args.timeout if args.timeout > 0 else None
    with tempfile.NamedTemporaryFile(prefix="imagegen-api-body-", suffix=".bin", delete=False) as handle:
        body_file = handle.name
        handle.write(body)
    try:
        # --disable must be the first option: ignore user curlrc retries/redirects.
        command = ["curl.exe" if os.name == "nt" else "curl", "--disable", "--silent", "--show-error",
                   "--config", "-", "--connect-timeout", "15", "--max-time", str(args.timeout),
                   "--proto", "=http,https", "--request", "POST", url, "--data-binary", "@" + body_file]
        result = curl_request(command, config, timeout, api_key)
        return validate_provider_response(result, api_key)
    finally:
        os.unlink(body_file)


def send_request_requests(url, api_key, payload, args):
    """One pure-Python JSON request; no redirects, retry, subprocess, or fallback."""
    try:
        import requests
    except ImportError:
        raise RuntimeError("The requests transport requires the 'requests' package; install it in this Python environment or use --transport curl.")
    headers = {"Authorization": "Bearer " + api_key, "Accept": "application/json"}
    timeout = args.timeout if args.timeout > 0 else None
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout, allow_redirects=False)
        if not 200 <= response.status_code < 300:
            raise provider_failure(response.content, api_key, response.status_code)
        try:
            result = response.json()
        except ValueError:
            raise RuntimeError("Could not parse Image API JSON response.")
        return validate_provider_response(result, api_key)
    except requests.RequestException as error:
        # The provider may already have generated/billed the image. Never resend.
        raise RuntimeError("Image API request failed (%s); no retry or fallback." % type(error).__name__)


def send_request(url, api_key, payload, args):
    """Dispatch once using the shared resolved credentials and JSON request."""
    if not isinstance(api_key, str) or not api_key or any(c in api_key for c in ("\r", "\n", "\x00")):
        raise ValueError("API key is empty or contains unsafe characters.")
    if args.transport == "curl":
        return send_request_curl(url, api_key, payload, args)
    return send_request_requests(url, api_key, payload, args)


def fetch_image_url(url, timeout, transport="requests"):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.username or parsed.password:
        raise RuntimeError("Provider returned an invalid image URL.")
    if transport == "requests":
        try:
            import requests
        except ImportError:
            raise RuntimeError("The requests transport requires the 'requests' package to download provider image URLs.")
        try:
            response = requests.get(url, timeout=timeout if timeout else None)
            response.raise_for_status()
            return response.content
        except requests.RequestException as error:
            raise RuntimeError("Image download failed (%s)." % type(error).__name__)
    command = ["curl.exe" if os.name == "nt" else "curl", "--disable", "--silent", "--show-error",
               "--location", "--fail", "--proto", "=http,https", "--proto-redir", "=http,https",
               "--max-time", str(timeout if timeout else 0), url]
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=timeout if timeout else None, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("Image download failed (%s)." % type(error).__name__)
    if result.returncode:
        raise RuntimeError("Image download failed (curl exit %d)." % result.returncode)
    return result.stdout


def output_paths(args, output_format):
    base = Path(args.out).expanduser()
    if not base.suffix:
        base = base.with_suffix({"png": ".png", "jpeg": ".jpg", "webp": ".webp"}[output_format])
    if args.n == 1:
        return [base]
    return [base.with_name(base.stem + "-" + str(index + 1) + base.suffix) for index in range(args.n)]


def save_response(response, paths, force, timeout, transport="requests"):
    validate_provider_response(response)
    items = response.get("data") if isinstance(response, dict) else None
    if not isinstance(items, list):
        fields = ", ".join(sorted(str(key) for key in response.keys())) if isinstance(response, dict) else "non-object JSON"
        raise RuntimeError("Provider response has no data[] image list (top-level fields: %s)." % fields)
    if len(items) < len(paths):
        raise RuntimeError("Provider returned %d image data entr%s; expected %d." % (
            len(items), "y" if len(items) == 1 else "ies", len(paths)))
    for path in paths:
        if path.exists() and not force:
            raise RuntimeError("Refusing to overwrite existing file: " + str(path))
    decoded = []
    for item in items[:len(paths)]:
        encoded = item.get("b64_json") if isinstance(item, dict) else None
        url = item.get("url") if isinstance(item, dict) else None
        if isinstance(encoded, str) and encoded:
            try:
                data = base64.b64decode(encoded, validate=True)
            except Exception as error:
                raise RuntimeError("Provider returned invalid image base64: %s" % error)
        elif isinstance(url, str) and url:
            data = decode_image_data_uri(url) if url.startswith("data:") else fetch_image_url(url, timeout, transport)
        else:
            raise RuntimeError("Provider response lacks data[].b64_json or data[].url.")
        image_mime(data)
        decoded.append(data)
    for path, data in zip(paths, decoded):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return paths


def main():
    args = parse_args()
    try:
        validate_args(args)
        if args.list_models:
            catalog = read_catalog()
            for model in catalog.get("models", []):
                if isinstance(model, dict) and model.get("id"):
                    suffix = " (default)" if model.get("id") == catalog.get("default_model") else ""
                    print(str(model["id"]) + suffix)
            return 0
        prompt = read_prompt(args)
        root = codex_root(args)
        provider = read_active_provider(root / "config.toml")
        base_url = resolve_base_url(args, provider)
        output_format = infer_output_format(args)
        payload = build_payload(args, prompt, output_format)
        url, preview = build_request(base_url, payload, args, dry_run=True)
        paths = output_paths(args, output_format)
        if args.dry_run:
            print(json.dumps({"url": url, "mode": "edit" if args.image else "generate",
                              "payload": preview, "transport": args.transport,
                              "edit_mode": "generations-json" if args.image else None,
                              "content_type": "application/json", "outputs": [str(p) for p in paths]},
                             ensure_ascii=False, indent=2))
            return 0
        for path in paths:
            if path.exists() and not args.force:
                raise RuntimeError("Refusing to overwrite existing file: " + str(path))
        # Validate/read all references before resolving credentials or making a request.
        url, payload = build_request(base_url, payload, args)
        api_key, key_source = resolve_api_key(args, root, provider)
        response = send_request(url, api_key, payload, args)
        saved = save_response(response, paths, args.force, args.timeout, args.transport)
        for path in saved:
            print("Saved image: " + str(path))
        print("Transport: " + args.transport)
        print("Credential source: " + key_source)
        return 0
    except (ValueError, OSError, RuntimeError, KeyError) as error:
        print("imagegen-api: " + redact_secret(str(error), locals().get("api_key")), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
