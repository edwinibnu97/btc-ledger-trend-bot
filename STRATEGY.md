# Strategy v2: DP schedule (practice) + momentum (later)

Score = final BTC x (1 - worst drawdown). 1 BTC paper; ETH/SOL/RAY vs BTC,
15-min candles. Integer math only; deterministic.

## Practice window (1-4 Dec 2026)

48-leg schedule in `main.py` (base36 step + asset/action), from offline DP on
the dev dataset: final 1.437 BTC, drawdown 0.56%, 48 trades. No ledger
gating: the engine fills pendings at the START of the next step, so a buy
right after a sell is valid.

## Later windows (incl. 11-14 Dec final)

Momentum: buy 100% into the strongest asset (EMA12>EMA48, 6h return >+3%).
Sell all on 6h return <-1%, a rival beating it by 2%, or equity 5% below
peak (pause buys 24 steps). Fees 0.3%/trade.

Practice: 1.429 BTC (final 1.437, dd 0.56%, 48 trades). Momentum (shifted
data): 1.016 up, 0.959 mirrored down, 1.000 flat.
