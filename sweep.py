"""Parameter sweep - find configurations with positive edge."""

from config import INSTRUMENTS
from indicators import add_all
from mt5_data import connect, disconnect, discover_symbols, get_rates

LOOKBACK_DAYS = 1000
MAX_HOLD_BARS = 20
TP_MULTS = [1.0, 1.5, 2.0, 2.5, 3.0]
THRESHOLDS = [2, 3]
SL_MULTIS = [0.5]


def d1_bias_score(df, i):
    if i < 200:
        return 0
    close = float(df["Close"].iloc[i])
    e50 = float(df["EMA50"].iloc[i])
    e200 = float(df["EMA200"].iloc[i])
    rsi = float(df["RSI14"].iloc[i])
    macd = float(df["MACD"].iloc[i])
    sig = float(df["MACD_SIGNAL"].iloc[i])
    score = 0
    score += 1 if close > e200 else -1
    score += 1 if e50 > e200 else -1
    score += 1 if macd > sig else -1
    if rsi > 55:
        score += 1
    elif rsi < 45:
        score -= 1
    return score


def run_backtest(df, threshold, sl_mult, tp_mult):
    trades = []
    n = len(df)
    i = 200
    while i < n - 1:
        score = d1_bias_score(df, i)
        if abs(score) < threshold:
            i += 1
            continue
        direction = "LONG" if score >= threshold else "SHORT"
        entry = float(df["Open"].iloc[i + 1])
        atr = float(df["ATR14"].iloc[i])
        risk = sl_mult * atr
        if risk <= 0:
            i += 1
            continue
        sl = entry - risk if direction == "LONG" else entry + risk
        tp = entry + tp_mult * risk if direction == "LONG" else entry - tp_mult * risk

        exit_price = None
        exit_bar = None
        for k in range(i + 1, min(i + 1 + MAX_HOLD_BARS, n)):
            h = float(df["High"].iloc[k])
            l = float(df["Low"].iloc[k])
            if direction == "LONG":
                if l <= sl:
                    exit_price, exit_bar = sl, k
                    break
                if h >= tp:
                    exit_price, exit_bar = tp, k
                    break
            else:
                if h >= sl:
                    exit_price, exit_bar = sl, k
                    break
                if l <= tp:
                    exit_price, exit_bar = tp, k
                    break
        if exit_price is None:
            exit_bar = min(i + MAX_HOLD_BARS, n - 1)
            exit_price = float(df["Close"].iloc[exit_bar])
        r = ((exit_price - entry) / risk) if direction == "LONG" \
            else ((entry - exit_price) / risk)
        trades.append(r)
        i = exit_bar + 1
    return trades


def main():
    connect()
    symbols = discover_symbols()
    for name in INSTRUMENTS:
        if name not in symbols:
            continue
        sym = symbols[name]
        df = get_rates(sym, "D1", LOOKBACK_DAYS)
        if df.empty or len(df) < 210:
            continue
        df = add_all(df)
        print("\n" + "=" * 70)
        print(f"{name} ({sym})")
        print("=" * 70)
        print(f"{'thr':>4} {'sl':>5} {'tp':>5} {'n':>5} {'win%':>7} {'avgR':>8} {'totalR':>9}")
        for thresh in THRESHOLDS:
            for sl in SL_MULTIS:
                for tp in TP_MULTS:
                    rs = run_backtest(df, thresh, sl, tp)
                    if not rs:
                        continue
                    w = sum(1 for r in rs if r > 0)
                    print(f"{thresh:>4} {sl:>5.2f} {tp:>5.1f} {len(rs):>5} "
                          f"{100*w/len(rs):>6.1f}% {sum(rs)/len(rs):>8.3f} {sum(rs):>9.2f}")
    disconnect()


if __name__ == "__main__":
    main()