"""Backtest quy tac rejection M1 quanh vung swing M15 — dung de kiem chung logic co hoc
dang chay trong mcp/sniper_watcher.py (mo hinh hoa lenh that: SL ngay ngoai nen rejection,
TP = 1.5x khoang cach SL, toi da 60 phut).

BOI CANH (doc ky truoc khi dung lai ket qua):
- Chay lan dau qua Cowork bash ad-hoc 2026-07-09, KHONG duoc luu thanh artifact — day la
  ban luu lai DE TAI LAP DUOC, sau khi 1 audit cheo chi ra day la lo hong evidence-grade.
- Test tren VUNG SWING M15 (fractal_utils.find_fractals, FRACTAL_WING=2), KHONG phai vung
  H4/D1 nhu sniper_zones.csv dang dung song — cung LOGIC co hoc (rejection candle) nhung
  KHAC domain tan suat/mau. Day la gioi han quan trong nhat: ket qua duoi day KHONG chung
  minh truc tiep cho zone H4 dang dung live, chi chung minh cho logic detection tren M15.
- CHUA tru spread/slippage that.
- CHI test M1-rejection-alone (REJECT_FRAC=0.4), KHONG test rieng dong gop cua buoc loc M5
  (composite M1+M5 dang chay live CHUA co bang chung rieng — xem TODO cuoi file).
- CHUA enforce MIN_AGE_BARS=20 (quy uoc "swing du gia" cua project o swing_utils.py).

Ket qua lan chay dau (2026-07-09, luu lai o day de doi chieu neu code doi):
  reject=True  (n=846):  TP=542 SL=283 neither=16 both_same_bar=5   winrate=65.7%
  reject=False (n=1010): TP=517 SL=294 neither=0  both_same_bar=199 winrate=63.7%
  SL trung binh: reject=True $3.52, reject=False $1.21 (reject=False co nhieu mau SL qua
  hep, khong thuc te de giao dich — xem canh bao trong bao cao goc)

Epistemic label: [Exploratory] — co ket qua permutation-test/mo phong lenh, CHUA phai
Confirmed (chua qua placebo doc lap khop domain, chua co forward-log song).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "analysis"))
from swing_utils import find_fractals  # noqa: E402  (dung dung ham fractal canonical cua project)

DATA_DIR = PROJECT_ROOT / "data"
TOL = 1.5              # USD - dung sai "cham vung"
REJECT_FRAC = 0.4      # nen dong lai xa khoi vung >= 40% range cua no
BUFFER = 0.3           # USD - dem ngoai dinh/day nen rejection khi dat SL
RR = 1.5               # TP = RR x khoang cach SL
MAX_HOLD_MIN = 60      # toi da bao nhieu phut cho SL/TP cham truoc khi tinh "neither"


def load_data():
    m1 = pd.read_csv(DATA_DIR / "xauusd_m1.csv", parse_dates=["time"])
    m1["time"] = pd.to_datetime(m1["time"], utc=True)
    m15 = pd.read_csv(DATA_DIR / "xauusd_m15.csv", parse_dates=["time"])
    m15["time"] = pd.to_datetime(m15["time"], utc=True)
    m15 = m15[(m15["time"] >= m1["time"].min() - pd.Timedelta(days=5)) &
              (m15["time"] <= m1["time"].max())].reset_index(drop=True)
    return m1, m15


def find_m15_swings(m15):
    is_sh, is_sl = find_fractals(m15["high"].values, m15["low"].values)
    swings = []
    for i in range(len(m15)):
        if is_sh[i]:
            swings.append({"time": m15["time"].iloc[i], "price": m15["high"].iloc[i], "type": "high"})
        if is_sl[i]:
            swings.append({"time": m15["time"].iloc[i], "price": m15["low"].iloc[i], "type": "low"})
    return pd.DataFrame(swings)


def run_backtest(m1, swings):
    m1i = m1.set_index("time")
    m1_high = m1i["high"].values
    m1_low = m1i["low"].values
    m1_close = m1i["close"].values
    m1_open = m1i["open"].values
    m1_time = m1i.index

    trades = []
    for _, sw in swings.iterrows():
        zone_price = sw["price"]
        zone_type = sw["type"]
        start_idx = m1_time.searchsorted(sw["time"], side="right")
        if start_idx >= len(m1_time) - MAX_HOLD_MIN - 2:
            continue
        end_idx = min(start_idx + 10 * 24 * 60, len(m1_time))
        sub_high = m1_high[start_idx:end_idx]
        sub_low = m1_low[start_idx:end_idx]
        touches = np.where((sub_high >= zone_price - TOL) & (sub_low <= zone_price + TOL))[0]
        if len(touches) == 0:
            continue
        abs_idx = start_idx + touches[0]
        if abs_idx + MAX_HOLD_MIN + 1 >= len(m1_time):
            continue
        bh, bl, bc = m1_high[abs_idx], m1_low[abs_idx], m1_close[abs_idx]
        brange = bh - bl
        if brange <= 0:
            continue

        if zone_type == "high":
            reject = (bh - bc) >= REJECT_FRAC * brange
            direction = -1  # SHORT
            sl = bh + BUFFER
            entry = m1_open[abs_idx + 1]
            sl_dist = sl - entry
            if sl_dist <= 0:
                continue
            tp = entry - RR * sl_dist
        else:
            reject = (bc - bl) >= REJECT_FRAC * brange
            direction = 1  # LONG
            sl = bl - BUFFER
            entry = m1_open[abs_idx + 1]
            sl_dist = entry - sl
            if sl_dist <= 0:
                continue
            tp = entry + RR * sl_dist

        outcome = "neither"
        for j in range(abs_idx + 1, abs_idx + 1 + MAX_HOLD_MIN):
            h, l = m1_high[j], m1_low[j]
            if direction == -1:
                hit_sl = h >= sl
                hit_tp = l <= tp
            else:
                hit_sl = l <= sl
                hit_tp = h >= tp
            if hit_sl and hit_tp:
                outcome = "both_same_bar"
                break
            elif hit_sl:
                outcome = "SL"
                break
            elif hit_tp:
                outcome = "TP"
                break
        trades.append({"zone_type": zone_type, "reject": reject, "outcome": outcome, "sl_dist": sl_dist})

    return pd.DataFrame(trades)


def summarize(df):
    print(f"Tong trade mo phong: {len(df)}\n")
    for rej_val in [True, False]:
        sub = df[df.reject == rej_val]
        n = len(sub)
        vc = sub["outcome"].value_counts()
        tp = vc.get("TP", 0)
        sl = vc.get("SL", 0)
        neither = vc.get("neither", 0)
        both = vc.get("both_same_bar", 0)
        resolved = tp + sl
        winrate = tp / resolved * 100 if resolved > 0 else float("nan")
        print(f"reject={rej_val}: n={n}, TP={tp}, SL={sl}, neither={neither}, both_same_bar={both}, "
              f"winrate(TP/(TP+SL))={winrate:.1f}%  (RR=1:{RR} nen breakeven can {100/(1+RR):.1f}%)")
    print()
    print("SL distance trung binh:")
    print(df.groupby("reject")["sl_dist"].mean())


def run_placebo(m1, n_samples=1856, seed=42):
    # Placebo domain-vat-chat (skill market-truth). Chon ngau nhien N diem M1 BAT KY
    # (khong lien quan swing zone nao), gan huong ngau nhien 50/50, dung DUNG cong thuc
    # SL/TP giong het test that. Muc dich: kiem tra xem CHINH CACH XAY LENH (SL=ngay
    # ngoai dinh/day nen + buffer, TP=1.5x SL, 60 phut) co tu no da tao winrate cao
    # khong — neu co, ca 2 nhom reject=True/False phia tren co the chi la artifact cua
    # cach do luong, khong phai bang chung vung swing/rejection co gia tri that.
    #
    # Them 2026-07-09 sau audit cheo dat cau hoi: "edge co the den tu cham swing zone
    # hon la rieng nen rejection". Placebo nay tra loi 1 cau hoi RONG hon: co edge nao
    # tu CHINH CACH XAY LENH khong, doc lap voi swing zone. Day KHONG phai placebo khop
    # domain hoan toan (chua thu cham cac muc gia NGAU NHIEN theo kieu S/R gia — chi
    # random diem M1 bat ky, khong gan voi khai niem "vung" nao) — chi la buoc sang loc
    # dau tien. Xem TODO muc 5 cuoi file cho placebo khop domain hon con thieu.
    m1i = m1.set_index("time")
    m1_high = m1i["high"].values
    m1_low = m1i["low"].values
    m1_close = m1i["close"].values
    m1_open = m1i["open"].values
    n = len(m1i)

    rng = np.random.default_rng(seed)
    candidate_idx = rng.choice(np.arange(10, n - MAX_HOLD_MIN - 2), size=n_samples * 2, replace=False)
    directions = rng.choice([-1, 1], size=len(candidate_idx))

    trades = []
    for idx, direction in zip(candidate_idx, directions):
        bh, bl, bc = m1_high[idx], m1_low[idx], m1_close[idx]
        brange = bh - bl
        if brange <= 0:
            continue
        if direction == -1:
            sl = bh + BUFFER
            entry = m1_open[idx + 1]
            sl_dist = sl - entry
            if sl_dist <= 0:
                continue
            tp = entry - RR * sl_dist
        else:
            sl = bl - BUFFER
            entry = m1_open[idx + 1]
            sl_dist = entry - sl
            if sl_dist <= 0:
                continue
            tp = entry + RR * sl_dist

        outcome = "neither"
        for j in range(idx + 1, idx + 1 + MAX_HOLD_MIN):
            h, l = m1_high[j], m1_low[j]
            if direction == -1:
                hit_sl = h >= sl
                hit_tp = l <= tp
            else:
                hit_sl = l <= sl
                hit_tp = h >= tp
            if hit_sl and hit_tp:
                outcome = "both_same_bar"
                break
            elif hit_sl:
                outcome = "SL"
                break
            elif hit_tp:
                outcome = "TP"
                break
        trades.append({"outcome": outcome, "sl_dist": sl_dist})
        if len(trades) >= n_samples:
            break

    df = pd.DataFrame(trades)
    vc = df["outcome"].value_counts()
    tp = vc.get("TP", 0)
    sl = vc.get("SL", 0)
    resolved = tp + sl
    winrate = tp / resolved * 100 if resolved > 0 else float("nan")
    print(f"PLACEBO (diem M1 bat ky, huong ngau nhien, N={len(df)}):")
    print(f"  TP={tp} SL={sl} winrate={winrate:.1f}%  (breakeven RR=1:{RR} can {100/(1+RR):.1f}%)")
    print(f"  SL trung binh: ${df['sl_dist'].mean():.2f}")
    return df


if __name__ == "__main__":
    m1, m15 = load_data()
    swings = find_m15_swings(m15)
    df = run_backtest(m1, swings)
    summarize(df)
    print()
    run_placebo(m1)

# Ket qua placebo lan chay dau (2026-07-09, seed=42): TP=699 SL=1010 winrate=40.9%
# (~dung breakeven 40.0%, KHONG co edge). So sanh: reject=True 65.7%, reject=False 63.7%
# - ca 2 deu vuot han placebo, cho thay CACH XAY LENH khong tu no tao winrate cao; edge
# (neu co) den tu viec cham VUNG SWING M15 that, khong phai artifact do luong. Nhung
# van CHUA tra loi duoc: edge do la vi ban chat "vung swing" (mean-reversion tai cau
# truc) hay vi rieng hinh dang nen rejection - vi reject=False (khong rejection) van
# cao hon han placebo (63.7% vs 40.9%). Muon tach bach ro hon can 1 placebo KHOP DOMAIN
# hon: cham cac MUC GIA NGAU NHIEN (khong phai swing that) theo dung co che "cham vung"
# (khong phai random diem M1 hoan toan khong dieu kien nhu o day) - chua lam, xem TODO 5.

# TODO (chua lam, ghi lai de khong quen):
# 1. Ablation test rieng cho buoc loc M5 (composite M1+M5 dang chay live sniper_watcher.py,
#    o day moi chi test M1-alone) - so sanh 3 nhom: M1 reject + M5 reject / M1 reject + M5
#    KHONG reject (nhieu) / M1 khong reject, xem M5 co that su cai thien gi khong.
# 2. Tru spread/slippage that (Standard XAUUSDm ~$0.20-0.50) vao sl_dist/tp truoc khi tinh
#    winrate, xem expectancy con duong hay khong.
# 3. Enforce MIN_AGE_BARS=20 (swing_utils.py) truoc khi tinh swings, so sanh co/khong.
# 4. Test rieng tren tap H4 swings (thay vi M15) neu co du du lieu dai han - day moi la
#    domain THAT dang dung trong sniper_zones.csv, hien tai H4 qua hiem de co du mau.
# 5. Placebo khop domain hon (them 2026-07-09): cham MUC GIA NGAU NHIEN (khong phai swing
#    that) theo dung co che "cham vung trong TOL, kiem tra rejection" - tach bach duoc
#    "vung SWING that co dac biet khong" khoi "cham vung bat ky (ke ca gia)" ro hon ban
#    placebo hien tai (random diem M1 vo dieu kien, khong gan voi khai niem vung nao).
