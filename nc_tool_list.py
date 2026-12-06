#!/usr/bin/env python3
"""Extract T-codes and nearby comments from a Fanuc-style NC text file."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

T_WORD = re.compile(r"\bT0*(\d+)\b", re.IGNORECASE)
COMMENT_PAREN = re.compile(r"\(([^)]*)\)")
COMMENT_SEMI = re.compile(r";(.*)$")


@dataclass
class ToolHit:
    tool: int
    line_no: int
    line: str
    comment: str


def extract_comments(line: str) -> str:
    parts: List[str] = []
    for m in COMMENT_PAREN.finditer(line):
        parts.append(m.group(1).strip())
    m = COMMENT_SEMI.search(line)
    if m:
        parts.append(m.group(1).strip())
    return " | ".join(p for p in parts if p)


def extract_tools(text: str) -> List[ToolHit]:
    """
    Find T-codes; attach comments on the same line, else the previous
    non-empty comment-only hint if present on the immediately previous line.
    """
    lines = text.splitlines()
    hits: List[ToolHit] = []
    prev_comment = ""
    seen_order: List[int] = []
    first_index = {}

    for i, raw in enumerate(lines, start=1):
        comment = extract_comments(raw)
        code_only = COMMENT_PAREN.sub(" ", raw)
        code_only = COMMENT_SEMI.sub(" ", code_only)
        tools = [int(m.group(1)) for m in T_WORD.finditer(code_only)]

        if tools:
            for t in tools:
                note = comment or prev_comment
                hits.append(
                    ToolHit(tool=t, line_no=i, line=raw.strip(), comment=note)
                )
                if t not in first_index:
                    first_index[t] = len(hits) - 1
                    seen_order.append(t)
            prev_comment = ""
        else:
            if comment and not code_only.strip():
                prev_comment = comment
            elif comment:
                prev_comment = comment
            else:
                # blank / pure code without T: keep prev_comment only for next line
                if raw.strip() == "":
                    pass
                else:
                    prev_comment = ""

    return hits


def unique_tools(hits: List[ToolHit]) -> List[ToolHit]:
    """First occurrence of each tool number, preserving order."""
    seen = set()
    out: List[ToolHit] = []
    for h in hits:
        if h.tool in seen:
            continue
        seen.add(h.tool)
        out.append(h)
    return out


def format_table(hits: List[ToolHit], unique: bool = True) -> str:
    rows = unique_tools(hits) if unique else hits
    if not rows:
        return "tool\tline\tcomment\n(none)"
    lines = ["tool\tline\tcomment\tsource_line"]
    for h in rows:
        lines.append(
            f"T{h.tool}\t{h.line_no}\t{h.comment or '-'}\t{h.line}"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="nc-tool-list",
        description=(
            "Extract T-codes and nearby comments from Fanuc-style NC text. "
            "Not a complete CAM tool list and not machine-ready."
        ),
    )
    p.add_argument("input", help="Input NC file path")
    p.add_argument(
        "--all",
        action="store_true",
        help="List every T occurrence (default: first of each tool number)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        path = Path(args.input)
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = extract_tools(text)
        print(format_table(hits, unique=not args.all))
        print(
            "\nnote: text extract only — not a complete CAM tool list, "
            "not machine-ready"
        )
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
