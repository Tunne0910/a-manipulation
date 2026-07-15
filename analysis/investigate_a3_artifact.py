import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
h1 = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
h1["time"] = pd.to_datetime(h1["time"], utc=True)
h1["hour"] = h1["time"].dt.hour
h1["date"] = h1["time"].dt.date
h1["weekday"] = h1["time"].dt.day_name()

daily_high = h1.loc[h1.groupby("date")["high"].idxmax()][["date", "hour", "weekday"]]
daily_low = h1.loc[h1.groupby("date")["low"].idxmin()][["date", "hour", "weekday"]]

hour0_high = daily_high[daily_high["hour"] == 0]
print("Weekday breakdown of daily-HIGH-at-hour-0 (n=%d):" % len(hour0_high))
print(hour0_high["weekday"].value_counts())

hour0_low = daily_low[daily_low["hour"] == 0]
print("\nWeekday breakdown of daily-LOW-at-hour-0 (n=%d):" % len(hour0_low))
print(hour0_low["weekday"].value_counts())

print("\nOverall weekday counts in dataset (n=%d days):" % h1["date"].nunique())
print(h1.drop_duplicates("date")["weekday"].value_counts())
