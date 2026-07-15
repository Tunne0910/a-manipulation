import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
d1 = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
d1["time"] = pd.to_datetime(d1["time"], utc=True)
d1 = d1.sort_values("time").reset_index(drop=True)

print("Duplicate dates:", d1["time"].duplicated().sum())

# gap check: consecutive trading-day gaps > 3 calendar days (allow normal weekend = up to 3 days Fri->Mon)
diffs = d1["time"].diff().dt.days
gap_days = diffs[diffs > 3]
print(f"\nGaps > 3 calendar days: {len(gap_days)}")
if len(gap_days) > 0:
    for idx in gap_days.index:
        print(f"  {d1['time'].iloc[idx-1].date()} -> {d1['time'].iloc[idx].date()}  (gap {diffs[idx]} days)")

# degenerate bars: open==high==low==close (flat/placeholder bar)
flat = d1[(d1["open"] == d1["high"]) & (d1["high"] == d1["low"]) & (d1["low"] == d1["close"])]
print(f"\nFully flat OHLC bars (O=H=L=C): {len(flat)}")
if len(flat) > 0:
    print(flat[["time","open","high","low","close"]].head(10))

# range distribution before/after the H1 cutoff to sanity check D1 itself doesn't change character
d1["range"] = d1["high"] - d1["low"]
d1["year"] = d1["time"].dt.year
print("\nD1 range stats by year (sanity check for regime/resolution shift):")
print(d1.groupby("year")["range"].agg(["mean","std","min","max","count"]))

# check price level continuity across the 2017-02-27 H1 cutoff (should be no jump)
around = d1[(d1["time"] >= "2017-02-20") & (d1["time"] <= "2017-03-05")]
print("\nD1 close prices around 2017-02-27 (H1 cutoff date) - checking for discontinuity:")
print(around[["time","open","high","low","close","tick_volume"]].to_string())
