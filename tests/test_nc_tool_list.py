#!/usr/bin/env python3
"""Tests for nc_tool_list."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nc_tool_list import extract_tools, format_table, main, unique_tools


SAMPLE = """(synthetic)
(T01 rough mill)
T01 M06
G0 X0
T02 M06 (drill 6mm)
; T03 note on same style
T3 M06
T01 M06
M30
"""


class TestExtract(unittest.TestCase):
    def test_find_tools(self):
        hits = extract_tools(SAMPLE)
        tools = [h.tool for h in hits]
        self.assertEqual(tools, [1, 2, 3, 1])

    def test_comment_nearby(self):
        hits = extract_tools(SAMPLE)
        self.assertIn("rough", hits[0].comment.lower())
        self.assertIn("drill", hits[1].comment.lower())

    def test_unique(self):
        hits = unique_tools(extract_tools(SAMPLE))
        self.assertEqual([h.tool for h in hits], [1, 2, 3])

    def test_table(self):
        text = format_table(extract_tools(SAMPLE))
        self.assertIn("T1", text)
        self.assertIn("tool", text)


class TestCLI(unittest.TestCase):
    def test_demo(self):
        root = Path(__file__).resolve().parents[1]
        demo = root / "examples" / "synthetic_demo.nc"
        self.assertEqual(main([str(demo)]), 0)
        self.assertEqual(main([str(demo), "--all"]), 0)


if __name__ == "__main__":
    unittest.main()
