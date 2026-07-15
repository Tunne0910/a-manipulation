Nghiên cứu sâu 3 câu hỏi độc lập liên quan đến 1 dự án trading XAUUSD/vàng (vốn thật $200,
đòn bẩy 1:1000, Exness Standard). Dự án đã tự kiểm chứng bằng dữ liệu lịch sử riêng và hiện
không còn tín hiệu hướng cơ học nào Confirmed cho khung H1 — 3 câu hỏi dưới đây là những
khoảng trống CÒN LẠI, chưa tự làm được vì cần đọc/tổng hợp nguồn học thuật và thực tế broker
bên ngoài, không phải chạy số trên dữ liệu nội bộ. Trả lời từng câu hỏi RIÊNG, không cần gộp
kết luận chung, không cần đưa ra khuyến nghị giao dịch cụ thể — chỉ cần tổng hợp bằng chứng có
trích nguồn.

---

## Câu hỏi 1 (ưu tiên cao) — Time-series momentum trên vàng cụ thể

Nghiên cứu sâu về "time-series momentum" (Moskowitz, Ooi, Pedersen 2012 và các nghiên cứu liên
quan) áp dụng riêng cho VÀNG (XAUUSD/gold futures), không phải momentum nói chung.

Bối cảnh: dự án đã tự test time-series momentum D1 trên XAUUSD (lookback 12 tháng, holding 1
tháng) và được p=0.076 trên N=138 tháng (2014-2026) — không đạt ngưỡng ý nghĩa thống kê thông
thường, có thể do mẫu quá nhỏ (thiếu power) chứ không hẳn hiệu ứng không tồn tại.

Câu hỏi cần trả lời:
1. Trong tài liệu học thuật, time-series momentum có được replicate cụ thể trên VÀNG (không
   phải rổ đa tài sản chung) ở khung D1/tháng không? Kết quả ra sao (Sharpe, t-stat, giai đoạn
   test)?
2. Lookback 12 tháng + holding 1 tháng có phải combo được ủng hộ mạnh nhất trong literature cho
   vàng, hay có combo khác (VD lookback 3/6 tháng, holding khác) được chứng minh vững hơn?
3. Có phê bình/thất bại replication nào đáng chú ý (VD momentum crash, ngược pha 2008-2009)
   riêng cho vàng không?
4. Nguồn dữ liệu vàng dài hạn hơn (trước 2014) có sẵn công khai để tăng N không?

Output mong muốn: tóm tắt có trích dẫn nguồn, kết luận rõ ràng "có nên re-test với thông số
khác" hay "N nhỏ là giới hạn cố hữu không giải quyết được".

---

## Câu hỏi 2 (ưu tiên cao) — Chất lượng thực thi retail quanh tin vĩ mô

Nghiên cứu về CHẤT LƯỢNG THỰC THI của tài khoản retail (đặc biệt Exness Standard hoặc tương
đương ECN/STP retail) trong 15-30 phút quanh tin vĩ mô lớn (NFP, CPI, FOMC) trên cặp
XAUUSD/vàng.

Bối cảnh: dự án xác định biến động giá quanh các tin này là cơ chế RẤT thật (đã tự kiểm chứng
bằng dữ liệu lịch sử, p<10^-100) và muốn khai thác bằng cách xem hướng phản ứng đầu tiên rồi
vào lệnh thủ công (không đặt lệnh chờ mù 2 phía — cách này đã bị Reject vì lỗi kiến trúc
backtest bar-level, không phải vì cơ chế sai). Vấn đề CHƯA được kiểm chứng: liệu việc vào lệnh
THỰC TẾ ngay sau khi tin ra có bị spread giãn/slippage/requote ăn hết lợi thế không, đặc biệt ở
vốn nhỏ $200, lot 0.01.

Câu hỏi cần trả lời:
1. Spread XAUUSD trên Exness Standard (hoặc broker ECN/STP retail tương đương) thường giãn bao
   nhiêu điểm/pip trong 1-5 phút quanh NFP/FOMC so với bình thường? Có số liệu/case study nào
   công khai không?
2. Market order thực thi có bị requote/reject thường xuyên trong cửa sổ này ở tài khoản retail
   không?
3. Có nghiên cứu/case study nào định lượng "chi phí thực thi thực tế trong tin tức" so với
   "biến động đo được trên dữ liệu lịch sử" để biết phần nào của edge lý thuyết bị chi phí ăn
   mất?

Output mong muốn: đánh giá thực tế (không lý thuyết) về việc "xem hướng rồi vào lệnh sau khi tin
ra vài giây/phút" có khả thi ở quy mô vốn $200 hay không, có trích nguồn.

---

## Câu hỏi 3 (ưu tiên thấp, chỉ nếu còn dư sức) — Chart pattern hình học cổ điển

Khảo sát tài liệu HỌC THUẬT (không phải nguồn dạy trading phổ thông) về hiệu quả của chart
pattern hình học cổ điển (head-and-shoulders, triangle, double top/bottom) trong nhận diện xu
hướng/đảo chiều giá — đặc biệt các nghiên cứu dùng thuật toán nhận diện pattern khách quan
(tránh hindsight bias), ví dụ nghiên cứu kiểu Lo/Mamaysky/Wang (2000) "Foundations of Technical
Analysis".

Câu hỏi: (1) các nghiên cứu này có kết luận gì về việc pattern nhận diện tự động có mang thông
tin thống kê thật không, và trên thị trường/khung thời gian nào; (2) có định nghĩa nào đủ khách
quan (không chủ quan như "tôi thấy giống hình tam giác") để 1 dự án có thể pre-register và tự
test bằng dữ liệu riêng không, hay bản chất pattern luôn cần diễn giải chủ quan.

Output: kết luận có nên đầu tư thời gian tự code-hóa 1 định nghĩa objective để test, hay đây vẫn
là ngõ cụt vì bản chất chủ quan.
