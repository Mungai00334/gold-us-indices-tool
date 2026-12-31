"""Central configuration for the market analysis tool."""

# --- Instruments ---
INSTRUMENTS = ["Gold", "US30", "US100"]

# Broker-dependent symbol candidates.
SYMBOL_CANDIDATES = {
    "Gold":  ["XAUUSD", "XAUUSDm", "XAUUSD.a", "XAUUSD.s", "GOLD", "GOLDm", "XAU/USD"],
    "US30":  ["US30", "US30m", "DJ30", "DJI30", "DOW30", "USA30", "US30.cash", "WS30", "YM"],
    "US100": ["USTEC", "US100", "US100m", "NAS100", "NDX100", "US100.cash", "NQ100", "NAS100m"],
}

# --- Timeframes ---
SIGNAL_TIMEFRAME  = "M5"     # where entry/exit signals are computed
BIAS_TIMEFRAME    = "D1"     # higher-timeframe bias (EMA200 needs 200+ bars)
BARS_HISTORY      = 500      # bars to fetch on SIGNAL_TIMEFRAME
BARS_DAILY        = 300      # bars to fetch on BIAS_TIMEFRAME

# --- Macro tickers (Yahoo Finance) ---
MACRO_TICKERS = {
    "DXY":   "DX-Y.NYB",
    "VIX":   "^VIX",
    "US10Y": "^TNX",
}
