"""Step 1 verification: download data and print a summary."""

from fetch import fetch_all

data = fetch_all()

print("\n=== Latest close prices ===")
if not data:
    print("No data downloaded.")
else:
    for name, df in data.items():
        last = df.iloc[-1]
        print(
            f"{name:8s} | {df.index[-1].date()} | "
            f"close = {float(last['Close']):.2f} | rows = {len(df)}"
        )
