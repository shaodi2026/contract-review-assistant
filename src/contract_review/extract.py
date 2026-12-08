"""Key-information extraction: amounts, dates, parties, durations."""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class ExtractedInfo:
    amounts: list[str] = field(default_factory=list)
    dates: list[str] = field(default_factory=list)
    parties: list[str] = field(default_factory=list)
    durations: list[str] = field(default_factory=list)


_AMOUNT_PATTERNS = (
    # ¥1,000 / ￥1000 / $1,000.50 / €500
    re.compile(r"[¥￥$€£]\s?\d[\d,]*(?:\.\d+)?"),
    # 人民币1000元 / 1000元 / 1000万元 / 1000 USD / USD 1000
    re.compile(r"(?:人民币\s*)?\d[\d,]*(?:\.\d+)?\s*(?:万元|元|美元|欧元|港元)"),
    re.compile(r"(?:USD|CNY|RMB|EUR|HKD)\s?\d[\d,]*(?:\.\d+)?", re.IGNORECASE),
    re.compile(r"\d[\d,]*(?:\.\d+)?\s*(?:USD|CNY|RMB|EUR|HKD)\b", re.IGNORECASE),
    # 壹万元 / 拾万元 (simple Chinese-numeral amounts ending in 元)
    re.compile(r"[壹贰叁肆伍陆柒捌玖拾佰仟万亿]{1,12}元"),
)

_DATE_PATTERNS = (
    re.compile(r"\d{4}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日"),
    re.compile(r"\d{4}[-/]\d{1,2}[-/]\d{1,2}"),
    re.compile(
        r"(?:January|February|March|April|May|June|July|August|September|"
        r"October|November|December)\s+\d{1,2},\s*\d{4}",
        re.IGNORECASE,
    ),
    re.compile(
        r"\d{1,2}\s+(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+\d{4}",
        re.IGNORECASE,
    ),
)

_PARTY_PATTERNS = (
    # 甲方：某某有限公司 / 甲方（某某公司）
    re.compile(r"(甲方|乙方|丙方|委托方|受托方|买方|卖方|出租方|承租方|服务方|客户)\s*[：:（(]\s*([^\s，。；;）)]{2,40})"),
    # Party A: Acme Inc. / Party B (Beta LLC)
    re.compile(r"(Party\s*[AB])\s*[：:（(]\s*([^，。；;）)\n]{2,60})", re.IGNORECASE),
    # between Acme Inc. and Beta LLC
    re.compile(r"between\s+([A-Z][^,\n]{2,60}?)\s+and\s+([A-Z][^,\n]{2,60})", re.IGNORECASE),
)

_DURATION_PATTERNS = (
    re.compile(r"\d+\s*(?:年|个月|月|周|天|日)"),
    re.compile(r"\d+\s*(?:years?|months?|weeks?|days?)\b", re.IGNORECASE),
    re.compile(r"[一二三四五六七八九十]+\s*(?:年|个月)"),
)


def _unique_in_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        key = re.sub(r"\s+", " ", value.strip())
        if key and key not in seen:
            seen.add(key)
            result.append(key)
    return result


def extract_amounts(text: str) -> list[str]:
    found: list[str] = []
    for pattern in _AMOUNT_PATTERNS:
        found.extend(m.group(0) for m in pattern.finditer(text))
    return _unique_in_order(found)


def extract_dates(text: str) -> list[str]:
    found: list[str] = []
    for pattern in _DATE_PATTERNS:
        found.extend(m.group(0) for m in pattern.finditer(text))
    return _unique_in_order(found)


def extract_parties(text: str) -> list[str]:
    found: list[str] = []
    for pattern in _PARTY_PATTERNS:
        for match in pattern.finditer(text):
            if match.lastindex and match.lastindex >= 2:
                label = match.group(1).strip()
                name = match.group(2).strip(" ：:（()）")
                if label.lower() == "between" or label.lower().startswith("between"):
                    found.append(match.group(1).strip())
                    found.append(match.group(2).strip())
                else:
                    found.append(f"{label}：{name}")
            else:
                found.append(match.group(0).strip())
    return _unique_in_order(found)


def extract_durations(text: str) -> list[str]:
    # Remove full dates first so their year/month/day fragments are
    # not mistaken for durations (e.g. "2026年3月1日" -> no hits).
    cleaned = text
    for pattern in _DATE_PATTERNS:
        cleaned = pattern.sub(" ", cleaned)
    found: list[str] = []
    for pattern in _DURATION_PATTERNS:
        found.extend(m.group(0) for m in pattern.finditer(cleaned))
    return _unique_in_order(found)


def extract_info(text: str) -> ExtractedInfo:
    """Extract all key information from contract text."""
    return ExtractedInfo(
        amounts=extract_amounts(text),
        dates=extract_dates(text),
        parties=extract_parties(text),
        durations=extract_durations(text),
    )
