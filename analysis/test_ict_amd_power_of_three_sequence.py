"""Test ICT Power of Three / AMD (Accumulation-Manipulation-Distribution) nhu 1
SEQUENCE theo phien trong ngay - manh cuoi cung con lai trong taxonomy ICT/SMC
truoc khi dong han nghien cuu nay (xem trading_method_first_principles.md muc 4).

3 thanh phan AMD da tung bi Reject RIENG LE duoi ten khac (G4, E1/G1, F3) - nhung
Reject rieng le KHONG tu dong Reject duoc claim CU THE cua AMD: rang 3 pha nay xay
ra DUNG THU TU, DUNG KHUNG PHIEN trong 1 ngay giao dich. Day la test CHUOI LAP RAP
that, dung tinh than da ap dung cho ICT sweep sequence (test rieng le khac test ca
chuoi).

Khung gio (research qua web 2026-07-10, 2 nguon doc lap - xem bao cao):
  - Accumulation = phien A, 00:00-07:00 GMT (hour 0-6) - khop dung quy uoc
    asia_hours cua chinh du an (test_group_a_c.py) va nguon "accumulation ket
    thuc luc bat dau London KZ".
  - Manipulation = London Open Kill Zone, 07:00-10:00 GMT (hour 7-9) - 2 nguon
    doc lap (tradingrage.com, tradingfinder.com) cung cho GMT 07:00-10:00.
  - Distribution = New York AM Kill Zone, 12:00-16:00 GMT (hour 12-15) - khop
    DUNG voi OVERLAP_HOURS da Confirmed A1/A3 cua du an (test_group_a_c.py,
    test_combo_ob_trigger.py) va nguon web (12:00-15:00 GMT forex).

Dinh nghia (theo dung yeu cau, dung lai logic sweep confirm NGUYEN VAN tu
test_ict_combined_sequence_strategy_v2.py - BREAK_MIN_PCT=0.0005, xac nhan trong
bar cham hoac bar ke tiep):
  1. Accumulation range = high/low cua toan bo bar phien A trong ngay.
  2. Manipulation event = trong London KZ, gia pha qua (high hoac low) accumulation
     range roi DONG CUA quay lai trong range. Pha high -> du doan distribution
     SHORT. Pha low -> du doan distribution LONG. Lay su kien DAU TIEN xay ra
     trong London KZ (dung tinh than "chuoi", khong lay nhieu su kien/ngay).
  3. Distribution = return trong NY KZ (tu open bar dau NY KZ toi close bar cuoi
     NY KZ) theo dung huong du doan tu manipulation, chuan hoa ATR14 (atr14() tu
     combo_common.py).
  4. Chi tinh ngay co DU ca 3 pha xay ra DUNG THU TU: accumulation hinh thanh (du
     du lieu phien A) -> manipulation xac nhan trong London -> do distribution
     trong NY cung ngay.

Rigor: permutation 3000 lan seed=42 (permutation_diff), outlier-check +/-1%
(rigor), split-half theo thoi gian (rigor), placebo domain-matched (ngay ngau
nhien KHONG trung ngay AMD that, huong ngau nhien theo dung ty le long/short cua
nhom that, do return CUNG cong thuc/CUNG khung gio NY KZ).

Du lieu: data/xauusd_h1.csv, loc >=2017-02-27 (dong bo toan bo test ICT truoc).
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from combo_common import atr14, rigor, permutation_diff

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SEED = 42

ACC_HOURS = set(range(0, 7))          # 00:00-07:00 GMT accumulation (phien A)
LONDON_KZ_HOURS = {7, 8, 9}           # 07:00-10:00 GMT manipulation
NY_KZ_HOURS = {12, 13, 14, 15}        # 12:00-16:00 GMT distribution (= OVERLAP_HOURS da Confirmed)
BREAK_MIN_PCT = 0.0005                # y het test_ict_combined_sequence_strategy_v2.py
MIN_ACC_BARS = 5                      # >=5/7 bar phien A phai co du lieu
MIN_NY_BARS = 3                       # >=3/4 bar NY KZ phai co du lieu


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def find_manipulation_event(idxs_london, acc_high, acc_low, h, l, c, n):
    """Y het logic sweep-confirm cua test_ict_combined_sequence_strategy_v2.py
    (process_swings), ap dung cho accumulation range thay vi fractal swing. Tra
    ve (confirm_idx, direction) cua su kien DAU TIEN, hoac (None, None)."""
    for j in idxs_london:
        if j + 1 >= n:
            continue
        # thu pha HIGH truoc (-> distribution SHORT)
        if h[j] >= acc_high * (1 + BREAK_MIN_PCT):
            back_same = c[j] < acc_high
            back_next = c[j + 1] < acc_high
            if back_same:
                return j, -1
            if back_next:
                return j + 1, -1
        # thu pha LOW (-> distribution LONG)
        if l[j] <= acc_low * (1 - BREAK_MIN_PCT):
            back_same = c[j] > acc_low
            back_next = c[j + 1] > acc_low
            if back_same:
                return j, 1
            if back_next:
                return j + 1, 1
    return None, None


def main():
    df = load_h1()
    o, h, l, c = (df[col].values for col in ["open", "high", "low", "close"])
    n = len(df)
    atr = atr14(o, h, l, c)
    hours = df["time"].dt.hour.values
    dates = df["time"].dt.date.values
    times_all = df["time"].values.astype("int64")
    print(f"H1 data (>={CUTOFF.date()}): {n} bar")
    print(f"Accumulation=0-7h GMT, Manipulation(London KZ)=7-10h GMT, "
          f"Distribution(NY KZ)=12-16h GMT\n")

    unique_dates = np.unique(dates)
    print(f"So ngay giao dich trong du lieu: {len(unique_dates)}")

    n_acc_ok = n_manip_ok = 0
    trades = []  # (date, confirm_idx, entry_idx, R, direction)

    for d in unique_dates:
        day_mask = dates == d
        day_idx = np.where(day_mask)[0]
        if len(day_idx) == 0:
            continue

        acc_idx = day_idx[np.isin(hours[day_idx], list(ACC_HOURS))]
        if len(acc_idx) < MIN_ACC_BARS:
            continue
        acc_high, acc_low = h[acc_idx].max(), l[acc_idx].min()
        n_acc_ok += 1

        london_idx = day_idx[np.isin(hours[day_idx], list(LONDON_KZ_HOURS))]
        london_idx = np.sort(london_idx)
        if len(london_idx) == 0:
            continue
        confirm_idx, direction = find_manipulation_event(london_idx, acc_high, acc_low, h, l, c, n)
        if confirm_idx is None:
            continue
        n_manip_ok += 1

        ny_idx = day_idx[np.isin(hours[day_idx], list(NY_KZ_HOURS))]
        ny_idx = np.sort(ny_idx)
        if len(ny_idx) < MIN_NY_BARS:
            continue
        entry_idx, exit_idx = ny_idx[0], ny_idx[-1]
        if entry_idx <= confirm_idx:
            continue  # thu tu sai - khong the xay ra voi khung gio da chon nhung guard cho chac
        if np.isnan(atr[entry_idx]) or atr[entry_idx] <= 0:
            continue

        entry_price, exit_price = o[entry_idx], c[exit_idx]
        r = direction * (exit_price - entry_price) / atr[entry_idx]
        trades.append((d, confirm_idx, entry_idx, r, direction))

    print(f"So ngay co accumulation hop le (>={MIN_ACC_BARS}/7 bar phien A): {n_acc_ok}")
    print(f"So ngay CO manipulation event xac nhan trong London KZ: {n_manip_ok}")

    if not trades:
        print("\nKHONG co ngay nao thoa DU CA 3 pha AMD dung thu tu.")
        return

    entry_idxs = np.array([t[2] for t in trades])
    real_R = np.array([t[3] for t in trades])
    dirs = np.array([t[4] for t in trades])
    times = times_all[entry_idxs]
    used_days = set(t[0] for t in trades)

    print(f"\nSo ngay THOA DU CA CHUOI AMD (accumulation->manipulation->distribution "
          f"dung thu tu, cung ngay): n={len(trades)}")
    print(f"  (LONG du bao tu manipulation pha low: {(dirs==1).sum()}, "
          f"SHORT du bao tu manipulation pha high: {(dirs==-1).sum()})")
    res_real = rigor("AMD Power-of-Three sequence (R-multiple that)", real_R, times)

    # --- placebo domain-matched: ngay khac (khong trung ngay AMD that), huong
    # ngau nhien theo dung ty le long/short nhom that, do CUNG cong thuc/khung NY KZ ---
    print("\n--- Placebo domain-matched (ngay khac, huong ngau nhien theo ty le that) ---")
    rng = np.random.default_rng(SEED)
    frac_long = float((dirs == 1).mean())

    placebo_pool_days = []
    placebo_pool_entry = []
    placebo_pool_exit = []
    for d in unique_dates:
        if d in used_days:
            continue
        day_idx = np.where(dates == d)[0]
        ny_idx = day_idx[np.isin(hours[day_idx], list(NY_KZ_HOURS))]
        ny_idx = np.sort(ny_idx)
        if len(ny_idx) < MIN_NY_BARS:
            continue
        entry_idx, exit_idx = ny_idx[0], ny_idx[-1]
        if np.isnan(atr[entry_idx]) or atr[entry_idx] <= 0:
            continue
        placebo_pool_days.append(d)
        placebo_pool_entry.append(entry_idx)
        placebo_pool_exit.append(exit_idx)

    n_placebo = min(len(trades), len(placebo_pool_days))
    chosen = rng.choice(len(placebo_pool_days), size=n_placebo, replace=False)
    placebo_dirs = rng.choice([1, -1], size=n_placebo, p=[frac_long, 1 - frac_long])
    placebo_R = []
    placebo_times = []
    for k, pdir in zip(chosen, placebo_dirs):
        entry_idx, exit_idx = placebo_pool_entry[k], placebo_pool_exit[k]
        r = pdir * (c[exit_idx] - o[entry_idx]) / atr[entry_idx]
        placebo_R.append(r)
        placebo_times.append(times_all[entry_idx])
    placebo_R = np.array(placebo_R)
    placebo_times = np.array(placebo_times)
    res_placebo = rigor("Placebo (ngay khac, huong ngau nhien ty le that, cung NY KZ)",
                         placebo_R, placebo_times)

    print()
    permutation_diff("AMD that vs placebo domain-matched", real_R, placebo_R, seed=SEED)

    print("\n=== TOM TAT ===")
    print(f"n AMD that = {len(trades)}, n placebo = {len(placebo_R)}")
    print(f"mean_R that = {res_real.get('mean_R'):+.4f} vs placebo = {res_placebo.get('mean_R'):+.4f}")


if __name__ == "__main__":
    main()
