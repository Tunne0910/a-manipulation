"""analysis/test_btc_group_b.py — them 2026-07-12 (prompt_claude_code_btc_group_b_2026-07-12.md).

Nhom B-BTC — cau truc swing/fractal M15 (btc_hypotheses_to_test.md muc "Nhom B-BTC").
Thu tu BAT BUOC theo dac ta: B1 (feasibility gate) -> B3 (calibration re) -> B2 (hypothesis
that, ton nhat). Nguyen tac so 0 (market_analysis_method_btc.md): KHONG ke thua Confirmed/
Rejected tu XAUUSD (E1/G1 da Reject loi liquidity-sweep tren XAUUSD, nhung do la ket qua
RIENG cho domain do — B2 phai tu dung tren bang chung cua chinh no).

Tai su dung NGUYEN VAN (khong dinh nghia lai logic fractal):
  - swing_utils.find_fractals / broken_at — dinh nghia swing/broken goc.
  - test_bingx_cost_feasibility.precompute_break_idx / nearest_unbroken — logic "swing gan
    nhat CHUA bi pha tinh den bar t", mirror dung cach B1 duoc yeu cau lam (mirror chinh
    script nay, chi doi du lieu XAUUSD -> BTC).
  - btc_cost_gate.required_gross_R — cong thuc gate da co san cho BTC-USDT/BingX.
  - combo_common.rigor / permutation_diff — in thong ke + permutation p-value dung style
    da dung khap du an.

Du lieu: data/btc_15m.csv (B1, B2), + data/btc_1h.csv / data/btc_1d.csv (B3). Da audit
sach (Nhom 0-BTC PASS, xem btc_hypotheses_to_test.md).

Chay tung phan: python test_btc_group_b.py b1 | b3 | b2 | all
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from swing_utils import find_fractals, broken_at
from btc_cost_gate import required_gross_R
from combo_common import rigor, permutation_diff
from test_bingx_cost_feasibility import precompute_break_idx, nearest_unbroken, BACKWARD_SCAN_CAP

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

HALF1_END = pd.Timestamp("2022-12-31 23:59:59", tz="UTC")
HALF2_START = pd.Timestamp("2023-01-01 00:00:00", tz="UTC")
SUBSET_2023_START = pd.Timestamp("2023-01-01 00:00:00", tz="UTC")


def section(title):
    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)


def load_csv(name):
    df = pd.read_csv(os.path.join(DATA_DIR, name))
    df["open_time_utc"] = pd.to_datetime(df["open_time_utc"], utc=True)
    return df


# =====================================================================================
# B1 — Ban do SL cau truc M15 + feasibility $200 (mirror test_bingx_cost_feasibility.py)
# =====================================================================================

SAMPLE_EVERY_B1 = 20  # y het XAUUSD (test_bingx_cost_feasibility.SAMPLE_EVERY) — cung mat
                        # do lay mau tren cung do lon du lieu (btc_15m.csv co so bar tuong
                        # duong xauusd_m15.csv), giu duoc kha nang doi chieu 2 asset

TARGET_RISKS = [2, 4, 6, 15]
MUC_LABEL = {2: "Muc 1 - Tham do ($2)", 4: "Muc 2 - Da khung ($4)",
             6: "Muc 3 - Full confluence ($6)", 15: "Ngan sach thu nghiem ($15)"}

BINGX_BTC_MIN_QTY = 0.0001   # BTC-USDT precision 4 (buoc toi thieu 0,0001 BTC)
ACCOUNT_EQUITY = 200
ASSUMED_LEVERAGE = 20  # "vua phai 10-20x" — bingx_execution_research.md dong 46; CHON 20x
                        # (canh tren khoang khuyen nghi) de bao thu hon ve margin required
HOLD_DAYS_B1 = [1, 3, 10]


def load_15m():
    return load_csv("btc_15m.csv")


def b1_build_samples(df):
    h = df["high"].astype(float).values
    l = df["low"].astype(float).values
    c = df["close"].astype(float).values
    n = len(df)

    is_sh, is_sl = find_fractals(h, l)
    break_idx_h = precompute_break_idx(is_sh, h, c, "high")
    break_idx_l = precompute_break_idx(is_sl, l, c, "low")

    sample_t = np.arange(2, n, SAMPLE_EVERY_B1)
    rows = []
    n_no_swing = 0
    for t in sample_t:
        i_high = nearest_unbroken(t, is_sh, break_idx_h, cap=BACKWARD_SCAN_CAP)
        i_low = nearest_unbroken(t, is_sl, break_idx_l, cap=BACKWARD_SCAN_CAP)
        if i_high is None or i_low is None:
            n_no_swing += 1
            continue
        price_now = c[t]
        sl_short = abs(price_now - h[i_high])
        sl_long = abs(price_now - l[i_low])
        if sl_short <= 0 or sl_long <= 0:
            n_no_swing += 1
            continue
        rows.append({"t": t, "side": "SHORT", "sl_distance": sl_short, "price": price_now,
                     "sl_pct": sl_short / price_now})
        rows.append({"t": t, "side": "LONG", "sl_distance": sl_long, "price": price_now,
                     "sl_pct": sl_long / price_now})

    print(f"So bar M15 BTC: {n}")
    print(f"Sample rate: 1/{SAMPLE_EVERY_B1} bar -> {len(sample_t)} bar ung vien")
    print(f"So bar bi bo qua (khong tim du 2 swing trong cap {BACKWARD_SCAN_CAP} bar nguoc, "
          f"hoac SL_distance=0): {n_no_swing}")
    samples = pd.DataFrame(rows)
    print(f"So mau cuoi cung (SHORT+LONG): {len(samples)}")
    return samples


def b1_sizing(sl_distance, price, target_risk, leverage=ASSUMED_LEVERAGE):
    """qty theo buoc toi thieu BingX BTC-USDT (0,0001 BTC), risk thuc te sau lam tron
    xuong, notional va margin can (leverage gia dinh). Tra ve dict mang numpy."""
    qty_needed = target_risk / sl_distance
    qty_actual = np.floor(qty_needed / BINGX_BTC_MIN_QTY) * BINGX_BTC_MIN_QTY
    feasible_qty = qty_actual >= BINGX_BTC_MIN_QTY
    risk_actual = qty_actual * sl_distance
    notional = qty_actual * price
    margin = notional / leverage
    feasible_margin = margin <= ACCOUNT_EQUITY
    feasible = feasible_qty & feasible_margin
    return {"qty_actual": qty_actual, "feasible_qty": feasible_qty, "risk_actual": risk_actual,
            "notional": notional, "margin": margin, "feasible_margin": feasible_margin,
            "feasible": feasible}


def b1_verify_worked_example():
    """Vi du tay bat buoc khop (prompt trien khai) truoc khi chay dien rong."""
    print("Verify vi du tay: gia=64000, SL cau truc=320 (0,5%)")
    b = required_gross_R(64000, 320, 3, funding_mode="conservative")
    print(f"  required_gross_R hold=3 ngay conservative = {b['required_gross_R']:.4f} "
          f"(ky vong 1.63)")
    assert abs(b["required_gross_R"] - 1.63) < 1e-9, "LOI: khong khop 1.63R ky vong"

    r = b1_sizing(np.array([320.0]), np.array([64000.0]), 4)
    qty, notional, margin = r["qty_actual"][0], r["notional"][0], r["margin"][0]
    print(f"  risk $4, SL=320 -> qty={qty:.4f} BTC (ky vong 0.0125), notional=${notional:.2f} "
          f"(ky vong 800), margin@20x=${margin:.2f} (ky vong 40)")
    assert abs(qty - 0.0125) < 1e-9
    assert abs(notional - 800) < 1e-6
    assert abs(margin - 40) < 1e-6
    print("  KHOP dung vi du tay.\n")


def b1():
    section("B1-BTC — Ban do SL cau truc M15 + feasibility $200")
    b1_verify_worked_example()

    df = load_15m()
    samples = b1_build_samples(df)
    sl = samples["sl_distance"].values
    sl_pct = samples["sl_pct"].values
    price = samples["price"].values

    section("Bang B1.1 — Phan phoi SL cau truc (khoang cach toi swing gan nhat)")
    for label, arr in [("$ SL_distance", sl), ("% SL_distance (cua gia)", sl_pct * 100)]:
        print(f"{label}: median={np.median(arr):.4f}  P25={np.percentile(arr,25):.4f}  "
              f"P75={np.percentile(arr,75):.4f}  P05={np.percentile(arr,5):.4f}  "
              f"P95={np.percentile(arr,95):.4f}")

    section("Bang B1.2 — % feasible theo tung Muc risk (granularity + margin @ "
            f"leverage={ASSUMED_LEVERAGE}x, von=${ACCOUNT_EQUITY})")
    for tr in TARGET_RISKS:
        r = b1_sizing(sl, price, tr)
        pct_qty = r["feasible_qty"].mean() * 100
        pct_margin_given_qty = r["feasible_margin"][r["feasible_qty"]].mean() * 100 if r["feasible_qty"].any() else float("nan")
        pct_overall = r["feasible"].mean() * 100
        med_notional = np.median(r["notional"][r["feasible"]]) if r["feasible"].any() else float("nan")
        med_margin = np.median(r["margin"][r["feasible"]]) if r["feasible"].any() else float("nan")
        print(f"{MUC_LABEL[tr]:38s} | granularity-feasible: {pct_qty:5.1f}%  | "
              f"trong do margin<=200$: {pct_margin_given_qty:5.1f}%  | "
              f"feasible tong: {pct_overall:5.1f}%  | median notional=${med_notional:.2f}  "
              f"median margin=${med_margin:.2f}")

    section("Bang B1.3 — Phan phoi required_gross_R (conservative funding) theo Muc x hold_days")
    for tr in TARGET_RISKS:
        r = b1_sizing(sl, price, tr)
        mask = r["feasible"]
        if not mask.any():
            print(f"{MUC_LABEL[tr]}: khong co mau feasible, bo qua")
            continue
        sl_f = r["risk_actual"][mask] / (r["qty_actual"][mask])  # = sl_distance goc (khong doi)
        price_f = price[mask]
        sl_dist_f = sl[mask]
        for days in HOLD_DAYS_B1:
            reqs = np.array([required_gross_R(p, s, days, funding_mode="conservative")["required_gross_R"]
                              for p, s in zip(price_f, sl_dist_f)])
            print(f"{MUC_LABEL[tr]:38s} | hold={days:2d} ngay | median={np.median(reqs):.3f}R  "
                  f"P75={np.percentile(reqs,75):.3f}R  P95={np.percentile(reqs,95):.3f}R")

    section("Bang B1.4 — Nhip swing (khoang cach swing-to-swing cung loai)")
    h = df["high"].astype(float).values
    l = df["low"].astype(float).values
    is_sh, is_sl = find_fractals(h, l)
    for label, is_swing, price_arr in [("Swing HIGH", is_sh, h), ("Swing LOW", is_sl, l)]:
        idx = np.where(is_swing)[0]
        bar_gaps = np.diff(idx)
        price_vals = price_arr[idx]
        pct_changes = np.abs(np.diff(price_vals)) / price_vals[:-1]
        dollar_changes = np.abs(np.diff(price_vals))
        print(f"{label} (n={len(idx)}):")
        print(f"  bar-gap: median={np.median(bar_gaps):.1f}  P25={np.percentile(bar_gaps,25):.1f}  "
              f"P75={np.percentile(bar_gaps,75):.1f}")
        print(f"  $ thay doi: median={np.median(dollar_changes):.2f}  P25={np.percentile(dollar_changes,25):.2f}  "
              f"P75={np.percentile(dollar_changes,75):.2f}")
        print(f"  % thay doi: median={np.median(pct_changes)*100:.3f}%  P25={np.percentile(pct_changes,25)*100:.3f}%  "
              f"P75={np.percentile(pct_changes,75)*100:.3f}%")

    return {"median_sl_pct": float(np.median(sl_pct))}


# =====================================================================================
# B3 — Hang so volatility tercile BTC (calibration, mirror context_snapshot.py + X1)
# =====================================================================================

ATR_PERIOD = 14
REGIME_ROLLING = 200
CONSTANTS_CALCULATED_ON = "2026-07-12"


def compute_atr(high, low, close, period=ATR_PERIOD):
    """Y HET context_snapshot.compute_atr()/combo_common.atr14() — rolling MEAN cua True
    Range (KHONG phai Wilder smoothing thuc su du ten goi la 'ATR(14)' xuyen suot du an,
    day la quy uoc san co, khong tu doi bien the khac theo yeu cau prompt)."""
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def regime_ratio_series(df):
    h = df["high"].astype(float).values
    l = df["low"].astype(float).values
    c = df["close"].astype(float).values
    atr = compute_atr(h, l, c)
    roll_median = pd.Series(atr).rolling(REGIME_ROLLING).median().shift(1).values
    ratio = atr / roll_median
    return ratio


def tercile_bounds(ratio, mask=None):
    valid = ~np.isnan(ratio)
    if mask is not None:
        valid = valid & mask
    q33, q66 = np.nanquantile(ratio[valid], [1 / 3, 2 / 3])
    return q33, q66, int(valid.sum())


def b3_one_timeframe(name, filename):
    df = load_csv(filename)
    ratio = regime_ratio_series(df)

    q33_full, q66_full, n_full = tercile_bounds(ratio)
    subset_mask = (df["open_time_utc"] >= SUBSET_2023_START).values
    q33_sub, q66_sub, n_sub = tercile_bounds(ratio, mask=subset_mask)

    print(f"\n--- {name} ---")
    print(f"  Toan mau (n={n_full}, tu {df['open_time_utc'].iloc[0]} den {df['open_time_utc'].iloc[-1]}): "
          f"q33={q33_full:.4f}  q66={q66_full:.4f}")
    print(f"  Subset >= {SUBSET_2023_START.date()} (n={n_sub}): q33={q33_sub:.4f}  q66={q66_sub:.4f}")
    return {"ratio": ratio, "q33_full": q33_full, "q66_full": q66_full}


def b3():
    section("B3-BTC — Hang so volatility tercile (calibration)")
    print(f"constants_calculated_on = {CONSTANTS_CALCULATED_ON}")
    print("DISCLAIMER threshold-expiry: nguong tercile la PHAN VI cua ty le ATR14/median200 "
          "tren MAU LICH SU tinh den ngay tren — SE LOI THOI khi che do bien dong thi truong "
          "dich chuyen (bai hoc filter drift, xem rule_corrections.md). Truoc khi dua vao "
          "context snapshot song, phai kiem tra lai tinh on dinh qua thoi gian, khong dung "
          "vinh vien nhu hang so co dinh.")

    results = {}
    results["15m"] = b3_one_timeframe("M15", "btc_15m.csv")
    results["1h"] = b3_one_timeframe("H1", "btc_1h.csv")
    results["1d"] = b3_one_timeframe("D1", "btc_1d.csv")
    return results


# =====================================================================================
# B2 — Hanh vi sau pha vo swing (hypothesis, placebo bat buoc)
# =====================================================================================

FORWARD_KS = [4, 16, 96]  # 1h / 4h / 1 ngay tren M15
K_LABEL = {4: "1h", 16: "4h", 96: "1d"}

SAMPLE_EVERY_B2 = 5  # stride tren DANH SACH SU KIEN da sap xep theo break_bar (khong phai
                      # tren bar) — giu runtime hop ly voi so luong swing/break lon tren
                      # 227.808 bar M15; cong bo ro de khong che giau

PLACEBO_SEED = 42
PLACEBO_MAX_TRIES = 200
PLACEBO_PERSIST_LOOKBACK_CAP = 500  # gioi han so bar kiem tra "muc gia chua bi pha" nguoc
                                      # ve truoc j (thay vi toan bo 'age' co the rat lon) —
                                      # simplification co chu dich, cong bo ro de bao ton
                                      # compute cost trong tam kha thi

OUTLIER_TRIM_PCTS = [0.01, 0.05]
YEARS_RANGE = range(2020, 2027)


def b2_build_events(df):
    h = df["high"].astype(float).values
    l = df["low"].astype(float).values
    c = df["close"].astype(float).values
    n = len(c)

    is_sh, is_sl = find_fractals(h, l)
    break_idx_h = precompute_break_idx(is_sh, h, c, "high")
    break_idx_l = precompute_break_idx(is_sl, l, c, "low")

    events = []  # (swing_bar, break_bar, direction, swing_price)
    for i in np.where(is_sh)[0]:
        bi = break_idx_h[i]
        if bi < n:
            events.append((i, int(bi), "up", h[i]))
    for i in np.where(is_sl)[0]:
        bi = break_idx_l[i]
        if bi < n:
            events.append((i, int(bi), "down", l[i]))

    events.sort(key=lambda e: e[1])
    return events


def compute_tercile_labels(ratio, q33, q66):
    labels = np.full(len(ratio), -1, dtype=np.int8)
    valid = ~np.isnan(ratio)
    labels[valid & (ratio <= q33)] = 0
    labels[valid & (ratio > q33) & (ratio <= q66)] = 1
    labels[valid & (ratio > q66)] = 2
    return labels


def find_placebo_bar(rng, j_candidates_by_tercile, tercile_e, age, dist_pct, direction,
                      close, high, low, n, max_k):
    pool = j_candidates_by_tercile.get(tercile_e)
    if pool is None or len(pool) == 0:
        return None
    for _ in range(PLACEBO_MAX_TRIES):
        j = pool[rng.integers(0, len(pool))]
        if j - 1 < 0 or j + max_k >= n:
            continue
        level = close[j - 1] * (1 + dist_pct) if direction == "up" else close[j - 1] * (1 - dist_pct)
        lookback = min(age, PLACEBO_PERSIST_LOOKBACK_CAP)
        start = max(0, j - lookback)
        if start >= j:
            continue
        if direction == "up":
            already_broken = (high[start:j] > level).any()
        else:
            already_broken = (low[start:j] < level).any()
        if already_broken:
            continue
        return int(j)
    return None


def forward_excursions(entry_bar, close, high, low, max_k, n):
    """raw_return_k, raw_up_excursion_k, raw_down_excursion_k cho tung k trong FORWARD_KS."""
    entry_price = close[entry_bar]
    hi_slice = high[entry_bar + 1: entry_bar + 1 + max_k]
    lo_slice = low[entry_bar + 1: entry_bar + 1 + max_k]
    cummax = np.maximum.accumulate(hi_slice)
    cummin = np.minimum.accumulate(lo_slice)
    out = {}
    for k in FORWARD_KS:
        if k > len(hi_slice):
            out[k] = None
            continue
        close_k = close[entry_bar + k]
        raw_return = (close_k - entry_price) / entry_price
        raw_up = (cummax[k - 1] - entry_price) / entry_price
        raw_down = (entry_price - cummin[k - 1]) / entry_price
        out[k] = (raw_return, raw_up, raw_down)
    return out


def b2_guard_z7(label, values_by_year, real_arr, real_years):
    print(f"    [Guard Z7 - {label}]")
    signs = []
    for y in YEARS_RANGE:
        m = real_years == y
        if m.sum() < 5:
            continue
        yr_mean = real_arr[m].mean()
        signs.append(np.sign(yr_mean))
        print(f"      nam {y}: n={m.sum():5d}  mean={yr_mean:+.5f}")
    if signs:
        same_sign_pct = (np.array(signs) == np.sign(real_arr.mean())).mean() * 100
        print(f"      -> {same_sign_pct:.0f}% so nam cung dau voi mean gop")

    for pct in OUTLIER_TRIM_PCTS:
        n = len(real_arr)
        n_out = max(1, int(n * pct))
        order = np.argsort(real_arr)
        keep = order[n_out:n - n_out] if n - 2 * n_out > 0 else order
        trimmed_mean = real_arr[keep].mean()
        print(f"      trim top/bottom {pct*100:.0f}%: mean={trimmed_mean:+.5f}  "
              f"(dau {'GIU NGUYEN' if np.sign(trimmed_mean)==np.sign(real_arr.mean()) else 'LAT DAU'})")

    half1_mask = real_years <= 2022
    half2_mask = real_years >= 2023
    if half1_mask.sum() >= 5 and half2_mask.sum() >= 5:
        m1, m2 = real_arr[half1_mask].mean(), real_arr[half2_mask].mean()
        print(f"      2 nua mau: 2020-2022 mean={m1:+.5f} (n={half1_mask.sum()})  |  "
              f"2023-2026 mean={m2:+.5f} (n={half2_mask.sum()})  "
              f"(dau {'GIONG' if np.sign(m1)==np.sign(m2) else 'KHAC'} nhau)")


def b2(b1_median_sl_pct=None, b1_reqs_by_hold=None):
    section("B2-BTC — Hanh vi sau pha vo swing M15 (hypothesis, placebo bat buoc)")

    df = load_15m()
    h = df["high"].astype(float).values
    l = df["low"].astype(float).values
    c = df["close"].astype(float).values
    n = len(c)
    max_k = max(FORWARD_KS)
    years = df["open_time_utc"].dt.year.values

    if b1_median_sl_pct is None:
        print("(b1_median_sl_pct khong duoc truyen vao — tinh nhanh lai de doi chieu chi phi)")
        b1_median_sl_pct = b1_build_samples(df)["sl_pct"].median()

    ratio = regime_ratio_series(df)
    q33, q66, n_valid_tercile = tercile_bounds(ratio)
    tercile_labels = compute_tercile_labels(ratio, q33, q66)
    print(f"Tercile (M15, tinh rieng cho B2, q33={q33:.4f} q66={q66:.4f}, n_valid={n_valid_tercile})")
    tercile_to_bars = {t: np.where(tercile_labels == t)[0] for t in (0, 1, 2)}

    events = b2_build_events(df)
    events_sampled = events[::SAMPLE_EVERY_B2]
    print(f"Tong so su kien pha vo (ca 2 huong): {len(events)}")
    print(f"Sample: 1/{SAMPLE_EVERY_B2} su kien theo thu tu break_bar -> {len(events_sampled)} "
          "su kien dua vao phan tich (cong bo ro de khong che giau — n con lai van du lon "
          "cho thong ke on dinh)")

    rng = np.random.default_rng(PLACEBO_SEED)

    real_rows = []
    placebo_rows = []
    n_no_placebo = 0
    n_no_forward = 0

    for swing_bar, break_bar, direction, swing_price in events_sampled:
        if break_bar + max_k >= n:
            n_no_forward += 1
            continue
        age = break_bar - swing_bar
        price_before = c[break_bar - 1] if break_bar > 0 else c[break_bar]
        dist_pct = abs(swing_price - price_before) / price_before
        tercile_e = int(tercile_labels[break_bar]) if break_bar < len(tercile_labels) else -1
        if tercile_e == -1:
            n_no_placebo += 1
            continue

        real_exc = forward_excursions(break_bar, c, h, l, max_k, n)
        real_rows.append({"break_bar": break_bar, "direction": direction, "year": years[break_bar],
                           **{f"k{k}": real_exc[k] for k in FORWARD_KS}})

        placebo_bar = find_placebo_bar(rng, tercile_to_bars, tercile_e, age, dist_pct, direction,
                                        c, h, l, n, max_k)
        if placebo_bar is None:
            n_no_placebo += 1
            continue
        placebo_exc = forward_excursions(placebo_bar, c, h, l, max_k, n)
        placebo_rows.append({"break_bar": placebo_bar, "direction": direction, "year": years[placebo_bar],
                              **{f"k{k}": placebo_exc[k] for k in FORWARD_KS}})

    print(f"So su kien dung duoc (co du forward window + tercile hop le): {len(real_rows)}")
    print(f"So su kien bo qua vi thieu forward window: {n_no_forward}")
    print(f"So su kien khong tim duoc placebo hop le (trong {PLACEBO_MAX_TRIES} lan thu): "
          f"{len(real_rows) - len(placebo_rows)}")

    section("Bang B2.1 — Continuation vs Reversal, real vs placebo, theo huong x k")
    for direction, dir_label in [("up", "PHA DINH (breakout len)"), ("down", "PHA DAY (breakout xuong)")]:
        print(f"\n=== {dir_label} ===")
        real_dir = [r for r in real_rows if r["direction"] == direction]
        placebo_dir = [r for r in placebo_rows if r["direction"] == direction]
        for k in FORWARD_KS:
            real_vals = [r[f"k{k}"] for r in real_dir if r[f"k{k}"] is not None]
            placebo_vals = [r[f"k{k}"] for r in placebo_dir if r[f"k{k}"] is not None]
            if len(real_vals) < 10:
                print(f"  k={k} ({K_LABEL[k]}): n qua it ({len(real_vals)}), bo qua")
                continue
            raw_return = np.array([v[0] for v in real_vals])
            raw_up = np.array([v[1] for v in real_vals])
            raw_down = np.array([v[2] for v in real_vals])
            sign = 1.0 if direction == "up" else -1.0

            cont_return = sign * raw_return
            cont_mfe = raw_up if direction == "up" else raw_down
            cont_mae = raw_down if direction == "up" else raw_up
            rev_return = -cont_return
            rev_mfe = cont_mae
            rev_mae = cont_mfe

            p_return = np.array([v[0] for v in placebo_vals])
            p_cont_return = sign * p_return

            print(f"  k={k} ({K_LABEL[k]}), n_real={len(real_vals)}  n_placebo={len(placebo_vals)}")
            print(f"    CONTINUATION: real mean_return={cont_return.mean():+.5f}  "
                  f"mean_MFE={cont_mfe.mean():.5f}  mean_MAE={cont_mae.mean():.5f}  "
                  f"|  placebo mean_return={p_cont_return.mean():+.5f}")
            pd_res = permutation_diff(f"{dir_label} k={k} continuation vs placebo",
                                       cont_return, p_cont_return)
            print(f"    REVERSAL (= -continuation, cung du lieu, doi dau): "
                  f"real mean_return={rev_return.mean():+.5f}  mean_MFE={rev_mfe.mean():.5f}  "
                  f"mean_MAE={rev_mae.mean():.5f}  |  placebo mean_return={-p_cont_return.mean():+.5f}")

            years_real = np.array([r["year"] for r in real_dir if r[f"k{k}"] is not None])
            b2_guard_z7(f"{dir_label} k={k} continuation", None, cont_return, years_real)

            median_sl_pct = b1_median_sl_pct
            r_effect = cont_return.mean() / median_sl_pct if median_sl_pct else float("nan")
            print(f"    Doi chieu chi phi: effect (continuation) quy ra R (median SL%% B1="
                  f"{median_sl_pct*100:.3f}%%) = {r_effect:+.4f}R — so voi required_gross_R "
                  f"B1 (~1.4-2R o hold 1-10 ngay, xem Bang B1.3): "
                  f"{'CO THE VUOT chi phi' if abs(r_effect) >= 1.3 else 'NHO HON chi phi, VO DUNG thuc thi neu dung tach rieng'}")

    return {"n_events_total": len(events), "n_events_used": len(real_rows)}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "b1":
        b1()
    elif mode == "b3":
        b3()
    elif mode == "b2":
        b2()
    elif mode == "all":
        b1_res = b1()
        b3()
        b2(b1_median_sl_pct=b1_res.get("median_sl_pct"))
    else:
        print(f"Mode khong hop le: {mode!r}. Dung: b1 | b3 | b2 | all")
        sys.exit(1)


if __name__ == "__main__":
    main()
