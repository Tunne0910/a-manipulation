# Prompt cho Claude Code — kéo dữ liệu COT (Commitment of Traders) gold + test sơ bộ

## Bối cảnh

Task #54 (research phương pháp trading rộng hơn, domain map A-K đã trưởng thành): COT positioning là ứng viên MỚI, ưu tiên cao nhất trong đợt khảo sát này — domain hoàn toàn khác (vị thế của người tham gia thị trường thật, không phải suy diễn từ price action), chưa bị đóng bởi 6 lần Reject trước (mọi lần trước đều là biến thể "bracket/fade tại 1 mốc thời gian dự đoán trước" — COT không thuộc lớp pattern-archetype đó).

Đã thử kéo trực tiếp từ Cowork (thư viện Python `cot_reports`, gọi `cftc.gov`) nhưng sandbox Cowork chặn hết traffic ra ngoài (kể cả google.com — giới hạn mạng chung, không riêng gì CFTC). Cần Claude Code (máy thật, có internet bình thường) làm việc này.

## Việc cần làm

1. **Cài thư viện `cot_reports`** (`pip install cot_reports`) hoặc gọi trực tiếp CFTC Public Reporting API (`https://publicreporting.cftc.gov`) nếu thư viện không ổn định — ưu tiên **Legacy Futures-only report** cho gold, mã thị trường `GOLD - COMMODITY EXCHANGE INC.` (kiểm tra tên chính xác trong cột `Market and Exchange Names` khi tải về, có thể có nhiều biến thể tên).

2. **Kéo toàn bộ lịch sử có sẵn** (Legacy Report có từ 1986, nhưng để nhất quán với dữ liệu giá đang có trong dự án, chỉ cần từ 2014 trở đi là đủ — khớp `xauusd_d1.csv`). Lưu ra CSV thô vào `data/cot_gold_weekly.csv` với ít nhất các cột: ngày báo cáo (`Report_Date_as_MM_DD_YYYY` hoặc tương đương), `Noncommercial Positions-Long (All)`, `Noncommercial Positions-Short (All)`, `Commercial Positions-Long (All)`, `Commercial Positions-Short (All)`, `Open Interest (All)`.

3. **Tính net position** cho từng nhóm: `noncommercial_net = long - short` (Managed Money/quỹ đầu cơ — đại diện cho "smart money" hoặc "dumb money" tùy trường phái, cần TỰ TEST không giả định trước), `commercial_net = long - short` (producer/merchant, thường coi là hedger).

4. **Định nghĩa "extreme" TRƯỚC KHI nhìn kết quả tương quan** (tránh HARKing — đây là yêu cầu bắt buộc, không phải tùy chọn): tính z-score của `noncommercial_net` trên cửa sổ rolling 2 năm (104 tuần) và 3 năm (156 tuần) — báo cáo cả 2, không chọn cái nào "đẹp hơn" sau khi thấy kết quả. "Extreme long" = z-score > +1.5 (percentile ~93 nếu phân phối chuẩn); "extreme short" = z-score < −1.5.

5. **Test giả thuyết contrarian cụ thể** (pre-register rõ trước khi chạy): "Khi `noncommercial_net` z-score > +1.5 (extreme long), return D1 trung bình TUẦN SAU (t+1 đến t+5 ngày làm việc kể từ ngày báo cáo, tôn trọng độ trễ công bố 3 ngày — dùng giá TẠI/SAU ngày công bố thứ Sáu, KHÔNG dùng giá tại ngày báo cáo thứ Ba vì thông tin đó Claude Code lúc đó chưa công bố) có ÂM hơn baseline không (kỳ vọng: quá mua → điều chỉnh)?" Tương tự cho extreme short (kỳ vọng dương hơn baseline). Dùng permutation test (shuffle nhãn "extreme" hay không, giữ nguyên chuỗi giá) — đúng phương pháp dự án đã dùng xuyên suốt cho C1/C2/E3/L.

6. **Test riêng cả 2 cửa sổ rolling (2 năm, 3 năm)** — báo cáo cả 2 kết quả, không chỉ chọn 1.

## Không cần làm

- KHÔNG cần viết EA MQL5 ở bước này — đây là bước lọc sơ bộ (giống các Nhóm G/K/L khác), chỉ cần Python. Nếu tín hiệu đủ mạnh sau bước lọc này, Cowork sẽ soạn đặc tả chiến lược riêng cho bước tiếp theo (giữ lệnh nhiều ngày/tuần, khác hẳn kiến trúc bracket-order H1 hiện có).
- KHÔNG cần test Disaggregated Report hay Traders in Financial Futures report — chỉ Legacy Report đủ cho bước lọc sơ bộ này.
- KHÔNG cần gắn demo/live.

## Báo cáo lại

Theo mẫu các báo cáo trước: nêu rõ n tuần lấy được, kết quả permutation test cho cả 4 tổ hợp (extreme long/short × cửa sổ 2 năm/3 năm), và kết luận rõ: COT positioning có đáng theo đuổi thành 1 chiến lược cụ thể không, hay Reject ở bước lọc sơ bộ này.
