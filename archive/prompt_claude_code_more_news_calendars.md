# Prompt cho Claude Code — Lấy lịch công bố Jobless Claims/PPI/Retail Sales/ISM PMI (2017-2026)

## Bối cảnh

Domain tin tức vĩ mô (NFP/CPI/FOMC) đang là hướng khả quan nhất Phase 3b — nhưng tần suất thấp (~2,8 sự kiện/tháng), hạn chế khả năng đạt mục tiêu tham chiếu 8-15%/tháng dù mỗi lệnh có edge tốt. Muốn mở rộng sang các sự kiện vĩ mô khác cùng cơ chế (info shock → volatility spike, đã confirm rất mạnh với NFP/CPI/FOMC).

## Việc cần làm

Lấy lịch công bố CHÍNH XÁC (không suy diễn "mọi thứ Năm" hay tương tự — rủi ro sai ngày do lễ/holiday BLS thường dời lịch) cho 4 loại tin sau, phủ **2017-01-01 đến nay**, định dạng CSV giống `data/nfp_release_dates.csv` (cột `date`, format YYYY-MM-DD):

1. **Initial Jobless Claims** — công bố hàng tuần, thường thứ Năm 8:30 ET (dùng nguồn: bls.gov hoặc dol.gov/ui, hoặc FRED series ICSA có kèm ngày công bố thật — KHÔNG dùng ngày dữ liệu tham chiếu, phải là ngày CÔNG BỐ).
2. **PPI (Producer Price Index)** — bls.gov/schedule/news_release/ppi.htm.
3. **Retail Sales** — census.gov (Advance Monthly Retail Trade), thường giữa tháng.
4. **ISM Manufacturing PMI** — ismworld.org, đầu tháng (ngày làm việc đầu tiên).

Lưu mỗi loại thành file riêng: `data/jobless_claims_release_dates.csv`, `data/ppi_release_dates.csv`, `data/retail_sales_release_dates.csv`, `data/ism_pmi_release_dates.csv` — cùng format với `nfp_release_dates.csv` đã có (chỉ cột `date`).

## Lưu ý quan trọng

- **Ghi rõ giờ công bố chuẩn cho từng loại** (ví dụ Jobless Claims/PPI/Retail Sales thường 8:30 ET, ISM PMI thường 10:00 ET) — khác giờ sẽ cần xử lý riêng khi Cowork tính bar tương ứng.
- Nếu 1 nguồn nào không có sẵn lịch sử đầy đủ về 2017 (ví dụ Jobless Claims tuần cụ thể của 2017-2018 khó tra), báo rõ khoảng phủ được thực tế, không tự nội suy/đoán ngày thiếu.
- Nếu việc lấy toàn bộ lịch sử tốn quá nhiều công sức, có thể ưu tiên **Jobless Claims trước** (tần suất cao nhất, giá trị thống kê lớn nhất nếu domain generalize) — 3 loại còn lại có thể làm sau nếu cần.

## Định dạng trả về

Báo cáo: đã lấy được bao nhiêu ngày cho mỗi loại, khoảng thời gian phủ được, nguồn cụ thể đã dùng (URL), và bất kỳ giới hạn/thiếu sót nào cần Cowork biết trước khi dùng.
