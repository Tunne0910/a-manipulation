"""Muc 0b diem 1-2 (phase8b_next_steps.md): test trailing stop va partial exit tren
tham so nen tot nhat (VolumeN=1000, ATRPeriod=14, SL=TP=2.5xATR - tu luoi mo rong
muc 1). Chi bao cao "cai thien that" neu permutation test p<0.05 (dung muc 3).

Chay: python exit_variant_runner.py trailing   (grid TrailingATRMult tren Doan 1)
      python exit_variant_runner.py partial    (xac nhan partial exit o lot toi thieu)
"""
import subprocess
import time
import sys
from pathlib import Path

TERMINAL_EXE = r"C:\Program Files\MetaTrader 5\terminal64.exe"
DATA_FOLDER = Path(r"C:\Users\Admin\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075")
EXPERT_DIR = DATA_FOLDER / "MQL5" / "Experts" / "GoldFadeBreakout"
REPORT_ROOT = DATA_FOLDER

PERIOD1 = ("2017.02.27", "2020.12.31")
BASE_PARAMS = dict(volume_n=1000, atr_period=14, sl_mult=2.5, tp_mult=2.5)


def make_ini(report_name, from_date, to_date, use_trailing=False, trailing_mult=1.5,
             use_partial=False, partial_rmult=1.0, partial_pct=50.0, lots=0.01):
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
InpVolumeN={BASE_PARAMS['volume_n']}
InpUseSessionFilter=true
InpUseNewsFilter=true
InpNewsFile=GoldFadeBreakout\\news_blackout.csv
InpATRPeriod={BASE_PARAMS['atr_period']}
InpSLATRMult={BASE_PARAMS['sl_mult']}
InpTPATRMult={BASE_PARAMS['tp_mult']}
InpUseRiskSizing=false
InpRiskPercent=1.0
InpUseTrailing={'true' if use_trailing else 'false'}
InpTrailingATRMult={trailing_mult}
InpUsePartialExit={'true' if use_partial else 'false'}
InpPartialExitRMult={partial_rmult}
InpPartialExitPct={partial_pct}
InpLots={lots}
InpMagic=20260702
InpOnlyOnePosition=true
"""
    ini_path = EXPERT_DIR / f"{report_name}.ini"
    ini_path.write_text(ini_content)
    return ini_path


def run_tester(ini_path, timeout=90):
    subprocess.run([TERMINAL_EXE, f"/config:{ini_path}"], timeout=timeout)
    time.sleep(3)


def cmd_trailing():
    for mult in [1.0, 1.5, 2.0, 2.5]:
        report_name = f"trail_p1_{str(mult).replace('.','p')}"
        print(f"Trailing mult={mult} -> {report_name}")
        ini_path = make_ini(report_name, PERIOD1[0], PERIOD1[1], use_trailing=True, trailing_mult=mult)
        run_tester(ini_path)


def cmd_partial():
    report_name = "partial_p1_minlot"
    print(f"Partial exit @ lot toi thieu 0.01 -> {report_name}")
    ini_path = make_ini(report_name, PERIOD1[0], PERIOD1[1], use_partial=True, lots=0.01)
    run_tester(ini_path)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "trailing"
    if cmd == "trailing":
        cmd_trailing()
    elif cmd == "partial":
        cmd_partial()
