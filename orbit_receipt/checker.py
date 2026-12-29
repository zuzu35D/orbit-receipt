"""Read-only Stellar payment receipt checking via Horizon."""

import json
import urllib.request
from decimal import Decimal, InvalidOperation

HORIZON = {
    "public": "https://horizon.stellar.org",
    "testnet": "https://horizon-testnet.stellar.org",
}


def _get_json(url):
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_transaction(tx_hash, network="public"):
    """Return (transaction, operations) for a hash from Horizon."""
    base = HORIZON[network]
    tx = _get_json(f"{base}/transactions/{tx_hash}")
    page = _get_json(f"{base}/transactions/{tx_hash}/operations?limit=200")
    operations = page.get("_embedded", {}).get("records", [])
    return tx, operations


def _asset_code(operation):
    if operation.get("asset_type") == "native":
        return "XLM"
    return operation.get("asset_code")


def _amount_matches(operation, expect_amount):
    if expect_amount is None:
        return True
    try:
        return Decimal(str(operation.get("amount"))) == Decimal(str(expect_amount))
    except InvalidOperation:
        return False


def evaluate(tx, operations, expect_memo=None, expect_to=None,
             expect_amount=None, expect_asset="XLM"):
    """Evaluate a Horizon transaction and its operations. Pure, no network."""
    reasons = []
    checks = {}

    checks["successful"] = bool(tx.get("successful"))
    if not checks["successful"]:
        reasons.append("transaction was not successful")

    memo = tx.get("memo")
    if expect_memo is None:
        checks["memo"] = True
    else:
        checks["memo"] = memo == expect_memo
        if not checks["memo"]:
            reasons.append(f"memo {memo!r} does not match expected {expect_memo!r}")

    payments = [op for op in operations if op.get("type") == "payment"]
    matching = [
        op for op in payments
        if (expect_to is None or op.get("to") == expect_to)
        and _amount_matches(op, expect_amount)
        and (expect_asset is None or _asset_code(op) == expect_asset)
    ]
    checks["payment"] = bool(matching)
    if not payments:
        reasons.append("no payment operation in transaction")
    elif not matching:
        seen = ", ".join(
            f"{op.get('amount')} {_asset_code(op)} to {op.get('to')}"
            for op in payments
        )
        reasons.append(
            "no payment matches expected recipient/amount/asset "
            f"({expect_amount} {expect_asset} to {expect_to}); saw: {seen}"
        )

    passed = all(checks.values())
    return {
        "result": "PASS" if passed else "FAIL",
        "passed": passed,
        "checks": checks,
        "reasons": reasons,
        "hash": tx.get("hash"),
        "ledger": tx.get("ledger"),
        "memo": memo,
        "payments": [
            {
                "to": op.get("to"),
                "amount": op.get("amount"),
                "asset": _asset_code(op),
            }
            for op in payments
        ],
    }


def check_payment(tx_hash, network="public", **expectations):
    """Fetch a transaction from Horizon and evaluate it."""
    tx, operations = fetch_transaction(tx_hash, network=network)
    result = evaluate(tx, operations, **expectations)
    result["network"] = network
    return result
