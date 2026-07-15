"""Muc 1 + Muc 0b (phase8b_next_steps.md): mo rong luoi toi uu tren Doan 1 CHI.

DA DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua):
- Luoi: VolumeN in [250,500,750,1000] x ATRPeriod in [14,21] x SLMult in
  [1.5,2.0,2.5,3.0,3.5] x TPMult in [2.0,2.5,3.0,4.0,5.0,6.0] = 4*2*5*6 = 240 to hop.
  (VolumeN them 1000 theo muc 1; SL/TP theo dung luoi muc 0b yeu cau.)
- Doan 1 CHI: 2017.02.27 -> 2020.12.31 (dung theo thiet lap cu).
- Tieu chi chon (GIU NGUYEN nhu lan truoc, khong doi sau khi thay ket qua): Sharpe
  Ratio cao nhat trong so to hop co >=20 lenh tren Doan 1.
- Base exit (khong trailing, khong partial) - cac bien the exit logic khac test rieng
  o buoc sau (muc 0b diem 1-2), dung tham so tot nhat tim duoc o day.

Chay: python expanded_grid_runner.py run     (chay 240 to hop)
      python expanded_grid_runner.py pick    (chon tham so tot nhat)
"""
import subprocess
import time
import sys
import re
from pathlib import Path
from itertools import product

TERMINAL_EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"
DATA_FOLDER = Path(r"C:\Users\Admin\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075")
EXPERT_DIR = DATA_FOLDER / "MQL5" / "Experts" / "GoldFadeBreakout"
REPORT_ROOT = DATA_FOLDER

PERIOD1 = ("2017.02.27", "2020.12.31")

GRID_VOLUME_N = [250, 500, 750, 1000]
GRID_ATR_PERIOD = [14, 21]
GRID_SL_MULT = [1.5, 2.0, 2.5, 3.0, 3.5]
GRID_TP_MULT = [2.0, 2.5, 3.0, 4.0, 5.0, 6.0]
MIN_TRADES_THRESHOLD = 20


def make_ini(report_name, from_date, to_date, volume_n, atr_period, sl_mult, tp_mult):
    ini_content = f"""[Tester]
Expert=GoldFadeBreakout\\GoldFadeBreakout
Symbol=XAUUSDm
Period=H1
Login=433831910
Model=1
FromDate={from_date}
ToDate={to_date}
ForwardMode=0
Deposit=10000
Currency=USD
Leverage=1:2000
ExecutionMode=0
Optimization=0
OptimizationCriterion=0
Report={report_name}
ReplaceReport=1
ShutdownTerminal=1

[TesterInputs]
InpUseRollingVolume=true
InpVolumeN={volume_n}
InpUseSessionFilter=true
InpUseNewsFilter=true
InpNewsFile=GoldFadeBreakout\\news_blackout.csv
InpATRPeriod={atr_period}
InpSLATRMult={sl_mult}
InpTPATRMult={tp_mult}
InpUseRiskSizing=false
InpRiskPercent=1.0
InpUseTrailing=false
InpTrailingATRMult=1.5
InpUsePartialExit=false
InpPartialExitRMult=1.0
InpPartialExitPct=50.0
InpLots=0.01
InpMagic=20260702
InpOnlyOnePosition=true
"""
    ini_path = EXPERT_DIR / f"{report_name}.ini"
    ini_path.write_text(ini_content)
    return ini_path


def run_tester(ini_path, timeout=60):
    subprocess.run([TERMINAL_EXE, f"/config:{ini_path}"], timeout=timeout)
    time.sleep(2)


def parse_report(report_name):
    htm_path = REPORT_ROOT / f"{report_name}.htm"
    if not htm_path.exists():
        return None
    content = htm_path.read_text(encoding="utf-16", errors="ignore")

    def extract(label):
        m = re.search(re.escape(label) + r":</td>\s*<td[^>]*><b>([^<]*)</b>", content)
        return m.group(1).strip() if m else None

    return {
        "net_profit": extract("Total Net Profit"),
        "profit_factor": extract("Profit Factor"),
        "sharpe_ratio": extract("Sharpe Ratio"),
        "total_trades": extract("Total Trades"),
        "balance_dd_pct": extract("Balance Drawdown Maximal"),
        "expected_payoff": extract("Expected Payoff"),
    }


def combo_report_name(vn, ap, sl, tp):
    return f"eg_p1_{vn}_{ap}_{sl}_{tp}".replace(".", "p")


def cmd_run():
    combos = list(product(GRID_VOLUME_N, GRID_ATR_PERIOD, GRID_SL_MULT, GRID_TP_MULT))
    print(f"Tong so to hop: {len(combos)}")
    n_skipped = 0
    n_run = 0
    for i, (vn, ap, sl, tp) in enumerate(combos):
        report_name = combo_report_name(vn, ap, sl, tp)
        htm_path = REPORT_ROOT / f"{report_name}.htm"
        if htm_path.exists():
            n_skipped += 1
            continue
        if i % 20 == 0:
            print(f"[{i+1}/{len(combos)}] ...")
        ini_path = make_ini(report_name, PERIOD1[0], PERIOD1[1], vn, ap, sl, tp)
        run_tester(ini_path)
        n_run += 1
    print(f"Done. Bo qua (da co san) {n_skipped}, chay moi {n_run}.")


def cmd_pick():
    combos = list(product(GRID_VOLUME_N, GRID_ATR_PERIOD, GRID_SL_MULT, GRID_TP_MULT))
    rows = []
    missing = 0
    for vn, ap, sl, tp in combos:
        report_name = combo_report_name(vn, ap, sl, tp)
        r = parse_report(report_name)
        if r is None:
            missing += 1
            continue
        rows.append({"volume_n": vn, "atr_period": ap, "sl_mult": sl, "tp_mult": tp,
                      "report_name": report_name, **r})
    print(f"Da doc {len(rows)} report, thieu {missing}")

    def trades_of(row):
        try:
            return int(row["total_trades"])
        except (TypeError, ValueError):
            return 0

    def sharpe_of(row):
        try:
            return float(row["sharpe_ratio"])
        except (TypeError, ValueError):
            return -999.0

    qualified = [r for r in rows if trades_of(r) >= MIN_TRADES_THRESHOLD]
    threshold_used = MIN_TRADES_THRESHOLD
    if not qualified:
        qualified = [r for r in rows if trades_of(r) >= 10]
        threshold_used = 10

    qualified_sorted = sorted(qualified, key=sharpe_of, reverse=True)
    print(f"\nTop 10 to hop (nguong >= {threshold_used} lenh, sap theo Sharpe):")
    for row in qualified_sorted[:10]:
        print(f"  VolN={row['volume_n']} ATR={row['atr_period']} SL={row['sl_mult']} TP={row['tp_mult']} "
              f"-> trades={row['total_trades']} netprofit={row['net_profit']} PF={row['profit_factor']} "
              f"Sharpe={row['sharpe_ratio']}")

    if qualified_sorted:
        best = qualified_sorted[0]
        print(f"\n=== THAM SO DUOC CHON: {best} ===")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        cmd_run()
    elif cmd == "pick":
        cmd_pick()
