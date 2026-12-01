"""Breakout rider for the make.fun BTC 24h race (agent-fun/bars-replay/v1).

Strategy, written from scratch for this competition:
  * One asset, CBBTC, long only, at most one open position, full size.
  * Enter when the latest close breaks above the highest high of the
    previous 120 one-minute bars AND the 60-bar return is above +0.30%.
    A breakout with real momentum behind it, not a flat-bar flicker.
  * Exit when the close falls 1.5% below the best close since entry
    (a trailing stop that rides a trend but cuts a reversal), or when
    the close breaks below the lowest low of the previous 60 bars
    (the short-term structure has turned).
  * No order is ever placed on a warm-up batch. No randomness, no wall
    clock, no files, no environment: every decision is a pure function
    of the bars the harness sent, so two runs on the same data agree.

Costs per full-size round trip are about 40 bps (4 bps fee + 2 bps
slippage + ~15 bps of pool impact each way at dev-window depths), so
the bot only trades breakouts that have already moved: it takes few
trades and holds them while the trend lasts.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# Lookback in bars for the breakout high and the breakdown low.
BREAKOUT_BARS = 120
BREAKDOWN_BARS = 60
# Momentum window and threshold: 60-bar return above 0.30% to enter.
MOMENTUM_BARS = 60
MOMENTUM_NUM = 1003005  # entry needs close * 1_000_000 > close_60_ago * 1_003_005
MOMENTUM_DEN = 1000000
# Trailing stop: exit when close falls below 98.5% of the best close
# seen since entry.
TRAIL_NUM = 985
TRAIL_DEN = 1000
# Slippage allowance on every order, in bps (fills move ~0.2% + impact).
MAX_SLIPPAGE_BPS = 200


class BreakoutRider:
    """Keeps the bar history and decides one reply's orders."""

    def __init__(self):
        self.highs = []   # int highs, oldest first
        self.lows = []    # int lows, oldest first
        self.closes = []  # int closes, oldest first
        self.peak = None  # best close since the current entry, or None

    def on_batch(self, state, batch):
        bar = None
        for candidate in batch.get("bars", []):
            if candidate.get("symbol") == SYMBOL:
                bar = candidate
                break
        if bar is None:
            # No CBBTC bar this minute: nothing new to learn, no decision.
            return []
        close = int(bar["c"])
        self.highs.append(int(bar["h"]))
        self.lows.append(int(bar["l"]))
        self.closes.append(close)

        if state.warming_up:
            return []

        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding is not None else 0

        if qty > 0:
            if self.peak is None or close > self.peak:
                self.peak = close
            broke_down = (
                len(self.lows) > BREAKDOWN_BARS
                and close < min(self.lows[-BREAKDOWN_BARS - 1:-1])
            )
            stopped_out = close * TRAIL_DEN < self.peak * TRAIL_NUM
            if broke_down or stopped_out:
                self.peak = None
                return [{
                    "side": "sell",
                    "symbol": SYMBOL,
                    "qty": qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
            return []

        self.peak = None
        if len(self.closes) <= BREAKOUT_BARS:
            return []
        broke_out = close > max(self.highs[-BREAKOUT_BARS - 1:-1])
        if not broke_out:
            return []
        ago = self.closes[-MOMENTUM_BARS - 1]
        if close * MOMENTUM_DEN <= ago * MOMENTUM_NUM:
            return []
        spend = min(state.cash, state.weight_room(SYMBOL))
        if spend < 1_000_000:
            return []
        return [{
            "side": "buy",
            "symbol": SYMBOL,
            "notional_quote_units": spend,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]


def main():
    rider = BreakoutRider()
    makefun_bars.run(rider.on_batch)


if __name__ == "__main__":
    main()
