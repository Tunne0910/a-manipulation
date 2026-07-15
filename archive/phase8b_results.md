# Phase 8b — Kết quả (2026-07-02)

**Trạng thái: Cowork đã verify độc lập (2026-07-03) — mọi số liệu khớp raw data/log gốc, genuine.** Vẫn giữ Proposed (chưa Confirm) vì đây là quyết định hướng đi thuộc về bạn — xem `decision_log.md` entry "Cowork verify độc lập Phase 8b" cho đề xuất cụ thể (dừng GoldFadeBreakout, chuyển Phase 3b).

**Không tự đổi trạng thái bất kỳ entry Proposed nào trong `decision_log.md` thành Confirmed** — tuân thủ đúng.

---

## 0. Code EA — những gì đã thêm

`analysis/ea_source/GoldFadeBreakout_v2.mq5` (bản chạy tại `MQL5/Experts/GoldFadeBreakout/GoldFadeBreakout.mq5`). Compile: 0 lỗi, 0 cảnh báo (`compile_log_v2.txt`).

Thêm 4 nhóm tính năng, TẤT CẢ mặc định TẮT để không đổi hành vi cũ:
1. **Risk-based sizing** (`InpUseRiskSizing`, `InpRiskPercent`): `lot = (equity × risk%) / (SL_distance_$ × giá_trị_1_điểm_1_lot)`. Nếu lot tính ra < lot tối thiểu broker (0.01) → **BỎ QUA lệnh, in log rõ lý do, KHÔNG tự làm tròn lên**.
2. **Funnel counters** (in ra `OnDeinit`): `raw_break_lowvol → after_session → after_news → after_onlyoneposition → actual_entry`, cộng `risk_sizing_rejected`.
3. **Trailing stop** (`InpUseTrailing`, `InpTrailingATRMult`): ATR-based, chỉ dời SL có lợi hơn.
4. **Partial exit** (`InpUsePartialExit`, `InpPartialExitRMult`, `InpPartialExitPct`): chốt 1 phần tại N×R, còn lại chạy tiếp.

**Đã verify từng tính năng qua smoke test trước khi tin:**
- Baseline (mọi tính năng mới TẮT): trades **giống hệt byte-for-byte** bản EA cũ (cùng ngày giờ/giá/SL/TP) — xác nhận không phá logic cũ.
- Risk sizing ở $200: đúng như kỳ vọng, in log "BỎ QUA lệnh" khi lot < 0.01, không làm tròn.
- Funnel: số đếm khớp chính xác với số lệnh thật quan sát được.
- Partial exit: ở lot tối thiểu (0.01) **không thể thực thi được về mặt cơ học** (50% của 0.01 làm tròn ngược lại thành 0.01 = toàn bộ lệnh, không phải 1 phần) — verify riêng bằng lot=1.0 để xác nhận code đúng khi có đủ khối lượng để chia.

### Bug đã bắt và sửa trước khi tin số liệu

Message log ban đầu có 1 ký tự `%` chưa escape đúng làm hỏng 1 phần text log (không ảnh hưởng số liệu/logic, chỉ ảnh hưởng khả năng đọc log) — phát hiện qua đọc log thật, sửa ngay. Xem `rule_corrections.md`.

---

## Mục 2 — Funnel số lệnh qua từng bước lọc (cả 3 đoạn)

Tham số dùng: VolumeN=750, ATRPeriod=14, SL=TP=2.5×ATR (tham số đã chốt từ walk-forward trước).

| Đoạn | raw break+lowvol | sau session (12-16 GMT) | sau news | sau OnlyOnePosition (= entry) |
|---|---|---|---|---|
| 1 (2017-2020) | 1127 | 30 (2.7%) | 29 (2.6%) | 24 (2.1%) |
| 2 (2021-2023) | 771 | 8 (1.0%) | 7 (0.9%) | 7 (0.9%) |
| 3 (2024-2026) | 660 | 25 (3.8%) | 22 (3.3%) | 20 (3.0%) |

**Phát hiện chính: session filter là nút thắt LỚN NHẤT, xa hơn nhiều so với kỳ vọng ngây thơ.** Nếu break+volume-thấp phân bố đều theo giờ, giới hạn 4/24 giờ (12-16 GMT) sẽ giữ lại ~16.7% sự kiện — thực tế chỉ giữ lại **1.0-3.8%**, thấp hơn kỳ vọng ngẫu nhiên 4-15 lần. Diễn giải hợp lý (chưa kiểm định riêng): khung overlap London-NY vốn có volume CAO hơn hẳn (A1/A2b đã Confirmed), nên bar trong khung này khó "thấp hơn median" hơn — 2 điều kiện (session cao-hoạt-động + volume thấp) có xu hướng LOẠI TRỪ lẫn nhau về mặt cấu trúc, không phải trùng hợp ngẫu nhiên.

News filter cắt thêm khiêm tốn (3-13%). OnlyOnePosition chỉ cắt đáng kể ở Đoạn 1 (17%, vì tần suất tín hiệu cao hơn nên hay chồng lệnh), gần như không cắt ở Đoạn 2-3.

**Ý nghĩa cho quyết định tương lai:** nếu muốn tăng cỡ mẫu (n hiện tại 7-24/đoạn quá nhỏ cho permutation test có ý nghĩa), nới lỏng session filter là đòn bẩy lớn nhất — nhưng đây đánh đổi trực tiếp với lý do gốc dùng session filter (A1/A3 — biến động/cơ hội tập trung ở khung này). Đây là quyết định trade-off cần bạn cân nhắc, không tự quyết ở đây.

---

## Mục 0 — Position sizing trên vốn $200 thật (đòn bẩy 1:1000)

Test 3 mức risk% (0.5%, 1%, 2%) × 3 đoạn = 9 lần chạy, tham số ATR/SL/TP giữ nguyên (VolumeN=750, ATRPeriod=14, SL=TP=2.5×ATR). Toàn bộ 9 report `.htm` lưu tại `analysis/ea_reports_phase8b/risk_*.htm`, log đầy đủ `analysis/risk_sensitivity_log.txt`.

| Risk%/lệnh | Đoạn 1 (raw event=29 sau filter) | Đoạn 2 (n=7) | Đoạn 3 (n=22) |
|---|---|---|---|
| 0.5% | 0/29 lệnh đạt lot≥0.01 | 0/7 | 0/22 |
| 1.0% | 0/29 | 0/7 | 0/22 |
| 2.0% | **10/29** lệnh đạt lot≥0.01 | 0/7 | 0/22 |

**Đọc kết quả trung thực (đúng yêu cầu — không tự làm tròn để né vấn đề):** Ở CẢ 3 mức risk% đã test, **Đoạn 2 và Đoạn 3 — tức giai đoạn GẦN ĐÂY và biến động CAO NHẤT — không có bất kỳ lệnh nào đạt lot tối thiểu 0.01.** Chỉ Đoạn 1 (2017-2020, biến động thấp hơn hẳn) mới có lệnh thực thi được, và chỉ ở mức risk 2% (10/29 sự kiện, tức ~1/3). Ví dụ SL distance cụ thể bị từ chối ở Đoạn 3 (risk 1%): 2.695, 3.728, 3.044 — đây là khoảng cách ATR×2.5 tại các thời điểm biến động cao 2025-2026, đòi hỏi lot nhỏ hơn 0.01 rất nhiều để giữ đúng risk 1%.

**Kết luận: $200 với thesis GoldFadeBreakout hiện tại KHÔNG đủ an toàn để trade đúng risk-managed ở BẤT KỲ mức risk% hợp lý nào (0.5-2%) trong điều kiện thị trường GẦN ĐÂY (2021 trở đi).** Đây không phải vấn đề "chọn risk% chưa đúng" — đây là giới hạn cấu trúc: SL distance (theo ATR gold hiện tại, ~$4000/oz, biến động cao) nhân với lot tối thiểu broker (0.01) đã vượt quá mức rủi ro $ mà risk% nhỏ trên $200 cho phép.

### Walk-forward với risk-sizing trên $200 — kết quả đầy đủ + permutation test

Cấu hình duy nhất có dữ liệu để báo cáo: **risk=2%, Đoạn 1** (Đoạn 2-3 ở mọi mức risk đều 0 lệnh, không có gì để báo cáo).

| | Đoạn 1 (risk=2%, $200) |
|---|---|
| Số lệnh | 10 |
| Net Profit | $1.52 |
| Equity Drawdown Max | $17.70 = **8.32% vốn $200** |
| Largest loss trade | -$3.74 = 1.87% vốn |
| **Permutation test (20.000 lần, giữ |profit| gán dấu ngẫu nhiên)** | **p = 0.39** (real_total=$2.52 Profit-only, khoảng ngẫu nhiên 5-95%: [-18.94, +18.76]) |

**Không có ý nghĩa thống kê** (p=0.39, thấp hơn cả mức p=0.20 ở toàn Đoạn 1 gốc n=24 — hợp lý vì n giảm còn 10 do risk-sizing loại bớt). Không có gì mới để nói về "edge thật" ở đây — chỉ xác nhận lại vấn đề vốn.

---

## Mục 1 + Mục 0b (phần 3) — Mở rộng lưới tối ưu trên Đoạn 1

Lưới: VolumeN∈{250,500,750,1000} × ATRPeriod∈{14,21} × SLMult∈{1.5,2.0,2.5,3.0,3.5} × TPMult∈{2.0,2.5,3.0,4.0,5.0,6.0} = **240 tổ hợp** (10x lưới cũ), chạy đầy đủ trên Đoạn 1 CHỈ. Tiêu chí chọn GIỮ NGUYÊN như lần trước (Sharpe cao nhất, ≥20 lệnh) — không đổi sau khi thấy kết quả. Log đầy đủ: `analysis/expanded_grid_run_log.txt` + `_log2.txt` (chạy làm 2 đợt do tạm dừng giữa chừng theo yêu cầu, đã resume đúng chỗ dừng — không chạy lại từ đầu, không mất dữ liệu). 240/240 report `.htm` đầy đủ.

**Top 10 tổ hợp (Sharpe cao nhất, ≥20 lệnh):** một lần nữa, mọi tổ hợp SL=TP=2.5 (risk:reward 1:1) chiếm phần lớn top — củng cố phát hiện cũ (không phải chỉ do lưới hẹp lần trước).

**Tham số MỚI được chọn: `VolumeN=1000, ATRPeriod=14, SLMult=2.5, TPMult=2.5`**
Đoạn 1: 26 lệnh, Net Profit=$61.17, PF=2.06, **Sharpe=4.32** (cao hơn hẳn tham số cũ VolumeN=750 → Sharpe=3.24).

**Permutation test (20.000 lần) — Đoạn 1 với tham số mới: p=0.125.** Cải thiện so với p=0.20 của tham số cũ, nhưng **vẫn KHÔNG đạt ngưỡng ý nghĩa 0.05**.

### Forward test tham số MỚI (không tune lại) trên Đoạn 2, 3

| Đoạn | Lệnh | Net Profit | PF | Sharpe | Permutation p |
|---|---|---|---|---|---|
| 1 (tối ưu) | 26 | $61.17 | 2.06 | 4.32 | 0.125 |
| 2 (forward) | 7 | $14.19 | 1.70 | 0.51 | 0.237 |
| 3 (forward) | 17 | **-$8.39** | **0.97** | **-0.12** | 0.512 |

**PHÁT HIỆN QUAN TRỌNG — dấu hiệu overfit kinh điển:** Tham số mới tốt hơn hẳn tham số cũ TRÊN Đoạn 1 (nơi nó được tối ưu), nhưng **TỆ HƠN tham số cũ ở Đoạn 3** (Sharpe -0.12 và PF 0.97 — LỖ TIỀN — so với tham số cũ Sharpe +0.71, PF 1.15 có lãi). Đây đúng là hiện tượng lưới tìm kiếm rộng hơn "khớp" tốt hơn với đặc thù thống kê của riêng Đoạn 1 (2017-2020, biến động thấp) nhưng KHÔNG tổng quát hóa tốt hơn — đúng theo nguyên tắc đã đặt trước ("đoạn khác biệt lớn bất thường → nghi ngờ overfit trước khi tin"). **Kết luận: mở rộng lưới tối ưu không giải quyết được vấn đề cốt lõi (edge chưa đạt ý nghĩa thống kê, p luôn >0.05 ở mọi đoạn) — chỉ cho thấy rõ hơn rằng việc "tìm tham số đẹp hơn trên 1 đoạn" là con dao 2 lưỡi.**

---

## Mục 0b (phần 1-2) — Trailing stop, partial exit

Test trên tham số nền TỐT NHẤT vừa tìm được (VolumeN=1000, ATR=14, SL=TP=2.5), Đoạn 1, để có cơ sở so sánh công bằng nhất có thể.

| Biến thể | Lệnh | Net Profit | PF | Sharpe | Permutation p |
|---|---|---|---|---|---|
| Baseline (không trailing, không partial) | 26 | $61.17 | 2.06 | 4.32 | 0.125 |
| Trailing ATR×1.0 | 28 | $6.29 | 1.10 | 0.79 | 0.397 |
| Trailing ATR×1.5 | 28 | -$7.04 | 0.91 | **-0.81** | 0.546 |
| Trailing ATR×2.0 | 27 | $18.59 | 1.34 | 1.44 | 0.212 |
| Trailing ATR×2.5 | 27 | $55.09 | 1.95 | 3.99 | 0.153 |
| Partial exit (50% tại 1×R) | 26 | $61.17 | 2.06 | 4.32 | 0.125 |

**Trailing stop: KHÔNG cải thiện ở bất kỳ mức nào đã test.** Trailing càng CHẶT (1.0-1.5×ATR) càng làm TỆ HƠN (cắt lời sớm trước khi giá chạy tới TP cố định, biến nhiều lệnh thắng thành lệnh hòa/thua nhỏ). Trailing càng RỘNG (2.5×ATR, gần bằng SL gốc) thì kết quả càng hội tụ về baseline (vì hầu như không bao giờ kích hoạt trước SL/TP cố định) — không có mức nào vừa đủ để vừa bảo toàn lời vừa không cắt sớm. **Không có tổ hợp nào đạt p<0.05 → theo đúng tiêu chí đã đặt trước, KHÔNG có biến thể trailing nào được báo cáo là "cải thiện thật".**

**Partial exit: XÁC NHẬN KHÔNG THỂ THỰC THI Ở LOT TỐI THIỂU.** Kết quả giống hệt baseline (61.17/2.06/4.32/0.125) vì 50% của lot 0.01 làm tròn ngược lại thành 0.01 (toàn bộ lệnh) — không có gì để "chốt 1 phần". Đã verify riêng logic code đúng khi có đủ khối lượng (lot=1.0, quan sát thấy 2 deal 0.5+0.5 tách biệt đúng như thiết kế) — đây là **giới hạn thực tế của việc trade ở lot tối thiểu 0.01 (hệ quả trực tiếp từ vốn $200 quá nhỏ so với SL distance của thesis này — xem mục 0)**, không phải lỗi code.

**Kết luận Mục 0b:** Không tìm được cấu hình exit logic nào (trailing hay partial) cải thiện có ý nghĩa thống kê so với baseline SL/TP cố định đối xứng. Theo đúng logic đã nêu trong `decision_log.md` ("nếu tìm được cấu hình có edge dương thật... quay lại tính risk-sizing với p_win mới") — **KHÔNG tìm được, nên không có input mới để tính lại risk-sizing.** Kết luận "risk-size không giúp ích" (dựa trên p_win≈50%, R:R=1:1) vẫn đứng vững sau khi đã thử mở rộng khám phá.

---

## Tóm tắt tổng hợp (để Cowork verify độc lập)

1. **Mục 2 (funnel):** session filter là nút thắt lớn nhất (giữ lại chỉ 1-4% raw event, thấp hơn nhiều kỳ vọng ngẫu nhiên 16.7%) — gợi ý volume-thấp và session-cao-hoạt-động có xu hướng loại trừ lẫn nhau về cấu trúc.
2. **Mục 0 (position sizing $200):** ở CẢ 3 mức risk% đã test (0.5/1/2%), Đoạn 2 và Đoạn 3 (giai đoạn gần đây, biến động cao) có **0 lệnh** đạt lot tối thiểu broker. Chỉ Đoạn 1 (biến động thấp hơn) mới trade được, và chỉ ở risk 2%. **$200 không đủ an toàn cho thesis này ở điều kiện thị trường hiện tại, bất kể chọn risk% nào trong khoảng hợp lý.**
3. **Mục 1 (lưới mở rộng 240 tổ hợp):** tìm được tham số Sharpe cao hơn ở Đoạn 1 (4.32 vs 3.24 cũ) nhưng **forward test cho kết quả TỆ HƠN ở Đoạn 3** (Sharpe -0.12, lỗ tiền, so với +0.71 của tham số cũ) — dấu hiệu overfit rõ ràng đúng như nguyên tắc đã đặt trước cảnh báo.
4. **Mục 0b (trailing/partial exit):** không có biến thể nào đạt p<0.05 — trailing càng chặt càng tệ, partial exit không thể thực thi được ở lot tối thiểu 0.01 (giới hạn thực tế từ vốn nhỏ, không phải lỗi code).
5. **Mục 3 (permutation test chuẩn hóa):** áp dụng cho MỌI kết quả trong file này — **không có bất kỳ cấu hình nào (tham số cũ, tham số mới, biến thể exit, risk-sizing) đạt p<0.05.** Bằng chứng thống kê cho "edge thật" của thesis GoldFadeBreakout vẫn chưa đủ mạnh sau đợt khám phá mở rộng này.

**Không có gì trong Phase 8b thay đổi kết luận tổng thể của `phase7_8_backtest_results.md` mục 5** (chưa đủ bằng chứng để sang Phase 9) — Phase 8b làm rõ và định lượng thêm 2 việc mới (vốn $200 không đủ an toàn; mở rộng khám phá không tìm được edge tốt hơn), không đảo ngược kết luận.

## File liên quan

- Mã nguồn: `analysis/ea_source/GoldFadeBreakout_v2.mq5`, `compile_log_v2.txt`
- Permutation test module: `analysis/permutation_test.py` (verify khớp chính xác số liệu Cowork đã báo cáo trước — xem log)
- Funnel: `analysis/funnel_runner.py`, `funnel_log.txt`
- Risk sensitivity: `analysis/risk_sensitivity_runner.py`, `risk_sensitivity_log.txt`
- Grid mở rộng: `analysis/expanded_grid_runner.py`, `expanded_grid_run_log.txt` + `_log2.txt`, `expanded_grid_pick_log.txt`
- Exit variants: `analysis/exit_variant_runner.py`, `exit_trailing_log.txt`, `exit_partial_log.txt`
- Forward test tham số mới: `fwd_v2_p2.ini/.htm`, `fwd_v2_p3.ini/.htm` (trong `MQL5/Experts/GoldFadeBreakout/` và copy tại `analysis/ea_reports_phase8b/`)
- Toàn bộ report `.htm` Strategy Tester đã copy vào project: 240 tổ hợp lưới mở rộng tại `analysis/ea_reports_phase8b/expanded_grid/`, cộng 9 risk-sensitivity + 5 exit-variant + 3 forward/funnel tại `analysis/ea_reports_phase8b/` (tổng 257 report — đầy đủ, không chỉ số liệu tóm tắt bằng lời)
