"""Sua lai test AMD/Power of Three: research web moi (2026-07-10, nguon
writofinance.com/ttrades.com/fluxcharts.com/fxnx.com) xac nhan AMD/manipulation
KHONG phai nguon huong doc lap - no la PRECONDITION/TRIGGER THOI DIEM (vai tro
Tang 2, giong E3), huong PHAI den tu Daily Bias xac lap TRUOC tu HTF (vai tro
Tang 3, xem market_analysis_method.md muc 6: "Tang 2 = TRIGGER, khong phai
huong" vs "Tang 3 = HUONG, loi cua toan he thong").

Script cu (test_ict_amd_power_of_three_sequence.py) do SAI vai tro: coi
manipulation event tu no sinh ra huong distribution -> Reject (mean_R=-0,0580).
Script nay sua lai dung dac ta: huong = Daily Bias (proxy co hoc bat buoc vi
backtest khong co phan doan nguoi that - GHI RO day la gioi han, khong phai
Tang 3 that), manipulation event chi la TRIGGER loc xem co nen tin Bias o ngay
do hay khong.

Daily Bias proxy (dung lai swing_utils.find_fractals/broken_at, KHONG tu sang
tac logic moi - dung dinh nghia D1 cua market_analysis_method.md muc 3a: "chuoi
dinh sau cao hon dinh truoc + day sau cao hon day truoc = uptrend"):
tai dau ngay D, lay 2 swing-high D1 CONFIRMED gan nhat va 2 swing-low D1
CONFIRMED gan nhat (fractal 5-bar, can du 2 bar sau moi CONFIRM - dung
FRACTAL_WING=2 cua swing_utils, chi dung swing voi idx+2 <= ngay dong cua cuoi
cung TRUOC ngay D, tranh look-ahead). HH+HL -> Bias LONG; LH+LL -> Bias SHORT;
hon hop hoac thieu du lieu -> khong co bias ro, loai ngay do.

3 nhom so sanh (tren cung tap ngay U = Bias ro + accumulation hop le + London KZ
co du lieu + NY KZ hop le, dung dinh nghia accumulation/manipulation-scan/
distribution-return Y HET test_ict_amd_power_of_three_sequence.py):
  (a) U + manipulation event xac nhan DUNG chieu Bias (subset cua U).
  (b) Toan bo U, huong = Bias, KHONG can manipulation event.
  (c) Placebo domain-matched: ngay khac (khong thuoc nhom a), huong ngau nhien
      theo dung ty le long/short nhom (a), cung cong thuc/khung NY KZ.

Cau hoi can tra loi: manipulation event (trigger) co lam (a) TOT HON (b) khong -
day moi la cau hoi DUNG ban chat ICT day (AMD la precondition, khong phai nguon
huong doc lap).

Du lieu: data/xauusd_h1.csv + data/xauusd_d1.csv, loc >=2017-02-27.
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from combo_common import atr14, rigor, permutation_diff
from swing_utils import find_fractals
from test_ict_amd_power_of_three_sequence import (
    ACC_HOURS, LONDON_KZ_HOURS, NY_KZ_HOURS, MIN_ACC_BARS, MIN_NY_BARS,
    find_manipulation_event,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SEED = 42
MIN_LONDON_BARS = 2  # >=2/3 bar London KZ phai co du lieu (de co the scan event)


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def load_d1():
    df = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF - pd.Timedelta(days=60)].reset_index(drop=True)
    return df


def last2_confirmed(idx_sorted, cutoff):
    """idx_sorted: mang chi so swing (da sap tang dan). cutoff: chi so D1 CUOI
    CUNG con duoc dung (>= idx+2 de fractal-confirm). Tra ve (recent, prev) hoac
    (None, None) neu khong du 2 swing."""
    pos = np.searchsorted(idx_sorted, cutoff, side="right")
    if pos < 2:
        return None, None
    return idx_sorted[pos - 1], idx_sorted[pos - 2]


def main():
    h1 = load_h1()
    o, h, l, c = (h1[col].values for col in ["open", "high", "low", "close"])
    n = len(h1)
    atr = atr14(o, h, l, c)
    hours = h1["time"].dt.hour.values
    dates = h1["time"].dt.date.values
    times_all = h1["time"].values.astype("int64")
    print(f"H1 data (>={CUTOFF.date()}): {n} bar")

    d1 = load_d1()
    d1_dates = d1["time"].dt.date.values
    d1_high, d1_low = d1["high"].values, d1["low"].values
    is_sh_d1, is_sl_d1 = find_fractals(d1_high, d1_low)
    sh_idx_d1 = np.where(is_sh_d1)[0]
    sl_idx_d1 = np.where(is_sl_d1)[0]
    print(f"D1 data (co buffer 60 ngay truoc cutoff de fractal-confirm som): {len(d1)} bar, "
          f"{len(sh_idx_d1)} swing-high, {len(sl_idx_d1)} swing-low\n")

    def daily_bias(day_D):
        """Bias tai dau ngay D, chi dung D1 bar STRICTLY TRUOC ngay D, va swing
        phai co du 2 bar xac nhan SAU no (fractal-confirm) trong pham vi do -
        tranh look-ahead."""
        pos_before_D = np.searchsorted(d1_dates, day_D, side="left")
        last_closed_idx = pos_before_D - 1  # chi so D1 bar cuoi cung < ngay D
        if last_closed_idx < 2:
            return None
        cutoff = last_closed_idx - 2  # swing idx phai <= cutoff de idx+2 <= last_closed_idx
        if cutoff < 0:
            return None
        sh_recent, sh_prev = last2_confirmed(sh_idx_d1, cutoff)
        sl_recent, sl_prev = last2_confirmed(sl_idx_d1, cutoff)
        if sh_recent is None or sl_recent is None:
            return None
        higher_high = d1_high[sh_recent] > d1_high[sh_prev]
        higher_low = d1_low[sl_recent] > d1_low[sl_prev]
        lower_high = d1_high[sh_recent] < d1_high[sh_prev]
        lower_low = d1_low[sl_recent] < d1_low[sl_prev]
        if higher_high and higher_low:
            return 1
        if lower_high and lower_low:
            return -1
        return None

    unique_dates = np.unique(dates)
    print(f"So ngay giao dich trong du lieu H1: {len(unique_dates)}")

    n_bias_ok = n_acc_ok = n_london_ok = n_ny_ok = 0
    grp_b = []   # (date, entry_idx, R, bias)  - toan bo U
    grp_a_days = set()

    for d in unique_dates:
        bias = daily_bias(d)
        if bias is None:
            continue
        n_bias_ok += 1

        day_idx = np.where(dates == d)[0]
        acc_idx = day_idx[np.isin(hours[day_idx], list(ACC_HOURS))]
        if len(acc_idx) < MIN_ACC_BARS:
            continue
        acc_high, acc_low = h[acc_idx].max(), l[acc_idx].min()
        n_acc_ok += 1

        london_idx = np.sort(day_idx[np.isin(hours[day_idx], list(LONDON_KZ_HOURS))])
        if len(london_idx) < MIN_LONDON_BARS:
            continue
        n_london_ok += 1

        ny_idx = np.sort(day_idx[np.isin(hours[day_idx], list(NY_KZ_HOURS))])
        if len(ny_idx) < MIN_NY_BARS:
            continue
        entry_idx, exit_idx = ny_idx[0], ny_idx[-1]
        if np.isnan(atr[entry_idx]) or atr[entry_idx] <= 0:
            continue
        n_ny_ok += 1

        entry_price, exit_price = o[entry_idx], c[exit_idx]
        r_bias = bias * (exit_price - entry_price) / atr[entry_idx]
        grp_b.append((d, entry_idx, r_bias, bias))

        confirm_idx, manip_dir = find_manipulation_event(london_idx, acc_high, acc_low, h, l, c, n)
        if confirm_idx is not None and manip_dir == bias:
            grp_a_days.add(d)

    print(f"So ngay co Bias D1 ro (HH+HL hoac LH+LL, du 2 swing confirm khong look-ahead): {n_bias_ok}")
    print(f"  -- va co accumulation hop le: {n_acc_ok}")
    print(f"  -- va co du lieu London KZ (>={MIN_LONDON_BARS}/3 bar): {n_london_ok}")
    print(f"  -- va co du lieu NY KZ + ATR hop le (= tap U cuoi cung): {n_ny_ok}\n")

    if not grp_b:
        print("KHONG co ngay nao thoa dieu kien tap U.")
        return

    b_dates = np.array([t[0] for t in grp_b])
    b_entry = np.array([t[1] for t in grp_b])
    b_R = np.array([t[2] for t in grp_b])
    b_dir = np.array([t[3] for t in grp_b])
    b_times = times_all[b_entry]

    mask_a = np.isin(b_dates, list(grp_a_days))
    a_R = b_R[mask_a]
    a_times = b_times[mask_a]
    a_dir = b_dir[mask_a]

    print("=" * 90)
    print("KET QUA 2 NHOM CHINH (tren cung tap U)")
    print("=" * 90)
    res_a = rigor("(a) Bias + manipulation event DUNG chieu (subset U)", a_R, a_times)
    res_b = rigor("(b) Toan bo U, huong = Bias (khong can trigger)", b_R, b_times)
    print(f"  (a) LONG={int((a_dir==1).sum())} SHORT={int((a_dir==-1).sum())}  |  "
          f"(b) LONG={int((b_dir==1).sum())} SHORT={int((b_dir==-1).sum())}")

    print("\n--- So sanh (a) vs (b): manipulation event co them gia tri ngoai Bias khong? ---")
    permutation_diff("(a) Bias+trigger vs (b) Bias-toan-bo-U", a_R, b_R, seed=SEED)

    # --- placebo domain-matched: ngay khac (khong thuoc nhom a), huong ngau
    # nhien theo dung ty le long/short nhom (a), cung cong thuc/khung NY KZ ---
    print("\n--- Placebo domain-matched (ngay khac ngoai nhom a, huong ngau nhien ty le that) ---")
    rng = np.random.default_rng(SEED)
    frac_long_a = float((a_dir == 1).mean()) if len(a_dir) else 0.5

    placebo_pool_days, placebo_pool_entry, placebo_pool_exit = [], [], []
    for d in unique_dates:
        if d in grp_a_days:
            continue
        day_idx = np.where(dates == d)[0]
        ny_idx = np.sort(day_idx[np.isin(hours[day_idx], list(NY_KZ_HOURS))])
        if len(ny_idx) < MIN_NY_BARS:
            continue
        entry_idx, exit_idx = ny_idx[0], ny_idx[-1]
        if np.isnan(atr[entry_idx]) or atr[entry_idx] <= 0:
            continue
        placebo_pool_days.append(d)
        placebo_pool_entry.append(entry_idx)
        placebo_pool_exit.append(exit_idx)

    n_placebo = min(len(a_R), len(placebo_pool_days))
    chosen = rng.choice(len(placebo_pool_days), size=n_placebo, replace=False)
    placebo_dirs = rng.choice([1, -1], size=n_placebo, p=[frac_long_a, 1 - frac_long_a])
    placebo_R, placebo_times = [], []
    for k, pdir in zip(chosen, placebo_dirs):
        entry_idx, exit_idx = placebo_pool_entry[k], placebo_pool_exit[k]
        r = pdir * (c[exit_idx] - o[entry_idx]) / atr[entry_idx]
        placebo_R.append(r)
        placebo_times.append(times_all[entry_idx])
    placebo_R = np.array(placebo_R)
    placebo_times = np.array(placebo_times)
    res_c = rigor("(c) Placebo (ngay khac, huong ngau nhien ty le nhom a, cung NY KZ)",
                   placebo_R, placebo_times)

    print()
    permutation_diff("(a) Bias+trigger vs (c) placebo domain-matched", a_R, placebo_R, seed=SEED)

    print("\n=== TOM TAT ===")
    print(f"n(a)={len(a_R)}  n(b)={len(b_R)}  n(c)={len(placebo_R)}")
    print(f"mean_R (a)={res_a.get('mean_R'):+.4f}  (b)={res_b.get('mean_R'):+.4f}  "
          f"(c)={res_c.get('mean_R'):+.4f}")


if __name__ == "__main__":
    main()
