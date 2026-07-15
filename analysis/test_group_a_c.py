"""Kiem dinh hypothesis nhom A (bien dong theo phien) va nhom C (volatility clustering)
tren du lieu XAUUSDm that tu MT5 (xem hypotheses_to_test.md).

Du lieu: data/xauusd_h1.csv, data/xauusd_d1.csv (fetch_data.py da tao).
Server time cua broker Exness-MT5Trial7 da xac nhan trung UTC (chenh ~16s do do tre mang,
khong phai lech mui gio) -> dung truc tiep gio UTC trong file lam gio GMT, khong can convert.

Chay: python test_group_a_c.py > ../analysis/results_group_a_c.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

pd.set_option("display.width", 120)


def load(freq):
    path = DATA_DIR / f"xauusd_{freq}.csv"
    df = pd.read_csv(path, parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    return df


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def a1_a2_range_spread():
    h1 = load("h1")
    h1["hour"] = h1["time"].dt.hour
    h1["range"] = h1["high"] - h1["low"]

    overlap_hours = [12, 13, 14, 15]     # 12:00-16:00 GMT
    asia_hours = [0, 1, 2, 3, 4, 5, 6]   # 00:00-07:00 GMT

    overlap = h1[h1["hour"].isin(overlap_hours)]
    asia = h1[h1["hour"].isin(asia_hours)]

    section("A1 - Bien do gia (H-L) trung binh: London/NY overlap vs phien A")
    print(f"So bar overlap (12-16h GMT): {len(overlap)}, so bar Asia (0-7h GMT): {len(asia)}")
    print(f"Range trung binh overlap: {overlap['range'].mean():.4f}  (std {overlap['range'].std():.4f})")
    print(f"Range trung binh Asia:    {asia['range'].mean():.4f}  (std {asia['range'].std():.4f})")
    print(f"Ty le overlap/Asia: {overlap['range'].mean() / asia['range'].mean():.3f}x")

    t_stat, t_p = stats.ttest_ind(overlap["range"], asia["range"], equal_var=False)
    u_stat, u_p = stats.mannwhitneyu(overlap["range"], asia["range"], alternative="greater")
    print(f"Welch t-test: t={t_stat:.3f}, p={t_p:.3e}")
    print(f"Mann-Whitney U (H1: overlap > Asia): U={u_stat:.0f}, p={u_p:.3e}")

    section("A2 - Spread trung binh (points, tu field 'spread' cua MT5): Asia vs overlap")
    print(f"Spread field - overlap: mean={overlap['spread'].mean():.2f}, "
          f"std={overlap['spread'].std():.2f}, unique_values={overlap['spread'].nunique()}")
    print(f"Spread field - Asia:    mean={asia['spread'].mean():.2f}, "
          f"std={asia['spread'].std():.2f}, unique_values={asia['spread'].nunique()}")
    print("LUU Y: MT5 luu 'spread' theo bar lich su co the la spread hien tai/gan nhat duoc ghi lai "
          "chu khong chac chan la spread thuc te tai thoi diem do trong qua khu xa - can danh gia do tin cay "
          "qua so unique_values va bien thien truoc khi ket luan.")

    t2_stat, t2_p = stats.ttest_ind(asia["spread"], overlap["spread"], equal_var=False)
    u2_stat, u2_p = stats.mannwhitneyu(asia["spread"], overlap["spread"], alternative="greater")
    print(f"Welch t-test (Asia > overlap): t={t2_stat:.3f}, p={t2_p:.3e}")
    print(f"Mann-Whitney U (Asia > overlap): U={u2_stat:.0f}, p={u2_p:.3e}")

    section("A2b (bo sung) - Tick volume trung binh: Asia vs overlap (proxy thay the neu spread khong tin cay)")
    print(f"Tick volume overlap: mean={overlap['tick_volume'].mean():.1f}")
    print(f"Tick volume Asia:    mean={asia['tick_volume'].mean():.1f}")
    u3_stat, u3_p = stats.mannwhitneyu(overlap["tick_volume"], asia["tick_volume"], alternative="greater")
    print(f"Mann-Whitney U (overlap > Asia tick_volume): U={u3_stat:.0f}, p={u3_p:.3e}")

    return h1


def a3_extreme_hour_distribution(h1):
    section("A3 - Ty le dinh/day trong ngay roi vao khung overlap vs ky vong deu (16.7%)")

    h1 = h1.copy()
    h1["date"] = h1["time"].dt.date

    daily_high_hour = h1.loc[h1.groupby("date")["high"].idxmax()][["date", "hour"]].rename(
        columns={"hour": "high_hour"})
    daily_low_hour = h1.loc[h1.groupby("date")["low"].idxmin()][["date", "hour"]].rename(
        columns={"hour": "low_hour"})

    n_days = len(daily_high_hour)
    print(f"So ngay co du lieu H1: {n_days}")

    overlap_hours = {12, 13, 14, 15}

    for label, df_hour, col in [("DINH (high)", daily_high_hour, "high_hour"),
                                 ("DAY (low)", daily_low_hour, "low_hour")]:
        counts = df_hour[col].value_counts().reindex(range(24), fill_value=0).sort_index()
        observed_overlap = counts[list(overlap_hours)].sum()
        expected_overlap = n_days * (len(overlap_hours) / 24)
        pct_observed = observed_overlap / n_days * 100

        # chi-square goodness of fit tren toan bo 24 gio (ky vong deu 1/24 moi gio)
        expected_each = n_days / 24
        chi2, chi_p = stats.chisquare(counts.values, f_exp=[expected_each] * 24)

        # binomial test rieng cho khung overlap (4/24 gio) vs phan con lai
        binom_res = stats.binomtest(observed_overlap, n_days, p=len(overlap_hours) / 24, alternative="greater")

        print(f"\n-- {label} --")
        print(f"Quan sat trong overlap (12-16h GMT): {observed_overlap}/{n_days} = {pct_observed:.2f}% "
              f"(ky vong neu deu: {len(overlap_hours)/24*100:.2f}%)")
        print(f"Chi-square goodness-of-fit (24 gio, ky vong deu): chi2={chi2:.2f}, p={chi_p:.3e}")
        print(f"Binomial test (overlap > ky vong deu): p={binom_res.pvalue:.3e}")
        print("Phan bo theo gio (top 5 gio nhieu nhat):")
        print(counts.sort_values(ascending=False).head(5).to_string())


def c1_volatility_clustering():
    section("C1 - Autocorrelation cua |return| (D1), Ljung-Box")

    d1 = load("d1").sort_values("time").reset_index(drop=True)
    d1["ret"] = np.log(d1["close"]).diff()
    d1 = d1.dropna(subset=["ret"])
    abs_ret = d1["ret"].abs()
    sq_ret = d1["ret"] ** 2

    lags = [1, 2, 3, 5, 10, 20]
    acf_abs = acf(abs_ret, nlags=max(lags), fft=True)
    acf_sq = acf(sq_ret, nlags=max(lags), fft=True)

    print("Lag | ACF(|return|) | ACF(return^2)")
    for lag in lags:
        print(f"{lag:>3} | {acf_abs[lag]:>13.4f} | {acf_sq[lag]:>13.4f}")

    lb_abs = acorr_ljungbox(abs_ret, lags=lags, return_df=True)
    lb_sq = acorr_ljungbox(sq_ret, lags=lags, return_df=True)
    print("\nLjung-Box tren |return|:")
    print(lb_abs)
    print("\nLjung-Box tren return^2:")
    print(lb_sq)

    return d1


def c2_shock_aftermath(d1):
    section("C2 - Sau cu soc bien dong lon (|return| > 2 std), bien dong N ky sau co cao hon baseline?")

    ret = d1["ret"].values
    abs_ret = np.abs(ret)
    baseline_mean = abs_ret.mean()
    threshold = 2 * ret.std()

    shock_idx = np.where(abs_ret > threshold)[0]
    print(f"So quan sat: {len(ret)}, nguong soc (2 std |return|): {threshold:.5f}")
    print(f"So su kien soc: {len(shock_idx)} ({len(shock_idx)/len(ret)*100:.2f}% so ngay)")
    print(f"Baseline |return| trung binh toan mau: {baseline_mean:.5f}")

    for N in [1, 3, 5, 10]:
        post_vals = []
        for idx in shock_idx:
            window = abs_ret[idx + 1: idx + 1 + N]
            if len(window) == N:
                post_vals.append(window.mean())
        post_vals = np.array(post_vals)
        if len(post_vals) == 0:
            continue
        t_stat, p_val = stats.ttest_1samp(post_vals, baseline_mean, alternative="greater")
        w_stat, w_p = stats.wilcoxon(post_vals - baseline_mean, alternative="greater")
        print(f"\nN={N}: so su kien du lieu ({len(post_vals)}), "
              f"|return| trung binh N ky sau soc = {post_vals.mean():.5f} "
              f"({post_vals.mean()/baseline_mean:.2f}x baseline)")
        print(f"  1-sample t-test (> baseline): t={t_stat:.3f}, p={p_val:.3e}")
        print(f"  Wilcoxon signed-rank (> baseline): p={w_p:.3e}")


def c3_volume_volatility_corr(d1):
    section("C3 - Tuong quan |return| va tick_volume")

    x = d1["ret"].abs()
    y = d1["tick_volume"]
    pearson_r, pearson_p = stats.pearsonr(x, y)
    spearman_r, spearman_p = stats.spearmanr(x, y)
    print(f"So quan sat: {len(x)}")
    print(f"Pearson r = {pearson_r:.4f}, p = {pearson_p:.3e}")
    print(f"Spearman rho = {spearman_r:.4f}, p = {spearman_p:.3e}")


def main():
    h1 = a1_a2_range_spread()
    a3_extreme_hour_distribution(h1)
    d1 = c1_volatility_clustering()
    c2_shock_aftermath(d1)
    c3_volume_volatility_corr(d1)

    section("Pham vi du lieu su dung")
    h1_range = load("h1")
    d1_range = load("d1")
    print(f"H1: {h1_range['time'].min()} -> {h1_range['time'].max()}  ({len(h1_range)} bars)")
    print(f"D1: {d1_range['time'].min()} -> {d1_range['time'].max()}  ({len(d1_range)} bars)")
    print("Nguon: MT5 XAUUSDm, broker Exness-MT5Trial7 (demo), server time ~= UTC (xac nhan qua tick.time).")


if __name__ == "__main__":
    main()
