"""
Nhom Z2 (2026-07-07) - Mduc hoi dung: bo "quy tac quan ly lenh" (breakeven/trailing/chot
mot phan) dinh dua ra co dua tren chien luoc/bang chung gi khong, hay chi la "base" thong
thuong. Tra loi trung thuc: quy tac exit DA TEST (SL=2xATR co dinh, thoat khi dao chieu
xac nhan hoac het 5 bar) la CO can cu - dung chinh xac lai R gop/rong da trich dan suot du
an. Nhung "quan ly dong" (doi SL ve hoa von, trailing, chot 1 phan) CHUA tung test - day la
kinh nghiem pho bien, KHONG phai bang chung rieng cua du an. Test ngay 3 bien the pho bien
nhat, ap dung DUNG tren wick_ratio_down (tin hieu da Confirmed, khong doi logic entry),
so sanh voi baseline co dinh (S1) - CHI giu bien the nao THAT SU cai thien so voi baseline,
khong giu vi "nghe hop ly".

PRE-REGISTERED:
- Baseline: SL=2xATR co dinh, thoat khi dao chieu xac nhan hoac het 5 bar (dung S1/U1)
- Bien the A (breakeven): sau khi lai >=1R, doi SL ve entry (hoa von) - loai bo kha nang
  1 lenh dang lai quay lai thua het 1R
- Bien the B (trailing ATR): sau khi lai >=1R, SL truot theo gia voi khoang cach 1xATR
  (hep hon SL goc 2xATR) - khoa bot loi nhuan da co
- Bien the C (chot 1 nua tai +1R): dong 50% khoi luong tai +1R, phan con lai giu SL goc,
  thoat theo quy tac cu (dao chieu/5 bar) - R bao cao la trung binh co trong 2 phan
Bao cao R gop + R rong (Standard $0.24) cho CA 4 (baseline + 3 bien the), permutation test.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(".") / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
COST_STANDARD = 0.24
QUINTILE = 0.20
RANDOM_SEED = 42
N_PERMUTATION = 2000


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    if len(vals) < 5:
        return np.nan
    real_sum = vals.sum()
    abs_vals = np.abs(vals)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(vals)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)
    total_range = h - l
    valid_range = total_range > 1e-9
    lower_wick = np.minimum(o, c) - l
    wick_ratio_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)
    q_thresh = np.nanquantile(wick_ratio_down[valid_range], 1 - QUINTILE)

    def simulate(entry_bar, atr_val, mode):
        """direction=long only (dung wick_ratio_down). Tra ve R (co the la R trung binh
        co trong neu mode='partial')."""
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        be_moved = False
        trail_sl = sl_price
        partial_done = False
        partial_R = None
        cur_sl = sl_price

        for j in range(entry_bar + 1, window_end + 1):
            # kiem tra SL hien tai (co the da doi) truoc
            if l[j] <= cur_sl:
                if mode == "partial" and partial_done:
                    # nua con lai bi stop tai cur_sl
                    r_remain = (cur_sl - entry_price) / sl_dist
                    return (partial_R + r_remain) / 2
                return (cur_sl - entry_price) / sl_dist  # = -1.0 neu chua doi SL

            unrealized_R = (c[j] - entry_price) / sl_dist

            if mode == "breakeven" and not be_moved and unrealized_R >= 1.0:
                cur_sl = entry_price
                be_moved = True

            if mode == "trailing" and unrealized_R >= 1.0:
                new_trail = c[j] - 1.0 * atr_val
                if new_trail > cur_sl:
                    cur_sl = new_trail

            if mode == "partial" and not partial_done and unrealized_R >= 1.0:
                partial_R = 1.0
                partial_done = True
                # nua con lai giu SL goc (khong doi ve hoa von) - dung tinh than "de chay"

        exit_price = c[window_end]
        r_final = (exit_price - entry_price) / sl_dist
        if mode == "partial" and partial_done:
            return (partial_R + r_final) / 2
        return r_final

    idx_all = np.where(valid_range & ~np.isnan(wick_ratio_down) & (wick_ratio_down >= q_thresh))[0]

    print(f"So event (wick_ratio_down quintile 80%): n={len(idx_all)}\n")

    for mode, label in [
        ("baseline", "Baseline (SL=2xATR co dinh, thoat dao chieu/5-bar) - dung S1"),
        ("breakeven", "Bien the A: doi SL ve hoa von sau +1R"),
        ("trailing", "Bien the B: trailing SL 1xATR sau +1R"),
        ("partial", "Bien the C: chot 50% tai +1R, nua con lai giu SL goc"),
    ]:
        Rs, sl_dists = [], []
        for i in idx_all:
            r = simulate(i, atr[i], mode)
            if r is not None:
                Rs.append(r)
                sl_dists.append(SL_MULT * atr[i])
        Rs = np.array(Rs)
        sl_dists = np.array(sl_dists)
        p_gross = permutation_p_mean(Rs)
        Rs_net = Rs - COST_STANDARD / sl_dists
        p_net = permutation_p_mean(Rs_net)
        flag_g = " <-- p<0.05" if p_gross < 0.05 else ""
        flag_n = " <-- p<0.05" if p_net < 0.05 else ""
        print(f"--- {label} ---")
        print(f"  n={len(Rs)}  R gop={Rs.mean():+.4f}R  win={100*(Rs>0).mean():.1f}%  p={p_gross:.4f}{flag_g}")
        print(f"  R rong (Standard $0.24)={Rs_net.mean():+.4f}R  p={p_net:.4f}{flag_n}")
        print()


if __name__ == "__main__":
    main()
