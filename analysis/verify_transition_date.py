import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
df["time"] = pd.to_datetime(df["time"], utc=True)
df["date"] = df["time"].dt.date
df["weekday"] = df["time"].dt.day_name()
per_day = df.groupby("date").size()
per_day.index = pd.to_datetime(per_day.index)

window = per_day[(per_day.index >= "2017-01-01") & (per_day.index <= "2017-03-10")]
wd = pd.to_datetime(window.index).day_name()
for d, n, w in zip(window.index, window.values, wd):
    print(d.date(), w, n)
