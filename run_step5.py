"""Step 5: full pipeline — MT5 data + indicators + fundamentals + signals."""

from config import INSTRUMENTS, BARS_HISTORY, BARS_DAILY, SIGNAL_TIMEFRAME, BIAS_TIMEFRAME
from fundamentals import get_macro, macro_score
from mt5_data import connect, disconnect, discover_symbols, get_rates
from signals import compute_signal


def fmt(x):
    return "---" if x is None else f"{x:,.2f}"


def main():
    print("Fetching macro / fundamental data ...")
    macro = get_macro()

    if not connect():
        print("MT5 connection failed.")
        return

    symbols = discover_symbols()
    results = []

    for name in INSTRUMENTS:
        if name not in symbols:
            print(f"{name}: missing symbol on broker")
            continue
        sym = symbols[name]

        d1 = get_rates(sym, BIAS_TIMEFRAME, BARS_DAILY)
        m5 = get_rates(sym, SIGNAL_TIMEFRAME, BARS_HISTORY)
        if d1.empty or m5.empty:
            print(f"{name}: no data")
            continue

        m_score, m_reasons = macro_score(name, macro)
        sig = compute_signal(name, sym, d1, m5, m_score)
        if sig:
            sig["macro_reasons"] = m_reasons
            results.append(sig)

    disconnect()

    # -------- print --------
    print("\n" + "=" * 78)
    print("MACRO SNAPSHOT")
    print("=" * 78)
    for k in ["fed_funds", "us10y", "us2y", "spread_10_2", "real_yield_10", "dxy", "vix", "spx"]:
        v = (macro.get(k) or {})
        print(f"  {k:15s} value={fmt(v.get('value'))}  change={fmt(v.get('change'))}")

    print("\n" + "=" * 78)
    print("SIGNALS (algorithmic — not financial advice)")
    print("=" * 78)
    for s in results:
        print(f"\n--- {s['instrument']} ({s['symbol']}) ---")
        if s["bias"] == "NEUTRAL":
            print(f"  Action        : {s['action']}")
            print(f"  Entry (ref)   : {s['entry']}")
            print(f"  D1 score      : {s['d1_score']:+d}  Macro score: {s['macro_score']:+d}")
            print(f"  Confidence    : {s['confidence']}%")
            continue

        print(f"  Direction     : {s['direction']}   (D1 {s['bias']}  score {s['d1_score']:+d})")
        print(f"  Entry         : {s['entry']}")
        print(f"  Stop loss     : {s['stop_loss']}   (risk = {s['risk']})")
        print(f"  TP1 / TP2 / TP3 : {s['tp1']} / {s['tp2']} / {s['tp3']}")
        print(f"  Trailing      : move SL to breakeven at {s['trail_start']}, "
              f"then trail {s['trail_distance']} behind extreme close")
        print(f"  ATR(14, M5)   : {s['atr']}")
        print(f"  Macro score   : {s['macro_score']:+d}")
        for r in s.get("macro_reasons", []):
            print(f"      · {r}")
        print(f"  Confidence    : {s['confidence']}%")

    print("\nDISCLAIMER: algorithmic output only. Not financial advice.")
    print("Validate on demo/backtest before risking capital.\n")


if __name__ == "__main__":
    main()
