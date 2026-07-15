# Phương pháp nhận định thị trường — BTC (khung rỗng, tạo 2026-07-12)

**Vai trò file:** bản sao vai trò 1-1 của `market_analysis_method.md` cho asset BTC (quy ước `<asset>_`/`btc_` — xem `system_architecture_multi_asset_plan.md` mục 3b; file này dùng tên hậu tố `_btc` vì là tài liệu phương pháp, cùng họ với đề xuất `market_analysis_method_core.md` mục 3e).

**Khung sườn/kỷ luật dùng chung:** tham chiếu `market_analysis_method.md` mục 1-2 (nhãn epistemic, cấu trúc cascade 4 tầng) và mục 9 (giới hạn trung thực). Khi `market_analysis_method_core.md` được tách (plan mục 3e, chưa làm), file này sẽ trỏ sang đó thay thế.

## Nguyên tắc số 0 — KHÔNG kế thừa Confirmed/Rejected từ XAUUSD

Mọi mảnh Confirmed/Rejected trong `market_analysis_method.md` thuộc domain XAUUSD (session London/NY, LBMA Fix, COMEX, DXY/lợi suất thực...). BTC perpetual là domain khác về cấu trúc: 24/7 không nghỉ, funding settlement 8h là cơ chế riêng không có analog vàng, actor mix khác (không NHTW, có miner/ETF flow/funding arb). **Tầng nào chưa có bằng chứng BTC riêng thì để TRỐNG — không mượn tạm số XAUUSD.**

## Tầng 1 — KHI NÀO (bối cảnh thời gian)

**Confirmed từ Nhóm A-BTC (2026-07-12, Mduc đã duyệt — xem `decision_log.md`):**
- Biến động + volume tập trung giờ Mỹ (13:30-20:00 UTC): range 1,35x, volume 1,76x so giờ Á; ổn định + mạnh dần qua 2 nửa mẫu, thắng placebo dịch giờ.
- Cuối tuần yên tĩnh hơn hẳn: range ~0,64-0,68x, volume 0,59x weekday; tail risk (bar >P99) cũng THẤP hơn (12,8% vs 28,6% kỳ vọng thời gian) — không có "đuôi cuối tuần" đáng sợ như lo ngại gốc.
- KHÔNG dùng: tập trung đỉnh/đáy theo giờ (A3 — artifact ranh giới ngày), hiệu ứng quanh mốc funding settlement (A5 — thua placebo).

Chi tiết + bảng đầy đủ: `btc_hypotheses_to_test.md` Nhóm A-BTC.

## Tầng 2 — TRIGGER

*TRỐNG.*

## Tầng 3 — HƯỚNG (discretionary, con người+AI đọc trực tiếp)

Giữ nguyên bản chất như XAUUSD: không có công thức hướng cơ học nào được giả định sẵn.

Chất liệu đọc từ Nhóm B-BTC (2026-07-12, Mduc đã duyệt): nhịp swing M15 ~6 bar (1,5h)/swing, ~0,3% giữa 2 swing cùng loại; **phá-đáy M15 trung bình bật ngược lên** (~+0,2%/1d, thắng placebo) — KHÔNG đọc break-down đơn lẻ như tín hiệu tiếp diễn; phá-đỉnh không có hiệu ứng gì. Đây là kiến thức nền cho người đọc, KHÔNG phải rule vào lệnh (effect 0,4R < sàn chi phí 1,4-2R).

## Tầng 4 — XÁC NHẬN

*TRỐNG.*

## Ràng buộc thực thi (đã biết trước, từ quyết định 2026-07-12 — plan mục 6)

- Thực thi BingX BTC-USDT perp: fee taker 0,05%/chiều, funding 8h (periods = hold_days × 3), min 0,0001 BTC. KHÔNG giả định khuyến mãi phí 0% (đó là nhóm TradFi/GOLD).
- Từ B1-BTC (2026-07-12, Confirmed): granularity KHÔNG phải nút thắt trên BTC (100% sizing được) — ràng buộc thật là MARGIN (leverage 20x: Mức3 85,9%, $15 chỉ 60% feasible); sàn chi phí `required_gross_R` ~1,4-2R (hold 1-10 ngày) — mọi ý tưởng lệnh phải vượt sàn này.
- Dữ liệu nghiên cứu từ Binance BTCUSDT perp — basis cross-venue Binance↔BingX [CHƯA XÁC NHẬN], cần đo bằng sampler trước khi tin tín hiệu chuyển giao sạch.
- Vốn $200 riêng, tách hoàn toàn XAUUSD.
