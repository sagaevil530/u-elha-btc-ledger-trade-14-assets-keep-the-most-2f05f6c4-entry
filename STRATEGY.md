# STRATEGY.md — Dip-and-Ride (BTC Ledger)

## The bot in one paragraph

A slow trend follower, one independent copy per asset (ETH, SOL, RAY, each
quoted in BTC). It keeps the last 33 closes per asset. Once 33 closes are
known it compares the latest close with the close 32 candles (8 hours) ago:
if it holds nothing and that 32-candle log return is above **+2%**, it buys
**30%** of total holdings; if it holds and the same return turns negative,
it sells **100%**; otherwise it holds. That is the whole rule — no other
signal, no stop, no guard, no sizing by volatility.

## Why this shape

The score is `final BTC × (1 − worst drawdown)`, so the bot must capture real
moves while refusing to bleed on chop. The kit momentum baseline trades every
candle and scores 0.621 of the starting BTC on the practice window: 440
trades, and the 0.3% fee alone eats about 23% of the starting BTC. This bot
trades about 8 times in 288 steps. It enters late on purpose (8-hour
confirmation) and exits only when the same 8-hour trend has fully reversed,
so it rides the multi-day moves that dominate a 3-day window and sits in BTC
through chop.

The parameter choices were settled by an exact integer replica of the
competition engine, run over the practice window and over rescaled copies of
it (half, 1.5× and 2× the moves, plus the price-inverted window as a
downtrend stand-in):

- Lookback 32 candles beat 8, 16, 24, 28, 48 and 64. Shorter windows
  whipsaw; longer ones enter too late.
- Entry +2% beat +1%, +1.5%, +2.5% and +3% on average across the regimes
  (best average score, best worst-case among the no-guard variants except
  +3%, which gives up too much upside in an uptrend).
- Size 30% beat 20%, 25%, 35%, 40% and 50%. Larger sizes collide with the
  balance when several assets signal at once; smaller sizes dilute the move.
- No equity guard and no stop-loss: both were tested and both hurt. A 2%
  equity guard halts the bot after an ordinary pullback in a volatile
  uptrend and locks it out of the recovery (practice-window score 1.043 with
  the guard at entry 1% is unchanged, but on a 1.5×-moves window it falls
  from 1.050 to 0.967). Per-position stops whipsaw the same way. The exit
  rule — the 8-hour return turning negative — is the only risk control.
- Pyramiding (adding on a stronger signal), a cross-asset market filter,
  trading only the strongest asset, and a fast 8-candle entry trigger were
  all tested and none improved the average across regimes.

## Practice-window result (grade-local, kit's own grader)

- Score **1,033,445,563,327 pBTC** (1.033445563327 BTC), final BTC
  1,052,181,824,056 pBTC, worst drawdown 17,807 millionths (1.7807%),
  8 trades (ETH 1, SOL 1, RAY 6), fees 9,147,280,799 pBTC. One further
  decision (a RAY buy on the last line, step 288) never fills by design —
  an order on the last step cannot fill — and is logged as the run's
  single rejected decision; it does not affect the score.
- Baselines on the same window: hold 1.000 BTC, kit momentum 0.621 BTC.
- The bot's two runs are byte-identical: all decisions are exact integer
  comparisons (see below), with no floats, no randomness, no clock and no
  network.

## How the decisions are computed (determinism)

- Entry test: a 32-candle log return above 0.02 is exactly
  `close_now / close_then > e^0.02`. With `e^0.02 = 1.0202013400267558…`
  the bot tests `close_now * 10^16 > close_then * 10202013400267558`
  in Python integers.
- Exit test: a 32-candle log return below 0 is exactly
  `close_now < close_then`.
- Fills: an order decided on a line fills at the open of that asset's next
  candle, so when the asset's next line closes at exactly `t + 15 minutes`
  the order filled (a buy leaves it holding, a sell of 100% leaves it
  holding none); when the next line is later the order was rejected and
  nothing changed. This is the same bookkeeping the kit's momentum
  baseline uses.
- The bot answers every line, including an unreadable one, with one JSON
  decision, flushed at once, and exits at end of input. It writes nothing
  to stderr.

## Honest caveats

- The practice window (Dec 1–4) was a strong, smooth uptrend in all three
  assets (+7–10% vs BTC). The final window (Dec 11–14) is a different
  regime and could trend down or chop. On the price-inverted practice
  window (a −9% downtrend stand-in) this bot scores about 0.970 — it
  loses ~3% to false entries on bounces — while buy-and-hold would lose
  ~8–10%. On a flat window it scores about 1.00. The parameters were
  chosen for the best average across those regimes, not for the practice
  window alone, but a single 3-day window is still a small sample: the
  final result depends on the regime that shows up.
- A buy the replay rejects for insufficient BTC would still read as held
  to this bot, as in the kit baseline. It cannot happen here: at most
  three positions, each bought with 30% of holdings, and three
  simultaneous 30% buys spend 90% of holdings, which the balance covers.
- If an asset misses a candle, the 32-candle lookback is counted in lines
  seen, so the window stretches by the gap; the practice data has no gaps.
