"""Live signal dashboard - Streamlit, auto-refreshes from MT5."""

from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from streamlit_autorefresh import st_autorefresh

load_dotenv()

from config import (
    INSTRUMENTS, BARS_HISTORY, BARS_DAILY,
    SIGNAL_TIMEFRAME, BIAS_TIMEFRAME,
)
from briefing import deepseek_briefing
from fundamentals import get_macro, macro_score
from indicators import add_all
from mt5_data import connect, disconnect, discover_symbols, get_rates
from signals import compute_signal

st.set_page_config(page_title="Gold / US30 / US100", layout="wide")
st_autorefresh(interval=15_000, key="auto_refresh")

st.title("Gold / US30 / US100 - Live Signal Dashboard")
st.caption("Algorithmic output only. Not financial advice. "
           "Validate on demo before risking capital.")


@st.cache_data(ttl=15)
def load_all():
    macro = get_macro()
    if not connect():
        return {"error": "MT5 connection failed - is the terminal running and logged in?"}
    symbols = discover_symbols()
    signals = []
    frames = {}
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
            signals.append(sig)
        frames[name] = {"d1": add_all(d1), "m5": add_all(m5)}
    disconnect()
    return {
        "macro": macro,
        "signals": signals,
        "frames": frames,
        "loaded_at": datetime.now().strftime("%H:%M:%S"),
    }


data = load_all()
if "error" in data:
    st.error(data["error"])
    st.stop()

st.sidebar.header("Controls")
if st.sidebar.button("Refresh now"):
    st.cache_data.clear()
    st.rerun()
st.sidebar.caption("Auto-refresh: every 15s")
st.sidebar.caption(f"Last fetch: {data.get('loaded_at', '---')}")

st.subheader("Macro backdrop")
macro = data["macro"]
keys = ["fed_funds", "us10y", "real_yield_10", "spread_10_2", "dxy", "vix", "spx"]
cols = st.columns(4)
for i, k in enumerate(keys):
    with cols[i % 4]:
        v = (macro.get(k) or {}).get("value")
        ch = (macro.get(k) or {}).get("change")
        st.metric(
            k.upper(),
            f"{v:.2f}" if v is not None else "---",
            f"{ch:+.2f}" if ch is not None else None,
        )

st.subheader("Signals")
for s in data["signals"]:
    with st.container(border=True):
        c1, c2, c3 = st.columns([2, 3, 1])
        with c1:
            direction = s.get("direction", "NO TRADE")
            color = {"LONG": "[LONG]", "SHORT": "[SHORT]"}.get(direction, "[--]")
            st.markdown(f"### {color} {s['instrument']} - {direction}")
            st.caption(f"Symbol: `{s['symbol']}` - D1 {s['bias']} (score {s['d1_score']:+d})")
        with c2:
            if "stop_loss" in s:
                st.markdown(
                    f"**Entry** `{s['entry']}` - **SL** `{s['stop_loss']}` - "
                    f"**Risk** `{s['risk']}`"
                )
                st.markdown(
                    f"**TP1** `{s['tp1']}` - **TP2** `{s['tp2']}` - **TP3** `{s['tp3']}`"
                )
                st.markdown(
                    f"**Trail** from `{s['trail_start']}`, distance `{s['trail_distance']}`"
                )
            else:
                st.markdown(s.get("action", ""))
            for r in s.get("macro_reasons", []):
                st.caption(f"- {r}")
        with c3:
            st.metric("Confidence", f"{s['confidence']}%")

st.subheader("Price charts (last 200 M5 bars)")
for name, frames in data["frames"].items():
    with st.expander(f"{name}"):
        m5 = frames["m5"]
        st.line_chart(m5[["Close", "EMA20", "EMA50"]].tail(200), height=260)
        st.caption("Close / EMA20 / EMA50")

st.subheader("DeepSeek briefing")
if st.button("Generate briefing"):
    with st.spinner("Calling DeepSeek..."):
        txt = deepseek_briefing(data["signals"], macro)
    st.write(txt)
