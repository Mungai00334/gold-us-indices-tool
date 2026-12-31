"""Backtest the D1 bias rules on historical MT5 data."""

import pandas as pd
from config import INSTRUMENTS
from indicators import add_all
from mt5_data import connect, disconnect, discover_symbols, get_rates

SL_ATR_MULTI = 0.5
TP_R_MULTI = 1.0
MAX_HOLD_BARS = 10
LOOKBACK_DAYS = 1000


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


def backtest_instrument(df):
    df = add_all(df)
    trades = []
    n = len(df)
    i = 200
    while i < n - 1:
        score = d1_bias_score(df, i)
        if abs(score) < 2:
            i += 1
            continue

        direction = "LONG" if score >= 2 else "SHORT"
        entry = float(df["Open"].iloc[i + 1])
        atr = float(df["ATR14"].iloc[i])
        risk = SL_ATR_MULTI * atr
        if risk <= 0 or entry <= 0:
            i += 1
            continue

        if direction == "LONG":
            sl = entry - risk
            tp = entry + TP_R_MULTI * risk
        else:
            sl = entry + risk
            tp = entry - TP_R_MULTI * risk

        exit_price = None
        exit_bar = None
        outcome = None

        for k in range(i + 1, min(i + 1 + MAX_HOLD_BARS, n)):
            high = float(df["High"].iloc[k])
            low = float(df["Low"].iloc[k])
            if direction == "LONG":
                if low <= sl:
                    exit_price, outcome, exit_bar = sl, "SL", k
                    break
                if high >= tp:
                    exit_price, outcome, exit_bar = tp, "TP", k
                    break
            else:
                if high >= sl:
                    exit_price, outcome, exit_bar = sl, "SL", k
                    break
                if low <= tp:
                    exit_price, outcome, exit_bar = tp, "TP", k
                    break

        if exit_price is None:
            exit_bar = min(i + MAX_HOLD_BARS, n - 1)
            exit_price = float(df["Close"].iloc[exit_bar])
            outcome = "TIMEOUT"

        r = ((exit_price - entry) / risk) if direction == "LONG" \
            else ((entry - exit_price) / risk)

        trades.append({
            "entry_time": str(df.index[i + 1])[:10],
            "direction": direction,
            "entry": round(entry, 2),
            "exit": round(exit_price, 2),
            "outcome": outcome,
            "r": round(r, 2),
            "score": score,
        })
        i = exit_bar + 1

    return trades


def summarize(trades):
    if not trades:
        return None
    df = pd.DataFrame(trades)
    wins = int((df["r"] > 0).sum())
    losses = int((df["r"] <= 0).sum())
    return {
        "n": len(df),
        "wins": wins,
        "losses": losses,
        "win_rate": round(100 * wins / len(df), 1),
        "avg_r": round(df["r"].mean(), 3),
        "total_r": round(df["r"].sum(), 2),
        "best_r": round(df["r"].max(), 2),
        "worst_r": round(df["r"].min(), 2),
        "by_outcome": df["outcome"].value_counts().to_dict(),
    }


def main():
    if not connect():
        print("MT5 failed.")
        return

    symbols = discover_symbols()
    for name in INSTRUMENTS:
        if name not in symbols:
            print(f"\n{name}: symbol missing on broker")
            continue
        sym = symbols[name]
        print("\n" + "=" * 70)
        print(f"{name} ({sym})")
        print("=" * 70)
        df = get_rates(sym, "D1", LOOKBACK_DAYS)
        if df.empty:
            print("  no data")
            continue
        print(f"  bars: {len(df)}  ({df.index[0].date()} .. {df.index[-1].date()})")
        if len(df) < 210:
            print("  too few bars for EMA200 + trade")
            continue
        trades = backtest_instrument(df)
        stats = summarize(trades)
        if not stats:
            print("  no signals generated (|score|>=2 rare)")
            continue
        print(f"  trades       : {stats['n']}")
        print(f"  wins/losses  : {stats['wins']}/{stats['losses']}  ({stats['win_rate']}%)")
        print(f"  avg R        : {stats['avg_r']}")
        print(f"  total R      : {stats['total_r']}")
        print(f"  best / worst : {stats['best_r']} / {stats['worst_r']}")
        print(f"  outcomes     : {stats['by_outcome']}")
        print("  last 5 trades:")
        for t in trades[-5:]:
            print(f"    {t['entry_time']} {t['direction']:5s} "
                  f"entry={t['entry']} exit={t['exit']} "
                  f"R={t['r']:+.2f} {t['outcome']}")
    disconnect()


if __name__ == "__main__":
    main()