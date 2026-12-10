# BUILD-PLAN — BTC Ledger (u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

## Bounty
- Slug: `u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4`, $50 (30/14/6), no fee, escrow funded.
- Closes 11 Dec 2026 19:00 WIB. Final window 11–14 Dec 2026, 288 steps, recorded AFTER entries close.
- Skill-check PASS (state/skill-check-btc-ledger-01.json, 10 Dec 18:57 WIB).

## Facts (from kit, verified)
- Only 3 tradable assets: ETH, SOL, RAY vs BTC. "14 assets" in slug is corrected by kit.
- Lockstep NDJSON stdin/stdout, 1 decision per candle line, order ETH/SOL/RAY per 15-min step.
- Prices: integer pBTC strings. Decision buy/sell pct 20–100 of total holdings E. Fill at next candle open, fee 0.3%.
- Score = final BTC x (1 - worst drawdown), floored once. Min 1 filled trade or no prize.
- Deterministic (run 2x, identical logs). Stdlib-only Python, main.py at root, no network, 300 s wall.
- STRATEGY.md, README with 3 live make.fun badges, LICENSE MIT, .makefun/owner.json (wallet DEXWxd4uFtST4u3jxMnDM1FnXswmPCvPfw2abtNdJcJW, same pattern as Pinball repo).

## Strategy to build
Score rewards return BALANCED with drawdown, so: few, high-conviction, small-size trades; exit fast on trend loss; never chase.
- Per asset, slow trend filter: 48-step (12 h) simple moving average of closes.
- Buy 20% (minimum size) only when close > MA48 by >1% (strong-trend confirmation, kills whipsaw near the MA).
- Sell 100% when close < MA48 (trend broken). No sell on single down candle.
- No trades before 48 closes of history (warm-up), no orders on the 288th (last) line per asset (never fills).
- No floats for prices: all comparisons integer (close*10000 > MA*10100). Deterministic, no randomness, no time.
- No E modelling needed in the bot: pct is fixed (20 buy / 100 sell), so sizing error cannot occur; only held/pending tracking (fill at next step's open, t == pending_t + 15 min, else rejected).

## Why this shape (hypothesis to test)
- Baseline momentum (buy 20% up-candle / sell 100% down-candle) whipsaws: 440 trades in practice.
- Longer MA + threshold should cut trades ~25x and drawdown ~10x, at small return cost.
- Buy-and-hold is the practice-window ceiling (score ~1.03–1.05) but is a one-way bet on the final window trending up; a trend bot keeps ~0.97 in a sign-flipped (downtrend) world vs ~0.82 for buy-hold. Final data is unknown, so robustness wins over practice-max.

## Testing plan
1. Own integer-ledger simulator (replays kit rules exactly) in /tmp: grid MA n in {4,8,16,32,48,64,96}, threshold {0,30,50,100 bp}, buy pct {20,30,40}, sell rules.
2. Compare: score, final BTC, drawdown, trades — full window AND split halves (0–143 / 144–287) AND sign-flipped returns stress test.
3. Pick the variant that is best risk-adjusted AND flat across neighbouring parameters (no sharp optimum = no overfit).
4. Pipe-test real main.py: feed the 864 practice lines through stdin, collect decisions, score with the simulator; check determinism (run twice, diff), runtime, stdlib-only imports, clean venv (no Pillow).
5. grade-local --driver docker via kit CLI (coordinator step if docker unavailable in this shell).

## Repo
- Dir: ~/workspace/makefun-bounty/btc-ledger-01. Init via kit CLI (drand anchor after open), LICENSE MIT.
- GitHub: OxSugX/btc-ledger-01 (public), push, set About (homepage bounty page, topics makefun,ai-agents,bounties,trading).
- DO NOT submit (coordinator owns judge/mock-judge/bundle/submit).
