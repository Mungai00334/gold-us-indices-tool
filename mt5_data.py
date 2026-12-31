"""MT5 connection, symbol discovery, and live OHLCV fetching.

Assumes the MT5 terminal is running and logged in.
"""

from typing import Optional

import MetaTrader5 as mt5
import pandas as pd

from config import SYMBOL_CANDIDATES, BARS_HISTORY, BARS_DAILY


TIMEFRAMES = {
    "M1":  mt5.TIMEFRAME_M1,
    "M5":  mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "M30": mt5.TIMEFRAME_M30,
    "H1":  mt5.TIMEFRAME_H1,
    "H4":  mt5.TIMEFRAME_H4,
    "D1":  mt5.TIMEFRAME_D1,
}


def connect() -> bool:
    """Initialize connection to the running MT5 terminal."""
    if not mt5.initialize():
        err = mt5.last_error()
        print(f"MT5 initialize failed: {err}")
        return False
    return True


def disconnect() -> None:
    mt5.shutdown()


def discover_symbols() -> dict[str, str]:
    """Return {instrument_name: actual_broker_symbol} for what we can find.

    Broker symbol names vary: XAUUSD vs GOLD, US30 vs DJ30, etc.
    We try each candidate in order and return the first that exists.
    """
    all_syms = mt5.symbols_get()
    if not all_syms:
        return {}
    # Map upper-case -> original case (MT5 symbol lookup is case-insensitive)
    lookup = {s.name.upper(): s.name for s in all_syms}

    found: dict[str, str] = {}
    for name, candidates in SYMBOL_CANDIDATES.items():
        for cand in candidates:
            key = cand.upper()
            if key in lookup:
                found[name] = lookup[key]
                break
    return found


def get_rates(symbol: str, timeframe: str = "M5", bars: int = BARS_HISTORY) -> pd.DataFrame:
    """Fetch the latest `bars` OHLCV bars from MT5 for one symbol."""
    tf = TIMEFRAMES.get(timeframe)
    if tf is None:
        raise ValueError(f"Unknown timeframe: {timeframe}")

    # Make sure the symbol is visible/selected
    if not mt5.symbol_select(symbol, True):
        print(f"  symbol_select failed for {symbol}: {mt5.last_error()}")
        return pd.DataFrame()

    rates = mt5.copy_rates_from_pos(symbol, tf, 0, bars)
    if rates is None or len(rates) == 0:
        print(f"  no rates for {symbol} {timeframe}: {mt5.last_error()}")
        return pd.DataFrame()

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df = df.set_index("time")

    # Standardise columns to match the indicator module
    df = df.rename(columns={
        "open": "Open",
        "high": "High",
        "low":  "Low",
        "close": "Close",
        "tick_volume": "Volume",
    })
    return df[["Open", "High", "Low", "Close", "Volume"]]


def get_current_price(symbol: str) -> Optional[dict]:
    """Return the latest bid/ask tick, or None."""
    if not mt5.symbol_select(symbol, True):
        return None
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        return None
    return {"bid": tick.bid, "ask": tick.ask, "time": tick.time}
