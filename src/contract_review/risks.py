"""Risk-clause detection with a transparent rule library.

Every rule is a set of regex patterns plus a plain-language
explanation. Matches are heuristic flags for human review only;
they are not legal conclusions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

LEVEL_ORDER = {"high": 0, "medium": 1, "low": 2}
LEVEL_LABELS = {"high": "高", "medium": "中", "low": "低"}


@dataclass(frozen=True)
class RiskRule:
    rule_id: str
    name: str
    level: str  # high / medium / low
    patterns: tuple[str, ...]
    explanation: str


@dataclass(frozen=True)
class RiskHit:
    rule_id: str
    name: str
    level: str
    clause_index: int
    matched_text: str
    explanation: str


RULES: tuple[RiskRule, ...] = (
    RiskRule(
        rule_id="unilateral_amendment",
        name="单方变更权",
        level="high",
        patterns=(
            r"(甲方|乙方|我方|本公司|平台|服务方|提供方)[^。；\n]{0,20}(有权|可)(随时|单方|自行)?(变更|修改|调整)(本|该)?(合同|协议|条款|价格|费用)",
            r"(unilaterally|at (its|our) sole discretion)[^.\n]{0,40}(amend|modify|change|revise)",
            r"reserve(s)? the right to (amend|modify|change)",
        ),
        explanation="一方可单方变更合同内容或价格，另一方缺乏协商与退出机制，需确认变更通知期与异议权。",
    ),
    RiskRule(
        rule_id="unlimited_liability",
        name="无限责任",
        level="high",
        patterns=(
            r"(承担|负)(全部|一切|所有)(损失|责任|赔偿)",
            r"(全部|一切|所有)(损失|损害)[^。；\n]{0,15}(承担|赔偿|负责)",
            r"对[^。；\n]{0,20}(全部|一切|所有)(损失|损害)",
            r"无限(连带)?责任",
            r"unlimited liability",
            r"liable for all (losses|damages)",
        ),
        explanation="责任范围未设上限，可能超出合同金额与可预见损失，需核对责任上限与除外情形。",
    ),
    RiskRule(
        rule_id="auto_renewal",
        name="自动续约",
        level="medium",
        patterns=(
            r"自动续(约|期|签)",
            r"期满[^。；\n]{0,30}自动(延长|延续)",
            r"automatically renew",
            r"auto-?renew",
        ),
        explanation="合同到期自动延续，需确认续约期限、涨价规则与提前终止的通知窗口，避免被动续约。",
    ),
    RiskRule(
        rule_id="excessive_penalty",
        name="过高违约金",
        level="high",
        patterns=(
            r"违约金[^。；\n]{0,30}?(\d+(?:\.\d+)?)\s*%",
            r"(\d+(?:\.\d+)?)\s*%[^。；\n]{0,20}?违约金",
            r"liquidated damages[^.\n]{0,30}?(\d+(?:\.\d+)?)\s*%",
        ),
        explanation="违约金比例偏高（超过合同金额 30% 的经验线），需核对计算基数与是否可调减。",
    ),
    RiskRule(
        rule_id="unilateral_termination",
        name="单方解除",
        level="medium",
        patterns=(
            r"(甲方|乙方|我方|本公司|平台|服务方|提供方)[^。；\n]{0,20}有权[^。；\n]{0,20}(解除|终止)(本|该)?(合同|协议)",
            r"随时(解除|终止)(本|该)?(合同|协议)",
            r"(may|can) terminate[^.\n]{0,40}at any time",
            r"terminate (this agreement|the contract) at (its|our) sole discretion",
        ),
        explanation="一方可单方解除合同，需确认解除条件是否对称、通知期多长、已付款项如何退还。",
    ),
    RiskRule(
        rule_id="unfavorable_jurisdiction",
        name="管辖地不利",
        level="medium",
        patterns=(
            r"(甲方|乙方|原告|起诉方|我方|本公司|平台)所在地(人民法院|法院|仲裁)",
            r"提交[^。；\n]{0,20}(甲方|乙方|原告)所在地",
            r"jurisdiction of the courts? of",
            r"governing law[^.\n]{0,40}jurisdiction",
        ),
        explanation="争议管辖约定在对方所在地，可能增加维权成本，需核对管辖地与自身所在地是否一致。",
    ),
    RiskRule(
        rule_id="rights_waiver",
        name="权利放弃",
        level="medium",
        patterns=(
            r"放弃[^。；\n]{0,20}(索赔|追偿|抗辩|诉权|权利)",
            r"不得(主张|提出)[^。；\n]{0,20}(异议|索赔|抗辩)",
            r"waives? (any|all) (right|claim)",
        ),
        explanation="条款要求放弃索赔、抗辩等权利，需确认放弃范围是否过宽、是否与强制性规定冲突。",
    ),
    RiskRule(
        rule_id="ip_full_transfer",
        name="知识产权全转让",
        level="medium",
        patterns=(
            r"(知识产权|著作权|专利权|全部权利)[^。；\n]{0,20}(归|属于)(甲方|乙方|委托方|平台)所有",
            r"all intellectual property[^.\n]{0,40}(belong|owned by|assign)",
            r"assign(s)? all (rights|intellectual property)",
        ),
        explanation="成果知识产权全部归对方，需确认转让范围、既有知识产权是否被一并带走、署名与后续使用权。",
    ),
    RiskRule(
        rule_id="non_compete",
        name="竞业限制",
        level="low",
        patterns=(
            r"竞业(限制|禁止)",
            r"不得[^。；\n]{0,20}(从事|经营)[^。；\n]{0,20}(同类|竞争)",
            r"non-?compete",
            r"shall not compete",
        ),
        explanation="存在竞业限制，需核对限制期限、地域、业务范围与是否有补偿金。",
    ),
)

_COMPILED: dict[str, tuple[re.Pattern[str], ...]] = {
    rule.rule_id: tuple(re.compile(p, re.IGNORECASE) for p in rule.patterns)
    for rule in RULES
}

# Experience threshold for the excessive-penalty rule: a liquidated
# damages percentage strictly above this value is flagged. A penalty
# percentage at or below the threshold is not flagged by that rule.
PENALTY_THRESHOLD_PERCENT = 30.0


def _penalty_hit(rule: RiskRule, text: str) -> str | None:
    for pattern in _COMPILED[rule.rule_id]:
        for match in pattern.finditer(text):
            try:
                value = float(match.group(1))
            except (IndexError, ValueError):
                continue
            if value > PENALTY_THRESHOLD_PERCENT:
                return match.group(0)
    return None


def scan_clause(clause_index: int, text: str) -> list[RiskHit]:
    """Scan one clause text and return all risk hits."""
    hits: list[RiskHit] = []
    for rule in RULES:
        if rule.rule_id == "excessive_penalty":
            matched = _penalty_hit(rule, text)
            if matched is not None:
                hits.append(
                    RiskHit(
                        rule_id=rule.rule_id,
                        name=rule.name,
                        level=rule.level,
                        clause_index=clause_index,
                        matched_text=matched.strip(),
                        explanation=rule.explanation,
                    )
                )
            continue
        for pattern in _COMPILED[rule.rule_id]:
            match = pattern.search(text)
            if match:
                hits.append(
                    RiskHit(
                        rule_id=rule.rule_id,
                        name=rule.name,
                        level=rule.level,
                        clause_index=clause_index,
                        matched_text=match.group(0).strip(),
                        explanation=rule.explanation,
                    )
                )
                break
    return hits


def scan_clauses(clauses) -> list[RiskHit]:
    """Scan an iterable of Clause objects; hits sorted by risk level."""
    all_hits: list[RiskHit] = []
    for clause in clauses:
        all_hits.extend(scan_clause(clause.index, clause.raw))
    all_hits.sort(key=lambda h: (LEVEL_ORDER[h.level], h.clause_index, h.rule_id))
    return all_hits
