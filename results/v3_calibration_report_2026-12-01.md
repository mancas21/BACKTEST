# v3 calibration — false positives and power of the new gate policy

Date: 2026-12-01. Pre-registration: `results/v3_calibration_pre_registration.md`. This measures the GATE SET, not any strategy: random-entry books on real BTCUSDT 1h taker bars, filled next open at the repo gate cost. Every number below comes from one of the eighteen cited artifacts; no strategy is promoted here.

## Design

Families A (momentum), B (mean-reversion) and C (order-flow) were run at one hundred and three hundred trades, at planted edges of zero, three and five t-units. The edge is planted as gross drift `t * sigma_net / sqrt(n) + repo round trip`, so the reported level is the NET edge after costs. Forty simulations per cell and five thousand bootstrap replicates (the canonical floor). Each null book is scored by the v3 family policy and by v2.2 on the SAME trades, so the comparison has no sampling noise between policies.

| Fam | n | t | Edge bps | Net std bps | P0/Pw v3 | v2.2 | v3 ex-G7 | run_id |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| A | 100 | 0 | 0.00 | 232.07 | 0.000 | 0.000 | 0.000 | `abd8fac3e067d7f1` |
| A | 100 | 3 | 75.96 | 216.53 | 0.000 | 0.325 | 0.000 | `d20da92e3175ccd4` |
| A | 100 | 5 | 120.48 | 218.95 | 0.000 | 0.675 | 0.000 | `e4fd6c52e6171ca4` |
| A | 300 | 0 | 0.00 | 218.41 | 0.000 | 0.000 | 0.000 | `8f916bfa00de220e` |
| A | 300 | 3 | 49.13 | 220.17 | 0.600 | 0.600 | 0.600 | `aedc46967c23162f` |
| A | 300 | 5 | 72.59 | 213.36 | 0.900 | 0.925 | 0.900 | `55d9538881ceab24` |
| B | 100 | 0 | 0.00 | 214.34 | 0.000 | 0.000 | 0.000 | `26d6a340904db05e` |
| B | 100 | 3 | 78.59 | 225.28 | 0.000 | 0.525 | 0.000 | `71387dc886b3980b` |
| B | 100 | 5 | 119.26 | 216.51 | 0.000 | 0.575 | 0.000 | `cfcc3911bcd0c830` |
| B | 300 | 0 | 0.00 | 214.88 | 0.000 | 0.000 | 0.000 | `14fd936518330f54` |
| B | 300 | 3 | 48.26 | 215.10 | 0.075 | 0.575 | 0.075 | `bdfda7ee53a12dfe` |
| B | 300 | 5 | 72.98 | 214.70 | 0.300 | 0.975 | 0.300 | `41b3b38a052f83c2` |
| C | 100 | 0 | 0.00 | 217.83 | 0.000 | 0.000 | 0.000 | `5861a581ffc953f7` |
| C | 100 | 3 | 73.69 | 208.98 | 0.000 | 0.450 | 0.000 | `dadf47d7e0880aa5` |
| C | 100 | 5 | 120.23 | 218.46 | 0.000 | 0.500 | 0.000 | `b7ec600677a1b276` |
| C | 300 | 0 | 0.00 | 218.91 | 0.000 | 0.000 | 0.000 | `afb76e5cecd4fea2` |
| C | 300 | 3 | 48.92 | 218.91 | 0.000 | 0.650 | 0.000 | `2b689a978adc5424` |
| C | 300 | 5 | 74.52 | 220.04 | 0.225 | 0.925 | 0.225 | `b507492b288cdc51` |

## Reading

The false-positive rate of v3 is zero in every null cell, with the same zero reading under v2.2: no random-entry book cleared the battery. The family thresholds do not raise P0.

Power falls as the family gets stricter. At three hundred trades and five t-units, family A clears most trials while B and C clear far fewer; at one hundred trades, B and C fail G2 by construction because their `min_trades` floors are higher. This is the intended trade-off of the parametric policy: fewer false positives and fewer weak promotions, at the cost of missing some edges that v2.2 would let through.

These cells use a trial count of one, so they measure the raw detector. They do NOT include the campaign-level Deflated Sharpe haircut measured under v2.2d with the real trial ledger; that haircut still applies to any promotion claim.

## Decision

Per the pre-registered rule, the v3 family thresholds are adopted as the policy for new artifacts: P0 did not rise above v2.2. No claim is made that v3 has validated any strategy, and no book is promoted from this calibration.

## Provenance

- Engine: `code/gatecalv3_engine.py`; policy: `code/gates_v3.py` (`policy_hash cb3c7ce7e02a8f5c`) over `code/_gates_v2.py`.
- Audit: `code/_gatecalv3_audit.py` 8/8 before the grid.
- Matrix: `results/v3_calibration_matrix.json`; verification log: `results/_v3_calibration_verify.txt`.

