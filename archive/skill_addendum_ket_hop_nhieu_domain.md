# Bổ sung đề xuất cho skill market-truth — Kết hợp nhiều domain ("Lego logic")

**Vị trí đề xuất:** thêm vào cuối `references/domain-thi-truong.md` (phần domain/pattern/constraint), có link chéo tới `references/domain-con-nguoi.md`. Đây KHÔNG phải 1 lăng kính thứ 4 — là hệ quả của áp dụng cả 3 lăng kính gốc cùng lúc lên bài toán "ghép nhiều mảnh đã Confirmed lại với nhau", nên đặt trong domain-thi-truong.md (nơi domain/pattern/constraint đã sống) chứ không tách file riêng.

---

## Kết hợp nhiều domain đã Confirmed — không phải phép cộng, mà là lắp ráp đúng vai trò

Khi đã có nhiều domain/pattern Confirmed độc lập (qua kỷ luật domain/pattern/constraint ở trên) và muốn kết hợp chúng thành 1 hệ thống, đừng coi đây là bài toán thống kê thuần túy (ném hết vào 1 model, hay AND nhiều điều kiện lại). Coi mỗi domain/pattern như 1 mảnh ghép có 3 thuộc tính, mỗi thuộc tính trả lời bởi 1 lăng kính gốc — hiểu sai 1 trong 3 sẽ lắp sai, dù bản thân domain đó đã Confirmed đúng:

- **Vật chất — kích cỡ THẬT:** domain này lớn cỡ nào sau khi trừ hết giới hạn cứng (vốn, chi phí, statistical power)? Một domain có thể "lớn" ở cấp thị trường (hiệu ứng tâm lý mạnh, ví dụ loss aversion) nhưng "nhỏ" ở cấp khai thác được (bị chi phí giao dịch/vốn nhỏ bóp lại). Luôn tách 2 con số này (xem R gộp vs R ròng) trước khi gán "kích cỡ" cho 1 mảnh.
- **Thị trường — hình dạng/vai trò:** đây là domain thật (cơ chế hệ thống bền, không phụ thuộc cách khai thác cụ thể) hay chỉ là pattern (cưỡi trên 1 domain khác)? Vai trò cụ thể nó có thể đóng trong 1 hệ thống là gì — trả lời "KHI NÀO" (time-context, ví dụ cấu trúc phiên), "SẮP CÓ GÌ" (trigger/timing, ví dụ volume dẫn trước biến động), "HƯỚNG NÀO" (directional), hay "RỦI RO/KÍCH CỠ" (dùng để co giãn SL/thời gian giữ lệnh, ví dụ volatility clustering)? Một hệ thống ghép nhiều mảnh CÙNG vai trò (ví dụ 2 mảnh đều trả lời "hướng nào") thường thừa/nhiễu nhau, không cộng hưởng — giống ghép 2 cái đầu Lego vào nhau thay vì đầu+thân.
- **Con người — quy mô tác nhân/thời gian tự nhiên:** nếu domain có gốc tâm lý/hành vi, nó tự nhiên vận hành ở quy mô thời gian nào, do NHÓM tác nhân nào (retail phút-giờ, quỹ tháng-năm, HFT mili-giây)? Đây chính là "context" — lắp 1 mảnh đúng hình dạng nhưng SAI quy mô thời gian (ví dụ dùng logic momentum vốn chỉ có bằng chứng ở quy mô THÁNG rồi áp cho quyết định H1 day-trading) là lỗi giống "lắp giường vào phòng vệ sinh" — hiểu đúng object nhưng đặt sai bối cảnh.

**Quy trình khi ghép:** trước khi ghép ≥2 domain/pattern, viết ra rõ ràng cho MỖI mảnh: (1) kích cỡ thật sau vật chất, (2) vai trò thị trường nó đóng, (3) quy mô tác nhân/thời gian con người nó thuộc về. Chỉ ghép các mảnh có vai trò KHÁC NHAU (bổ trợ, không trùng lặp câu hỏi), và luôn kiểm tra quy mô thời gian của toàn hệ thống ghép có khớp với quy mô của TỪNG mảnh hay không.

**Đánh đổi cần biết trước:** ghép càng nhiều mảnh, mẫu dữ liệu độc lập càng thu hẹp (mỗi điều kiện thêm vào lọc bớt số sự kiện thỏa mãn) — hiệu ứng gộp có thể lớn hơn (mảnh cộng hưởng đúng vai trò) nhưng ý nghĩa thống kê có thể yếu đi vì mẫu nhỏ. Đây là đánh đổi cấu trúc, không tránh được bằng cách ghép khéo hơn — chỉ tránh được bằng cách có mảnh gốc đủ mạnh hoặc dữ liệu đủ dài.

**Ví dụ đối chiếu (từ dự án XAUUSD):** ghép G2 (hướng) + E4 (hướng, yếu) → cả 2 cùng vai trò "hướng", kết quả tệ đi (nhiễu chồng nhiễu). Ghép A1/A3 (khi nào) + E3 (trigger) + wick_ratio_down (hướng) → 3 vai trò khác nhau, bổ trợ đúng cấu trúc → R gộp lớn hơn, R ròng bớt âm hơn (dù mẫu nhỏ đi, chưa đạt ý nghĩa thống kê) — khác biệt về CHẤT, không chỉ về số liệu.
