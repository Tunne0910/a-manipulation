import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
df["time"] = pd.to_datetime(df["time"], utc=True)
df["date"] = df["time"].dt.date
df["hour"] = df["time"].dt.hour

pre = df[df["date"] < pd.Timestamp("2017-02-27").date()]
print("Pre-2017-02-27 rows:", len(pre), "unique days:", pre['date'].nunique())
print("Hour distribution (should be all 0 if claim is right):")
print(pre["hour"].value_counts())

post = df[df["date"] >= pd.Timestamp("2017-02-27").date()]
print("\nPost-2017-02-27 rows:", len(post))
print("Any single-bar Monday-Friday days remaining?")
per_day = post.groupby("date").size()
per_day.index = pd.to_datetime(per_day.index)
wd = per_day.index.day_name()
low_weekday = per_day[(per_day <= 3) & (~wd.isin(["Sunday"]))]
print(f"count of weekday (non-Sunday) days with <=3 bars post-cutoff: {len(low_weekday)}")
print(low_weekday.head(20))
