"""Simple local briefing - no LLM."""

def local_briefing(signals_list, macro):
    lines = []
    for s in signals_list:
        if "direction" in s:
            lines.append(
                f"{s['instrument']}: {s['direction']} @ {s['entry']} | "
                f"SL {s['stop_loss']} | TP1 {s['tp1']} | conf {s['confidence']}%"
            )
        else:
            lines.append(f"{s['instrument']}: {s.get('action', 'NO TRADE')}")
    return "\n".join(lines) if lines else "No signals."