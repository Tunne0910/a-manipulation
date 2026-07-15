"""Nhom J (2026-07-05) - Domain THAT SU MOI, chua tung dung toi trong toan bo du an: London
Gold Fix (LBMA AM/PM Gold Price auction, 10:30 va 15:00 gio London MOI NGAY lam viec).
Phat sinh tu viec dung lai 3 lang kinh cua skill market-truth (lang kinh "thi truong nhu he
thong" - Meadows leverage point ve cau truc luong lenh/quy tac he thong) sau khi bi nhac nho
rang A1 (dong no G1) va A2 (fade-whipsaw) chi la don dep/bien the cua domain I2 cu, KHONG phai
huong moi that su.

CAN CU HOC THUAT (da web-search verify truoc khi viet script, khong tu bia):
- "High pre-fix volatility, partial retracements thereafter, an accelerating price trend as
  the fix approaches" - dac diem gia quanh London gold fix, ScienceDirect "Did the reform fix
  the London fix problem?" + cac nghien cuu lien quan (Cambridge Financial History Review,
  LBMA Alchemist "Has There Been a Decade of London PM Gold Fixing Manipulation?").
- "High pre-fix volatility and post-fix trend reversals" quanh London 4pm FX fix cung duoc
  ghi nhan tuong tu (co che lien quan: dau gia tap trung luong lenh tai 1 thoi diem co dinh).
- Khac han A1 (session overlap London/NY, khung GIO rong) va Nhom I (tin vi mo, KHONG co lich
  co dinh hang ngay) - day la lan DAU TIEN test 1 co che dua tren THOI DIEM DAU GIA CO DINH,
  xay ra 2 LAN MOI NGAY LAM VIEC (~500+ lan/nam, tan suat cao hon han NFP/CPI/FOMC/Claims gop
  lai) - neu that, day la nguon tan suat giao dich lon nhat tung tim duoc trong du an.

Test theo dung 2 tuyen bo cu the cua literature (khong suy dien them):
1) Bien dong mo rong quanh gio fix (dung method I2: range/ATR K bar quanh fix so PLACEBO).
2) "Accelerating trend truoc fix, dao chieu mot phan SAU fix" - do bang: pre_return (return
   K bar TRUOC fix) vs post_return (return N bar SAU fix), ky vong tuong quan AM (dao chieu).
   Tu do xay dung 1 luat cu the: FADE huong pre-fix run tai bar fix, giu N bar, dong cung
   (realized exit, dung bai hoc Nhom H/I).

Doi chung PLACEBO: dung luat tai bar ngau nhien (khong phai gio fix).

Chay: python test_group_j1_london_fix.py > results_group_j1_london_fix.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LONDON = ZoneInfo("Europe/London")
UTC = ZoneInfo("UTC")
FIX_TIMES = {"AM": (10, 30), "PM": (15, 0)}
ATR_PERIOD = 14
LIVE_SPREAD_DOLLAR = 0.24
SL_MULT = 2.0
RANDOM_SEED = 42
N_PLACEBO = 3000
N_PERMUTATION = 20000
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def load_fix_bars(df_time_naive, first_date, last_date):
    """Sinh bar index cho AM/PM fix MOI NGAY LAM VIEC trong khoang du lieu, dung zoneinfo de
    tu dong xu ly BST/GMT (London chuyen gio 2 lan/nam, khac UTC co dinh)."""
    sorted_times = df_time_naive.values
    out = {"AM": [], "PM": []}
    for d in pd.date_range(first_date, last_date, freq="B"):  # 'B' = business day (loai T7,CN)
        for label, (hh, mm) in FIX_TIMES.items():
            local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hh, minute=mm, tz=LONDON)
            utc_dt = local_dt.tz_convert(UTC)
            bar_start = utc_dt.floor("h")
            idx = np.searchsorted(sorted_times, np.datetime64(bar_start.tz_localize(None)))
            if 0 <= idx < len(sorted_times):
                actual_time = pd.Timestamp(sorted_times[idx])
                if abs((actual_time - bar_start.tz_localize(None)).total_seconds()) <= 3600:
                    out[label].append(idx)
    return {k: sorted(set(v)) for k, v in out.items()}


def exit_with_sl(entry_bar, direction, entry_price, atr_val, N, sl_mult, high, low, close, n):
    exit_bar_max = entry_bar + N
    if exit_bar_max >= n:
        return None
    sl_dist = sl_mult * atr_val
    sl_price = entry_price - direction * sl_dist
    for j in range(entry_bar, exit_bar_max + 1):
        if direction == 1:
            if low[j] <= sl_price:
                return sl_price - entry_price
        else:
            if high[j] >= sl_price:
                return entry_price - sl_price
    return (close[exit_bar_max] - entry_price) * direction


def permutation_p(pnls, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    pnls = np.array(pnls)
    real_sum = pnls.sum()
    abs_vals = np.abs(pnls)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(pnls)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].sort_values("time").reset_index(drop=True)
    df["time_naive"] = df["time"].dt.tz_localize(None)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    ret = np.concatenate([[0], np.diff(np.log(close))])
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)
    print(f"So bar H1: {n}, khoang thoi gian: {df['time'].min()} -> {df['time'].max()}")

    fix_bars = load_fix_bars(df["time_naive"], df["time"].min().date(), df["time"].max().date())
    print(f"So su kien AM fix tim duoc: {len(fix_bars['AM'])}, PM fix: {len(fix_bars['PM'])}")

    rng = np.random.default_rng(RANDOM_SEED)
    placebo_bars = rng.integers(20, n - 20, size=N_PLACEBO)

    print(f"\n{'='*90}\nTEST 1 - Bien dong (range/ATR) quanh gio fix so PLACEBO (dung method I2)\n{'='*90}")
    for label, bars in fix_bars.items():
        for K in [1, 2, 3]:
            def compute_range(idx_list):
                vals = []
                for b in idx_list:
                    b_end = b + K
                    if b_end >= n or b < 1 or atr[b] <= 0 or np.isnan(atr[b]):
                        continue
                    r = high[b - 1:b_end + 1].max() - low[b - 1:b_end + 1].min()
                    vals.append(r / atr[b])
                return np.array(vals)
            real_vals = compute_range(bars)
            placebo_vals = compute_range(list(placebo_bars))
            if len(real_vals) < 10:
                continue
            u_stat, u_p = stats.mannwhitneyu(real_vals, placebo_vals, alternative="greater")
            print(f"  [{label} fix] K={K}: REAL range/ATR mean={real_vals.mean():.3f} (n={len(real_vals)}) vs "
                  f"PLACEBO={placebo_vals.mean():.3f} (boi so {real_vals.mean()/placebo_vals.mean():.2f}x), p={u_p:.3e}")

    print(f"\n{'='*90}\nTEST 2 - Pre-fix run vs post-fix reversal (dung tuyen bo cu the cua literature)\n{'='*90}")
    K, N = 3, 3
    for label, bars in fix_bars.items():
        pre_list, post_list = [], []
        for b in bars:
            if b - K < 0 or b + N >= n:
                continue
            pre_return = np.log(close[b]) - np.log(close[b - K])
            post_return = np.log(close[b + N]) - np.log(close[b])
            pre_list.append(pre_return)
            post_list.append(post_return)
        pre_arr = np.array(pre_list)
        post_arr = np.array(post_list)
        if len(pre_arr) < 20:
            print(f"  [{label} fix] KHONG DU DU LIEU (n={len(pre_arr)})")
            continue
        rho, p_rho = stats.spearmanr(pre_arr, post_arr)
        pear_r, p_pear = stats.pearsonr(pre_arr, post_arr)
        print(f"  [{label} fix] K={K},N={N}, n={len(pre_arr)}: Spearman rho={rho:+.4f} (p={p_rho:.4f}), "
              f"Pearson r={pear_r:+.4f} (p={p_pear:.4f}) - ky vong AM (dao chieu) neu literature dung")

    print(f"\n{'='*90}\nTEST 3 - Luat cu the: FADE huong pre-fix run tai bar fix, SL={SL_MULT}xATR, giu N bar\n{'='*90}")
    for label, bars in fix_bars.items():
        for K, N in [(1, 1), (2, 3), (3, 6), (2, 10)]:
            pnls = []
            for b in bars:
                if b - K < 0 or b + N >= n or atr[b] <= 0 or np.isnan(atr[b]):
                    continue
                pre_return = np.log(close[b]) - np.log(close[b - K])
                if pre_return == 0:
                    continue
                direction = -1 if pre_return > 0 else 1
                entry_price = close[b]
                pnl = exit_with_sl(b, direction, entry_price, atr[b], N, SL_MULT, high, low, close, n)
                if pnl is not None:
                    pnls.append(pnl)
            if len(pnls) < 20:
                print(f"  [{label} fix] K={K},N={N}: KHONG DU DU LIEU (n={len(pnls)})")
                continue
            pnls = np.array(pnls)
            net = pnls - LIVE_SPREAD_DOLLAR
            p_perm = permutation_p(net)

            placebo_pnls = []
            for b in placebo_bars:
                if b - K < 0 or b + N >= n or atr[b] <= 0 or np.isnan(atr[b]):
                    continue
                pre_return = np.log(close[b]) - np.log(close[b - K])
                if pre_return == 0:
                    continue
                direction = -1 if pre_return > 0 else 1
                entry_price = close[b]
                pnl = exit_with_sl(b, direction, entry_price, atr[b], N, SL_MULT, high, low, close, n)
                if pnl is not None:
                    placebo_pnls.append(pnl)
            placebo_net = np.array(placebo_pnls) - LIVE_SPREAD_DOLLAR if placebo_pnls else np.array([])
            u_p = (stats.mannwhitneyu(net, placebo_net, alternative="greater")[1]
                   if len(placebo_net) >= 20 else float("nan"))

            print(f"  [{label} fix] K={K},N={N}: n={len(net)}, PnL rong TB=${net.mean():+.3f}, "
                  f"median=${np.median(net):+.3f}, win={100*(net>0).mean():.1f}%, permutation p(>0)={p_perm:.4f}, "
                  f"vs placebo (n={len(placebo_net)}, TB=${placebo_net.mean():+.3f} neu co) Mann-Whitney p={u_p:.4f}")

    print(f"\n{'='*90}\nTEST 4 - Straddle-breakout tai gio fix (dung methodology I3, giu nguyen tu Nhom I)\n{'='*90}")
    print("Luat: pre_range = high/low cua bar NGAY TRUOC gio fix. Trong K bar TU bar fix, ben nao")
    print("bi pha TRUOC thi vao lenh theo huong do tai dung muc bi pha (bracket order). SL=2xATR,")
    print("dong cung tai N bar sau entry (realized exit).")

    def straddle_with_sl(b, K, N, sl_mult, high, low, close, atr, n):
        if b < 1 or b + K + N >= n or atr[b] <= 0 or np.isnan(atr[b]):
            return None
        pre_high = high[b - 1]
        pre_low = low[b - 1]
        entry_bar = direction = entry_price = None
        for j in range(b, b + K):
            bh = high[j] >= pre_high
            bl = low[j] <= pre_low
            if bh and bl:
                return None
            if bh:
                entry_bar, direction, entry_price = j, 1, pre_high
                break
            if bl:
                entry_bar, direction, entry_price = j, -1, pre_low
                break
        if entry_bar is None:
            return None
        sl_dist = sl_mult * atr[b]
        sl_price = entry_price - direction * sl_dist
        exit_bar_max = entry_bar + N
        if exit_bar_max >= n:
            return None
        for j in range(entry_bar, exit_bar_max + 1):
            if direction == 1:
                if low[j] <= sl_price:
                    return sl_price - entry_price
            else:
                if high[j] >= sl_price:
                    return entry_price - sl_price
        return (close[exit_bar_max] - entry_price) * direction

    for label, bars in fix_bars.items():
        for K, N in [(1, 1), (2, 3), (1, 6), (2, 10)]:
            vals = np.array([v for b in bars if (v := straddle_with_sl(b, K, N, SL_MULT, high, low, close, atr, n)) is not None])
            placebo_vals = np.array([v for b in placebo_bars if (v := straddle_with_sl(b, K, N, SL_MULT, high, low, close, atr, n)) is not None])
            if len(vals) < 20:
                print(f"  [{label} fix] K={K},N={N}: KHONG DU DU LIEU (n={len(vals)})")
                continue
            net = vals - LIVE_SPREAD_DOLLAR
            placebo_net = placebo_vals - LIVE_SPREAD_DOLLAR
            p_perm = permutation_p(net)
            u_p = stats.mannwhitneyu(net, placebo_net, alternative="greater")[1] if len(placebo_net) >= 20 else float("nan")
            print(f"  [{label} fix] K={K},N={N}: n={len(net)}, PnL rong TB=${net.mean():+.3f}, "
                  f"median=${np.median(net):+.3f}, win={100*(net>0).mean():.1f}%, permutation p(>0)={p_perm:.4f}, "
                  f"vs placebo (TB=${placebo_net.mean():+.3f}) Mann-Whitney p={u_p:.4f}")

    print(f"\n{'='*90}\nGHI CHU\n{'='*90}")
    print("- Day la test SO BO dau tien cho domain J (London Fix) - CHUA Confirm, chi la buoc")
    print("  quyet dinh co dang dau tu them (bao gom lay lich nghi le London chinh xac hon,")
    print("  kiem tra spread/slippage thuc te quanh 2 gio fix) hay khong.")
    print("- 'B' (business day) trong pandas KHONG loai ngay le ngan hang Anh - co the co vai")
    print("  ngay fix khong ton tai thuc su bi tinh nham la co du lieu binh thuong (rui ro nho,")
    print("  pha loang tin hieu neu co chu khong tao tin hieu gia).")


if __name__ == "__main__":
    main()
