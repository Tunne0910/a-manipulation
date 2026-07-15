"""Chay lai A1, A2, A2b, A3 CHI tren du lieu H1 that (>= 2017-02-27), sau khi phat hien
va tu verify (analysis/verify_*.py) rang xauusd_h1.csv truoc ngay nay thuc chat la D1
bi gan nhan nham thanh H1 (1 bar/ngay, luon 00:00 GMT).

Cach loc: LOC THEO NGAY (time.date() >= 2017-02-27), KHONG dung nguong "<20 bar/ngay",
vi:
  - Loc theo ngay tach sach giai doan du lieu hong (truoc 2017-02-27, moi ngay chi 1 bar
    gia, khong phai H1 that) khoi giai doan du lieu H1 that (tu 2017-02-27).
  - Loc theo nguong bar/ngay se VO TINH loai luon cac ngay Chu Nhat/ngay le that (Giang
    Sinh, Nam Moi, Good Friday) trong giai doan du lieu SACH (2017-02-27 tro di) - nhung
    cac bar con lai trong nhung ngay do van la H1 that (chi la it gio hon vi thi truong
    dong cua that), khong can loai bo, giu lai khong gay sai lech.
  - Da verify: sau 2017-02-27, moi ngay bar-thap (<=3 bar, khong phai Chu Nhat) deu la
    ngay le da biet (Good Friday, Giang Sinh, Nam Moi) - khong con du lieu hong sot lai.

Chay: python test_group_a_filtered.py > ../analysis/results_group_a_filtered.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")


def load_h1_filtered():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    before = len(df)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    after = len(df)
    print(f"Loc H1: {before} -> {after} bar (bo {before - after} bar truoc {CUTOFF.date()})")
    return df


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def a1_a2(h1):
    h1["hour"] = h1["time"].dt.hour
    h1["range"] = h1["high"] - h1["low"]

    overlap_hours = [12, 13, 14, 15]
    asia_hours = [0, 1, 2, 3, 4, 5, 6]

    overlap = h1[h1["hour"].isin(overlap_hours)]
    asia = h1[h1["hour"].isin(asia_hours)]

    section("A1 (DATA DA LOC) - Bien do gia (H-L) trung binh: overlap vs Asia")
    print(f"So bar overlap: {len(overlap)}, so bar Asia: {len(asia)}")
    print(f"Range trung binh overlap: {overlap['range'].mean():.4f} (std {overlap['range'].std():.4f})")
    print(f"Range trung binh Asia:    {asia['range'].mean():.4f} (std {asia['range'].std():.4f})")
    print(f"Ty le overlap/Asia: {overlap['range'].mean() / asia['range'].mean():.3f}x")
    t_stat, t_p = stats.ttest_ind(overlap["range"], asia["range"], equal_var=False)
    u_stat, u_p = stats.mannwhitneyu(overlap["range"], asia["range"], alternative="greater")
    print(f"Welch t-test: t={t_stat:.3f}, p={t_p:.3e}")
    print(f"Mann-Whitney U (overlap > Asia): U={u_stat:.0f}, p={u_p:.3e}")

    section("A2 (DATA DA LOC) - Spread trung binh: Asia vs overlap")
    print(f"Spread - overlap: mean={overlap['spread'].mean():.2f}, std={overlap['spread'].std():.2f}, "
          f"unique={overlap['spread'].nunique()}")
    print(f"Spread - Asia:    mean={asia['spread'].mean():.2f}, std={asia['spread'].std():.2f}, "
          f"unique={asia['spread'].nunique()}")
    t2, p2 = stats.ttest_ind(asia["spread"], overlap["spread"], equal_var=False)
    u2, up2 = stats.mannwhitneyu(asia["spread"], overlap["spread"], alternative="greater")
    print(f"Welch t-test (Asia vs overlap, hai phia): t={t2:.3f}, p={p2:.3e}")
    print(f"Mann-Whitney U (Asia > overlap): U={u2:.0f}, p={up2:.3e}")

    section("A2b (DATA DA LOC) - Tick volume trung binh: overlap vs Asia")
    print(f"Tick volume overlap: mean={overlap['tick_volume'].mean():.1f}")
    print(f"Tick volume Asia:    mean={asia['tick_volume'].mean():.1f}")
    u3, up3 = stats.mannwhitneyu(overlap["tick_volume"], asia["tick_volume"], alternative="greater")
    print(f"Mann-Whitney U (overlap > Asia): U={u3:.0f}, p={up3:.3e}")

    return h1


def a3(h1):
    section("A3 (DATA DA LOC) - Ty le dinh/day trong ngay roi vao overlap vs ky vong deu")

    h1 = h1.copy()
    h1["date"] = h1["time"].dt.date

    daily_high_hour = h1.loc[h1.groupby("date")["high"].idxmax()][["date", "hour"]].rename(
        columns={"hour": "high_hour"})
    daily_low_hour = h1.loc[h1.groupby("date")["low"].idxmin()][["date", "hour"]].rename(
        columns={"hour": "low_hour"})
    n_days = len(daily_high_hour)
    print(f"So ngay: {n_days}")

    overlap_hours = {12, 13, 14, 15}
    for label, dfh, col in [("DINH (high)", daily_high_hour, "high_hour"),
                             ("DAY (low)", daily_low_hour, "low_hour")]:
        counts = dfh[col].value_counts().reindex(range(24), fill_value=0).sort_index()
        observed_overlap = counts[list(overlap_hours)].sum()
        pct_observed = observed_overlap / n_days * 100
        expected_each = n_days / 24
        chi2, chi_p = stats.chisquare(counts.values, f_exp=[expected_each] * 24)
        binom_res = stats.binomtest(observed_overlap, n_days, p=len(overlap_hours) / 24, alternative="greater")

        print(f"\n-- {label} --")
        print(f"Quan sat overlap: {observed_overlap}/{n_days} = {pct_observed:.2f}% "
              f"(ky vong {len(overlap_hours)/24*100:.2f}%)")
        print(f"Chi-square 24h: chi2={chi2:.2f}, p={chi_p:.3e}")
        print(f"Binomial (overlap > ky vong): p={binom_res.pvalue:.3e}")
        print("Top 8 gio nhieu nhat:")
        print(counts.sort_values(ascending=False).head(8).to_string())
        print(f"Ty le gio 0 GMT rieng: {counts[0]}/{n_days} = {counts[0]/n_days*100:.2f}% "
              f"(ky vong {1/24*100:.2f}%)")


def main():
    h1 = load_h1_filtered()
    h1 = a1_a2(h1)
    a3(h1)
    section("Pham vi du lieu")
    print(f"H1 filtered: {h1['time'].min()} -> {h1['time'].max()}  ({len(h1)} bar)")


if __name__ == "__main__":
    main()
