# Prompt cho Claude Code — kiểm tra khả thi + kéo tick thật Dukascopy cho XAUUSD (song song, không chặn ML ensemble)

## Bối cảnh

Quyết định [2026-07-05] (áp dụng skill `market-truth`, lăng kính Meadows leverage points): domain map A-N và 4 biến thể G2 đều Reject sau khi chỉ tune tham số (tầng 12) — 2 hướng leverage cao hơn được chọn: (1) ML ensemble classifier (hướng chính, Cowork tự làm), (2) Dukascopy tick data (song song, việc này).

**Lý do:** lịch sử tick thật của broker demo hiện tại chỉ phủ từ 2026-01-01 — mọi lần verify tick thật trong dự án (I3, J1) đều bị giới hạn mẫu cực nhỏ (J1: chỉ 8/182 sự kiện verify được). Dukascopy cung cấp tick thật (bid/ask) miễn phí, phủ hầu hết forex/CFD từ khoảng năm 2000+, qua Historical Data Export chính chủ hoặc công cụ mã nguồn mở `dukascopy-node`/`duka`.

**Việc này KHÔNG chặn ML ensemble** — Cowork làm classifier trên dữ liệu H1/D1 hiện có song song. Đây là nâng cấp hạ tầng bằng chứng cho các bước verify SAU NÀY (không phải bây giờ).

## Việc cần làm

1. Kiểm tra Dukascopy có symbol nào cho gold (`XAUUSD`, `GOLD`, hoặc tên CFD tương đương) — dùng `dukascopy-node` (npm) hoặc `duka` (Python) hoặc Historical Data Export trực tiếp trên dukascopy.com.

2. Thử kéo 1 mẫu nhỏ trước (ví dụ 1 tuần bất kỳ, tick-level bid/ask) để xác nhận format dữ liệu và có thật hay không — KHÔNG kéo toàn bộ lịch sử ngay nếu chưa xác nhận được format đúng.

3. Nếu mẫu nhỏ ổn: kéo tick thật cho khoảng **2017-01-01 → 2026-07-01** (khớp khoảng dữ liệu H1 đã lọc sạch của dự án) — nếu quá nặng, ưu tiên kéo theo từng năm, báo cáo tiến độ, không cần xong hết trong 1 lần.

4. Lưu ra `data/dukascopy_xauusd_ticks_<năm>.csv` hoặc gộp theo cách hợp lý, cột tối thiểu: `time (UTC), bid, ask` (hoặc `bid, ask, bid_volume, ask_volume` nếu có).

5. **Ghi rõ caveat bắt buộc:** Dukascopy là ECN riêng của họ, spread/liquidity model có thể khác Exness thật (broker dự án đang dùng) — không coi 2 nguồn là tương đương khi so sánh sau này, chỉ dùng Dukascopy để xác nhận THỨ TỰ CHẠM GIÁ thật (cái mà Model=0/bar-level không phân giải được), không dùng để suy ra PnL tuyệt đối chính xác trên Exness.

## Không cần làm

- KHÔNG cần chạy lại bất kỳ backtest/hypothesis nào ở bước này — chỉ kéo dữ liệu.
- KHÔNG cần gắn demo/live.
- Nếu Dukascopy không khả thi (không có symbol phù hợp, hoặc rate-limit quá nặng): báo lại rõ ràng, Cowork sẽ đóng hướng này và tập trung hoàn toàn vào ML ensemble.

## Báo cáo lại

Nêu rõ: có kéo được không, phủ khoảng thời gian nào, bao nhiêu tick, và bất kỳ giới hạn/rate-limit nào gặp phải.
