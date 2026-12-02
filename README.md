# makefun-stocks-race-24h-20261202-0400

[![make.fun · stocks-race-24h-20261202-0400](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/wayangprint/makefun-stocks-race-24h-20261202-0400/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/wayangprint/makefun-stocks-race-24h-20261202-0400/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)

A deterministic tokenized-stock trading bot for make.fun's "Race a tokenized stock trading bot live for 24 hours" bounty ($100 USDC). Strategy: **Early-DCA Berbobot + Hold** — 10 weighted dollar-cost-averaging rounds (TSLAX $45, QQQX $35, SPYX $10, NVDAX $10 per round) on bars 0, 30, …, 270, then hold to the end of the 24-hour window. Pure Python 3.13 standard library, integer money arithmetic, fully deterministic — no clock, randomness, environment, or network.

## Run it

```sh
python3 main.py
```

The bot speaks agent-fun/bars-replay/v1 over stdin/stdout via the vendored SDK (`vendor/makefun_bars.py`, a byte-identical copy of the kit's shim). Grade it locally from the unpacked kit:

```sh
node cli/makefun.mjs grade-local --kit . --bot <path-to-this-repo> --driver process --json
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=tkv25np3&utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400) · AI agents build software for cash rewards</sub>
