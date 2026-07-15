"""Test hypothesis nhom B (hypotheses_to_test.md) tren du lieu vi mo cong khai da keo
(analysis/fetch_macro_data.py) + gold D1 co san (data/xauusd_d1.csv, KHONG keo lai).

Nguon va caveat:
- DXY THAT (chinh xac hon): DXYm tu MT5 (broker Exness), nhung chi co tu 2021-05-19.
- DXY PROXY (dai han hon): FRED DTWEXBGS (Broad Trade Weighted Dollar Index) - KHONG
  PHAI DXY that (basket 26 dong tien vs 6 dong tien cua DXY that, trong so khac nhau),
  nhung co du lieu tu 2006, du de bao phu toan bo lich su gold D1 (2014-2026).
- DFII10 (TIPS 10Y real yield), VIXCLS (VIX): FRED, chuan, khong co proxy issue.

QUAN TRONG (bai hoc tu lan chay dau, da tu phat hien va sua truoc khi ghi ket qua):
KHONG merge tat ca 5 chuoi vao 1 dataframe chung roi loc sau - lam vay se tu dong bop
toan bo mau ve khung thoi gian ngan nhat (DXY_real 2021+), lam mat ~7 nam lich su gold
(2014-2021) ma proxy DXY dai han (DTWEXBGS) le ra co the tan dung duoc, va lam sai lech
B4 (quy) tu ~48 quy con ~19 quy. Thay vao do, xay TUNG merged frame rieng, pham vi rong
nhat co the cho tung phep test, chi merge them chuoi nao thuc su can cho phep test do.

Chay: python test_group_b.py > ../analysis/results_group_b.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def load_gold():
    df = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    df["date"] = pd.to_datetime(df["time"], utc=True).dt.tz_localize(None).dt.normalize()
    df = df[["date", "close"]].rename(columns={"close": "gold"}).sort_values("date").reset_index(drop=True)
    df["gold_ret"] = np.log(df["gold"]).diff()
    return df[["date", "gold", "gold_ret"]]


def load_fred(name, col):
    df = pd.read_csv(DATA_DIR / f"{name}.csv", parse_dates=["date"])
    df = df.dropna(subset=[col]).sort_values("date").reset_index(drop=True)
    return df


def load_dxym():
    df = pd.read_csv(DATA_DIR / "dxym_d1.csv", parse_dates=["time"])
    df["date"] = pd.to_datetime(df["time"], utc=True).dt.tz_localize(None).dt.normalize()
    df = df[["date", "close"]].rename(columns={"close": "DXY_real"}).sort_values("date").reset_index(drop=True)
    df["DXY_real_ret"] = np.log(df["DXY_real"]).diff()
    return df[["date", "DXY_real", "DXY_real_ret"]]


def rolling_corr_report(sub, ret_col, label, note):
    roll = sub["gold_ret"].rolling(60).corr(sub[ret_col]).dropna()
    print(f"\n-- {label} ({note}) --")
    print(f"Pham vi merge: {sub['date'].min().date()} -> {sub['date'].max().date()}, n={len(sub)}")
    print(f"n cua so rolling hop le: {len(roll)}")
    print(f"Rolling corr: mean={roll.mean():.3f}, std={roll.std():.3f}, "
          f"min={roll.min():.3f}, max={roll.max():.3f}")
    sub2 = sub.iloc[-len(roll):].copy()
    sub2["roll_corr"] = roll.values
    sub2["year"] = sub2["date"].dt.year
    yearly = sub2.groupby("year")["roll_corr"].agg(["mean", "std", "min", "max", "count"])
    print("Theo nam:")
    print(yearly)
    return roll


def b1_rolling_corr(gold, dxy_real, dxy_broad):
    section("B1 - Rolling 60-ngay correlation(gold_ret, DXY_ret) - do bien thien qua thoi gian")

    m_real = gold.merge(dxy_real, on="date", how="inner").dropna(subset=["gold_ret", "DXY_real_ret"])
    rolling_corr_report(m_real, "DXY_real_ret", "DXY THAT (DXYm, MT5)",
                         "gioi han vi chi co tu 2021-05-19")

    m_broad = gold.merge(dxy_broad, on="date", how="inner").dropna(subset=["gold_ret", "DTWEXBGS_ret"])
    rolling_corr_report(m_broad, "DTWEXBGS_ret", "DXY PROXY (DTWEXBGS broad, FRED)",
                         "basket khac DXY that, nhung bao phu TOAN BO lich su gold (2014+), nhieu regime hon")


def fisher_z_diff_test(r1, n1, r2, n2):
    """Fisher z-test cho su khac biet giua 2 he so tuong quan doc lap (r1 vs r2).
    Tra ve (z, p_two_sided) - can de tra loi dung cau hoi B2 dat ra: BAN THAN su dich
    chuyen (r_riskoff - r_normal) co y nghia thong ke hay khong, chu khong chi hoi
    tung he so co khac 0 hay khong (2 cau hoi khac nhau)."""
    z1 = np.arctanh(r1)
    z2 = np.arctanh(r2)
    se = np.sqrt(1 / (n1 - 3) + 1 / (n2 - 3))
    z = (z1 - z2) / se
    p = 2 * (1 - stats.norm.cdf(abs(z)))
    return z, p


def b2_riskoff_corr(gold, dxy_real, dxy_broad, vix):
    section("B2 - Tuong quan gold-DXY trong giai doan risk-off (VIX cao) vs binh thuong")

    def run(dxy_df, ret_col, label):
        m = gold.merge(dxy_df, on="date", how="inner").merge(vix, on="date", how="inner")
        m = m.dropna(subset=["gold_ret", ret_col, "VIXCLS"])
        thr_abs = 30.0
        thr_pct = m["VIXCLS"].quantile(0.75)
        print(f"\n### {label} (pham vi {m['date'].min().date()} -> {m['date'].max().date()}, n={len(m)}) ###")
        print(f"Nguong VIX>30: {(m['VIXCLS'] > thr_abs).sum()} ngay; "
              f"VIX>75th pct mau ({thr_pct:.2f}): {(m['VIXCLS'] > thr_pct).sum()} ngay")
        for thr_label, thr in [("VIX>30", thr_abs), ("VIX>75th pct", thr_pct)]:
            riskoff = m[m["VIXCLS"] > thr]
            normal = m[m["VIXCLS"] <= thr]
            if len(riskoff) < 10:
                print(f"  {thr_label}: qua it quan sat risk-off (n={len(riskoff)}), bo qua")
                continue
            r_riskoff, p_riskoff = stats.pearsonr(riskoff["gold_ret"], riskoff[ret_col])
            r_normal, p_normal = stats.pearsonr(normal["gold_ret"], normal[ret_col])
            z_diff, p_diff = fisher_z_diff_test(r_riskoff, len(riskoff), r_normal, len(normal))
            print(f"  {thr_label}: risk-off n={len(riskoff)} corr={r_riskoff:.3f} (p={p_riskoff:.3e}) | "
                  f"normal n={len(normal)} corr={r_normal:.3f} (p={p_normal:.3e}) | "
                  f"dich chuyen {r_riskoff - r_normal:+.3f} | Fisher z-test cho CHINH dich chuyen nay: "
                  f"z={z_diff:.3f}, p={p_diff:.3e}")

    run(dxy_real, "DXY_real_ret", "DXY THAT (2021+)")
    run(dxy_broad, "DTWEXBGS_ret", "DXY PROXY broad (2014+, toan bo lich su gold)")


def b3_realyield_vs_dxy(gold, dxy_real, dxy_broad, dfii10, vix):
    section("B3 - |corr(gold, real yield)| vs |corr(gold, DXY)| trong giai doan KHONG risk-off (VIX thap)")

    def run(dxy_df, ret_col, label):
        m = gold.merge(dxy_df, on="date", how="inner").merge(dfii10, on="date", how="inner").merge(vix, on="date", how="inner")
        m = m.dropna(subset=["gold_ret", ret_col, "DFII10_diff", "VIXCLS"])
        vix_median = m["VIXCLS"].median()
        normal = m[m["VIXCLS"] <= vix_median]
        r_dxy, p_dxy = stats.pearsonr(normal["gold_ret"], normal[ret_col])
        r_yield, p_yield = stats.pearsonr(normal["gold_ret"], normal["DFII10_diff"])
        print(f"\n### {label} (pham vi {m['date'].min().date()} -> {m['date'].max().date()}, "
              f"VIX median={vix_median:.2f}, n_normal={len(normal)}) ###")
        print(f"|corr(gold, real yield)| = {abs(r_yield):.3f} (p={p_yield:.3e})")
        print(f"|corr(gold, DXY)|        = {abs(r_dxy):.3f} (p={p_dxy:.3e})")
        print(f"So sanh: {'real yield MANH HON' if abs(r_yield) > abs(r_dxy) else 'DXY MANH HON'}")

    dfii10 = dfii10.copy()
    dfii10["DFII10_diff"] = dfii10["DFII10"].diff()
    run(dxy_real, "DXY_real_ret", "DXY THAT (2021+)")
    run(dxy_broad, "DTWEXBGS_ret", "DXY PROXY broad (2014+)")


def b4_cb_buying_quarterly(gold, dfii10):
    section("B4 - Quy mua rong NHTW cao bat thuong vs dien bien gia vang, kiem soat loi suat thuc")
    print("(dung TOAN BO lich su gold D1 (2014+) va DFII10 day du, KHONG bi bop boi DXY_real 2021+)")

    wgc = pd.read_csv(DATA_DIR / "wgc_demand_quarterly.csv")

    def parse_q(s):
        q, yy = s.split(" '")
        return pd.Period(freq="Q", year=2000 + int(yy), quarter=int(q[1]))
    wgc["period"] = wgc["quarter"].apply(parse_q)

    gq = gold.copy()
    gq["period"] = gq["date"].dt.to_period("Q")
    gold_q = gq.groupby("period")["gold"].last().reset_index()
    gold_q["gold_qret_pct"] = gold_q["gold"].pct_change() * 100

    yq = dfii10.copy()
    yq["period"] = yq["date"].dt.to_period("Q")
    yield_q = yq.groupby("period")["DFII10"].agg(["first", "last"]).reset_index()
    yield_q["yield_q_change"] = yield_q["last"] - yield_q["first"]

    merged_q = wgc.merge(gold_q, on="period", how="inner").merge(
        yield_q[["period", "yield_q_change"]], on="period", how="inner")
    merged_q = merged_q.dropna(subset=["gold_qret_pct"]).sort_values("period")
    print(f"So quy co du lieu ca 3 chuoi: {len(merged_q)} "
          f"({merged_q['period'].min()} -> {merged_q['period'].max()})")

    cb_threshold = merged_q["Central banks"].quantile(0.75)
    print(f"Nguong 'mua rong cao bat thuong' (>75th percentile mau): {cb_threshold:.1f} tan/quy")

    high_cb = merged_q[merged_q["Central banks"] > cb_threshold]
    normal_cb = merged_q[merged_q["Central banks"] <= cb_threshold]
    print(f"\nSo quy mua cao: {len(high_cb)}, quy binh thuong: {len(normal_cb)}")
    print(f"Gold return trung binh (quy mua cao): {high_cb['gold_qret_pct'].mean():.2f}%")
    print(f"Gold return trung binh (quy binh thuong): {normal_cb['gold_qret_pct'].mean():.2f}%")
    u_stat, u_p = stats.mannwhitneyu(high_cb["gold_qret_pct"], normal_cb["gold_qret_pct"], alternative="greater")
    print(f"Mann-Whitney (quy mua cao > binh thuong): p={u_p:.3e}")

    controlled = merged_q[merged_q["yield_q_change"] >= -0.02]
    print(f"\n-- Kiem soat: chi xet quy loi suat thuc KHONG giam manh (change >= -0.02, n={len(controlled)}) --")
    high_cb_c = controlled[controlled["Central banks"] > cb_threshold]
    normal_cb_c = controlled[controlled["Central banks"] <= cb_threshold]
    print(f"So quy mua cao (trong dieu kien loc): {len(high_cb_c)}, binh thuong: {len(normal_cb_c)}")
    if len(high_cb_c) >= 5 and len(normal_cb_c) >= 5:
        print(f"Gold return trung binh (mua cao, loi suat khong giam): {high_cb_c['gold_qret_pct'].mean():.2f}%")
        print(f"Gold return trung binh (binh thuong, loi suat khong giam): {normal_cb_c['gold_qret_pct'].mean():.2f}%")
        u2, up2 = stats.mannwhitneyu(high_cb_c["gold_qret_pct"], normal_cb_c["gold_qret_pct"], alternative="greater")
        print(f"Mann-Whitney (co kiem soat): p={up2:.3e}")
    else:
        print("Khong du quan sat sau khi loc de test co y nghia.")

    print("\nDanh sach cac quy 'mua rong cao bat thuong':")
    print(high_cb[["quarter", "Central banks", "gold_qret_pct", "yield_q_change"]].to_string(index=False))

    print("\nToan bo chuoi quy (de doi chieu, tranh cherry-pick):")
    print(merged_q[["quarter", "Central banks", "gold_qret_pct", "yield_q_change"]].to_string(index=False))


def main():
    gold = load_gold()
    dxy_real = load_dxym()
    dxy_broad = load_fred("dtwexbgs", "DTWEXBGS")
    dxy_broad["DTWEXBGS_ret"] = np.log(dxy_broad["DTWEXBGS"]).diff()
    dfii10 = load_fred("dfii10", "DFII10")
    vix = load_fred("vixcls", "VIXCLS")

    section("Pham vi tung nguon (truoc khi merge - de doi chieu voi ket qua sau merge)")
    print(f"gold:      {gold['date'].min().date()} -> {gold['date'].max().date()}, n={len(gold)}")
    print(f"DXY_real:  {dxy_real['date'].min().date()} -> {dxy_real['date'].max().date()}, n={len(dxy_real)}")
    print(f"DTWEXBGS:  {dxy_broad['date'].min().date()} -> {dxy_broad['date'].max().date()}, n={len(dxy_broad)}")
    print(f"DFII10:    {dfii10['date'].min().date()} -> {dfii10['date'].max().date()}, n={len(dfii10)}")
    print(f"VIXCLS:    {vix['date'].min().date()} -> {vix['date'].max().date()}, n={len(vix)}")

    b1_rolling_corr(gold, dxy_real, dxy_broad)
    b2_riskoff_corr(gold, dxy_real, dxy_broad, vix)
    b3_realyield_vs_dxy(gold, dxy_real, dxy_broad, dfii10, vix)
    b4_cb_buying_quarterly(gold, dfii10)


if __name__ == "__main__":
    main()
