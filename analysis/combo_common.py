"""Tien ich dung chung cho vong test combination xuyen-domain (2026-07-10):
sweep+3b-absorption, OB+E3/session, OTE(khong look-ahead)+3b. Trich xuat cac ham
rigor/permutation da dung lap lai giong het nhau o cac script ICT truoc (khong doi
logic, chi gom lai de 3 file combo khong copy-paste 3 lan).

atr14() y het cac file test_ict_*.py. rigor() mo rong ban goc: outlier-check bo CA
top VA bottom 1% (thay vi chi top 1%) theo dung yeu cau "bo top/bottom 1-2%" cua
vong test nay.
"""
import numpy as np


def atr14(o, h, l, c):
    tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    atr = np.full(len(c), np.nan)
    import pandas as pd
    roll = pd.Series(tr).rolling(14).mean().values
    atr[14:] = roll[13:]
    return atr


def rigor(label, arr, times=None, outlier_pct=0.01):
    """In n, mean_R, win%, outlier-check (bo CA top va bottom outlier_pct), split-half
    theo thoi gian (can times). Tra ve dict de script goi tiep dung lai so lieu."""
    arr = np.asarray(arr, dtype=float)
    n = len(arr)
    out = {"label": label, "n": n}
    if n == 0:
        print(f"{label}: n=0")
        return out
    mean_ = arr.mean()
    win_rate = (arr > 0).mean() * 100
    out["mean_R"] = mean_
    out["win_pct"] = win_rate
    line = f"{label}: n={n}  mean_R={mean_:+.4f}  win%={win_rate:.1f}"
    if n >= 30:
        n_out = max(1, int(n * outlier_pct))
        order = np.argsort(arr)
        keep = order[n_out:n - n_out] if n - 2 * n_out > 0 else order
        rest = arr[keep]
        out["mean_R_outlier_trimmed"] = rest.mean()
        line += f"  [outlier-check +/-{outlier_pct*100:.0f}%]->{rest.mean():+.4f}"
    else:
        line += "  [outlier-check: n<30, bo qua]"
    if times is not None and n >= 10:
        times = np.asarray(times)
        order_t = np.argsort(times)
        arr_t = arr[order_t]
        half = n // 2
        first_mean, second_mean = arr_t[:half].mean(), arr_t[half:].mean()
        out["split_half"] = (first_mean, second_mean)
        line += f"  [split-half] {first_mean:+.4f}(n={half})/{second_mean:+.4f}(n={n-half})"
    print(line)
    return out


def permutation_diff(label, real, placebo, seed=42, n_perm=3000):
    real = np.asarray(real, dtype=float)
    placebo = np.asarray(placebo, dtype=float)
    if len(real) == 0 or len(placebo) == 0:
        print(f"  [Permutation {label}] n khong du (real={len(real)}, placebo={len(placebo)})")
        return None
    observed = real.mean() - placebo.mean()
    allv = np.concatenate([real, placebo])
    n_real = len(real)
    rng = np.random.default_rng(seed)
    diffs = np.array([
        (lambda p: p[:n_real].mean() - p[n_real:].mean())(rng.permutation(allv))
        for _ in range(n_perm)
    ])
    p_value = min((diffs >= observed).mean(), (diffs <= observed).mean()) * 2
    print(f"  [Permutation {label}] n_real={n_real} n_other={len(placebo)} "
          f"observed diff={observed:+.4f}, p={p_value:.4f}")
    return {"observed_diff": observed, "p": p_value}
