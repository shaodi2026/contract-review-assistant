import unittest

from contract_review.splitter import split_contract

SAMPLE = """软件服务合同
甲方：示例科技有限公司
乙方：演示信息技术有限公司

第一条 服务内容
乙方应按照约定交付软件系统并完成验收。

第二条 付款方式
甲方应在验收后三十日内支付合同价款。

Article 3 Confidentiality
Both parties shall keep confidential information secret.
"""


class TestSplitter(unittest.TestCase):
    def test_numbered_clauses(self):
        clauses = split_contract(SAMPLE)
        headings = [c.heading for c in clauses]
        self.assertTrue(any(h.startswith("第一条") for h in headings))
        self.assertTrue(any(h.startswith("第二条") for h in headings))
        self.assertTrue(any(h.startswith("Article 3") for h in headings))

    def test_preamble_kept(self):
        clauses = split_contract(SAMPLE)
        self.assertEqual(clauses[0].heading, "前言")
        self.assertIn("软件服务合同", clauses[0].raw)

    def test_indices_are_sequential(self):
        clauses = split_contract(SAMPLE)
        self.assertEqual([c.index for c in clauses], list(range(1, len(clauses) + 1)))

    def test_paragraph_fallback(self):
        text = "第一段内容，说明背景。\n\n第二段内容，说明义务。\n\n第三段内容，说明期限。"
        clauses = split_contract(text)
        self.assertEqual(len(clauses), 3)
        self.assertIn("第二段", clauses[1].body)

    def test_empty_text(self):
        self.assertEqual(split_contract(""), [])
        self.assertEqual(split_contract("   \n  "), [])

    def test_numeric_heading(self):
        text = "1. 总则\n本合同自签署之日起生效。\n\n1.1 解释\n标题仅为方便阅读。"
        clauses = split_contract(text)
        self.assertEqual(len(clauses), 2)
        self.assertTrue(clauses[1].heading.startswith("1.1"))


if __name__ == "__main__":
    unittest.main()
