"""Clause classification by bilingual keyword rules.

Categories: 付款 (payment), 交付 (delivery), 违约 (breach),
保密 (confidentiality), 期限 (term), 其他 (other).
"""
from __future__ import annotations

from dataclasses import dataclass

CATEGORIES = ("付款", "交付", "违约", "保密", "期限", "其他")

# Keyword rules per category. English keywords are matched
# case-insensitively; Chinese keywords are matched as substrings.
_RULES: dict[str, tuple[str, ...]] = {
    "付款": (
        "付款", "支付", "价款", "费用", "发票", "结算", "定金", "尾款",
        "预付款", "租金", "报酬", "payment", "pay ", "invoice", "fee",
        "price", "deposit", "billing", "remuneration",
    ),
    "交付": (
        "交付", "交货", "验收", "发货", "履行", "服务内容", "工作成果",
        "delivery", "deliver", "acceptance", "shipment", "performance",
        "scope of work", "deliverable",
    ),
    "违约": (
        "违约", "违约金", "赔偿", "损失", "责任", "解除", "终止",
        "breach", "liquidated damages", "penalty", "liability",
        "compensation", "termination", "default",
    ),
    "保密": (
        "保密", "秘密", "机密", "不得披露", "商业秘密",
        "confidential", "non-disclosure", "nda", "proprietary information",
        "trade secret",
    ),
    "期限": (
        "期限", "生效", "有效期", "续约", "到期", "届满",
        "term", "effective date", "expir", "renewal", "duration",
        "commencement",
    ),
}


@dataclass(frozen=True)
class Classification:
    """Classification result for one clause."""

    category: str
    matched_keywords: tuple[str, ...]
    scores: dict[str, int]


def classify_clause(text: str) -> Classification:
    """Classify one clause text into a category.

    Scoring counts distinct keyword hits per category. Ties are
    broken by the fixed category order in CATEGORIES (earlier wins),
    which makes results deterministic. No hits -> 其他.
    """
    lowered = text.lower()
    scores: dict[str, int] = {}
    hits: dict[str, tuple[str, ...]] = {}
    for category, keywords in _RULES.items():
        matched = tuple(kw for kw in keywords if kw.lower() in lowered)
        hits[category] = matched
        scores[category] = len(matched)

    best = "其他"
    best_score = 0
    for category in CATEGORIES:
        if category == "其他":
            continue
        if scores[category] > best_score:
            best = category
            best_score = scores[category]

    return Classification(
        category=best,
        matched_keywords=hits.get(best, ()),
        scores=scores,
    )
