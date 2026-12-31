"""Central configuration for the market analysis tool."""

SYMBOLS = {
    "Gold":   "GC=F",    # COMEX gold futures
    "US30":   "^DJI",    # Dow Jones Industrial Average
    "US100":  "^NDX",    # Nasdaq-100
    "Nasdaq": "^IXIC",   # Nasdaq Composite
}

DEFAULT_PERIOD   = "1y"
DEFAULT_INTERVAL = "1d"
