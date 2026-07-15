"""Nhom W1 - danh gia lai R rong duoi chi phi thuc thi BINGX thay vi Exness Standard.

BOI CANH (2026-07-12): Nhom W1 (cascade confluence Layer1+Layer2+Layer3, xem
test_group_w1_cascade_confluence.py) la candidate "Unknown/Promising" DUY NHAT con
mo trong toan bo du an - R gop cai thien dung huong (+0.0231R so voi +0.0180R don
le) nhung R rong Standard van AM (-0.0067R, tot nhat tung thay nhung chua hoa von)
va p=0.182 khong dat y nghia o co mau nho (n=1014). Mduc hoi: neu doi sang thuc thi
BingX (granularity min hon, fee/funding THAT da verify - xem bingx_execution_research.md
muc 4/5, analysis/bingx_cost_gate.py) thi R rong co doi khong?

PHUONG PHAP: giu NGUYEN 100% logic phat hien tin hieu cua test_group_w1 (copy verbatim
Layer1/Layer2/Layer3 + simulate_fade_R) - KHONG doi nguong/tham so nao, chi doi CONG THUC
CHI PHI ap dung SAU KHI da co tap trade giong het. Doi voi moi trade, thay:
    R_rong_Standard = R_gop - (0.24 / sl_distance)                    [cong thuc goc]
bang:
    R_rong_BingX    = R_gop - (fee_R + funding_R + spread_slippage_R)  [muc 8a bingx_execution_research.md]
    fee_R     = fee_pct_roundtrip x (entry_price / sl_distance)
    funding_R = so_ky_funding_da_cheo_qua x funding_rate_per_period x (entry_price / sl_distance)
        so_ky_funding: dem so lan cheo moc UTC 4h (00/04/08/12/16/20h) giua entry_time
        va exit_time cua TUNG trade. Gia dinh moc funding co dinh 4h tu 00:00 UTC (chuan
        pho bien perpetual, CHUA tu verify rieng anchor that cua BingX qua nextFundingTime).
    spread_slippage_R: 2 kich ban - placeholder 0.05R [CHUA XAC NHAN] tu bingx_cost_gate.py,
        VA so THAT tu data/bingx_gold_samples.csv (n con rat nho, RAT SO BO, chi de xem
        do nhay, KHONG dung de ket luan chac chan).

Chay CA 2 kich ban fee (promo=0% con hieu luc toi 2026-07-31, vs standard 0.10%) x
CA 2 kich ban funding (expected=median that, conservative=P95 that) x 2 kich ban spread
(placeholder vs sampler-that) = 8 to hop, de khong chon 1 con so lac quan roi bao cao rieng le.

KIEM CHUNG: script nay PHAI tai tao dung R gop + R rong Standard cua
test_group_w1_cascade_confluence.py (results_group_w1_cascade_confluence.txt) truoc
khi tin bat ky so BingX nao - neu lech, dung lai, khong bao cao tiep.
"""
import numpy as np
import pandas as pd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from bingx_cost_gate import (
    FEE_PCT_ROUNDTRIP_STANDARD, FEE_PCT_ROUNDTRIP_PROMO,
    FUNDING_PERIODS_PER_DAY, FUNDING_RATE_PER_PERIOD, SPREAD_SLIPPAGE_R,
)

DATA_DIR = Path(__file__).parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
ATR_PERIOD = 14
SL_MULT = 2.0
REVERSAL_WINDOW = 5
QUINTILE = 0.20
VOL_ROLLING = 100
N_PERMUTATION = 2000
RANDOM_SEED = 42
STANDARD_COST_USD = 0.24


def compute_atr(high, low, close, period):
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    return pd.Series(tr).rolling(period).mean().values


def permutation_p_mean(vals, n_perm=N_PERMUTATION, seed=RANDOM_SEED):
    vals = np.array(vals)
    real_sum = vals.sum()
    abs_vals = np.abs(vals)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1, 1], size=(n_perm, len(vals)))
    random_sums = (signs * abs_vals).sum(axis=1)
    return (random_sums >= real_sum).mean()


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    vol = df["tick_volume"].values
    hour = df["time"].dt.hour.values
    times = df["time"]
    n = len(df)
    atr = compute_atr(h, l, c, ATR_PERIOD)
    total_range = h - l
    valid_range = total_range > 1e-9
    upper_wick = h - np.maximum(o, c)
    lower_wick = np.minimum(o, c) - l
    wick_down = np.where(valid_range, lower_wick / np.where(valid_range, total_range, 1), np.nan)

    layer1 = (hour >= 12) & (hour < 16)

    vol_rank_roll = pd.Series(vol).rolling(VOL_ROLLING).apply(
        lambda x: (x[-1] >= np.quantile(x, 0.8)), raw=True).fillna(0).astype(bool).values
    layer2 = np.zeros(n, dtype=bool)
    for k in [1, 2, 3]:
        layer2 |= np.roll(vol_rank_roll, k)
    layer2[:VOL_ROLLING + 3] = False

    q_down_thresh = np.nanquantile(wick_down[valid_range], 1 - QUINTILE)
    layer3 = valid_range & ~np.isnan(wick_down) & (wick_down >= q_down_thresh) & (atr > 0) & ~np.isnan(atr)

    def simulate_fade(entry_bar, atr_val):
        if entry_bar + 1 >= n or atr_val <= 0 or np.isnan(atr_val):
            return None
        entry_price = c[entry_bar]
        sl_dist = SL_MULT * atr_val
        sl_price = entry_price - sl_dist
        window_end = min(entry_bar + REVERSAL_WINDOW, n - 1)
        for j in range(entry_bar + 1, window_end + 1):
            if l[j] <= sl_price:
                return dict(R=-1.0, sl_dist=sl_dist, entry_price=entry_price,
                            entry_bar=entry_bar, exit_bar=j)
        exit_price = c[window_end]
        return dict(R=(exit_price - entry_price) / sl_dist, sl_dist=sl_dist,
                    entry_price=entry_price, entry_bar=entry_bar, exit_bar=window_end)

    def funding_periods_crossed(entry_bar, exit_bar):
        t_entry = times.iloc[entry_bar]
        t_exit = times.iloc[exit_bar]
        h_entry = t_entry.value // (3600 * 10**9)
        h_exit = t_exit.value // (3600 * 10**9)
        return int(h_exit // 4) - int(h_entry // 4)

    def eval_subset(mask, label):
        idx = np.where(mask)[0]
        trades = []
        next_allowed = 0
        for i in idx:
            if i < next_allowed:
                continue
            t = simulate_fade(i, atr[i])
            if t is not None:
                t["funding_periods"] = funding_periods_crossed(t["entry_bar"], t["exit_bar"])
                trades.append(t)
                next_allowed = i + REVERSAL_WINDOW + 1
        if len(trades) < 5:
            print(f"{label}: n={len(trades)} qua it de ket luan")
            return

        Rs = np.array([t["R"] for t in trades])
        sls = np.array([t["sl_dist"] for t in trades])
        prices = np.array([t["entry_price"] for t in trades])
        periods = np.array([t["funding_periods"] for t in trades])

        p_gross = permutation_p_mean(Rs)
        print(f"\n{label}: n(sau decluster)={len(Rs)}  R gop={Rs.mean():+.4f}R  "
              f"win={100*(Rs>0).mean():.1f}%  p(gop>0)={p_gross:.4f}")

        Rn_std = Rs - STANDARD_COST_USD / sls
        pn_std = permutation_p_mean(Rn_std)
        print(f"    R rong [Standard (Observed, $0.24)]={Rn_std.mean():+.4f}R  p(rong>0)={pn_std:.4f}  <- doi chieu voi ket qua goc")

        price_per_R = prices / sls
        print(f"    (price/sl_distance trung binh={price_per_R.mean():.1f}, "
              f"so ky funding/trade trung binh={periods.mean():.2f}, toi da={periods.max()})")

        spread_scenarios = [("placeholder 0.05R", np.full_like(price_per_R, SPREAD_SLIPPAGE_R))]
        samples_path = DATA_DIR / "bingx_gold_samples.csv"
        if samples_path.exists():
            samp = pd.read_csv(samples_path)
            n_samp = len(samp)
            if n_samp >= 3:
                spread_pct_real = samp["spread_pct"].mean()
                spread_scenarios.append(
                    (f"THAT n={n_samp} mau spread_pct={spread_pct_real:.6f}",
                     spread_pct_real * price_per_R))

        for promo_label, fee_pct in [("promo 0%", FEE_PCT_ROUNDTRIP_PROMO),
                                       ("het promo taker 0.10%", FEE_PCT_ROUNDTRIP_STANDARD)]:
            fee_R = fee_pct * price_per_R
            for fund_label, fund_rate in FUNDING_RATE_PER_PERIOD.items():
                funding_R = periods * fund_rate * price_per_R
                for spread_label, spread_R in spread_scenarios:
                    cost_R_bingx = fee_R + funding_R + spread_R
                    Rn_bingx = Rs - cost_R_bingx
                    pn_bingx = permutation_p_mean(Rn_bingx)
                    print(f"    R rong [BingX fee={promo_label} funding={fund_label} spread={spread_label}]="
                          f"{Rn_bingx.mean():+.4f}R p(rong>0)={pn_bingx:.4f} "
                          f"(cost_R tb={cost_R_bingx.mean():.4f}=fee{fee_R.mean():.4f}+fund{funding_R.mean():.4f}+spr{spread_R.mean():.4f})")

    print("=== Nhom W1: Exness Standard (goc) vs BingX (moi, so THAT) ===")
    eval_subset(layer3, "wick_ratio_down DON LE")
    eval_subset(layer3 & layer1, "wick_ratio_down + Layer1 (overlap)")
    eval_subset(layer3 & layer2, "wick_ratio_down + Layer2 (sau volume spike)")
    eval_subset(layer3 & layer1 & layer2, "CASCADE DAY DU (Layer1+Layer2+Layer3)")


if __name__ == "__main__":
    main()
