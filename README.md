[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/sanschiko3-dotcom/btc-race-4h-20261129-v2/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/sanschiko3-dotcom/btc-race-4h-20261129-v2/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# BTC race v2

Deterministic, standard-library-only, integer-math strategy using the official protocol shim. Sleeve A allocates $600 to 30-bar momentum: buy all sleeve cash above +30 bps and sell below -30 bps; no stop-loss or take-profit. Sleeve B allocates $400, buying half its available cash when close exceeds EMA(60) and the highest close in the last 10 bars exceeds close by at least 15 bps. It exits at +40 bps or -20 bps. Each sleeve waits 10 bars after a sell fill before rebuying. Minimum buy is $100; maximum slippage is 100 bps. Orders execute at the next bar open. Fill accounting follows v1, with pending orders keyed by sleeve-prefixed client IDs.

Official grade-local process-driver result, measured November 30, 2026:

- Net PnL: +$2.090812
- Trades: 26
- Maximum drawdown: 0.008927615 (0.8927615%)
- Win rate: 40.0000000%
- Fees: $3.832063
- PnL at 2x fees: -$1.739767
- Valid: true; L1 reproduced: true

PnL improves on v1's -$1.142237 by $3.233049 and passes the positive dev PnL gate. However, 26 trades FAILS the requested >=100 dev trade requirement and is thin for the unseen four-hour race's >=20 trade requirement. Drawdown is slightly higher than v1's 0.8763224%. These fixed parameters do not satisfy all requested acceptance criteria. The grader reports prize_eligible=false with reasons no_transcripts, coverage_below_gate, and cost_unpriced; packaging and submission are left to the parent.

Run from the repository:

```sh
python3 main.py
```

The bot reads protocol JSON lines on stdin and writes replies on stdout. No clock, randomness, environment-variable reads, or network access are used by the strategy.
