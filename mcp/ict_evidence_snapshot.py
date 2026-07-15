"""Snapshot BANG CHUNG cau truc ICT/SMC + boi canh Tang 1 da Confirmed — KHONG sinh
ket luan huong. Day la "indicator" theo dung nghia RSI hien so "72" ma khong tu noi
"nen ban" — moi truong hop deu chi trich xuat SU KIEN, khong bao gio in ra
bullish/bearish/nen mua/nen ban.

Vi sao ICT/SMC van xuat hien o day dau du an da Reject dut diem 6 lan khi dung lam
RULE TU DONG sinh huong (xem confirmed_mechanisms_catalog.md, market_analysis_method.md
muc 3d): cac khai niem ICT (liquidity pool, BOS/MSS, FVG, OB, OTE...) van co gia tri
lam NGON NGU MO TA cau truc cho con nguoi+AI doc truc tiep o Tang 3 (market_analysis_
method.md muc 5a) — dung y het cach mot bac si doc chi so xet nghiem (con so thuan
tuy) roi TU chan doan, khong de may xet nghiem tu ket luan benh.

THU TU BAT BUOC (yeu cau cua Mduc, khong duoc dao nguoc): Phan I in TRUOC (boi canh
Tang 1 da Confirmed + nhac cau hoi chan doan goc), Phan II in SAU (bang chung cau
truc ICT thuan tuy). Nhan dinh chuan phai co TRUOC, manh ICT rap vao SAU.

TAI SU DUNG NGUYEN VAN (khong dinh nghia lai):
- swing_utils.find_fractals/broken_at (fractal 5-bar, wing=2) — import truc tiep.
- mcp/context_snapshot.py: TERCILE_LOW/HIGH, MEAN_VOL_HIST/STD_VOL_HIST, SPIKE_LAGS,
  ATR_PERIOD, MEDIAN_WINDOW, compute_atr() — import truc tiep module (an toan: import
  MetaTrader5 khong tu ket noi terminal, chi ket noi khi goi compute_snapshot()/
  _ensure_initialized(), ham nay KHONG goi ham do).
- analysis/combo_common.py: atr14() — import truc tiep.
- analysis/test_combo_ote_absorption_nolookahead.py: build_alt_swings(), OTE_LO/OTE_HI
  — import truc tiep (day la ban OTE DA SUA look-ahead, KHONG dung test_ict_ob_fvg_
  ote_v2.py::test_ote() ban co loi look-ahead).
- analysis/test_ict_ob_fvg_ote_v2.py: IMPULSE_K/IMPULSE_ATR_MULT/OB_LOOKBACK (hang so
  Order Block) — import truc tiep hang so; logic tim OB/FVG "hien tai" viet lai o day
  vi ham goc (test_order_block/test_fvg) tinh THONG KE tong hop tren toan bo lich su
  (rigor/permutation), khac muc dich "tim block/gap GAN NHAT tinh den bay gio" cua
  script nay — nhung DIEU KIEN/hang so nhan dien block/gap giu NGUYEN, khong doi.

KHONG LOOK-AHEAD: moi khung (D1, H4 resample tu H1, M15) deu CAT ve cung 1 moc "hien
tai" = thoi diem dong cua bar H1 gan nhat co trong data/xauusd_h1.csv (NOW_ANCHOR).
Nguong thong ke absorption (muc 3b) cung CHI tinh tren M15 da cat toi NOW_ANCHOR,
KHONG dung du lieu M15 sau moc do (khac ban nghien cuu goc dung toan mau de kiem
chung thong ke — o day uu tien tuyet doi khong look-ahead vi day la script "live").

Du lieu: data/xauusd_d1.csv, xauusd_h1.csv (resample H4), xauusd_m15.csv — CSV lich su
cho ban chay thu/demo. CHUA noi MT5 live (xem docstring cuoi file ve buoc tich hop
sau, khong lam ngay theo yeu cau).

Output: JSON, cung pattern generated_utc/symbol nhu mcp/context_snapshot_state.json +
mcp/recent_swings_state.json, roi 2 khoi "nhan_dinh_boi_canh" (Phan I) va
"bang_chung_cau_truc" (Phan II).

Chay: python ict_evidence_snapshot.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "analysis"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from swing_utils import find_fractals, broken_at  # noqa: E402
from combo_common import atr14  # noqa: E402
from test_combo_ote_absorption_nolookahead import build_alt_swings, OTE_LO, OTE_HI  # noqa: E402
from test_ict_ob_fvg_ote_v2 import IMPULSE_K, IMPULSE_ATR_MULT, OB_LOOKBACK  # noqa: E402
import context_snapshot as cs  # noqa: E402 — CHI dung hang so + compute_atr(), KHONG goi compute_snapshot()

SYMBOL = "XAUUSDm"
DATA_DIR = PROJECT_ROOT / "data"

# Khung gio Kill Zone (research 2026-07-10, xem test_ict_amd_power_of_three_sequence.py
# + yeu cau cu the cua prompt nay: Â 00-07 GMT, London KZ 07-10 GMT, NY KZ 12-16 GMT)
ASIA_HOURS = set(range(0, 7))
LONDON_KZ_HOURS = set(range(7, 10))
NY_KZ_HOURS = set(range(12, 16))

CISD_LOOKBACK_BARS = 40  # du de tim 1 chuoi nen nguoc huong gan nhat + chuoi hien tai


def _load_and_truncate():
    """Doc 3 file CSV, resample H4 tu H1, va CAT tat ca ve cung 1 moc NOW_ANCHOR =
    thoi diem dong bar H1 cuoi cung co trong file — tranh 1 khung "nhin thay tuong
    lai" so voi khung khac (vd M15 file di xa hon H1/D1 trong data hien co)."""
    d1 = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    d1["time"] = pd.to_datetime(d1["time"], utc=True)
    h1 = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    h1["time"] = pd.to_datetime(h1["time"], utc=True)
    m15 = pd.read_csv(DATA_DIR / "xauusd_m15.csv", parse_dates=["time"])
    m15["time"] = pd.to_datetime(m15["time"], utc=True)

    now_anchor = h1["time"].iloc[-1]          # bar H1 cuoi cung DA DONG
    now_dt = now_anchor + pd.Timedelta(hours=1)  # "bay gio" = ngay sau khi bar do dong

    d1 = d1[d1["time"] <= now_anchor].reset_index(drop=True)
    m15 = m15[m15["time"] <= now_anchor].reset_index(drop=True)

    h4_idx = h1.set_index("time")
    h4 = (h4_idx.resample("4h", origin="start_day")
          .agg({"open": "first", "high": "max", "low": "min", "close": "last",
                "tick_volume": "sum"})
          .dropna().reset_index())
    # bo bar H4 CHUA DONG DU (vuot qua NOW_ANCHOR+1h — thieu du 4 bar H1 con)
    h4 = h4[h4["time"] + pd.Timedelta(hours=4) <= now_dt].reset_index(drop=True)

    return {"D1": d1, "H1": h1, "H4": h4, "M15": m15}, now_dt


def _kill_zone(now_dt):
    hour = now_dt.hour
    if hour in ASIA_HOURS:
        return {"ten": "A (Accumulation, 00:00-07:00 GMT)", "trong_kz": True}
    if hour in LONDON_KZ_HOURS:
        return {"ten": "London Kill Zone / Manipulation (07:00-10:00 GMT)", "trong_kz": True}
    if hour in NY_KZ_HOURS:
        return {"ten": "New York KZ / Distribution (12:00-16:00 GMT, = Overlap A1/A3 da Confirmed)",
                "trong_kz": True}
    return {"ten": "Ngoai 3 Kill Zone da dinh nghia", "trong_kz": False}


# --- PHAN I: boi canh da Confirmed, tai su dung nguyen cong thuc context_snapshot.py ---

def compute_part1(h1_df, m15_df, now_dt):
    h1_recent = h1_df.tail(250).reset_index(drop=True)  # cung N_BARS nhu context_snapshot.py
    high = h1_recent["high"].astype(float).values
    low = h1_recent["low"].astype(float).values
    close = h1_recent["close"].astype(float).values
    tick_volume = h1_recent["tick_volume"].astype(float).values

    gio_gmt = now_dt.hour
    if 12 <= gio_gmt < 16:
        session_code, session_note = "OVERLAP", "OVERLAP London/NY (bien dong that cao hon ~1.6x A)"
    elif 0 <= gio_gmt < 7:
        session_code, session_note = "A", "phien A (bien dong thap, it dinh/day ngay that)"
    else:
        session_code, session_note = "NEUTRAL", "ngoai overlap va ngoai A (coi nhu trung tinh)"

    atr = cs.compute_atr(high, low, close, cs.ATR_PERIOD)
    atr14_hien_tai = atr[-1]
    atr_truoc = atr[:-1]
    atr_truoc = atr_truoc[~np.isnan(atr_truoc)][-cs.MEDIAN_WINDOW:]
    median_atr200 = float(np.median(atr_truoc)) if len(atr_truoc) >= cs.MEDIAN_WINDOW else None
    regime_ratio = atr14_hien_tai / median_atr200 if median_atr200 else None
    if regime_ratio is None:
        tercile = "KHONG DU DU LIEU"
    elif regime_ratio < cs.TERCILE_LOW:
        tercile = "THAP"
    elif regime_ratio < cs.TERCILE_HIGH:
        tercile = "TRUNG BINH"
    else:
        tercile = "CAO"

    nguong_spike = cs.MEAN_VOL_HIST + 2 * cs.STD_VOL_HIST
    bon_bar_cuoi = tick_volume[-cs.SPIKE_LAGS:]
    co_spike = bool((bon_bar_cuoi > nguong_spike).any())

    gia_hien_tai = float(close[-1])  # demo lich su: dung close bar H1 cuoi thay cho tick.bid live
    muc_10 = round(gia_hien_tai / 10) * 10
    muc_50 = round(gia_hien_tai / 50) * 50
    kc_10 = abs(gia_hien_tai - muc_10)
    kc_50 = abs(gia_hien_tai - muc_50)

    part1 = {
        "session": {"code": session_code, "note": session_note},
        "volatility_regime": {
            "tercile": tercile, "atr14": float(atr14_hien_tai),
            "median_atr200": median_atr200, "ratio": regime_ratio,
        },
        "volume_spike": {
            "present": co_spike, "threshold": nguong_spike,
            "last_4_bars": bon_bar_cuoi.tolist(),
        },
        "round_number": {
            "gia_tham_chieu": gia_hien_tai,
            "near_10": kc_10 <= 1, "near_50": kc_50 <= 5,
            "nearest_10": muc_10, "dist_10": kc_10,
            "nearest_50": muc_50, "dist_50": kc_50,
        },
        "chan_doan_dong_lenh_absorption_3b": _absorption_diagnosis(m15_df, h1_recent, co_spike),
        "cau_hoi_chan_doan_goc": (
            "Dong lenh hien tai nhieu kha nang persistent (thong tin that) hay "
            "temporary (thanh khoan/ton kho)? [market_first_principles.md muc 6 — "
            "GHI CHU nhac nho, KHONG tu tra loi o day, de Tang 3 con nguoi+AI dien giai]"
        ),
    }
    return part1


def _absorption_diagnosis(m15_df, h1_recent, spike_present):
    """Muc 3b (effort-vs-result), CHI dien khi Tang 2 CO trigger (H1 volume spike).
    Cong thuc tai su dung Y HET test_effort_vs_result_informed_liquidity.py / ban
    vector hoa cua test_combo_ote_absorption_nolookahead.py — nguong tinh tren toan
    bo M15 da co TOI NOW_ANCHOR (khong dung du lieu tuong lai)."""
    if not spike_present:
        return {"ap_dung": False, "ghi_chu": "Tang 2 KHONG co trigger — bo qua chan doan 3b"}

    o, h, l, c, v = (m15_df[col].astype(float).values for col in
                     ["open", "high", "low", "close", "tick_volume"])
    rng_bar = h - l
    body = np.abs(c - o)
    body_ratio = np.where(rng_bar > 0, body / rng_bar, np.nan)
    bar_dir = np.sign(c - o)
    vol_mean, vol_std = v.mean(), v.std(ddof=1)
    spike_threshold = vol_mean + 2 * vol_std
    is_spike_pop = (v > spike_threshold) & (bar_dir != 0) & ~np.isnan(body_ratio)
    if is_spike_pop.sum() < 30:
        return {"ap_dung": False, "ghi_chu": "Chua du bar volume-spike lich su tren M15 de tinh nguong tercile"}
    low_tercile_thr = float(np.quantile(body_ratio[is_spike_pop], 1 / 3))
    is_absorption_bar = is_spike_pop & (body_ratio < low_tercile_thr)

    # cua so trigger: khoang thoi gian cua SPIKE_LAGS bar H1 gan nhat
    start_t = h1_recent["time"].iloc[-cs.SPIKE_LAGS]
    end_t = h1_recent["time"].iloc[-1] + pd.Timedelta(hours=1)
    mask_window = (m15_df["time"] >= start_t) & (m15_df["time"] < end_t)
    idx_window = np.where(mask_window.values)[0]
    hits = [i for i in idx_window if is_absorption_bar[i]]

    if hits:
        i = hits[-1]  # gan nhat trong cua so
        return {
            "ap_dung": True, "co_hap_thu": True,
            "time_utc": m15_df["time"].iloc[i].isoformat(),
            "body_ratio": float(body_ratio[i]),
            "nguong_tercile_thap": low_tercile_thr,
            "ghi_chu": ("CO dau hieu hap thu (than nen nho/wick dai tai bar volume-spike) "
                        "— THAN TRONG hon voi huong dang thay, thien doi lai. Day la 1 CHIEU "
                        "duy nhat da qua backtest, KHONG dung de xac nhan tiep dien khi KHONG "
                        "thay hap thu."),
        }
    return {
        "ap_dung": True, "co_hap_thu": False,
        "nguong_tercile_thap": low_tercile_thr,
        "ghi_chu": "KHONG thay dau hieu hap thu trong cua so trigger — KHONG suy ra them gi, van theo Tang 3 binh thuong.",
    }


# --- PHAN II: bang chung cau truc ICT thuan tuy, khong dien giai ---

def _liquidity_pool(high, low, close, times):
    """Swing high/low GAN NHAT CHUA bi pha — BSL (high)/SSL (low). Dung nguyen
    find_fractals + broken_at tu swing_utils.py, khong doi dinh nghia."""
    is_sh, is_sl = find_fractals(high, low)
    n = len(close)
    bsl = None
    for i in range(n - 1, -1, -1):
        if is_sh[i] and broken_at(i, high[i], "high", close) == n:
            bsl = {"loai": "BSL (Buyside Liquidity — swing high chua bi pha)",
                   "gia": float(high[i]), "time_utc": times[i].isoformat(),
                   "bars_ago": n - 1 - i}
            break
    ssl = None
    for i in range(n - 1, -1, -1):
        if is_sl[i] and broken_at(i, low[i], "low", close) == n:
            ssl = {"loai": "SSL (Sellside Liquidity — swing low chua bi pha)",
                   "gia": float(low[i]), "time_utc": times[i].isoformat(),
                   "bars_ago": n - 1 - i}
            break
    return {"BSL": bsl, "SSL": ssl}


def _bos_mss(high, low, close, times):
    """BOS/MSS gan nhat: trong tat ca swing (high+low), swing nao co su kien BI PHA
    (broken_at < n) GAN BAY GIO NHAT. Chi ghi SU KIEN da xay ra, khong dien giai."""
    is_sh, is_sl = find_fractals(high, low)
    n = len(close)
    candidates = []
    for i in np.where(is_sh)[0]:
        b = broken_at(i, high[i], "high", close)
        if b < n:
            candidates.append((b, i, "high", high[i]))
    for i in np.where(is_sl)[0]:
        b = broken_at(i, low[i], "low", close)
        if b < n:
            candidates.append((b, i, "low", low[i]))
    if not candidates:
        return {"su_kien": None, "ghi_chu": "Chua thay su kien pha swing nao trong du lieu dang xet"}
    candidates.sort(key=lambda x: x[0])
    b, i, direction, price = candidates[-1]
    return {
        "su_kien": f"Gia da dong cua vuot qua {'dinh' if direction == 'high' else 'day'} "
                   f"${price:.3f} (hinh thanh luc {times[i].strftime('%Y-%m-%d %H:%M')} UTC) "
                   f"luc {times[b].strftime('%Y-%m-%d %H:%M')} UTC",
        "swing_price": float(price), "swing_time_utc": times[i].isoformat(),
        "broken_time_utc": times[b].isoformat(), "huong_pha": direction,
    }


def _cisd(open_, close, times):
    """CISD (Change in State of Delivery) — nghien cuu 2026-07-11: doi trang thai
    giao hang dua THAN nen (bo qua rau). Tim chuoi nen CUNG huong GAN NHAT (dang
    hoat dong) va chuoi NGUOC huong LIEN TRUOC no; muc CISD = gia MO CUA cua bar
    DAU TIEN trong chuoi nguoc huong do. Kiem tra: da co bar nao trong chuoi hien
    tai DONG CUA vuot qua muc do chua — thuan tuy SU KIEN, khong dien giai."""
    bar_dir = np.sign(close - open_)
    n = len(close)
    nz = np.where(bar_dir != 0)[0]
    if len(nz) < 4:
        return {"ap_dung": True, "da_xay_ra": None, "ghi_chu": "Chua du nen (bo qua doji) de xac dinh chuoi"}

    # gom thanh cac "run" (chuoi cung huong lien tiep, chi xet bar co huong ro)
    runs = []
    cur_dir, cur_start = bar_dir[nz[0]], nz[0]
    prev_idx = nz[0]
    for idx in nz[1:]:
        if bar_dir[idx] == cur_dir:
            prev_idx = idx
            continue
        runs.append((cur_dir, cur_start, prev_idx))
        cur_dir, cur_start, prev_idx = bar_dir[idx], idx, idx
    runs.append((cur_dir, cur_start, prev_idx))

    if len(runs) < 2:
        return {"ap_dung": True, "da_xay_ra": None, "ghi_chu": "Chi co 1 chuoi huong duy nhat trong cua so xet"}

    last_dir, last_start, last_end = runs[-1]
    prev_dir, prev_start, prev_end = runs[-2]
    cisd_level = float(open_[prev_start])  # mo cua bar DAU TIEN cua chuoi nguoc huong lien truoc

    fired_at = None
    for idx in range(last_start, n):
        if bar_dir[idx] == 0:
            continue
        if last_dir > 0 and close[idx] > cisd_level:
            fired_at = idx
            break
        if last_dir < 0 and close[idx] < cisd_level:
            fired_at = idx
            break

    huong_chuoi = "TANG" if last_dir > 0 else "GIAM"
    result = {
        "ap_dung": True,
        "chuoi_hien_tai": {"huong": huong_chuoi,
                            "tu": times[last_start].isoformat(), "den_bar_gan_nhat": times[n - 1].isoformat()},
        "chuoi_nguoc_huong_lien_truoc": {"tu": times[prev_start].isoformat(), "den": times[prev_end].isoformat(),
                                         "gia_mo_cua_dau_chuoi_muc_CISD": cisd_level},
    }
    if fired_at is not None:
        result["da_xay_ra"] = True
        result["ghi_chu"] = (f"CISD DA XAC NHAN luc {times[fired_at].strftime('%Y-%m-%d %H:%M')} UTC — "
                              f"gia dong cua ${close[fired_at]:.3f} da vuot muc mo cua ${cisd_level:.3f} "
                              f"cua chuoi nguoc huong lien truoc")
    else:
        result["da_xay_ra"] = False
        result["ghi_chu"] = (f"CHUA xay ra — gia dong cua gan nhat ${close[-1]:.3f} so voi muc CISD "
                              f"can vuot ${cisd_level:.3f}")
    return result


def _dealing_range_ote(high, low, close, times):
    """Dealing range + Premium/Discount/OTE — tai su dung build_alt_swings() +
    cong thuc retrace_pct Y HET test_combo_ote_absorption_nolookahead.py (ban OTE
    DA SUA look-ahead)."""
    alt = build_alt_swings(high, low)
    if len(alt) < 2:
        return {"ap_dung": False, "ghi_chu": "Chua du swing luan phien de xac dinh 1 leg"}
    idx_a, price_a, _ = alt[-2]
    idx_b, price_b, _ = alt[-1]
    leg_range = price_b - price_a
    if leg_range == 0:
        return {"ap_dung": False, "ghi_chu": "Leg gan nhat co range = 0"}
    bullish_leg = leg_range > 0
    price_now = float(close[-1])
    retrace_pct = ((price_b - price_now) / leg_range if bullish_leg
                   else (price_now - price_b) / (-leg_range))
    in_ote = OTE_LO <= retrace_pct < OTE_HI
    premium_discount = "PREMIUM (da hoi lai > 50% leg)" if retrace_pct > 0.5 else "DISCOUNT (< 50% leg)"

    return {
        "ap_dung": True,
        "leg_dang_hoat_dong": {
            "tu": {"gia": float(price_a), "time_utc": times[idx_a].isoformat()},
            "den": {"gia": float(price_b), "time_utc": times[idx_b].isoformat()},
            "huong_leg": "TANG" if bullish_leg else "GIAM",
        },
        "gia_hien_tai": price_now,
        "retrace_pct_hien_tai": float(retrace_pct),
        "premium_hay_discount": premium_discount,
        "trong_vung_OTE_61_8_78_6": bool(in_ote),
    }


def _fvg(open_, high, low, close, times):
    """FVG (Fair Value Gap) — imbalance 3-nen, dinh nghia Y HET
    test_ict_ob_fvg_ote_v2.py::test_fvg() (l[i+2]>h[i] hoac h[i+2]<l[i]). Quet NGUOC
    tu bar gan nhat de tim gap GAN NHAT (khong tong hop thong ke nhu ham goc).
    Lap day toi Consequent Encroachment (CE) = trung diem vung gap."""
    n = len(close)
    for i in range(n - 3, -1, -1):
        if low[i + 2] > high[i]:
            zone_lo, zone_hi, direction = high[i], low[i + 2], 1
        elif high[i + 2] < low[i]:
            zone_lo, zone_hi, direction = high[i + 2], low[i], -1
        else:
            continue
        ce = (zone_lo + zone_hi) / 2
        filled_idx = None
        for j in range(i + 3, n):
            if direction == 1 and low[j] <= ce:
                filled_idx = j
                break
            if direction == -1 and high[j] >= ce:
                filled_idx = j
                break
        result = {
            "ap_dung": True,
            "vung_gia": [float(zone_lo), float(zone_hi)],
            "huong": "BULLISH (gap ho tro ben duoi)" if direction == 1 else "BEARISH (gap khang cu ben tren)",
            "hinh_thanh_luc": times[i + 1].isoformat(),
            "consequent_encroachment_50pct": float(ce),
        }
        if filled_idx is not None:
            result["da_lap_toi_CE"] = True
            result["lap_luc"] = times[filled_idx].isoformat()
        else:
            result["da_lap_toi_CE"] = False
        return result
    return {"ap_dung": False, "ghi_chu": "Khong tim thay FVG nao trong du lieu dang xet"}


def _order_block(open_, high, low, close, times):
    """Order Block — NHAN DIEN OB/impulse dinh nghia Y HET test_ict_ob_fvg_ote_v2.py::
    test_order_block(): IMPULSE_K=3, IMPULSE_ATR_MULT=1.5, OB_LOOKBACK=5 (import truc
    tiep hang so). Quet NGUOC tu gan bay gio nhat de tim OB CON HIEU LUC gan nhat.

    KIEM TRA VI PHAM (khac ban goc, KHONG phai "y het"): ban goc test_order_block()
    do "retest" = gia quay lai TRON VEN vung OB (l[j]<=ob_hi and h[j]>=ob_lo) de do
    PHAN UNG tai do — muc dich BACKTEST thong ke. O day (muc dich indicator, hien
    trang thai hien tai) dung tieu chi khac: "da vi pham Mean Threshold" = gia DONG
    CUA da vuot qua TRUNG DIEM vung OB (mean_threshold, quy uoc CE nhu FVG) — 2 tieu
    chi khac nhau (retest toan vung vs vi pham midpoint), khong lam hong nhau nhung
    phai ghi ro KHONG dung chu "y het" cho phan nay.

    Bug da sua (Mduc phat hien): vong quet vi pham TRUOC DAY bat dau tu ob_idx+1 —
    tuc NGAY SAU chinh nen OB, TRONG LUC impulse con dang hinh thanh (chua xac nhan
    xong o i+IMPULSE_K) — nen bat duoc "vi pham" gia nhu bien dong NOI BO cua chinh
    impulse chua hoan tat. Da sua: bat dau quet vi pham TU i+IMPULSE_K+1 (SAU KHI
    impulse da xac nhan xong), dung mocc thoi gian giong test_order_block() dung de
    bat dau quet retest (dong 127 ban goc)."""
    o, h, l, c = open_, high, low, close
    n = len(c)
    atr = atr14(o, h, l, c)
    for i in range(n - IMPULSE_K - 1, 14, -1):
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
        ob_hi, ob_lo = float(h[ob_idx]), float(l[ob_idx])
        mean_threshold = (ob_hi + ob_lo) / 2
        violated_idx = None
        for j in range(i + IMPULSE_K + 1, n):
            if direction == 1 and c[j] < mean_threshold:
                violated_idx = j
                break
            if direction == -1 and c[j] > mean_threshold:
                violated_idx = j
                break
        result = {
            "ap_dung": True,
            "vung_gia": [ob_lo, ob_hi],
            "huong": "BULLISH OB (ky vong ho tro)" if direction == 1 else "BEARISH OB (ky vong khang cu)",
            "nen_OB_luc": times[ob_idx].isoformat(),
            "impulse_xac_nhan_luc": times[i + IMPULSE_K].isoformat(),
            "mean_threshold_50pct": mean_threshold,
        }
        if violated_idx is not None:
            result["da_vi_pham_mean_threshold"] = True
            result["vi_pham_luc"] = times[violated_idx].isoformat()
        else:
            result["da_vi_pham_mean_threshold"] = False
        return result
    return {"ap_dung": False, "ghi_chu": "Khong tim thay Order Block con hieu luc trong du lieu dang xet"}


def compute_part2(frames, now_dt):
    part2 = {}
    for tf_name in ("D1", "H4", "M15"):
        df = frames[tf_name]
        o = df["open"].astype(float).values
        h = df["high"].astype(float).values
        l = df["low"].astype(float).values
        c = df["close"].astype(float).values
        times = df["time"]

        entry = {
            "n_bars": len(df),
            "lien_quan_pool": _liquidity_pool(h, l, c, times),
            "bos_mss_gan_nhat": _bos_mss(h, l, c, times),
            "dealing_range_ote": _dealing_range_ote(h, l, c, times),
            "fvg_hien_tai": _fvg(o, h, l, c, times),
            "order_block_hien_tai": _order_block(o, h, l, c, times),
        }
        if tf_name == "M15":
            entry["cisd"] = _cisd(o, c, times)
        else:
            entry["cisd"] = {"ap_dung": False, "ghi_chu": "CISD chi dinh nghia tren M15/H1, khong ap dung o khung nay"}
        part2[tf_name] = entry

    part2["kill_zone_hien_tai"] = _kill_zone(now_dt)
    return part2


def compute_full_snapshot():
    frames, now_dt = _load_and_truncate()
    part1 = compute_part1(frames["H1"], frames["M15"], now_dt)
    part2 = compute_part2(frames, now_dt)
    return {
        "generated_utc": pd.Timestamp.utcnow().isoformat(),
        "symbol": SYMBOL,
        "as_of_bar_time_utc": now_dt.isoformat(),
        "nguon_du_lieu": "CSV lich su (data/xauusd_d1.csv, h1.csv resample H4, m15.csv) — demo/verify logic, CHUA noi MT5 live",
        "nhan_dinh_boi_canh": part1,
        "bang_chung_cau_truc": part2,
    }


def main():
    snap = compute_full_snapshot()
    print(json.dumps(snap, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
