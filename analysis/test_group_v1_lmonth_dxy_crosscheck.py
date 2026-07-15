"""
Nhom V1 (2026-07-06) - Cross-check L-month (thang 1) voi DXY, dung dxym_d1.csv co san
(khong can Claude Code). DXY chi co lich su tu 2021-05-19 - dung DUNG cua so nay cho CA
gold lan DXY de so sanh cong bang (apples-to-apples), khong dung lai split-half cu (2021-
01-01) vi lech thoi diem bat dau.

Cau hoi: neu thang 1 tang gia manh la do 1 domain vi mo chung (vi du dau nam tai co cau
danh muc, dong USD yeu di dau nam...), DXY cung nen the hien mot dang tin hieu thang 1
(co the NGUOC dau - USD yeu thi vang manh). Neu KHONG co gi o DXY, hieu ung thang 1 (neu
co) nhieu kha nang la dac thu rieng cua gold, khong phai vi mo chung.
"""
import pandas as pd
import numpy as np

np.random.seed(42)
N_PERM = 20000

def permutation_test_group(df, group_col, group_val, n_perm=N_PERM):
    mask = df[group_col] == group_val
    n = mask.sum()
    real_mean = df.loc[mask, "ret"].mean()
    all_ret = df["ret"].values
    perm_means = np.empty(n_perm)
    for i in range(n_perm):
        idx = np.random.choice(len(all_ret), size=n, replace=False)
        perm_means[i] = all_ret[idx].mean()
    p = (np.sum(np.abs(perm_means) >= np.abs(real_mean)) + 1) / (n_perm + 1)
    return n, real_mean, p

def load(path, cutoff):
    df = pd.read_csv(path, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").reset_index(drop=True)
    df = df[df["time"] >= cutoff].reset_index(drop=True)
    df["ret"] = df["close"].pct_change() * 100
    df = df.dropna(subset=["ret"]).reset_index(drop=True)
    df["month"] = df["time"].dt.month
    return df

CUTOFF = pd.Timestamp("2021-05-19", tz="UTC")  # dung diem bat dau that cua DXY

for name, path in [("GOLD (cung cua so voi DXY, tu 2021-05-19)", "data/xauusd_d1.csv"),
                    ("DXY (2021-05-19 -> nay)", "data/dxym_d1.csv")]:
    df = load(path, CUTOFF)
    print(f"=== {name}: n={len(df)} ngay, {df['time'].min()} -> {df['time'].max()} ===")
    n, m, p = permutation_test_group(df, "month", 1)
    flag = " <-- p<0.05" if p < 0.05 else ""
    print(f"  Thang 1: n={n}  mean_ret={m:+.4f}%/ngay  p={p:.4f}{flag}")
    df["year"] = df["time"].dt.year
    jan_by_year = df[df["month"] == 1].groupby("year")["ret"].sum()
    print(f"  Thang 1 theo nam: {dict(jan_by_year.round(2))}")
    print()
