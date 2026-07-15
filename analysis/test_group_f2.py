"""F2 (hypotheses_to_test.md): sau 1 chuoi return cung dau lien tiep (streak), tick
volume ky ke tiep co cao hon baseline toan mau hay khong (herding/FOMO).

NGUONG DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- Du lieu: H1 da loc >=2017-02-27 (data/xauusd_h1.csv), dung quy uoc cu.
- Do dai streak: N=3,4,5 - CA 3 deu test rieng va bao cao (khong chon 1 cai dep hon).
- Dinh nghia "streak dai N": N bar LIEN TIEP co sign(return) giong het nhau (dung 1
  trong 2 dau, khong tinh return=0 la mot dau rieng - return=0 hiem/khong co voi du
  lieu gia lien tuc nen bo qua truong hop nay).
- CHONG DEM TRUNG: chi tinh la 1 "su kien streak dai N" tai bar i NEU N bar
  [i-N+1..i] cung dau VA bar (i-N) KHONG cung dau voi streak (hoac khong ton tai) -
  tuc chi dem lan DAU TIEN streak dat toi do dai N, khong dem lai moi bar cua 1
  streak dai hon N (vi du streak dai 7 se chi tao 1 su kien cho N=3, khong phai 5).
- Metric: tick_volume tai bar i+1 (bar NGAY SAU khi streak dat do dai N).
- Baseline: tick_volume trung binh TOAN MAU (full-sample mean, giong C2 dung baseline
  toan mau).
- Kiem dinh: one-sample t-test (so sanh mean cua nhom su kien voi baseline) + Wilcoxon
  signed-rank (tren hieu so voi baseline) - giong cau truc C2 da dung.

Chay: python test_group_f2.py > ../analysis/results_group_f2.txt
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CUTOFF = pd.Timestamp("2017-02-27", tz="UTC")
STREAK_LENGTHS = [3, 4, 5]


def section(title):
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def main():
    df = pd.read_csv(DATA_DIR / "xauusd_h1.csv", parse_dates=["time"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df[df["time"] >= CUTOFF].reset_index(drop=True)
    df["ret"] = np.log(df["close"]).diff()
    df = df.dropna(subset=["ret"]).reset_index(drop=True)

    sign = np.sign(df["ret"].values)
    tick_volume = df["tick_volume"].values
    n = len(df)
    baseline_mean = tick_volume.mean()

    print(f"So bar H1 (da loc >=2017-02-27, sau khi bo return dau NaN): {n}")
    print(f"tick_volume baseline (toan mau): mean={baseline_mean:.1f}")
    print(f"Phan bo dau return: +{(sign>0).sum()}, -{(sign<0).sum()}, 0:{(sign==0).sum()}")

    section("F2 - Tick volume sau streak N ky cung dau (lan dau tien dat do dai N)")
    for N in STREAK_LENGTHS:
        event_volumes = []
        for i in range(N - 1, n - 1):  # -1 vi can bar i+1
            window = sign[i - N + 1: i + 1]
            if np.all(window == window[0]) and window[0] != 0:
                # chong dem trung: bar (i-N) khong duoc cung dau (hoac khong ton tai)
                if i - N < 0 or sign[i - N] != window[0]:
                    event_volumes.append(tick_volume[i + 1])
        event_volumes = np.array(event_volumes)
        if len(event_volumes) == 0:
            print(f"\nN={N}: khong co su kien nao, bo qua.")
            continue

        t_stat, t_p = stats.ttest_1samp(event_volumes, baseline_mean, alternative="two-sided")
        w_stat, w_p = stats.wilcoxon(event_volumes - baseline_mean, alternative="two-sided")

        print(f"\nN={N}: so su kien streak (lan dau dat do dai {N}): {len(event_volumes)}")
        print(f"  tick_volume TB tai bar sau streak: {event_volumes.mean():.1f} "
              f"({event_volumes.mean()/baseline_mean:.3f}x baseline)")
        print(f"  One-sample t-test (2 phia, vs baseline={baseline_mean:.1f}): t={t_stat:.3f}, p={t_p:.3e}")
        print(f"  Wilcoxon signed-rank (2 phia): p={w_p:.3e}")


if __name__ == "__main__":
    main()
