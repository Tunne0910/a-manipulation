"""Permutation test chuan cho pipeline backtest (phase8b_next_steps.md muc 3).

Phuong phap (COPY dung logic Cowork da dung trong phase7_8_backtest_results.md muc 5a,
de nhat quan - khong tu doi cach lam):
- Trich profit tung lenh "out" (deal dong lenh, co P&L thuc) tu report .htm goc.
- Giu nguyen DO LON |profit| tung lenh (vi SL/TP co gian theo ATR tai thoi diem vao
  lenh, khong co dinh giua cac lenh).
- Gan lai dau +/- ngau nhien 50/50 cho tung lenh, lap lai N_PERMUTATIONS lan (mac dinh
  20000, >= nguong 10000 da yeu cau), tinh tong loi nhuan moi lan.
- p-value MOT PHIA = ty le cac lan hoan vi co tong loi nhuan ngau nhien >= tong loi
  nhuan THAT (kiem dinh "chien luoc co lam tot hon coin-flip 50/50 khong").

Dung cho MOI ket qua backtest tu gio tro di - khong bao cao Sharpe/PF/Net Profit ma
thieu p-value nay (working_rules.md + phase8b_next_steps.md muc 3).

Chay truc tiep: python permutation_test.py <duong_dan_report.htm> [n_permutations]
Hoac import ham extract_deal_profits() / permutation_test() tu script khac.
"""
import re
import sys
import numpy as np
from pathlib import Path

DEFAULT_N_PERMUTATIONS = 20000
RANDOM_SEED = 42


def extract_deal_profits(htm_path):
    """Doc report .htm (UTF-16), tra ve list profit cua tung lenh 'out' (dong lenh)."""
    content = Path(htm_path).read_text(encoding="utf-16", errors="ignore")
    # moi dong deal: <tr...><td>time</td><td>#</td><td>symbol</td><td>type</td>
    # <td>direction</td><td>volume</td><td>price</td><td>order</td><td>commission</td>
    # <td>swap</td><td>profit</td><td>balance</td><td>comment</td></tr>
    row_pattern = re.compile(
        r"<tr[^>]*><td>[\d.: ]+</td><td>\d+</td><td>\w+</td><td>(buy|sell)</td>"
        r"<td>(in|out)</td><td>[\d.]+</td><td>[\d.]+</td><td>\d+</td>"
        r"<td>([-\d.]+)</td><td>([-\d.]+)</td><td>([-\d.]+)</td><td>[\d., ]+</td>"
    )
    profits = []
    for m in row_pattern.finditer(content):
        direction = m.group(2)
        profit = float(m.group(5))
        if direction == "out":
            profits.append(profit)
    return profits


def permutation_test(profits, n_permutations=DEFAULT_N_PERMUTATIONS, seed=RANDOM_SEED):
    """Tra ve (real_total, p_value_one_sided, null_5pct, null_95pct)."""
    profits = np.array(profits, dtype=float)
    abs_profits = np.abs(profits)
    real_total = profits.sum()

    rng = np.random.default_rng(seed)
    n = len(profits)
    signs = rng.choice([-1, 1], size=(n_permutations, n))
    null_totals = (signs * abs_profits).sum(axis=1)

    p_value = (null_totals >= real_total).mean()
    p5, p95 = np.percentile(null_totals, [5, 95])
    return real_total, p_value, p5, p95


def run_on_report(htm_path, n_permutations=DEFAULT_N_PERMUTATIONS):
    profits = extract_deal_profits(htm_path)
    if len(profits) == 0:
        print(f"CANH BAO: khong trich duoc lenh nao tu {htm_path}")
        return None
    real_total, p_value, p5, p95 = permutation_test(profits, n_permutations)
    result = {
        "report": str(htm_path),
        "n_trades": len(profits),
        "real_total": round(real_total, 2),
        "p_value": round(p_value, 4),
        "null_p5": round(p5, 2),
        "null_p95": round(p95, 2),
        "n_permutations": n_permutations,
    }
    return result


if __name__ == "__main__":
    htm_path = sys.argv[1]
    n_perm = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_N_PERMUTATIONS
    r = run_on_report(htm_path, n_perm)
    print(r)
