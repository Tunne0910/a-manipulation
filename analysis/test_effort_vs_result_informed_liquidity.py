"""Kiem chung LICH SU cho claim cu the cua market_analysis_method.md muc 3b (vua
nang tam 2026-07-10 thanh cong cu chan doan trung tam, xem market_first_
principles.md muc 2/6): "volume cao + gia di TUONG XUNG (than nen lon) = dong
lenh MANG THONG TIN THAT (Kyle, permanent) -> thien tiep dien; volume cao + gia
BI HAP THU (than nho/wick dai) = thanh khoan/ton kho (inventory, temporary) ->
thien dao chieu/dung lai".

Day la claim CU THE, DO DUOC tu du lieu OHLCV+volume da co san - KHONG can cho
dung that/forward-log nhu 2 manh khac cua market_first_principles.md (bang
actor, chan doan actor nao dang chi phoi) - Mduc chi ra dung: khong co ly do gi
tri hoan kiem chung phan nay.

Du lieu: data/xauusd_m15.csv (100.000 bar, 2022-2026).
"""
import numpy as np
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FORWARD_BARS = 4  # 4 nen M15 = 1 gio - khop khung "quyet dinh trong gio" thuc te


def load_m15():
    m15 = pd.read_csv(PROJECT_ROOT / "data" / "xauusd_m15.csv", parse_dates=["time"])
    m15["time"] = pd.to_datetime(m15["time"], utc=True)
    return m15.reset_index(drop=True)


def run(m15, forward_bars=FORWARD_BARS):
    o, h, l, c, v = (m15[col].values for col in ["open", "high", "low", "close", "tick_volume"])
    n = len(m15)

    mean_vol, std_vol = v.mean(), v.std(ddof=1)
    spike_threshold = mean_vol + 2 * std_vol

    rng_bar = h - l
    body = np.abs(c - o)
    body_ratio = np.where(rng_bar > 0, body / rng_bar, np.nan)
    bar_dir = np.sign(c - o)  # +1 nen tang, -1 nen giam, 0 doji

    rows = []
    for i in range(n - forward_bars):
        if v[i] <= spike_threshold:
            continue
        if bar_dir[i] == 0 or np.isnan(body_ratio[i]):
            continue
        fwd_move_same_dir = bar_dir[i] * (c[i + forward_bars] - c[i])
        rows.append({
            "time": m15["time"].iloc[i], "body_ratio": body_ratio[i],
            "bar_dir": bar_dir[i], "fwd_move_same_dir": fwd_move_same_dir,
        })
    df = pd.DataFrame(rows)
    return df, mean_vol, std_vol, spike_threshold


def summarize(label, sub):
    n_ = len(sub)
    if n_ == 0:
        print(f"{label}: n=0")
        return
    mean_fwd = sub["fwd_move_same_dir"].mean()
    pct_continue = (sub["fwd_move_same_dir"] > 0).mean() * 100
    print(f"{label}: n={n_}  trung binh dich chuyen CUNG huong sau {FORWARD_BARS} nen="
          f"{mean_fwd:+.4f}  %tiep dien(>0)={pct_continue:.1f}%")


def rigor_checks(sub, label):
    print(f"\n=== Kiem chung '{label}' (n={len(sub)}) ===")
    if len(sub) < 30:
        print("[CANH BAO] n qua nho.")
        return
    n_outlier = max(1, int(len(sub) * 0.01))
    sorted_v = sub["fwd_move_same_dir"].sort_values(ascending=False)
    rest = sub.drop(sorted_v.head(n_outlier).index)
    print(f"[Outlier check] loai top {n_outlier}: trung binh {sub['fwd_move_same_dir'].mean():+.4f} "
          f"-> {rest['fwd_move_same_dir'].mean():+.4f}")
    s = sub.sort_values("time").reset_index(drop=True)
    half = len(s) // 2
    first, second = s.iloc[:half], s.iloc[half:]
    print(f"[Split-half] dau={first['fwd_move_same_dir'].mean():+.4f} (n={len(first)}), "
          f"sau={second['fwd_move_same_dir'].mean():+.4f} (n={len(second)})")


def permutation_check(high_grp, low_grp, seed=42, n_perm=3000):
    observed = high_grp["fwd_move_same_dir"].mean() - low_grp["fwd_move_same_dir"].mean()
    all_v = np.concatenate([high_grp["fwd_move_same_dir"].values, low_grp["fwd_move_same_dir"].values])
    n_high = len(high_grp)
    rng = np.random.default_rng(seed)
    diffs = np.array([
        (lambda p: p[:n_high].mean() - p[n_high:].mean())(rng.permutation(all_v))
        for _ in range(n_perm)
    ])
    p_value = (diffs >= observed).mean()
    print(f"\n[Permutation HIGH body_ratio vs LOW] observed diff={observed:+.4f}, p={p_value:.4f}")


if __name__ == "__main__":
    m15 = load_m15()
    print(f"M15 data: {len(m15)} bar, {m15['time'].iloc[0]} -> {m15['time'].iloc[-1]}")
    df, mean_vol, std_vol, thr = run(m15)
    print(f"mean_vol={mean_vol:.1f} std_vol={std_vol:.1f} spike_threshold={thr:.1f}")
    print(f"Tong so bar volume-spike (co huong ro): {len(df)}\n")

    terciles = df["body_ratio"].quantile([1/3, 2/3]).values
    low_grp = df[df.body_ratio < terciles[0]]
    mid_grp = df[(df.body_ratio >= terciles[0]) & (df.body_ratio < terciles[1])]
    high_grp = df[df.body_ratio >= terciles[1]]

    print(f"Nguong tercile body_ratio: thap<{terciles[0]:.3f}, cao>={terciles[1]:.3f}\n")
    summarize(f"LOW body_ratio (<{terciles[0]:.3f}, 'hap thu' - du doan DAO CHIEU)", low_grp)
    summarize("MID body_ratio", mid_grp)
    summarize(f"HIGH body_ratio (>={terciles[1]:.3f}, 'thong tin that' - du doan TIEP DIEN)", high_grp)

    permutation_check(high_grp, low_grp)
    rigor_checks(high_grp, "HIGH body_ratio")
    rigor_checks(low_grp, "LOW body_ratio")
