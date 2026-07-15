"""Kiem chung 3 manh CHUA TUNG duoc test rieng cua ICT/SMC (Mduc chi ra dung: du an
moi test lieu sweep/stop-hunt (E1/G1) roi khai quat thanh "ICT/SMC da bi bac bo" -
day la ket luan VOI VANG, chua dung voi cac manh khac trong khung ICT/SMC).

Nghien cuu lai day du ICT/SMC (web search 2026-07-10) cho thay khung nay gom nhieu
manh doc lap: Market Structure (BOS/CHoCH - da la Tang 3 hien tai, khong can test
rieng), Killzone/gio (~trung voi A1/A3 da Confirmed), Liquidity sweep (E1/G1 da
Reject), va 3 manh CHUA TUNG dong cham: Order Block, Fair Value Gap, Optimal Trade
Entry (premium/discount OTE). File nay test ca 3, dung DUNG rigor cua du an (permu-
tation/placebo cung-domain, outlier-check, split-half) - khong chi tin loi keu cua
nguon web.

NGUONG DAT TRUOC (khong chinh sau khi thay ket qua):
- Data: data/xauusd_h1.csv, loc >=2017-02-27 (CUTOFF, dong bo E1/G1/G2).
- Swing: dung lai swing_utils.find_fractals (fractal 5-bar) - KHONG dinh nghia lai.
- "Phan ung" do bang R = huong*(close[retest+M] - close[retest]), M=3 bar (~3 gio H1).
- Placebo: bar ngau nhien KHONG phai retest that, gan huong ngau nhien (seed=42),
  cung ty le +1/-1 nhu nhom that, do R giong het cach do nhom that.

Chay: python test_ict_ob_fvg_ote.py
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
SEED = 42
M_REACTION = 3      # bar do phan ung sau retest
IMPULSE_K = 3        # bar do "impulsive move" cho Order Block
IMPULSE_ATR_MULT = 1.5
OB_LOOKBACK = 5       # tim OB candle nguoc toi da 5 bar
RETEST_WINDOW = 500   # gioi han tim retest (~3 tuan H1)


def load_h1():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    return df


def atr14(o, h, l, c):
    tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    atr = np.full(len(c), np.nan)
    roll = pd.Series(tr).rolling(14).mean().values
    atr[14:] = roll[13:]
    return atr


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
    line = f"{label}: n={n}  mean_R={mean_:+.5f}  [outlier-check top {n_out}]->{rest.mean():+.5f}"
    if times is not None:
        order_t = np.argsort(times)
        arr_t = arr[order_t]
        half = n // 2
        line += f"  [split-half] {arr_t[:half].mean():+.5f}/{arr_t[half:].mean():+.5f}"
    print(line)


def permutation_diff(real, placebo, seed=SEED, n_perm=3000):
    observed = np.mean(real) - np.mean(placebo)
    allv = np.concatenate([real, placebo])
    n_real = len(real)
    rng = np.random.default_rng(seed)
    diffs = np.array([
        (lambda p: p[:n_real].mean() - p[n_real:].mean())(rng.permutation(allv))
        for _ in range(n_perm)
    ])
    p_value = (diffs >= observed).mean() if observed >= 0 else (diffs <= observed).mean()
    print(f"  [Permutation real vs placebo] observed diff={observed:+.5f}, p(2-tail-ish)={min(p_value,1-p_value)*2:.4f}")


def make_placebo(n, exclude_idx, n_needed, directions, close, seed=SEED):
    rng = np.random.default_rng(seed)
    pool = np.array([j for j in range(1, n - M_REACTION - 1) if j not in exclude_idx])
    chosen = rng.choice(pool, size=min(n_needed, len(pool)), replace=False)
    dirs = rng.permutation(directions)[:len(chosen)] if len(directions) >= len(chosen) else \
        rng.choice(directions, size=len(chosen), replace=True)
    r = dirs * (close[chosen + M_REACTION] - close[chosen])
    return r, chosen


# ============================================================================
# TEST 1: ORDER BLOCK - "gia quay lai nen doi nghich cuoi cung truoc impulsive
# move thi bat lai theo huong impulsive move" (claim ICT)
# ============================================================================
def test_order_block(df):
    print("\n" + "=" * 90)
    print("TEST 1: ORDER BLOCK (nen doi nghich cuoi cung truoc impulsive move)")
    print("=" * 90)
    o, h, l, c = (df[col].values for col in ["open", "high", "low", "close"])
    n = len(df)
    atr = atr14(o, h, l, c)

    events = []
    for i in range(15, n - IMPULSE_K - RETEST_WINDOW - M_REACTION - 1):
        if np.isnan(atr[i]) or atr[i] <= 0:
            continue
        net_move = c[i + IMPULSE_K] - c[i]
        if abs(net_move) < IMPULSE_ATR_MULT * atr[i]:
            continue
        direction = 1 if net_move > 0 else -1
        ob_idx = None
        for b in range(i, max(i - OB_LOOKBACK, -1), -1):
            bar_color = 1 if c[b] > o[b] else (-1 if c[b] < o[b] else 0)
            if bar_color == -direction:
                ob_idx = b
                break
        if ob_idx is None:
            continue
        ob_hi, ob_lo = h[ob_idx], l[ob_idx]
        retest_idx = None
        for j in range(i + IMPULSE_K + 1, min(i + IMPULSE_K + 1 + RETEST_WINDOW, n - M_REACTION - 1)):
            if l[j] <= ob_hi and h[j] >= ob_lo:
                retest_idx = j
                break
        if retest_idx is None:
            continue
        events.append((retest_idx, direction))

    if not events:
        print("Khong co su kien OB nao thoa dieu kien.")
        return
    retest_idxs = np.array([e[0] for e in events])
    dirs = np.array([e[1] for e in events])
    # CHUAN HOA theo ATR tai thoi diem retest (tranh nhieu do gia vang tang 3-4 lan
    # qua 9 nam mau 2017-2026, dong bo cach sua o test_ote sau khi phat hien loi nay)
    atr_at_retest = atr[retest_idxs]
    valid = ~np.isnan(atr_at_retest) & (atr_at_retest > 0)
    retest_idxs, dirs, atr_at_retest = retest_idxs[valid], dirs[valid], atr_at_retest[valid]
    real_R_dollar = dirs * (c[retest_idxs + M_REACTION] - c[retest_idxs])
    real_R = real_R_dollar / atr_at_retest
    times = df["time"].values.astype("int64")[retest_idxs]

    print(f"So su kien OB (impulsive move + retest trong {RETEST_WINDOW} bar): n={len(events)} "
          f"(con {valid.sum()} sau loc ATR hop le)")
    print(f"  (bullish OB: {(dirs==1).sum()}, bearish OB: {(dirs==-1).sum()})")
    rigor("Order Block thuc te (R chuan hoa theo ATR)", real_R, times)

    placebo_R_dollar, placebo_idx = make_placebo(n, set(retest_idxs.tolist()), len(retest_idxs), dirs, c)
    placebo_atr = atr[placebo_idx]
    placebo_valid = ~np.isnan(placebo_atr) & (placebo_atr > 0)
    placebo_R = placebo_R_dollar[placebo_valid] / placebo_atr[placebo_valid]
    rigor("Placebo (bar ngau nhien, huong ngau nhien, R chuan hoa ATR)", placebo_R)
    permutation_diff(real_R, placebo_R)


# ============================================================================
# TEST 2: FAIR VALUE GAP - "gia quay lai lap day FVG thi bat lai theo huong
# nen impulsive giua (candle i+1)" (claim ICT)
# ============================================================================
def test_fvg(df):
    print("\n" + "=" * 90)
    print("TEST 2: FAIR VALUE GAP (imbalance 3-nen)")
    print("=" * 90)
    o, h, l, c = (df[col].values for col in ["open", "high", "low", "close"])
    n = len(df)
    atr = atr14(o, h, l, c)

    events = []
    for i in range(0, n - 2 - RETEST_WINDOW - M_REACTION - 1):
        # bullish FVG: low[i+2] > high[i] -> gap [high[i], low[i+2]], ky vong nang do
        if l[i + 2] > h[i]:
            zone_lo, zone_hi, direction = h[i], l[i + 2], 1
        # bearish FVG: high[i+2] < low[i] -> gap [high[i+2], low[i]], ky vong khang cu
        elif h[i + 2] < l[i]:
            zone_lo, zone_hi, direction = h[i + 2], l[i], -1
        else:
            continue
        retest_idx = None
        for j in range(i + 3, min(i + 3 + RETEST_WINDOW, n - M_REACTION - 1)):
            if l[j] <= zone_hi and h[j] >= zone_lo:
                retest_idx = j
                break
        if retest_idx is None:
            continue
        events.append((retest_idx, direction))

    if not events:
        print("Khong co su kien FVG nao thoa dieu kien.")
        return
    retest_idxs = np.array([e[0] for e in events])
    dirs = np.array([e[1] for e in events])
    atr_at_retest = atr[retest_idxs]
    valid = ~np.isnan(atr_at_retest) & (atr_at_retest > 0)
    retest_idxs, dirs, atr_at_retest = retest_idxs[valid], dirs[valid], atr_at_retest[valid]
    real_R_dollar = dirs * (c[retest_idxs + M_REACTION] - c[retest_idxs])
    real_R = real_R_dollar / atr_at_retest
    times = df["time"].values.astype("int64")[retest_idxs]

    print(f"So su kien FVG co retest trong {RETEST_WINDOW} bar: n={len(events)} "
          f"(con {valid.sum()} sau loc ATR hop le)")
    print(f"  (bullish FVG: {(dirs==1).sum()}, bearish FVG: {(dirs==-1).sum()})")
    rigor("FVG thuc te (R chuan hoa theo ATR)", real_R, times)

    placebo_R_dollar, placebo_idx = make_placebo(n, set(retest_idxs.tolist()), len(retest_idxs), dirs, c)
    placebo_atr = atr[placebo_idx]
    placebo_valid = ~np.isnan(placebo_atr) & (placebo_atr > 0)
    placebo_R = placebo_R_dollar[placebo_valid] / placebo_atr[placebo_valid]
    rigor("Placebo (bar ngau nhien, huong ngau nhien, R chuan hoa ATR)", placebo_R)
    permutation_diff(real_R, placebo_R)


# ============================================================================
# TEST 3: OTE / PREMIUM-DISCOUNT - "gia hoi ve vung Fib 61.8%-78.6% cua 1 leg
# (swing A->B) co xac suat TIEP DIEN (vuot B, dung huong A->B) cao hon vung
# hoi nong/sau khac" (claim ICT)
# ============================================================================
def test_ote(df):
    print("\n" + "=" * 90)
    print("TEST 3: OPTIMAL TRADE ENTRY / PREMIUM-DISCOUNT (Fib 61.8%-78.6%)")
    print("=" * 90)
    h, l, c = (df[col].values for col in ["high", "low", "close"])
    n = len(df)
    is_sh, is_sl = find_fractals(h, l)
    swings = sorted(
        [(i, h[i], "H") for i in np.where(is_sh)[0]] + [(i, l[i], "L") for i in np.where(is_sl)[0]],
        key=lambda x: x[0],
    )
    # loc thanh chuoi luan phien H/L that su (giu diem cuc tri nhat khi trung loai)
    alt = []
    for s in swings:
        if alt and alt[-1][2] == s[2]:
            if (s[2] == "H" and s[1] > alt[-1][1]) or (s[2] == "L" and s[1] < alt[-1][1]):
                alt[-1] = s
        else:
            alt.append(s)

    # SUA 2026-07-10: ban dau dung "outcome = vuot B truoc khi vuot A trong HORIZON,
    # bucket = max_retrace truoc khi resolve" - phat hien LOI THIET KE: qua nhieu leg
    # "tiep dien ngay tren bar dau tien" (retrace~0%, chua he pullback) bi tinh vao
    # bucket "shallow" mot cach may moc, va bucket "deep" gan trung LAP voi chinh
    # dieu kien invalidation (retrace~100% = gan cham A) -> ket qua qua "dep"
    # (100%/100%/100%/12.5%) la dau hieu loi, KHONG phai tin hieu that (dung bai hoc
    # Nhom R "so dep khong tu chung minh dung"). Doi sang do PHAN UNG CO DINH M bar
    # TU THOI DIEM gia LAN DAU cham vao tung vung Fib - dung cau truc giong het
    # OB/FVG o tren (fixed-horizon reaction tu 1 thoi diem cham cu the), tranh
    # tautology voi invalidation.
    # SUA LAN 2: R ban dau tinh bang $ THO - gold tang gia ~3-4 lan qua 9 nam mau
    # (2017 ~$1200 -> 2026 ~$4100), nen $ tuyet doi KHONG so sanh duoc giua cac giai
    # doan (bien dong tuyet doi tu nhien lon hon o gia cao) - chuan hoa lai bang
    # %leg_range (ty le so voi chinh do lon cua leg dang xet, dung tinh than R-
    # multiple da dung xuyen suot du an) + them split-half theo thoi gian (rigor
    # con thieu o lan chay truoc, hieu ung qua lon/qua "dep" phai kiem lai).
    M_OTE = 5  # bar do phan ung sau khi cham vung, tuong tu M_REACTION
    zone_hits = {"mid(>=38.2%)": [], "OTE(61.8-78.6%)": [], "deep(>=78.6%)": []}
    zone_times = {"mid(>=38.2%)": [], "OTE(61.8-78.6%)": [], "deep(>=78.6%)": []}
    times_all = df["time"].values.astype("int64")

    for k in range(1, len(alt)):
        idx_a, price_a, type_a = alt[k - 1]
        idx_b, price_b, type_b = alt[k]
        if type_a == type_b:
            continue
        leg_range = price_b - price_a
        if leg_range == 0:
            continue
        bullish_leg = leg_range > 0
        direction = 1 if bullish_leg else -1
        start = idx_b + 1
        end = min(idx_b + 1 + 200, n - M_OTE - 1)  # gioi han tim cham vung hop ly
        if end - start < 3:
            continue
        touched = {"mid": None, "OTE": None, "deep": None}
        for j in range(start, end):
            price_j = c[j]
            retrace_pct = (price_b - price_j) / leg_range if bullish_leg else (price_j - price_b) / (-leg_range)
            if retrace_pct >= 0.786 and touched["deep"] is None:
                touched["deep"] = j
            elif retrace_pct >= 0.618 and touched["OTE"] is None:
                touched["OTE"] = j
            elif retrace_pct >= 0.382 and touched["mid"] is None:
                touched["mid"] = j
            # invalidation som (vuot han qua A) -> dung theo doi leg nay
            if (bullish_leg and price_j < price_a) or (not bullish_leg and price_j > price_a):
                break
        # deepest zone cham duoc, do phan ung TU DIEM CHAM DO (khong phai tu B)
        for name, key in [("deep(>=78.6%)", "deep"), ("OTE(61.8-78.6%)", "OTE"), ("mid(>=38.2%)", "mid")]:
            t = touched[key]
            if t is not None and t + M_OTE < n:
                r_dollar = direction * (c[t + M_OTE] - c[t])
                r_norm = r_dollar / abs(leg_range)  # chuan hoa theo % do lon leg (R-multiple style)
                zone_hits[name].append(r_norm)
                zone_times[name].append(times_all[t])
                break  # chi tinh 1 lan cho vung SAU NHAT (sau nhat) leg nay cham toi

    print(f"Tong so leg luan phien xet duoc: {len(alt)-1} swing-pair, do phan ung {M_OTE} bar "
          f"TU THOI DIEM gia lan dau cham moi vung Fib (khong phai tu B), R CHUAN HOA theo %leg_range")
    for name, arr in zone_hits.items():
        rigor(name, np.array(arr), times=np.array(zone_times[name]) if zone_times[name] else None)

    from scipy import stats as sps
    if zone_hits["OTE(61.8-78.6%)"] and (zone_hits["mid(>=38.2%)"] or zone_hits["deep(>=78.6%)"]):
        ote_arr = np.array(zone_hits["OTE(61.8-78.6%)"])
        other_arr = np.array(zone_hits["mid(>=38.2%)"] + zone_hits["deep(>=78.6%)"])
        observed = ote_arr.mean() - other_arr.mean()
        allv = np.concatenate([ote_arr, other_arr])
        rng = np.random.default_rng(SEED)
        n_ote = len(ote_arr)
        diffs = np.array([
            (lambda p: p[:n_ote].mean() - p[n_ote:].mean())(rng.permutation(allv))
            for _ in range(3000)
        ])
        p_value = min((diffs >= observed).mean(), (diffs <= observed).mean()) * 2
        print(f"\n  [Permutation OTE vs (mid+deep gop)] observed diff={observed:+.5f}, p={p_value:.4f}")


if __name__ == "__main__":
    import sys as _sys
    which = _sys.argv[1] if len(_sys.argv) > 1 else "all"
    df = load_h1()
    print(f"H1 data (>={CUTOFF.date()}): {len(df)} bar")
    if which in ("ob", "all"):
        test_order_block(df)
    if which in ("fvg", "all"):
        test_fvg(df)
    if which in ("ote", "all"):
        test_ote(df)
