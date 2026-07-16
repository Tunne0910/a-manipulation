"""verify_journal.py — PostToolUse hook: verify invariant cua trade_journal.csv (gate#1).

Mirror ky luat cua execution/execution_gate.py:
  - default-safe: chi phan ung khi file dich DUNG la trade_journal.csv (basename match);
    moi file khac (dac biet mcp/*_state.json do writer Task-Scheduler so huu) -> exit 0 im lang.
  - verdict tach khoi logging: log that bai KHONG duoc lam sai verdict (try/except quanh moi I/O log).
  - audit trail: PASS/FAIL deu append vao .claude/hooks/verify_journal.log (gitignored, nhu execution_gate.log).
  - exit 2 khi FAIL + in problem cu the ra stderr — PostToolUse KHONG chan duoc write (da xay ra),
    exit 2 = surface invariant vi pham cho Claude sua NGAY (verify-after, postcondition).

Invariant (khop analysis/journal_io.py + schema 34 cot):
  INV1: moi dong dung 34 field (parse bang csv module — chiu quoted-comma/multiline).
  INV2: khong trung trade_id (cot 0, bo header).
  INV3: file ket thuc bang newline (chong dong-ke-tiep dinh vao dong cuoi — loi da xay ra thu 13/7).
"""
import csv
import io
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

_HOOK_DIR = Path(__file__).resolve().parent
LOG_PATH = _HOOK_DIR / "verify_journal.log"
TARGET_BASENAME = "trade_journal.csv"
EXPECTED_FIELDS = 34


def _log(line: str) -> None:
    """Append audit log; that bai thi bo qua — KHONG duoc doi verdict vi loi logging."""
    try:
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(f"{stamp} {line}\n")
    except OSError:
        pass


def _verify(journal: Path) -> list[str]:
    """Tra ve danh sach problem; rong = PASS. Moi check doc lap, gom het problem mot luot."""
    problems: list[str] = []
    try:
        raw = journal.read_bytes()
    except OSError as e:
        return [f"khong doc duoc {journal}: {e}"]

    if not raw:
        return ["file rong (mat het du lieu?)"]

    # INV3 — newline cuoi file
    if not raw.endswith(b"\n"):
        problems.append(
            "INV3 FAIL: file KHONG ket thuc bang newline -> lan append ke tiep se dinh vao dong cuoi"
        )

    # INV1 + INV2 — parse CSV that su (chiu quoted-comma/multiline)
    try:
        rows = [r for r in csv.reader(io.StringIO(raw.decode("utf-8"))) if r]
    except Exception as e:  # decode/parse hong = du lieu hong
        problems.append(f"INV1 FAIL: khong parse duoc CSV ({e})")
        return problems

    for i, r in enumerate(rows, start=1):
        if len(r) != EXPECTED_FIELDS:
            problems.append(
                f"INV1 FAIL: record #{i} (bat dau '{r[0][:40]}') co {len(r)} field, can {EXPECTED_FIELDS}"
            )

    seen: dict[str, int] = {}
    for i, r in enumerate(rows[1:], start=2):  # bo header
        tid = r[0]
        if tid in seen:
            problems.append(
                f"INV2 FAIL: trade_id trung '{tid}' (record #{seen[tid]} va #{i})"
            )
        else:
            seen[tid] = i

    return problems


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        _log("SKIP: stdin khong parse duoc JSON (khong xac dinh duoc file dich)")
        return 0

    file_path = str((payload.get("tool_input") or {}).get("file_path") or "")
    if os.path.basename(file_path) != TARGET_BASENAME:
        return 0  # khong phai journal — im lang tuyet doi, khong false-alarm

    project_dir = Path(os.environ.get("CLAUDE_PROJECT_DIR") or _HOOK_DIR.parents[1])
    journal = project_dir / TARGET_BASENAME

    problems = _verify(journal)
    if problems:
        for p in problems:
            print(f"[verify_journal] {p}", file=sys.stderr)
        print(
            "[verify_journal] trade_journal.csv VI PHAM invariant sau write — sua ngay "
            "(dung analysis/journal_io.py de append an toan; git checkout de khoi phuc neu can).",
            file=sys.stderr,
        )
        _log("FAIL " + " | ".join(problems))
        return 2

    try:
        n_rows = sum(
            1 for r in csv.reader(journal.open(encoding="utf-8")) if r
        ) - 1  # tru header
    except Exception:
        n_rows = -1  # chi anh huong con so trong log, khong anh huong verdict
    _log(f"PASS {n_rows} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
