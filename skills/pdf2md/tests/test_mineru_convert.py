#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""mineru_convert 的离线测试（不联网）。"""

import io
import os
import sys
import tempfile
import unittest
import zipfile


SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(SKILL, "scripts")
if SCRIPTS not in sys.path:
	sys.path.insert(0, SCRIPTS)

import mineru_convert


def make_zip(members):
	"""构造一个 zip 的字节串：members 为 {名称: 内容}。"""
	buffer = io.BytesIO()
	with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
		for name, content in members.items():
			archive.writestr(name, content)
	return buffer.getvalue()


class MinerUConvertTests(unittest.TestCase):
	def test_env_file_parsing(self):
		with tempfile.TemporaryDirectory() as temp_dir:
			path = os.path.join(temp_dir, ".env")
			with open(path, "w", encoding="utf-8") as handle:
				handle.write("# comment\nexport MINERU_API_KEY='secret'\nOTHER=1\n")
			values = mineru_convert._parse_env_file(path)
			self.assertEqual(values.get("MINERU_API_KEY"), "secret")
			self.assertEqual(values.get("OTHER"), "1")

	def test_env_file_strips_inline_comment(self):
		with tempfile.TemporaryDirectory() as temp_dir:
			path = os.path.join(temp_dir, ".env")
			with open(path, "w", encoding="utf-8") as handle:
				handle.write("MINERU_API_KEY=sk-712345 # @2026-01-01\n")
			values = mineru_convert._parse_env_file(path)
			self.assertEqual(values.get("MINERU_API_KEY"), "sk-712345")

	def test_env_file_keeps_hash_inside_quotes(self):
		with tempfile.TemporaryDirectory() as temp_dir:
			path = os.path.join(temp_dir, ".env")
			with open(path, "w", encoding="utf-8") as handle:
				handle.write('MINERU_API_KEY="sk-71#2345"\n')
			values = mineru_convert._parse_env_file(path)
			self.assertEqual(values.get("MINERU_API_KEY"), "sk-71#2345")

	def test_token_lookup_prefers_explicit(self):
		self.assertEqual(mineru_convert.find_token(explicit=" abc "), "abc")

	def test_token_lookup_from_env_file(self):
		with tempfile.TemporaryDirectory() as temp_dir:
			path = os.path.join(temp_dir, ".env")
			with open(path, "w", encoding="utf-8") as handle:
				handle.write("MinerU_API_KEY=from-file\n")
			token = mineru_convert.find_token(token_file=path)
			self.assertEqual(token, "from-file")

	def test_token_lookup_case_insensitive(self):
		with tempfile.TemporaryDirectory() as temp_dir:
			path = os.path.join(temp_dir, ".env")
			with open(path, "w", encoding="utf-8") as handle:
				handle.write("mineru_api_key=lower-case\n")
			self.assertEqual(mineru_convert.find_token(token_file=path), "lower-case")

	def test_page_range_validation(self):
		self.assertEqual(mineru_convert.normalize_page_range("1-10,12"), "1-10,12")
		self.assertIsNone(mineru_convert.normalize_page_range(None))
		with self.assertRaises(mineru_convert.MinerUError):
			mineru_convert.normalize_page_range("abc")

	def test_extract_markdown_prefers_full_md(self):
		payload = make_zip({
			"demo/auto/demo.md": "short",
			"demo/auto/full.md": "# 标题\n\n正文",
			"demo/auto/content_list.json": "{}",
		})
		text, member = mineru_convert.extract_markdown(payload)
		self.assertIn("正文", text)
		self.assertTrue(member.endswith("full.md"))

	def test_extract_markdown_falls_back_to_largest(self):
		payload = make_zip({
			"demo/auto/a.md": "x" * 10,
			"demo/auto/b.md": "y" * 500,
		})
		text, member = mineru_convert.extract_markdown(payload)
		self.assertEqual(len(text), 500)
		self.assertTrue(member.endswith("b.md"))

	def test_extract_markdown_without_md_raises(self):
		payload = make_zip({"demo/auto/content_list.json": "{}"})
		with self.assertRaises(mineru_convert.MinerUError):
			mineru_convert.extract_markdown(payload)

	def test_extract_images_writes_files(self):
		payload = make_zip({
			"demo/auto/full.md": "# t",
			"demo/auto/images/aaa.jpg": b"\xff\xd8\xff\xd9",
			"demo/auto/images/b.png": b"\x89PNG",
			"demo/auto/content_list.json": "{}",
		})
		with tempfile.TemporaryDirectory() as temp_dir:
			count = mineru_convert.extract_images(payload, temp_dir)
			self.assertEqual(count, 2)
			self.assertTrue(os.path.isfile(os.path.join(temp_dir, "images", "aaa.jpg")))
			self.assertTrue(os.path.isfile(os.path.join(temp_dir, "images", "b.png")))

	def test_extract_images_without_images(self):
		payload = make_zip({"demo/auto/full.md": "# t"})
		with tempfile.TemporaryDirectory() as temp_dir:
			self.assertEqual(mineru_convert.extract_images(payload, temp_dir), 0)


if __name__ == "__main__":
	unittest.main()
