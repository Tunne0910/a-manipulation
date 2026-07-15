"""Track A2 (plan_2026-07-05_next_steps.md) - "free look" so bo, KHONG ton round Claude Code:
trong nhom su kien duoc `rel_range` (range bar truoc gio tin / ATR) du bao la se "ca 2 muc
cung bi cham" (whipsaw - da Confirmed du bao dung, xem decision_log.md [2026-07-04]: Mann-
Whitney p=0.00000, ty le whipsaw giam DEU DAN 66.2% (hep nhat) xuong 16.0% (rong nhat)), thay
vi bracket-order dat cuoc THEO huong cham truoc (I3, da REJECTED dut diem trong dung subgroup
nay - filter rel_range khong cuu duoc y nghia thong ke), thu FADE: vao lenh NGUOC huong vua
duoc xac nhan pha, ngay tai muc do bi pha. Y tuong: neu 1 su kien THAT SU se "ca 2 cham" thi
ban than viec "pha 1 ben truoc" nhieu kha nang la 1 cu day gia qua tay (overreaction, De Bondt-
Thaler) se sap dao nguoc - dat cuoc theo huong do thay vi theo huong pha co the doi duoc thua
lo cua bracket-order thanh loi.

QUAN TRONG - day la 1 "free look" SO BO, dung M5 (data/xauusd_m5.csv, ~17 thang, 2025-02-03 ->
2026-07-02) - CHUA du 2 giai doan hoi tu theo chuan du an. KHONG dung de Confirm bat cu dieu
gi, CHI de quyet dinh co dang gui Claude Code verify DAY DU (tick that, Model=0 full-history,
decluster, permutation) hay khong.

Dung LAI CHINH XAC: ATR_PERIOD=14, LIVE_SPREAD_DOLLAR=0.24, SL=2xATR (dung nhu I5), realized-
exit dong cung tai bar N (khong MFE, dung bai hoc Nhom H), doi chung PLACEBO ap dung DUNG luat
tai bar ngau nhien. Nguon event: NFP/CPI/FOMC (RELEASE_TIME_ET nhu test_news_straddle_breakout.py)
+ Jobless Claims (8:30 ET, nhu test_news_extended_events.py) - tan suat cao hon giup co du n
tren cua so M5 ngan.

Chay: python test_fade_whipsaw_m5.py > results_fade_whipsaw_m5.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
RELEASE_TIME_ET = {"nfp": (8, 30), "cpi": (8, 30), "fomc": (14, 0), "jobless_claims": (8, 30)}
EVENT_FILES = {
    "nfp": "nfp_release_dates.csv",
    "cpi": "cpi_release_dates.csv",
    "fomc": "fomc_dates.csv",
    "jobless_claims": "jobless_claims_release_dates.csv",
}
ATR_PERIOD = 14
SL_MULT = 2.0
LIVE_SPREAD_DOLLAR = 0.24
RANDOM_SEED = 42
N_PLACEBO = 3000
N_PERMUTATION = 20000
WHIPSAW_QUANTILES = [0.20, 0.30, 0.40]  # nguong "hep nhat X%" du bao whipsaw, giong cach da lam truoc


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def load_event_bars(df_time, freq_minutes):
    sorted_times = df_time.values
    event_bars = []
    for name, fname in EVENT_FILES.items():
        hour, minute = RELEASE_TIME_ET[name]
        dts = pd.read_csv(DATA_DIR / fname, parse_dates=["date"])
        for d in dts["date"]:
            local_dt = pd.Timestamp(year=d.year, month=d.month, day=d.day, hour=hour, minute=minute, tz=ET)
            utc_dt = local_dt.tz_convert(UTC)
            bar_start = utc_dt.floor(f"{freq_minutes}min")
            idx = np.searchsorted(sorted_times, np.datetime64(bar_start.tz_localize(None)))
            if 0 <= idx < len(sorted_times):
                event_bars.append(idx)
    return sorted(set(event_bars))


def find_first_break(b, K, high, low, atr, n):
    """Tra ve (entry_bar, direction, entry_price, rel_range) hoac None.
    direction=1 neu pre_high bi pha truoc (huong 'goc' cua bracket-order la LONG),
    direction=-1 neu pre_low bi pha truoc. None neu khong du lieu, ca 2 cung pha 1 bar,
    hoac khong ben nao pha trong K bar."""
    if b < 1 or b + K >= n or atr[b] <= 0 or np.isnan(atr[b]):
        return None
    pre_high = high[b - 1]
    pre_low = low[b - 1]
    rel_range = (pre_high - pre_low) / atr[b]
    for j in range(b, b + K):
        bh = high[j] >= pre_high
        bl = low[j] <= pre_low
        if bh and bl:
            return None  # ca 2 cung bi cham 1 bar - khong ro thu tu, bo qua (dung quy uoc cu)
        if bh:
            return j, 1, pre_high, rel_range
        if bl:
            return j, -1, pre_low, rel_range
    return None


def exit_with_sl(entry_bar, direction, entry_price, atr_val, N, sl_mult, high, low, close, n):
    """direction o day la HUONG THAT SU vao lenh (co the da bi dao nguoc so voi huong pha)."""
    exit_bar_max = entry_bar + N
    if exit_bar_max >= n:
        return None
    sl_dist = sl_mult * atr_val
    sl_price = entry_price - direction * sl_dist
    for j in range(entry_bar, exit_bar_max + 1):
        if direction == 1:
            if low[j] <= sl_price:
                return sl_price - entry_price
        else:
            if high[j] >= sl_price:
                return entry_price - sl_price
    return (close[exit_bar_max] - entry_price) * direction


def simulate(event_bars, K, N, mode, high, low, close, atr, n):
    """mode='bracket' (theo huong pha) hoac 'fade' (nguoc huong pha). Tra ve list (pnl, rel_range)."""
    out = []
    for b in event_bars:
        res = find_first_break(b, K, high, low, atr, n)
        if res is None:
            continue
        entry_bar, break_dir, entry_price, rel_range = res
        trade_dir = break_dir if mode == "bracket" else -break_dir
        pnl = exit_with_sl(entry_bar, trade_dir, entry_price, atr[b], N, SL_MULT, high, low, close, n)
        if pnl is not None:
            out.append((pnl, rel_range))
    return out


def permutation_p(pnls, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    """Sign-flip test chuan cua du an: giu |pnl| co dinh, doi dau ngau nhien, p = P(random_sum >= real_sum)."""
    pnls = np.array(pnls)
    real_sum = pnls.sum()
    abs_vals = np.abs(pnls)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(pnls)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_m5.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").reset_index(drop=True)
    df["time_naive"] = df["time"].dt.tz_localize(None)
    print(f"Du lieu M5: {df['time'].min()} -> {df['time'].max()}, n bar={len(df)}")

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)

    event_bars = load_event_bars(df["time_naive"], 5)
    print(f"So su kien (NFP+CPI+FOMC+Jobless Claims) nam trong khoang du lieu M5: {len(event_bars)}")
    if len(event_bars) > 1:
        gaps = np.diff(np.array(event_bars))
        print(f"Gap median giua cac su kien: {np.median(gaps):.0f} bar M5 (kiem tra doc lap mau)")

    rng = np.random.default_rng(RANDOM_SEED)
    placebo_bars = rng.integers(1, n, size=N_PLACEBO)

    K, N = 3, 24  # ~15 phut cho breakout xac nhan, ~2 gio giu lenh - tuong duong K=1,N=24 cua ban H1 goc ve ty le thoi gian giu lenh, K rong hon vi M5 nhieu nhieu (nhieu tick/nhieu) hon can K>=1 de xac nhan huong on dinh hon
    print(f"\nDung K={K} bar M5 (~15 phut) de xac nhan huong pha truoc, N={N} bar M5 (~2 gio) giu lenh, SL={SL_MULT}xATR.")

    # Buoc 1: toan bo su kien, khong loc - de doi chieu voi ket qua bracket da biet (dung huong da bi Reject)
    all_bracket = simulate(event_bars, K, N, "bracket", high, low, close, atr, n)
    all_fade = simulate(event_bars, K, N, "fade", high, low, close, atr, n)
    print(f"\nTOAN BO su kien (khong loc): n_bracket={len(all_bracket)}, n_fade={len(all_fade)} (cung n vi cung logic vao lenh, chi doi huong)")
    if all_bracket:
        pnl_b = np.array([p for p, _ in all_bracket]) - LIVE_SPREAD_DOLLAR
        print(f"  BRACKET (theo huong pha, doi chieu voi I3 da Reject): PnL rong TB=${pnl_b.mean():+.3f}, win={100*(pnl_b>0).mean():.1f}%")
    if all_fade:
        pnl_f = np.array([p for p, _ in all_fade]) - LIVE_SPREAD_DOLLAR
        print(f"  FADE (nguoc huong pha): PnL rong TB=${pnl_f.mean():+.3f}, win={100*(pnl_f>0).mean():.1f}%")

    # Buoc 2: chi trong subgroup duoc rel_range du bao la whipsaw (nguong hep nhat X%)
    print(f"\n{'='*90}\nSUBGROUP duoc rel_range du bao whipsaw (nguong hep nhat theo tung %) - TRONG TAM cua A2\n{'='*90}")
    rel_ranges_all = np.array([rr for _, rr in all_bracket])  # cung tap voi fade (cung n)
    for q in WHIPSAW_QUANTILES:
        thresh = np.quantile(rel_ranges_all, q)
        sub_idx_bracket = [(p, rr) for p, rr in all_bracket if rr <= thresh]
        sub_idx_fade = [(p, rr) for p, rr in all_fade if rr <= thresh]
        n_sub = len(sub_idx_bracket)
        if n_sub < 8:
            print(f"\nNguong hep nhat {int(q*100)}% (rel_range<={thresh:.3f}): n={n_sub} - KHONG DU DU LIEU, bo qua.")
            continue
        pnl_bracket_sub = np.array([p for p, _ in sub_idx_bracket]) - LIVE_SPREAD_DOLLAR
        pnl_fade_sub = np.array([p for p, _ in sub_idx_fade]) - LIVE_SPREAD_DOLLAR

        # placebo cho FADE tren cung nguong (ap dung tren bar ngau nhien, loc theo rel_range tuong tu)
        placebo_all = simulate(list(placebo_bars), K, N, "fade", high, low, close, atr, n)
        placebo_rr = np.array([rr for _, rr in placebo_all])
        placebo_thresh = np.quantile(placebo_rr, q) if len(placebo_rr) else np.nan
        placebo_sub = np.array([p for p, rr in placebo_all if rr <= placebo_thresh]) - LIVE_SPREAD_DOLLAR

        p_perm_fade = permutation_p(pnl_fade_sub)
        p_perm_bracket = permutation_p(pnl_bracket_sub)
        u_stat, u_p = (stats.mannwhitneyu(pnl_fade_sub, placebo_sub, alternative="greater")
                       if len(placebo_sub) >= 20 else (None, float("nan")))

        print(f"\n--- Nguong hep nhat {int(q*100)}% (rel_range<={thresh:.3f}), n={n_sub} su kien ---")
        print(f"  BRACKET (theo huong pha, subgroup nay da Reject o H1 truoc day): PnL rong TB=${pnl_bracket_sub.mean():+.3f}, "
              f"median=${np.median(pnl_bracket_sub):+.3f}, win={100*(pnl_bracket_sub>0).mean():.1f}%, "
              f"permutation p (>0)={p_perm_bracket:.4f}")
        print(f"  FADE (nguoc huong pha, Y TUONG MOI cua A2):        PnL rong TB=${pnl_fade_sub.mean():+.3f}, "
              f"median=${np.median(pnl_fade_sub):+.3f}, win={100*(pnl_fade_sub>0).mean():.1f}%, "
              f"permutation p (>0)={p_perm_fade:.4f}")
        print(f"  PLACEBO (fade tai bar ngau nhien, cung nguong rel_range): n={len(placebo_sub)}, "
              f"PnL rong TB=${placebo_sub.mean():+.3f}" if len(placebo_sub) else "  PLACEBO: khong du du lieu")
        print(f"  Fade vs Placebo: Mann-Whitney p={u_p:.4f}" if u_p == u_p else "  Fade vs Placebo: khong du du lieu")

    print(f"\n{'='*90}\nGIOI HAN CAN NHAC (nhac lai tu plan_2026-07-05_next_steps.md)\n{'='*90}")
    print("- M5 chi phu ~17 thang (2025-02-03 -> 2026-07-02), 1 giai doan - CHUA dat nguong >=2 giai doan hoi tu cua du an.")
    print("- n su kien sau loc subgroup + SL + exit hop le co the rat nho - CAN THAN voi ket luan tu vai chuc lenh.")
    print("- Day la buoc QUYET DINH co dang dau tu tiep (gui Claude Code verify day du) hay khong, KHONG phai Confirm.")


if __name__ == "__main__":
    main()
