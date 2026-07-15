# Bản chất của "timeframe" — tại sao cần, định nghĩa đúng, khi nào quan trọng, dùng thế nào

Tài liệu này trả lời trực tiếp câu hỏi gốc, không dừng ở khảo sát phương pháp (xem `research_timeframe_methods.md` cho phần đó) — mà truy tới TẠI SAO khái niệm "timeframe" tồn tại trước khi hỏi phương pháp nào dùng nó ra sao.

---

## 1. Tại sao cần "timeframe" — nguyên nhân gốc, không phải quy ước ngành

Giá thị trường thực chất là 1 chuỗi giao dịch liên tục (tick-by-tick), không tự nhiên chia thành "nến". "Timeframe" (hay tổng quát hơn: "bar") xuất hiện vì 3 lý do độc lập, cả 3 đều là sự thật vật chất/nhận thức, không phải quy ước ngành trading:

- **Giới hạn nhận thức/hành động (domain con người):** không ai (người hay thuật toán) có thể "Perceive" (Stage 5, Seven Stages) và ra quyết định trên từng tick riêng lẻ — quá nhiều, quá nhanh, không mang ý nghĩa đơn lẻ. Cần 1 phép tổng hợp (aggregation) để biến dòng tick vô tận thành 1 số lượng quan sát hữu hạn, đủ chậm để con người/thuật toán "Specify actions" (Stage 3) một cách có ý nghĩa.
- **Nhiễu vi cấu trúc (domain vật chất):** giá tại 1 tick đơn lẻ bị chi phối nặng bởi việc lệnh khớp ở giá bid hay ask (bid-ask bounce) — biến động này KHÔNG phản ánh thông tin mới, chỉ là cơ chế khớp lệnh. Gộp nhiều tick lại (thành 1 bar) làm trung bình hóa phần nhiễu này, để phần biến động do thông tin thật trồi lên rõ hơn.
- **Cần 1 đơn vị đo ổn định để tính toán (domain vật chất):** không thể tính "return", "ATR", "volatility" nếu không có 1 đơn vị thời gian/lượng giao dịch cố định để so sánh across time. Bar là đơn vị đo, không phải bản thân là 1 "chiến lược".

**Kết luận của mục này:** timeframe không phải là 1 lựa chọn "phong cách trading" (aggressive/scalping vs. dài hạn) như retail hay trình bày — nó là 1 giải pháp kỹ thuật bắt buộc cho vấn đề "dữ liệu liên tục quá nhiều để xử lý trực tiếp". Câu hỏi đúng không phải "tôi thích trade khung nào" mà là "tổng hợp dữ liệu kiểu nào thì giữ được tín hiệu thật và loại bỏ được nhiễu tốt nhất cho câu hỏi tôi đang hỏi".

## 2. Định nghĩa đúng — "timeframe" chỉ là 1 TRƯỜNG HỢP CỦA "quy tắc lấy mẫu", không phải bản thân khái niệm

Định nghĩa hẹp thường dùng: "khung thời gian" = khoảng thời gian cố định (1 phút, 1 giờ, 1 ngày) để gộp giao dịch thành 1 bar (O/H/L/C/volume).

Định nghĩa ĐÚNG, tổng quát hơn (đã xác nhận qua research — mục 1(C) của `research_timeframe_methods.md`): timeframe chỉ là **1 quy tắc phân vùng chuỗi giao dịch liên tục thành các đoạn rời rạc, không chồng lấn, mỗi đoạn tóm tắt thành vài con số cố định**. Quy tắc phân vùng phổ biến nhất là "theo đồng hồ" (cứ hết 1 phút/giờ/ngày thì đóng bar) — nhưng đây chỉ là 1 lựa chọn trong nhiều lựa chọn khả dĩ: phân vùng theo số lệnh khớp (tick bar), theo tổng khối lượng (volume bar), theo tổng giá trị đô la giao dịch (dollar bar), theo mức biến động giá đạt được (Renko/range bar), theo mất cân bằng lệnh mua/bán (imbalance bar).

Nói cách khác: "chọn timeframe" thực chất là "chọn quy tắc lấy mẫu" — thời gian đồng hồ chỉ là 1 lựa chọn quen thuộc do lịch sử (dữ liệu/sàn giao dịch đóng gói sẵn theo phút/giờ), không phải lựa chọn duy nhất hợp lý về mặt logic.

## 3. Khi nào timeframe THỰC SỰ quan trọng — cơ chế cụ thể nó thay đổi, không phải cảm tính

Đổi timeframe không phải "đổi phong cách" — nó thay đổi CƠ CHẾ CỤ THỂ theo 5 cách, độc lập với nhau:

1. **Tỷ lệ tín hiệu/nhiễu:** bar càng lớn, càng trung bình hóa nhiều nhiễu vi cấu trúc — nhưng cũng có thể trung bình hóa mất luôn tín hiệu thật nếu tín hiệu đó vốn chỉ tồn tại ở quy mô ngắn. Không có hướng nào "luôn tốt hơn" — phụ thuộc tín hiệu đang tìm có bản chất ngắn hạn hay dài hạn.
2. **Tỷ lệ chi phí cố định/R đạt được (chính là phát hiện lớn nhất của dự án này — Track A/B):** chi phí spread $0,24/lệnh là CỐ ĐỊNH bất kể timeframe, nhưng ATR (biên độ đạt được) co giãn rất mạnh theo timeframe — H1 ATR ~$23, D1 ATR ~$100, M1/M5 ATR nhỏ hơn nhiều. Bar càng nhỏ → R đạt được càng nhỏ → tỷ trọng chi phí cố định trên mỗi R càng LỚN (đã thấy rõ ở M1 — chi phí Standard chiếm tỷ lệ rất lớn so với ATR). Bar càng lớn → R lớn hơn nhưng SL tính bằng $ cũng lớn hơn, có thể vượt quá tỷ lệ an toàn của vốn $200 (D1 = 99,8% vốn/lệnh, đã bị loại vì đúng lý do này).
3. **Timeframe = chọn NHÓM người tham gia thị trường nào đang chi phối:** thị trường không phải 1 tác nhân đồng nhất — HFT/market maker hoạt động ở mili-giây, day-trader ở phút/giờ, swing trader ở ngày/tuần, quỹ vĩ mô ở tháng/năm. 1 cơ chế thật ở quy mô này (ví dụ time-series momentum — thật ở quy mô THÁNG) có thể hoàn toàn không tồn tại ở quy mô khác (H1 — dự án đã Reject qua F3) vì đó là 2 "trò chơi" khác nhau, do 2 nhóm tác nhân khác nhau chi phối. Đây là lý do sâu nhất, quan trọng hơn cả lý do thống kê — chọn timeframe = chọn ĐANG NGHIÊN CỨU NHÓM TÁC NHÂN NÀO, không chỉ là chọn 1 tham số kỹ thuật.
4. **Tính chất thống kê của chính bar (López de Prado):** bar theo đồng hồ có phân phối không chuẩn/phương sai không đều vì hoạt động thị trường tự nó không đều theo đồng hồ (dồn cục quanh tin tức/mở phiên — chính là A1/A3/E2/E3 đã Confirmed). Điều này ảnh hưởng ĐỘ TIN CẬY của mọi kiểm định thống kê chạy trên timeframe đó, độc lập với việc có tín hiệu thật hay không.
5. **Số lượng quan sát (statistical power):** bar càng nhỏ, càng nhiều quan sát (nhiều power hơn để phát hiện hiệu ứng nhỏ) nhưng cũng nhiều tương quan chồng lấn hơn (cần decluster); bar càng lớn, càng ít quan sát (power thấp hơn, khó đạt ý nghĩa thống kê) nhưng mỗi quan sát độc lập hơn.

## 4. Cách dùng đúng — nguyên tắc áp dụng

Từ 4 mục trên, suy ra cách dùng đúng, không phải "layer 3 khung vì ai cũng làm vậy":

- **Chọn timeframe DỰA VÀO cơ chế đang muốn kiểm chứng, không phải sở thích.** Nếu giả thuyết là "phiên overlap thanh khoản cao dẫn tới biến động lớn hơn" (A1) — phải dùng bar đủ nhỏ để thấy cấu trúc trong-ngày (H1 trở xuống), dùng D1 sẽ xóa mất hiện tượng. Nếu giả thuyết là "xu hướng vĩ mô kéo dài" (time-series momentum) — phải dùng bar đủ lớn (tuần/tháng), dùng H1 sẽ không bao giờ thấy được vì đó không phải quy mô cơ chế đó vận hành.
- **Luôn tính lại chi phí cố định/R (mục 3.2) TRƯỚC khi tin bất kỳ kết quả nào ở 1 timeframe mới** — đây là bài học đắt nhất của toàn dự án (SL=2×ATR chưa từng reframe theo $200 cho tới rất muộn). Không có timeframe nào "an toàn mặc định" — luôn phải tính cụ thể bằng $ so với vốn thật.
- **Dùng nhiều timeframe cùng lúc (MTF) CHỈ KHI đã kiểm chứng riêng biệt từng lớp có cơ chế thật, không phải vì "3 màn hình nghe có vẻ chuyên nghiệp".** Nếu timeframe cao không có cơ chế thật ở đó (ví dụ momentum không tồn tại ở D1 XAUUSD — hiện là Unknown, chưa test), thì "lấy bias từ D1" chỉ là thêm nhiễu, không phải thêm thông tin — đúng nguyên tắc domain/pattern/constraint: mỗi lớp timeframe cũng cần qua đúng quy trình Confirm/Reject riêng, không được mặc định "cứ có nhiều timeframe hơn là tốt hơn".
- **Coi timeframe là 1 THAM SỐ, chịu cùng kỷ luật bằng chứng như mọi tham số khác trong dự án** (SL width, ngưỡng volume...) — không phải 1 "triết lý trading" đứng ngoài kỷ luật verify/permutation test/decluster đã áp dụng cho mọi thứ khác.

## 5. Áp cụ thể vào tình trạng dự án hiện tại

- **H1** — đã test cơ chế thật (đúng nhóm tác nhân day-trading/session), đóng dứt điểm sau 14+ nhóm domain.
- **D1** — đóng vì lý do mục 3.2 (chi phí SL/vốn), CHƯA từng test lại cơ chế mục 3.3 (momentum/time-series momentum có thật ở D1 XAUUSD không — Unknown, khác câu hỏi đã đóng).
- **M15/M30** — chưa test cơ chế nào ở đây với kỷ luật trưởng thành, VÀ chưa tính lại tỷ lệ chi phí/R (mục 3.2) — cả 2 phần đều còn mở, đúng theo đúng quy trình mục 4 nói trên (không phải "thử ngẫu nhiên", mà phải tính chi phí/R trước khi test tín hiệu).
- **Volume/dollar bar** — đổi hẳn quy tắc lấy mẫu (mục 2), gắn trực tiếp domain đã Confirmed (A1/A3/E2/E3/C3) — hướng có căn cứ nhất nếu muốn thử tiếp.
