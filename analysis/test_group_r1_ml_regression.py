"""
Nhom R1 (2026-07-05) - ML REGRESSION (khac han Nhom P dung classification nhi phan) - thu
nghiem cuoi cung truoc khi quyet dinh dung tim chien luoc H1 don le.

CHAN DOAN dan den thu nghiem nay (Nhom P, decision_log.md [2026-07-05]): classifier nhi
phan "PnL>0" toi uu SAI muc tieu khi payoff BAT DOI XUNG (thang nhieu lan/nho, thua it
lan/lon - da xac nhan qua G2-PnL/O2) - accuracy nhi phan khong tuong duong ky vong PnL
duong. Regression du doan TRUC TIEP do lon PnL (khong phai xac suat thang) moi la muc tieu
dung ve mat ly thuyet cho bai toan nay.

PRE-REGISTERED (dinh nghia TRUOC khi chay, giu nguyen tu Nhom P nhung doi bai toan):
- Universe, feature set (volume_pct/G2, atr_pct/C1, dist_round10/E4, vol_zscore_pre/E3,
  hour_of_day/A1-A3), entry/exit (simulate_fade cua G2-PnL/O2), chia chronological 70/30 -
  GIONG HET Nhom P, chi doi target tu binary sang continuous net_pnl.
- Model: Linear Regression (baseline) va Random Forest Regressor (bat tuong tac phi tuyen)
  - test CA 2, bao cao CA 2.
- Luat chon: KHONG co "threshold 0.5" tu nhien nhu classification - pre-register 4 muc
  chon TRUOC khi chay: (a) predicted_pnl > 0, (b) top 30% predicted_pnl cao nhat, (c) top
  20%, (d) top 10% - bao cao CA 4, KHONG chon dep nhat sau khi thay ket qua.
- Tieu chi thanh cong: it nhat 1 trong 4 muc chon, o it nhat 1 trong 2 model, cho PnL rong
  TB DUONG CO Y NGHIA (permutation p<0.05) TREN TAP TEST (out-of-sample).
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
QUANTILES = [0.30, 0.20, 0.10]  # top 30%, 20%, 10% - cong voi "predicted_pnl > 0"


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

    vol_series = pd.Series(tick_volume)
    roll_mean = vol_series.rolling(ROLLING_VOL_WINDOW).mean().values
    roll_std = vol_series.rolling(ROLLING_VOL_WINDOW).std().values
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
            "time": time_arr[b], "volume_pct": vol_rank[b], "atr_pct": atr_rank[b],
            "dist_round10": dist_round10, "vol_zscore_pre": vol_zscore_pre,
            "hour_of_day": hour_of_day, "net_pnl": net_pnl,
        })

    data = pd.DataFrame(rows).dropna().sort_values("time").reset_index(drop=True)
    print(f"So su kien: {len(data)}  |  Baseline PnL rong TB (toan mau): ${data['net_pnl'].mean():+.4f}")

    split_idx = int(len(data) * TRAIN_FRAC)
    train = data.iloc[:split_idx]
    test = data.iloc[split_idx:]
    print(f"Train: n={len(train)}  |  Test: n={len(test)}  "
          f"|  Baseline PnL rong TB tren test: ${test['net_pnl'].mean():+.4f}")
    print()

    features = ["volume_pct", "atr_pct", "dist_round10", "vol_zscore_pre", "hour_of_day"]
    X_train, y_train = train[features].values, train["net_pnl"].values
    X_test = test[features].values

    from sklearn.linear_model import LinearRegression
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler

    scaler = StandardScaler().fit(X_train)
    X_train_s = scaler.transform(X_train)
    X_test_s = scaler.transform(X_test)

    linreg = LinearRegression()
    linreg.fit(X_train_s, y_train)

    rf = RandomForestRegressor(n_estimators=300, max_depth=4, min_samples_leaf=30,
                                random_state=RANDOM_SEED, n_jobs=-1)
    rf.fit(X_train, y_train)

    any_success = False
    for name, model, X_t in [("Linear Regression", linreg, X_test_s), ("Random Forest Regressor", rf, X_test)]:
        pred = model.predict(X_t)
        print(f"=== {name} ===")
        if hasattr(model, "coef_"):
            print("  He so (chuan hoa):", dict(zip(features, np.round(model.coef_, 4))))
        else:
            print("  Feature importance:", dict(zip(features, np.round(model.feature_importances_, 3))))

        test_copy = test.copy()
        test_copy["pred"] = pred

        # (a) predicted_pnl > 0
        sub = test_copy[test_copy["pred"] > 0]
        if len(sub) >= 5:
            p_perm = permutation_p(sub["net_pnl"].values)
            flag = " <-- THANH CONG" if p_perm < 0.05 and sub["net_pnl"].mean() > 0 else ""
            print(f"  (a) predicted_pnl>0: n={len(sub)} ({100*len(sub)/len(test):.1f}% test)  "
                  f"PnL rong TB=${sub['net_pnl'].mean():+.4f}  p={p_perm:.4f}{flag}")
            if flag:
                any_success = True
        else:
            print(f"  (a) predicted_pnl>0: n={len(sub)} qua it")

        for q in QUANTILES:
            k = max(5, int(len(test_copy) * q))
            top = test_copy.nlargest(k, "pred")
            p_perm = permutation_p(top["net_pnl"].values)
            flag = " <-- THANH CONG" if p_perm < 0.05 and top["net_pnl"].mean() > 0 else ""
            print(f"  (top {int(q*100)}%): n={len(top)}  PnL rong TB=${top['net_pnl'].mean():+.4f}  "
                  f"p={p_perm:.4f}{flag}")
            if flag:
                any_success = True
        print()

    print("=" * 90)
    print(f"KET LUAN: {'CO IT NHAT 1 TO HOP DAT TIEU CHI THANH CONG' if any_success else 'KHONG TO HOP NAO DAT TIEU CHI THANH CONG DA DAT TRUOC'}")
    print("=" * 90)


if __name__ == "__main__":
    main()
