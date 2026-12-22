# EVAA Main Pool: broken deposit accounting (19 December 2026)

288 withdrawals corrupted the books; six loans followed in 72 seconds. An independent review from public data, with a read-only script that reproduces the on-chain evidence.

| | |
|---|---|
| What happened | Repeated tsTON deposits and withdrawals pushed the pool's recorded deposits towards zero, which inflated collateral. The attacker then borrowed the other assets |
| Loss | About $1.21 million (reported), including 796,299.64 USD₮ and 494,071.06 GRAM (measured) |
| Root cause | Per EVAA, a rollback error in the lending contract, missed by earlier audits |
| Not involved | Admin keys, price feeds and tsTON itself (per EVAA) |

- **[REPORT.md](REPORT.md)**: the full report, with timeline, evidence, root cause, findings and recommendations.
- **[evidence/](evidence/)**: the script's output (`evidence.json`, `run.log`).
- **[scripts/](scripts/)**: the script.

## Reproduce

Python 3.8 or later, standard library only. It takes about a minute.

```bash
python3 scripts/collect.py
```

The script only sends read requests to the public TON API. It signs and sends no transaction. Balances and other live values change over time, and free public nodes sometimes limit requests; if that happens, run it again.

## Notes

- The contract source was not reviewed, so the faulty line is not identified.
- Times are UTC. The report marks which facts were measured on-chain and which were only reported by others.
- No claim is made about the identity of any person behind any address.
