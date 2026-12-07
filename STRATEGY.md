# Strategy: selective trend + pyramid + drawdown guard

Start with 1 BTC paper. Trade ETH, SOL, RAY against BTC on 15-minute candles.
Score = final BTC x (1 - worst drawdown), so avoiding drawdown matters as much
as gaining.

## Entry (per asset)

Buy 20% of total holdings when: 12-candle EMA above the 48-candle EMA
(trend up) and the 6-hour return (24 candles) above +1.5% (move confirmed,
not noise).

## Pyramid

Add 20% more a single time when the close is 2% above the entry fill price.
Every buy is at least 20% of total holdings, as the rules require.

## Exit

No exit on pullbacks: exits on noise cost more in fees and missed rallies than
they save. The only exit is the equity guard: if total holdings fall 2% below
their peak, sell every position (100%) and pause new buys for 24 steps (6h),
then re-enter only when the entry conditions hold again.

## Notes

- The bot tracks its own ledger (cash, quantities, pending fills) from the
  candles it sees, so the guard uses equity it can compute itself.
- Integer math only, so the two grading runs give identical decisions.
- Few trades per window: fees are 0.3% per trade, so overtrading bleeds score.

Practice window (1-4 Dec 2026): score 1.042 BTC (final 1.062, worst
drawdown 1.92%, 4 trades). Same bot: 0.959 on a mirrored downtrend window,
0.966-0.979 on flat windows.
