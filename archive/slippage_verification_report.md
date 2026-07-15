# Xác minh slippage/execution thật quanh giờ tin tức (NFP/CPI/FOMC) — 2026-07-03

**Trạng thái: Proposed.** Đo qua tick data lịch sử THẬT (không phải giả lập), 3 sự kiện độc lập gần nhất (NFP, CPI, FOMC tháng 6/2026) — không đo được literal "giá đặt lệnh vs giá khớp" vì không có sự kiện tin nào đang diễn ra đúng lúc làm việc này (xem mục 4 cho giới hạn cụ thể và đề xuất bước tiếp theo).

---

## 1. Execution mode & pending order

- **`trade_exemode = SYMBOL_TRADE_EXECUTION_MARKET`** (Market execution, không phải Instant) — xác nhận trực tiếp qua `symbol_info()`, không suy đoán. Market execution nghĩa là: lệnh được gửi lên server và khớp tại giá thị trường THỰC TẾ khi server xử lý, KHÔNG đảm bảo đúng giá đã yêu cầu/thấy trên màn hình — đây chính là cơ chế cho phép slippage tồn tại (khác Instant execution, vốn hoặc khớp đúng giá hoặc bị requote/từ chối).
- **Buy-stop và sell-stop pending order được hỗ trợ** — xác nhận qua `order_check()` (dry-run validate, không đặt lệnh thật): cả 2 loại đều trả về `retcode=0 "Done"`. Straddle-style bracket order (đặt cả 2 phía) khả thi về mặt kỹ thuật trên symbol/account này.

## 2. Đo trực tiếp trên tick data thật — 3 sự kiện độc lập (NFP, CPI, FOMC tháng 6/2026)

Do không có sự kiện tin nào đang diễn ra đúng lúc làm việc này, dùng tick data lịch sử thật (đã xác nhận có sẵn tới 6 tháng gần nhất — xem báo cáo tick data trước) cho 3 mốc tin GẦN NHẤT, mỗi mốc lấy cửa sổ ±30 phút quanh giờ công bố chính thức (theo lịch BLS/Fed đã dùng ở E2, không tự đoán giờ):

| Sự kiện | Giờ công bố (UTC) | Spread trước tin (mean) | Spread quanh tin (mean, max) | Tỷ lệ giãn nở | Bước nhảy giá lớn nhất (2 phút đầu) | Tổng biến động 2 phút đầu |
|---|---|---|---|---|---|---|
| NFP (T6/2026) | 2026-07-02 12:30 | 240.0 | 294.8 (max **700**) | 1.23x | **$7.83** (trong <10ms sau giờ công bố) | **$44.97** |
| CPI (T6/2026) | 2026-06-10 12:30 | 263.0 | 296.9 (max **700**) | 1.13x | $4.34 | $14.35 |
| FOMC (T6/2026) | 2026-06-17 18:00 | 283.2 | 324.8 (max **600**) | 1.15x | $4.57 | $34.10 |

**Đọc kết quả — nhất quán qua cả 3 sự kiện độc lập, không phải ngẫu nhiên 1 lần:**
- **Spread giãn nở THẬT quanh giờ tin** — tăng 13-23% so với ngay trước đó, với đỉnh điểm chạm 600-700 điểm ($0.60-0.70), **gấp 2,5-3 lần mức bình thường ~$0.24-0.28** đã đo ở báo cáo trước.
- **Có bước nhảy giá tick-to-tick lớn, xảy ra trong VÀI MILLISECOND đến VÀI GIÂY sau giờ công bố chính thức** — không phải suy đoán, đo trực tiếp trên timestamp `time_msc` (độ chính xác millisecond). Riêng NFP: bước nhảy $7.83 xảy ra **9 millisecond** sau giờ công bố.
- **Tổng biến động trong 2 phút đầu sau tin: $14-45** — đây là biên độ giá thực tế thị trường di chuyển ngay sau tin, không phải chi phí giao dịch, nhưng cho biết mức độ "hỗn loạn" giá tại đúng thời điểm 1 lệnh chờ (pending order) có khả năng bị kích hoạt.
- **KHÔNG có gap thời gian lớn giữa các tick** (gap lớn nhất toàn bộ mẫu chỉ 2,8 giây, và không rơi đúng vào lúc công bố tin) — luồng báo giá KHÔNG bị "đóng băng" quanh tin, đây là điểm tích cực (khác 1 số broker có thể ngừng báo giá vài giây quanh tin lớn).

## 3. Diễn giải cho chiến lược "straddle breakout"

**Không đo được literal "giá đặt lệnh chờ vs giá khớp thật"** (xem mục 4), nhưng bằng chứng gián tiếp rất mạnh và nhất quán cho thấy: nếu 1 lệnh buy-stop/sell-stop nằm ngay trong vùng giá bị phá vỡ lúc tin ra, dưới cơ chế **Market execution** (không đảm bảo giá), khả năng khớp lệnh ở mức giá lệch ĐÁNG KỂ so với giá đặt là rất cao — vì bản thân giá THỊ TRƯỜNG đã di chuyển $4-8 chỉ trong vài chục millisecond đầu tiên, và spread đồng thời giãn ra gấp 2,5-3 lần. **Slippage thực tế nhiều khả năng nằm trong khoảng vài $ tới có thể chạm/vượt ngưỡng $8-10 mà Cowork ghi nhận chiến lược "sống sót được"** — đặc biệt với NFP (biến động mạnh nhất trong 3 sự kiện đo được, bước nhảy $7.83 chỉ riêng phần "giá" chưa tính spread giãn thêm ~$0.05-0.07 lúc đó).

**Đây không phải bằng chứng "chiến lược chắc chắn thua"** — chỉ là bằng chứng rằng giả định "fill hoàn hảo, không slippage" trong backtest gốc của Cowork **rất khó xảy ra trong thực tế**, và biên độ an toàn ($8-10) mà backtest cho là "sống sót được" là **mỏng, không phải dư dả**, dựa trên đúng cơ chế thị trường (Market execution + biến động tick-level đo được) đã quan sát trực tiếp.

## 4. Giới hạn của phương pháp đo — cần biết trước khi tin tuyệt đối

- **Đây là proxy từ dữ liệu quote-stream (bid/ask), KHÔNG phải số đo trực tiếp "lệnh đặt tại $X, khớp tại $Y"** — vì không có sự kiện tin nào đang diễn ra đúng lúc thực hiện việc này để đặt lệnh chờ thật và quan sát fill trực tiếp (đúng như task đã lường trước ở mục 5, đề xuất phương án thay thế này). Bước nhảy giá tick-to-tick lớn là bằng chứng GIÁN TIẾP mạnh cho rủi ro slippage, nhưng con số slippage thật (chênh lệch giữa giá lệnh chờ và giá khớp thật) chỉ đo được khi có lệnh thật đang chờ đúng lúc tin ra.
- **Đo trên tài khoản DEMO** (Exness-MT5Trial7) — như đã nêu ở báo cáo spread trước, tin cậy tương đối cho spread/quote behavior (đã đối chiếu công khai), nhưng chưa chắc chắn 100% giống hệt server real.
- **Chỉ 3 sự kiện** — đủ để thấy pattern nhất quán (không phải ngẫu nhiên 1 lần), nhưng chưa phải mẫu lớn theo đúng tinh thần "≥2 giai đoạn thị trường khác tính chất" đã áp dụng cho các nhóm hypothesis khác trong dự án.

## 5. Đề xuất bước tiếp theo (không tự làm, cần bạn xác nhận)

Muốn đo slippage THẬT (lệnh chờ → giá khớp), cách duy nhất đáng tin là: đặt 1 lệnh demo buy-stop/sell-stop nhỏ (khối lượng tối thiểu) ngay trước giờ NFP/CPI/FOMC **tiếp theo**, để nguyên tới khi khớp, rồi đọc trực tiếp giá đặt vs giá khớp từ lịch sử giao dịch (`mt5.history_deals_get`). Lịch NFP/CPI/FOMC kế tiếp cần re-fetch lại lúc gần tới ngày (dữ liệu lịch hiện có trong `data/nfp_release_dates.csv` v.v. chỉ tới đầu-giữa tháng 6/2026, chưa đủ xa để biết chắc mốc tiếp theo — không tự đoán ngày tiếp theo ở đây). Nếu muốn, báo tôi gần ngày sự kiện tiếp theo để thiết lập việc này.

## File liên quan

- Script: `check_order_mode.py`, `check_pending_order.py`, `check_nfp_ticks.py`, `check_news_ticks2.py` (thư mục scratchpad phiên làm việc)
- Log đầy đủ: `analysis/nfp_tick_analysis_log.txt`, `analysis/news_slippage_crosscheck_log.txt`
- Dữ liệu tick thô đã lưu: `data/xauusd_ticks_nfp_2026-07-02.csv` (60 phút quanh NFP, 40.034 tick, field `time_ms, bid, ask, spread_points, flags`)
