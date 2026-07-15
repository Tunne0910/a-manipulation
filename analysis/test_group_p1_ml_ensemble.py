"""
Nhom P1 (2026-07-05) - ML ensemble classifier dau tien cua du an. Huong CHINH theo quyet
dinh Meadows leverage (decision_log.md [2026-07-05] "Ap dung market-truth...") - thay vi
gop tay 1-2 filter (da lam O1, that bai), dung classifier hoc TU DONG cach ket hop nhieu
feature yeu da Confirmed rieng le (C1/C2, E3, E4, G2, A1/A3) thanh 1 quyet dinh nhi phan.

Dung dung Constraint 3 da neu san trong domain-vat-chat.md (skill market-truth): "1 feature
don khong du thong tin de ra quyet dinh nhi phan tot, du tuong quan manh voi bien muc tieu" -
day la co che that giai thich vi sao G2 (win rate that), K1 (E3 khong du bao huong), O1 (1
filter tay) deu that bai theo dung 1 kieu.

PRE-REGISTERED (dinh nghia TRUOC khi chay, KHONG doi sau khi thay ket qua):

Universe: dung LAI CHINH XAC universe cua G2/G2-PnL (swing break events, ca volume thap va
cao - KHONG gioi han truoc, de model tu hoc volume co quan trong hay khong thay vi ap dat
nhi phan thap/cao nhu ban goc).

Entry/exit: dung LAI CHINH XAC simulate_fade() cua G2-PnL (fade tai close bar pha, SL=2xATR,
chot khi dao chieu xac nhan hoac het 5 bar - day la thiet ke TOT NHAT da tim duoc trong 4
bien the da thu, xem Nhom O2). Target nhi phan: net PnL (da tru spread $0.24) > 0.

Feature set (CHI dung feature bat nguon tu co che da Confirmed, KHONG them feature tuy y de
kiem soat rui ro overfit - dung canh bao explicit trong domain-vat-chat.md):
  1. volume_pct   - percentile rank cua tick_volume tai bar pha (thay cho nhi phan thap/cao
                     cua G2 goc - de model tu hoc nguong, khong ap dat median cung nhac).
  2. atr_pct       - percentile rank cua ATR(14) tai bar pha (C1/C2 - volatility regime).
  3. dist_round10  - khoang cach ($ tuyet doi) tu gia swing den boi so $10 gan nhat (E4).
  4. vol_zscore_pre- z-score trung binh tick_volume cua 3 bar TRUOC bar pha, so voi rolling
                     mean/std 100-bar (E3 - tin hieu canh bao som, dung LAG khong dung dong
                     thoi de tranh look-ahead).
  5. hour_of_day   - gio UTC (0-23) cua bar pha (proxy cho A1/A3 session - de model tu hoc
                     gio nao quan trong thay vi ap dat cua so overlap cung nhac).

Chia train/test: CHRONOLOGICAL (khong random shuffle) - 70% dau (theo thoi gian) = train,
30% cuoi = test/out-of-sample. Bat buoc vi day la du lieu time-series, shuffle se gay
look-ahead/leakage gia tao ket qua dep gia.

Model: test CA 2 mo hinh, bao cao CA 2 (khong chon cai dep hon sau khi thay ket qua):
  (a) Logistic Regression (baseline don gian, it bac tu do, it rui ro overfit nhat)
  (b) Random Forest (bat duoc tuong tac phi tuyen giua cac feature, nhieu bac tu do hon)

Tieu chi thanh cong (dinh nghia TRUOC khi chay): tren TAP TEST (out-of-sample, chua tung
dung de huan luyen) - tap con duoc model du doan XAC SUAT > 0.5 (nguong mac dinh, KHONG tu
chinh sau khi thay ket qua) phai co PnL rong trung binh DUONG CO Y NGHIA (permutation test,
N=20000, cung convention du an) DE duoc coi la "co gia tri". Doi chieu voi baseline: PnL
trung binh CUA CHINH TAP TEST (khong loc) de biet model co dong gop gi hon random khong.
"""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swing_utils import find_fractals, broken_at

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
REVERSAL_WINDOW = 5
ATR_PERIOD = 14
SL_MULT = 2.0
LIVE_SPREAD_DOLLAR = 0.24
RANDOM_SEED = 42
N_PERMUTATION = 20000
TRAIN_FRAC = 0.70
ROLLING_VOL_WINDOW = 100


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def permutation_p(pnls, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    pnls = np.array(pnls)
    if len(pnls) == 0:
        return np.nan
    real_sum = pnls.sum()
    abs_vals = np.abs(pnls)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(pnls)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)

    high = df["high"].values
    low = df["low"].values
    close = df["close"].values
    tick_volume = df["tick_volume"].values
    time_arr = df["time"].values
    n = len(df)
    atr = compute_atr(high, low, close, ATR_PERIOD)

    # rolling stats cho vol_zscore_pre (dung shift de tranh look-ahead - da tinh o buoc sau)
    vol_series = pd.Series(tick_volume)
    roll_mean = vol_series.rolling(ROLLING_VOL_WINDOW).mean().values
    roll_std = vol_series.rolling(ROLLING_VOL_WINDOW).std().values

    # percentile rank toan mau (dung cho volume_pct, atr_pct) - tinh 1 lan, khong rolling
    # (giu don gian, nhat quan voi cach E1/E4/G2 goc da dung percentile/threshold toan mau)
    vol_rank = pd.Series(tick_volume).rank(pct=True).values
    atr_rank = pd.Series(atr).rank(pct=True).values

    is_sh, is_sl = find_fractals(high, low)
    sh_idx = np.where(is_sh)[0]
    sl_idx = np.where(is_sl)[0]

    def collect_breaks(swing_idx, price_arr, direction):
        breaks = []
        for i, p in zip(swing_idx, price_arr):
            b = broken_at(i, p, direction, close)
            if b < n:
                breaks.append((i, p, b, direction))
        return breaks

    sh_breaks = collect_breaks(sh_idx, high[sh_idx], "high")
    sl_breaks = collect_breaks(sl_idx, low[sl_idx], "low")
    all_breaks = sh_breaks + sl_breaks
    print(f"Tong so su kien pha: {len(all_breaks)}")

    def simulate_fade(break_bar, price, direction, atr_val):
        if break_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        fade_dir = -1 if direction == "high" else 1
        entry_price = close[break_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - fade_dir * sl_dist
        window_end = min(break_bar + REVERSAL_WINDOW, n - 1)
        for j in range(break_bar + 1, window_end + 1):
            if fade_dir == 1:
                if low[j] <= sl_price:
                    return sl_price - entry_price
            else:
                if high[j] >= sl_price:
                    return entry_price - sl_price
            reversed_now = (close[j] < price) if direction == "high" else (close[j] > price)
            if reversed_now:
                return (close[j] - entry_price) * fade_dir
        exit_price = close[window_end]
        return (exit_price - entry_price) * fade_dir

    rows = []
    for i, p, b, direction in all_breaks:
        if atr[b] <= 0 or np.isnan(atr[b]) or np.isnan(roll_mean[b]) or np.isnan(roll_std[b]) or roll_std[b] == 0:
            continue
        pnl = simulate_fade(b, p, direction, atr[b])
        if pnl is None:
            continue
        pre_start = max(0, b - 3)
        vol_zscore_pre = (tick_volume[pre_start:b].mean() - roll_mean[b]) / roll_std[b] if b > pre_start else np.nan
        nearest10 = round(p / 10.0) * 10.0
        dist_round10 = abs(p - nearest10)
        hour_of_day = pd.Timestamp(time_arr[b]).hour
        net_pnl = pnl - LIVE_SPREAD_DOLLAR
        rows.append({
            "time": time_arr[b],
            "volume_pct": vol_rank[b],
            "atr_pct": atr_rank[b],
            "dist_round10": dist_round10,
            "vol_zscore_pre": vol_zscore_pre,
            "hour_of_day": hour_of_day,
            "net_pnl": net_pnl,
            "target": int(net_pnl > 0),
        })

    data = pd.DataFrame(rows).dropna().sort_values("time").reset_index(drop=True)
    print(f"So su kien co du lieu feature day du: {len(data)}")
    print(f"Base rate (target=1, tuc net_pnl>0): {data['target'].mean():.4f}")
    print(f"Baseline PnL rong TB (toan mau, khong loc): ${data['net_pnl'].mean():+.4f}")
    print()

    split_idx = int(len(data) * TRAIN_FRAC)
    train = data.iloc[:split_idx]
    test = data.iloc[split_idx:]
    print(f"Train: n={len(train)} ({train['time'].min()} -> {train['time'].max()})")
    print(f"Test:  n={len(test)} ({test['time'].min()} -> {test['time'].max()})")
    print(f"Baseline PnL rong TB TREN TAP TEST (khong loc, doi chieu cong bang): "
          f"${test['net_pnl'].mean():+.4f}")
    print()

    features = ["volume_pct", "atr_pct", "dist_round10", "vol_zscore_pre", "hour_of_day"]
    X_train, y_train = train[features].values, train["target"].values
    X_test = test[features].values

    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler

    scaler = StandardScaler().fit(X_train)
    X_train_s = scaler.transform(X_train)
    X_test_s = scaler.transform(X_test)

    logit = LogisticRegression(random_state=RANDOM_SEED, max_iter=1000)
    logit.fit(X_train_s, y_train)

    rf = RandomForestClassifier(n_estimators=300, max_depth=4, min_samples_leaf=30,
                                 random_state=RANDOM_SEED, n_jobs=-1)
    rf.fit(X_train, y_train)  # RF khong can scale

    for name, model, X_t in [("Logistic Regression", logit, X_test_s), ("Random Forest", rf, X_test)]:
        proba = model.predict_proba(X_t)[:, 1]
        pred_positive = proba > 0.5
        n_pos = pred_positive.sum()
        print(f"=== {name} ===")
        if hasattr(model, "coef_"):
            print("  He so (chuan hoa):", dict(zip(features, np.round(model.coef_[0], 3))))
        else:
            print("  Feature importance:", dict(zip(features, np.round(model.feature_importances_, 3))))
        print(f"  Tap test du doan POSITIVE (proba>0.5): n={n_pos} ({100*n_pos/len(test):.1f}% cua test)")
        if n_pos >= 5:
            pnl_pos = test.loc[pred_positive, "net_pnl"].values
            p_perm = permutation_p(pnl_pos)
            print(f"  PnL rong TB (tap duoc du doan positive)=${pnl_pos.mean():+.4f}, "
                  f"win={100*(pnl_pos>0).mean():.1f}%, permutation p(>0)={p_perm:.4f}")
        else:
            print(f"  QUA IT su kien duoc du doan positive (n={n_pos}) - khong du de test co y nghia")
        print()

    print("=" * 90)
    print("GHI CHU: tieu chi thanh cong da dat truoc - tap duoc du doan positive tren TAP TEST")
    print("phai co PnL rong TB DUONG va permutation p<0.05 thi moi coi la 'co gia tri'.")
    print("=" * 90)


if __name__ == "__main__":
    main()
