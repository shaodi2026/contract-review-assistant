"""Contract clause splitting.

Splits raw contract text into clauses using numbered headings
(Chinese and English conventions) with a paragraph fallback.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Clause:
    """One contract clause."""

    index: int  # 1-based position in the contract
    heading: str  # heading line or synthesized label
    body: str  # clause text without the heading line
    raw: str  # original text of the clause (heading + body)


_HEADING_PATTERNS = [
    # 第一条 / 第 12 条 / 第十二条
    re.compile(r"^第\s*[0-9一二三四五六七八九十百千]+\s*条\b.*$"),
    # Article 3 / ARTICLE 3 / Section 2.1 / Clause 4
    re.compile(r"^(Article|ARTICLE|Section|SECTION|Clause|CLAUSE)\s+\d+(\.\d+)*\b.*$"),
    # 1. / 1.1 / 12.3.4 followed by a space or CJK char
    re.compile(r"^\d+(\.\d+){0,3}[.、\s]\s*\S.*$"),
    # 一、 / 二、 / 十一、
    re.compile(r"^[一二三四五六七八九十百]+、.*$"),
    # （一） / (1) / （1）
    re.compile(r"^[（(][0-9一二三四五六七八九十]+[）)].*$"),
]


def _is_heading(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    # A bare number with nothing after it is not a heading.
    if re.fullmatch(r"\d+(\.\d+)*[.、]?", stripped):
        return False
    return any(p.match(stripped) for p in _HEADING_PATTERNS)


def split_contract(text: str) -> list[Clause]:
    """Split contract text into clauses.

    Numbered heading lines start a new clause. Text before the first
    heading becomes a preamble clause when non-empty. If no headings
    are found at all, blank-line-separated paragraphs are used.
    """
    if not text or not text.strip():
        return []

    lines = text.splitlines()
    blocks: list[tuple[str, list[str]]] = []  # (heading, body lines)
    current_heading: str | None = None
    current_body: list[str] = []

    def flush() -> None:
        if current_heading is not None or any(ln.strip() for ln in current_body):
            blocks.append((current_heading or "", list(current_body)))

    for line in lines:
        if _is_heading(line):
            flush()
            current_heading = line.strip()
            current_body = []
        else:
            current_body.append(line)
    flush()

    # Fallback: no headings detected -> paragraph split.
    if len(blocks) == 1 and blocks[0][0] == "":
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        if len(paragraphs) > 1:
            return [
                Clause(index=i + 1, heading=f"段落 {i + 1}", body=p, raw=p)
                for i, p in enumerate(paragraphs)
            ]

    clauses: list[Clause] = []
    for heading, body_lines in blocks:
        body = "\n".join(body_lines).strip()
        if not heading and not body:
            continue
        label = heading if heading else "前言"
        raw = (heading + "\n" + body).strip() if heading else body
        clauses.append(
            Clause(index=len(clauses) + 1, heading=label, body=body, raw=raw)
        )
    return clauses
