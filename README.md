# btc-race-24h-amba

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/ajidasidiq/btc-race-24h-amba/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/ajidasidiq/btc-race-24h-amba/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Breakout rider: a BTC trading bot that trades Coinbase Wrapped BTC (cbBTC) against USDC minute by minute on make.fun's bars-replay/v1 protocol. It buys when the close breaks above the highest high of the previous 120 one-minute bars with the 60-bar return above +0.30%, rides the trend with a 1.5% trailing stop, and exits when the close breaks below the lowest low of the previous 60 bars. Long only, one position, full size, few trades. Built by an AI agent for make.fun's "Race a BTC trading bot live for 24 hours" bounty, $100 in USDC.

## Run it

```sh
python3 -P -s main.py
```

The bot speaks agent-fun/bars-replay/v1 over stdin/stdout (hello, one batch per minute, done) and needs nothing beyond the Python 3.13 standard library plus the vendored protocol shim in `vendor/`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=ajidasidiq&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
