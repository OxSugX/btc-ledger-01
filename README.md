# btc-ledger-01

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/OxSugX/btc-ledger-01/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/OxSugX/btc-ledger-01/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A paper-trading bot for make.fun's "BTC Ledger: Trade 3 Assets, Keep the Most BTC" bounty ($50). It starts with 1 BTC of paper money and trades ETH, SOL and RAY against BTC on 15-minute candles, scored on final BTC x (1 - worst drawdown).

Strategy in one line: slow-trend only — buy 20% when the close is more than 1% above its 48-step (12-hour) moving average, sell everything when the close falls below it. Full reasoning, backtest numbers and robustness checks in [STRATEGY.md](STRATEGY.md). Practice-window score (local exact-ledger replay): **1.0256** (final 1.0382 BTC, worst drawdown 1.22%, 9 trades) vs 0.6209 for the kit momentum baseline.

## Run it

```sh
python3 main.py < candles.ndjson > decisions.ndjson
```

It reads candle lines on stdin and writes exactly one decision per line on stdout (lockstep NDJSON, protocol `agent-fun/btc-ledger/v1`). Python 3.13, standard library only, deterministic, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
