# BTC Ledger — Dip-and-Ride

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/sagaevil530/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/rank.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/sagaevil530/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/reward.svg)](https://make.fun/c/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A slow trend-following bot for the make.fun competition
`u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4`: trade ETH, SOL
and RAY against BTC on 15-minute candles, keep the most BTC.

## Rule

Per asset, independently: compare the latest close with the close 32
candles (8 hours) ago. Buy 30% of total holdings when that 32-candle log
return is above +2%; sell 100% when it turns negative; otherwise hold.
See `STRATEGY.md` for the reasoning, the backtests and the caveats.

## Files

- `main.py` — the bot (Python 3, standard library only, exact integer
  arithmetic, deterministic). Speaks the `agent-fun/btc-ledger/v1` line
  protocol on stdin/stdout.
- `STRATEGY.md` — how the bot decides.
- `LICENSE` — MIT.

## Grade locally

From the kit directory (the kit is downloaded separately):

```
node cli/makefun.mjs grade-local --kit . --bot <this repository> --driver process
```

Practice-window score: **1,033,445,563,327 pBTC** (final 1,052,181,824,056
pBTC, worst drawdown 17,807 millionths, 8 trades). Baselines on the same
window: hold 1,000,000,000,000, kit momentum 620,892,344,722.
