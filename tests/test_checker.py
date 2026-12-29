import unittest

from orbit_receipt.checker import evaluate

SELLER = "GDLGC6EIUDQZY52WZBTWZYLVH2UIGIVMJURDHWVUBGFTXYAHIZQ5UNTI"
EXPECT = dict(expect_memo="ORDER-42", expect_to=SELLER,
              expect_amount="10", expect_asset="XLM")


def tx(**overrides):
    base = {"successful": True, "memo": "ORDER-42", "hash": "abc", "ledger": 1}
    base.update(overrides)
    return base


def payment(**overrides):
    base = {"type": "payment", "to": SELLER, "amount": "10.0000000",
            "asset_type": "native"}
    base.update(overrides)
    return base


class EvaluateTests(unittest.TestCase):
    def test_pass(self):
        result = evaluate(tx(), [payment()], **EXPECT)
        self.assertTrue(result["passed"])
        self.assertEqual(result["result"], "PASS")

    def test_failed_transaction(self):
        result = evaluate(tx(successful=False), [payment()], **EXPECT)
        self.assertFalse(result["passed"])

    def test_memo_mismatch(self):
        result = evaluate(tx(memo="ORDER-41"), [payment()], **EXPECT)
        self.assertFalse(result["checks"]["memo"])

    def test_recipient_mismatch(self):
        result = evaluate(tx(), [payment(to="GOTHER")], **EXPECT)
        self.assertFalse(result["checks"]["payment"])

    def test_amount_mismatch(self):
        result = evaluate(tx(), [payment(amount="9.0000000")], **EXPECT)
        self.assertFalse(result["passed"])

    def test_asset_mismatch(self):
        op = payment(asset_type="credit_alphanum4", asset_code="USDC")
        result = evaluate(tx(), [op], **EXPECT)
        self.assertFalse(result["passed"])

    def test_no_payment_operation(self):
        result = evaluate(tx(), [{"type": "create_account"}], **EXPECT)
        self.assertFalse(result["passed"])
        self.assertIn("no payment operation", result["reasons"][0])


if __name__ == "__main__":
    unittest.main()
