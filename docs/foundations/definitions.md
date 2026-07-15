# Definitions — XAUUSD MT5 EA

Định nghĩa chuẩn cho các thuật ngữ dùng trong chiến lược và code, để tránh mỗi lần hiểu một kiểu (trôi nghĩa) giữa các phiên làm việc và giữa Cowork / Claude Code.

**Quy tắc:** Khi một thuật ngữ được dùng trong code hoặc chiến lược mà chưa có ở đây, phải thêm định nghĩa trước khi dùng tiếp. Nếu định nghĩa cũ cần sửa, phải ghi lý do (và cân nhắc thêm entry vào `rule_corrections.md` nếu việc hiểu sai đã gây lỗi).

---

## Cách điền 1 định nghĩa

```
### Tên thuật ngữ

**Định nghĩa:** Diễn giải chính xác, không mơ hồ.

**Ví dụ cụ thể:** Ví dụ số liệu/tình huống minh họa để không hiểu sai.

**Áp dụng ở:** file/hàm/rule nào dùng thuật ngữ này.

**Cập nhật lần cuối:** YYYY-MM-DD
```

---

## Bảng thuật ngữ

### Thanh khoản (liquidity)

**Định nghĩa:** CHƯA ĐỊNH NGHĨA — cần làm rõ đang nói về thanh khoản nào: spot gold OTC liên ngân hàng, futures COMEX, hay thanh khoản nội bộ của broker MT5 (thứ duy nhất thực sự quan sát được qua MT5). Ba loại này không giống nhau và không phải lúc nào cũng di chuyển cùng chiều.

**Ví dụ cụ thể:** (chưa có)

**Áp dụng ở:** phần "5. Điều cần nghiên cứu" trong Tong_hop_tu_duy_nghien_cuu_thi_truong.md

**Cập nhật lần cuối:** 2026-07-01

---

### Kỳ vọng (expectations)

**Định nghĩa:** CHƯA ĐỊNH NGHĨA — kỳ vọng của ai, đo bằng proxy nào? Ứng viên: dữ liệu định vị COT (Commitment of Traders), skew quyền chọn, lịch kinh tế/kỳ vọng lãi suất Fed. Cần chọn proxy cụ thể và nguồn dữ liệu kiểm chứng được trước khi dùng.

**Ví dụ cụ thể:** (chưa có)

**Áp dụng ở:** phần "5. Điều cần nghiên cứu"

**Cập nhật lần cuối:** 2026-07-01

---

### Động cơ (participant motives)

**Định nghĩa:** CHƯA ĐỊNH NGHĨA — tài liệu gốc (mục 4.4) tự thừa nhận đây là thứ không quan sát trực tiếp được. Cần xác định proxy gián tiếp cụ thể (ví dụ hành vi volume bất thường quanh tin tức, phản ứng giá tại vùng thanh khoản) thay vì để ở dạng khái niệm trừu tượng.

**Ví dụ cụ thể:** (chưa có)

**Áp dụng ở:** phần "5. Điều cần nghiên cứu"

**Cập nhật lần cuối:** 2026-07-01

---

### Cấu trúc thị trường (market structure)

**Định nghĩa:** CHƯA ĐỊNH NGHĨA đầy đủ — cần làm rõ đang nói theo nghĩa microstructure học thuật (cơ chế khớp lệnh, order book, bid-ask) hay theo nghĩa phân tích kỹ thuật thông thường (vùng hỗ trợ/kháng cự, swing high/low). Hai nghĩa này khác nhau hoàn toàn và dùng nhầm sẽ gây hiểu sai xuyên suốt hệ thống.

**Phạm vi hẹp đã dùng cho Nhóm E (Proposed, 2026-07-02):** hypotheses E1/E4 trong `hypotheses_to_test.md` dùng nghĩa thứ hai — "cấu trúc thị trường" ở đây CHỈ nói về vùng đỉnh/đáy swing cũ (xác định bằng quy tắc fractal N-bar rõ ràng) và các mức giá tròn, KHÔNG phải order book/bid-ask thật (dữ liệu đó không quan sát được qua MT5 retail). Đây là phạm vi thu hẹp có chủ đích để giữ tính đo được, không phải định nghĩa đầy đủ cho toàn bộ khái niệm.

**Ví dụ cụ thể:** (chưa có, ngoài phạm vi hẹp trên)

**Áp dụng ở:** phần "5. Điều cần nghiên cứu"; hypotheses_to_test.md (E1, E4)

**Cập nhật lần cuối:** 2026-07-02

---

### Hiểu đủ / tiêu chí hội tụ (khi nào ngừng nghiên cứu nền tảng để bắt đầu lắp ráp EA)

**Định nghĩa:** CHƯA ĐỊNH NGHĨA — mục tiêu "hiểu đúng mọi thứ về thị trường" không có điểm dừng tự nhiên (thị trường là hệ hở, dữ liệu luôn thiếu — xem mục 4 trong Tong_hop_tu_duy_nghien_cuu_thi_truong.md). Cần thay bằng tiêu chí cụ thể, đo được, ví dụ: đã có giả thuyết về N cơ chế cốt lõi kèm proxy dữ liệu kiểm chứng được, và đã test giả thuyết đó trên dữ liệu lịch sử XAUUSD với kết quả nhất quán tối thiểu qua M giai đoạn thị trường khác nhau. Không có tiêu chí này thì giai đoạn "nghiên cứu bản chất" có nguy cơ kéo dài vô hạn.

**Ví dụ cụ thể:** (chưa có — cần user hoặc quá trình nghiên cứu tiếp theo đề xuất)

**Áp dụng ở:** quyết định "Phương pháp tiếp cận: hiểu cơ chế/tâm lý/thống kê trước" trong decision_log.md

**Đề xuất cụ thể (Proposed, chưa Confirmed):** xem cuối file `hypotheses_to_test.md` — coi là "đủ nền" cho một nhóm cơ chế khi ≥ 70% giả thuyết thuộc nhóm đó được kiểm định nhất quán qua ≥ 2 giai đoạn thị trường khác tính chất. Cần user xác nhận hoặc chỉnh ngưỡng.

**Cập nhật lần cuối:** 2026-07-01

---

### Nhóm quốc gia "căng thẳng địa chính trị cao" (cho hypothesis D2)

**Định nghĩa (Proposed 2026-07-02, CHƯA Confirmed — cần bạn xác nhận hoặc chỉnh tiêu chí trước khi chạy D2):** một quốc gia được xếp vào nhóm "căng thẳng cao" (từ mốc 2022) nếu thỏa **≥1** trong các tiêu chí sau:
- (a) Chịu trừng phạt cấp nhà nước (state-level) đáng kể từ Mỹ/OFAC hoặc EU tính đến 2022 trở đi (không tính trừng phạt cá nhân/công ty đơn lẻ) — ví dụ ứng viên: Nga, Iran, Bắc Triều Tiên, Venezuela, Syria, Belarus, Myanmar. Nguồn kiểm chứng: danh sách trừng phạt công khai của OFAC (treasury.gov) / EU sanctions map.
- (b) Được chính World Gold Council trích dẫn trong khảo sát "Central Bank Gold Reserves Survey" hàng năm là quốc gia có nêu lý do mua vàng liên quan "de-dollarization" / "phòng vệ trừng phạt" / rủi ro địa chính trị — cần trích dẫn cụ thể báo cáo/năm khi dùng.
- (c) (Tiêu chí thay thế thô hơn, có thể dùng làm robustness check) Thành viên khối BRICS+ tính đến thời điểm mở rộng 2023, do khối này công khai thảo luận sáng kiến phi đô la hóa.

Nhóm "bình thường" = mọi quốc gia còn lại có báo cáo dữ liệu dự trữ vàng, không thuộc bất kỳ tiêu chí nào ở trên.

**Ví dụ cụ thể:** Nga (a, b), Trung Quốc (b, c — thường được WGC trích dẫn động cơ đa dạng hóa dự trữ dù không bị trừng phạt trực tiếp — cần quyết định có tính TQ vào nhóm cao hay không, đây là ranh giới không rõ ràng cần bạn quyết định), Ba Lan/Singapore (không thuộc nhóm nào — nhóm bình thường).

**Vấn đề còn mở, cần bạn quyết định trước khi chạy D2:**
1. Quốc gia thỏa tiêu chí (c) nhưng không thỏa (a)/(b) (ví dụ Trung Quốc, Ấn Độ, Brazil, UAE, Ai Cập, Ethiopia — thành viên BRICS+ nhưng không bị trừng phạt trực tiếp) — có tính vào nhóm "cao" không, hay cần một nhóm thứ 3 "trung bình"?
2. Nguồn dữ liệu dự trữ vàng theo quốc gia theo thời gian: chưa tìm được endpoint tải trực tiếp từ Goldhub (trang `gold-reserves-by-country` không có `data-chart-data-endpoint` như trang demand-by-country). Ứng viên thay thế: IMF International Financial Statistics (IFS) series "Gold, Reserves" theo quốc gia — chưa xác minh có API công khai tải được hay không, cần kiểm tra riêng nếu D2 được xác nhận triển khai.

**Áp dụng ở:** hypotheses_to_test.md (D2)

**Cập nhật lần cuối:** 2026-07-02

---

### Cơ chế hình thành biến động (volatility formation mechanism)

**Định nghĩa:** CHƯA ĐỊNH NGHĨA — cần cụ thể hóa: biến động do chồng lấn phiên giao dịch (London/New York), do sự kiện tin tức lịch (NFP, CPI, Fed), do khoảng trống thanh khoản, hay tổ hợp nhiều yếu tố theo tỷ trọng nào.

**Ví dụ cụ thể:** (chưa có)

**Áp dụng ở:** phần "5. Điều cần nghiên cứu"

**Cập nhật lần cuối:** 2026-07-01
