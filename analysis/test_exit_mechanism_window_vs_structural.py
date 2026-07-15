"""Backtest nhanh EXIT-THEO-CO-CHE-KICH-HOAT (trading_method_first_principles.md
muc 7.3 / phase3_position_management_debias.md, them 2026-07-10).

Cau hoi cu the: tren CHINH tap lenh da co huong that duy nhat cua du an
(muc 3b - "hap thu" LOW body_ratio sau volume spike -> fade huong nen spike,
xem test_effort_vs_result_informed_liquidity.py), so sanh 2 cach thoat:

  A) Thoat theo THOI GIAN co dinh (dung cua so da do cua chinh co che E3: 1-3 ky)
  B) Giu toi INVALIDATION CAU TRUC (gia dong cua vuot qua diem cuc tri cua chinh
     nen spike da tao ra tin hieu - muc gia se "lat nguoc" gia thuyet fade),
     gioi han toi da MAX_HOLD ky de tranh giu vo thoi han.

Du lieu: data/xauusd_m15.csv (giong het test_effort_vs_result_informed_liquidity.py
de dung chinh xac 1 tap entry, chi khac exit rule).
"""
import numpy as np
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MAX_HOLD = 12  # 12 nen M15 = 3 gio, tran an toan cho cach B


def load_m15():
    m15 = pd.read_csv(PROJECT_ROOT / "data" / "xauusd_m15.csv", parse_dates=["time"])
    m15["time"] = pd.to_datetime(m15["time"], utc=True)
    return m15.reset_index(drop=True)


def build_low_body_ratio_signals(m15):
    o, h, l, c, v = (m15[col].values for col in ["open", "high", "low", "close", "tick_volume"])
    n = len(m15)
    mean_vol, std_vol = v.mean(), v.std(ddof=1)
    spike_threshold = mean_vol + 2 * std_vol
    rng_bar = h - l
    body = np.abs(c - o)
    body_ratio = np.where(rng_bar > 0, body / rng_bar, np.nan)
    bar_dir = np.sign(c - o)

    candidates = []
    for i in range(n - MAX_HOLD - 1):
        if v[i] <= spike_threshold:
            continue
        if bar_dir[i] == 0 or np.isnan(body_ratio[i]):
            continue
        candidates.append(i)

    body_ratios_all = pd.Series([body_ratio[i] for i in candidates])
    tercile_low = body_ratios_all.quantile(1 / 3)

    signals = []
    for i in candidates:
        if body_ratio[i] >= tercile_low:
            continue  # chi lay LOW body_ratio (hap thu) - tin hieu 1 chieu da Confirmed
        direction = -bar_dir[i]  # fade huong nen spike
        entry_price = c[i]
        if direction == -1:
            invalidation_level = h[i]  # short: gia dong cua VUOT high nen spike = sai gia thuyet
        else:
            invalidation_level = l[i]  # long: gia dong cua VUOT (duoi) low nen spike = sai gia thuyet
        signals.append({
            "i": i, "time": m15["time"].iloc[i], "direction": direction,
            "entry_price": entry_price, "invalidation_level": invalidation_level,
            "bar_dir": bar_dir[i], "body_ratio": body_ratio[i],
        })
    return pd.DataFrame(signals), c, tercile_low, spike_threshold


def outcome_time_exit(sig, c, k):
    return sig["direction"] * (c[sig["i"] + k] - sig["entry_price"])


def outcome_structural_exit(sig, c):
    i = sig["i"]
    direction = sig["direction"]
    entry_price = sig["entry_price"]
    inv_level = sig["invalidation_level"]
    for j in range(i + 1, i + 1 + MAX_HOLD):
        price_j = c[j]
        breached = (price_j > inv_level) if direction == -1 else (price_j < inv_level)
        if breached:
            return direction * (price_j - entry_price), j - i, "invalidation"
    j_cap = i + MAX_HOLD
    return direction * (c[j_cap] - entry_price), MAX_HOLD, "time_cap"


def rigor(label, arr, times=None):
    arr = np.asarray(arr, dtype=float)
    n = len(arr)
    if n == 0:
        print(f"{label}: n=0")
        return
    mean_ = arr.mean()
    n_out = max(1, int(n * 0.01))
    order = np.argsort(arr)[::-1]
    rest = np.delete(arr, order[:n_out])
    print(f"{label}: n={n}  mean={mean_:+.4f}  [outlier-check loai top {n_out}] -> {rest.mean():+.4f}")
    if times is not None:
        order_t = np.argsort(times)
        arr_t = arr[order_t]
        half = n // 2
        print(f"    [split-half] dau={arr_t[:half].mean():+.4f} (n={half}), sau={arr_t[half:].mean():+.4f} (n={n-half})")


if __name__ == "__main__":
    m15 = load_m15()
    sig_df, close_arr, tercile_low, spike_thr = build_low_body_ratio_signals(m15)
    print(f"M15: {len(m15)} bar. spike_threshold={spike_thr:.1f}, tercile_low body_ratio={tercile_low:.3f}")
    print(f"So tin hieu LOW body_ratio (hap thu, fade): n={len(sig_df)}\n")

    times = sig_df["time"].values.astype("int64")

    print("=== Cach A: thoat THOI GIAN CO DINH (dung cua so da do cua E3: 1-3 ky) ===")
    for k in (1, 2, 3, 4):
        out = np.array([outcome_time_exit(row, close_arr, k) for _, row in sig_df.iterrows()])
        rigor(f"  k={k} ky", out, times)

    print("\n=== Cach B: giu toi INVALIDATION CAU TRUC (tran an toan MAX_HOLD=12 ky) ===")
    results = [outcome_structural_exit(row, close_arr) for _, row in sig_df.iterrows()]
    outB = np.array([r[0] for r in results])
    holdB = np.array([r[1] for r in results])
    reasonB = [r[2] for r in results]
    rigor("  B (structural)", outB, times)
    n_inval = sum(1 for r in reasonB if r == "invalidation")
    n_cap = sum(1 for r in reasonB if r == "time_cap")
    print(f"    thoat vi invalidation: {n_inval} ({n_inval/len(reasonB)*100:.1f}%), "
          f"thoat vi time_cap({MAX_HOLD} ky): {n_cap} ({n_cap/len(reasonB)*100:.1f}%)")
    print(f"    trung binh so ky giu lenh: {holdB.mean():.2f}")

    print("\n=== So sanh truc tiep (cung 1 tap {} tin hieu, paired) ===".format(len(sig_df)))
    for k in (1, 2, 3, 4):
        outA = np.array([outcome_time_exit(row, close_arr, k) for _, row in sig_df.iterrows()])
        diff = outB - outA
        # paired bootstrap
        rng = np.random.default_rng(42)
        n = len(diff)
        boot_means = np.array([rng.choice(diff, size=n, replace=True).mean() for _ in range(3000)])
        pct_b_better = (boot_means > 0).mean() * 100
        print(f"  B - A(k={k}): mean_diff={diff.mean():+.4f}  "
              f"[bootstrap] P(B tot hon A)={pct_b_better:.1f}%")
