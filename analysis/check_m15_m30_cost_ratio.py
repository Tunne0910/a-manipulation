"""Buoc 2-3 (prompt_claude_code_pull_m15_m30_cost_first.md): TRUOC KHI test bat ky
tin hieu nao o M15/M30 - tinh ATR(14) hien tai, SL=2xATR quy doi $, % von $200, VA
uoc tinh so bar doc lap kha dung (statistical power) - dung dung cach da lam voi H1
trong test_group_q1_g2_narrow_sl.py (ATR H1=$23.15 -> SL=2xATR=23.1% von).

Day la bai hoc dat nhat cua du an (SL=2xATR chua tung reframe theo $200 cho toi rat
muon o H1) - KHONG lap lai o M15/M30. Neu ty le chi phi/R te hon ro ret H1 -> dung lai,
KHONG test tin hieu (tranh lang phi cong suc o 1 khung da biet truoc bat loi ve toan hoc).
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ATR_PERIOD = 14
CAPITAL = 200.0
LIVE_SPREAD_DOLLAR = 0.24  # Standard, Observed - xem real_cost_and_account_type_report.md


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def analyze(name, path, cutoff=None):
    df = pd.read_csv(path, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    if cutoff is not None:
        df = df[df["time"] >= cutoff].reset_index(drop=True)
    high, low, close = df["high"].values, df["low"].values, df["close"].values
    atr = compute_atr(high, low, close, ATR_PERIOD)
    atr_recent = atr[~np.isnan(atr)][-1]
    sl2atr = 2 * atr_recent
    pct = 100 * sl2atr / CAPITAL
    n = len(df)
    span_days = (df["time"].iloc[-1] - df["time"].iloc[0]).total_seconds() / 86400

    # ty le chi phi co dinh / R: 1R = SL = 2xATR; chi phi co dinh = spread $0.24 (0.01 lot)
    cost_over_R_pct = 100 * LIVE_SPREAD_DOLLAR / sl2atr

    print(f"=== {name} ===")
    print(f"  n_bar={n:,}  {df['time'].iloc[0]} -> {df['time'].iloc[-1]}  "
          f"(~{span_days:.1f} ngay, ~{span_days/365.25:.2f} nam)")
    print(f"  ATR(14) hien tai = ${atr_recent:.2f}")
    print(f"  SL=2xATR = ${sl2atr:.2f} = {pct:.1f}% von $200")
    print(f"  Chi phi co dinh ($0.24 Standard) / 1R(=SL) = {cost_over_R_pct:.2f}%")
    print()
    return dict(name=name, n=n, span_days=span_days, atr=atr_recent, sl2atr=sl2atr,
                pct_capital=pct, cost_over_R_pct=cost_over_R_pct)


results = []
results.append(analyze("M1  (2026-03-20 -> nay, ~3.5 thang)", DATA_DIR / "xauusd_m1.csv"))
results.append(analyze("M5  (2025-02-25 -> nay, ~16.9 thang)", DATA_DIR / "xauusd_m5.csv"))
results.append(analyze("M15 (2022-04-11 -> nay, ~4.24 nam)", DATA_DIR / "xauusd_m15.csv"))
results.append(analyze("M30 (2018-01-10 -> nay, ~8.49 nam)", DATA_DIR / "xauusd_m30.csv"))
results.append(analyze("H1  (tu 2017-02-27, cutoff du an)", DATA_DIR / "xauusd_h1.csv",
                        cutoff=pd.Timestamp("2017-02-27", tz="UTC")))
results.append(analyze("D1  (toan bo lich su)", DATA_DIR / "xauusd_d1.csv"))

print("=== BANG SO SANH TONG HOP (sap xep theo khung thoi gian tang dan) ===")
print(f"{'Khung':6s} {'n_bar':>10s} {'nam du lieu':>12s} {'ATR($)':>8s} {'SL=2xATR($)':>12s} "
      f"{'%von $200':>10s} {'chi_phi/1R %':>13s}")
for r in results:
    print(f"{r['name'].split()[0]:6s} {r['n']:>10,} {r['span_days']/365.25:>11.2f}y "
          f"{r['atr']:>8.2f} {r['sl2atr']:>12.2f} {r['pct_capital']:>9.1f}% {r['cost_over_R_pct']:>12.2f}%")
