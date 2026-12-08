import unittest

from contract_review import review_contract
from contract_review.checklist import DISCLAIMER, generate_checklist
from contract_review.extract import extract_info
from contract_review.risks import scan_clauses
from contract_review.splitter import split_contract

CONTRACT = """服务合同
甲方：示例科技有限公司
乙方：演示信息技术有限公司

第一条 付款
合同金额人民币 80000 元，甲方于 2026年3月1日 前支付。

第二条 变更与责任
甲方有权随时变更本合同条款。乙方对甲方的全部损失承担责任。

第三条 续约
本合同期限 12 个月，期满自动续约。
"""

CHECKBOX = "- " + chr(91) + " " + chr(93)


class TestChecklist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        clauses = split_contract(CONTRACT)
        cls.markdown = generate_checklist(
            clauses, scan_clauses(clauses), extract_info(CONTRACT)
        )

    def test_disclaimer_present(self):
        self.assertIn("非法律意见", self.markdown)
        self.assertIn("律师复核", self.markdown)
        self.assertIn(DISCLAIMER, self.markdown)

    def test_sections_present(self):
        for heading in ("合同主体", "关键金额", "关键日期", "条款分类一览", "待复核清单"):
            self.assertIn(heading, self.markdown)

    def test_high_risk_listed_before_medium(self):
        high_pos = self.markdown.index("【高风险】")
        medium_pos = self.markdown.index("【中风险】")
        self.assertLess(high_pos, medium_pos)

    def test_extracted_values_in_output(self):
        self.assertIn("示例科技有限公司", self.markdown)
        self.assertIn("80000", self.markdown)
        self.assertIn("2026年3月1日", self.markdown)

    def test_checkboxes_present(self):
        self.assertIn(CHECKBOX, self.markdown)

    def test_review_contract_end_to_end(self):
        output = review_contract(CONTRACT)
        self.assertIn("# 合同审阅清单", output)
        self.assertIn("单方变更权", output)
        self.assertIn("自动续约", output)

    def test_clean_contract_still_advises_lawyer(self):
        output = review_contract("第一条 总则\n双方友好协商履行本合同。")
        self.assertIn("未命中已知风险规则", output)
        self.assertIn("律师复核", output)


if __name__ == "__main__":
    unittest.main()
