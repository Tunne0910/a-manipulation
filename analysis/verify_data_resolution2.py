import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
df["time"] = pd.to_datetime(df["time"], utc=True)
df["date"] = df["time"].dt.date
per_day = df.groupby("date").size()
per_day.index = pd.to_datetime(per_day.index)

print("Bars/day by YEAR (mean, min, max, count of days with <=2 bars):")
by_year = per_day.groupby(per_day.index.year)
for year, grp in by_year:
    low = (grp <= 2).sum()
    print(f"{year}: n_days={len(grp)}, mean_bars={grp.mean():.1f}, min={grp.min()}, max={grp.max()}, days_with<=2bars={low}")

print("\nAll low-res (<=2 bars) days from 2018 onward (should be ~0 if cutoff theory right):")
low_res = per_day[per_day <= 2]
low_res_recent = low_res[low_res.index >= "2018-01-01"]
print(f"count: {len(low_res_recent)}")
print(low_res_recent.head(30))
print("...")
print(low_res_recent.tail(30))
