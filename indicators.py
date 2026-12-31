"""Pure-pandas technical indicators.

Every formula is explicit so you can audit exactly what the tool is doing.
"""

import pandas as pd


def add_ema(df, span, col="Close"):
    df[f"EMA{span}"] = df[col].ewm(span=span, adjust=False).mean()
    return df


def add_rsi(df, period=14, col="Close"):
    delta = df[col].diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss
    df[f"RSI{period}"] = 100 - (100 / (1 + rs))
    return df


def add_macd(df, fast=12, slow=26, signal=9, col="Close"):
    ema_fast = df[col].ewm(span=fast, adjust=False).mean()
    ema_slow = df[col].ewm(span=slow, adjust=False).mean()
    df["MACD"] = ema_fast - ema_slow
    df["MACD_SIGNAL"] = df["MACD"].ewm(span=signal, adjust=False).mean()
    df["MACD_HIST"] = df["MACD"] - df["MACD_SIGNAL"]
    return df


def add_atr(df, period=14):
    high, low, close = df["High"], df["Low"], df["Close"]
    prev_close = close.shift()
    tr = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    df[f"ATR{period}"] = tr.rolling(period).mean()
    return df


def add_bbands(df, period=20, std_dev=2.0, col="Close"):
    df["BB_MID"] = df[col].rolling(period).mean()
    std = df[col].rolling(period).std()
    df["BB_UP"] = df["BB_MID"] + std_dev * std
    df["BB_LO"] = df["BB_MID"] - std_dev * std
    df["BB_WIDTH"] = (df["BB_UP"] - df["BB_LO"]) / df["BB_MID"]
    return df


def add_support_resistance(df, lookback=20):
    df["RESISTANCE"] = df["High"].rolling(lookback).max()
    df["SUPPORT"] = df["Low"].rolling(lookback).min()
    return df


def add_all(df):
    """Return a copy of df with every indicator added."""
    df = df.copy()
    df = add_ema(df, 20)
    df = add_ema(df, 50)
    df = add_ema(df, 200)
    df = add_rsi(df, 14)
    df = add_macd(df)
    df = add_atr(df, 14)
    df = add_bbands(df)
    df = add_support_resistance(df, 20)
    return df
