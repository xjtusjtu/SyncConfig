#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""pdf2md 的离线测试。"""

import os
import sys
import tempfile
import unittest


SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(SKILL, "scripts")
if SCRIPTS not in sys.path:
	sys.path.insert(0, SCRIPTS)

try:
	import pdf2md
except ImportError as exc:
	raise unittest.SkipTest("缺少 PyMuPDF：%s" % exc)


class Pdf2mdTests(unittest.TestCase):
	def setUp(self):
		self.temp_dir = tempfile.TemporaryDirectory()
		self.pdf_path = os.path.join(self.temp_dir.name, "fixture.pdf")
		self._make_fixture_pdf()

	def tearDown(self):
		self.temp_dir.cleanup()

	def _make_fixture_pdf(self):
		try:
			pymupdf = pdf2md._load_pymupdf()
		except pdf2md.PdfConversionError as exc:
			self.skipTest(str(exc))
		document = pymupdf.open()
		page = document.new_page()
		page.insert_text((72, 72), "A Test Paper", fontsize=18, fontname="hebo")
		page.insert_text((72, 112), "1 Introduction", fontsize=13, fontname="hebo")
		page.insert_text(
			(72, 145),
			"This paragraph contains enough ordinary words to represent body text.",
			fontsize=10,
			fontname="helv",
		)
		page.insert_text((72, 175), "y = αx + β", fontsize=10, fontname="helv")
		document.save(self.pdf_path)
		document.close()

	def test_conversion_contains_page_marker_and_heading(self):
		result = pdf2md.convert_pdf(self.pdf_path)
		self.assertIn("<!-- page: 1 -->", result.markdown)
		self.assertIn("# A Test Paper", result.markdown)
		self.assertIn("## 1 Introduction", result.markdown)
		self.assertIn("ordinary words", result.markdown)
		self.assertEqual(result.pages, 1)

	def test_page_spec_parser(self):
		self.assertEqual(pdf2md.parse_page_spec("1-3,5", 10), [0, 1, 2, 4])
		self.assertEqual(pdf2md.parse_page_spec("2-", 3), [1, 2])
		with self.assertRaises(ValueError):
			pdf2md.parse_page_spec("9", 3)

	def test_heading_mode_off_keeps_text(self):
		result = pdf2md.convert_pdf(self.pdf_path, heading_mode="off")
		self.assertNotIn("# A Test Paper", result.markdown)
		self.assertIn("A Test Paper", result.markdown)


if __name__ == "__main__":
	unittest.main()
