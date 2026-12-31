"""Walk-forward validation: train on early data, test on late data."""

from indicators import add_all
from mt5_data import connect, disconnect, discover_symbols, get_rates

LOOKBACK_DAYS = 1000
MAX_HOLD_BARS = 20
SL_MULT = 0.5
TRAIN_FRACTION = 0.65

COSTS = {"Gold": 1.10, "US30": 4.50, "US100": 3.50}

# Focus on the top candidates per instrument
CONFIGS = {
    "Gold":  [(2, 3.0), (3, 3.0), (2, 2.0), (3, 2.0)],
    "US30":  [(2, 3.0), (3, 3.0)],
    "US100": [(3, 2.0), (3, 3.0)],
}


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


def backtest_with_dates(df, threshold, tp_mult, cost_points):
    trades = []
    n = len(df)
    i = 200
    while i < n - 1:
        score = d1_bias_score(df, i)
        if abs(score) < threshold:
            i += 1
            continue
        direction = "LONG" if score >= threshold else "SHORT"
        entry = float(df["Open"].iloc[i + 1]) + (cost_points / 2 if direction == "LONG"
                                                 else -cost_points / 2)
        atr = float(df["ATR14"].iloc[i])
        risk = SL_MULT * atr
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
        exit_price -= (cost_points / 2) if direction == "LONG" else -(cost_points / 2)
        r = ((exit_price - entry) / risk) if direction == "LONG" \
            else ((entry - exit_price) / risk)
        trades.append({"entry_time": df.index[i + 1], "r": r})
        i = exit_bar + 1
    return trades


def stats(rs):
    if not rs:
        return None
    w = sum(1 for r in rs if r > 0)
    return {
        "n": len(rs),
        "win": round(100 * w / len(rs), 1),
        "avg": round(sum(rs) / len(rs), 3),
        "tot": round(sum(rs), 2),
    }


def main():
    connect()
    symbols = discover_symbols()
    for name, configs in CONFIGS.items():
        if name not in symbols:
            continue
        sym = symbols[name]
        df = get_rates(sym, "D1", LOOKBACK_DAYS)
        if df.empty or len(df) < 210:
            continue
        df = add_all(df)
        cost = COSTS.get(name, 5.0)
        cutoff = df.index[int(TRAIN_FRACTION * len(df))]

        print("\n" + "=" * 78)
        print(f"{name} ({sym})   costs ~{cost:.2f} pts   split at {cutoff.date()}")
        print("=" * 78)
        print(f"{'thr':>4} {'tp':>5} | {'TRAIN n':>7} {'win%':>6} {'avgR':>7} {'totR':>8} "
              f"| {'TEST n':>6} {'win%':>6} {'avgR':>7} {'totR':>8}")
        print("-" * 78)

        for thr, tp in configs:
            all_t = backtest_with_dates(df, thr, tp, cost)
            train = [t["r"] for t in all_t if t["entry_time"] < cutoff]
            test  = [t["r"] for t in all_t if t["entry_time"] >= cutoff]
            ts, es = stats(train), stats(test)
            if not ts or not es:
                continue
            print(f"{thr:>4} {tp:>5.1f} | "
                  f"{ts['n']:>7} {ts['win']:>5.1f}% {ts['avg']:>7.3f} {ts['tot']:>8.2f} "
                  f"| {es['n']:>6} {es['win']:>5.1f}% {es['avg']:>7.3f} {es['tot']:>8.2f}")
    disconnect()


if __name__ == "__main__":
    main()