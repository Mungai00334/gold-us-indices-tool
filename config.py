"""Central configuration for the market analysis tool."""

# --- Instruments ---
# Base names used throughout the codebase.
INSTRUMENTS = ["Gold", "US30", "US100", "Nasdaq"]

# Broker-dependent symbol candidates. MT5 brokers name things differently:
# XAUUSD vs GOLD vs XAUUSDm, US30 vs DJ30 vs WS30, NAS100 vs USTEC vs NDX100, etc.
# The tool tries each candidate in order and uses the first that exists.
SYMBOL_CANDIDATES = {
    "Gold":   ["XAUUSD", "XAUUSDm", "XAUUSD.a", "XAUUSD.s", "GOLD", "GOLDm", "XAU/USD"],
    "US30":   ["US30", "US30m", "DJ30", "DJI30", "DOW30", "USA30", "US30.cash", "WS30", "YM"],
    "US100":  ["US100", "US100m", "NAS100", "NDX100", "USTEC", "US100.cash", "NQ100", "NAS100m"],
    "Nasdaq": ["NAS100", "NAS100m", "USTEC", "NDX100", "US100", "US100m"],
}

# --- Timeframes ---
SIGNAL_TIMEFRAME  = "M5"     # where entry/exit signals are computed
BIAS_TIMEFRAME    = "D1"     # higher-timeframe bias (EMA200 needs 200+ bars)
BARS_HISTORY      = 500      # bars to fetch on SIGNAL_TIMEFRAME
BARS_DAILY        = 300      # bars to fetch on BIAS_TIMEFRAME

# --- Macro tickers (Yahoo Finance) ---
MACRO_TICKERS = {
    "DXY":  "DX-Y.NYB",   # US Dollar Index
    "VIX":  "^VIX",        # Volatility index
    "US10Y":"^TNX",        # 10Y Treasury yield
}
