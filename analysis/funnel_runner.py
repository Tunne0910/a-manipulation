"""Muc 2 (phase8b_next_steps.md): dem so su kien qua tung buoc loc, ca 3 doan.
Dung tham so da chot (VolumeN=750, ATRPeriod=14, SL=TP=2.5xATR), tat risk-sizing/
trailing/partial (chi do funnel cua logic entry goc, khong lien quan exit logic).

Chay: python funnel_runner.py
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


def make_ini(report_name, from_date, to_date):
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
InpVolumeN=750
InpUseSessionFilter=true
InpUseNewsFilter=true
InpNewsFile=GoldFadeBreakout\\news_blackout.csv
InpATRPeriod=14
InpSLATRMult=2.5
InpTPATRMult=2.5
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


def main():
    for label, (frm, to) in PERIODS.items():
        report_name = f"funnel_{label}"
        print(f"\n=== {label}: {frm} -> {to} ===")
        ini_path = make_ini(report_name, frm, to)
        subprocess.run([TERMINAL_EXE, f"/config:{ini_path}"], timeout=90)
        time.sleep(3)

        content = AGENT_LOG.read_text(encoding="utf-16", errors="ignore")
        idx = content.rfind("FUNNEL")
        if idx < 0:
            print("  KHONG TIM THAY dong FUNNEL trong log!")
            continue
        line = content[idx - 30: idx + 250].split("\r\n")[0] if "\r\n" in content[idx-30:idx+250] else content[idx-10:idx+220]
        print(" ", line.strip())


if __name__ == "__main__":
    main()
