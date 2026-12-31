"""Step 4: run indicators on live MT5 data — M5 signal + D1 bias."""

from config import INSTRUMENTS, BARS_HISTORY, BARS_DAILY, SIGNAL_TIMEFRAME, BIAS_TIMEFRAME
from indicators import add_all
from mt5_data import connect, disconnect, discover_symbols, get_rates


COLS = ["Close", "EMA20", "EMA50", "EMA200", "RSI14", "MACD", "MACD_SIGNAL", "ATR14"]


def snapshot(df, cols=COLS):
    if df.empty:
        return {}
    last = df.iloc[-1]
    return {c: float(last[c]) for c in cols if c in df.columns}


def bias_from(snap):
    """Very simple multi-factor bias: -2..+2."""
    if not snap or "EMA200" not in snap:
        return "?", 0
    c = snap["Close"]; e50 = snap["EMA50"]; e200 = snap["EMA200"]; rsi = snap["RSI14"]; macd = snap["MACD"]; sig = snap["MACD_SIGNAL"]
    score = 0
    if c > e200: score += 1
    else:        score -= 1
    if e50 > e200: score += 1
    else:          score -= 1
    if macd > sig: score += 1
    else:          score -= 1
    if rsi > 55:   score += 1
    elif rsi < 45: score -= 1
    if score >= 2: label = "BULLISH"
    elif score <= -2: label = "BEARISH"
    else: label = "NEUTRAL"
    return label, score


def main():
    if not connect():
        print("MT5 connection failed.")
        return

    symbols = discover_symbols()
    print("Symbols:", symbols)

    for name in INSTRUMENTS:
        if name not in symbols:
            print(f"\n=== {name}: MISSING from broker ===")
            continue
        sym = symbols[name]

        print(f"\n{'='*70}")
        print(f"{name}  ({sym})")
        print(f"{'='*70}")

        # Higher-timeframe bias
        d1 = add_all(get_rates(sym, BIAS_TIMEFRAME, BARS_DAILY))
        d1_snap = snapshot(d1)
        if d1_snap:
            bias_label, bias_score = bias_from(d1_snap)
            print(f"\n[{BIAS_TIMEFRAME}] bias = {bias_label} (score {bias_score:+d})")
            for c in COLS:
                if c in d1_snap:
                    print(f"  {c:12s} {d1_snap[c]:>12.2f}")
        else:
            print(f"\n[{BIAS_TIMEFRAME}] no data")

        # Signal-timeframe read
        m5 = add_all(get_rates(sym, SIGNAL_TIMEFRAME, BARS_HISTORY))
        m5_snap = snapshot(m5)
        if m5_snap:
            m5_bias, m5_score = bias_from(m5_snap)
            print(f"\n[{SIGNAL_TIMEFRAME}] bias = {m5_bias} (score {m5_score:+d})")
            for c in COLS:
                if c in m5_snap:
                    print(f"  {c:12s} {m5_snap[c]:>12.2f}")
        else:
            print(f"\n[{SIGNAL_TIMEFRAME}] no data")

    disconnect()


if __name__ == "__main__":
    main()
