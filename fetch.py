"""Download OHLCV data from Yahoo Finance."""

import pandas as pd
import yfinance as yf

from config import SYMBOLS, DEFAULT_PERIOD, DEFAULT_INTERVAL


def download(
    symbol: str,
    period: str = DEFAULT_PERIOD,
    interval: str = DEFAULT_INTERVAL,
) -> pd.DataFrame:
    """Download OHLCV for one symbol and return a clean DataFrame."""
    df = yf.download(
        symbol,
        period=period,
        interval=interval,
        auto_adjust=False,
        progress=False,
        threads=False,
    )

    if df is None or df.empty:
        return pd.DataFrame()

    # Newer yfinance returns MultiIndex columns like ('Close', 'GC=F')
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Drop incomplete rows (weekends, holidays, first partial bars)
    df = df.dropna(how="any")

    # Ensure timezone-naive DatetimeIndex (avoids tz issues later)
    df.index = pd.to_datetime(df.index)
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)

    return df


def fetch_all() -> dict[str, pd.DataFrame]:
    """Download every configured instrument and return {name: df}."""
    data: dict[str, pd.DataFrame] = {}
    for name, symbol in SYMBOLS.items():
        print(f"Downloading {name:8s} ({symbol}) ...", end=" ", flush=True)
        df = download(symbol)
        if df.empty:
            print("EMPTY")
            continue
        last_close = float(df["Close"].iloc[-1])
        print(f"{len(df)} rows, last close {last_close:.2f}")
        data[name] = df
    return data
