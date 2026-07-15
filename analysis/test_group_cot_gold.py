"""
Task #54 - COT positioning (Legacy Futures-only, GOLD COMEX) - loc so bo.

PRE-REGISTERED (dinh nghia TRUOC khi nhin ket qua, ghi trong prompt truoc khi chay):
- Extreme: z-score cua noncommercial_net tren cua so rolling 104 tuan (2 nam)
  va 156 tuan (3 nam), bao cao CA HAI. Extreme long = z > +1.5; extreme short = z < -1.5.
- Gia thuyet contrarian: khi extreme long, return XAUUSD D1 tuan sau AM hon baseline;
  khi extreme short, return tuan sau DUONG hon baseline. Kiem dinh MOT PHIA theo huong
  gia thuyet.
- Do tre cong bo: bao cao chot thu Ba (report_date), cong bo thu Sau (~report_date + 3
  ngay). Diem neo gia = close cua ngay giao dich DAU TIEN >= report_date + 3 ngay
  (KHONG dung gia tai ngay bao cao thu Ba - tranh look-ahead).
- Return forward = close(neo + 5 ngay giao dich) / close(neo) - 1, don vi %.
  (5 ngay giao dich ~ 1 tuan, cac cua so KHONG chong lap vi bao cao ra hang tuan.)
- Permutation test dung convention du an (test_group_l1_seasonality.py):
  shuffle nhan extreme trong pool cac tuan co z-score hop le, GIU NGUYEN chuoi return;
  N_PERM = 20000, seed 42, p = (count + 1) / (N_PERM + 1), mot phia theo huong gia thuyet.

Du lieu:
- data/cot_gold_weekly.csv (keo tu 2011 de cua so 156 tuan "am" truoc 2014)
- data/xauusd_d1.csv (2014-01-14 -> 2026-07-01) -> chi cac tuan co du gia moi vao test.
"""
import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)
N_PERM = 20000
Z_THRESHOLD = 1.5
FWD_DAYS = 5
DATA = Path(__file__).resolve().parent.parent / "data"

cot = pd.read_csv(DATA / "cot_gold_weekly.csv", parse_dates=["report_date"])
px = pd.read_csv(DATA / "xauusd_d1.csv", parse_dates=["time"])
px["date"] = px["time"].dt.tz_localize(None).dt.normalize()
px = px.sort_values("date").reset_index(drop=True)

print(f"COT: {len(cot)} tuan  {cot['report_date'].min().date()} -> {cot['report_date'].max().date()}")
print(f"Gia: {len(px)} ngay  {px['date'].min().date()} -> {px['date'].max().date()}")

# z-score rolling (cua so day du moi tinh - min_periods = window)
for w in (104, 156):
    r = cot["noncommercial_net"].rolling(w, min_periods=w)
    cot[f"z{w}"] = (cot["noncommercial_net"] - r.mean()) / r.std(ddof=1)

# neo gia: ngay giao dich dau tien >= report_date + 3 ngay (thu Sau cong bo)
px_dates = px["date"].values
px_close = px["close"].values

def anchor_and_fwd_return(report_date):
    release = report_date + pd.Timedelta(days=3)
    i = np.searchsorted(px_dates, np.datetime64(release))
    if i >= len(px_dates) or i + FWD_DAYS >= len(px_dates):
        return np.nan, np.nan
    # neo phai gan ngay cong bo (<= 5 ngay lich sau release, tranh neo lot vao gap dai)
    if (px_dates[i] - np.datetime64(release)) > np.timedelta64(5, "D"):
        return np.nan, np.nan
    ret = (px_close[i + FWD_DAYS] / px_close[i] - 1) * 100
    return px_dates[i], ret

res = cot["report_date"].apply(anchor_and_fwd_return)
cot["anchor_date"] = [a for a, _ in res]
cot["fwd_ret"] = [r for _, r in res]

def permutation_test_onesided(pool_rets, extreme_rets, direction, n_perm=N_PERM):
    """direction: 'neg' (gia thuyet extreme AM hon) hoac 'pos'."""
    n = len(extreme_rets)
    real_mean = extreme_rets.mean()
    perm_means = np.empty(n_perm)
    for i in range(n_perm):
        idx = np.random.choice(len(pool_rets), size=n, replace=False)
        perm_means[i] = pool_rets[idx].mean()
    if direction == "neg":
        p = (np.sum(perm_means <= real_mean) + 1) / (n_perm + 1)
    else:
        p = (np.sum(perm_means >= real_mean) + 1) / (n_perm + 1)
    return real_mean, p

print()
for w in (104, 156):
    zcol = f"z{w}"
    valid = cot.dropna(subset=[zcol, "fwd_ret"]).reset_index(drop=True)
    pool = valid["fwd_ret"].values
    base_mean = pool.mean()
    print(f"=== Cua so rolling {w} tuan ({w//52} nam) ===")
    print(f"  Pool hop le: n={len(valid)} tuan "
          f"({valid['report_date'].min().date()} -> {valid['report_date'].max().date()})")
    print(f"  Baseline fwd_ret (t+1..t+5 tu thu Sau cong bo): {base_mean:+.4f}%/tuan")

    for label, mask, direction, expect in [
        ("Extreme LONG  (z > +1.5)", valid[zcol] > Z_THRESHOLD, "neg", "AM hon baseline"),
        ("Extreme SHORT (z < -1.5)", valid[zcol] < -Z_THRESHOLD, "pos", "DUONG hon baseline"),
    ]:
        ext = valid.loc[mask, "fwd_ret"].values
        if len(ext) < 5:
            print(f"  {label}: n={len(ext)} < 5 tuan - QUA IT, khong test duoc")
            continue
        real_mean, p = permutation_test_onesided(pool, ext, direction)
        flag = " <-- p<0.05" if p < 0.05 else ""
        print(f"  {label}: n={len(ext):3d}  mean={real_mean:+.4f}%  "
              f"(baseline {base_mean:+.4f}%)  ky vong {expect}  p={p:.4f}{flag}")
    print()

# thong ke phu de doc ket qua (KHONG phai tieu chi quyet dinh)
print("=== Thong ke phu (mo ta, khong phai tieu chi pre-registered) ===")
for w in (104, 156):
    zcol = f"z{w}"
    valid = cot.dropna(subset=[zcol, "fwd_ret"])
    print(f"  z{w}: min={valid[zcol].min():+.2f}  max={valid[zcol].max():+.2f}  "
          f"%tuan extreme long={100*(valid[zcol]>Z_THRESHOLD).mean():.1f}%  "
          f"extreme short={100*(valid[zcol]<-Z_THRESHOLD).mean():.1f}%")
corr = cot.dropna(subset=["z104", "fwd_ret"])[["z104", "fwd_ret"]].corr().iloc[0, 1]
print(f"  Tuong quan tho z104 vs fwd_ret: {corr:+.4f}")
