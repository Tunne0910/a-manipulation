# Prompt cho Claude Code — đóng khoảng trống verify tick thật cho London Fix (Nhóm J)

## Bối cảnh

`phase6_london_fix_backtest_report.md` đã kết luận Reject cho straddle-breakout tại PM fix (p=0,107-0,365 ở cả 4 cấu hình Model=0), dựa trên phát hiện nhóm "cả 2 mức cùng chạm 1 bar" (195/2.440 = 8,0%) có PnL thật âm mạnh (−$6,69/lệnh) khi MQL5 Model=0 vẫn vào lệnh — cùng cơ chế đã xác nhận cho I3 (NewsStraddleBreakout).

**Nhưng có 1 khoảng trống về mức độ bằng chứng cần đóng lại trước khi tin hoàn toàn:** với I3, việc "cả 2 mức cùng chạm" đã được verify HAI LỚP độc lập — (1) Model=0 MQL5 vs Python bar-level, VÀ (2) tick lịch sử THẬT (`mt5.copy_ticks_range()`, không phải Model=0) cho 36 sự kiện cụ thể, xác nhận cùng hướng và còn mạnh hơn (`phase6_news_straddle_matched_vs_extra_report.md`, đối chiếu bảng "THÊM" trong `decision_log.md` [2026-07-04]). Với London Fix, mục 5 của `phase6_london_fix_backtest_report.md` **chỉ làm lớp (1)** — ghép Orders/Deals của chính Model=0 với bar-level Python, KHÔNG có bước (2) độc lập bằng tick thật.

**Lý do việc này quan trọng:** Model=0 ("Every tick") không mô phỏng tick thật — nó nội suy điểm điều khiển dựa trên dữ liệu M1 thật giữa OHLC, sai số nằm trong phạm vi ~1 phút (nguồn: MQL5 Article "The Algorithm of Ticks' Generation within the Strategy Tester", mql5.com/en/articles/75). Với NHÓM SỰ KIỆN "cả 2 mức cùng chạm 1 bar" — đúng lúc thứ tự chạm giá mơ hồ nhất và quan trọng nhất để biết chắc — sai số ~1 phút của Model=0 CÓ THỂ đủ để đảo ngược kết luận về thứ tự chạm thật, dù đã đúng cho I3 (không có nghĩa tự động đúng cho J — tần suất/đặc điểm biến động quanh PM fix có thể khác NFP/CPI/FOMC).

## Việc cần làm

1. **Kéo tick lịch sử thật** cho 1 mẫu ngày PM fix (dùng `mt5.copy_ticks_range()`, đúng phương pháp đã dùng ở `realtick_reconstruction.py` cho NFP) — ưu tiên các ngày đã được bar-level Python đánh dấu "cả 2 mức cùng chạm 1 bar" (danh sách nằm trong `analysis/match_real_vs_python_london_fix_merged.csv`, cột đánh dấu nhóm "THÊM"/tương đương). Giới hạn độ sâu lịch sử tick thật của broker cho XAUUSDm đã biết (không phủ hết 2017-2026) — lấy được bao nhiêu ngày trong mẫu "cả 2 chạm" thì verify bấy nhiêu, báo cáo rõ n.

2. **Mô phỏng lại CHÍNH XÁC logic entry/exit** của `LondonFixStraddle.mq5` (bracket buy-stop/sell-stop tại pre_high/pre_low, K bar chờ, SL=2×ATR, N bar thoát) nhưng dùng tick thật 100% thay vì Model=0 — copy cấu trúc `realtick_reconstruction.py`, đổi sang dữ liệu/luật của London Fix. Quy ước khớp lệnh giữ nguyên: buy-stop khớp khi ASK≥pre_high, sell-stop khớp khi BID≤pre_low.

3. **So sánh trực tiếp PnL của đúng nhóm "cả 2 mức cùng chạm"** giữa (a) Model=0/bar-level đã có (−$6,69/lệnh) và (b) tick thật mới đo — nếu CÙNG HƯỚNG (âm) và cùng bậc độ lớn: củng cố thêm Reject, đóng hồ sơ J chắc chắn. Nếu tick thật cho kết quả KHÁC HẲN (dương, hoặc âm nhẹ hơn nhiều) — đây là bằng chứng Model=0 đã tạo sai lệch kỹ thuật cho riêng domain J, cần xem lại toàn bộ kết luận Reject của J bằng dữ liệu tick thật đầy đủ hơn (không chỉ mẫu nhỏ).

## Không cần làm

- KHÔNG cần chạy lại toàn bộ 4 cấu hình K/N bằng tick thật (quá tốn, mẫu tick thật không đủ sâu để làm full 2017-2026) — chỉ cần cấu hình tốt nhất đã dùng ở mục 5 báo cáo gốc (K=1,N=6) cho mẫu tick thật này.
- KHÔNG cần gắn demo/live — vẫn đang ở bước xác minh phương pháp.

## Báo cáo lại

Theo mẫu các báo cáo trước — nêu rõ n sự kiện verify được, PnL thật/lệnh của nhóm "cả 2 chạm", và kết luận: Model=0 đáng tin cho domain J hay không, Reject của J có cần xem lại hay giữ nguyên.
