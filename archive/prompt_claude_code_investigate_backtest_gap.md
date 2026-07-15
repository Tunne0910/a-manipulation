# Prompt cho Claude Code — Điều tra chênh lệch p=0,00000 (Python) vs p=0,174 (MQL5 thật)

## Bối cảnh

Cowork đã verify độc lập `analysis/news_straddle_model0_full_backtest.htm` (parse lại toàn bộ 694 deal từ file .htm gốc, không chỉ tin số tóm tắt). Xác nhận: chênh lệch permutation test p=0,00000 (Python, `hypotheses_to_test.md` I8) vs p=0,174 (MQL5 Strategy Tester thật) là THẬT, và nghiêm trọng hơn báo cáo gốc mô tả — phân rã theo loại sự kiện cho thấy **cả NFP/CPI/FOMC (n=288, PnL TB $1,02/lệnh) lẫn Jobless Claims (n=406, PnL TB $0,27/lệnh) đều sụt ~88-90% so với Python** (~$8-9 và $2,60/lệnh), dù số lệnh thật ra NHIỀU HƠN Python chứ không ít hơn — loại bỏ giả thuyết "chỉ là lệnh rác pha loãng".

**Đã tự loại trừ 2 nguyên nhân (đo trực tiếp, xem `decision_log.md` [2026-07-04] "Cowork verify độc lập báo cáo backtest EA" và `rule_corrections.md` mục ATR Wilder vs SMA):**
- Swap + commission: chỉ -$48,18/694 lệnh (~2,7% khoảng chênh $1.722 tổng) — không đủ lớn.
- Công thức ATR (Python dùng SMA rolling mean, MQL5 `iATR` dùng Wilder smoothing) — đo trên 766 bar sự kiện thật: Wilder rộng hơn SMA ~10,5% trung bình → SL rộng hơn, phải làm PnL TỐT hơn hoặc tương đương, không giải thích được việc PnL sụt mạnh. Loại.

**Nghi vấn hàng đầu, CHƯA xác nhận:** Model=0 (tick giả lập từ OHLC, dùng thay Model=3 vì tick lịch sử thật chưa sync được cho XAUUSDm) có thể suy diễn sai thứ tự giá chạm high/low trong bar — đúng lúc bar biến động mạnh nhất (bar sự kiện) là lúc suy diễn kém tin cậy nhất, mà chiến lược này phụ thuộc hoàn toàn vào "bên nào chạm trước".

**Đã thử nhưng KHÔNG dùng được:** Cowork thử đo slippage entry (giá đặt lệnh chờ vs giá khớp) bằng cách khớp nối ticket order/deal trong file .htm — ra số vô lý (lỗi khớp nối, không phải số thật) — không dùng số đó, cần Claude Code đo bằng cách khác đáng tin hơn (có quyền truy cập trực tiếp `mt5.history_deals_get()`/`history_orders_get()` chính xác hơn nhiều so với parse HTML).

## Việc cần làm — CẢ 2 việc, không tự chọn 1 rồi bỏ qua việc kia

### Việc 1: Thử đồng bộ tick thật cho 1 khoảng ngắn, so Model=3 vs Model=0 trực tiếp

- Không cần toàn bộ 2017-2026 — chọn 1 khoảng gần đây đủ ngắn để tick history có khả năng sync được (ví dụ 3-9 tháng gần nhất, tự quyết định theo thực tế môi trường), miễn là khoảng đó chứa ÍT NHẤT vài sự kiện thật (NFP/CPI/FOMC/Claims) để có dữ liệu so sánh.
- Thử sync tick lịch sử thật cho XAUUSDm qua History Center (thủ công hoặc qua script) cho đúng khoảng đó. Nếu sync được, chạy lại Model=3 ("Every tick based on real ticks") cho khoảng đó — so sánh TRỰC TIẾP với Model=0 chạy trên CÙNG khoảng: số lệnh, PnL/lệnh theo loại sự kiện, permutation test (nếu đủ mẫu).
- Nếu vẫn KHÔNG sync được (dù đã thử khoảng ngắn) — báo cáo trung thực lý do cụ thể (lỗi gì, log gì), không tự bỏ cuộc âm thầm.
- Nếu sync được: đo TRỰC TIẾP slippage entry thật (giá đặt lệnh chờ vs giá khớp, dùng `mt5.history_deals_get()`/`history_orders_get()` — chính xác hơn nhiều so với parse .htm mà Cowork đã thử và thất bại) cho khoảng dữ liệu Model=3 này — đây là con số Cowork cần nhưng chưa đo được.

### Việc 2: Chạy lại mô phỏng Python I6/I7 với chi phí giao dịch thật thay vì $0,24 cố định

- File gốc: `analysis/test_news_extended_events.py`, `analysis/test_news_straddle_with_sl.py` (dùng `LIVE_SPREAD_DOLLAR = 0.24` cố định cho MỌI lệnh, bất kể lúc bình thường hay lúc tin ra).
- Đã biết từ `spread_verification_report.md`: spread bình thường ~240 điểm (~$0,24), giãn 2,5-3 lần lúc tin ra (~$0,60-0,72). Toàn bộ lệnh của Nhóm I đều vào NGAY LÚC TIN RA — tức nên dùng mức giãn, không phải mức bình thường.
- **Ưu tiên 1 (nếu khả thi):** lấy spread THẬT tại từng bar sự kiện trong số 766 sự kiện lịch sử (2017-2026) — nếu MT5 lưu được lịch sử bid/ask riêng (không chỉ OHLC single-price) cho XAUUSDm đủ xa về quá khứ, dùng đúng con số thật cho từng lệnh.
- **Ưu tiên 2 (nếu ưu tiên 1 không khả thi — lịch sử bid/ask thật không có đủ xa):** dùng sensitivity case với hệ số giãn 2,5x và 3x mức bình thường ($0,60 và $0,72) áp cho MỌI lệnh thay vì $0,24 cố định, chạy lại toàn bộ I6/I7/I8 (permutation test, PnL/tháng $200) với 2 mức này, báo cáo cả 2 kết quả — không tự chọn 1 mức rồi báo như thể là con số cuối cùng.
- Lưu ý (Cowork đã ước tính sơ bộ): dù giãn 3x cũng chỉ ăn mòn thêm ~$150-200 trên tổng 440 lệnh — không đủ giải thích hết khoảng chênh ~$1.722 giữa Python và MQL5 thật. Việc này giúp LOẠI TRỪ hoặc XÁC NHẬN spread có phải 1 phần nguyên nhân không, không kỳ vọng nó giải thích hết.

## Ràng buộc

- **Vẫn CHƯA gắn EA vào demo/live ở bước này** — chờ kết quả điều tra cả 2 việc trên trước.
- Không tự chọn 1 giả thuyết rồi coi là đã xác nhận nguyên nhân — nếu sau cả 2 việc vẫn chưa rõ, báo cáo trung thực là "chưa xác định được", đề xuất bước tiếp theo thay vì đoán.

## Định dạng trả về

Báo cáo riêng cho từng việc: kết quả đo được (số cụ thể, không chỉ mô tả định tính), có giải thích được bao nhiêu % của khoảng chênh $1.722 hay không, và nếu sau cả 2 việc vẫn còn phần chưa giải thích được — nêu rõ còn lại bao nhiêu, đề xuất hướng điều tra tiếp theo.
