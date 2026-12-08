"""Demo: run the full contract-review pipeline on a sample contract.

Usage (from the repository root):
    PYTHONPATH=src python3 examples/demo.py

The sample contract below is fictional and contains deliberately
planted risk clauses so the screening output is easy to inspect.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from contract_review import review_contract  # noqa: E402

SAMPLE_CONTRACT = """软件开发服务合同
甲方：示例科技有限公司
乙方：演示信息技术有限公司

第一条 服务内容
乙方应按照需求文档交付软件系统，交付后甲方在十个工作日内完成验收。

第二条 付款方式
合同金额为人民币 120000 元。甲方于 2026年3月1日 前支付首付款 ¥36000，验收通过后支付尾款。

第三条 合同变更
甲方有权随时变更本合同条款及服务费用，乙方应无条件配合。

第四条 违约责任
乙方逾期交付的，应支付合同金额 50% 的违约金，并对甲方的全部损失承担责任。

第五条 期限与续约
本合同期限为 12 个月，自 2026-03-15 生效，期满后自动续约一年。

第六条 保密
双方对商业秘密负有保密义务，未经对方书面同意不得披露。

第七条 争议解决
因本合同产生的争议，应提交甲方所在地人民法院诉讼解决。
"""


def main() -> None:
    print(review_contract(SAMPLE_CONTRACT))


if __name__ == "__main__":
    main()
