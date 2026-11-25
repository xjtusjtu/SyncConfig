#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""HTML（重点是 arXiv/LaTeXML）→ Markdown 转换器。

用途：把已经取得并落盘的网页全文转换为适合模型阅读的 Markdown，保留标题层级、
列表、表格、链接与 MathML 公式。HTML 全文通常比 PDF 抽取更适合公式密集的论文。

可选依赖：beautifulsoup4
用法：python html2md.py <input.html> <output.md>
"""

from __future__ import print_function

import re
import sys


class HtmlToMarkdownError(Exception):
	"""HTML 无法解析或输出失败。"""


def _require_soup():
	try:
		from bs4 import BeautifulSoup
		return BeautifulSoup
	except ImportError as exc:
		raise HtmlToMarkdownError(
			"缺少 beautifulsoup4；请先运行：python -m pip install beautifulsoup4"
		) from exc


MATH_BLOCK = {
	"math", "eqn", "equation", "align", "align*", "gather", "gather*",
	"multline", "multline*", "displaymath",
}


def _annotation_latex(node):
	"""读取 MathML 中 LaTeXML 附带的原始 TeX。"""
	for annotation in node.find_all("annotation"):
		encoding = (annotation.get("encoding") or "").lower()
		if "tex" in encoding or "latex" in encoding:
			raw = annotation.get_text("", strip=True)
			if raw:
				return raw
	return ""


def _math_children(node):
	return [child for child in node.children
			if getattr(child, "name", None) and child.name != "annotation"]


def mathml_to_latex(node):
	"""把 MathML 子树转换为 LaTeX（覆盖常见构造）。"""
	tag = (node.name or "").lower()
	text = (node.get_text(" ") or "").strip()

	if tag == "math":
		raw = _annotation_latex(node)
		if raw:
			return raw
		return "".join(mathml_to_latex(child) for child in _math_children(node))

	if tag == "semantics":
		raw = _annotation_latex(node)
		if raw:
			return raw
		return "".join(mathml_to_latex(child) for child in _math_children(node))

	if tag == "mi" or tag == "mn":
		return text
	if tag == "mo":
		return {
			"\u2062": "",
			"\u00d7": r"\times",
			"\u00f7": r"\div",
			"\u2264": r"\leq",
			"\u2265": r"\geq",
			"\u2260": r"\neq",
		}.get(text, text)
	if tag == "mtext":
		return r"\text{" + text + "}"
	if tag == "mspace":
		return " "
	if tag == "msup":
		children = _math_children(node)
		base = mathml_to_latex(children[0]) if children else ""
		sup = mathml_to_latex(children[1]) if len(children) > 1 else ""
		return "%s^{%s}" % (base, sup)
	if tag == "msub":
		children = _math_children(node)
		base = mathml_to_latex(children[0]) if children else ""
		sub = mathml_to_latex(children[1]) if len(children) > 1 else ""
		return "%s_{%s}" % (base, sub)
	if tag == "msubsup":
		children = _math_children(node)
		base = mathml_to_latex(children[0]) if children else ""
		sub = mathml_to_latex(children[1]) if len(children) > 1 else ""
		sup = mathml_to_latex(children[2]) if len(children) > 2 else ""
		return "%s_{%s}^{%s}" % (base, sub, sup)
	if tag == "mfrac":
		children = _math_children(node)
		num = mathml_to_latex(children[0]) if children else ""
		den = mathml_to_latex(children[1]) if len(children) > 1 else ""
		return r"\frac{%s}{%s}" % (num, den)
	if tag == "msqrt":
		children = _math_children(node)
		inner = mathml_to_latex(children[0]) if children else ""
		return r"\sqrt{%s}" % inner
	if tag == "munderover":
		children = _math_children(node)
		base = mathml_to_latex(children[0]) if children else ""
		under = mathml_to_latex(children[1]) if len(children) > 1 else ""
		over = mathml_to_latex(children[2]) if len(children) > 2 else ""
		return "%s_{%s}^{%s}" % (base, under, over)
	if tag == "munder":
		children = _math_children(node)
		base = mathml_to_latex(children[0]) if children else ""
		under = mathml_to_latex(children[1]) if len(children) > 1 else ""
		return "%s_{%s}" % (base, under)
	if tag == "mover":
		children = _math_children(node)
		base = mathml_to_latex(children[0]) if children else ""
		over = mathml_to_latex(children[1]) if len(children) > 1 else ""
		return "%s^{%s}" % (base, over)
	if tag == "mtable":
		rows = []
		for row in node.find_all("mtr"):
			cells = [mathml_to_latex(cell) for cell in row.find_all("mtd")]
			rows.append(" & ".join(cells))
		return r"\begin{matrix}" + r" \\ ".join(rows) + r"\end{matrix}"
	if tag == "mfenced":
		inner = "".join(mathml_to_latex(child) for child in _math_children(node))
		return r"\left(%s\right)" % inner

	return "".join(mathml_to_latex(child) for child in _math_children(node))


def _is_display_math(node):
	"""判断 MathML 是否为行间公式。"""
	if (node.name or "").lower() != "math":
		return False
	display = node.get("display")
	if display == "block":
		return True
	if display == "inline":
		return False
	parent = node.parent
	while parent is not None and getattr(parent, "name", None):
		classes = " ".join(parent.get("class") or [])
		if "ltx_equation" in classes or "ltx_equation_group" in classes:
			return True
		parent = parent.parent
	return False


def _clean_inline(text):
	text = text.replace("\xa0", " ")
	text = re.sub(r"[ \t]+", " ", text)
	text = re.sub(r"[ \t]+([,.;:!?])", r"\1", text)
	return text.strip()


def _markdown_table(table):
	rows = []
	for row in table.find_all("tr"):
		cells = [_clean_inline(cell.get_text(" ", strip=True))
				 for cell in row.find_all(["th", "td"])]
		if any(cells):
			rows.append(cells)
	if not rows:
		return ""
	ncol = max(len(row) for row in rows)
	lines = []
	header = rows[0] + [""] * (ncol - len(rows[0]))
	lines.append("| " + " | ".join(header) + " |")
	lines.append("|" + "|".join(["---"] * ncol) + "|")
	for row in rows[1:]:
		padded = row + [""] * (ncol - len(row))
		lines.append("| " + " | ".join(padded) + " |")
	return "\n".join(lines)


def html_to_markdown(html):
	"""把 HTML 字符串转换成 Markdown，返回 UTF-8 文本。"""
	BeautifulSoup = _require_soup()
	soup = BeautifulSoup(html, "html.parser")
	article = soup.find("article") or soup.find("main") or soup.find("body") or soup

	for tag in article.find_all(["script", "style", "noscript", "template"]):
		tag.decompose()

	math_slots = []

	def replace_math(node):
		latex = mathml_to_latex(node)
		display = _is_display_math(node)
		index = len(math_slots)
		math_slots.append((display, latex))
		from bs4 import NavigableString
		return NavigableString("\x00MATH%d\x00" % index)

	for node in article.find_all("math"):
		node.replace_with(replace_math(node))

	# 先处理行内语义，避免后续 get_text() 把链接和强调全部抹掉。
	from bs4 import NavigableString

	for tag in article.find_all(["strong", "b"]):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("**%s**" % content if content else ""))
	for tag in article.find_all(["em", "i"]):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("*%s*" % content if content else ""))
	for tag in article.find_all("code"):
		content = tag.get_text("", strip=True)
		tag.replace_with(NavigableString("`%s`" % content if content else ""))
	for tag in article.find_all("a"):
		content = _clean_inline(tag.get_text(" ", strip=True))
		href = (tag.get("href") or "").strip()
		if content and href and not href.startswith("#"):
			tag.replace_with(NavigableString("[%s](%s)" % (content, href)))
		else:
			tag.replace_with(NavigableString(content))
	for tag in article.find_all("sub"):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("~%s~" % content if content else ""))
	for tag in article.find_all("sup"):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("^%s^" % content if content else ""))

	title = ""
	h1 = article.find("h1")
	if h1:
		title = _clean_inline(h1.get_text(" ", strip=True))
		h1.replace_with(NavigableString(""))

	for tag in article.find_all(["h2", "h3", "h4", "h5", "h6"]):
		level = max(1, int(tag.name[1]))
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("\n\n" + "#" * level + " " + content + "\n\n"))

	for tag in article.find_all("p"):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("\n\n" + content + "\n\n" if content else "\n"))

	for tag in article.find_all("li"):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("\n- " + content + "\n" if content else "\n"))

	for tag in article.find_all(["figcaption", "caption"]):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("\n*" + content + "*\n\n" if content else "\n"))

	for tag in article.find_all("blockquote"):
		content = _clean_inline(tag.get_text(" ", strip=True))
		tag.replace_with(NavigableString("\n\n> " + content + "\n\n" if content else "\n"))

	for tag in article.find_all("pre"):
		content = tag.get_text("\n", strip=True)
		tag.replace_with(NavigableString("\n\n```\n%s\n```\n\n" % content))

	for tag in article.find_all("hr"):
		tag.replace_with(NavigableString("\n\n---\n\n"))

	for tag in article.find_all("table"):
		content = _markdown_table(tag)
		tag.replace_with(NavigableString("\n\n" + content + "\n\n" if content else "\n"))

	for tag in article.find_all("figure"):
		caption = tag.find("figcaption")
		content = _clean_inline(caption.get_text(" ", strip=True)) if caption else ""
		tag.replace_with(NavigableString("\n\n*" + content + "*\n\n" if content else "\n"))

	text = article.get_text("\n")

	def fill_math(match):
		index = int(match.group(1))
		display, latex = math_slots[index]
		latex = re.sub(r"\s+", " ", latex).strip()
		if display:
			return "\n\n$$\n%s\n$$\n\n" % latex
		return "$%s$" % latex

	text = re.sub(r"\x00MATH(\d+)\x00", fill_math, text)
	text = text.replace("\r\n", "\n").replace("\r", "\n")
	text = re.sub(r"[ \t]+\n", "\n", text)
	text = re.sub(r"\n{3,}", "\n\n", text)
	text = re.sub(r"\[(\s*\d+\s*)\]", r"[\1]", text)
	text = text.strip()
	if title:
		text = "# %s\n\n%s" % (title, text)
	return text + "\n"


def convert_file(source, destination):
	"""读取 HTML 文件并写出 Markdown 文件，返回生成的字符数。"""
	with open(source, "r", encoding="utf-8", errors="ignore") as handle:
		html = handle.read()
	markdown = html_to_markdown(html)
	with open(destination, "w", encoding="utf-8", newline="\n") as handle:
		handle.write(markdown)
	return len(markdown)


def main(argv=None):
	argv = list(sys.argv[1:] if argv is None else argv)
	if len(argv) != 2:
		print("usage: python html2md.py <input.html> <output.md>", file=sys.stderr)
		return 1
	try:
		count = convert_file(argv[0], argv[1])
	except (HtmlToMarkdownError, OSError) as exc:
		print("转换失败：%s" % exc, file=sys.stderr)
		return 1
	print("%s -> %s  (%d chars)" % (argv[0], argv[1], count))
	return 0


if __name__ == "__main__":
	sys.exit(main())
