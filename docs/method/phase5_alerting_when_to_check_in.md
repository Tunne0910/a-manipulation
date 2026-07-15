# Giai đoạn 5 — Biết KHI NÀO cần vào nhắn AI (không phải AI giám sát 24/7)

**Ngày tạo:** 2026-07-07. **Đúng câu hỏi cần giải:** không phải "AI có theo dõi được liên tục không" (không, và không cần) — mà là **"Mduc biết được lúc nào nên chủ động mở chat để cùng phân tích"**, cho cả 2 tình huống: (a) trước khi có lệnh (đang quét tìm setup), (b) sau khi đã vào lệnh (đang theo dõi vị thế mở).

**Kiến trúc đúng cho bài toán này:** tách biệt 2 việc hoàn toàn khác nhau —
1. **Việc NHẬN BIẾT (detection)** — không cần AI, chỉ cần 1 script Python chạy nền, rẻ, đơn giản, kiểm tra điều kiện cơ học (giá, thời gian, volume) mỗi vài phút, bắn thông báo (Windows notification/âm thanh) khi điều kiện xảy ra. Script này chạy ĐỘC LẬP với việc Cowork/Claude Code có đang mở hay không — đây chính là cách né giới hạn "AI chỉ suy nghĩ khi được gọi" đã nói ở Giai đoạn trước.
2. **Việc PHÂN TÍCH (interpretation)** — chỉ xảy ra SAU KHI Mduc thấy thông báo và chủ động mở chat. Đây mới là lúc AI (Cowork hoặc Claude Code) vào việc — đọc dữ liệu sống, đối chiếu catalog, đưa đề xuất.

Nói cách khác: **script nền là "chuông báo", AI là "người đến khi chuông reo"** — không lẫn 2 vai trò này vào nhau.

---

## 1. Bộ trigger TRƯỚC KHI CÓ LỆNH (chế độ quét setup)

Tái dùng đúng công thức đã calibrate ở Giai đoạn 1 (`context_snapshot.py`), chỉ đổi từ "in ra khi được gọi" thành "bắn thông báo khi điều kiện xảy ra":

| Trigger | Điều kiện | Vì sao đáng báo |
|---|---|---|
| Bắt đầu overlap | Giờ GMT vừa chạm 12:00 | Cơ chế A1/A3 đã Confirmed — thời điểm biến động/đỉnh-đáy ngày tập trung nhiều nhất |
| Volume spike thật | tick_volume bar vừa đóng > ngưỡng lịch sử đã tính (20.271, xem Giai đoạn 1) | Cực hiếm (chỉ ~3,46x mean), gần như luôn đáng chú ý — E3 |
| Trước giờ London Gold Fix | 10 phút trước 10:30 hoặc 15:00 giờ London | J1 Confirmed rất mạnh (p=1,5e-230) — cơ hội khai thác thủ công mới (mục 2.1 `ea_reject_reclassification_for_manual.md`) |
| Trước tin vĩ mô lớn đã biết trước | 15 phút trước NFP/CPI/FOMC (Mduc tự nhập ngày giờ đã biết — lịch tin không có sẵn tự động trong dự án) | I2 Confirmed rất mạnh — cùng lý do trên |

**Cảnh báo cụ thể phát hiện 2026-07-08:** "FOMC" không phải 1 sự kiện — có ít nhất 3 mốc lịch riêng biệt cho MỖI kỳ họp: (1) ngày họp/statement chính sách, (2) biên bản họp (Minutes) công bố ĐÚNG 3 tuần sau statement, (3) họp báo Chair cùng ngày statement. Lần đầu chỉ đặt nhắc cho ngày họp 29/7 mà quên hẳn Minutes của họp TRƯỚC đó (16-17/6) công bố 8/7 — suýt bỏ lỡ vì không nằm trong lịch đã note. Khi nhập lịch tin thủ công, phải liệt kê ĐỦ cả 3 mốc cho mỗi kỳ họp, không chỉ ngày statement.

**Không đưa vào:** riêng "gần mức tròn" (E4) — effect quá nhỏ, báo riêng sẽ gây nhiễu (alert fatigue) không đáng — chỉ nên hiện trong snapshot khi Mduc đã vào xem, không cần chủ động báo.

---

## 2. Bộ trigger SAU KHI ĐÃ VÀO LỆNH (đang mở vị thế)

Cần 1 phần dữ liệu KHÔNG lấy được từ MT5 (vì mang tính kế hoạch cá nhân) — mở rộng nhẹ schema Giai đoạn 4: thêm 2 cột SỐ (không phải chỉ text tự do) vào `trade_journal.csv` lúc vào lệnh để script nền đọc và tự kiểm tra được:

- `invalidation_price` (số) — dịch từ câu 3 Giai đoạn 3 ("điều kiện hủy thesis") thành 1 mức giá cụ thể.
- `max_hold_until_utc` (thời điểm) — dịch từ câu 4 ("thời gian tối đa chờ đợi") thành 1 mốc giờ cụ thể.

| Trigger | Điều kiện | Vì sao đáng báo |
|---|---|---|
| Đạt mốc R đáng chú ý | P&L nổi vượt +0,5R hoặc +1R (tính từ risk gốc đã ghi) | Đúng lúc disposition effect (Giai đoạn 3) dễ xảy ra nhất — cần Mduc tự đối chiếu kế hoạch gốc |
| Về gần SL | P&L nổi dưới −0,5R (chưa chạm SL nhưng đang xấu đi) | Cùng lý do — mặt gương của disposition effect (ride losers too long) |
| Chạm `invalidation_price` | Giá chạm đúng mức đã tự ghi trước | Đây là lúc quan trọng nhất — thesis đã sai theo đúng tiêu chí TỰ Mduc đặt ra, không phải cảm tính lúc đó |
| Quá `max_hold_until_utc` | Thời gian vượt mốc đã ghi | Thesis "hết hạn" theo đúng kế hoạch |
| Volume spike xảy ra TRONG lúc đang mở lệnh | Giống trigger mục 1 | Bối cảnh vừa đổi so với lúc vào lệnh — đáng xem lại |

---

## 3. Cơ chế thông báo — đơn giản, không cần AI, chạy độc lập

Đề xuất: script Python chạy qua **Windows Task Scheduler** (không phải vòng lặp trong 1 cửa sổ terminal phải mở mãi — dễ vỡ nếu Mduc tắt nhầm) — lặp lại mỗi 1-2 phút, dùng `plyer` hoặc `win10toast` để bắn Windows notification + âm thanh khi trigger khớp. Không gọi bất kỳ API AI nào — thuần Python + MT5 + điều kiện if/else, nên chạy được 24/7 không phụ thuộc Cowork/Claude Code có mở hay không.

**Tránh alert fatigue (quan trọng):** mỗi trigger chỉ báo 1 LẦN cho tới khi điều kiện đổi (VD: đã báo "đạt +1R" thì không báo lại cho tới khi lên +1,5R hoặc quay lại dưới +0,5R) — cần cờ trạng thái đơn giản trong script (biến/file tạm), không phức tạp.

**Sau khi nhận thông báo, Mduc chủ động mở chat (Cowork hoặc Claude Code) — lúc đó AI mới thực sự "vào việc": pull dữ liệu sống mới nhất, đối chiếu catalog, đưa phân tích/đề xuất cụ thể.**

---

## 4. Giới hạn còn lại, nói thẳng

- Vẫn là polling (1-2 phút/lần), không phải tick-by-tick thật — với XAUUSD H1-based framework của dự án, độ trễ này không đáng kể (biến động đáng kể trên H1 không xảy ra trong vài giây).
- Lịch tin vĩ mô (NFP/CPI/FOMC) KHÔNG có nguồn tự động trong dự án — Mduc cần tự nhập ngày/giờ đã biết trước (hoặc dùng nguồn lịch kinh tế ngoài, dự án chưa tích hợp).
- Notification chỉ hoạt động khi máy Mduc đang bật (không phải cloud service độc lập) — đúng bản chất chạy trên máy thật qua Claude Code, không phải hạ tầng server riêng.

---

## 5. Việc cần Claude Code làm

Viết `mcp/alert_watcher.py`: vòng lặp polling (Task Scheduler, mỗi 1-2 phút) tái dùng logic `context_snapshot.py` (Giai đoạn 1) cho bộ trigger mục 1, và đọc `trade_journal.csv` dòng chưa có exit (đang mở, dùng `mt5_ticket` đối chiếu `get_positions()`) cho bộ trigger mục 2 — bắn Windows notification khi khớp, có cờ chống báo lặp. Đồng thời mở rộng schema Giai đoạn 4: thêm 2 cột `invalidation_price`, `max_hold_until_utc` vào `trade_journal.csv`.

---

## 6. Vòng khép kín bắt buộc cho structural-level-watch — thêm 2026-07-08 (sửa lỗ hổng thật đã xảy ra)

**Sự cố đã xảy ra:** ngày 2026-07-08, cả 5 mức đang theo dõi trong `watch_levels.csv` lần lượt fire hết trong vài giờ (giá giảm mạnh xuyên qua nhiều mức liên tiếp, có 1 đợt breakdown volume-spike 08:15-09:00 UTC đi qua tới ~$68 mà không có mức nào chờ sẵn phía dưới). Vì KHÔNG có quy tắc bắt buộc "phải thêm mức mới sau khi mức cũ fire", có 1 khoảng thời gian giá di chuyển mạnh mà hệ thống hoàn toàn không theo dõi gì — track vô nghĩa nếu đúng lúc đó có 1 diễn biến quan trọng cần biết ngay.

**Cơ chế mỗi `level_price|created_utc` chỉ fire ĐÚNG 1 LẦN (thiết kế cố ý, không phải bug):** nếu giá quay lại đúng mức đã fire, KHÔNG có thông báo lần 2 cho entry cũ đó — muốn theo dõi lại đúng mức giá đó với vai trò mới (VD: từ "invalidation" chuyển thành "kháng cự retest") phải thêm 1 dòng MỚI với `created_utc` mới, dù `level_price` trùng dòng cũ.

**Quy tắc bắt buộc từ nay:** mọi lần Cowork/Claude Code làm 1 trong các việc sau đều PHẢI kết thúc bằng việc kiểm tra `watch_levels_state.json` và chủ động thêm/thay watch level mới nếu cần, KHÔNG được để ngỏ chờ Mduc tự hỏi:
- Sau khi trả lời 1 thông báo đã fire (dù là tolerance hay cắt ngang).
- Sau bất kỳ Decision Memo hoặc cập nhật cấu trúc nào (kể cả khi kết luận "không có gì mới").
- Đầu mỗi phiên chat mới áp dụng đúng quy tắc re-sync đã có ở memory `project_live_monitoring_active.md`.

**Cách kiểm tra nhanh (luôn làm trước khi kết luận "ổn, không cần làm gì"):** đếm số dòng trong `watch_levels.csv` mà key tương ứng trong `watch_levels_state.json` CHƯA có `notified: true` — nếu bằng 0 (tất cả đã fired) HOẶC các mức còn "sống" đều ở hướng ngược với hướng giá đang di chuyển thật, đó là tín hiệu PHẢI thêm mức mới ngay, không phải tình trạng bình thường có thể bỏ qua.

**Cách chọn mức mới khi thêm:** ưu tiên swing thật gần nhất đúng khung đang dùng (đúng nguyên tắc 3a `market_analysis_method.md`). Nếu vừa có 1 breakdown/breakout mạnh và chưa có swing M15 mới được fractal xác nhận (cần đủ bar sau đó), được phép dùng tạm điểm giá thấp/cao nhất đã chạm trong đợt di chuyển đó làm tham chiếu — nhưng PHẢI ghi rõ trong `reason` là "chưa phải swing xác nhận, chỉ là điểm đã chạm" để không tự đánh lừa mình là đã có cấu trúc thật.
