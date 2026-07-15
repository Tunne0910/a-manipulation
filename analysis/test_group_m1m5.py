"""Phase 3b buoc 1: volatility clustering + autocorrelation tren M1/M5 (XAUUSDm that).
Lap lai dung phuong phap da dung o C1/C2/C3 (H1/D1, xem test_group_a_c.py) va F3
(autocorrelation cua sign(return), xem test_group_f3.py) - khong doi cach lam, chi doi
khung thoi gian, de so sanh cong bang.

GIOI HAN DA BIET TRUOC (xem Claude Code report + roadmap.md Phase 3b): M1 chi co ~3.4
thang lich su (1 regime bien dong cao duy nhat), M5 ~16.9 thang (~1.4 nam, van chi 1
khoang thoi gian lien tuc). Ca 2 CHUA dat tieu chi hoi tu cua du an (>=2 giai doan khac
tinh chat) - moi ket qua o day la SO BO, khong duoc Confirm chi voi 1 lan chay nay.

Chay: python test_group_m1m5.py > results_group_m1m5.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load(freq):
    path = DATA_DIR / f"xauusd_{freq}.csv"
    df = pd.read_csv(path, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    return df.sort_values("time").reset_index(drop=True)


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def volatility_clustering(df, label):
    section(f"[{label}] Volatility clustering - ACF(|return|), ACF(return^2), Ljung-Box")
    df = df.copy()
    df["ret"] = np.log(df["close"]).diff()
    df = df.dropna(subset=["ret"])
    abs_ret = df["ret"].abs()
    sq_ret = df["ret"] ** 2

    lags = [1, 2, 3, 5, 10, 20, 50]
    acf_abs = acf(abs_ret, nlags=max(lags), fft=True)
    acf_sq = acf(sq_ret, nlags=max(lags), fft=True)

    print("Lag | ACF(|return|) | ACF(return^2)")
    for lag in lags:
        print(f"{lag:>4} | {acf_abs[lag]:>13.4f} | {acf_sq[lag]:>13.4f}")

    lb_abs = acorr_ljungbox(abs_ret, lags=[1, 5, 10, 20], return_df=True)
    lb_sq = acorr_ljungbox(sq_ret, lags=[1, 5, 10, 20], return_df=True)
    print("\nLjung-Box tren |return|:")
    print(lb_abs)
    print("\nLjung-Box tren return^2:")
    print(lb_sq)
    return df


def raw_return_autocorrelation(df, label):
    section(f"[{label}] Autocorrelation cua RETURN THAT (khong lay tri tuyet doi) - momentum/mean-reversion")
    ret = df["ret"].dropna()
    lags = [1, 2, 3, 5, 10, 20]
    acf_ret = acf(ret, nlags=max(lags), fft=True)
    print("Lag | ACF(return)  (am = mean-reversion, duong = momentum)")
    for lag in lags:
        print(f"{lag:>4} | {acf_ret[lag]:>10.4f}")
    lb = acorr_ljungbox(ret, lags=[1, 5, 10, 20], return_df=True)
    print("\nLjung-Box tren return (kiem tra co autocorrelation nao khong, ca am lan duong):")
    print(lb)

    # sign persistence: P(sign[t] == sign[t-1]) so voi 50% ky vong neu random walk
    sign = np.sign(ret.values)
    sign = sign[sign != 0]
    match = (sign[1:] == sign[:-1]).mean()
    n = len(sign) - 1
    # binomial test 2 phia: co khac 50% khong
    binom_res = stats.binomtest(int(match * n), n, p=0.5, alternative="two-sided")
    print(f"\nP(sign[t]==sign[t-1]) = {match:.4f} (ky vong random walk: 0.500), n={n}")
    print(f"Binomial test 2 phia vs 50%: p={binom_res.pvalue:.3e}")


def shock_aftermath(df, label):
    section(f"[{label}] Sau cu soc bien dong lon (|return| > 2 std), N bar sau co cao hon baseline?")
    ret = df["ret"].values
    abs_ret = np.abs(ret)
    baseline_mean = abs_ret.mean()
    threshold = 2 * ret.std()
    shock_idx = np.where(abs_ret > threshold)[0]
    print(f"So quan sat: {len(ret)}, nguong soc (2 std |return|): {threshold:.6f}")
    print(f"So su kien soc: {len(shock_idx)} ({len(shock_idx)/len(ret)*100:.2f}%)")
    print(f"Baseline |return| trung binh toan mau: {baseline_mean:.6f}")

    for N in [1, 3, 5, 10, 20]:
        post_vals = []
        for idx in shock_idx:
            window = abs_ret[idx + 1: idx + 1 + N]
            if len(window) == N:
                post_vals.append(window.mean())
        post_vals = np.array(post_vals)
        if len(post_vals) < 5:
            continue
        t_stat, p_val = stats.ttest_1samp(post_vals, baseline_mean, alternative="greater")
        w_stat, w_p = stats.wilcoxon(post_vals - baseline_mean, alternative="greater")
        print(f"N={N:>3}: n_events={len(post_vals)}, |return| trung binh sau soc = {post_vals.mean():.6f} "
              f"({post_vals.mean()/baseline_mean:.2f}x baseline), t-test p={p_val:.3e}, Wilcoxon p={w_p:.3e}")


def session_pattern(df, label):
    section(f"[{label}] Range trung binh theo phien: London/NY overlap (12-15h GMT) vs Asia (0-6h GMT)")
    df = df.copy()
    df["hour"] = df["time"].dt.hour
    df["range"] = df["high"] - df["low"]
    overlap = df[df["hour"].isin([12, 13, 14, 15])]
    asia = df[df["hour"].isin([0, 1, 2, 3, 4, 5, 6])]
    print(f"So bar overlap: {len(overlap)}, so bar Asia: {len(asia)}")
    print(f"Range trung binh overlap: {overlap['range'].mean():.4f}")
    print(f"Range trung binh Asia:    {asia['range'].mean():.4f}")
    print(f"Ty le overlap/Asia: {overlap['range'].mean() / asia['range'].mean():.3f}x")
    u_stat, u_p = stats.mannwhitneyu(overlap["range"], asia["range"], alternative="greater")
    print(f"Mann-Whitney U (overlap > Asia): p={u_p:.3e}")


def volume_volatility_corr(df, label):
    section(f"[{label}] Tuong quan |return| va tick_volume")
    x = df["ret"].abs()
    y = df["tick_volume"]
    pearson_r, pearson_p = stats.pearsonr(x, y)
    spearman_r, spearman_p = stats.spearmanr(x, y)
    print(f"So quan sat: {len(x)}")
    print(f"Pearson r = {pearson_r:.4f}, p = {pearson_p:.3e}")
    print(f"Spearman rho = {spearman_r:.4f}, p = {spearman_p:.3e}")


def main():
    for freq, label in [("m1", "M1"), ("m5", "M5")]:
        raw = load(freq)
        print(f"\n\n{'#'*90}\n# KHUNG {label} - {raw['time'].min()} -> {raw['time'].max()}  ({len(raw)} bars)\n{'#'*90}")
        df = volatility_clustering(raw, label)
        raw_return_autocorrelation(df, label)
        shock_aftermath(df, label)
        session_pattern(df, label)
        volume_volatility_corr(df, label)

    section("GIOI HAN DA BIET (nhac lai, xem doc-string dau file)")
    print("M1: ~3.4 thang, 1 regime bien dong cao duy nhat (2026-03-20 -> 2026-07-02).")
    print("M5: ~16.9 thang, van 1 khoang lien tuc (2025-02-03 -> 2026-07-02), chua qua >=2 regime khac tinh chat.")
    print("Ket qua duoi day la SO BO (Proposed), khong Confirm chi voi 1 lan chay nay - can hoac (a) doi co them")
    print("du lieu M1 dai hon theo thoi gian thuc, hoac (b) coi day la gioi han cung cua nguon du lieu nay.")


if __name__ == "__main__":
    main()
