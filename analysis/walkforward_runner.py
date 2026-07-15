"""Walk-forward backtest orchestration cho GoldFadeBreakout EA (Phase 7-8).

DA DAT TRUOC KHI CHAY (khong doi sau khi thay ket qua doan 2/3):
- 3 doan khong chong lan (dung ngay nguoi dung yeu cau):
    Doan 1 (toi uu): 2017.02.27 -> 2020.12.31
    Doan 2 (forward): 2021.01.01 -> 2023.12.31
    Doan 3 (forward): 2024.01.01 -> 2026.07.01
- Luoi tham so toi uu tren DOAN 1 CHI (khong dung MT5 built-in optimizer vi chi phi
  relaunch process moi lan qua lon cho tu dong hoa on dinh - chay tung to hop rieng
  le qua .ini + report .htm da verify hoat dong dung qua smoke test):
    InpVolumeN    in [250, 500, 750]
    InpATRPeriod  in [14, 21]
    InpSLATRMult  in [1.5, 2.5]
    InpTPATRMult  in [2.5, 4.0]
    -> 3*2*2*2 = 24 to hop. Day la luoi VUA PHAI (khong exhaustive) do rang buoc thoi
    gian thuc te, khong phai luoi ly tuong - ghi nhan trung thuc gioi han nay.
- Tieu chi chon tham so tot nhat: Sharpe Ratio CAO NHAT trong so cac to hop co >=20
  lenh tren doan 1 (nguong toi thieu de tranh chon 1 to hop may man voi qua it lenh).
  Neu KHONG co to hop nao dat 20 lenh, giam nguong xuong 10, ghi ro trong output.
- Cac tham so KHONG toi uu (co dinh moi lan chay): InpUseRollingVolume=true (bien the
  chinh; bien the static chay rieng sau bang script khac), InpUseSessionFilter=true,
  InpUseNewsFilter=true, InpLots=0.01, InpOnlyOnePosition=true.

Chay: python walkforward_runner.py optimize   (chay 24 to hop tren doan 1)
      python walkforward_runner.py pick       (doc report, chon tham so tot nhat)
      python walkforward_runner.py forward <VolumeN> <ATRPeriod> <SLMult> <TPMult>
                                             (chay tham so da chon tren doan 2 va 3)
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
REPORT_ROOT = DATA_FOLDER  # Report= filename tanpa folder -> luu vao goc data folder (da xac nhan)

PERIOD1 = ("2017.02.27", "2020.12.31")
PERIOD2 = ("2021.01.01", "2023.12.31")
PERIOD3 = ("2024.01.01", "2026.07.01")

GRID_VOLUME_N = [250, 500, 750]
GRID_ATR_PERIOD = [14, 21]
GRID_SL_MULT = [1.5, 2.5]
GRID_TP_MULT = [2.5, 4.0]
MIN_TRADES_THRESHOLD = 20


def make_ini(report_name, from_date, to_date, volume_n, atr_period, sl_mult, tp_mult,
             use_rolling=True):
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
InpUseRollingVolume={'true' if use_rolling else 'false'}
InpVolumeN={volume_n}
InpUseSessionFilter=true
InpUseNewsFilter=true
InpNewsFile=GoldFadeBreakout\\news_blackout.csv
InpATRPeriod={atr_period}
InpSLATRMult={sl_mult}
InpTPATRMult={tp_mult}
InpLots=0.01
InpMagic=20260702
InpOnlyOnePosition=true
"""
    ini_path = EXPERT_DIR / f"{report_name}.ini"
    ini_path.write_text(ini_content)
    return ini_path


def run_tester(ini_path, timeout=60):
    subprocess.run([TERMINAL_EXE, f"/config:{ini_path}"], timeout=timeout)
    # cho report ghi xong (terminal shutdown co the async voi viec flush file)
    time.sleep(3)


def parse_report(report_name):
    htm_path = REPORT_ROOT / f"{report_name}.htm"
    if not htm_path.exists():
        return None
    content = htm_path.read_text(encoding="utf-16", errors="ignore")

    def extract(label):
        m = re.search(re.escape(label) + r":</td>\s*<td[^>]*><b>([^<]*)</b>", content)
        return m.group(1).strip() if m else None

    result = {
        "net_profit": extract("Total Net Profit"),
        "profit_factor": extract("Profit Factor"),
        "sharpe_ratio": extract("Sharpe Ratio"),
        "total_trades": extract("Total Trades"),
        "balance_dd_pct": extract("Balance Drawdown Maximal"),
        "expected_payoff": extract("Expected Payoff"),
    }
    return result


def cmd_optimize():
    combos = list(product(GRID_VOLUME_N, GRID_ATR_PERIOD, GRID_SL_MULT, GRID_TP_MULT))
    print(f"Tong so to hop: {len(combos)}")
    for i, (vn, ap, sl, tp) in enumerate(combos):
        report_name = f"opt_p1_{vn}_{ap}_{sl}_{tp}".replace(".", "p")
        print(f"[{i+1}/{len(combos)}] VolumeN={vn} ATRPeriod={ap} SL={sl} TP={tp} -> {report_name}")
        ini_path = make_ini(report_name, PERIOD1[0], PERIOD1[1], vn, ap, sl, tp)
        run_tester(ini_path)
    print("Done optimize pass.")


def cmd_pick():
    combos = list(product(GRID_VOLUME_N, GRID_ATR_PERIOD, GRID_SL_MULT, GRID_TP_MULT))
    rows = []
    for vn, ap, sl, tp in combos:
        report_name = f"opt_p1_{vn}_{ap}_{sl}_{tp}".replace(".", "p")
        r = parse_report(report_name)
        if r is None:
            print(f"CANH BAO: khong tim thay report cho {report_name}")
            continue
        rows.append({"volume_n": vn, "atr_period": ap, "sl_mult": sl, "tp_mult": tp, **r})

    print(f"\n{'VolN':>6} {'ATR':>5} {'SL':>5} {'TP':>5} {'Trades':>8} {'NetProfit':>10} {'PF':>8} {'Sharpe':>8}")
    for row in rows:
        print(f"{row['volume_n']:>6} {row['atr_period']:>5} {row['sl_mult']:>5} {row['tp_mult']:>5} "
              f"{str(row['total_trades']):>8} {str(row['net_profit']):>10} {str(row['profit_factor']):>8} "
              f"{str(row['sharpe_ratio']):>8}")

    def trades_of(row):
        try:
            return int(row['total_trades'])
        except (TypeError, ValueError):
            return 0

    def sharpe_of(row):
        try:
            return float(row['sharpe_ratio'])
        except (TypeError, ValueError):
            return -999.0

    qualified = [r for r in rows if trades_of(r) >= MIN_TRADES_THRESHOLD]
    threshold_used = MIN_TRADES_THRESHOLD
    if not qualified:
        print(f"\nKHONG co to hop nao dat >= {MIN_TRADES_THRESHOLD} lenh, giam nguong xuong 10.")
        qualified = [r for r in rows if trades_of(r) >= 10]
        threshold_used = 10
    if not qualified:
        print("VAN khong co to hop nao dat >= 10 lenh - dung TOAN BO cac to hop de chon (canh bao do tin cay thap).")
        qualified = rows
        threshold_used = 0

    best = max(qualified, key=sharpe_of)
    print(f"\n=== THAM SO DUOC CHON (nguong toi thieu {threshold_used} lenh, tieu chi Sharpe Ratio cao nhat) ===")
    print(best)


def cmd_forward(volume_n, atr_period, sl_mult, tp_mult):
    for label, (frm, to) in [("p2", PERIOD2), ("p3", PERIOD3)]:
        report_name = f"forward_{label}_{volume_n}_{atr_period}_{sl_mult}_{tp_mult}".replace(".", "p")
        print(f"Chay {label}: {frm} -> {to}, params={volume_n},{atr_period},{sl_mult},{tp_mult}")
        ini_path = make_ini(report_name, frm, to, volume_n, atr_period, sl_mult, tp_mult)
        run_tester(ini_path, timeout=90)
        r = parse_report(report_name)
        print(f"  Ket qua: {r}")


def cmd_static(atr_period, sl_mult, tp_mult):
    """Bien the median TINH (expanding, khong rolling) - dung CUNG tham so ATR/SL/TP
    da chot tu doan 1 (volume_n khong ap dung o day vi static khong dung N), chay ca
    3 doan de so sanh truc tiep voi bien the rolling."""
    for label, (frm, to) in [("p1", PERIOD1), ("p2", PERIOD2), ("p3", PERIOD3)]:
        report_name = f"static_{label}_{atr_period}_{sl_mult}_{tp_mult}".replace(".", "p")
        print(f"Chay static {label}: {frm} -> {to}, params(ATR,SL,TP)={atr_period},{sl_mult},{tp_mult}")
        ini_path = make_ini(report_name, frm, to, 0, atr_period, sl_mult, tp_mult, use_rolling=False)
        run_tester(ini_path, timeout=90)
        r = parse_report(report_name)
        print(f"  Ket qua: {r}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "optimize"
    if cmd == "optimize":
        cmd_optimize()
    elif cmd == "pick":
        cmd_pick()
    elif cmd == "forward":
        cmd_forward(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]))
    elif cmd == "static":
        cmd_static(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]))
    else:
        print("Usage: python walkforward_runner.py [optimize|pick|forward VN AP SL TP|static AP SL TP]")
