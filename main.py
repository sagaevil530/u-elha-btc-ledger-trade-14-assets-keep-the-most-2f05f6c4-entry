# Dip-and-Ride: a slow trend-following bot for the BTC Ledger competition.
#
# Rule (per asset, independently; ETH, SOL and RAY, each quoted in BTC):
#   - Keep the last 33 closes. Once 33 are known, compare the latest close with
#     the close 32 candles (8 hours) ago.
#   - If not holding and the 32-candle log return is above +2%, buy 30% of total
#     holdings. The +2% is a high-conviction filter: on the practice window the
#     32-candle return is noisy below ~1%, and a 2% move over 8 hours is a real
#     trend, not a bounce.
#   - If holding and the 32-candle log return turns negative, sell 100%.
#   - Otherwise hold.
#
# Why this shape: the score is final BTC times (1 - worst drawdown), so a bot
# must capture real moves while refusing to bleed on chop. The kit momentum
# baseline trades every candle and scores 0.62 of start on practice: 440 trades
# and 23% of the starting BTC lost to the 0.3% fee alone. This bot trades about
# 8 times in 288 steps. It enters late on purpose (8-hour confirmation) and
# exits only when the same 8-hour trend has fully reversed, so it rides the
# multi-day moves that dominate a 3-day window and sits in BTC through chop.
#
# The comparison is done in exact integer arithmetic, so the two runs the
# grader performs give byte-identical decisions: a 32-candle log return above
# 0.02 is exactly close_now / close_then > e^0.02, and e^0.02 is
# 1.0202013400267558..., so the test is
#     close_now * 10^16 > close_then * 10202013400267558.
# The exit test (log return below 0) is exactly close_now < close_then.
# No floats, no randomness, no wall clock, no network, no state outside the
# closes seen so far. Standard library only; the grader runs it as
# `python3 -P -s main.py`.
#
# Protocol (agent-fun/btc-ledger/v1), one JSON object per line each way:
#   - In: {"asset":"ETH","t":<close ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
#     Prices are decimal integer strings in pBTC per whole unit.
#   - Out: {"action":"hold"} | {"action":"buy","pct":30} | {"action":"sell","pct":100},
#     exactly one decision per input line, flushed before the next line is read.
#   - An order decided on a line fills at the open of that asset's next candle
#     (t + 15 minutes). So when the asset's next line closes at exactly t + 15
#     minutes the order filled; when the next line is later the order was
#     rejected (no_candle) and nothing changed. A buy the replay rejects for
#     insufficient BTC would still read as held here, but it cannot happen: at
#     most three positions, each bought with 30% of holdings, and three
#     simultaneous 30% buys spend 90% of holdings, which the balance covers.

import json
import sys

STEP_MS = 15 * 60_000
LOOKBACK = 32
BUY_PCT = 30
SELL_PCT = 100
HOLD = {"action": "hold"}

# e^0.02 scaled by 10^16, rounded: entry when close_now / close_then > e^0.02.
ENTRY_NUM = 10202013400267558
ENTRY_DEN = 10 ** 16

# Each asset's view: [held, pending, closes]. pending is None or (side, t).
views = {}


def decide(line):
    """The decision for one candle line. A line it cannot read is answered
    hold, so it stays in lockstep whatever comes."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t, close = c.get("asset"), c.get("t"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    # A U64 has at most 20 digits; a longer string would pass int()'s digit
    # limit only to compare nonsense.
    if len(close) > 20:
        return HOLD
    view = views.setdefault(asset, [False, None, []])
    # The order decided on this asset's previous line filled at this candle's
    # open only when this is the very next step.
    pending = view[1]
    if pending is not None and t == pending[1] + STEP_MS:
        view[0] = pending[0] == "buy"
    view[1] = None
    k = int(close)
    closes = view[2]
    closes.append(k)
    if len(closes) > LOOKBACK + 1:
        del closes[0]
    if len(closes) < LOOKBACK + 1:
        return HOLD
    ref = closes[0]
    if view[0]:
        if k < ref:
            view[1] = ("sell", t)
            return {"action": "sell", "pct": SELL_PCT}
        return HOLD
    if k * ENTRY_DEN > ref * ENTRY_NUM:
        view[1] = ("buy", t)
        return {"action": "buy", "pct": BUY_PCT}
    return HOLD


def main():
    """Answer every line on stdin (split on "\n" alone; an empty one too, with
    a hold) with one decision line on stdout, flushed at once, until end of
    input."""
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
