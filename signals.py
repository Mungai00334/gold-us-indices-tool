"""Signal engine: entry, stop loss, take profits, trailing stop rule."""

from config import TP_MULTIPLES, TRADEABLE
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

    entry = float(m5["Close"].iloc[-1])
    m5_atr = float(m5["ATR14"].iloc[-1])
    d1_atr = float(d1["ATR14"].iloc[-1])
    risk_unit = max(1.5 * m5_atr, 0.5 * d1_atr)

    tradeable = name in TRADEABLE

    if bias == "NEUTRAL":
        return {
            "instrument": name, "symbol": symbol, "bias": bias,
            "action": "NO TRADE - D1 neutral",
            "tradeable": tradeable,
            "d1_score": d1_score, "macro_score": macro_score,
            "confidence": 30,
            "entry": round(entry, 2),
            "m5_atr": round(m5_atr, 2),
            "d1_atr": round(d1_atr, 2),
        }

    tp_mult = TP_MULTIPLES.get(name, 2.0)
    direction = "LONG" if bias == "BULLISH" else "SHORT"
    sl = entry - risk_unit if direction == "LONG" else entry + risk_unit
    sign = 1 if direction == "LONG" else -1
    tp1 = entry + sign * 1.0 * risk_unit
    tp2 = entry + sign * 2.0 * risk_unit
    tp3 = entry + sign * tp_mult * risk_unit
    trail_start = entry + sign * 1.0 * risk_unit

    confidence = 40 + 7 * abs(d1_score) + 9 * abs(macro_score)
    confidence = max(20, min(86, int(confidence)))

    return {
        "instrument": name,
        "symbol": symbol,
        "direction": direction,
        "bias": bias,
        "tradeable": tradeable,
        "entry": round(entry, 2),
        "stop_loss": round(sl, 2),
        "risk": round(risk_unit, 2),
        "tp1": round(tp1, 2),
        "tp2": round(tp2, 2),
        "tp3": round(tp3, 2),
        "trail_start": round(trail_start, 2),
        "trail_distance": round(risk_unit, 2),
        "tp_multiple": tp_mult,
        "m5_atr": round(m5_atr, 2),
        "d1_atr": round(d1_atr, 2),
        "d1_score": d1_score,
        "macro_score": macro_score,
        "confidence": confidence,
    }