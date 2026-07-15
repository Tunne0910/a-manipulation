"""analysis/test_btc_group_a.py — them 2026-07-12 (prompt_claude_code_btc_group_a_2026-07-12.md).

Nhom A-BTC — cau truc thoi gian cua bien dong (btc_hypotheses_to_test.md muc "Nhom A-BTC").
Mirror phuong phap thong ke analysis/test_group_a_filtered.py (Welch t + Mann-Whitney,
chi-square/binomial) nhung KHONG ke thua bat ky Confirmed/Rejected nao tu XAUUSD (nguyen
tac so 0, market_analysis_method_btc.md) — moi ket qua o day la bang chung MOI, rieng cho
domain BTC.

Du lieu: data/btc_1h.csv (A1/A2/A3), data/btc_15m.csv (A5, can do phan giai 15 phut quanh
moc settlement; A3 tinh bang 1h - gio chua dinh cao trong ngay la BAT BIEN theo do phan giai
vi bar 1h la hop cua 4 bar 15m cung gio, nen dung 1h cho A3 la du, khong can lap lai bang
15m), data/btc_1d.csv (A4). Tat ca UTC, da audit sach (Nhom 0-BTC PASS).

Ky luat chung (ap dung MOI test, theo dung prompt trien khai):
  - Bao cao CA effect size lan p-value — n lon (chuc nghin bar) khien p nho la binh thuong,
    KHONG phai bang chung effect co y nghia thuc te. Nguong tham khao effect size dang chu y
    (khong phai nguong Confirm/Reject cung): ty le >= 1.3x hoac <= 0.77x (tuong duong benchmark
    XAUUSD overlap/Asia=1.76x nhung khoan du hon vi day la lan dau test tren domain BTC).
  - Placebo cung domain: cua so/moc GIA (khong co cau chuyen actor that) phai THUA cua so/moc
    THAT, khong chi thang zero.
  - Robustness 2-nua-mau: 2020-01-01 -> 2022-12-31 va 2023-01-01 -> 2026-07-12 (cutoff dung
    THEO NGAY UTC, khong theo so bar, vi 15m/1h/1d co so bar/ngay khac nhau).
  - KHONG suy ra rule trade — chat lieu Tang 1 (KHI NAO), Cowork+Mduc tu quyet Confirmed/
    Rejected sau khi doc bao cao nay.

Chay tung test: python test_btc_group_a.py a1a2 | a3 | a4 | a5 | all
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

HALF1_END = pd.Timestamp("2022-12-31 23:59:59", tz="UTC")
HALF2_START = pd.Timestamp("2023-01-01 00:00:00", tz="UTC")

US_HOURS = [13, 14, 15, 16, 17, 18, 19]  # 13:30-20:00 UTC lam tron ve gio tron gan nhat
                                          # (bar 1h khong the bat diem 13:30 chinh xac —
                                          # ghi ro day la xap xi, KHONG che giau)
ASIA_HOURS = [0, 1, 2, 3, 4, 5, 6]        # 00:00-07:00 UTC khop chinh xac 7 gio tron

SETTLEMENT_HOURS = [0, 8, 16]
PLACEBO_SETTLEMENT_HOURS = [4, 12, 20]


def section(title):
    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)


def load_1h():
    df = pd.read_csv(DATA_DIR / "btc_1h.csv", parse_dates=["open_time_utc"])
    df["open_time_utc"] = pd.to_datetime(df["open_time_utc"], utc=True)
    df["hour"] = df["open_time_utc"].dt.hour
    df["date"] = df["open_time_utc"].dt.date
    df["range"] = df["high"] - df["low"]
    return df


def load_15m():
    df = pd.read_csv(DATA_DIR / "btc_15m.csv", parse_dates=["open_time_utc"])
    df["open_time_utc"] = pd.to_datetime(df["open_time_utc"], utc=True)
    df["range"] = df["high"] - df["low"]
    return df


def load_1d():
    df = pd.read_csv(DATA_DIR / "btc_1d.csv", parse_dates=["open_time_utc"])
    df["open_time_utc"] = pd.to_datetime(df["open_time_utc"], utc=True)
    df["range"] = df["high"] - df["low"]
    df["weekday"] = df["open_time_utc"].dt.weekday  # 5=Sat, 6=Sun
    return df


def split_halves(df, ts_col):
    h1 = df[df[ts_col] <= HALF1_END]
    h2 = df[df[ts_col] >= HALF2_START]
    return h1, h2


def _fmt_effect(ratio):
    flag = " <-- DANG CHU Y" if (ratio >= 1.3 or ratio <= 1/1.3) else ""
    return f"{ratio:.3f}x{flag}"


# ---------------------------------------------------------------------------------
# A1-BTC / A2-BTC — range & volume: khung My vs khung A
# ---------------------------------------------------------------------------------

def _a1a2_core(df, label):
    us = df[df["hour"].isin(US_HOURS)]
    asia = df[df["hour"].isin(ASIA_HOURS)]

    range_ratio = us["range"].mean() / asia["range"].mean()
    t_r, p_r = stats.ttest_ind(us["range"], asia["range"], equal_var=False)
    u_r, up_r = stats.mannwhitneyu(us["range"], asia["range"], alternative="greater")

    vol_ratio = us["volume"].mean() / asia["volume"].mean()
    t_v, p_v = stats.ttest_ind(us["volume"], asia["volume"], equal_var=False)
    u_v, up_v = stats.mannwhitneyu(us["volume"], asia["volume"], alternative="greater")

    print(f"\n-- {label}: n_US={len(us)}, n_Asia={len(asia)} --")
    print(f"  A1 range:  US mean={us['range'].mean():.2f}  Asia mean={asia['range'].mean():.2f}  "
          f"ratio={_fmt_effect(range_ratio)}  Welch p={p_r:.3e}  MWU p={up_r:.3e}")
    print(f"  A2 volume: US mean={us['volume'].mean():.1f}  Asia mean={asia['volume'].mean():.1f}  "
          f"ratio={_fmt_effect(vol_ratio)}  Welch p={p_v:.3e}  MWU p={up_v:.3e}")

    return {"range_ratio": range_ratio, "range_p": up_r, "vol_ratio": vol_ratio, "vol_p": up_v}


def _placebo_windows(offset):
    return [(h + offset) % 24 for h in US_HOURS]


def a1_a2(h1_df):
    section("A1-BTC / A2-BTC — Range & Volume: khung My (13:30-20:00 UTC, xap xi) vs khung A (00:00-07:00 UTC)")

    full = _a1a2_core(h1_df, "TOAN MAU")

    half1, half2 = split_halves(h1_df, "open_time_utc")
    print("\n-- Robustness 2-nua-mau --")
    r1 = _a1a2_core(half1, "Nua 1 (2020-01 -> 2022-12)")
    r2 = _a1a2_core(half2, "Nua 2 (2023-01 -> 2026-07)")
    same_direction = (full["range_ratio"] > 1) == (r1["range_ratio"] > 1) == (r2["range_ratio"] > 1)
    print(f"\n  Huong (range US>Asia) giu nguyen ca 2 nua mau: {same_direction}")

    section("A1-BTC / A2-BTC — Placebo cung domain (cua so dich +-3h/+-6h, khong co cau chuyen actor)")
    asia = h1_df[h1_df["hour"].isin(ASIA_HOURS)]
    placebo_ratios = []
    for offset in (-6, -3, 3, 6):
        shifted_hours = _placebo_windows(offset)
        shifted = h1_df[h1_df["hour"].isin(shifted_hours)]
        ratio = shifted["range"].mean() / asia["range"].mean()
        placebo_ratios.append(ratio)
        print(f"  Placebo dich {offset:+d}h (gio {shifted_hours}): range ratio vs Asia = {ratio:.3f}x")
    real_ratio = full["range_ratio"]
    beats_all_placebo = all(real_ratio > p for p in placebo_ratios)
    print(f"\n  Cua so THAT (My) ratio={real_ratio:.3f}x vs placebo ratios {[f'{p:.3f}' for p in placebo_ratios]}")
    print(f"  Cua so that THANG toan bo placebo: {beats_all_placebo}")

    section("A1-BTC — Sensitivity DST (khung My dich +1h thang 11-3: 14:30-21:00 UTC xap xi)")
    dst_hours = [14, 15, 16, 17, 18, 19, 20]
    winter_mask = h1_df["open_time_utc"].dt.month.isin([11, 12, 1, 2, 3])
    winter = h1_df[winter_mask]
    us_dst = winter[winter["hour"].isin(dst_hours)]
    asia_winter = winter[winter["hour"].isin(ASIA_HOURS)]
    dst_ratio = us_dst["range"].mean() / asia_winter["range"].mean()
    print(f"  Thang 11-3, khung DST {dst_hours}: ratio vs Asia = {dst_ratio:.3f}x "
          f"(so voi khung co dinh {full['range_ratio']:.3f}x tren toan mau)")
    print(f"  Ket luan co doi khi dung DST-adjusted window: "
          f"{'CO' if abs(dst_ratio - full['range_ratio']) > 0.1 else 'KHONG dang ke'}")

    return {"full": full, "half1": r1, "half2": r2, "placebo_ratios": placebo_ratios,
            "beats_all_placebo": beats_all_placebo, "same_direction_both_halves": same_direction,
            "dst_ratio": dst_ratio}


# ---------------------------------------------------------------------------------
# A3-BTC — dinh/day trong ngay tap trung khung My, 3 ranh gioi ngay
# ---------------------------------------------------------------------------------

def _a3_for_boundary(df, boundary_shift_hours, label):
    shifted = df.copy()
    shifted["shifted_time"] = shifted["open_time_utc"] - pd.Timedelta(hours=boundary_shift_hours)
    shifted["shifted_date"] = shifted["shifted_time"].dt.date

    daily_high_hour = shifted.loc[shifted.groupby("shifted_date")["high"].idxmax()][["shifted_date", "hour"]]
    daily_low_hour = shifted.loc[shifted.groupby("shifted_date")["low"].idxmin()][["shifted_date", "hour"]]
    n_days = len(daily_high_hour)

    us_set = set(US_HOURS)
    results = {}
    for lbl, dfh, col in [("DINH (high)", daily_high_hour, "hour"), ("DAY (low)", daily_low_hour, "hour")]:
        counts = dfh[col].value_counts().reindex(range(24), fill_value=0).sort_index()
        observed_us = counts[US_HOURS].sum()
        pct_observed = observed_us / n_days * 100
        expected_pct = len(US_HOURS) / 24 * 100
        expected_each = n_days / 24
        chi2, chi_p = stats.chisquare(counts.values, f_exp=[expected_each] * 24)
        binom_res = stats.binomtest(int(observed_us), n_days, p=len(US_HOURS) / 24, alternative="greater")
        print(f"  [{label}] {lbl}: quan sat khung My {observed_us}/{n_days} = {pct_observed:.2f}% "
              f"(ky vong {expected_pct:.2f}%) | chi2 p={chi_p:.3e} | binomial p={binom_res.pvalue:.3e}")
        results[lbl] = {"pct_observed": pct_observed, "expected_pct": expected_pct,
                        "chi_p": chi_p, "binom_p": binom_res.pvalue}
    return results


def a3(h1_df):
    section("A3-BTC — Dinh/day trong ngay tap trung khung My — 3 ranh gioi ngay (00:00 / +6h / +12h UTC)")
    all_boundaries = {}
    for shift, label in [(0, "Ranh gioi 00:00 UTC (chuan)"), (6, "Ranh gioi +6h (06:00 UTC)"),
                         (12, "Ranh gioi +12h (12:00 UTC)")]:
        print(f"\n-- {label} --")
        all_boundaries[shift] = _a3_for_boundary(h1_df, shift, label)

    pct_high_by_boundary = [all_boundaries[s]["DINH (high)"]["pct_observed"] for s in (0, 6, 12)]
    spread = max(pct_high_by_boundary) - min(pct_high_by_boundary)
    print(f"\n  % dinh roi vao khung My theo 3 ranh gioi: {[f'{p:.2f}%' for p in pct_high_by_boundary]}")
    print(f"  Do lech giua ranh gioi: {spread:.2f} diem % — "
          f"{'ARTIFACT CUA CACH DO (khong Confirm)' if spread > 5 else 'on dinh qua ranh gioi'}")
    return all_boundaries


# ---------------------------------------------------------------------------------
# A4-BTC — cuoi tuan: (a) range/volume trung binh, (b) tail risk — TACH RIENG
# ---------------------------------------------------------------------------------

def a4(d1_df, m15_df):
    section("A4-BTC(a) — Range/volume trung binh: cuoi tuan (Sat/Sun UTC) vs ngay thuong")
    weekend = d1_df[d1_df["weekday"].isin([5, 6])]
    weekday = d1_df[~d1_df["weekday"].isin([5, 6])]

    range_ratio = weekend["range"].mean() / weekday["range"].mean()
    t_r, p_r = stats.ttest_ind(weekend["range"], weekday["range"], equal_var=False)
    u_r, up_r = stats.mannwhitneyu(weekend["range"], weekday["range"], alternative="less")

    vol_ratio = weekend["volume"].mean() / weekday["volume"].mean()
    u_v, up_v = stats.mannwhitneyu(weekend["volume"], weekday["volume"], alternative="less")

    print(f"  n_weekend={len(weekend)}, n_weekday={len(weekday)}")
    print(f"  Range: weekend mean={weekend['range'].mean():.1f}  weekday mean={weekday['range'].mean():.1f}  "
          f"ratio={_fmt_effect(range_ratio)}  Welch p={p_r:.3e}  MWU(weekend<weekday) p={up_r:.3e}")
    print(f"  Volume: weekend mean={weekend['volume'].mean():.1f}  weekday mean={weekday['volume'].mean():.1f}  "
          f"ratio={_fmt_effect(vol_ratio)}  MWU(weekend<weekday) p={up_v:.3e}")

    half1, half2 = split_halves(d1_df, "open_time_utc")

    def _half_ratio(df):
        we = df[df["weekday"].isin([5, 6])]
        wd = df[~df["weekday"].isin([5, 6])]
        return we["range"].mean() / wd["range"].mean(), we["volume"].mean() / wd["volume"].mean()

    r1_range, r1_vol = _half_ratio(half1)
    r2_range, r2_vol = _half_ratio(half2)
    print(f"\n  Robustness 2-nua-mau — range ratio: nua1={r1_range:.3f}x, nua2={r2_range:.3f}x "
          f"(toan mau {range_ratio:.3f}x)")
    print(f"  Robustness 2-nua-mau — volume ratio: nua1={r1_vol:.3f}x, nua2={r2_vol:.3f}x "
          f"(toan mau {vol_ratio:.3f}x)")

    section("A4-BTC(b) — Tail risk: bar 15m range > P99 toan mau co roi vao cuoi tuan nhieu hon ty trong thoi gian khong")
    p99 = m15_df["range"].quantile(0.99)
    m15_df = m15_df.copy()
    m15_df["weekday"] = m15_df["open_time_utc"].dt.weekday
    tail_bars = m15_df[m15_df["range"] > p99]
    n_tail = len(tail_bars)
    n_tail_weekend = tail_bars["weekday"].isin([5, 6]).sum()
    weekend_time_share = (m15_df["weekday"].isin([5, 6]).sum()) / len(m15_df)

    binom_tail = stats.binomtest(int(n_tail_weekend), n_tail, p=weekend_time_share, alternative="two-sided")
    print(f"  P99 threshold (range, toan mau 15m) = {p99:.2f}")
    print(f"  So bar > P99: {n_tail}, trong do cuoi tuan: {n_tail_weekend} "
          f"({n_tail_weekend/n_tail*100:.2f}%, ky vong theo ty trong thoi gian = {weekend_time_share*100:.2f}%)")
    print(f"  Binomial test (ty le tail cuoi tuan == ty trong thoi gian?): p={binom_tail.pvalue:.3e}")
    direction = "CAO HON" if n_tail_weekend/n_tail > weekend_time_share else "THAP HON"
    print(f"  Tail risk cuoi tuan {direction} ky vong theo ty trong thoi gian")

    return {"range_ratio": range_ratio, "vol_ratio": vol_ratio, "range_p": up_r, "vol_p": up_v,
            "tail_weekend_pct": n_tail_weekend/n_tail*100, "tail_expected_pct": weekend_time_share*100,
            "tail_binom_p": binom_tail.pvalue}


# ---------------------------------------------------------------------------------
# A5-BTC — quanh moc funding settlement (00/08/16 UTC) vs baseline vs placebo
# ---------------------------------------------------------------------------------

def _settlement_window_stats(m15_df, settlement_hours, label):
    """2 bar 15m ngay truoc/sau moi moc: bar KET THUC dung tai moc (hour==H-1, minute==45,
    tuc bar [H-0:15, H)) va bar BAT DAU dung tai moc (hour==H, minute==0, bar [H, H+0:15)).

    SUA LOI TU BAN DAU (phat hien khi chay lan dau, ratio=1.000x moi lan — bug logic, khong
    phai ket qua that): ban dau baseline_mask duoc gan y het event_mask (cung dieu kien loc)
    -> event va "baseline" la CUNG 1 tap du lieu -> so sanh voi chinh no luon ra ratio=1.000x,
    p=0.5 vo nghia. Da sua: baseline = cac bar KHAC trong CUNG khung 2 gio quanh moc (hour
    H-1 va H) nhung KHONG ke sat ranh gioi — tuc 6 bar con lai cua 2 gio do (hour H-1 phut
    {0,15,30}, hour H phut {15,30,45}). Day la baseline "cung khung gio, khac vi tri trong
    gio" — kiem soat dung cho bien dong/volume nen theo gio-trong-ngay, co lap rieng phan
    tang dot bien NGAY TAI thoi diem chuyen ky (neu co), thay vi tu so voi chinh no."""
    df = m15_df
    hour = df["open_time_utc"].dt.hour
    minute = df["open_time_utc"].dt.minute

    event_mask = pd.Series(False, index=df.index)
    baseline_mask = pd.Series(False, index=df.index)
    for h in settlement_hours:
        h_before = (h - 1) % 24
        is_before_bar = (hour == h_before) & (minute == 45)
        is_after_bar = (hour == h) & (minute == 0)
        event_mask |= is_before_bar | is_after_bar
        # baseline: 6 bar con lai cua CUNG 2 gio (H-1 va H), KHONG sat ranh gioi
        same_window_other_slots = (
            ((hour == h_before) & (minute.isin([0, 15, 30]))) |
            ((hour == h) & (minute.isin([15, 30, 45])))
        )
        baseline_mask |= same_window_other_slots

    event = df[event_mask]
    baseline_all_same_slot = df[baseline_mask]

    range_ratio = event["range"].mean() / baseline_all_same_slot["range"].mean()
    vol_ratio = event["volume"].mean() / baseline_all_same_slot["volume"].mean()
    u_r, up_r = stats.mannwhitneyu(event["range"], baseline_all_same_slot["range"], alternative="greater")
    u_v, up_v = stats.mannwhitneyu(event["volume"], baseline_all_same_slot["volume"], alternative="greater")

    print(f"  [{label}] moc {settlement_hours}: n_event={len(event)}, n_baseline_cung_vi_tri={len(baseline_all_same_slot)}")
    print(f"    Range:  event mean={event['range'].mean():.2f}  baseline mean={baseline_all_same_slot['range'].mean():.2f}  "
          f"ratio={_fmt_effect(range_ratio)}  MWU p={up_r:.3e}")
    print(f"    Volume: event mean={event['volume'].mean():.1f}  baseline mean={baseline_all_same_slot['volume'].mean():.1f}  "
          f"ratio={_fmt_effect(vol_ratio)}  MWU p={up_v:.3e}")
    return {"range_ratio": range_ratio, "vol_ratio": vol_ratio, "range_p": up_r, "vol_p": up_v}


def a5(m15_df, funding_df):
    section("A5-BTC — Xac nhan moc settlement that tu data/btc_funding_binance.csv")
    fh = pd.to_datetime(funding_df["calc_time_utc"], utc=True).dt.hour
    observed_hours = sorted(fh.unique().tolist())
    print(f"  Cac gio settlement quan sat duoc trong funding data: {observed_hours} "
          f"(ky vong {SETTLEMENT_HOURS})")
    assert observed_hours == SETTLEMENT_HOURS, (
        f"DUNG LAI: moc settlement thuc te {observed_hours} khong khop ky vong {SETTLEMENT_HOURS}")
    print("  Khop dung ky vong — tiep tuc test voi moc that 00:00/08:00/16:00 UTC.")

    section("A5-BTC — Range/volume quanh moc settlement THAT (00/08/16 UTC) vs baseline cung vi-tri-gio-ngay-khac")
    real = _settlement_window_stats(m15_df, SETTLEMENT_HOURS, "MOC THAT")

    section("A5-BTC — Placebo cung domain (moc gia 04/12/20 UTC, deu cach nhau 8h nhung KHONG phai settlement)")
    placebo = _settlement_window_stats(m15_df, PLACEBO_SETTLEMENT_HOURS, "PLACEBO")

    print(f"\n  So sanh: moc that range ratio={real['range_ratio']:.3f}x vs placebo ratio={placebo['range_ratio']:.3f}x")
    real_beats_placebo = real["range_ratio"] > placebo["range_ratio"]
    print(f"  Moc that THANG placebo (range): {real_beats_placebo}")

    half1 = m15_df[m15_df["open_time_utc"] <= HALF1_END]
    half2 = m15_df[m15_df["open_time_utc"] >= HALF2_START]
    print("\n-- Robustness 2-nua-mau --")
    r1 = _settlement_window_stats(half1, SETTLEMENT_HOURS, "MOC THAT nua 1 (2020-01->2022-12)")
    r2 = _settlement_window_stats(half2, SETTLEMENT_HOURS, "MOC THAT nua 2 (2023-01->2026-07)")

    return {"real": real, "placebo": placebo, "real_beats_placebo": real_beats_placebo,
            "half1": r1, "half2": r2}


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"

    if which in ("a1a2", "all"):
        h1_df = load_1h()
        a1_a2(h1_df)

    if which in ("a3", "all"):
        h1_df = load_1h() if which == "a3" else h1_df
        a3(h1_df)

    if which in ("a4", "all"):
        d1_df = load_1d()
        m15_df = load_15m()
        a4(d1_df, m15_df)

    if which in ("a5", "all"):
        m15_df = load_15m() if which == "a5" else m15_df
        funding_df = pd.read_csv(DATA_DIR / "btc_funding_binance.csv")
        a5(m15_df, funding_df)

    section("Pham vi du lieu")
    ref_df = load_1h()
    print(f"btc_1h.csv: {ref_df['open_time_utc'].min()} -> {ref_df['open_time_utc'].max()} ({len(ref_df)} bar)")


if __name__ == "__main__":
    main()
