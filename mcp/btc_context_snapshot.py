"""mcp/btc_context_snapshot.py — them 2026-07-14 (Phase 2 lop phan tich song BTC).

Ban sao vai tro 1-1 cua mcp/context_snapshot.py (XAUUSD/MT5) cho BTC-USDT qua
mcp/market_data_adapter.py (BingXAdapter, Phase 1). SAO CHEP DUNG cong thuc goc —
KHONG import context_snapshot.py (no gan MT5), KHONG sua no.

Cong thuc GIU NGUYEN tu spec context_snapshot.py:
  - "Bar hien tai" = bar DA DONG gan nhat. Voi MT5 phai tu bo bar cuoi (rates[:-1]);
    o day adapter.get_ohlc(include_unclosed=False mac dinh) DA loai bar dang chay
    (chong look-ahead) — da verify rieng khi build Phase 1 + verify lai o Viec 3.
  - Volatility regime: ATR(14) (rolling MEAN cua True Range — quy uoc toan du an,
    khong phai Wilder) cua bar da dong gan nhat / median ATR(14) cua 200 bar TRUOC
    bar do (khong gom bar dang xet). Y het regime_ratio_series() cua
    analysis/test_btc_group_b.py (rolling(200).median().shift(1)).
  - Volume spike kieu E3: volume 4 bar DA DONG gan nhat (lag 0-3) > MEAN + 2*STD
    toan mau lich su.
  - Round-number: khoang cach toi muc tron, nguong "gan" = 10% buoc luoi (y het ty le
    E4 XAUUSD: luoi $10 gan <= $1, luoi $50 gan <= $5).

BON KHAC BIET CO CHU DICH so voi XAUUSD (nguyen tac so 0 — khong ke thua
Confirmed/Rejected tu XAUUSD, xem market_analysis_method_btc.md):
  (a) Nguong tercile (ty so VO THU NGUYEN — dung lai duoc giua Binance/BingX vi
      bar-agreement gate Phase 1 PASS: close/return corr 0,9997-1,0):
      TERCILE tu B3-BTC, khung M15 TOAN MAU (analysis/results_btc_group_b.txt,
      n=227595 bar Binance 2020-01-01 -> 2026-06-30, constants_calculated_on
      2026-07-12): q33=0.8455, q66=1.1851. (Subset >=2023: 0.8250/1.2339 — ghi de
      doi chieu, KHONG dung.)
  (b) Hang so volume-spike: TINH LAI tren VOLUME BINGX (volume Binance ~8x BingX —
      CAM muon hang so phu thuoc don vi volume). Tinh 2026-07-14 qua adapter tren
      TOAN BO lich su 15m BingX co duoc: 2025-11-04T08:30Z -> 2026-07-14T08:00Z,
      n=24191 bar, 0 gap, std ddof=1 (y het pandas .std() cua E3 goc).
      DISCLAIMER threshold-expiry: mau chi ~8.3 thang (gioi han lookback BingX) va
      SE LOI THOI khi phan phoi volume dich chuyen — dinh ky tinh lai:
        adapter.get_ohlc("BTC-USDT","15m", start_utc=2025-11-04, end_utc=now)
        -> mean / std(ddof=1) cua volume.
  (c) Session/timing theo Tang 1 BTC (market_analysis_method_btc.md, A-BTC Confirmed
      2026-07-12): gio My 13:30-20:00 UTC active (range 1,35x / volume 1,76x so gio
      A); cuoi tuan yen tinh (range ~0,64-0,68x, volume 0,59x weekday, tail thap).
      KHONG dung session London/NY/overlap cua XAUUSD.
  (d) Round-number theo scale BTC: luoi $500 (gan <= $50) va $1.000 (gan <= $100).
      LUU Y: hieu ung muc tron (E4) chi Confirmed tren XAUUSD — BTC CHUA co bang
      chung rieng (Tang 2/4 BTC dang TRONG), dong nay chi la boi canh vi tri gia.

Khung du lieu: M15 (khop hang so tercile B3-M15 + hang so volume M15).

Output: mcp/btc_context_snapshot_state.json — mirror schema context_snapshot_state.json,
2 khac biet co chu dich: (1) "mid" thay "bid" (gia tu bookTicker mid cua adapter —
khong gia vo la bid); (2) constants_calculated_on la dict 2 moc (tercile/volume) thay
vi 1 chuoi, vi 2 nhom hang so tinh 2 ngay khac nhau tren 2 nguon khac nhau.

Fail-safe (pattern btc_market_sampler.py): _safe_print, error log rieng
mcp/btc_context_snapshot_errors.log; loi -> KHONG ghi de state cu (giu state tot
gan nhat); ghi state qua .tmp + os.replace (atomic) + doc lai parse (postcondition).

KHONG dua ra khuyen nghi BUY/SELL. CHI DOC public API qua adapter — khong key,
khong dat lenh. KHONG import context_snapshot.py / get_recent_swings.py /
live_state_writer.py. Chay: python btc_context_snapshot.py
"""
import json
import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

if sys.stdout is not None and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from market_data_adapter import BingXAdapter  # noqa: E402 — standalone, khong MT5

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SYMBOL = "BTC-USDT"
INTERVAL = "15m"      # khung goc cua snapshot BTC — khop hang so (a) va (b)
N_BARS = 250          # bar DA DONG; du cho ATR(14) + median 200 gia tri truoc bar cuoi
ATR_PERIOD = 14
MEDIAN_WINDOW = 200

# (a) Nguong tercile CO DINH tu B3-BTC M15 toan mau (results_btc_group_b.txt,
# constants_calculated_on 2026-07-12) — ty so dimensionless, hop le cho BingX vi
# bar-agreement Binance<->BingX ~perfect (gate Phase 1 PASS).
TERCILE_LOW = 0.8455
TERCILE_HIGH = 1.1851
TERCILE_SOURCE = ("B3-BTC M15 toan mau n=227595 (Binance 2020-01-01->2026-06-30), "
                  "results_btc_group_b.txt, tinh 2026-07-12")

# (b) Hang so volume-spike tinh MOT LAN tren VOLUME BINGX 15m qua adapter,
# 2025-11-04T08:30Z -> 2026-07-14T08:00Z (toan bo lookback BingX), n=24191, 0 gap,
# std ddof=1. Xem docstring muc (b) ve threshold-expiry + cach tinh lai.
MEAN_VOL_BTC = 220.8018
STD_VOL_BTC = 260.1810
SPIKE_LAGS = 4  # lag 0,1,2,3 — giu nguyen cua so cong thuc E3; hieu ung tren BTC CHUA test

# (d) Luoi muc tron scale BTC — nguong "gan" = 10% buoc luoi (ty le y het E4 XAUUSD)
ROUND_GRID_SMALL = 500
ROUND_NEAR_SMALL = 50
ROUND_GRID_BIG = 1000
ROUND_NEAR_BIG = 100

CONSTANTS_CALCULATED_ON = {
    "tercile_b3_btc": "2026-07-12",
    "volume_bingx_m15": "2026-07-14",
}

STATE_FILE = Path(__file__).resolve().parent / "btc_context_snapshot_state.json"
ERROR_LOG = Path(__file__).resolve().parent / "btc_context_snapshot_errors.log"


def _safe_print(msg: str):
    """In binh thuong khi co console; tu bo qua khong crash khi chay qua pythonw.exe."""
    try:
        print(msg)
    except Exception:
        pass


def _log_exception(context: str):
    ts = datetime.now(timezone.utc).isoformat()
    try:
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write(f"\n=== LOI luc {ts} ({context}) ===\n")
            traceback.print_exc(file=f)
    except Exception:
        pass


def compute_atr(high, low, close, period=ATR_PERIOD):
    """Y HET context_snapshot.compute_atr()/test_btc_group_b.compute_atr() — rolling
    MEAN cua True Range (quy uoc 'ATR(14)' toan du an, khong doi bien the)."""
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def compute_snapshot(adapter=None, symbol=SYMBOL) -> dict:
    """Tinh snapshot, tra dict day du. Raise neu loi (caller quyet dinh xu ly) —
    y het hop dong compute_snapshot() cua context_snapshot.py."""
    if adapter is None:
        adapter = BingXAdapter()

    # Adapter DA loai bar dang chay (include_unclosed=False) -> bar cuoi = bar DA DONG
    # gan nhat = "bar hien tai" theo spec. KHONG can rates[:-1] nhu ban MT5.
    bars = adapter.get_ohlc(symbol, INTERVAL, n_bars=N_BARS)
    if len(bars) < N_BARS:
        raise RuntimeError(f"get_ohlc tra {len(bars)}/{N_BARS} bar — khong du du lieu")
    if any(not b["is_closed"] for b in bars):
        raise RuntimeError("get_ohlc tra bar CHUA dong du include_unclosed=False — "
                           "vi pham chong look-ahead, dung lai kiem tra adapter")

    high = np.array([b["high"] for b in bars])
    low = np.array([b["low"] for b in bars])
    close = np.array([b["close"] for b in bars])
    volume = np.array([b["volume"] for b in bars])

    mid = adapter.get_current_price(symbol)
    if mid is None:
        raise RuntimeError("get_current_price tra None — khong co gia hien tai")

    now_utc = datetime.now(timezone.utc)

    # --- Session/timing Tang 1 BTC (A-BTC Confirmed) — KHAC XAUUSD co chu dich ---
    weekday = now_utc.weekday()  # 0=Mon .. 5=Sat 6=Sun
    minute_of_day = now_utc.hour * 60 + now_utc.minute
    if weekday >= 5:
        session_code = "WEEKEND"
        session_line = ("cuoi tuan — yen tinh hon han weekday (range ~0,64-0,68x, "
                        "volume 0,59x; tail bar>P99 cung THAP hon — A4-BTC Confirmed)")
    elif 13 * 60 + 30 <= minute_of_day < 20 * 60:
        session_code = "US_ACTIVE"
        session_line = ("gio My 13:30-20:00 UTC — bien dong + volume tap trung "
                        "(range 1,35x / volume 1,76x so gio A — A1/A2-BTC Confirmed)")
    else:
        session_code = "NEUTRAL"
        session_line = ("ngoai gio My active va khong phai cuoi tuan — chua co bang "
                        "chung rieng, coi nhu trung tinh")

    # --- Volatility regime (cong thuc y het XAUUSD; nguong tu B3-BTC M15) ---
    atr = compute_atr(high, low, close)
    atr14_hien_tai = atr[-1]
    atr_truoc = atr[:-1]
    atr_truoc = atr_truoc[~np.isnan(atr_truoc)]
    if len(atr_truoc) < MEDIAN_WINDOW:
        raise RuntimeError(f"Chi co {len(atr_truoc)} gia tri ATR truoc bar hien tai, "
                           f"can {MEDIAN_WINDOW}")
    median_atr200 = float(np.median(atr_truoc[-MEDIAN_WINDOW:]))
    regime_ratio = atr14_hien_tai / median_atr200
    if regime_ratio < TERCILE_LOW:
        tercile = "THAP"
    elif regime_ratio < TERCILE_HIGH:
        tercile = "TRUNG BINH"
    else:
        tercile = "CAO"
    # KHONG ke thua cau "C2 bien dong cao keo dai" cua XAUUSD — C2 chua test tren BTC
    regime_line = (f"{tercile} (ATR14/median200 M15 = {regime_ratio:.2f}; "
                   f"ATR14 = ${atr14_hien_tai:.1f}) — SL goi y = k x ATR14, Mduc tu chon k "
                   f"theo conviction (Giai doan 2); nguong tercile tu B3-BTC")

    # --- Volume spike kieu E3 tren hang so BINGX (hieu ung |return| CHUA test tren BTC) ---
    nguong_spike = MEAN_VOL_BTC + 2 * STD_VOL_BTC
    bon_bar_cuoi = volume[-SPIKE_LAGS:]
    co_spike = bool((bon_bar_cuoi > nguong_spike).any())
    if co_spike:
        spike_line = ("CO — volume 4 bar dong gan nhat (lag 0-3) vuot MEAN+2*STD cua "
                      "phan phoi BingX M15. LUU Y: day chi la 'volume dang bat thuong "
                      "theo phan phoi lich su BingX' — he qua kieu E3 (|return| ky toi "
                      "cao hon) CHUA duoc test tren BTC, khong suy dien")
    else:
        spike_line = "KHONG"

    # --- Muc tron scale BTC (boi canh vi tri gia — E4 chi Confirmed tren XAUUSD) ---
    muc_500 = round(mid / ROUND_GRID_SMALL) * ROUND_GRID_SMALL
    muc_1000 = round(mid / ROUND_GRID_BIG) * ROUND_GRID_BIG
    kc_500 = abs(mid - muc_500)
    kc_1000 = abs(mid - muc_1000)
    gan_500 = kc_500 <= ROUND_NEAR_SMALL
    gan_1000 = kc_1000 <= ROUND_NEAR_BIG
    if gan_500 or gan_1000:
        muc = (f"${muc_1000:,.0f} (muc $1.000, cach ${kc_1000:,.1f})" if gan_1000 else
               f"${muc_500:,.0f} (muc $500, cach ${kc_500:,.1f})")
        round_line = (f"gia {mid:,.1f} dang GAN muc tron {muc} — CHI la boi canh vi tri "
                      f"gia: hieu ung muc tron (E4) la bang chung XAUUSD, BTC CHUA co "
                      f"bang chung rieng (nguyen tac so 0)")
    else:
        round_line = (f"gia {mid:,.1f} cach muc $500 gan nhat (${muc_500:,.0f}) "
                      f"${kc_500:,.1f}, cach muc $1.000 gan nhat (${muc_1000:,.0f}) "
                      f"${kc_1000:,.1f} — KHONG du gan, bo qua yeu to nay")

    return {
        "generated_utc": now_utc.isoformat(),
        "symbol": symbol,
        "mid": mid,  # khac schema XAUUSD co chu dich: mid bookTicker, khong phai bid
        "session": {"code": session_code, "note": session_line},
        "volatility_regime": {
            "tercile": tercile,
            "timeframe": INTERVAL,
            "atr14": float(atr14_hien_tai),
            "median_atr200": median_atr200,
            "ratio": float(regime_ratio),
            "tercile_source": TERCILE_SOURCE,
            "note": regime_line,
        },
        "volume_spike": {
            "present": co_spike,
            "threshold": nguong_spike,
            "mean_vol_bingx": MEAN_VOL_BTC,
            "std_vol_bingx": STD_VOL_BTC,
            "last_4_bars": bon_bar_cuoi.tolist(),
            "note": spike_line,
        },
        "round_number": {
            "near_500": gan_500,
            "near_1000": gan_1000,
            "nearest_500": muc_500,
            "dist_500": kc_500,
            "nearest_1000": muc_1000,
            "dist_1000": kc_1000,
            "note": round_line,
        },
        "constants_calculated_on": CONSTANTS_CALCULATED_ON,
        "last_closed_bar_utc": bars[-1]["open_time_utc"],
    }


def write_state(snap: dict):
    """Ghi atomic (.tmp + os.replace) roi DOC LAI parse xac minh (postcondition) —
    khong tin 'chac la xong'. Raise neu doc lai that bai."""
    tmp = STATE_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(snap, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, STATE_FILE)
    verify = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    if verify.get("generated_utc") != snap["generated_utc"]:
        raise RuntimeError("Postcondition that bai: state doc lai khong khop snapshot vua ghi")


def main():
    try:
        snap = compute_snapshot()
    except Exception:
        _safe_print("[LOI] compute_snapshot that bai — GIU NGUYEN state cu, "
                    "xem btc_context_snapshot_errors.log")
        _log_exception("compute_snapshot")
        return

    try:
        write_state(snap)
    except Exception:
        _safe_print("[LOI] ghi state that bai — xem btc_context_snapshot_errors.log")
        _log_exception("write_state")
        return

    now_utc = datetime.fromisoformat(snap["generated_utc"])
    _safe_print(f"[Snapshot boi canh BTC — {now_utc.strftime('%Y-%m-%d %H:%M')} UTC — "
                f"{snap['symbol']} @ {snap['mid']:,.1f}]")
    _safe_print(f"- Phien: {snap['session']['note']}")
    _safe_print(f"- Volatility regime: {snap['volatility_regime']['note']}")
    _safe_print(f"- Volume spike (4 bar dong gan nhat, lag 0-3): {snap['volume_spike']['note']}")
    _safe_print(f"- Muc tron: {snap['round_number']['note']}")
    _safe_print(f"- Bar dong gan nhat: {snap['last_closed_bar_utc']} | state -> {STATE_FILE.name}")
    _safe_print("")
    _safe_print("[Khong dua ra khuyen nghi BUY/SELL] — cong cu chi cung cap boi canh, "
                "khong thay quyet dinh huong cua Mduc.")


if __name__ == "__main__":
    main()
