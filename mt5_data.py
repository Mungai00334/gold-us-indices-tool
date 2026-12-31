"""MT5 connection with auto-reconnect, retries, symbol caching."""

import time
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

_SYMBOL_CACHE: dict[str, str] = {}


def connect() -> bool:
    if mt5.initialize():
        return True
    print(f"MT5 initialize failed: {mt5.last_error()}")
    return False


def disconnect() -> None:
    _SYMBOL_CACHE.clear()
    mt5.shutdown()


def is_connected() -> bool:
    ti = mt5.terminal_info()
    ai = mt5.account_info()
    return ti is not None and ai is not None


def ensure_connected() -> bool:
    if is_connected():
        return True
    mt5.shutdown()
    time.sleep(0.5)
    return connect()


def discover_symbols(force: bool = False) -> dict[str, str]:
    global _SYMBOL_CACHE
    if _SYMBOL_CACHE and not force:
        return dict(_SYMBOL_CACHE)

    all_syms = mt5.symbols_get()
    if not all_syms:
        return {}
    lookup = {s.name.upper(): s.name for s in all_syms}

    found = {}
    for name, candidates in SYMBOL_CANDIDATES.items():
        for cand in candidates:
            if cand.upper() in lookup:
                found[name] = lookup[cand.upper()]
                break
    _SYMBOL_CACHE = found
    return dict(found)


def get_rates(symbol: str, timeframe: str = "M5", bars: int = BARS_HISTORY,
              retry: bool = True) -> pd.DataFrame:
    tf = TIMEFRAMES.get(timeframe)
    if tf is None:
        raise ValueError(f"Unknown timeframe: {timeframe}")

    if not ensure_connected():
        return pd.DataFrame()

    if not mt5.symbol_select(symbol, True):
        print(f"  symbol_select failed for {symbol}: {mt5.last_error()}")
        return pd.DataFrame()

    rates = mt5.copy_rates_from_pos(symbol, tf, 0, bars)
    if (rates is None or len(rates) == 0) and retry:
        mt5.shutdown()
        time.sleep(1.0)
        if connect() and mt5.symbol_select(symbol, True):
            rates = mt5.copy_rates_from_pos(symbol, tf, 0, bars)

    if rates is None or len(rates) == 0:
        print(f"  no rates for {symbol} {timeframe}: {mt5.last_error()}")
        return pd.DataFrame()

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df = df.set_index("time")
    df = df.rename(columns={
        "open": "Open", "high": "High", "low": "Low", "close": "Close",
        "tick_volume": "Volume",
    })
    return df[["Open", "High", "Low", "Close", "Volume"]]


def get_current_price(symbol: str) -> Optional[dict]:
    if not ensure_connected():
        return None
    if not mt5.symbol_select(symbol, True):
        return None
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        return None
    return {"bid": tick.bid, "ask": tick.ask, "time": tick.time}