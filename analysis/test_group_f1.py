"""F1 (hypotheses_to_test.md): sau cu soc giam gia manh, bien dong N ky sau co cao hon
sau cu soc tang gia manh cung do lon tuyet doi hay khong (bat doi xung loss aversion /
leverage effect).

NGUONG DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- Du lieu: D1 (data/xauusd_d1.csv, KHONG loc vi da xac nhan sach toan bo 2014-2026 -
  xem rule_corrections.md) - mo rong TRUC TIEP tu C2 nen dung dung du lieu C2 da dung
  (D1), khong dung H1, de so sanh duoc.
- Nguong soc: k=2 std, cong thuc Y HET C2: threshold = 2 * ret.std() (ret la log-return
  D1 CO DAU, khong phai |return|) - lay tu analysis/test_group_a_c.py dong 152.
- Nhom soc am: ret <= -threshold. Nhom soc duong: ret >= +threshold.
- Metric: |return| trung binh N ky SAU cu soc, N=1,3,5,10 (giong het C2).
- Kiem dinh: so sanh CHEO 2 nhom (soc am vs soc duong) - Welch t-test + Mann-Whitney
  2 phia, KHONG phai so voi baseline toan mau (khac C2 - C2 so voi baseline, F1 so
  sanh 2 nhom cheo nhau vi day la cau hoi bat doi xung).
- CAVEAT BAT BUOC ghi lai trong ket luan (khong tu dien giai qua tay): leverage effect
  (bat doi xung bien dong sau cu soc am/duong) trong tai chinh hoc thuat thuong duoc
  giai thich chinh bang DON BAY TAI CHINH va volatility feedback, KHONG chi bang loss
  aversion tam ly - neu F1 co ket qua ung ho, KHONG the ket luan chac chan nguyen nhan
  la tam ly (khong phan biet duoc 2 co che chi bang du lieu gia).

Chay: python test_group_f1.py > ../analysis/results_group_f1.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SHOCK_STD_MULT = 2
N_LIST = [1, 3, 5, 10]


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_d1.csv", parse_dates=["time"])
    df = df.sort_values("time").reset_index(drop=True)
    df["ret"] = np.log(df["close"]).diff()
    df = df.dropna(subset=["ret"]).reset_index(drop=True)

    ret = df["ret"].values
    threshold = SHOCK_STD_MULT * ret.std()
    print(f"So quan sat D1: {len(ret)}, nguong soc (2*std(ret), Y HET C2): {threshold:.5f}")

    neg_shock_idx = np.where(ret <= -threshold)[0]
    pos_shock_idx = np.where(ret >= threshold)[0]
    print(f"So cu soc am (ret <= -{threshold:.5f}): {len(neg_shock_idx)}")
    print(f"So cu soc duong (ret >= +{threshold:.5f}): {len(pos_shock_idx)}")

    abs_ret = np.abs(ret)

    section("F1 - So sanh |return| trung binh N ky sau soc AM vs soc DUONG")
    for N in N_LIST:
        neg_vals = []
        for idx in neg_shock_idx:
            window = abs_ret[idx + 1: idx + 1 + N]
            if len(window) == N:
                neg_vals.append(window.mean())
        pos_vals = []
        for idx in pos_shock_idx:
            window = abs_ret[idx + 1: idx + 1 + N]
            if len(window) == N:
                pos_vals.append(window.mean())
        neg_vals = np.array(neg_vals)
        pos_vals = np.array(pos_vals)

        t_stat, t_p = stats.ttest_ind(neg_vals, pos_vals, equal_var=False)
        u_stat, u_p = stats.mannwhitneyu(neg_vals, pos_vals, alternative="two-sided")

        print(f"\nN={N}: n_neg={len(neg_vals)}, n_pos={len(pos_vals)}")
        print(f"  |return| TB N ky sau soc AM:    {neg_vals.mean():.5f}")
        print(f"  |return| TB N ky sau soc DUONG: {pos_vals.mean():.5f}")
        print(f"  Ty le (am/duong): {neg_vals.mean()/pos_vals.mean():.3f}x")
        print(f"  Welch t-test (2 phia): t={t_stat:.3f}, p={t_p:.3e}")
        print(f"  Mann-Whitney (2 phia): U={u_stat:.0f}, p={u_p:.3e}")

    section("CAVEAT BAT BUOC")
    print("Ket qua o tren (neu co) CHI cho biet co bat doi xung thong ke giua phan ung")
    print("sau cu soc am/duong hay khong. KHONG THE dung ket qua nay de ket luan nguyen")
    print("nhan la loss aversion (tam ly). Leverage effect (don bay tai chinh + volatility")
    print("feedback) la loi giai thich chinh thong trong tai chinh hoc thuat cho hien tuong")
    print("nay, va khong phan biet duoc voi loss aversion chi bang du lieu gia/return.")


if __name__ == "__main__":
    main()
