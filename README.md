# OrbitReceipt

Verify a Stellar payment in one command: successful, memo matches, recipient and amount right — PASS/FAIL, read-only, no secret key.

OrbitReceipt checks a Stellar transaction through Horizon. It confirms the transaction succeeded, the memo matches what you expect, and a single payment operation pays the expected recipient the expected amount of the expected asset. It never asks for a secret key and never submits anything.

## Try it

```bash
python -m orbit_receipt 259ac7173a13450bacd6d6561570c09ff6ca32fc6993e1d38b59024cc0e78343 --network testnet --expect-memo ORDER-42 --expect-to GDLGC6EIUDQZY52WZBTWZYLVH2UIGIVMJURDHWVUBGFTXYAHIZQ5UNTI --expect-amount 10 --expect-asset XLM
```

That proof transaction is in ledger 6497462: 10 XLM, memo `ORDER-42`, to the seller account above. Expected output: `PASS`.

Add `--json` for machine-readable output. Exit code is `0` on PASS, `1` on FAIL and `2` if the transaction cannot be fetched.

## Options

- `tx_hash` — transaction hash to check (positional)
- `--network` — `public` (default) or `testnet`
- `--expect-memo` — memo the transaction must carry
- `--expect-to` — recipient account a payment operation must pay
- `--expect-amount` — amount that payment must send, e.g. `10` or `10.5`
- `--expect-asset` — asset code, default `XLM` (native)
- `--json` — print the full result as JSON

## Tests

```bash
python -m unittest discover -s tests -v
```

No dependencies beyond the Python 3 standard library.

## Licence

MIT — see [LICENSE](LICENSE).
