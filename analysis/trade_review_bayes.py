"""trade_review_bayes.py — lop Bayesian cho rollup (them 2026-07-13, thiet ke qua market-truth).

MUC DICH (doc ky): KHONG du doan/tim edge (Nhom P/R da FAIL — do la du doan). Day la Beta-Binomial
posterior cho WIN-RATE tu trade_journal.csv, kem credible interval — de CAP NHAT NIEM TIN + PHOI BAY
do BAT DINH mot cach trung thuc o n nho. No ma hoa thang "1 lenh != bang chung": CI se rat RONG khi n nho.
CANH BAO: win-rate != edge (R:R bat doi xung) — dung ket luan edge tu rieng cai nay; xem note cuoi.
Stdlib only (random.gammavariate de sample Beta). Chay: python3 analysis/trade_review_bayes.py
"""
import csv, random
random.seed(42)  # reproducible

def beta_summary(wins, losses, a0=1.0, b0=1.0, N=200000):
    a, b = a0 + wins, b0 + losses
    s = []
    for _ in range(N):
        x = random.gammavariate(a, 1.0); y = random.gammavariate(b, 1.0)
        s.append(x / (x + y))
    s.sort()
    mean = a / (a + b)
    return mean, s[int(0.05*N)], s[int(0.95*N)], sum(1 for v in s if v > 0.5)/N

def win_of(r):
    try: return float(r["realized_r_multiple"].replace("+","").strip()) > 0
    except Exception: return None

rows = list(csv.DictReader(open("trade_journal.csv", encoding="utf-8")))
res = [(r["trade_id"], win_of(r), r.get("regime_tag","?"),
        r["realized_r_multiple"], r["realized_pnl_dollars"]) for r in rows]
W = sum(1 for _,w,_,_,_ in res if w is True)
L = sum(1 for _,w,_,_,_ in res if w is False)
rs = []
for _,_,_,rm,_ in res:
    try: rs.append(float(rm.replace("+","").strip()))
    except Exception: pass
meanR = sum(rs)/len(rs) if rs else float("nan")

m, lo, hi, pgt = beta_summary(W, L)
print(f"### [Bayesian layer — trade_review_bayes.py] n={W+L} (W={W} L={L}), prior Beta(1,1)")
print(f"- **Posterior win-rate:** mean **{m:.2f}**, 90% CI **[{lo:.2f}, {hi:.2f}]** — CI RONG = chua ket luan duoc gi (dung nhu ky vong o n nho).")
print(f"- P(win-rate > 0.5) = {pgt:.0%} — 'co ve tot hon coin flip' nhung KHONG phai bang chung edge.")
print(f"- Mean R quan sat = +{meanR:.2f}R (n={len(rs)}). O n nay KHONG tinh CI expectancy dang tin (2 diem) — de danh khi n lon.")
# by regime
from collections import defaultdict
byreg = defaultdict(lambda:[0,0])
for _,w,reg,_,_ in res:
    if w is True: byreg[reg][0]+=1
    elif w is False: byreg[reg][1]+=1
print("- Theo regime:", {k:f"{v[0]}W/{v[1]}L" for k,v in byreg.items()})
print("- **DIEN GIAI:** 2/2 thang tho -> nhung posterior noi rang khoang tin cay win-rate that su van trai rong; dung update niem tin 'co edge' tren n=2. win-rate != edge; can expectancy R-based khi n~30+.")
