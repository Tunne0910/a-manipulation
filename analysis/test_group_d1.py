"""Test D1 (hypotheses_to_test.md): tuong quan gold quarterly return voi NHTW net-buying
so voi ETF flow (ca hai lay tu WGC, da co san trong data/wgc_demand_quarterly.csv - cot
'Central banks' va 'Etfs', khong can keo them).

D2 KHONG chay o day - can tieu chi phan loai quoc gia theo dia chinh tri (Proposed
trong definitions.md) truoc, chua co du lieu du tru vang theo quoc gia (chua tim duoc
nguon tai truc tiep), va chua co xac nhan tieu chi tu user - xem definitions.md.

Chay: python test_group_d1.py > ../analysis/results_group_d1.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main():
    gold = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    gold["date"] = pd.to_datetime(gold["time"], utc=True).dt.tz_localize(None).dt.normalize()
    gold["period"] = gold["date"].dt.to_period("Q")
    gold_q = gold.groupby("period")["close"].last().reset_index()
    gold_q["gold_qret_pct"] = gold_q["close"].pct_change() * 100

    wgc = pd.read_csv(DATA_DIR / "wgc_demand_quarterly.csv")

    def parse_q(s):
        q, yy = s.split(" '")
        return pd.Period(freq="Q", year=2000 + int(yy), quarter=int(q[1]))
    wgc["period"] = wgc["quarter"].apply(parse_q)

    m = wgc.merge(gold_q[["period", "gold_qret_pct"]], on="period", how="inner")
    m = m.dropna(subset=["gold_qret_pct"]).sort_values("period")

    section("D1 - Tuong quan mua rong NHTW vs ETF flow voi % thay doi gia vang theo quy")
    print(f"So quy: {len(m)} ({m['period'].min()} -> {m['period'].max()})")

    r_cb, p_cb = stats.pearsonr(m["Central banks"], m["gold_qret_pct"])
    rho_cb, prho_cb = stats.spearmanr(m["Central banks"], m["gold_qret_pct"])
    r_etf, p_etf = stats.pearsonr(m["Etfs"], m["gold_qret_pct"])
    rho_etf, prho_etf = stats.spearmanr(m["Etfs"], m["gold_qret_pct"])

    print(f"\ncorr(Central banks net buying, gold_qret_pct): Pearson r={r_cb:.3f} (p={p_cb:.3e}), "
          f"Spearman rho={rho_cb:.3f} (p={prho_cb:.3e})")
    print(f"corr(ETF flow, gold_qret_pct):                  Pearson r={r_etf:.3f} (p={p_etf:.3e}), "
          f"Spearman rho={rho_etf:.3f} (p={prho_etf:.3e})")
    print(f"\n|r_CB|={abs(r_cb):.3f} vs |r_ETF|={abs(r_etf):.3f} -> "
          f"{'CB nhay gia HON, TRAI voi gia thuyet goc' if abs(r_cb) > abs(r_etf) else 'ETF nhay gia hon, DUNG huong gia thuyet goc'}")

    print("\nGhi chu: gold_qret_pct la % thay doi CUNG QUY voi demand (dong thoi, khong phai do tre) - "
          "ca CB buying va ETF flow deu co the vua la nguyen nhan vua la ket qua cua bien dong gia trong "
          "cung 1 quy (dong thoi tinh, khong suy duoc chieu nhan qua tu day).")

    print("\nDu lieu quy (de doi chieu):")
    print(m[["quarter", "Central banks", "Etfs", "gold_qret_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
