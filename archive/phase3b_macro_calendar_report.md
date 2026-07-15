# Lịch công bố Jobless Claims / PPI / Retail Sales / ISM PMI (2017-2026) — mở rộng domain tin vĩ mô Phase 3b

**Trạng thái: Proposed.** 3/4 loại tin lấy được đầy đủ, có nguồn trích dẫn xác minh được. ISM Manufacturing PMI **chưa lấy được** — xem mục 3 cho lý do và đề xuất.

---

## 1. Kết quả — 3 loại lấy được đầy đủ

Cùng phương pháp/nguồn với `nfp_release_dates.csv`/`cpi_release_dates.csv` đã có (ALFRED — St. Louis Fed archive của ngày công bố THẬT, không phải ngày dữ liệu tham chiếu, không suy diễn). Mỗi release_id được xác minh trực tiếp qua trang ALFRED (đối chiếu tiêu đề `<h1>` khớp đúng tên release) trước khi tải, không đoán số.

| Loại tin | File | Số ngày (2017-01-01 → nay) | Khoảng phủ thực tế | Nguồn (release_id đã xác minh) |
|---|---|---|---|---|
| Initial Jobless Claims | `data/jobless_claims_release_dates.csv` | 493 | 2017-01-05 → 2026-07-02 | ALFRED rid=180 "Unemployment Insurance Weekly Claims Report" — https://alfred.stlouisfed.org/release/downloaddates?rid=180&ff=txt (nguồn gốc: DOL/ETA) |
| PPI (Producer Price Index) | `data/ppi_release_dates.csv` | 120 | 2017-01-13 → 2026-06-11 | ALFRED rid=46 "Producer Price Index" — https://alfred.stlouisfed.org/release/downloaddates?rid=46&ff=txt (nguồn gốc: BLS) |
| Retail Sales (Advance Monthly) | `data/retail_sales_release_dates.csv` | 120 | 2017-01-13 → 2026-06-17 | ALFRED rid=9 "Advance Monthly Sales for Retail and Food Services" — https://alfred.stlouisfed.org/release/downloaddates?rid=9&ff=txt (nguồn gốc: Census Bureau) |

Script: `analysis/fetch_calendar2.py` (cùng pattern với `analysis/fetch_calendar.py` đã dùng cho NFP/CPI — dùng `curl.exe` qua subprocess, không dùng `requests` do lỗi `ConnectionResetError` đã gặp trước đây). ALFRED có dữ liệu xa hơn 2017 rất nhiều cho cả 3 loại (Jobless Claims từ 2009, PPI từ 1978, Retail Sales từ 1966) — không phải trường hợp thiếu lịch sử, chỉ lọc theo yêu cầu ≥2017-01-01.

**Giờ công bố chuẩn (ET) — cần cho Cowork quy đổi bar UTC/GMT tương ứng:**

| Loại tin | Giờ công bố chuẩn (ET) | Ghi chú |
|---|---|---|
| Jobless Claims | 8:30 ET | — |
| PPI | 8:30 ET | — |
| Retail Sales | 8:30 ET | — |
| ISM Manufacturing PMI | 10:00 ET | Khác nhóm — 1.5 giờ sau NFP/CPI/Claims/PPI/Retail, cần blackout window riêng nếu sau này lấy được lịch |

**Kiểm chứng đã làm (không tin mù số liệu):**
- Không trùng lặp ngày trong cả 3 file (`date.duplicated().sum() == 0`).
- Phân bố thứ trong tuần — đúng lý do tại sao task yêu cầu KHÔNG suy diễn "luôn thứ Năm"/"luôn ngày cố định":
  - Jobless Claims: 472/493 (95.7%) rơi vào thứ Năm, còn lại 17 thứ Tư + 3 thứ Sáu + 1 thứ Ba (dời do lễ) — nếu giả định "luôn thứ Năm" sẽ sai 21 ngày.
  - PPI: trải đều thứ Ba/Tư/Năm/Sáu (41 Năm, 30 Tư, 25 Ba, 24 Sáu) — hoàn toàn KHÔNG có ngày cố định, không thể suy diễn được, bắt buộc phải lấy lịch thật.
  - Retail Sales: trải đều thứ Hai-Sáu, tương tự không có pattern cố định.
- Phát hiện phụ trung thực (không phải lỗi dữ liệu): có khoảng trống bất thường quanh 2025-10 → 2025-11 ở cả 3 loại — Jobless Claims thiếu hẳn các tuần 2025-10-02 → 2025-11-13 (gap ~56 ngày so với chu kỳ 7 ngày bình thường), PPI nhảy thẳng từ 2025-09-10 sang 2025-11-25 (gap 76 ngày so với chu kỳ ~1 tháng), Retail Sales tương tự (2025-09-16 → 2025-11-25, gap 70 ngày). Đây khớp với đợt chính phủ Mỹ đóng cửa (government shutdown) tháng 10-11/2025 làm BLS/DOL/Census hoãn công bố dữ liệu — không phải lỗi ALFRED hay lỗi script, giữ nguyên không sửa/nội suy ngày thiếu.

## 2. Việc CHƯA làm được — ISM Manufacturing PMI

**Không lấy được lịch đầy đủ 2017-2026 cho ISM PMI trong phiên làm việc này.** Chi tiết những gì đã thử:

1. **ismworld.org trực tiếp** — cả trang chủ (`ismworld.org/`) lẫn trang lịch công bố chính thức (`ismworld.org/supply-management-news-and-reports/reports/rob-report-calendar/`) đều trả về HTTP 200 nhưng **redirect toàn bộ sang trang đăng nhập** (`ecommerce.ismworld.org/SSO/Login.aspx`) — xác nhận qua `curl -L` theo dõi `url_effective` cuối cùng. Đây là tường đăng nhập toàn site (khác BLS — BLS chặn bot bằng 403, ISM yêu cầu đăng nhập thành viên) — **không cố gắng vượt qua**, đúng nguyên tắc đã áp dụng với BLS trước đây.
2. **mql5.com/en/economic-calendar** — có dữ liệu nhưng chỉ hiển thị tháng-năm (vd "Jun 2026"), KHÔNG có ngày cụ thể, và chỉ có từ 05/2022 — không đủ chi tiết lẫn không đủ xa.
3. **investing.com/economic-calendar/ism-manufacturing-pmi-173** — CÓ ngày cụ thể chính xác, nhưng trang dùng phân trang JavaScript ("Show More"), fetch tĩnh chỉ lấy được **10 ngày gần nhất** (2025-10-01 → 2026-07-01). Muốn lấy đủ về 2017 cần tương tác trình duyệt thật (click "Show More" nhiều lần) — công cụ browser (Chrome extension) **không kết nối được trong phiên này** ("Claude in Chrome is not connected"), nên không thực hiện tiếp được.

**Quyết định:** KHÔNG tạo file `ism_pmi_release_dates.csv` với dữ liệu thiếu/suy diễn (vd giả định "luôn ngày làm việc đầu tháng" — đúng loại suy diễn task đã cấm rõ, và bằng chứng ở mục 1 cho thấy giả định kiểu này rất dễ sai với các loại tin khác). 10 ngày lấy được từ investing.com (2025-10 → 2026-07) không đủ giá trị thống kê để dùng, nên không lưu riêng.

**Đề xuất (chưa tự làm, cần xác nhận):**
- Thử lại việc lấy investing.com qua browser (Chrome extension) ở phiên sau khi kết nối được — có thể lấy đủ ~112 tháng (2017-01 → 2026-07) bằng cách click "Show More" lặp lại.
- Hoặc nếu có tài khoản ismworld.org (một số gói miễn phí cho phép xem lịch), user đăng nhập thủ công và cung cấp trang đã tải/export.
- Ưu tiên thấp theo đúng chỉ định ban đầu của task — 3 loại Jobless Claims/PPI/Retail Sales đã đủ dùng để Cowork bắt đầu mở rộng domain ngay, không cần chờ ISM PMI.

## File liên quan

- Script: `analysis/fetch_calendar2.py`
- Data: `data/jobless_claims_release_dates.csv` (493 dòng), `data/ppi_release_dates.csv` (120 dòng), `data/retail_sales_release_dates.csv` (120 dòng)
- Không có file cho ISM PMI (xem mục 2)
