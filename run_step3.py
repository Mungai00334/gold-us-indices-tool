"""Step 3 verification: MT5 connection, symbol discovery, live prices, history."""

import MetaTrader5 as mt5

from config import INSTRUMENTS, BARS_DAILY, SIGNAL_TIMEFRAME
from mt5_data import (
    connect, disconnect, discover_symbols,
    get_rates, get_current_price,
)


def main() -> None:
    print("=== MT5 connection ===")
    if not connect():
        print("FAILED. Is the MT5 terminal running and logged in?")
        return

    ti = mt5.terminal_info()
    if ti:
        print(f"  terminal  : {ti.name}  build {ti.build}")
        print(f"  company   : {ti.company}")
    ai = mt5.account_info()
    if ai:
        print(f"  account   : {ai.login} @ {ai.server}")
        print(f"  balance   : {ai.balance} {ai.currency}")

    print("\n=== Symbol discovery ===")
    symbols = discover_symbols()
    for name in INSTRUMENTS:
        if name in symbols:
            print(f"  {name:8s} -> {symbols[name]}")
        else:
            print(f"  {name:8s} -> NOT FOUND (broker uses a different name)")

    if not symbols:
        print("\nNo symbols matched. Add your broker's symbol names to "
              "SYMBOL_CANDIDATES in config.py.")
        disconnect()
        return

    print("\n=== Latest bid/ask ===")
    for name, sym in symbols.items():
        p = get_current_price(sym)
        if p:
            spread = p["ask"] - p["bid"]
            print(f"  {name:8s} ({sym:12s}) bid={p['bid']:.2f}  ask={p['ask']:.2f}  spread={spread:.2f}")

    print(f"\n=== Recent {SIGNAL_TIMEFRAME} bars (last 3) ===")
    for name, sym in symbols.items():
        df = get_rates(sym, SIGNAL_TIMEFRAME, 3)
        print(f"\n  {name} ({sym}):")
        if df.empty:
            print("    EMPTY")
        else:
            print(df.to_string())

    print(f"\n=== {BARS_DAILY} daily bars available? ===")
    for name, sym in symbols.items():
        df = get_rates(sym, "D1", BARS_DAILY)
        print(f"  {name:8s} rows={len(df)}  first={df.index[0].date() if len(df) else '-'}  last={df.index[-1].date() if len(df) else '-'}")

    disconnect()


if __name__ == "__main__":
    main()
