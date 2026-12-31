"""Step 6: full pipeline + DeepSeek briefing + journal logging."""

from briefing import deepseek_briefing
from config import (
    INSTRUMENTS, BARS_HISTORY, BARS_DAILY,
    SIGNAL_TIMEFRAME, BIAS_TIMEFRAME,
)
from fundamentals import get_macro, macro_score
from journal import log_signals
from mt5_data import connect, disconnect, discover_symbols, get_rates
from signals import compute_signal


def label(sig):
    if not sig.get("tradeable", False):
        return "[CONTEXT ONLY - do not trade]"
    return "[TRADEABLE]"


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
            continue
        sym = symbols[name]
        d1 = get_rates(sym, BIAS_TIMEFRAME, BARS_DAILY)
        m5 = get_rates(sym, SIGNAL_TIMEFRAME, BARS_HISTORY)
        if d1.empty or m5.empty:
            continue
        m_score, m_reasons = macro_score(name, macro)
        sig = compute_signal(name, sym, d1, m5, m_score)
        if sig:
            sig["macro_reasons"] = m_reasons
            results.append(sig)
    disconnect()

    n_logged = log_signals(results)
    print(f"\n(logged {n_logged} signal(s) to data/signals.csv)")

    print("\n" + "=" * 78)
    print("SIGNALS")
    print("=" * 78)
    for s in results:
        print(f"\n--- {s['instrument']} ({s['symbol']})  {label(s)} ---")
        if "direction" not in s:
            print(f"  {s['action']}")
            print(f"  Entry (ref): {s['entry']}  D1={s['d1_score']:+d}  "
                  f"Macro={s['macro_score']:+d}  Conf={s['confidence']}%")
            continue
        print(f"  Direction : {s['direction']}  (D1 {s['bias']} score {s['d1_score']:+d})")
        print(f"  Entry     : {s['entry']}")
        print(f"  SL        : {s['stop_loss']}   risk = {s['risk']}")
        print(f"  TP1/2/3   : {s['tp1']} / {s['tp2']} / {s['tp3']}  "
              f"(TP3 = {s['tp_multiple']}R)")
        print(f"  Trail     : breakeven at {s['trail_start']}, "
              f"distance {s['trail_distance']}")
        print(f"  ATR M5/D1 : {s['m5_atr']} / {s['d1_atr']}")
        print(f"  Macro     : {s['macro_score']:+d}")
        for r in s.get("macro_reasons", []):
            print(f"      - {r}")
        print(f"  Confidence: {s['confidence']}%")

    print("\n" + "=" * 78)
    print("DEEPSEEK BRIEFING")
    print("=" * 78)
    print(deepseek_briefing(results, macro))
    print("\nDISCLAIMER: algorithmic output only. Not financial advice.\n")


if __name__ == "__main__":
    main()