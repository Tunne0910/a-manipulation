# Phase 6 — Đặc tả chiến lược "NewsStraddleBreakout" (Nhóm I, 2026-07-03)

**Trạng thái: Proposed — soạn để chuyển Claude Code code EA + demo test, KHÔNG chạm vốn thật cho tới khi qua checkpoint sự kiện đầu tiên (xem mục 7).**

**Khác biệt với GoldFadeBreakout (Phase 6 cũ):** trigger là THỜI ĐIỂM LÊN LỊCH TRƯỚC (giờ công bố tin vĩ mô), không phải price-action/swing. Toàn bộ căn cứ thống kê ở `hypotheses_to_test.md` mục Nhóm I (I1-I8) — đã qua permutation test (p=0,00000), walk-forward 2 nửa 2017-2021/2021-2026 đều dương, bootstrap CI dương, không phụ thuộc outlier, long/short cân bằng (p=0,512), decluster không cần (sự kiện tin thưa, không chồng lấn).

---

## 1. Nguồn sự kiện (trigger)

4 loại, dùng đúng file đã có sẵn trong `data/` (đã verify độc lập, khớp nguồn chính thức BLS/ALFRED/Fed):

| Loại | File | Giờ công bố (ET) | Ghi chú |
|---|---|---|---|
| NFP | `nfp_release_dates.csv` | 8:30 | |
| CPI | `cpi_release_dates.csv` | 8:30 | |
| FOMC | `fomc_dates.csv` | 14:00 | |
| Jobless Claims | `jobless_claims_release_dates.csv` | 8:30 | Hàng tuần, KHÔNG phải luôn Thứ Năm (95,7% Thứ Năm, còn lại dời do lễ) — dùng ĐÚNG ngày trong file, không suy diễn "mọi Thứ Năm" |

Quy đổi ET→UTC phải DST-aware (dùng đúng logic đã có ở `analysis/gen_news_blackout.py`, không viết lại). Bar tham chiếu = bar H1 chứa (hoặc bắt đầu ngay sau) thời điểm công bố, làm tròn xuống giờ (`floor("h")`).

## 2. Entry — bracket pending order quanh range trước tin

- **Range tham chiếu** = high/low của bar H1 NGAY TRƯỚC bar sự kiện (bar sự kiện - 1).
- Tại bar sự kiện, đặt đồng thời 2 lệnh chờ: **buy-stop tại range_high**, **sell-stop tại range_low**, khối lượng cố định **0,01 lot**.
- Cửa sổ chờ khớp: **K bar kể từ bar sự kiện** — K=2 cho NFP/CPI/FOMC, K=1 cho Jobless Claims (đã test riêng, K khác nhau theo loại tin cho kết quả tốt nhất).
- Bên nào khớp trước → hủy ngay lệnh chờ còn lại (tránh double exposure nếu giá biến động 2 chiều sau đó).
- Nếu hết K bar mà KHÔNG bên nào khớp → hủy cả 2 lệnh chờ, không giao dịch sự kiện đó.
- Nếu cả 2 bên cùng khớp trong 1 bar (range quá hẹp, cả 2 mức bị chạm cùng lúc) → **hủy cả 2, không vào lệnh** (tình huống không rõ hướng, đã loại trong backtest Python để tránh nhiễu — giữ nguyên logic này).
- **Trùng bar giữa CPI/NFP và Jobless Claims (đã phát hiện xảy ra ở 29/797 bar sự kiện, 3,6% — xem `rule_corrections.md` 2026-07-04):** ưu tiên cấu hình CPI/NFP/FOMC (K=2, N=10), **bỏ qua hoàn toàn lệnh Claims của bar đó** (không đặt 2 cặp bracket cùng lúc). Lý do: NFP/CPI/FOMC có edge mạnh hơn rõ rệt (I2 bội số ATR cao hơn, I3/I6 PnL/lệnh gấp ~3 lần Claims) — ưu tiên sự kiện tác động lớn hơn đã có căn cứ thống kê. Đây là điểm khác với backtest Python gốc (vốn tính cả 2 lệnh độc lập trên bar trùng) — sai lệch nhỏ (~3,6% tổng PnL lịch sử), đã ghi nhận, không cần dừng lại chờ thêm xác nhận.

## 3. Exit

- **Stop-loss = giá vào lệnh ∓ 2,0 × ATR(14)**, ATR tính tại bar sự kiện (KHÔNG nhìn trước, dùng giá trị ATR đã đóng tại thời điểm đó).
- **Không có take-profit cố định** — giữ lệnh đến khi:
  - (a) chạm SL, HOẶC
  - (b) hết **N bar kể từ bar VÀO LỆNH** (không phải bar sự kiện) — N=10 cho NFP/CPI/FOMC, N=1 cho Jobless Claims — đóng lệnh tại giá thị trường lúc đó.
- Đã test và xác nhận: SL=2×ATR giữ ~98% edge so với không SL, cắt đuôi rủi ro tệ nhất >60% (`hypotheses_to_test.md` mục I5) — KHÔNG tự ý đổi hệ số SL khi code trừ khi có lý do rõ ràng ghi lại.

## 4. Risk management ($200 vốn thật, 1:1000 đòn bẩy)

- Lot cố định 0,01 (lot tối thiểu phổ biến) — đã dùng đúng số này trong mô phỏng Monte Carlo (`hypotheses_to_test.md` I7).
- **Rủi ro tối đa/lệnh ở SL ≈ $12,30 (khoảng 6,15% vốn $200)** — đã biết và CHẤP NHẬN cho giai đoạn hiện tại (demo, chưa chạm vốn thật) — không cần giảm thêm vì lot đã ở mức tối thiểu.
- **Không mở lệnh mới nếu đang có lệnh khác đang mở** (tránh chồng rủi ro — dù các sự kiện thường cách xa nhau, vẫn nên có ràng buộc rõ để tránh trường hợp hiếm gặp).
- **Bổ sung an toàn (chưa test trong Python, đề xuất thêm khi code EA):** nếu spread tại bar sự kiện vượt ngưỡng bất thường (ví dụ >1000 điểm, gấp ~4 lần mức bình thường ~240-280 điểm đã biết) — hủy lệnh chờ, không giao dịch sự kiện đó (bảo vệ khỏi anomaly thực thi/broker, chưa có trong backtest gốc vì dữ liệu spread lịch sử không đáng tin — đây là safety net thực tế, không phải rule đã test).

## 5. KHÔNG dùng PPI/Retail Sales/ISM PMI

Đã test PPI/Retail Sales — edge không đủ mạnh/nhất quán (`hypotheses_to_test.md` mục I6, p=0,055 và p=0,368 ở cấu hình N dài). ISM PMI chưa lấy được dữ liệu. **KHÔNG thêm 3 loại này vào EA ở phiên bản đầu** — giữ đơn giản với 4 loại đã verify (NFP/CPI/FOMC/Jobless Claims).

## 6. Yêu cầu backtest (Strategy Tester thật, không chỉ tin Python simulation)

- Chạy H1 XAUUSDm, **2017-02-27 đến hiện tại** (khớp đúng khoảng Python đã test, để đối chiếu trực tiếp số liệu — nếu lệch nhiều so với 440 lệnh/permutation test p=0,00000 đã có, cần tìm nguyên nhân trước khi tin).
- Dùng chế độ **"Every tick based on real ticks"** nếu có (độ chính xác cao nhất cho timing quanh sự kiện) — không dùng "Open prices only".
- Đối chiếu: tổng số lệnh, PnL tổng, so với kết quả Python (`hypotheses_to_test.md` I7: 440 lệnh, PnL ròng tổng $2.076,83).

## 7. Deploy demo — checkpoint bắt buộc trước khi tính đến vốn thật

- **Chỉ demo, KHÔNG chạm $200 vốn thật** cho tới khi qua checkpoint dưới đây.
- **Code review bắt buộc trước khi bật EA chạy** — Cowork sẽ đọc code trước (giống cách đã review `GoldFadeBreakout_v2.mq5`).
- **Checkpoint GO/NO-GO: sự kiện CPI 2026-07-14, 08:30 ET (12:30 UTC)** — đây là sự kiện đầu tiên EA sẽ gặp. Sau sự kiện này, Claude Code báo cáo ĐẦY ĐỦ: lệnh chờ đặt ở đâu, khớp ở đâu (nếu có), slippage thực tế bao nhiêu, log chi tiết — Cowork verify độc lập trên log/tick data trước khi quyết định có để EA tiếp tục chạy đến sự kiện tiếp theo (FOMC 28-29/7) hay dừng lại xem xét.
- Không tự động mở rộng sang vốn thật hoặc tăng lot sau checkpoint này mà không có xác nhận rõ ràng từ Mduc.

## 8. File/code convention

- Tên EA: `NewsStraddleBreakout.mq5`, đặt tại `MQL5/Experts/NewsStraddleBreakout/` (thư mục RIÊNG, không đụng vào `GoldFadeBreakout/` đã có).
- Dùng lại logic quy đổi ET→UTC DST-aware từ `gen_news_blackout.py` — không viết lại từ đầu.
- File input tin tức (4 CSV) đọc qua `FILE_COMMON` (đúng bài học đã rút ra từ GoldFadeBreakout — Strategy Tester sandbox không thấy `MQL5/Files` riêng của terminal).
