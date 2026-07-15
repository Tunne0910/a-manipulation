"""Module dung chung cho swing high/low fractal + broken_at logic - TRICH XUAT NGUYEN
VAN tu analysis/test_group_e1.py (khong doi dinh nghia) de G1/G2 tai su dung, tranh
lech dinh nghia "swing"/"broken" so voi E1 goc.

Nguon: analysis/test_group_e1.py, ham find_fractals() va broken_at() (dinh nghia trong
main() o ban goc, tach ra day de import duoc).

Hang so (Y HET E1, khong doi):
- FRACTAL_WING = 2 (fractal 5-bar chuan)
- MIN_AGE_BARS = 20 (swing phai >=20 bar tuoi truoc khi test revisit)
"""
import numpy as np

FRACTAL_WING = 2
MIN_AGE_BARS = 20


def find_fractals(high, low):
    """Nguyen van logic tu test_group_e1.py find_fractals(), nhan truc tiep mang
    high/low (numpy array) thay vi dataframe de linh hoat hon khi tai su dung."""
    n = len(high)
    is_swing_high = np.zeros(n, dtype=bool)
    is_swing_low = np.zeros(n, dtype=bool)
    w = FRACTAL_WING
    for i in range(w, n - w):
        window_h = high[i - w:i + w + 1]
        window_l = low[i - w:i + w + 1]
        if high[i] == window_h.max() and (window_h == high[i]).sum() == 1:
            is_swing_high[i] = True
        if low[i] == window_l.min() and (window_l == low[i]).sum() == 1:
            is_swing_low[i] = True
    return is_swing_high, is_swing_low


def broken_at(idx, price, direction, close):
    """Nguyen van logic broken_at() long trong main() cua test_group_e1.py.
    direction='high' -> broken khi close > price; 'low' -> broken khi close < price.
    Tra ve index dau tien bi pha, hoac len(close) neu khong bao gio bi pha trong mau."""
    n = len(close)
    after = close[idx + 1:]
    if direction == "high":
        broken_rel = np.where(after > price)[0]
    else:
        broken_rel = np.where(after < price)[0]
    return idx + 1 + broken_rel[0] if len(broken_rel) > 0 else n
