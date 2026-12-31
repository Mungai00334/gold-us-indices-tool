"""Signal journal - append every signal to a CSV for later review."""

import os
from datetime import datetime

import pandas as pd

JOURNAL_DIR = "data"
JOURNAL_PATH = os.path.join(JOURNAL_DIR, "signals.csv")

COLUMNS = [
    "logged_at", "instrument", "symbol", "direction", "entry",
    "stop_loss", "tp1", "tp2", "tp3", "confidence",
    "d1_score", "macro_score", "bias",
]


def log_signals(signals):
    """Append one row per signal with a direction (LONG/SHORT)."""
    rows = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for s in signals:
        if "direction" not in s:
            continue
        rows.append({
            "logged_at": now,
            "instrument": s["instrument"],
            "symbol": s["symbol"],
            "direction": s["direction"],
            "entry": s["entry"],
            "stop_loss": s["stop_loss"],
            "tp1": s["tp1"],
            "tp2": s["tp2"],
            "tp3": s["tp3"],
            "confidence": s["confidence"],
            "d1_score": s["d1_score"],
            "macro_score": s["macro_score"],
            "bias": s["bias"],
        })

    if not rows:
        return 0

    os.makedirs(JOURNAL_DIR, exist_ok=True)
    df = pd.DataFrame(rows, columns=COLUMNS)

    if os.path.exists(JOURNAL_PATH):
        df.to_csv(JOURNAL_PATH, mode="a", header=False, index=False)
    else:
        df.to_csv(JOURNAL_PATH, index=False)

    return len(rows)


def load_journal():
    if not os.path.exists(JOURNAL_PATH):
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(JOURNAL_PATH)