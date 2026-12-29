"""Command line interface: python -m orbit_receipt <tx_hash> [options]."""

import argparse
import json
import sys
import urllib.error

from .checker import HORIZON, check_payment


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="orbit-receipt",
        description="Verify a Stellar payment: successful, memo, recipient, amount.",
    )
    parser.add_argument("tx_hash", help="transaction hash to check")
    parser.add_argument("--network", choices=sorted(HORIZON), default="public")
    parser.add_argument("--expect-memo", default=None)
    parser.add_argument("--expect-to", default=None)
    parser.add_argument("--expect-amount", default=None)
    parser.add_argument("--expect-asset", default="XLM")
    parser.add_argument("--json", action="store_true", help="print JSON result")
    args = parser.parse_args(argv)

    try:
        result = check_payment(
            args.tx_hash,
            network=args.network,
            expect_memo=args.expect_memo,
            expect_to=args.expect_to,
            expect_amount=args.expect_amount,
            expect_asset=args.expect_asset,
        )
    except (urllib.error.URLError, KeyError, ValueError) as error:
        print(f"ERROR: could not fetch transaction: {error}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result["result"])
        for reason in result["reasons"]:
            print(f"- {reason}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
