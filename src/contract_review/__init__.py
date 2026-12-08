"""contract-review-assistant: rule-based contract clause screening.

This package performs preliminary, heuristic screening only. Its
output is not legal advice and must be reviewed by a qualified
lawyer before any signing decision.
"""
from .checklist import DISCLAIMER, generate_checklist
from .classifier import CATEGORIES, Classification, classify_clause
from .extract import (
    ExtractedInfo,
    extract_amounts,
    extract_dates,
    extract_durations,
    extract_info,
    extract_parties,
)
from .risks import RULES, RiskHit, RiskRule, scan_clause, scan_clauses
from .splitter import Clause, split_contract

__version__ = "0.1.0"

__all__ = [
    "CATEGORIES",
    "DISCLAIMER",
    "RULES",
    "Classification",
    "Clause",
    "ExtractedInfo",
    "RiskHit",
    "RiskRule",
    "__version__",
    "classify_clause",
    "extract_amounts",
    "extract_dates",
    "extract_durations",
    "extract_info",
    "extract_parties",
    "generate_checklist",
    "review_contract",
    "scan_clause",
    "scan_clauses",
    "split_contract",
]


def review_contract(text: str, title: str = "合同审阅清单") -> str:
    """Run the full pipeline and return a Markdown review checklist."""
    clauses = split_contract(text)
    hits = scan_clauses(clauses)
    info = extract_info(text)
    return generate_checklist(clauses, hits, info, title=title)
