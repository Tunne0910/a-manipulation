import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def check(freq):
    print(f"\n{'='*90}\nCheck resolution: xauusd_{freq}.csv\n{'='*90}")
    df = pd.read_csv(DATA_DIR / f"xauusd_{freq}.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df["date"] = df["time"].dt.date
    per_day = df.groupby("date").size()
    print(f"Total rows: {len(df)}, total days: {per_day.shape[0]}")
    print(f"bars/day distribution: min={per_day.min()}, max={per_day.max()}, median={per_day.median()}")
    print("Value counts of bars/day (top 15):")
    print(per_day.value_counts().sort_index().head(20))

    # find the transition: first date where bars/day jumps to "normal" and stays there
    low_res_days = per_day[per_day <= 2]
    if len(low_res_days) > 0:
        print(f"\nDays with <=2 bars/day: {len(low_res_days)}")
        print(f"First such day: {low_res_days.index.min()}, last such day: {low_res_days.index.max()}")
    high_res_days = per_day[per_day >= 15]
    if len(high_res_days) > 0:
        print(f"Days with >=15 bars/day: {len(high_res_days)}")
        print(f"First such day: {high_res_days.index.min()}, last such day: {high_res_days.index.max()}")

    # explicit boundary check around 2016-12-30 / 2017-01-03
    import datetime
    for d in [datetime.date(2016,12,28), datetime.date(2016,12,29), datetime.date(2016,12,30),
              datetime.date(2017,1,1), datetime.date(2017,1,2), datetime.date(2017,1,3), datetime.date(2017,1,4)]:
        if d in per_day.index:
            print(f"  {d}: {per_day[d]} bars")
        else:
            print(f"  {d}: (no data / weekend)")

check("h1")
check("d1")
