"""
Nhom U1 (2026-07-06) - Buoc 4 cua prompt_claude_code_pull_m15_m30_cost_first.md: SAU KHI
da xac nhan ty le chi phi/R o M15/M30 khong te hon ro ret H1 (xem
check_m15_m30_cost_ratio.py / results_m15_m30_cost_ratio.txt), test lai 1 tin hieu DA BIET
CACH LAM o timeframe moi - dung LAI y nguyen methodology cua Nhom S
(test_group_s1_wick_gulf_evaluation.py, khong tune lai tham so nao - REVERSAL_WINDOW=5,
SL_MULT=2.0, QUINTILE=0.20 giu nguyen dung "khong do them tham so mu").

Diem khac duy nhat so voi S1 (can thiet khi chuyen sang bar tan suat cao hon):
- THEM decluster o giai thuyet 2 (R-multiple): entries duoc chon theo thu tu thoi gian,
  chi giu neu KHONG overlap voi cua so thoat (REVERSAL_WINDOW bar) cua entry truoc do da
  duoc chap nhan - tranh dem trung mau (nhieu bar lien tiep cung thuoc quintile cao se
  co cua so exit chong lan, vi pham gia dinh doc lap cua permutation test).
- Bao cao CA R gop (Track A - chat luong tin hieu, KHONG phu thuoc chi phi) VA R rong o
  NHIEU kich ban chi phi (Track B - xem real_cost_and_account_type_report.md) - dung tach
  biet 2 cau hoi theo nguyen tac da thong nhat (research_summary.md muc 5).

Chay: python test_group_u1_wick_m15_m30.py
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
QUINTILE = 0.20
LAGS = [1, 2, 3]
RANDOM_SEED = 42
N_PERMUTATION = 2000  # dung muc nhu S1 (rang buoc bo nho, du chinh xac cho loc so bo)

COST_SCENARIOS = {
    "Standard (Observed, $0.24)": 0.24,
    "Raw Spread tot nhat (spread~0 + $7/lot commission)": 0.07,
    "Zero tot nhat (spread~0 + $5.5/lot commission)": 0.055,
}


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def permutation_p_corr(x, y, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    rng = np.random.default_rng(seed)
    x_rank = pd.Series(x).rank().values.astype(np.float32)
    y_rank = pd.Series(y).rank().values.astype(np.float32)
    x_c = x_rank - x_rank.mean()
    x_norm = np.sqrt((x_c ** 2).sum())

    def corr_with(y_arr):
        y_c = y_arr - y_arr.mean()
        return (x_c * y_c).sum() / (x_norm * np.sqrt((y_c ** 2).sum()))

    real_corr = corr_with(y_rank)
    null_corrs = np.empty(n_perm, dtype=np.float32)
    for i in range(n_perm):
        null_corrs[i] = corr_with(rng.permutation(y_rank))
    p = (np.sum(np.abs(null_corrs) >= np.abs(real_corr)) + 1) / (n_perm + 1)
    return real_corr, p


def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    real_sum = vals.sum()
    abs_vals = np.abs(vals)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(vals)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def run_timeframe(name, path):
    print(f"\n########## {name} ##########")
    df = pd.read_csv(path, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)
    total_range = h - l
    valid_range = total_range > 1e-9

    upper_wick = h - np.maximum(o, c)
    lower_wick = np.minimum(o, c) - l
    wick_ratio_up = np.where(valid_range, upper_wick / np.where(valid_range, total_range, 1), np.nan)
    wick_ratio_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)

    ret_fwd = {}
    for lag in LAGS:
        r = np.full(n, np.nan)
        r[:-lag] = (c[lag:] - c[:-lag]) / c[:-lag] * 100
        ret_fwd[lag] = r

    print(f"n_bar={n:,}  {df['time'].iloc[0]} -> {df['time'].iloc[-1]}")
    print("=== Giai thuyet 1: tuong quan wick_ratio vs return bar sau (Spearman, lag tinh bang BAR cua khung nay) ===")
    for lag in LAGS:
        mask_up = valid_range & ~np.isnan(ret_fwd[lag]) & ~np.isnan(wick_ratio_up)
        corr, p = permutation_p_corr(wick_ratio_up[mask_up], ret_fwd[lag][mask_up])
        flag = " <-- p<0.05" if p < 0.05 else ""
        print(f"  wick_ratio_up  lag={lag}: n={mask_up.sum()}  corr={corr:+.4f}  p={p:.4f} (ky vong AM){flag}")

        mask_down = valid_range & ~np.isnan(ret_fwd[lag]) & ~np.isnan(wick_ratio_down)
        corr, p = permutation_p_corr(wick_ratio_down[mask_down], ret_fwd[lag][mask_down])
        flag = " <-- p<0.05" if p < 0.05 else ""
        print(f"  wick_ratio_down lag={lag}: n={mask_down.sum()}  corr={corr:+.4f}  p={p:.4f} (ky vong DUONG){flag}")

    q_up_thresh = np.nanquantile(wick_ratio_up[valid_range], 1 - QUINTILE)
    q_down_thresh = np.nanquantile(wick_ratio_down[valid_range], 1 - QUINTILE)
    print(f"\nNguong quintile top 20%: wick_ratio_up >= {q_up_thresh:.4f}, wick_ratio_down >= {q_down_thresh:.4f}")

    def simulate_fade_R(entry_bar, fade_dir, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None, None, None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if fade_dir == 1:
                if l[j] <= sl_price:
                    return -1.0, sl_dist, window_end
            else:
                if h[j] >= sl_price:
                    return -1.0, sl_dist, window_end
        exit_price = c[window_end]
        raw = (exit_price - entry_price) * fade_dir
        return raw / sl_dist, sl_dist, window_end

    print("\n=== Giai thuyet 2: R-multiple GOP (truoc phi), DA DECLUSTER (khong overlap cua so exit) ===")
    for label, wick_arr, fade_dir, thresh in [
        ("Fade wick_ratio_up cao (short)", wick_ratio_up, -1, q_up_thresh),
        ("Fade wick_ratio_down cao (long)", wick_ratio_down, 1, q_down_thresh),
    ]:
        Rs_gross = []
        sl_dists = []
        n_candidates = 0
        next_allowed = 0
        for i in range(n):
            if not valid_range[i] or np.isnan(wick_arr[i]) or atr[i] <= 0 or np.isnan(atr[i]):
                continue
            if wick_arr[i] < thresh:
                continue
            n_candidates += 1
            if i < next_allowed:
                continue  # decluster: bo qua vi con overlap voi entry truoc
            r, sl_dist, window_end = simulate_fade_R(i, fade_dir, atr[i])
            if r is not None:
                Rs_gross.append(r)
                sl_dists.append(sl_dist)
                next_allowed = window_end + 1

        Rs_gross = np.array(Rs_gross)
        sl_dists = np.array(sl_dists)
        p_gross = permutation_p_mean(Rs_gross)
        print(f"\n--- {label}: n_candidate_tho={n_candidates}  n_sau_decluster={len(Rs_gross)} "
              f"({100*len(Rs_gross)/max(n_candidates,1):.1f}% giu lai) ---")
        print(f"  [Track A - R gop, truoc phi] TB={Rs_gross.mean():+.4f}R  "
              f"win={100*(Rs_gross>0).mean():.1f}%  p(gop>0)={p_gross:.4f}")
        for scenario_name, cost in COST_SCENARIOS.items():
            Rs_net = Rs_gross - cost / sl_dists
            p_net = permutation_p_mean(Rs_net)
            print(f"  [Track B - {scenario_name}] R rong TB={Rs_net.mean():+.4f}R  "
                  f"win={100*(Rs_net>0).mean():.1f}%  p(rong>0)={p_net:.4f}")


if __name__ == "__main__":
    run_timeframe("M15 (2022-04-11 -> nay, 4.24 nam)", DATA_DIR / "xauusd_m15.csv")
    run_timeframe("M30 (2018-01-10 -> nay, 8.49 nam)", DATA_DIR / "xauusd_m30.csv")
