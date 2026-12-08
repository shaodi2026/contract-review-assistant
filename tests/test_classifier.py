import unittest

from contract_review.classifier import classify_clause


class TestClassifier(unittest.TestCase):
    def test_payment_chinese(self):
        result = classify_clause("甲方应在验收后支付合同价款，并开具发票完成结算。")
        self.assertEqual(result.category, "付款")

    def test_delivery_chinese(self):
        result = classify_clause("乙方应按期交付工作成果，配合甲方完成验收。")
        self.assertEqual(result.category, "交付")

    def test_breach_chinese(self):
        result = classify_clause("任何一方违约，应支付违约金并赔偿对方损失。")
        self.assertEqual(result.category, "违约")

    def test_confidentiality_chinese(self):
        result = classify_clause("双方对商业秘密负有保密义务，不得披露机密信息。")
        self.assertEqual(result.category, "保密")

    def test_term_chinese(self):
        result = classify_clause("本合同有效期为三年，自生效之日起算，到期续约另行协商。")
        self.assertEqual(result.category, "期限")

    def test_payment_english(self):
        result = classify_clause("The client shall make payment against each invoice.")
        self.assertEqual(result.category, "付款")

    def test_confidentiality_english(self):
        result = classify_clause("Each party agrees to protect confidential information under this NDA.")
        self.assertEqual(result.category, "保密")

    def test_other_when_no_keywords(self):
        result = classify_clause("本合同一式两份，双方各执一份。")
        self.assertEqual(result.category, "其他")
        self.assertEqual(result.matched_keywords, ())

    def test_matched_keywords_reported(self):
        result = classify_clause("付款与发票结算条款。")
        self.assertIn("付款", result.matched_keywords)
        self.assertGreaterEqual(result.scores["付款"], 3)


if __name__ == "__main__":
    unittest.main()
