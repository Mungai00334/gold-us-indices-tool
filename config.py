"""Central configuration for the market analysis tool."""

# --- Instruments ---
INSTRUMENTS = ["Gold", "US30", "US100"]

# Validated by walk-forward: only Gold has a real edge after costs.
TRADEABLE = ["Gold"]

# Per-instrument TP multiple (from backtest sweep, walk-forward confirmed for Gold).
TP_MULTIPLES = {
    "Gold":  3.0,
    "US30":  2.0,
    "US100": 2.0,
}

# Broker-dependent symbol candidates.
SYMBOL_CANDIDATES = {
    "Gold":  ["XAUUSD", "XAUUSDm", "XAUUSD.a", "XAUUSD.s", "GOLD", "GOLDm", "XAU/USD"],
    "US30":  ["US30", "US30m", "DJ30", "DJI30", "DOW30", "USA30", "US30.cash", "WS30", "YM"],
    "US100": ["USTEC", "US100", "US100m", "NAS100", "NDX100", "US100.cash", "NQ100", "NAS100m"],
}

SIGNAL_TIMEFRAME  = "M5"
BIAS_TIMEFRAME    = "D1"
BARS_HISTORY      = 500
BARS_DAILY        = 300

MACRO_TICKERS = {
    "DXY":   "DX-Y.NYB",
    "VIX":   "^VIX",
    "US10Y": "^TNX",
}