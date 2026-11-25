#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PDF → Markdown（MinerU 云端解析）。

用 MinerU 标准解析 API（v4）把 PDF 转成 Markdown：
申请上传地址 → PUT 上传 → 轮询任务 → 下载结果 zip → 取出 Markdown。

鉴权：读取环境变量 MINERU_API_KEY（也接受 .env 中的 MinerU_API_KEY /
MINERU_TOKEN），或用 --token / --token-file 显式指定。
只依赖标准库，无需 requests。

用法：
    python mineru_convert.py input.pdf --out output.md
    python mineru_convert.py https://example.com/a.pdf --out output.md
"""

from __future__ import print_function

import argparse
import http.client
import io
import json
import os
import re
import socket
import ssl
import sys
import time
import zipfile
from urllib import error as urlerror
from urllib import request as urlrequest
from urllib.parse import urlsplit


BASE_URL = "https://mineru.net/api/v4"
DEFAULT_MODEL = "vlm"
MODEL_VERSIONS = ("pipeline", "vlm", "MinerU-HTML")
TOKEN_ENV_NAMES = ("MINERU_API_KEY", "MINERU_TOKEN")


class MinerUError(Exception):
	"""MinerU 接口返回错误或调用失败。"""


class ConversionResult(object):
	"""转换结果摘要。"""

	def __init__(self, markdown, task_id, state, warnings, source):
		self.markdown = markdown
		self.task_id = task_id
		self.state = state
		self.warnings = warnings
		self.source = source

	def to_dict(self):
		return {
			"task_id": self.task_id,
			"state": self.state,
			"source": self.source,
			"characters": len(self.markdown),
			"warnings": self.warnings,
		}


# ---------------------------------------------------------------- 密钥读取


def _parse_env_file(path):
	"""极简 .env 解析：KEY=VALUE，忽略注释与 export 前缀。

	未加引号的值会按 dotenv 惯例去掉行尾注释（空白 + # 及其后内容），
	避免把“token # 备注”整段当成密钥。
	"""
	values = {}
	try:
		with io.open(path, "r", encoding="utf-8") as handle:
			lines = handle.readlines()
	except (IOError, OSError):
		return values
	for line in lines:
		line = line.strip()
		if not line or line.startswith("#"):
			continue
		if line.startswith("export "):
			line = line[len("export "):].lstrip()
		if "=" not in line:
			continue
		key, _, value = line.partition("=")
		key = key.strip()
		value = value.strip()
		if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
			value = value[1:-1]
		else:
			# 未加引号：按 dotenv 惯例截断行尾注释（需先有空白）
			match = re.search(r"\s+#", value)
			if match:
				value = value[:match.start()].rstrip()
		values[key] = value
	return values


def _candidate_env_files():
	"""按优先级列出候选 .env：当前工作目录向上，再从脚本目录向上。"""
	seen = set()
	candidates = []
	for start in (os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
		current = start
		while True:
			path = os.path.join(current, ".env")
			if path not in seen:
				seen.add(path)
				candidates.append(path)
			parent = os.path.dirname(current)
			if parent == current:
				break
			current = parent
	return candidates


def find_token(explicit=None, token_file=None, env_names=TOKEN_ENV_NAMES):
	"""按 显式参数 → 环境变量 → .env 的顺序找 API token。"""
	if explicit:
		return explicit.strip()

	if token_file:
		values = _parse_env_file(token_file)
		for name in env_names:
			for key, value in values.items():
				if key.upper() == name and value:
					return value.strip()
		raise MinerUError("在 %s 中没有找到 %s" % (token_file, " / ".join(env_names)))

	environment = {}
	for key, value in os.environ.items():
		environment[key.upper()] = value
	for name in env_names:
		value = environment.get(name.upper())
		if value:
			return value.strip()

	for path in _candidate_env_files():
		values = _parse_env_file(path)
		for name in env_names:
			for key, value in values.items():
				if key.upper() == name and value:
					return value.strip()

	raise MinerUError(
		"未找到 MinerU API token。请设置环境变量 %s，或在仓库根 .env 中写入 %s=..."
		% (" / ".join(env_names), env_names[0])
	)


# ---------------------------------------------------------------- HTTP


def _network_hint(exc, url=None):
	"""把底层网络异常翻译成可操作的一句话。"""
	reason = getattr(exc, "reason", exc)
	text = str(reason)
	host = ""
	if url:
		host = url.split("/")[2] if "//" in url else url
	if isinstance(reason, ssl.SSLError) or isinstance(reason, ConnectionError) \
			or "SSL" in text or "handshake" in text.lower() \
			or "WRONG_VERSION" in text or "EOF occurred" in text \
			or "[Errno 0]" in text:
		return (
			"TLS 握手被中断（%s）：服务器收到 ClientHello 后即断开。"
			"若该域名被分流规则判定为直连，请改为走代理（如 Clash 加规则 "
			"DOMAIN-SUFFIX,openxlab.org.cn,PROXY），或手动下载结果 zip 后用 --from-zip 转换。"
			% (host or "目标主机")
		)
	if isinstance(reason, socket.gaierror):
		return "域名解析失败（%s），检查本机 DNS 或代理设置。" % (host or "目标主机")
	return str(reason)


def _request_json(method, url, token=None, payload=None, timeout=60):
	"""发一个 JSON 请求，返回解析后的 JSON。"""
	data = None
	headers = {"Accept": "application/json"}
	if payload is not None:
		data = json.dumps(payload).encode("utf-8")
		headers["Content-Type"] = "application/json"
	if token:
		headers["Authorization"] = "Bearer %s" % token
	request = urlrequest.Request(url, data=data, headers=headers, method=method)
	try:
		with urlrequest.urlopen(request, timeout=timeout) as response:
			body = response.read().decode("utf-8", "replace")
	except urlerror.HTTPError as exc:
		detail = exc.read().decode("utf-8", "replace")[:500]
		raise MinerUError("%s %s 失败（HTTP %s）：%s" % (method, url, exc.code, detail)) from exc
	except urlerror.URLError as exc:
		raise MinerUError("%s %s 失败：%s" % (method, url, _network_hint(exc, url))) from exc

	try:
		result = json.loads(body)
	except ValueError as exc:
		raise MinerUError("接口返回的不是 JSON：%s" % body[:300]) from exc
	if isinstance(result, dict) and result.get("code") not in (0, None):
		raise MinerUError(
			"接口返回错误 code=%s：%s"
			% (result.get("code"), result.get("msg") or result.get("message"))
		)
	return result


def _upload_file(upload_url, file_path, timeout=300):
	"""PUT 原始字节上传。

	必须**不设 Content-Type**：OSS 签名 URL 的签名不包含它，多一个头就变 403。
	urllib 会自动补 Content-Type，因此这里用 http.client 精确控制请求头。
	"""
	parts = urlsplit(upload_url)
	with open(file_path, "rb") as handle:
		payload = handle.read()
	target = parts.path or "/"
	if parts.query:
		target += "?" + parts.query
	connection = http.client.HTTPSConnection(
		parts.hostname, parts.port or 443, timeout=timeout)
	try:
		connection.request("PUT", target, body=payload,
						   headers={"Content-Length": str(len(payload))})
		response = connection.getresponse()
		status = response.status
		body = response.read().decode("utf-8", "replace")[:400]
	finally:
		connection.close()
	if status not in (200, 201, 204):
		raise MinerUError("上传失败（HTTP %s）：%s" % (status, body))
	return status


def _download(url, timeout=300):
	"""下载二进制内容。"""
	request = urlrequest.Request(url, headers={"Accept": "*/*"})
	try:
		with urlrequest.urlopen(request, timeout=timeout) as response:
			return response.read()
	except urlerror.HTTPError as exc:
		raise MinerUError("下载失败（HTTP %s）：%s" % (exc.code, url)) from exc
	except urlerror.URLError as exc:
		raise MinerUError("下载失败：%s" % _network_hint(exc, url)) from exc


# ---------------------------------------------------------------- 任务流程


def submit_local_file(file_path, token, model_version=DEFAULT_MODEL, language="ch",
					  page_range=None, is_ocr=False, enable_formula=True,
					  enable_table=True):
	"""本地文件：申请上传地址 → PUT 上传，返回 batch_id。"""
	if not os.path.isfile(file_path):
		raise MinerUError("找不到文件：%s" % file_path)
	name = os.path.basename(file_path)
	payload = {
		"files": [{"name": name, "data_id": name}],
		"model_version": model_version,
		"language": language,
		"is_ocr": is_ocr,
		"enable_formula": enable_formula,
		"enable_table": enable_table,
	}
	if page_range:
		payload["page_ranges"] = page_range

	result = _request_json("POST", BASE_URL + "/file-urls/batch", token=token, payload=payload)
	data = result.get("data") or {}
	batch_id = data.get("batch_id")
	upload_urls = data.get("file_urls") or []
	if not batch_id or not upload_urls:
		raise MinerUError("申请上传地址失败：%s" % json.dumps(data, ensure_ascii=False)[:300])
	_upload_file(upload_urls[0], file_path)
	return batch_id


def submit_url(url, token, model_version=DEFAULT_MODEL, language="ch", page_range=None,
			   is_ocr=False, enable_formula=True, enable_table=True):
	"""远程 URL：直接提交任务，返回 task_id。"""
	payload = {
		"url": url,
		"model_version": model_version,
		"language": language,
		"is_ocr": is_ocr,
		"enable_formula": enable_formula,
		"enable_table": enable_table,
	}
	if page_range:
		payload["page_ranges"] = page_range
	result = _request_json("POST", BASE_URL + "/extract/task", token=token, payload=payload)
	data = result.get("data") or {}
	task_id = data.get("task_id")
	if not task_id:
		raise MinerUError("提交任务失败：%s" % json.dumps(data, ensure_ascii=False)[:300])
	return task_id


def poll_task(task_id, token, timeout=900, interval=5, verbose=True):
	"""轮询单个任务，返回 (state, full_zip_url, err_msg)。"""
	deadline = time.time() + timeout
	last_state = None
	while time.time() < deadline:
		result = _request_json("GET", BASE_URL + "/extract/task/" + task_id, token=token)
		data = result.get("data") or {}
		state = data.get("state") or "unknown"
		if state != last_state:
			if verbose:
				progress = data.get("extract_progress") or {}
				detail = ""
				if progress.get("total_pages"):
					detail = " (%s/%s 页)" % (progress.get("extracted_pages"), progress.get("total_pages"))
				print("[mineru] 任务 %s 状态：%s%s" % (task_id, state, detail), file=sys.stderr)
			last_state = state
		if state == "done":
			return state, data.get("full_zip_url"), ""
		if state == "failed":
			return state, None, data.get("err_msg") or "未知错误"
		time.sleep(interval)
	raise MinerUError(
		"等待超时（%s 秒）。可用 task_id 手动查询：GET %s/extract/task/%s"
		% (timeout, BASE_URL, task_id)
	)


def poll_batch(batch_id, token, timeout=900, interval=5, verbose=True):
	"""轮询批量任务，返回 (state, full_zip_url, err_msg)。"""
	deadline = time.time() + timeout
	last_state = None
	while time.time() < deadline:
		result = _request_json(
			"GET", BASE_URL + "/extract-results/batch/" + batch_id, token=token)
		data = result.get("data") or {}
		items = data.get("extract_result") or []
		if not items:
			time.sleep(interval)
			continue
		item = items[0]
		state = item.get("state") or "unknown"
		if state != last_state:
			if verbose:
				print("[mineru] 批次 %s 状态：%s" % (batch_id, state), file=sys.stderr)
			last_state = state
		if state == "done":
			return state, item.get("full_zip_url"), ""
		if state == "failed":
			return state, None, item.get("err_msg") or "未知错误"
		time.sleep(interval)
	raise MinerUError(
		"等待超时（%s 秒）。可用 batch_id 手动查询：GET %s/extract-results/batch/%s"
		% (timeout, BASE_URL, batch_id)
	)


# ---------------------------------------------------------------- 结果处理


def extract_markdown(zip_bytes):
	"""从结果 zip 中取出 Markdown 文本。"""
	try:
		archive = zipfile.ZipFile(io.BytesIO(zip_bytes))
	except zipfile.BadZipFile as exc:
		raise MinerUError("结果不是有效的 zip 包") from exc
	names = [name for name in archive.namelist() if name.lower().endswith(".md")]
	if not names:
		raise MinerUError("结果 zip 中没有 Markdown 文件")

	def rank(name):
		base = os.path.basename(name).lower()
		# full.md 优先，其次按体积取最大的 md
		return (0 if base == "full.md" else 1, -archive.getinfo(name).file_size)

	best = sorted(names, key=rank)[0]
	text = archive.read(best).decode("utf-8", "replace")
	return text, best


def normalize_page_range(spec):
	"""把 '1-10,12' 规整成 MinerU 需要的 '1-10,12'（原样保留，仅校验）。"""
	if not spec:
		return None
	parts = [part.strip() for part in str(spec).split(",") if part.strip()]
	for part in parts:
		if not re.match(r"^\d+(-\d+)?$", part):
			raise MinerUError("无效的页码范围：%s（应形如 1-10,12）" % part)
	return ",".join(parts)


IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg")


def extract_images(zip_bytes, out_dir, images_dir="images"):
	"""把结果 zip 里的图片解到 out_dir/images_dir，返回解出的文件数。

	MinerU 的 Markdown 用 `images/xxx.jpg` 这样的相对路径引用图片，
	不把图片一起解出来的话链接全是断的。
	"""
	matches = []
	try:
		archive = zipfile.ZipFile(io.BytesIO(zip_bytes))
	except zipfile.BadZipFile:
		return 0
	for name in archive.namelist():
		if name.endswith("/"):
			continue
		base = os.path.basename(name)
		if not base.lower().endswith(IMAGE_SUFFIXES):
			continue
		matches.append((name, base))
	if not matches:
		return 0
	target_dir = os.path.join(out_dir, images_dir)
	os.makedirs(target_dir, exist_ok=True)
	count = 0
	for name, base in matches:
		try:
			data = archive.read(name)
		except KeyError:
			continue
		with open(os.path.join(target_dir, base), "wb") as handle:
			handle.write(data)
		count += 1
	return count


def convert(source, out_path, token, model_version=DEFAULT_MODEL, language="ch",
			page_range=None, is_ocr=False, enable_formula=True, enable_table=True,
			timeout=900, interval=5, keep_zip=None, verbose=True, from_zip=False,
			images=True, images_dir="images"):
	"""调用 MinerU 解析并写出 Markdown，返回 ConversionResult。

	from_zip=True 时不联网：source 视为已下载好的 MinerU 结果 zip。
	"""
	is_url = str(source).lower().startswith(("http://", "https://"))
	warnings = []

	if from_zip:
		if not os.path.isfile(source):
			raise MinerUError("找不到 zip 文件：%s" % source)
		with open(source, "rb") as handle:
			zip_bytes = handle.read()
		task_id, state, err_msg = "local-zip", "done", ""
	elif is_url:
		task_id = submit_url(
			source, token, model_version=model_version, language=language,
			page_range=page_range, is_ocr=is_ocr,
			enable_formula=enable_formula, enable_table=enable_table)
		state, zip_url, err_msg = poll_task(
			task_id, token, timeout=timeout, interval=interval, verbose=verbose)
	else:
		batch_id = submit_local_file(
			source, token, model_version=model_version, language=language,
			page_range=page_range, is_ocr=is_ocr,
			enable_formula=enable_formula, enable_table=enable_table)
		state, zip_url, err_msg = poll_batch(
			batch_id, token, timeout=timeout, interval=interval, verbose=verbose)
		task_id = batch_id

	if state != "done":
		raise MinerUError("解析失败：%s" % (err_msg or state))
	if not from_zip:
		if not zip_url:
			raise MinerUError("解析完成但没有拿到结果下载地址")
		zip_bytes = _download(zip_url)
		if keep_zip:
			with open(keep_zip, "wb") as handle:
				handle.write(zip_bytes)

	markdown, member = extract_markdown(zip_bytes)
	if verbose:
		print("[mineru] 取用 Markdown：%s" % member, file=sys.stderr)
	if images:
		out_dir = os.path.dirname(os.path.abspath(out_path))
		count = extract_images(zip_bytes, out_dir, images_dir)
		if verbose and count:
			print("[mineru] 已解出 %d 张图片到 %s/"
				  % (count, os.path.join(out_dir, images_dir)), file=sys.stderr)
	if not markdown.strip():
		warnings.append("结果 Markdown 为空，请检查原文是否为空白页")
	markdown = re.sub(r"\n{3,}", "\n\n", markdown).strip()
	markdown += "\n"

	with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
		handle.write(markdown)

	return ConversionResult(markdown, task_id, state, warnings, source)


def build_parser():
	parser = argparse.ArgumentParser(
		description="PDF → Markdown（MinerU 云端解析，标准 API v4）")
	parser.add_argument("input", help="输入 PDF 路径，或可公开访问的 URL")
	parser.add_argument("--out", required=True, help="输出 Markdown 路径")
	parser.add_argument("--pages", help="页码范围，如 1-10,12")
	parser.add_argument("--model", dest="model", default=DEFAULT_MODEL,
						choices=list(MODEL_VERSIONS), help="模型版本")
	parser.add_argument("--language", default="ch", help="文档语言，默认 ch")
	parser.add_argument("--ocr", action="store_true", help="开启 OCR（扫描件需要）")
	parser.add_argument("--no-formula", dest="enable_formula", action="store_false",
						help="关闭公式识别")
	parser.add_argument("--no-table", dest="enable_table", action="store_false",
						help="关闭表格识别")
	parser.add_argument("--token", help="直接给出 API token（不推荐）")
	parser.add_argument("--token-file", help="从指定文件读取 token")
	parser.add_argument("--timeout", type=int, default=900, help="等待秒数，默认 900")
	parser.add_argument("--interval", type=int, default=5, help="轮询间隔秒数，默认 5")
	parser.add_argument("--keep-zip", help="同时把结果 zip 存到该路径")
	parser.add_argument("--from-zip", dest="from_zip", action="store_true",
						help="输入是已下载好的 MinerU 结果 zip，只做本地提取（不联网）")
	parser.add_argument("--no-images", dest="images", action="store_false",
						help="不把结果 zip 里的图片解出来")
	parser.add_argument("--images-dir", dest="images_dir", default="images",
						help="图片解出的子目录名（相对 --out 所在目录），默认 images")
	parser.add_argument("--json", dest="as_json", action="store_true",
						help="以 JSON 输出转换摘要")
	return parser


def main(argv=None):
	parser = build_parser()
	args = parser.parse_args(argv)
	try:
		token = None
		if not args.from_zip:
			token = find_token(explicit=args.token, token_file=args.token_file)
		page_range = normalize_page_range(args.pages)
		result = convert(
			args.input,
			args.out,
			token,
			model_version=args.model,
			language=args.language,
			page_range=page_range,
			is_ocr=args.ocr,
			enable_formula=args.enable_formula,
			enable_table=args.enable_table,
			timeout=args.timeout,
			interval=args.interval,
			keep_zip=args.keep_zip,
			from_zip=args.from_zip,
			images=args.images,
			images_dir=args.images_dir,
		)
	except (MinerUError, OSError) as exc:
		print("MinerU 转换失败：%s" % exc, file=sys.stderr)
		return 1

	summary = result.to_dict()
	summary["input"] = args.input
	summary["output"] = args.out
	if args.as_json:
		print(json.dumps(summary, ensure_ascii=False, indent=2))
	else:
		print("PDF → Markdown（MinerU）：%s -> %s  (%d chars)"
			  % (args.input, args.out, len(result.markdown)))
	for warning in result.warnings:
		print("[warn] %s" % warning, file=sys.stderr)
	return 0


if __name__ == "__main__":
	sys.exit(main())
