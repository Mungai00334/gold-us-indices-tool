"""Signal engine: entry, stop loss, take profits, trailing stop rule.

Logic
-----
1. Higher-timeframe (D1) bias decides direction — no counter-trend trades.
2. Entry = current price on signal timeframe (M5).
3. Stop loss = tighter of {recent swing, entry +/- 1.5 * ATR14(M5)}.
4. TP1 = +1R, TP2 = +2R, TP3 = +3R.
5. Trailing rule: once price reaches +1R, move SL to breakeven,
   then trail SL by 1.5*ATR behind the extreme close.
6. Confidence blends D1 score + macro score.
"""

from indicators import add_all


def _d1_bias_score(d1):
    c = float(d1["Close"].iloc[-1])
    e50 = float(d1["EMA50"].iloc[-1])
    e200 = float(d1["EMA200"].iloc[-1])
    rsi = float(d1["RSI14"].iloc[-1])
    macd = float(d1["MACD"].iloc[-1])
    sig = float(d1["MACD_SIGNAL"].iloc[-1])

    score = 0
    score += 1 if c > e200 else -1
    score += 1 if e50 > e200 else -1
    score += 1 if macd > sig else -1
    if rsi > 55:   score += 1
    elif rsi < 45: score -= 1
    return score


def compute_signal(name, symbol, d1_df, m5_df, macro_score):
    d1 = add_all(d1_df)
    m5 = add_all(m5_df)
    if d1.empty or m5.empty:
        return None

    d1_score = _d1_bias_score(d1)
    if d1_score >= 2:
        bias = "BULLISH"
    elif d1_score <= -2:
        bias = "BEARISH"
    else:
        bias = "NEUTRAL"

    m5_last = m5.iloc[-1]
    entry = float(m5_last["Close"])
    atr = float(m5_last["ATR14"])

    if bias == "NEUTRAL":
        return {
            "instrument": name, "symbol": symbol, "bias": bias,
            "action": "NO TRADE — D1 neutral",
            "d1_score": d1_score, "macro_score": macro_score,
            "confidence": 30,
            "entry": round(entry, 2), "atr": round(atr, 2),
        }

    if bias == "BULLISH":
        direction = "LONG"
        recent_low = float(m5["Low"].iloc[-5:].min())
        sl = min(recent_low, entry - 1.5 * atr)
        risk = entry - sl
        tp1 = entry + 1 * risk
        tp2 = entry + 2 * risk
        tp3 = entry + 3 * risk
        trail_start = entry + risk        # move to breakeven at +1R
    else:
        direction = "SHORT"
        recent_high = float(m5["High"].iloc[-5:].max())
        sl = max(recent_high, entry + 1.5 * atr)
        risk = sl - entry
        tp1 = entry - 1 * risk
        tp2 = entry - 2 * risk
        tp3 = entry - 3 * risk
        trail_start = entry - risk

    trail_distance = 1.5 * atr

    # Confidence 0-100
    confidence = 50 + 8 * abs(d1_score) + 10 * abs(macro_score)
    confidence = max(0, min(100, int(confidence)))

    return {
        "instrument": name,
        "symbol": symbol,
        "direction": direction,
        "bias": bias,
        "entry": round(entry, 2),
        "stop_loss": round(sl, 2),
        "risk": round(risk, 2),
        "tp1": round(tp1, 2),
        "tp2": round(tp2, 2),
        "tp3": round(tp3, 2),
        "trail_start": round(trail_start, 2),
        "trail_distance": round(trail_distance, 2),
        "atr": round(atr, 2),
        "d1_score": d1_score,
        "macro_score": macro_score,
        "confidence": confidence,
    }
