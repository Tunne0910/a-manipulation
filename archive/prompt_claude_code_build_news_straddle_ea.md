# Prompt cho Claude Code — Code EA "NewsStraddleBreakout" theo đặc tả Phase 6

## Bối cảnh

Domain tin tức vĩ mô (NFP/CPI/FOMC/Jobless Claims) đã qua đầy đủ kiểm định thống kê ở Cowork: volatility expansion Confirmed cực mạnh (p<1e-100), straddle breakout backtest PnL dương mạnh, permutation test p=0,00000, walk-forward 2 nửa đều dương, long/short cân bằng, SL=2×ATR đã thiết kế giữ ~98% edge. Điểm mù duy nhất còn lại: **chưa có dữ liệu fill-price/slippage thật từ 1 sự kiện tin thật** — không thể giải quyết bằng backtest/mô phỏng thêm.

Quyết định: thay vì chỉ đặt 1 lệnh demo đơn lẻ để đo slippage (kế hoạch cũ ở `prompt_claude_code_live_slippage_test.md`), Mduc muốn **code luôn EA hoàn chỉnh và chạy demo xuyên qua các sự kiện sắp tới** (CPI 2026-07-14, FOMC 2026-07-28/29, và các Jobless Claims Thứ Năm xen giữa) để vừa đo slippage thật vừa có dữ liệu vận hành EA thật — dữ liệu phong phú hơn nhiều so với 1 lệnh đơn lẻ, với chi phí gần bằng 0 (demo, không tốn vốn thật).

**Đặc tả đầy đủ nằm ở `phase6_strategy_spec_news_straddle.md` — đọc kỹ file đó trước khi code, đây là nguồn sự thật duy nhất cho logic entry/exit/risk, không tự suy diễn thêm.**

## Việc cần làm

1. **Đọc `phase6_strategy_spec_news_straddle.md` (toàn bộ 8 mục)** — đây là đặc tả chi tiết, không tóm tắt lại ở đây để tránh sai lệch giữa 2 bản.

2. **Code EA `NewsStraddleBreakout.mq5`** đúng theo đặc tả, đặt tại `MQL5/Experts/NewsStraddleBreakout/` (thư mục riêng, không đụng `GoldFadeBreakout/`).
   - Đọc 4 file CSV sự kiện (NFP/CPI/FOMC/Jobless Claims) qua `FILE_COMMON` — copy 4 file này (`data/nfp_release_dates.csv`, `cpi_release_dates.csv`, `fomc_dates.csv`, `jobless_claims_release_dates.csv`) vào đúng vị trí `FILE_COMMON` cần.
   - Logic quy đổi ET→UTC DST-aware: tham khảo đúng cách `gen_news_blackout.py` đã làm, không tự viết lại từ đầu kiểu khác.
   - Toàn bộ tham số (K, N, SL multiplier, lot size) phải là input có thể chỉnh trong Strategy Tester, KHÔNG hard-code cứng — để sau này dễ so sánh/điều chỉnh nếu cần mà không phải sửa code.

3. **Backtest trong Strategy Tester thật** (mục 6 của đặc tả) — H1 XAUUSDm 2017-02-27 đến hiện tại, "Every tick based on real ticks". Báo cáo tổng số lệnh và PnL tổng, đối chiếu với kết quả Python (440 lệnh, PnL ròng $2.076,83) — nếu lệch đáng kể, dừng lại tìm nguyên nhân trước khi báo cáo là "xong", không tự cho qua.

4. **KHÔNG tự bật EA chạy live/demo ngay** — sau khi code xong và backtest khớp hợp lý với Python, dừng lại, báo cáo code (đường dẫn file, tóm tắt logic đã implement) để Cowork review trước. Chỉ sau khi Cowork xác nhận đã đọc và OK, mới gắn EA vào chart demo XAUUSDm H1 và bật AutoTrading.

5. **Khi EA chạy demo qua sự kiện đầu tiên (CPI 2026-07-14, 08:30 ET = 12:30 UTC)** — đây là checkpoint GO/NO-GO. Sau sự kiện, báo cáo đầy đủ:
   - Lệnh chờ đã đặt ở đâu (giá buy-stop/sell-stop), lúc nào.
   - Có khớp không, khớp ở đâu, chênh lệch so với giá đặt (slippage thật, đơn vị $).
   - Log chi tiết (`mt5.history_deals_get()`/`history_orders_get()` hoặc log riêng của EA) — để Cowork verify độc lập, không chỉ tin số tóm tắt.
   - Nếu EA không hoạt động đúng như kỳ vọng (bug, không đặt lệnh, lỗi logic) — báo trung thực, không che giấu hay tự "sửa cho đẹp" kết quả.

6. **Áp dụng đúng 5 quy tắc MT5-background đã gửi trước đó** (`prompt_claude_code_news_slippage.md`, phần "Việc riêng") cho toàn bộ quá trình — không launch terminal mới nếu đã có sẵn, không để cửa sổ tự pop lên.

## Ràng buộc an toàn (nhắc lại, quan trọng)

- **Demo only.** Tuyệt đối không kết nối EA này với tài khoản vốn thật $200 ở bất kỳ bước nào trong prompt này.
- Không tự ý đổi tham số chiến lược (K, N, SL multiplier) so với đặc tả mà không ghi chú rõ lý do và báo lại cho Cowork.
- Nếu gặp bất kỳ điểm nào trong đặc tả không rõ ràng hoặc mâu thuẫn khi code — dừng lại hỏi, không tự suy diễn rồi code theo cách khác.

## Định dạng trả về

1. Xác nhận đã đọc đặc tả, tóm tắt ngắn gọn hiểu đúng logic entry/exit (để Cowork kiểm tra không có hiểu sai trước khi code).
2. Đường dẫn code EA sau khi hoàn thành.
3. Kết quả backtest Strategy Tester (số lệnh, PnL tổng, so sánh với Python).
4. Xác nhận CHƯA bật live/demo — chờ Cowork review code trước.
