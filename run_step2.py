"""Step 2 verification: print latest indicator values per instrument."""

from fetch import fetch_all
from indicators import add_all

data = fetch_all()

COLS = [
    "Close", "EMA20", "EMA50", "EMA200",
    "RSI14", "MACD", "MACD_SIGNAL",
    "ATR14", "BB_UP", "BB_LO",
    "SUPPORT", "RESISTANCE",
]

for name, df in data.items():
    df = add_all(df)
    last = df.iloc[-1]
    print(f"\n=== {name} ===")
    for col in COLS:
        if col in df.columns:
            print(f"  {col:12s} {float(last[col]):.2f}")
