#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PDF → Markdown（best-effort，本地抽取）。

用途：把带文本层的 PDF 转为适合模型阅读的 Markdown，保留页码溯源标记，
并用保守规则识别标题与独立公式行。复杂版式、扫描件请改用同一 skill 下的
MinerU 后端（scripts/mineru_convert.py）或 docling / marker。

依赖：PyMuPDF（pymupdf）
用法：python pdf2md.py <input.pdf> --out <output.md> [--pages "1-3,5"]
"""

from __future__ import print_function

import argparse
import json
import os
import re
import statistics
import sys


class PdfConversionError(Exception):
	"""PDF 无法打开或没有可提取文本。"""


class ConversionResult(object):
	"""转换结果及质量警告。"""

	def __init__(self, markdown, pages, warnings, characters):
		self.markdown = markdown
		self.pages = pages
		self.warnings = warnings
		self.characters = characters

	def to_dict(self):
		return {
			"pages": self.pages,
			"characters": self.characters,
			"warnings": self.warnings,
		}


def _load_pymupdf():
	try:
		import pymupdf
		return pymupdf
	except ImportError:
		try:
			import fitz
			return fitz
		except ImportError as exc:
			raise PdfConversionError(
				"缺少 PyMuPDF；请先运行：python -m pip install pymupdf"
			) from exc


LIGATURES = {
	"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl",
	"\u2010": "-", "\u2011": "-", "\u00ad": "",
}

PRIVATE_SYMBOLS = {
	"\x14": r"\lambda", "\x15": r"\Lambda", "\x16": r"\Pi", "\x17": r"\Theta",
	"\x18": r"\Sigma", "\x19": r"\Phi", "\x1a": r"\Psi", "\x1b": r"\Omega",
	"\x1c": r"\alpha", "\x1d": r"\beta", "\x1e": r"\gamma", "\x1f": r"\delta",
}

MATH_CHARS = set(
	"∑∏∫∂∇√±×÷≤≥≠≈∞∈∉⊂⊃∪∩∀∃→←↔⇒⇔"
	"αβγδεζηθικλμνξπρστυφχψωΓΔΘΛΞΠΦΨΩ"
)


def clean_text(text):
	"""清理 PDF 抽取常见的连字符、控制符与私用区符号。"""
	text = text.replace("\r\n", "\n").replace("\r", "\n")
	for source, target in LIGATURES.items():
		text = text.replace(source, target)
	for source, target in PRIVATE_SYMBOLS.items():
		text = text.replace(source, target)
	text = "".join(char for char in text if char >= " " or char in "\n\t")
	text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
	return text


def parse_page_spec(spec, total_pages):
	"""把 '1-3,5,8-' 解析成从 0 开始的页索引集合。"""
	if not spec:
		return list(range(total_pages))
	selected = set()
	for part in str(spec).split(","):
		part = part.strip()
		if not part:
			continue
		if "-" in part:
			start_text, end_text = part.split("-", 1)
			start = int(start_text) if start_text.strip() else 1
			end = int(end_text) if end_text.strip() else total_pages
		else:
			start = end = int(part)
		if start < 1 or end < start or start > total_pages:
			raise ValueError("无效页码范围：%s（文档共 %d 页）" % (part, total_pages))
		for page_number in range(start, min(end, total_pages) + 1):
			selected.add(page_number - 1)
	return sorted(selected)


def _line_text(line):
	return "".join(span.get("text", "") for span in line.get("spans", []))


def _block_metrics(block):
	"""返回块文本、最大字号、粗体字符比例。"""
	text_parts = []
	sizes = []
	bold_chars = 0
	total_chars = 0
	for line in block.get("lines", []):
		line_text = _line_text(line)
		if not line_text.strip():
			continue
		text_parts.append(line_text)
		for span in line.get("spans", []):
			span_text = span.get("text", "")
			char_count = len(span_text.strip())
			if char_count <= 0:
				continue
			size = float(span.get("size", 0) or 0)
			if size > 0:
				sizes.extend([size] * char_count)
			font_name = (span.get("font", "") or "").lower()
			flags = int(span.get("flags", 0) or 0)
			is_bold = bool(flags & 16) or "bold" in font_name or "black" in font_name
			if is_bold:
				bold_chars += char_count
			total_chars += char_count
	return ("\n".join(text_parts), max(sizes) if sizes else 0.0,
			bold_chars / total_chars if total_chars else 0.0)


def _document_body_size(document, page_indexes):
	"""按字符数加权估计正文字号。"""
	sizes = []
	for page_index in page_indexes:
		page = document[page_index]
		data = page.get_text("dict", sort=True)
		for block in data.get("blocks", []):
			if block.get("type") != 0:
				continue
			for line in block.get("lines", []):
				for span in line.get("spans", []):
					char_count = len(span.get("text", "").strip())
					size = float(span.get("size", 0) or 0)
					if char_count > 0 and size > 0:
						sizes.extend([size] * char_count)
	if not sizes:
		return 10.0
	return float(statistics.median(sizes))


def _heading_level(text, max_size, bold_ratio, body_size):
	"""保守识别标题；返回 1-3，None 表示不是标题。"""
	clean = re.sub(r"\s+", " ", text).strip()
	if not clean or len(clean) > 200:
		return None
	if re.search(r"[.。!?！？]$", clean) and len(clean.split()) > 8:
		return None
	if re.search(r"^[A-Za-z]\.\s", clean):
		return None

	ratio = max_size / body_size if body_size else 0.0
	if ratio >= 1.60:
		return 1
	if ratio >= 1.28:
		return 2
	if ratio >= 1.10:
		return 3
	if bold_ratio >= 0.80 and max_size >= body_size + 0.8:
		return 3

	letters = [char for char in clean if char.isalpha()]
	if letters and len(letters) <= 120:
		upper_ratio = sum(1 for char in letters if char.isupper()) / len(letters)
		if upper_ratio >= 0.80 and len(clean.split()) <= 14:
			return 2
	return None


def _is_formula_line(text):
	"""启发式判断一行是否是独立公式。"""
	clean = text.strip()
	if not clean or len(clean) > 320:
		return False
	words = re.findall(r"[A-Za-z]{4,}", clean)
	if len(words) >= 4:
		return False
	math_count = sum(1 for char in clean if char in MATH_CHARS)
	operator_count = sum(1 for char in clean if char in "+-=~^_/<>")
	digit_count = sum(1 for char in clean if char.isdigit())
	if math_count >= 2 and (digit_count >= 1 or operator_count >= 2):
		return True
	if operator_count >= 3 and math_count >= 1 and digit_count >= 1:
		return True
	return False


def _render_block(block, body_size, heading_mode):
	"""把一个 PDF 文本块渲染为 Markdown 片段。"""
	text, max_size, bold_ratio = _block_metrics(block)
	if not text.strip():
		return ""

	# 行末连字符断词：PDF 抽取常把一个词拆到两行。
	text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

	heading_level = None
	if heading_mode != "off":
		heading_level = _heading_level(text, max_size, bold_ratio, body_size)
	if heading_level:
		heading = re.sub(r"\s+", " ", text).strip()
		return "\n\n" + "#" * heading_level + " " + heading + "\n\n"

	lines = [clean_text(line) for line in text.split("\n")]
	lines = [line for line in lines if line.strip()]
	if not lines:
		return ""

	# 整块都是公式时，合并为一个行间公式块。
	if all(_is_formula_line(line) for line in lines):
		formula = "\n".join(" ".join(line.split()) for line in lines)
		return "\n\n$$\n%s\n$$\n\n" % formula

	parts = []
	for line in lines:
		if _is_formula_line(line):
			parts.append("\n\n$$\n%s\n$$\n\n" % " ".join(line.split()))
		else:
			parts.append(" ".join(line.split()))
	return "\n\n" + " ".join(part.strip() for part in parts if part.strip()) + "\n\n"


def convert_pdf(source, pages=None, page_markers=True, heading_mode="conservative"):
	"""转换 PDF，返回 ConversionResult。"""
	pymupdf = _load_pymupdf()
	try:
		document = pymupdf.open(source)
	except Exception as exc:
		raise PdfConversionError("无法打开 PDF：%s" % exc) from exc

	try:
		if document.page_count == 0:
			raise PdfConversionError("PDF 没有页面")
		page_indexes = parse_page_spec(pages, document.page_count)
		body_size = _document_body_size(document, page_indexes)
		warnings = []
		parts = []
		empty_pages = []

		for page_index in page_indexes:
			page = document[page_index]
			data = page.get_text("dict", sort=True)
			page_parts = []
			for block_index, block in enumerate(data.get("blocks", [])):
				if block.get("type") != 0:
					continue
				block_text, _, _ = _block_metrics(block)
				stripped = re.sub(r"\s+", " ", block_text).strip()
				if block_index == 0 and re.fullmatch(r"\d{1,4}", stripped):
					continue
				if block_index == len(data.get("blocks", [])) - 1 \
						and re.fullmatch(r"\d{1,4}", stripped):
					continue
				rendered = _render_block(block, body_size, heading_mode)
				if not rendered:
					continue
				page_parts.append(rendered)

			page_text = "".join(page_parts).strip()
			if len(re.sub(r"\s+", "", page_text)) < 80:
				empty_pages.append(page_index + 1)
			if page_markers:
				parts.append("<!-- page: %d -->" % (page_index + 1))
			parts.append(page_text)

		if empty_pages:
			warnings.append(
				"以下页面几乎没有可提取文本（可能是扫描页、图表页或空白页）：%s"
				% ", ".join(str(page) for page in empty_pages)
			)

		markdown = "\n\n".join(part for part in parts if part).strip()
		markdown = re.sub(r"\n{3,}", "\n\n", markdown)
		if markdown:
			markdown += "\n"
		characters = len(re.sub(r"\s+", "", markdown))
		if characters < 100:
			warnings.append("全文可提取文本极少；请确认 PDF 是否为扫描件并考虑 OCR")
		return ConversionResult(markdown, len(page_indexes), warnings, characters)
	finally:
		document.close()


def build_parser():
	parser = argparse.ArgumentParser(
		description="PDF → Markdown（本地抽取：带页码标记、保守标题识别与质量警告）"
	)
	parser.add_argument("input", help="输入 PDF")
	parser.add_argument("--out", required=True, help="输出 Markdown；- 表示标准输出")
	parser.add_argument("--pages", help="页码范围，如 1-8,12；页码从 1 开始")
	parser.add_argument("--no-page-markers", dest="page_markers", action="store_false",
						help="不插入 <!-- page: N --> 标记")
	parser.add_argument("--heading-mode", dest="heading_mode", default="conservative",
						choices=["conservative", "off"], help="标题识别模式")
	parser.add_argument("--json", dest="as_json", action="store_true",
						help="以 JSON 输出转换摘要")
	return parser


def main(argv=None):
	parser = build_parser()
	args = parser.parse_args(argv)
	try:
		result = convert_pdf(
			args.input,
			pages=args.pages,
			page_markers=args.page_markers,
			heading_mode=args.heading_mode,
		)
	except (PdfConversionError, ValueError, OSError) as exc:
		print("PDF 转换失败：%s" % exc, file=sys.stderr)
		return 1

	if args.out == "-":
		sys.stdout.write(result.markdown)
	else:
		with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
			handle.write(result.markdown)

	summary = result.to_dict()
	summary["input"] = os.path.basename(args.input)
	summary["output"] = args.out
	if args.as_json:
		print(json.dumps(summary, ensure_ascii=False, indent=2))
	else:
		print("PDF → Markdown（本地）：%s -> %s  (%d pages, %d chars)"
			  % (args.input, args.out, result.pages, result.characters))
	for warning in result.warnings:
		print("[warn] %s" % warning, file=sys.stderr)
	return 0


if __name__ == "__main__":
	sys.exit(main())
