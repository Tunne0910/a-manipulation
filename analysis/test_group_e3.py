"""E3 (hypotheses_to_test.md): tick volume tang vot bat thuong co di kem/dan truoc
bien dong (|return|) tang cao hon baseline hay khong (mo rong C3 them chieu thoi gian/lag).

NGUONG DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- "Volume spike": bien nhi phan cho bar t, = 1 neu tick_volume[t] > mean + 2*std cua
  TOAN BO phan phoi tick_volume trong mau da loc (full-sample, giong cach C1-C3 da
  dung full-sample stat, khong dung rolling window de tranh phai tu chon them tham so
  window-size).
- Lag test: cross-correlation (point-biserial, tuong duong Pearson voi 1 bien nhi phan)
  giua spike_indicator[t] va |return|[t+lag] cho lag = 0, 1, 2, 3.
- Lag=0 la "dong thoi" (tuong tu C3 nhung H1 thay vi D1, va spike nhi phan thay vi
  tick_volume lien tuc) - dung de doi chieu, KHONG phai ket qua chinh cua E3.
  Lag=1,2,3 la "thong tin MOI" (dan truoc) - day moi la cau hoi E3 dat ra.
- Kiem dinh: point-biserial r + p-value (scipy pearsonr voi bien nhi phan), cho tung lag.

Du lieu: data/xauusd_h1.csv (loc >=2017-02-27).

Chay: python test_group_e3.py > ../analysis/results_group_e3.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SPIKE_STD_MULT = 2
LAGS = [0, 1, 2, 3]


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    df["ret"] = np.log(df["close"]).diff()
    df["abs_ret"] = df["ret"].abs()

    vol_mean = df["tick_volume"].mean()
    vol_std = df["tick_volume"].std()
    threshold = vol_mean + SPIKE_STD_MULT * vol_std
    df["spike"] = (df["tick_volume"] > threshold).astype(int)

    section("E3 - Volume spike (full-sample mean+2std) va |return| tai cac lag")
    print(f"tick_volume mean={vol_mean:.1f}, std={vol_std:.1f}, nguong spike={threshold:.1f}")
    print(f"So bar spike: {df['spike'].sum()} / {len(df)} ({df['spike'].mean()*100:.2f}%)")

    spike_all = df["spike"].values
    abs_ret_all = df["abs_ret"].values
    n_total = len(df)

    for lag in LAGS:
        # x[i] = spike tai bar i, y[i] = |return| tai bar i+lag -> can i tu 0..n_total-1-lag
        x = spike_all[: n_total - lag] if lag > 0 else spike_all.copy()
        y = abs_ret_all[lag:]
        mask = ~np.isnan(y.astype(float))
        x, y = x[mask], y[mask]
        r, p = stats.pointbiserialr(x, y)
        mean_after_spike = y[x == 1].mean()
        mean_after_nospike = y[x == 0].mean()
        print(f"\nLag={lag}: point-biserial r={r:.4f}, p={p:.3e}, n={len(x)}")
        print(f"  |return|[t+{lag}] TB sau spike[t]=1: {mean_after_spike:.5f}  vs  "
              f"sau spike[t]=0: {mean_after_nospike:.5f}  (ty le {mean_after_spike/mean_after_nospike:.2f}x)")

    section("Doi chieu voi C3 (D1, hypotheses_to_test.md): Pearson r=0.446, Spearman rho=0.432 "
            "(tuong quan DONG THOI, tick_volume lien tuc, khung D1)")
    print("E3 lag=0 (H1, spike nhi phan) la phep do khac C3 (D1, volume lien tuc) - khong so sanh "
          "truc tiep duoc con so, chi doi chieu chieu huong (cung ho tro volume~volatility dong thoi hay khong).")


if __name__ == "__main__":
    main()
