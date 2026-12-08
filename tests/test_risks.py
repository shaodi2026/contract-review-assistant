import unittest

from contract_review.risks import scan_clause, scan_clauses
from contract_review.splitter import split_contract

# Known-truth fixture: each clause below is constructed to contain
# exactly the risk named in the test.
RISKY_CONTRACT = """第一条 变更
甲方有权随时变更本合同条款，乙方应无条件配合。

第二条 责任
乙方对甲方的全部损失承担责任。

第三条 续约
本合同期满后自动续约一年。

第四条 违约金
乙方逾期交付的，应支付合同金额 50% 的违约金。

第五条 解除
甲方有权随时解除本合同，无需说明理由。

第六条 管辖
争议应提交甲方所在地人民法院诉讼解决。

第七条 正常付款
甲方应在验收后三十日内支付价款，逾期按日万分之五计息。
"""


def rule_ids(hits):
    return {h.rule_id for h in hits}


class TestRisksKnownTruth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clauses = split_contract(RISKY_CONTRACT)
        cls.hits = scan_clauses(cls.clauses)

    def test_unilateral_amendment_hit(self):
        self.assertIn("unilateral_amendment", rule_ids(self.hits))

    def test_unlimited_liability_hit(self):
        self.assertIn("unlimited_liability", rule_ids(self.hits))

    def test_auto_renewal_hit(self):
        self.assertIn("auto_renewal", rule_ids(self.hits))

    def test_excessive_penalty_hit_at_50_percent(self):
        penalty = [h for h in self.hits if h.rule_id == "excessive_penalty"]
        self.assertEqual(len(penalty), 1)
        self.assertEqual(penalty[0].level, "high")
        self.assertIn("50%", penalty[0].matched_text)

    def test_unilateral_termination_hit(self):
        self.assertIn("unilateral_termination", rule_ids(self.hits))

    def test_unfavorable_jurisdiction_hit(self):
        self.assertIn("unfavorable_jurisdiction", rule_ids(self.hits))

    def test_normal_clause_has_no_hits(self):
        normal = [h for h in self.hits if h.clause_index == self.clauses[-1].index]
        self.assertEqual(normal, [])

    def test_hits_sorted_high_first(self):
        levels = [h.level for h in self.hits]
        self.assertEqual(levels[0], "high")
        order = {"high": 0, "medium": 1, "low": 2}
        self.assertEqual(levels, sorted(levels, key=lambda lv: order[lv]))

    def test_every_hit_has_explanation(self):
        for hit in self.hits:
            self.assertTrue(hit.explanation.strip())
            self.assertTrue(hit.matched_text.strip())


class TestPenaltyThreshold(unittest.TestCase):
    def test_20_percent_not_flagged(self):
        hits = scan_clause(1, "逾期交付的，应支付合同金额 20% 的违约金。")
        self.assertNotIn("excessive_penalty", rule_ids(hits))

    def test_30_percent_boundary_not_flagged(self):
        hits = scan_clause(1, "违约方应支付合同金额 30% 的违约金。")
        self.assertNotIn("excessive_penalty", rule_ids(hits))

    def test_31_percent_flagged(self):
        hits = scan_clause(1, "违约方应支付合同金额 31% 的违约金。")
        self.assertIn("excessive_penalty", rule_ids(hits))

    def test_english_rules(self):
        hits = scan_clause(1, "This agreement shall automatically renew for one year.")
        self.assertIn("auto_renewal", rule_ids(hits))
        hits = scan_clause(2, "The vendor accepts unlimited liability for all losses.")
        self.assertIn("unlimited_liability", rule_ids(hits))

    def test_clean_text_no_hits(self):
        hits = scan_clause(1, "双方应本着诚信原则履行本合同，争议优先协商解决。")
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
