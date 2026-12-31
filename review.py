"""Review the signal journal."""

from journal import load_journal


def main():
    df = load_journal()
    if df.empty:
        print("Journal is empty - run run_step6.py to log signals first.")
        return

    print("=" * 70)
    print("SIGNAL JOURNAL REVIEW")
    print("=" * 70)
    print(f"Total signals : {len(df)}")
    print(f"Date range    : {df['logged_at'].min()} .. {df['logged_at'].max()}")
    print()

    print("By instrument:")
    for name, grp in df.groupby("instrument"):
        longs = int((grp["direction"] == "LONG").sum())
        shorts = int((grp["direction"] == "SHORT").sum())
        print(f"  {name:8s} {len(grp):>4} signals  "
              f"(LONG {longs}, SHORT {shorts})  "
              f"avg conf {grp['confidence'].mean():.0f}%")

    print()
    print("Last 20 signals:")
    cols = ["logged_at", "instrument", "direction", "entry",
            "stop_loss", "tp1", "confidence"]
    print(df.tail(20)[cols].to_string(index=False))


if __name__ == "__main__":
    main()