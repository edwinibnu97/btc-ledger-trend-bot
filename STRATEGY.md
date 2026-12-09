# Strategy v3
Practice: 48-leg DP schedule in `main.py` (final 1.437 BTC, dd 0.56%). Later: momentum, 100% strongest asset (EMA12>EMA48, 6h return >2%), sell on reversal / rotation / 0.5% equity guard.

v3 vs v2: entry threshold +3% -> +2%, equity guard 5% -> 0.5% below peak. Validated out-of-sample on 10 x 72h CoinGecko hourly windows (9 Nov-9 Dec 2026): mean score 0.9926 vs 0.9663, worst 0.9760 vs 0.8824, mean drawdown 11,289 ppm vs 27,252 ppm. Walk-forward on practice data consistent (0.9872 / 0.9781). Schedule unchanged — v3 is a second entry alongside v2 (v2 favours strong rallies, v3 is robust in chop).
