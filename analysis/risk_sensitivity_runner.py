"""Muc 0 (phase8b_next_steps.md): test risk-based sizing o nhieu muc risk% tren von
$200 that (don bay 1:1000), tham so da chot (VolumeN=750, ATRPeriod=14, SL=TP=2.5xATR).
Bao cao trung thuc: o muc risk% nao lot tinh ra van >= 0.01 (toi thieu broker) trong
CA 3 doan, dac biet Doan 3 (SL distance lon nhat do ATR cao).

Chay: python risk_sensitivity_runner.py
"""
import subprocess
import time
import re
from pathlib import Path

TERMINAL_EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"
DATA_FOLDER = Path(r"C:\Users\Admin\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075")
EXPERT_DIR = DATA_FOLDER / "MQL5" / "Experts" / "GoldFadeBreakout"
AGENT_LOG = Path(r"C:\Users\Admin\AppData\Roaming\MetaQuotes\Tester\D0E8209F77C8CF37AD8BF550E51FF075\Agent-127.0.0.1-3000\logs\20260702.log")

PERIODS = {
    "p1": ("2017.02.27", "2020.12.31"),
    "p2": ("2021.01.01", "2023.12.31"),
    "p3": ("2024.01.01", "2026.07.01"),
}
RISK_LEVELS = [0.5, 1.0, 2.0]
DEPOSIT = 200
LEVERAGE = "1:1000"


def make_ini(report_name, from_date, to_date, risk_pct):
    ini_content = f"""[Tester]
Expert=GoldFadeBreakout\\GoldFadeBreakout
Symbol=XAUUSDm
Period=H1
Login=433831910
Model=1
FromDate={from_date}
ToDate={to_date}
ForwardMode=0
Deposit={DEPOSIT}
Currency=USD
Leverage={LEVERAGE}
ExecutionMode=0
Optimization=0
OptimizationCriterion=0
Report={report_name}
ReplaceReport=1
ShutdownTerminal=1

[TesterInputs]
InpUseRollingVolume=true
InpVolumeN=750
InpUseSessionFilter=true
InpUseNewsFilter=true
InpNewsFile=GoldFadeBreakout\\news_blackout.csv
InpATRPeriod=14
InpSLATRMult=2.5
InpTPATRMult=2.5
InpUseRiskSizing=true
InpRiskPercent={risk_pct}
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


def main():
    summary = []
    for risk_pct in RISK_LEVELS:
        for label, (frm, to) in PERIODS.items():
            report_name = f"risk_{str(risk_pct).replace('.','p')}_{label}"
            print(f"\n=== risk={risk_pct}% {label}: {frm} -> {to} ===")
            ini_path = make_ini(report_name, frm, to, risk_pct)
            subprocess.run([TERMINAL_EXE, f"/config:{ini_path}"], timeout=90)
            time.sleep(3)

            content = AGENT_LOG.read_text(encoding="utf-16", errors="ignore")
            idx = content.rfind("FUNNEL")
            funnel_line = content[idx-10:idx+250].split("\r\n")[0] if idx > 0 else "NOT FOUND"
            print(" ", funnel_line.strip())

            # dung DUNG dau moc bat dau CUA CHINH LAN CHAY NAY (khong phai cua so co dinh
            # ky tu - log la file tich luy ca session, cua so co dinh se lan sang cac lan
            # chay TRUOC do, gay dem trung - da phat hien va sua loi nay)
            start_marker = content.rfind("testing of Experts", 0, idx)
            section = content[start_marker:idx] if start_marker > 0 else content[max(0, idx - 20000):idx]
            rejections = re.findall(r"BO QUA lenh - lot tinh theo risk \((\d+\.\d+) lot\).*?SL_distance=(\d+\.\d+)", section)

            # so lenh bi tu choi THAT lay tu chinh counter cua EA (dang tin cay, reset moi lan chay)
            m_funnel = re.search(r"risk_sizing_rejected=(\d+)", funnel_line)
            n_rejected_true = int(m_funnel.group(1)) if m_funnel else None

            summary.append({
                "risk_pct": risk_pct, "period": label,
                "n_rejected_ea_counter": n_rejected_true,
                "n_rejected_regex_scoped": len(rejections),
                "example_sl_distances": [r[1] for r in rejections[:3]],
            })
            print(f"  So lenh bi tu choi (dem tu EA counter, dang tin cay): {n_rejected_true}")
            if rejections:
                print(f"  Vi du SL_distance cua cac lenh bi tu choi (trong dung lan chay nay): {[r[1] for r in rejections[:5]]}")

    print("\n\n=== TOM TAT ===")
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
