"""journal_io.py — safe append cho trade_journal.csv (them 2026-07-13, dong lop L1-invariant system-design).
Ep invariant: file ket thuc newline TRUOC khi append; sau append RE-PARSE + assert dung so cot/dong.
Ngan tai dien loi CSV dinh dong (2026-07-13). Dung: from journal_io import append_row.
"""
import csv
JOURNAL = "trade_journal.csv"
def append_row(row, path=JOURNAL):
    rows = list(csv.reader(open(path, newline="", encoding="utf-8")))
    ncol = len(rows[0]); n0 = len(rows)
    assert len(row) == ncol, f"row {len(row)} cot != header {ncol}"
    data = open(path, "rb").read()
    if data and not data.endswith(b"\n"):
        open(path, "ab").write(b"\n")            # invariant: newline cuoi
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(row)
    chk = list(csv.reader(open(path, newline="", encoding="utf-8")))   # postcondition
    assert len(chk) == n0 + 1 and all(len(r) == ncol for r in chk), \
        f"append hong: rows {n0}->{len(chk)}, cols {sorted(set(len(r) for r in chk))}"
    return len(chk)
if __name__ == "__main__":
    r = list(csv.reader(open(JOURNAL, newline="", encoding="utf-8")))
    print(f"journal OK: {len(r)} rows, cols={sorted(set(len(x) for x in r))}")
