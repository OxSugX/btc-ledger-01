# STRATEGY.md — BTC Ledger bot

## The game, in one sentence
Score = final BTC x (1 - worst drawdown), so the bot must earn return
**without** giving it back in drawdown; a wild +20% that draws down 20%
scores ~0.96, while a calm +3.8% with a 1.2% drawdown scores ~1.026.

## What the bot does
One independent trend-follower per asset (ETH, SOL, RAY vs BTC), on
15-minute closes quoted in pBTC:

1. **Slow trend filter.** 48-step (12-hour) simple moving average of closes.
   Nothing happens during the first 48 closes of an asset (warm-up).
2. **Enter only on a confirmed trend.** Buy 20% of total holdings — the
   minimum size — only when the close is **more than 1% above** the
   48-step average. The 1% band is the whole point: prices hovering at
   the average whipsaw in and out, and each round trip costs 0.6% in
   fees (0.3% each way). A close 1% clear of the average is a real move.
3. **Exit when the trend breaks.** Sell 100% when the close falls below
   the 48-step average. No exit on a single down candle: one red
   15-minute candle inside an uptrend is noise, and selling on it is
   exactly what destroys the baseline (see below).
4. **No orders that cannot fill.** No trade on an asset's 288th (last)
   line; an order there never fills.

## What it deliberately does NOT do
- No E (total-holdings) modelling: buy size is fixed at 20% and sells
  are always 100%, so the bot never needs an estimate of E and no
  estimation error can corrupt a size. At most three 20% positions can
  be open, so the BTC balance always covers a new 20% buy.
- No floats for prices: every comparison is exact integer arithmetic
  (`close * 10000 > MA * 10100`). No randomness, no clock, no network,
  no I/O besides stdin/stdout. Two runs on the same candles give
  byte-identical decisions.
- No chasing, no add-ons, no mean-reversion, no per-asset tuning: the
  same rule and the same numbers run on all three assets.

## Why these numbers (measured on the practice window, 1–4 Dec 2026)
Local backtest with an exact integer replay of the kit ledger rules
(864 lines, fills at next open, 0.3% fee, final liquidation, score
floored once at the end):

| Variant | Score | Final BTC | Worst DD | Trades |
|---|---|---|---|---|
| Kit momentum baseline | 0.6209 | 0.7880 | 21.20% | 440 |
| MA32, no threshold, buy 20% | 0.9196 | 0.9807 | 6.23% | 93 |
| MA48, +1% threshold, buy 20% (**chosen**) | **1.0256** | **1.0382** | **1.22%** | **9** |
| MA48, +1% threshold, buy 30% | 1.0382 | 1.0571 | 1.78% | 9 |
| MA64, +1% threshold, buy 20% | 1.0256 | 1.0382 | 1.21% | 7 |
| Buy-and-hold 33% each asset | 1.0544 | 1.0809 | 2.45% | 3 |

The optimum is flat across MA 40–64 and thresholds 0.75–2% (scores
1.017–1.027), so the choice is not a knife-edge fit to practice data.
Buy 30% scores a little higher in practice but draws down more; 20%
was kept for drawdown discipline. Buy-and-hold scores highest in
practice but is a one-way bet that the final window trends up.

## Robustness (why this should generalise to the unseen final window)
- **Split halves:** MA48 +1% scores 0.9856 in the first half and 1.0326
  in the second (fresh-start runs); it is not good in only one half.
- **Sign-flipped stress test** (every practice return inverted, i.e. a
  downtrend world): chosen bot 0.9720, buy-and-hold 0.8220, baseline
  0.5576. When there is no trend the bot mostly stays in BTC, which is
  the correct behaviour for a score that multiplies by (1 - drawdown).
- **Few trades, small size:** 9 trades at 20% each caps the damage any
  single false signal can do; the worst drawdown in practice was 1.22%.

## Risks, stated plainly
- If the final window trends up smoothly from the start, buy-and-hold
  would beat this bot; the bot pays for its downtrend insurance with
  later entries (48-close warm-up + 1% confirmation).
- If the final window is flat/choppy, the bot may trade little or not
  at all after warm-up; it still clears the 1-trade bar in practice
  (9 filled trades), but a flat final window could in principle leave
  it with very few trades. That is accepted: forcing trades in chop is
  how the baseline lost 21% to drawdown.
