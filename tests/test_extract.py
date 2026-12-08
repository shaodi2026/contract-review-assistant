import unittest

from contract_review.extract import (
    extract_amounts,
    extract_dates,
    extract_durations,
    extract_info,
    extract_parties,
)

TEXT = """软件服务合同
甲方：示例科技有限公司
乙方：演示信息技术有限公司
合同金额为人民币 120000 元，首付款 ¥36000，尾款 USD 5000。
签署日期：2026年3月1日，生效日期 2026-03-15。
服务期限为 12 个月，质保期 2 年，响应时间 3 天。
"""


class TestExtract(unittest.TestCase):
    def test_amounts(self):
        amounts = extract_amounts(TEXT)
        self.assertIn("人民币 120000 元", amounts)
        self.assertIn("¥36000", amounts)
        self.assertIn("USD 5000", amounts)

    def test_dates(self):
        dates = extract_dates(TEXT)
        self.assertIn("2026年3月1日", dates)
        self.assertIn("2026-03-15", dates)

    def test_parties(self):
        parties = extract_parties(TEXT)
        self.assertIn("甲方：示例科技有限公司", parties)
        self.assertIn("乙方：演示信息技术有限公司", parties)

    def test_durations(self):
        durations = extract_durations(TEXT)
        self.assertIn("12 个月", durations)
        self.assertIn("2 年", durations)
        self.assertIn("3 天", durations)

    def test_durations_exclude_date_fragments(self):
        durations = extract_durations("签署于 2026年3月1日，期限 12 个月。")
        self.assertIn("12 个月", durations)
        self.assertNotIn("2026年", durations)
        self.assertNotIn("3月", durations)

    def test_english_date_and_parties(self):
        text = "Party A: Acme Inc. Party B: Beta LLC. Signed on March 1, 2026."
        self.assertIn("March 1, 2026", extract_dates(text))
        parties = extract_parties(text)
        self.assertTrue(any("Acme" in p for p in parties))

    def test_no_duplicates(self):
        amounts = extract_amounts("金额 1000 元，另付 1000 元。")
        self.assertEqual(amounts.count("1000 元"), 1)

    def test_extract_info_bundles(self):
        info = extract_info(TEXT)
        self.assertTrue(info.amounts)
        self.assertTrue(info.dates)
        self.assertTrue(info.parties)
        self.assertTrue(info.durations)


if __name__ == "__main__":
    unittest.main()
