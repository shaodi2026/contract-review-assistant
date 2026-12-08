"""Review-checklist generation (Markdown), sorted by risk level."""
from __future__ import annotations

from .classifier import classify_clause
from .extract import ExtractedInfo
from .risks import LEVEL_LABELS, LEVEL_ORDER, RiskHit
from .splitter import Clause

DISCLAIMER = (
    "免责声明：本工具输出仅为基于关键词与正则规则的初步筛查结果，"
    "非法律意见，不能替代律师的专业判断。所有标记条款均需由执业律师复核后"
    "再决定是否签署或修改。"
)

CHECKBOX = "- [ ]"


def _section(title, items):
    lines = ["## " + title, ""]
    if items:
        lines.extend("- " + item for item in items)
    else:
        lines.append("- （未检出）")
    lines.append("")
    return lines


def generate_checklist(clauses, hits, info, title="合同审阅清单"):
    """Build a Markdown review checklist sorted by risk level."""
    ordered = sorted(hits, key=lambda h: (LEVEL_ORDER[h.level], h.clause_index))
    headings = {c.index: c.heading for c in clauses}
    lines = ["# " + title, "", DISCLAIMER, ""]
    lines += _section("合同主体", info.parties)
    lines += _section("关键金额", info.amounts)
    lines += _section("关键日期", info.dates)
    lines += _section("期限表述", info.durations)
    lines.append("## 条款分类一览")
    lines.append("")
    if clauses:
        for clause in clauses:
            category = classify_clause(clause.raw).category
            lines.append(f"- 第 {clause.index} 条「{clause.heading}」：{category}")
    else:
        lines.append("- （无条款）")
    lines.append("")
    lines.append("## 待复核清单（按风险排序）")
    lines.append("")
    if ordered:
        for hit in ordered:
            heading = headings.get(hit.clause_index, "")
            lines.append(
                f"{CHECKBOX} 【{LEVEL_LABELS[hit.level]}风险】{hit.name}"
                f"（第 {hit.clause_index} 条「{heading}」）"
            )
            lines.append(f"  - 命中文本：{hit.matched_text}")
            lines.append(f"  - 复核要点：{hit.explanation}")
    else:
        lines.append(f"{CHECKBOX} 未命中已知风险规则，仍建议通读全文并由律师复核。")
    lines.append("")
    lines.append("## 复核完成确认")
    lines.append("")
    lines.append(f"{CHECKBOX} 已通读全部条款")
    lines.append(f"{CHECKBOX} 已核对金额、日期与期限")
    lines.append(f"{CHECKBOX} 已由执业律师复核风险条款")
    lines.append("")
    return "\n".join(lines)
