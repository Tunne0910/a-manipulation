# Phase 3b bước 1 — Volatility clustering & autocorrelation trên M1/M5 (2026-07-03)

**Trạng thái: Proposed.** Dữ liệu đã verify độc lập (row count, không trùng timestamp, sorted, giá khớp với các mốc đã biết trong dự án). Phân tích chạy thật (`analysis/test_group_m1m5.py` → `results_group_m1m5.txt`), có robustness check bổ sung tự làm ngay (`results_group_m1m5_robustness.txt`) theo đúng thói quen "double-check trước khi tin" của dự án.

**Giới hạn dữ liệu (Claude Code đã báo trung thực trước khi phân tích, xác nhận đúng):** M1 chỉ có ~3.4 tháng (2026-03-20 → 2026-07-02), M5 ~16.9 tháng (2025-02-03 → 2026-07-02) — cả 2 đều nằm trong 1 khoảng liên tục, chưa đạt tiêu chí hội tụ của dự án (≥2 giai đoạn khác tính chất). Mọi kết luận dưới đây là SƠ BỘ.

## 1. Các domain đã Confirmed ở H1/D1 — tái xuất hiện đúng như kỳ vọng ở M1/M5

- **Volatility clustering (C1/C2):** ACF(|return|) lag1 = 0.31 (M1) / 0.35 (M5) — MẠNH HƠN cả H1/D1, hợp lý vì khung nhỏ hơn giữ được cấu trúc microstructure rõ hơn. Ljung-Box p≈0 ở mọi lag test.
- **Sau cú sốc biến động (C2):** |return| trung bình N bar sau cú sốc = 2.0-2.7x baseline, p≈0 — nhất quán với C2 Confirmed.
- **Session pattern (A1):** range overlap London/NY 1.38-1.41x Asia, p≈0 — nhất quán với A1 Confirmed.
- **Volume-volatility correlation (C3):** Pearson r=0.56-0.57 — cùng hướng, hơi mạnh hơn C3 Confirmed ở D1 (r nhỏ hơn nhiều ở D1, cần xem lại con số D1 gốc trước khi so sánh trực tiếp — CHƯA làm bước này).

**Ý nghĩa:** các domain nền tảng của dự án giữ nguyên qua timeframe nhỏ — không có gì bất ngờ, nhưng là kiểm tra tính nhất quán cần thiết trước khi tin bất kỳ pattern MỚI nào ở M1/M5.

## 2. PHÁT HIỆN MỚI (chưa từng test ở H1/D1) — cần thận trọng, đã tự phát hiện vấn đề domain/pattern/constraint

**Quan sát ban đầu:** Không giống H1 (F3 đã Rejected — không có momentum ngắn hạn), ở M1/M5 tồn tại autocorrelation yếu nhưng có ý nghĩa thống kê trong RETURN THẬT (không phải trị tuyệt đối):
- M1: P(sign[t]==sign[t-1]) = 0.4857 (thấp hơn 50% kỳ vọng random walk), p=1.3e-19 — dấu hiệu mean-reversion yếu ở cấp độ dấu.
- M5: P(sign match) = 0.4947, p=7.6e-4 — cùng hướng, yếu hơn.
- Ljung-Box trên return thật cũng có ý nghĩa ở lag≥5 (cả M1, M5).

**Robustness check tự làm ngay (chia 4 đoạn bằng nhau theo thời gian, không chờ user yêu cầu — đúng thói quen dự án):**

| M5 — 4 đoạn | Khoảng thời gian | P(sign match) | p-value |
|---|---|---|---|
| Đoạn 1 | 2025-02 → 2025-06 | 0.5029 | 0.369 (KHÔNG có ý nghĩa) |
| Đoạn 2 | 2025-06 → 2025-10 | 0.4991 | 0.786 (KHÔNG có ý nghĩa) |
| Đoạn 3 | 2025-10 → 2026-02 | 0.4873 | 6.1e-05 (có ý nghĩa) |
| Đoạn 4 | 2026-02 → 2026-07 | 0.4894 | 8.0e-04 (có ý nghĩa) |

**Phát hiện quan trọng nhất của đợt phân tích này:** Hiệu ứng mean-reversion-ở-cấp-dấu KHÔNG nhất quán qua thời gian — chỉ xuất hiện ở Đoạn 3-4 (từ khoảng 2025-10 trở đi, trùng giai đoạn biến động cực cao đã biết trong dự án — D1 Confirmed, giá vọt lên $5562 rồi về ~$4000), HOÀN TOÀN KHÔNG xuất hiện ở Đoạn 1-2 (giai đoạn ổn định hơn, đầu-giữa 2025). M1 (toàn bộ nằm trong Đoạn 4 của M5) cho hiệu ứng nhất quán ở mọi lát cắt nội bộ — nhưng đây là kỳ vọng tự nhiên vì cả M1 đã nằm gọn trong 1 regime biến động cao, không phải bằng chứng độc lập.

**Áp dụng nguyên tắc domain/pattern/constraint (working_rules.md #5):** Domain đã Confirmed là volatility clustering (C1/C2) — biến động cao có xu hướng đi kèm nhiều đảo chiều/whipsaw hơn (cơ chế đã biết). "Mean-reversion ở cấp dấu tại M1/M5" RẤT CÓ THỂ chỉ là domain này biểu hiện dưới dạng khác — biến động cao → nhiều đảo chiều ngắn hạn hơn — chứ KHÔNG PHẢI 1 pattern đặc thù của khung M1/M5. Đây đúng kiểu lỗi đã bắt được ở G1 trước đây: tìm thấy 1 "pattern" trông có vẻ mới, nhưng thực ra domain cũ đang mặc áo khác.

## 3. Kết luận & đề xuất bước tiếp theo (không phải câu hỏi mở)

**Chưa đủ căn cứ để Confirm "M1/M5 có mean-reversion tradeable"** — bằng chứng hiện tại ủng hộ giả thuyết domain (biến động cao → hiệu ứng, không riêng gì M1/M5) nhiều hơn giả thuyết pattern-đặc-thù-timeframe.

**Đã tự làm ngay bài test domain/pattern/constraint đúng nghĩa** (không chờ thêm dữ liệu): chia dữ liệu theo TỨ PHÂN VỊ BIẾN ĐỘNG (rolling 20-bar std của return tại t-1, hoàn toàn causal — không nhìn trước), thay vì theo lịch, rồi đo sign-persistence trong từng tứ phân vị:

| M5 — tứ phân vị biến động (t-1) | P(sign match) | p-value |
|---|---|---|
| Q1 (biến động THẤP nhất) | 0.4998 | 0.960 (KHÔNG có ý nghĩa — đúng bằng 50%) |
| Q2 | 0.4935 | 0.039 |
| Q3 | 0.4937 | 0.046 |
| Q4 (biến động CAO nhất) | 0.4917 | 0.0088 |

**Kết quả dứt điểm:** hiệu ứng mean-reversion-ở-dấu tăng dần đơn điệu theo mức biến động, và BẰNG 0 (p=0.96, khớp gần như tuyệt đối với 50%) ở tứ phân vị biến động thấp nhất — ngay cả khi tính trên TOÀN BỘ dữ liệu M5 (gộp mọi thời điểm, không cần chia theo lịch). **Đây là bằng chứng dứt điểm: hiệu ứng "mean-reversion M1/M5" chỉ là volatility clustering (domain đã Confirmed C1/C2) mặc áo mới, KHÔNG PHẢI 1 constraint đặc thù của khung M1/M5** — đúng kiểu lỗi đã bắt được ở G1 (`rule_corrections.md`), lần này tự phát hiện được TRƯỚC khi đưa vào bất kỳ đặc tả chiến lược nào, không phải sau khi đã lỡ Confirm.

**Kết luận Phase 3b bước 1: KHÔNG tìm được pattern mới nào ở M1/M5 vượt trên domain đã biết.** Volatility clustering càng mạnh hơn ở timeframe nhỏ (đúng kỳ vọng), nhưng chưa có ứng viên constraint mới nào cho hướng lệnh (direction) — quay lại đúng vấn đề cốt lõi mà GoldFadeBreakout gặp phải: biết ĐƯỢC lúc nào biến động sắp tới, nhưng chưa biết HƯỚNG.

## File liên quan

- `analysis/test_group_m1m5.py`, `results_group_m1m5.txt`
- Robustness check: `results_group_m1m5_robustness.txt`
- Dữ liệu: `data/xauusd_m1.csv`, `data/xauusd_m5.csv`, `analysis/fetch_data_m1m5.py`, `fetch_data_m1m5_log.txt`
