# Prompt cho Claude Code — Xác minh chi phí giao dịch THẬT trên tài khoản real ($200, 1:1000)

## Bối cảnh (để bạn hiểu tại sao việc này quan trọng)

Cowork vừa test xong "Nhóm H" (high-volume breakout continuation) trên cả 3 khung H1/M5/M1, dùng dữ liệu bạn đã kéo trước đó (`data/xauusd_m1.csv`, `xauusd_m5.csv`, `xauusd_h1.csv`). Kết luận: hiệu ứng có thật về thống kê (p<0.05, nhất quán 3 khung), nhưng khi so với chi phí spread ghi trong field `spread` của chính file dữ liệu đó, hiệu ứng thua hoặc chỉ ngang chi phí — đặc biệt tệ ở M1 (spread trung bình 278.7 point ≈ gần bằng cả ATR(14) trung bình 273.75 quy đổi giá).

**Vấn đề:** field `spread` đó là spread ghi lại lúc bạn kéo dữ liệu OHLCV (nhiều khả năng từ tài khoản demo). Chưa ai xác minh nó có khớp với spread THẬT trên tài khoản real ($200 vốn, đòn bẩy 1:1000) mà sẽ dùng để giao dịch không. Đây hiện là yếu tố quyết định duy nhất giữa việc mở lại hướng tần suất cao (M1/M5) hay đóng hẳn, chỉ giữ H1.

## Việc cần làm

1. **Xác nhận loại tài khoản real đang dùng:** tên broker, account type (standard/raw spread/ECN/cent...), symbol chính xác sẽ trade (`XAUUSDm` hay ký hiệu khác), có hoa hồng (commission) theo lot không hay chỉ ăn qua spread.

2. **Đo spread THẬT trực tiếp** (không suy luận từ dữ liệu lịch sử):
   - Nếu account real đã active: dùng `mt5.symbol_info(symbol).spread` hoặc `ask - bid` lấy nhiều lần rải rác trong ít nhất 2-3 phiên khác nhau (Á/London/NY) trong 1-2 ngày để thấy biến động theo giờ.
   - Nếu chưa active được (chưa nạp tiền/chưa mở), đo trên tài khoản demo NHƯNG chọn đúng account type/broker/server dự định dùng thật (không phải demo mặc định khác loại) — ghi rõ đang đo trên demo hay real để Cowork biết mức tin cậy.

3. **Đối chiếu với field `spread` trong 3 file CSV đã kéo trước đó** — có khớp không, lệch bao nhiêu %.

4. **Kiểm tra commission/swap nếu có** — nếu account type có hoa hồng riêng ngoài spread (ví dụ ECN $3-7/lot round-turn), báo cụ thể vì đây là chi phí CỘNG THÊM ngoài spread, ảnh hưởng trực tiếp đến kết luận "Nhóm H có lãi ròng không".

5. **Báo cáo trung thực** — nếu không thể đo spread thật vì tài khoản real chưa sẵn sàng/chưa nạp tiền, nói rõ ngay, đừng suy luận thay. Nếu đo được nhưng chỉ trên 1-2 giờ ngắn (không đủ đại diện), cũng ghi rõ giới hạn mẫu.

## Không cần làm

- Không cần code lại EA hay chạy backtest mới ở bước này — chỉ cần số liệu spread/commission thật, càng chính xác càng tốt.
- Không cần Cowork tự đoán account type — cứ báo đúng những gì bạn quan sát được từ MT5 terminal thật.

## Định dạng trả về

Bảng spread theo giờ/phiên (nếu đo được), account type, commission/swap nếu có, và 1 câu so sánh trực tiếp với 3 con số Cowork đã dùng: **M1 spread trung bình lịch sử = 278.7 point, M5 = 193.4 point, H1 = (Cowork sẽ tự đối chiếu ATR khi có số)**.
