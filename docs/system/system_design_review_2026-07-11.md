# Rà soát system design chuẩn — có cần database không, còn vấn đề gì

Trả lời câu hỏi cụ thể: "system hiện tại còn vấn đề gì không, có cần database không." Đối chiếu `system_architecture.md` (đọc lại toàn bộ, 2026-07-11) với 3 nguồn tiêu chí ngoài (mục Sources).

## 1. Kết luận ngắn gọn

**Không cần database.** CSV/JSON hiện tại đúng công cụ cho quy mô/hình dạng dữ liệu này. Vấn đề thật sự đáng làm không phải "thiếu DB" mà là **"không ai theo dõi người theo dõi"** (rủi ro #5 + #11 trong `system_architecture.md` mục 3) — đây là lỗ hổng thật, có pattern chuẩn để vá, chi phí gần bằng 0.

## 2. Vì sao không cần database — đối chiếu tiêu chí chuẩn

Tiêu chí phổ biến để chọn SQL DB thay vì flat file: cần query có điều kiện/join phức tạp, dữ liệu có quan hệ nhiều bảng, khối lượng đủ lớn để việc đọc toàn file mỗi lần chậm, cần ràng buộc kiểu dữ liệu/tính toàn vẹn, hoặc nhiều tiến trình ghi đồng thời vào cùng chỗ.

Đối chiếu với hệ thống thật:

| Tiêu chí DB | Thực tế dự án | Kết luận |
|---|---|---|
| Query phức tạp/join nhiều bảng | Đọc thủ công (`no_trade_log.csv`, `trade_journal.csv`) hoặc pandas 1 lần khi review — không có truy vấn lặp lại tần suất cao | Không cần |
| Quan hệ dữ liệu nhiều chiều | Mỗi CSV độc lập, 1 schema cố định (VD `watch_levels.csv` đúng 5 cột) — không có foreign key thật giữa các file | Không cần |
| Khối lượng đủ lớn để chậm | `no_trade_log.csv` 16 dòng, `sniper_watcher_signals_log.csv` mục tiêu N=20-50. Kể cả chạy 1 năm với 1 tín hiệu/ngày cũng chỉ ~365 dòng — pandas đọc toàn file trong mili-giây | Không cần |
| Ràng buộc kiểu dữ liệu | Rủi ro thật (VD dòng `level_price="BADVALUE"`) nhưng **đã giải quyết bằng try/except per-row** (rủi ro #4, đã sửa 2026-07-08) — hiệu quả tương đương constraint DB ở quy mô này, không cần engine riêng | Không cần |
| Ghi đồng thời nhiều tiến trình | Đã kiểm chứng: quy ước "1 file — đúng 1 script được ghi" (mục 5) + test thật 4 vòng chạy gần-đồng-thời giữa 3 Task Scheduler job, không xung đột | Đã giải quyết bằng convention, không cần DB lock |

Ngược lại, CSV/JSON có lợi thế **quan trọng hơn** với cách dự án đang vận hành: Cowork/Mduc đọc trực tiếp bằng mắt qua `Read` tool (không qua query), sửa tay qua chat (`watch_levels.csv`), và toàn bộ nguyên tắc "human-in-the-loop, không tự động hóa quá mức" (rủi ro #6, #5 trong doc) phụ thuộc vào việc dữ liệu human-readable ngay trên đĩa. Chuyển sang SQLite sẽ mất khả năng này mà không đổi lại được gì ở quy mô 1 người dùng, vài trăm dòng/năm.

**Ngưỡng để xét lại:** nếu một ngày cần join nhiều file theo điều kiện phức tạp lặp lại nhiều lần/ngày (không phải review thủ công thỉnh thoảng), hoặc khối lượng vượt quá vài chục nghìn dòng — lúc đó SQLite (không cần DB server, vẫn là 1 file, vẫn nhẹ) là bước hợp lý tiếp theo, không phải Postgres/MySQL.

## 3. Vấn đề thật sự còn mở — "ai theo dõi người theo dõi"

Doc tự nhận đây là giới hạn đã biết, chấp nhận, không fix (rủi ro #5): nếu `alert_watcher.py`/`live_state_writer.py`/`sniper_watcher.py` lỗi liên tục nhiều giờ (mất kết nối MT5, máy treo, script crash im lặng), không có cảnh báo chủ động — chỉ có file log không ai chủ động xem. Rủi ro #11 (lịch CPI 14/7 chưa verify đã đăng ký Task Scheduler thật) là **một biểu hiện cụ thể của đúng lỗ hổng này**.

Đây đúng là pattern kinh điển trong system design cho background job chạy 1 máy: **dead man's switch**. Cơ chế: thay vì hệ thống giám sát tự hỏi "job có chạy không", job tự "điểm danh" (ping HTTP) ra một dịch vụ ngoài sau mỗi lần chạy thành công; nếu điểm danh không tới trong khung giờ kỳ vọng, dịch vụ ngoài tự bắn cảnh báo. Điểm mấu chốt: dịch vụ giám sát phải chạy NGOÀI máy đang được giám sát — nếu giám sát cũng chạy trên chính máy đó, cả job lẫn giám sát cùng chết một lúc, không giải quyết được gì.

**Đề xuất cụ thể, chi phí gần 0:**
- Dùng `healthchecks.io` (free tier: 20 check, 3 tháng lịch sử log) — đủ dư cho 3 Task Scheduler job hiện tại (`XAUUSD-StructuralLevelWatch`, `XAUUSD-LiveStateWriter`, `XAUUSD-SniperWatcher`).
- Mỗi script, cuối lần chạy thành công, thêm 1 dòng gọi HTTP GET tới URL ping riêng (`requests.get(url, timeout=5)`, bọc try/except để lỗi mạng không làm crash script chính — không đổi hành vi CHỈ ĐỌC hiện có).
- Nếu ping không tới đúng khung giờ (2 phút/5 phút/1 phút tương ứng, cộng biên độ trễ hợp lý), healthchecks.io tự gửi email/push — kênh HOÀN TOÀN độc lập máy Mduc, đúng nguyên tắc "external monitoring" ở trên.
- Việc này vá đúng lỗ hổng rủi ro #5 đã tự nhận là "chấp nhận được, không fix" — nay có cách fix rẻ, nên cân nhắc làm thay vì tiếp tục chấp nhận.
- Rủi ro #11 nên xử lý ngay, độc lập việc trên: chỉ cần Mduc hoặc Claude Code tự `schtasks /query /tn <tên job CPI>` một lần trước 12:20 UTC 2026-07-14 để xác nhận job CPI đã đăng ký thật — không cần hạ tầng mới, chỉ cần làm việc doc đã tự ghi "CHƯA XÁC MINH".

## 4. Vấn đề khác đáng nêu (không khẩn cấp)

- **Backup/mất dữ liệu:** toàn bộ log lịch sử (`no_trade_log.csv`, `trade_journal.csv`, `sniper_watcher_signals_log.csv` — chính là bằng chứng forward-log dùng để đánh giá lại chiến lược) chỉ tồn tại trên 1 máy. Nếu ổ cứng Mduc hỏng, mất toàn bộ evidence trail đã tích lũy, không có cách phục hồi. Đây là rủi ro thấp-xác-suất/cao-hậu-quả, tương tự lớp rủi ro #3 đã sửa (atomic write) nhưng ở tầng cao hơn (mất cả máy, không chỉ mất 1 lần ghi). Giải pháp rẻ: đồng bộ định kỳ các file `.csv` sang cloud (Google Drive/OneDrive folder, hoặc đơn giản là bật backup Windows cho riêng thư mục dự án) — không cần làm ngay, nhưng nên làm trước khi log dài thêm.
- **Version control:** không rõ thư mục dự án có đang dưới `git` hay không. Nếu chưa, đây là cách rẻ nhất để vừa có backup (kết hợp remote như GitHub private repo) vừa có lịch sử thay đổi cho các file `.py` — hữu ích khi Claude Code sửa code và muốn biết chính xác đã đổi gì so với trước. Không khẩn cấp, nhưng đáng làm 1 lần.
- **Concurrency/race conditions:** đã rà soát kỹ và xử lý đúng chuẩn (atomic write mục 3 rủi ro #3, single-writer-per-file mục 5, test thật đa tiến trình) — không có gì cần thêm ở mục này.

## 5. Tóm tắt hành động

| Việc | Ưu tiên | Chi phí |
|---|---|---|
| Verify Task Scheduler CPI job đã đăng ký thật (rủi ro #11) | Cao, có hạn chót 2026-07-14 | ~0, chỉ 1 lệnh `schtasks /query` |
| Thêm dead man's switch (healthchecks.io free) cho 3 job Task Scheduler | Trung bình — vá đúng rủi ro #5 đã tự nhận "chấp nhận, không fix" | Thấp — vài dòng code/script, free tier đủ dùng |
| Backup định kỳ các CSV log sang cloud | Thấp — chưa có sự cố, nhưng hậu quả cao nếu xảy ra | Thấp |
| Đưa project vào git | Thấp | Thấp |
| Chuyển sang database (SQLite/khác) | **Không cần ở quy mô hiện tại** | — |

## 6. Cập nhật 2026-07-11 — quyết định cuối: dashboard local, không dùng bên thứ ba

Sau khi cân nhắc healthchecks.io (free tier thật, không cần thẻ, dữ liệu gửi đi vô hại — chỉ là ping rỗng, không có giá/tài khoản), Mduc chọn **không dùng bên thứ ba**, tự làm dashboard local để chắc chắn không có gì rời khỏi máy. Đã làm và verify xong (xem `system_architecture.md` mục 4c) — `system_status.html`, ghi bởi `live_state_writer.py` mỗi 5 phút, mở qua `file://` không cần server.

**Đánh đổi đã chấp nhận rõ ràng trước khi làm:** dashboard local giải quyết đúng 1 nửa vấn đề — "xem nhanh trạng thái, log lỗi gần nhất, không cần mở chat hỏi". Nửa còn lại — máy tắt hẳn/mất điện/Task Scheduler ngừng hoạt động hoàn toàn — KHÔNG thể giải quyết bằng bất kỳ giải pháp nào chạy trên chính máy đó, kể cả dashboard này (nó cũng chết theo). Đây là giới hạn vật lý của kiến trúc 1-máy, không phải thiếu sót cách làm. Rủi ro #5 trong `system_architecture.md` mục 3 cập nhật thành "giảm nhẹ một phần", không phải "đã sửa".

## Sources

- [DEV/Leapcell — Understanding Idempotency](https://dev.to/leapcell/understanding-idempotency-a-guide-to-reliable-system-design-18e3)
- [Azure Architecture Center — Background Jobs](https://learn.microsoft.com/en-us/azure/architecture/best-practices/background-jobs)
- [Building a Dead Man's Switch for Critical Cron Jobs — Medium](https://medium.com/@erwindev/building-a-dead-mans-switch-for-critical-cron-jobs-946898887e98)
- [Dead man's switch, explained for developers — crontap.com](https://crontap.com/blog/dead-man-switch-explained-for-developers)
- [Cron Job Monitoring Best Practices (2026) — cronradar.com](https://cronradar.com/comparisons/cron-monitoring-best-practices)
- [Healthchecks.io](https://healthchecks.io/)
