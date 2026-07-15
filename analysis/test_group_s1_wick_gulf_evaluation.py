"""
Nhom S1 (2026-07-05) - Hypothesis MOI, dan xuat DUNG chuoi Don Norman ("Cach dung 1" trong
domain-con-nguoi.md) - khac han G5 (test truc tiep pin bar/engulfing theo folklore, da
Reject). Day la lan dau du an test 1 candlestick-feature DUOC SUY RA tu Seven Stages thay
vi copy ten pattern co san.

CHUOI SUY LUAN (theo dung yeu cau cua domain-con-nguoi.md, khong duoc bo qua buoc nao):
1. Bias tam ly co ten trong behavioral finance: OVERREACTION ROI CORRECTION (De Bondt &
   Thaler 1985, Supported - da trich dan san trong domain-con-nguoi.md).
2. Vo o stage nao: Stage 5-7 (Perceive/Interpret/Evaluate) cua NHUNG NGUOI THAM GIA KHAC -
   cu the: TOC DO market "danh gia lai" 1 muc gia vua dat duoc. Neu gia day len roi bi day
   nguoc lai NGAY TRONG CUNG 1 BAR (bong nen dai, dong cua keo ve xa muc cao nhat), Gulf of
   Evaluation cua thi truong da DONG rat nhanh (danh gia "qua xa" gan nhu ngay lap tuc). Neu
   dong cua o gan muc cao nhat (than nen dac, bong ngan), Gulf of Evaluation CHUA dong trong
   bar do - danh gia van dang mo, chua co tin hieu "qua xa" ro rang.
3. Signature DO DUOC (khong phai "tam ly", la 1 con so cu the): wick_ratio_up = (high -
   max(open,close)) / (high-low); wick_ratio_down = (min(open,close)-low) / (high-low). Day
   la 1 CONTINUOUS feature (khong phai binary pattern-match nhu pin bar/engulfing cua G5) -
   dung LIEN TUC tren MOI bar, KHONG dieu kien tai vung S/R (khac han G5 - de tach rieng
   "wick ratio co gia tri du bao doc lap" khoi cau hoi "co gia tri THEM tai S/R" ma G5 da tra
   loi la KHONG).
4. Test DOC LAP bang du lieu (buoc nay - khong gia dinh truoc dau).
5. (Neu co tin hieu) Encode nhu 1 feature trong multi-feature classifier - KHONG ep thanh 1
   threshold cung (bai hoc tu rel_range/G2 - xem domain-con-nguoi.md).

AP DUNG DONG THOI phuong phap MOI da thong nhat voi Mduc (tach chien luoc/quan ly von): do
TIN HIEU THUAN TUY bang correlation + R-multiple GOP (truoc phi), KHONG tron voi cau hoi
quan ly von ($ SL) ngay tu dau - chi neu co tin hieu THAT o buoc nay moi tinh tiep quan ly
von o buoc sau.

PRE-REGISTERED (dinh nghia TRUOC khi chay):
- Gia thuyet 1 (tuong quan, khong phai chien luoc): wick_ratio_up cao -> return bar SAU am
  hon (fade); wick_ratio_down cao -> return bar SAU duong hon. Test Spearman correlation,
  permutation test (shuffle nhan, giu nguyen chuoi gia), lag 1/2/3 bar - CHUA dieu kien S/R.
- Gia thuyet 2 (R-multiple gop, neu gia thuyet 1 co tin hieu): fade bar co wick_ratio thuoc
  quintile cao nhat (top 20%), vao lenh tai close, SL=2xATR (chi de chuan hoa R, KHONG phai
  cau hoi quan ly von - xem ghi chu tren), thoat khi dao chieu xac nhan hoac het 5 bar (dung
  method luan cua G2-PnL de nhat quan). Bao cao R-multiple GOP (truoc spread) rieng khoi R
  RONG (sau spread) - tach 2 cau hoi ro rang.
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
# Kich ban chi phi round-turn 0.01 lot XAUUSDm - xem real_cost_and_account_type_report.md
COST_SCENARIOS = {
    "Standard (Observed, $0.24)": 0.24,
    "Raw Spread tot nhat (spread~0 + $7/lot commission)": 0.07,
    "Zero tot nhat (spread~0 + $5.5/lot commission)": 0.055,
    "Raw Spread neu spread that ~= Dukascopy 2020 ($0.40) + commission": 0.47,
    "Zero neu spread that ~= Dukascopy 2020 ($0.40) + commission": 0.455,
}
RANDOM_SEED = 42
N_PERMUTATION = 2000  # giam tu 20000 - rang buoc bo nho sandbox, van du chinh xac cho loc so bo
LAGS = [1, 2, 3]
QUINTILE = 0.20


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def permutation_p_corr(x, y, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    """Vectorized nhung tiet kiem bo nho: rank 1 lan (float32), moi vong lap chi shuffle
    1 mang y_rank bang rng.permutation (O(n), khong argsort ca ma tran) - tranh OOM."""
    rng = np.random.default_rng(seed)
    x_rank = pd.Series(x).rank().values.astype(np.float32)
    y_rank = pd.Series(y).rank().values.astype(np.float32)
    n = len(x_rank)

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


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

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

    print("=== Giai thuyet 1: tuong quan wick_ratio vs return bar sau (Spearman, chua dieu kien S/R) ===")
    print()
    for lag in LAGS:
        mask_up = valid_range & ~np.isnan(ret_fwd[lag]) & ~np.isnan(wick_ratio_up)
        corr, p = permutation_p_corr(wick_ratio_up[mask_up], ret_fwd[lag][mask_up])
        flag = " <-- p<0.05" if p < 0.05 else ""
        expect = "ky vong AM (fade)"
        print(f"  wick_ratio_up  lag={lag}: n={mask_up.sum()}  corr={corr:+.4f}  p={p:.4f}  ({expect}){flag}")

        mask_down = valid_range & ~np.isnan(ret_fwd[lag]) & ~np.isnan(wick_ratio_down)
        corr, p = permutation_p_corr(wick_ratio_down[mask_down], ret_fwd[lag][mask_down])
        flag = " <-- p<0.05" if p < 0.05 else ""
        expect = "ky vong DUONG (fade)"
        print(f"  wick_ratio_down lag={lag}: n={mask_down.sum()}  corr={corr:+.4f}  p={p:.4f}  ({expect}){flag}")
    print()

    print("=== Giai thuyet 2: R-multiple GOP (truoc phi) khi fade quintile wick_ratio cao nhat ===")
    print("=== (tach rieng khoi cau hoi quan ly von - SL=2xATR o day CHI de chuan hoa R) ===")
    print()

    q_up_thresh = np.nanquantile(wick_ratio_up[valid_range], 1 - QUINTILE)
    q_down_thresh = np.nanquantile(wick_ratio_down[valid_range], 1 - QUINTILE)
    print(f"Nguong quintile top 20%: wick_ratio_up >= {q_up_thresh:.4f}, wick_ratio_down >= {q_down_thresh:.4f}")
    print()

    def simulate_fade_R(entry_bar, fade_dir, atr_val):
        """fade_dir=-1 (short, fade wick_up) hoac +1 (long, fade wick_down)."""
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None, None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        ref_price = entry_price  # "dao chieu xac nhan" = quay lai duoi/tren entry (dung lam moc)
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

    for label, wick_arr, fade_dir, thresh in [
        ("Fade wick_ratio_up cao (short)", wick_ratio_up, -1, q_up_thresh),
        ("Fade wick_ratio_down cao (long)", wick_ratio_down, 1, q_down_thresh),
    ]:
        Rs_gross = []
        sl_dists = []
        for i in range(n):
            if not valid_range[i] or np.isnan(wick_arr[i]) or atr[i] <= 0 or np.isnan(atr[i]):
                continue
            if wick_arr[i] < thresh:
                continue
            r, sl_dist = simulate_fade_R(i, fade_dir, atr[i])
            if r is not None:
                Rs_gross.append(r)
                sl_dists.append(sl_dist)
        Rs_gross = np.array(Rs_gross)
        sl_dists = np.array(sl_dists)
        p_gross = permutation_p_mean(Rs_gross)
        print(f"--- {label}: n={len(Rs_gross)} ---")
        print(f"  R gop TB (truoc phi, do CHAT LUONG TIN HIEU thuan)={Rs_gross.mean():+.4f}R  "
              f"win={100*(Rs_gross>0).mean():.1f}%  p(gop>0)={p_gross:.4f}")
        for scenario_name, cost in COST_SCENARIOS.items():
            Rs_net = Rs_gross - cost / sl_dists
            p_net = permutation_p_mean(Rs_net)
            print(f"  [{scenario_name}] R rong TB=${cost:.3f}/lenh -> {Rs_net.mean():+.4f}R  "
                  f"win={100*(Rs_net>0).mean():.1f}%  p(rong>0)={p_net:.4f}")
        print()


if __name__ == "__main__":
    main()
