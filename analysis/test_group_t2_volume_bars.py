"""
Nhom T2 (2026-07-06) - Doi quy tac lay mau: volume bar (Lopez de Prado) thay clock-bar,
dung du lieu M1 co san (chi co ~3,4 thang gan nhat, 2026-03-20 -> 2026-07-02 - GIOI HAN
QUAN TRONG: day la 1 giai doan HEP, da duoc du an ghi nhan la giai doan bien dong cuc
doan lich su (rally 2025-2026) - KHONG the lam split-half/robustness qua nhieu regime
nhu T1. Ket qua o day phai doc voi than trong tuong duong Nhom R (tap trung 1 giai doan).

Ap dung LAI CHINH XAC phuong phap Nhom S1 (wick_ratio, Don Norman) nhung tren volume-bar
thay vi clock-bar H1 - de so sanh cong bang "co doi quy tac lay mau co doi ket luan khong",
khong doi logic tin hieu.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(".") / "data"
N_PERMUTATION = 2000
RANDOM_SEED = 42
LAGS = [1, 2, 3]
QUINTILE = 0.20
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
LIVE_SPREAD_DOLLAR = 0.24  # Standard - kich ban thuc te duy nhat con lien quan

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

def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values

def build_volume_bars(df, vol_threshold):
    """Gop M1 thanh volume-bar: dong bar khi tong tick_volume >= nguong."""
    opens, highs, lows, closes, vols, times = [], [], [], [], [], []
    cur_o = cur_h = cur_l = None
    cur_vol = 0
    for row in df.itertuples():
        if cur_o is None:
            cur_o = row.open
            cur_h = row.high
            cur_l = row.low
        else:
            cur_h = max(cur_h, row.high)
            cur_l = min(cur_l, row.low)
        cur_vol += row.tick_volume
        if cur_vol >= vol_threshold:
            opens.append(cur_o); highs.append(cur_h); lows.append(cur_l)
            closes.append(row.close); vols.append(cur_vol); times.append(row.time)
            cur_o = None; cur_h = None; cur_l = None; cur_vol = 0
    return pd.DataFrame({"time": times, "open": opens, "high": highs, "low": lows,
                          "close": closes, "volume": vols})

def main():
    df = pd.read_csv(DATA_DIR / "xauusd_m1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").reset_index(drop=True)
    print(f"M1 goc: n={len(df)}  {df['time'].min()} -> {df['time'].max()}")
    print("*** GIOI HAN: chi ~3,4 thang, 1 giai doan bien dong cao da biet - doc ket qua than trong ***\n")

    # Nguong volume-bar: xap xi cung "co lon trung binh" voi 1 bar M5 (5 x M1 trung binh)
    threshold = int(df["tick_volume"].mean() * 5)
    vbars = build_volume_bars(df, threshold)
    print(f"Volume-bar (nguong={threshold}): n={len(vbars)} bar")

    o, h, l, c = vbars["open"].values, vbars["high"].values, vbars["low"].values, vbars["close"].values
    n = len(vbars)
    atr = compute_atr(h, l, c, ATR_PERIOD)
    total_range = h - l
    valid_range = total_range > 1e-9
    upper_wick = h - np.maximum(o, c)
    lower_wick = np.minimum(o, c) - l
    wick_up = np.where(valid_range, upper_wick / np.where(valid_range, total_range, 1), np.nan)
    wick_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)

    ret_fwd = {}
    for lag in LAGS:
        r = np.full(n, np.nan)
        r[:-lag] = (c[lag:] - c[:-lag]) / c[:-lag] * 100
        ret_fwd[lag] = r

    print("\n=== Giai thuyet 1: tuong quan wick_ratio vs return bar sau (volume-bar) ===")
    for lag in LAGS:
        for name, arr, expect in [("wick_up", wick_up, "AM (fade)"), ("wick_down", wick_down, "DUONG (fade)")]:
            mask = valid_range & ~np.isnan(ret_fwd[lag]) & ~np.isnan(arr)
            corr, p = permutation_p_corr(arr[mask], ret_fwd[lag][mask])
            flag = " <-- p<0.05" if p < 0.05 else ""
            print(f"  {name} lag={lag}: n={mask.sum()}  corr={corr:+.4f}  p={p:.4f}  (ky vong {expect}){flag}")
    print()

    q_up = np.nanquantile(wick_up[valid_range], 1 - QUINTILE)
    q_down = np.nanquantile(wick_down[valid_range], 1 - QUINTILE)
    print(f"Nguong quintile: wick_up>={q_up:.4f}  wick_down>={q_down:.4f}\n")

    def simulate_fade_R(entry_bar, fade_dir, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None, None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if fade_dir == 1:
                if l[j] <= sl_price:
                    return -1.0, sl_dist
            else:
                if h[j] >= sl_price:
                    return -1.0, sl_dist
        exit_price = c[window_end]
        raw = (exit_price - entry_price) * fade_dir
        return raw / sl_dist, sl_dist

    for label, arr, fade_dir, thresh in [("Fade wick_up cao (short)", wick_up, -1, q_up),
                                          ("Fade wick_down cao (long)", wick_down, 1, q_down)]:
        Rs, sls = [], []
        for i in range(n):
            if not valid_range[i] or np.isnan(arr[i]) or atr[i] <= 0 or np.isnan(atr[i]):
                continue
            if arr[i] < thresh:
                continue
            r, sl = simulate_fade_R(i, fade_dir, atr[i])
            if r is not None:
                Rs.append(r); sls.append(sl)
        Rs = np.array(Rs); sls = np.array(sls)
        if len(Rs) < 5:
            print(f"--- {label}: n={len(Rs)} qua it ---\n")
            continue
        p_gross = permutation_p_mean(Rs)
        Rs_net = Rs - LIVE_SPREAD_DOLLAR / sls
        p_net = permutation_p_mean(Rs_net)
        print(f"--- {label}: n={len(Rs)} ---")
        print(f"  R gop TB={Rs.mean():+.4f}R  win={100*(Rs>0).mean():.1f}%  p(gop>0)={p_gross:.4f}")
        print(f"  R rong TB (Standard $0.24)={Rs_net.mean():+.4f}R  p(rong>0)={p_net:.4f}\n")

if __name__ == "__main__":
    main()
