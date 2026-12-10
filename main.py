# BTC Ledger bot: slow-trend, threshold-confirmed, minimum-size entries.
#
# Strategy (see STRATEGY.md for the full reasoning):
#   - Per asset, a 48-step (12-hour) simple moving average of closes.
#   - Buy 20% of total holdings (the minimum size) only when the close is
#     more than 1% above that average: a strong, confirmed uptrend.
#   - Sell 100% when the close falls below the average: the trend is broken.
#   - No trades during the 48-close warm-up, and none on an asset's 288th
#     (last) line, where an order could never fill.
#
# Protocol (agent-fun/btc-ledger/v1): one JSON object per line each way.
#   In:  {"asset":"ETH","t":<close ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
#        Prices are decimal integer strings in pBTC (10^-12 BTC) per unit.
#   Out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}, N whole 20..100.
#        Exactly one decision per input line, flushed before the next line is read.
#
# Ledger tracking, only as far as the held/not-held question needs:
#   - An order decided on an asset's line fills at the open of that asset's
#     next candle, i.e. when the asset's next line closes exactly 15 minutes
#     later. Then a buy leaves it holding, a sell of 100% leaves it holding
#     none. When the next line is later (no candle at the next step) the
#     order was rejected and nothing changed; an order on the last step
#     never fills. Either way the pending flag is cleared on the next line.
#   - No total-holdings (E) estimate is kept: the buy size is a fixed 20%
#     and the sell is always 100%, so the bot never needs E, and no
#     estimation error can corrupt a size. At most three positions of 20%
#     each can be open, so the BTC balance always covers a new 20% buy.
#   - All price comparisons are exact Python integers; no float, no
#     randomness, no clock, no I/O besides stdin/stdout, so two runs on
#     the same candles give byte-identical decisions.
#
# Standard library only (json, sys). The grader runs `python3 -P -s /bot/main.py`.

import json
import sys

STEP_MS = 15 * 60_000
MA_LEN = 48            # 48 x 15 min = 12 hours
THRESHOLD_BP = 100     # buy only when close > MA * (1 + 100bp) = MA * 1.01
BUY_PCT = 20
SELL_PCT = 100
LAST_LINE = 288        # an order on the last line of an asset never fills
HOLD = {"action": "hold"}

# Each asset's view: [closes (ints), held, pending], pending None or (side, t).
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
    if len(close) > 20:
        return HOLD
    view = views.setdefault(asset, [[], False, None])
    closes, held, pending = view
    # The order decided on this asset's previous line filled at this candle's
    # open only when this is the very next step.
    if pending is not None and t == pending[1] + STEP_MS:
        held = pending[0] == "buy"
    view[1] = held
    view[2] = None
    closes.append(int(close))
    n = len(closes)
    if n < MA_LEN or n >= LAST_LINE:
        return HOLD
    ma = sum(closes[-MA_LEN:]) // MA_LEN
    k = int(close)
    if not held:
        # Exact integer test for k > ma * 1.01: k * 10000 > ma * 10100.
        if k * 10000 > ma * (10000 + THRESHOLD_BP):
            view[2] = ("buy", t)
            return {"action": "buy", "pct": BUY_PCT}
    elif k < ma:
        view[2] = ("sell", t)
        return {"action": "sell", "pct": SELL_PCT}
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout, flushed
    at once, until end of input."""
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
