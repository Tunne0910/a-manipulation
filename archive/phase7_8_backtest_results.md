# Phase 7-8 — EA GoldFadeBreakout: code hóa + backtest walk-forward

**Trạng thái: Proposed toàn bộ file — mục 1-4 đã kiểm chứng độc lập là TRUNG THỰC (code sạch, số liệu khớp raw data), nhưng mục 5 (kiểm chứng độc lập bổ sung) cho thấy bằng chứng thống kê CHƯA đủ mạnh để coi là edge thật.** Chưa nên coi đây là căn cứ cho Phase 9 (demo). Xem `phase8b_next_steps.md` cho việc cần làm tiếp.

---

## 1. Trước khi code: phát hiện Phase 0.5 chưa từng chạy

`roadmap.md` liệt kê Phase 0.5 (walking skeleton — xác nhận pipeline MetaEditor CLI + Strategy Tester hoạt động) là bước bắt buộc làm sớm. Kiểm tra trực tiếp filesystem cho thấy bước này **chưa từng được thực hiện** dù Phase 1-6 đã xong. Đã tự làm bù trước khi viết EA thật: EA tối giản (MA crossover, `WalkingSkeleton.mq5`) compile qua MetaEditor CLI (0 lỗi) → Strategy Tester chạy offline → report .htm sinh đúng. Xem `rule_corrections.md` entry "Phase 0.5... chưa từng thực sự chạy".

**Phát hiện phụ:** có sẵn 1 file `1.mq5`/`1.ex5` không liên quan gì tới project này (EA "XAUUSD M5 Scalper" khác) trong thư mục `MQL5/Experts/` — không đụng tới, đã tạo subfolder `GoldFadeBreakout/` riêng.

## 2. EA — mã nguồn

`analysis/ea_source/GoldFadeBreakout.mq5` (bản gốc chạy tại `MQL5/Experts/GoldFadeBreakout/GoldFadeBreakout.mq5`). Code hóa đúng `phase6_strategy_spec.md`:

- Swing high/low: fractal 5-bar, giống hệt `swing_utils.py` (E1/G1/G2), không đổi định nghĩa.
- Break: `close[1]` vượt qua 1 swing còn hiệu lực.
- Ngưỡng volume "thấp": input `InpUseRollingVolume` chọn rolling median N bar (`InpVolumeN`, mặc định 500) hoặc median mở rộng (expanding, xấp xỉ "median toàn mẫu" bản gốc G2 trong giới hạn không nhìn trước tương lai của Strategy Tester) — 1 EA, 1 công tắc, dùng cho cả 2 biến thể.
- Entry: volume thấp hơn ngưỡng → fade hướng phá (phá lên → SELL, phá xuống → BUY). Volume cao → không vào lệnh.
- Session filter (`InpUseSessionFilter`): chỉ entry trong 12:00-16:00 GMT.
- News filter (`InpUseNewsFilter`): chặn entry quanh NFP/CPI/FOMC, đọc `news_blackout.csv` (sinh từ `analysis/gen_news_blackout.py`, tái dùng dữ liệu thật từ E2 — ALFRED/federalreserve.gov, không tự bịa ngày).
- SL/TP: ATR(`InpATRPeriod`) × multiplier, đối xứng BUY/SELL (đúng F1 Rejected).
- **Không code bất kỳ rule nào trong bảng "Loại trừ có chủ đích"** (`phase6_strategy_spec.md` mục 5) — đã đọc kỹ trước khi viết.

Compile: **0 lỗi, 0 cảnh báo**.

### Bug đã bắt trước khi tin kết quả

Strategy Tester chạy trong sandbox Agent riêng biệt, **không đọc được `MQL5/Files` của terminal chính** — news filter im lặng vô hiệu hóa ở lần chạy smoke-test đầu (log in cảnh báo nhưng không có gì chặn). Phát hiện qua đọc log thật (không chỉ tin "compile thành công"), sửa bằng `FILE_COMMON` flag + lưu file vào `Terminal/Common/Files/`. Verify lại: log in đúng "đã đọc 1890 cửa sổ", số lệnh giảm đúng 1 lệnh so với trước khi sửa. Chi tiết: `rule_corrections.md`.

## 3. Walk-forward — 3 đoạn không chồng lấn (đặt trước, không đổi)

| Đoạn | Khoảng | Vai trò |
|---|---|---|
| 1 | 2017-02-27 → 2020-12-31 | Tối ưu tham số |
| 2 | 2021-01-01 → 2023-12-31 | Forward test (tham số khóa) |
| 3 | 2024-01-01 → 2026-07-01 | Forward test (tham số khóa) |

### Bước 1 — Grid search 24 tổ hợp trên Đoạn 1 CHỈ

Lưới: `VolumeN` ∈ {250,500,750} × `ATRPeriod` ∈ {14,21} × `SLMult` ∈ {1.5,2.5} × `TPMult` ∈ {2.5,4.0} = 24 tổ hợp — **lưới vừa phải, không exhaustive**, do ràng buộc thời gian chạy thực tế (mỗi lần chạy tốn ~10-15s overhead khởi động terminal); ghi nhận trung thực giới hạn này, không giả vờ đã tìm kiếm toàn diện.

**Phát hiện nổi bật:** mọi tổ hợp SL=TP=2.5 (risk:reward 1:1) đều có Sharpe dương mạnh (2.70-4.68); toàn bộ 18 tổ hợp còn lại (SL≠TP) đều Sharpe âm hoặc gần 0. Diễn giải hợp lý (chưa kiểm chứng thêm): setup fade dự báo đúng HƯỚNG đảo chiều ngắn hạn với tỷ lệ thắng khá, nhưng đảo chiều thực tế thường không đi xa — TP xa hơn SL nhiều sẽ ít khi chạm tới.

**Tiêu chí chọn (đặt TRƯỚC khi chạy):** Sharpe Ratio cao nhất trong số tổ hợp có ≥20 lệnh trên Đoạn 1 (tránh chọn tổ hợp may mắn mẫu nhỏ). 2 tổ hợp Sharpe cao nhất tuyệt đối (4.68, 4.46) bị loại vì chỉ có 19 lệnh — đúng theo tiêu chí đã đặt trước, không lách để lấy số đẹp.

**Tham số được chọn: `VolumeN=750, ATRPeriod=14, SLMult=2.5, TPMult=2.5`**
Đoạn 1: 24 lệnh, Net Profit=47.28, Profit Factor=1.76, Sharpe=3.24, Balance DD Max=0.25%.

### Bước 2 — Forward test tham số đã chốt (không tune lại) trên Đoạn 2, 3

| Đoạn | Lệnh | Net Profit | Profit Factor | Sharpe | Balance DD Max |
|---|---|---|---|---|---|
| 1 (tối ưu) | 24 | 47.28 | 1.76 | 3.24 | 0.25% |
| 2 (forward) | 7 | 30.35 | 4.13 | 2.21 | 0.10% |
| 3 (forward) | 20 | 42.58 | **1.15** | **0.71** | **0.84%** |

**Đọc kết quả trung thực:** hiệu suất suy giảm rõ rệt qua các đoạn — Sharpe giảm 3.24 → 2.21 → 0.71, Đoạn 3 gần hòa vốn (PF=1.15) với drawdown tương đối cao gấp ~8 lần Đoạn 1/2. Đoạn 2 tuy Sharpe/PF cao nhưng chỉ 7 lệnh trong 3 năm — mẫu quá nhỏ để tin cậy. Đoạn 3 trùng giai đoạn biến động cực cao 2025-2026 đã xác nhận nhiều lần trong dự án (D1 range std=99.9 năm 2026, giá vọt lên $5562 rồi về ~$4000). **Đúng theo nguyên tắc đã đặt trước ("nếu 1 đoạn có hiệu suất khác biệt lớn bất thường, ưu tiên nghi ngờ overfit/regime-specific hơn là tin ngay") — kết quả Đoạn 3 là tín hiệu cảnh báo rõ ràng, không phải xác nhận chiến lược hoạt động tốt qua mọi giai đoạn.**

### Bước 3 — Biến thể median TĨNH (bản gốc G2) so với ROLLING

Cùng tham số ATR/SL/TP đã chốt, chỉ đổi cơ chế ngưỡng volume:

| Đoạn | Rolling (N=750) | Static (median mở rộng) |
|---|---|---|
| 1 | 24 lệnh, PF=1.76, Sharpe=3.24 | 73 lệnh, PF=1.29, Sharpe=1.89 |
| 2 | 7 lệnh, PF=4.13, Sharpe=2.21 | 9 lệnh, PF=1.75, Sharpe=0.77 |
| 3 | 20 lệnh, PF=1.15, Sharpe=0.71 | **7 lệnh, PF=0.50, Sharpe=-0.54 (LỖ)** |

**Kết luận định lượng:** Rolling vượt trội Static ở CẢ 3 đoạn, rõ nhất ở Đoạn 3 (Static lỗ tiền thật, chỉ 7 lệnh — gần như "chết" đúng như lo ngại đã nêu ở `phase6_strategy_spec.md` mục 5b). Đây là bằng chứng thực nghiệm trực tiếp xác nhận quyết định dùng rolling threshold là đúng hướng, không chỉ là suy luận lý thuyết.

## 4. Việc còn thiếu / rủi ro cần biết trước khi Phase 9

- **Đoạn 3 suy giảm hiệu suất rõ rệt** — cần điều tra thêm trước khi tin chiến lược ổn định qua mọi regime: có thể do (a) chế độ biến động 2025-2026 thực sự khác biệt (không phải lỗi chiến lược, chỉ là giới hạn thật), (b) tham số tối ưu trên Đoạn 1 (2017-2020, biến động thấp hơn nhiều) không phù hợp với biến động cực cao, hoặc (c) cỡ mẫu 20 lệnh vẫn còn nhỏ để kết luận chắc.
- **Lưới tối ưu 24 tổ hợp không exhaustive** — chưa loại trừ khả năng có vùng tham số tốt hơn ngoài lưới đã thử.
- **Đoạn 2 chỉ có 7 lệnh** — số liệu Sharpe/PF cao ở đoạn này độ tin cậy thấp, không nên trích dẫn như bằng chứng mạnh.
- **Chưa có cơ chế thoát lệnh khi KHÔNG có setup mới** (trailing stop, time-based exit) — đã nêu ở `phase6_strategy_spec.md` mục 6, EA hiện tại chỉ thoát qua SL/TP cố định.
- **Money management đơn giản** (lot cố định 0.01) — chưa có position sizing theo risk %. **Cập nhật 2026-07-02: với vốn thật $200 (đòn bẩy 1:1000), đây KHÔNG còn là việc phụ — đã tính ra drawdown tương đương 25-75% vốn nếu chạy lot cố định 0.01 nguyên trạng. Xem `phase8b_next_steps.md` mục 0, ưu tiên cao nhất trước Phase 9.**
- **F2 (herding-volume) và D2 chưa được đưa vào EA** — đúng như spec, các cơ chế chưa đủ căn cứ mạnh không được code vào setup chính.

## 5. Kiểm chứng độc lập (Cowork, 2026-07-02) — kết luận: CHƯA đủ để sang Phase 9

Đối chiếu toàn bộ số liệu trong file này với 29 report `.htm` gốc (giải mã UTF-16LE trực tiếp, không qua bản tóm tắt) và đọc lại toàn bộ `GoldFadeBreakout.mq5` — **mọi con số khớp chính xác, không phát hiện lookahead bias trong code**. Ngoài việc đối chiếu, đã tự chạy thêm 3 kiểm định độc lập không có trong báo cáo gốc:

**a) Permutation test trên chuỗi lệnh thật (kiểm tra Sharpe có phân biệt được với nhiễu không):**
Trích trực tiếp bảng Deals (từng lệnh in/out + profit) từ report thô, giữ nguyên độ lớn lãi/lỗ mỗi lệnh (do SL/TP co giãn theo ATR tại thời điểm vào lệnh, không cố định), gán lại dấu +/- ngẫu nhiên 50/50 (mô phỏng "đoán đúng hướng bằng may rủi"), lặp 20.000 lần, so tổng lãi thật với phân phối ngẫu nhiên:

| Đoạn | n lệnh | Tổng lãi thật | p-value (một phía) | Khoảng 5-95% ngẫu nhiên |
|---|---|---|---|---|
| 1 | 24 | +50.28 | **0.20** | [-83.2, +82.4] |
| 2 | 7 | +30.35 | 0.06 | [-35.0, +35.0] |
| 3 | 20 | +47.58 | 0.39 | [-266.1, +267.1] |

**Đọc kết quả:** p=0.20 ở Đoạn 1 (đoạn "tốt nhất", Sharpe=3.24) nghĩa là kết quả này hoàn toàn nằm trong tầm với của may rủi thuần túy — Sharpe cao không đồng nghĩa có ý nghĩa thống kê khi n chỉ 24. Đoạn 2 (p=0.06) và Đoạn 3 (p=0.39) cũng không đạt ngưỡng ý nghĩa thông thường (0.05). **Kết luận: chưa có bằng chứng thống kê đủ mạnh để coi đây là edge thật, không phải nhiễu may mắn của 1 giai đoạn cụ thể.**

**b) Suy giảm Đoạn 3 — domain-level thật hay overfit?**
Tính trực tiếp trên dữ liệu XAUUSD D1 gốc (`data/xauusd_d1.csv`), không suy đoán:

| Đoạn | Biến động năm hóa | Range trung bình/ngày | Tổng lợi nhuận giá |
|---|---|---|---|
| 1 (2017-02→2020-12) | 12.7% | 1.06% | +51.3% |
| 2 (2021-01→2023-12) | 12.7% | 1.15% | +7.8% |
| 3 (2024-01→2026-07) | **19.7%** | **1.60%** | **+97.8%** |

Đoạn 3 có biến động năm hóa cao hơn ~55% so với Đoạn 1-2, và xu hướng tăng mạnh hơn nhiều (+97.8% so với +51.3%). Đây là **thay đổi regime domain-level thật, đo được trực tiếp**, khớp với phát hiện D1 đã Confirmed trước đó (biến động cực đoan 2025-2026). Diễn giải hợp lý: thesis "fade breakout" giả định phá vỡ volume thấp thường đảo chiều — trong 1 giai đoạn trend mạnh hơn nhiều (Đoạn 3), tỷ lệ phá vỡ là breakout thật (tiếp diễn xu hướng) thay vì false-break có thể cao hơn, làm giảm hiệu quả phần "fade". Chưa kiểm định trực tiếp giả thuyết diễn giải này — ghi nhận là suy luận hợp lý, không phải fact đã kiểm chứng.

**c) Bất đối xứng thắng Short/Long Đoạn 1 — theo nguyên tắc domain/pattern/constraint (working_rules.md #5):**
Đoạn 1: Short 8/13 thắng (61.5%), Long 4/11 thắng (36.4%). Kiểm tra xem có lặp lại ở đoạn khác (nếu là domain/regime thật thì phải nhất quán theo hướng trend):

| Đoạn | Short win% | Long win% |
|---|---|---|
| 1 (trend tăng +51.3%) | 61.5% (8/13) | 36.4% (4/11) |
| 2 (trend tăng nhẹ +7.8%) | 80.0% (4/5) | 100% (2/2, n quá nhỏ) |
| 3 (trend tăng RẤT mạnh +97.8%) | 45.5% (5/11) | 44.4% (4/9) |

Nếu bất đối xứng Đoạn 1 là do trend (short "chống lại" xu hướng tăng nên thắng nhiều hơn — vốn đã ngược trực giác thông thường), thì Đoạn 3 (trend còn mạnh hơn) phải bất đối xứng RÕ hơn, không phải gần như biến mất (45.5% vs 44.4%). Việc bất đối xứng không lặp lại nhất quán theo hướng trend, cộng với n từng nhóm quá nhỏ (11-13 lệnh) để tách khỏi permutation test đã cho p=0.20 ở toàn Đoạn 1, cho thấy **nhiều khả năng đây là nhiễu mẫu nhỏ, không phải bias cấu trúc thật**. Giữ nguyên quyết định gốc (F1 Rejected) — không thêm rule tách biệt BUY/SELL.

**Kết luận tổng hợp:** mã nguồn sạch, mọi số liệu trung thực và khớp raw data — nhưng bằng chứng thống kê hiện tại (n quá nhỏ, permutation test không đạt ý nghĩa ở mọi đoạn) **chưa đủ để tin đây là edge bền vững**. Đề xuất cụ thể việc cần làm tiếp: xem `phase8b_next_steps.md`.

## 6. File liên quan

- Mã nguồn: `analysis/ea_source/GoldFadeBreakout.mq5`
- Script orchestration: `analysis/walkforward_runner.py`, `analysis/gen_news_blackout.py`
- Log: `analysis/walkforward_optimize_log.txt`, `walkforward_pick_log.txt`, `walkforward_forward_log.txt`, `walkforward_static_log.txt`
- Report Strategy Tester (29 file .htm): `analysis/ea_reports/`
- Tóm tắt: `analysis/results_group_ea_walkforward.txt`
