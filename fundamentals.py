"""Macro / fundamental data from FRED + Yahoo Finance."""

import os
import pandas as pd
import yfinance as yf
from dotenv import load_dotenv
from fredapi import Fred

load_dotenv()

FRED_SERIES = {
    "fed_funds":     "DFF",       # effective Fed funds rate (daily)
    "cpi":           "CPIAUCSL",  # CPI (monthly, index level)
    "us10y":         "DGS10",     # 10Y Treasury yield
    "us2y":          "DGS2",      # 2Y Treasury yield
    "spread_10_2":   "T10Y2Y",    # 10Y-2Y spread
    "real_yield_10": "DFII10",    # 10Y TIPS (real) yield — key driver for gold
}

YAHOO_TICKERS = {
    "dxy": "DX-Y.NYB",   # US Dollar Index
    "vix": "^VIX",       # volatility
    "gdx": "GDX",        # gold miners ETF
    "tlt": "TLT",        # 20Y treasury ETF
    "spx": "^GSPC",      # S&P 500 (context)
}


def _fred_latest(fred, sid):
    s = fred.get_series(sid).dropna()
    if s.empty:
        return None, None
    latest = float(s.iloc[-1])
    lookback = min(21, len(s) - 1) or 1
    prev = float(s.iloc[-1 - lookback])
    return latest, latest - prev


def _yahoo_latest(ticker):
    df = yf.download(ticker, period="3mo", interval="1d",
                     auto_adjust=False, progress=False, threads=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.dropna()
    if df.empty:
        return None, None
    latest = float(df["Close"].iloc[-1])
    lookback = min(21, len(df) - 1) or 1
    prev = float(df["Close"].iloc[-1 - lookback])
    return latest, latest - prev


def get_macro():
    """Return dict of macro metrics: {name: {value, change}}."""
    out = {}

    fred_key = os.getenv("FRED_API_KEY")
    if fred_key:
        try:
            fred = Fred(api_key=fred_key)
            for name, sid in FRED_SERIES.items():
                try:
                    val, chg = _fred_latest(fred, sid)
                    out[name] = {"value": val, "change": chg}
                except Exception as e:
                    out[name] = {"value": None, "change": None, "error": str(e)}
        except Exception as e:
            out["_fred_error"] = str(e)
    else:
        out["_fred_error"] = "FRED_API_KEY missing"

    for name, ticker in YAHOO_TICKERS.items():
        try:
            val, chg = _yahoo_latest(ticker)
            out[name] = {"value": val, "change": chg}
        except Exception as e:
            out[name] = {"value": None, "change": None, "error": str(e)}

    return out


def macro_score(instrument, macro):
    """Return (score -2..+2, reasons list) for one instrument."""
    score = 0
    reasons = []

    ry  = (macro.get("real_yield_10") or {}).get("change")
    dxy = (macro.get("dxy") or {}).get("change")
    vix = (macro.get("vix") or {}).get("change")
    us10 = (macro.get("us10y") or {}).get("change")

    if instrument == "Gold":
        if ry is not None:
            if ry <= -0.05:
                score += 1; reasons.append(f"real yield falling ({ry:+.2f}) — gold supportive")
            elif ry >= 0.05:
                score -= 1; reasons.append(f"real yield rising ({ry:+.2f}) — gold headwind")
        if dxy is not None:
            if dxy <= -0.3:
                score += 1; reasons.append(f"DXY falling ({dxy:+.2f}) — gold supportive")
            elif dxy >= 0.3:
                score -= 1; reasons.append(f"DXY rising ({dxy:+.2f}) — gold headwind")
        if vix is not None and vix >= 1.0:
            score += 1; reasons.append(f"VIX rising ({vix:+.2f}) — risk-off, gold bid")
    else:  # indices
        if us10 is not None:
            if us10 <= -0.05:
                score += 1; reasons.append(f"10Y falling ({us10:+.2f}) — equity supportive")
            elif us10 >= 0.05:
                score -= 1; reasons.append(f"10Y rising ({us10:+.2f}) — equity headwind")
        if vix is not None:
            if vix <= -1.0:
                score += 1; reasons.append(f"VIX falling ({vix:+.2f}) — risk-on")
            elif vix >= 1.0:
                score -= 1; reasons.append(f"VIX rising ({vix:+.2f}) — risk-off")

    score = max(-2, min(2, score))
    return score, reasons
