"""Nhom K (2026-07-05) - Pattern MOI, KHONG phai bracket-tai-trigger (khac han 4 lan da that
bai: I1/I3/I3+buffer/J-straddle, cong I9/J-fade). Dung lai E3 (da Confirmed tu Phase 3, chua
tung duoc xay thanh chien luoc): "tick volume tang vot (spike) tai 1 bar co xu huong di kem
hoac dan truoc (lag 1-3 bar) bien dong (|return|) tang cao hon baseline" - suy giam don dieu,
muot ma (r=0.345/0.236/0.202/0.169 tai lag 0/1/2/3), p~0 o moi lag, n=55041.

KHAC BIET COT LOI so voi 4 pattern da Reject: day la tin hieu CANH BAO SOM, KHONG phai dua
vao lenh NGAY TAI trigger bar bang bracket/stop order. Tin hieu spike[t] CHI biet duoc SAU KHI
bar t da dong (tick_volume la thuoc tinh cua ca bar). Vao lenh o day dung MARKET ORDER tai
close[t] (~ open[t+1]), KHONG dung bracket/stop order, KHONG co "ai cham truoc" - loai bo hoan
toan co che rang buoc "ca 2 muc cung cham 1 bar" da ha guc I1/I3/I3+buffer/J-straddle/I9/J-fade.

Van de con lai CHUA biet: E3 chi Confirmed VE DO LON bien dong (|return|), khong noi gi ve
HUONG. Truoc khi xay rule giao dich, PHAI do tuong quan giua dau cua return[t] (bar spike, da
biet luc dong lenh) va return[t+1..t+3] (tiep dien hay dao chieu) - day la buoc pre-register
BAT BUOC truoc khi chon rule CONTINUATION hay REVERSION, tranh HARKing (giong cach da lam voi
Test 2 cua Nhom J).

Nguong dung LAI CHINH XAC tu E3 (khong tu dien lai): "volume spike" = tick_volume > mean +
2*std TOAN MAU (full-sample, dung nhu test_group_e3.py).

Chay: python test_group_k1_volume_spike_direction.py > results_group_k1_volume_spike_direction.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SPIKE_STD_MULT = 2.0  # dung dung E3
LIVE_SPREAD_DOLLAR = 0.24
RANDOM_SEED = 42
N_PLACEBO = 3000
N_PERMUTATION = 20000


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
    df["ret"] = np.log(df["close"]).diff()

    close = df["close"].values
    ret = df["ret"].values
    vol = df["tick_volume"].values
    n = len(df)

    vol_mean, vol_std = vol.mean(), vol.std()
    threshold = vol_mean + SPIKE_STD_MULT * vol_std
    spike_mask = vol > threshold
    spike_idx = np.where(spike_mask)[0]
    spike_idx = spike_idx[(spike_idx >= 1) & (spike_idx < n - 4)]  # can du bar truoc/sau
    print(f"So bar H1: {n}, nguong spike (mean+{SPIKE_STD_MULT}std): {threshold:.0f}, "
          f"so spike bar hop le: {len(spike_idx)} ({100*len(spike_idx)/n:.2f}%)")

    rng = np.random.default_rng(RANDOM_SEED)
    non_spike_pool = np.array([i for i in range(1, n - 4) if not spike_mask[i]])
    placebo_idx = rng.choice(non_spike_pool, size=min(N_PLACEBO, len(non_spike_pool)), replace=False)

    # ============ BUOC 1 (pre-register, lam TRUOC khi chon rule): do tuong quan huong ============
    print(f"\n{'='*90}\nBUOC 1 - Tuong quan sign(return spike bar) vs return[t+lag] (continuation hay reversion?)\n{'='*90}")
    sign_spike = np.sign(ret[spike_idx])
    for lag in [1, 2, 3]:
        future_ret = ret[spike_idx + lag]
        rho, p_rho = stats.spearmanr(sign_spike, future_ret)
        pear_r, p_pear = stats.pearsonr(sign_spike, future_ret)
        # ty le "tiep dien" (cung dau) don gian de doi chieu truc quan
        same_sign = (np.sign(future_ret) == sign_spike)
        same_sign = same_sign[np.sign(future_ret) != 0]
        cont_rate = same_sign.mean() if len(same_sign) else float("nan")
        print(f"  lag={lag}: Spearman rho={rho:+.4f} (p={p_rho:.4f}), Pearson r={pear_r:+.4f} (p={p_pear:.4f}), "
              f"ty le cung dau (tiep dien)={100*cont_rate:.2f}% (n={len(same_sign)})")

    # ============ BUOC 2: xay 2 rule (CONTINUATION vs REVERSION), test ca 2, khong chon truoc ============
    print(f"\n{'='*90}\nBUOC 2 - Rule giao dich: vao MARKET tai close[t] (spike bar), giu N bar, dong cung\n{'='*90}")
    print("Khong dung bracket/stop order - khong co van de 'ai cham truoc'. Ca 2 huong (tiep dien")
    print("va dao chieu) deu duoc test day du, KHONG chon truoc dua tren ket qua Buoc 1 (de doi chieu).")

    def run_rule(idx_list, mode, N, sl_mult=None, atr=None):
        pnls = []
        for t in idx_list:
            if t + N >= n:
                continue
            direction = np.sign(ret[t]) if mode == "continuation" else -np.sign(ret[t])
            if direction == 0:
                continue
            entry_price = close[t]
            exit_price = close[t + N]
            pnl = (exit_price - entry_price) * direction
            pnls.append(pnl)
        return np.array(pnls)

    for mode in ["continuation", "reversion"]:
        print(f"\n--- Mode: {mode.upper()} ---")
        for N in [1, 2, 3]:
            real_pnls = run_rule(spike_idx, mode, N)
            placebo_pnls = run_rule(placebo_idx, mode, N)
            if len(real_pnls) < 20:
                print(f"  N={N}: KHONG DU DU LIEU (n={len(real_pnls)})")
                continue
            net = real_pnls - LIVE_SPREAD_DOLLAR
            placebo_net = placebo_pnls - LIVE_SPREAD_DOLLAR
            p_perm = permutation_p(net)
            u_p = stats.mannwhitneyu(net, placebo_net, alternative="greater")[1] if len(placebo_net) >= 20 else float("nan")
            print(f"  N={N}: n={len(net)}, PnL rong TB=${net.mean():+.4f}, median=${np.median(net):+.4f}, "
                  f"win={100*(net>0).mean():.1f}%, permutation p(>0)={p_perm:.4f}, vs placebo (TB=${placebo_net.mean():+.4f}) "
                  f"Mann-Whitney p={u_p:.4f}")

    print(f"\n{'='*90}\nGHI CHU\n{'='*90}")
    print("- Nguong spike (mean+2std) tinh full-sample (nhu E3 goc) - co look-ahead nhe cho 1 bai")
    print("  test so bo trong-mau; neu Confirm, ban trien khai thuc te can dung rolling window.")
    print("- Day la buoc dau tien cho domain K - CHUA Confirm, dang quyet dinh co dang dau tu them")
    print("  (them SL/ATR, verify tick that qua Claude Code) hay khong.")


if __name__ == "__main__":
    main()
