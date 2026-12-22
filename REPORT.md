# EVAA Main Pool: broken deposit accounting (19 December 2026)

Independent review from public data. Times are UTC. "Measured" means read from the chain by the script in this repository; "reported" means taken from a source in section 9.

## 1. Summary

EVAA is a lending protocol on TON. On 19 December 2026 an attacker corrupted the Main Pool's record of tsTON deposits, which made a small tsTON position look enormous, and then borrowed the pool's other assets in **72 seconds**.

EVAA puts the loss at about $1.21 million. It says no admin key was stolen, price feeds were correct and tsTON itself was not at fault. The flaw was in EVAA's lending contract, and earlier audits had missed it.

| | |
|---|---|
| Severity | Critical |
| Loss | About $1.21 million (reported); asset amounts measured below |
| Class | Accounting error in rollback handling, leading to collateral inflation |
| Pool | `EQC8rUZqR_pWV1BylWUlPNBzyiTYVoBEmQkMIQDZXICfnuRr` |
| Status | All EVAA pools paused (reported) |

## 2. Timeline

| Time | Event |
|---|---|
| 04:08:05 | Account A deposits 100 tsTON |
| 04:11:32 and 04:29:16 | Two trial rounds: 8,000 tsTON in and out within one event |
| 04:34:20 to 05:14:10 | 26 events in which Account A withdraws about 9,748 tsTON eleven or twelve times each |
| 05:25:27 | Account B withdraws 18.29 tsTON |
| **05:29:25 to 05:30:37** | **Account B borrows six assets** |
| 06:51 | Main Pool paused (reported) |

Account A is `0:1ab4856b75070f1c4bc17b91138ca4d46acad0de6b7208b7421e38a4ce5e1074`. Account B is `0:7f8c94a217672f63fdaaea896bc6787cd53567333b9b17956a73275eafff4ef5`.

## 3. What was borrowed

All measured.

| Time | Asset | Amount |
|---|---|---:|
| 05:29:25 | USD₮ | 796,299.643339 |
| 05:29:37 | GRAM (formerly TON) | 494,071.061282 |
| 05:29:47 | tsUSDe | 28,736.247936 |
| 05:30:00 | stGRAM | 3,080.280441 |
| 05:30:11 | jUSDT | 1,115.406752 |
| 05:30:37 | jUSDC | 193.470946 |

## 4. How it worked

**What the chain shows.** Account A made **288 withdrawals** of about 9,748 tsTON. Added up, 2,833,935 tsTON left the pool for Account A and 2,836,649 tsTON came back. The two totals are almost equal, so this phase did not steal tsTON. Its effect was on the pool's books: the same tokens went round again and again while the recorded totals drifted away from the real balance.

**What EVAA explains (reported).**

1. A rollback error left one sub-account with a debt that did not exist.
2. Repeating the operation through several sub-accounts pushed the pool's recorded tsTON deposits to zero or below.
3. With almost no recorded deposits, the interest and share calculation broke, and 100 tsTON was valued as about 2.2 million tsTON.
4. The attacker borrowed real assets against that value.

TON contracts call each other with asynchronous messages. An operation that spans several contracts can fail halfway, and the contract must then undo exactly what it recorded. Undoing too much or too little, repeated hundreds of times, turns a small error into a large one.

We have not read the pool's code and have not reproduced the error. The explanation in this section is EVAA's; the token movements are ours, and they fit it.

## 5. Findings

| # | Severity | Finding |
|---|---|---|
| 1 | Critical | A failed operation did not restore the books exactly |
| 2 | Critical | The share calculation had no floor, so recorded deposits near zero produced an unlimited value |
| 3 | High | No check that recorded deposits match the pool's actual tsTON balance |
| 4 | High | A position could grow by a factor of about 22,000 and be borrowed against at once |
| 5 | Medium | 40 minutes of repeated large withdrawals by one account triggered no pause |

## 6. Response

The pause came 81 minutes after the last borrow (reported). Automatic detection would have had a clear signal: 26 near-identical events, 288 withdrawals and one account, starting 55 minutes before the first loan.

## 7. Recommendations

1. Make every rollback restore a saved snapshot, rather than applying a calculated reverse change.
2. After each operation, require that recorded deposits minus recorded debts agree with the actual balance within a small tolerance, and stop if they do not.
3. Set a minimum for total deposits in the share calculation, as is now standard practice for vaults.
4. Limit how quickly a position's collateral value can rise, and delay borrowing against sudden increases.
5. Test every asynchronous path with failures injected at each step, and repeat each case hundreds of times.
6. Add a borrow cap per account per hour, and an automatic pause.

## 8. Limits of this review

- We did not review the contract source, so the exact faulty line is not identified here.
- EVAA's post-mortem was read through PANews and Trend & Ticker, not in the original.
- Only movements between the pool and the two accounts were analysed. The later route of the funds was not traced.
- No claim is made about who controls any address.

## 9. Sources

- EVAA, <https://x.com/evaaprotocol/status/2134286122305925238> (listed by other sources; not opened directly)
- PANews, <https://www.panews.io/articles/01a28e9c-c4e1-7204-a2e7-7519403b6ddf>
- Trend & Ticker, <https://trendandticker.com/news/technology/2026-12-20/evaa-main-pool-exploit-1-21-million-all-pools-paused>
- DefiLlama hacks list, <https://defillama.com/hacks>
- TON API, <https://tonapi.io>
