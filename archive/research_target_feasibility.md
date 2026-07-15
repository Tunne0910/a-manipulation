# Nghiên cứu: mục tiêu +100%/tháng có khả thi với BẤT KỲ phương pháp trading thật nào không?

**Trạng thái: Proposed.** Trả lời câu hỏi "làm sao để đạt mục tiêu 100%/tháng" bằng cách tra cứu bằng chứng thật (quỹ định lượng tốt nhất lịch sử, chuẩn ngành prop trading, giới hạn thực tế của scalping tần suất cao) trước khi quyết định hướng nghiên cứu tiếp — đúng nguyên tắc "evidence-first" của dự án.

## 1. Đối chiếu với quỹ định lượng thành công nhất lịch sử đã ghi nhận công khai

Renaissance Technologies — Medallion Fund (Jim Simons), được coi là cỗ máy sinh lời tốt nhất lịch sử tài chính, dùng thống kê/tần suất giao dịch cực cao (hàng nghìn tín hiệu, hạ tầng hàng trăm triệu USD):
- 1988-2018: trung bình **66%/NĂM** trước phí, **39%/NĂM** sau phí.
- 1994-giữa 2014: trung bình **71.8%/NĂM**.
- Ngay cả giai đoạn tốt nhất (1993-2005): chỉ 17 tháng lỗ trên tổng số tháng theo dõi, 3/49 quý lỗ — vẫn có tháng/quý lỗ, không phải "luôn thắng".

**Đối chiếu:** 66-72%/NĂM (quỹ tốt nhất lịch sử, không ai tiếp cận được vì đã đóng quỹ từ lâu, chỉ nhận vốn nhân viên nội bộ) vẫn thấp hơn NHIỀU so với mục tiêu 100%/**THÁNG** (100%/tháng compound 12 tháng ≈ tăng ~4096 lần/năm). Không có quỹ/cá nhân nào trong lịch sử tài chính công khai được ghi nhận đạt mức này bền vững.

## 2. Chuẩn ngành prop trading / trader retail thật (2026)

- Đa số trader được cấp vốn (funded trader) đạt 1-2%/tháng qua 12 tháng.
- Đạt đều đặn 5%+/tháng đã thuộc nhóm top tier.
- 10-15%/tháng được coi là "aggressive", đi kèm rủi ro drawdown/mất tài khoản cao hơn hẳn.
- Scalping tần suất cao (400+ lệnh/tháng, nhiều năm kinh nghiệm, hạ tầng khớp lệnh tốt): trần thực tế ghi nhận **8-15%/tháng** — đây là mức TRẦN của phương pháp tần suất cao nhất trong dữ liệu tìm được, không phải mức trung bình dễ đạt.
- Gold (XAUUSD) đặc biệt khó scalp bán lẻ: biến động 10-30 pip/giây lúc cao điểm, độ trễ khớp lệnh 200ms có thể khiến giá trượt 5-15 pip trên 1 lệnh — với SL 50 pip, trượt giá có thể ăn 10-30% khoảng SL chỉ vì độ trễ hạ tầng (không phải lỗi chiến lược).

## 3. Kết luận

**100%/tháng không phải mục tiêu bất khả thi vì tham số dự án này chưa đúng — nó vượt xa mọi bằng chứng thật về hiệu suất trading tốt nhất từng được ghi nhận công khai, kể cả quỹ định lượng #1 lịch sử.** Bất kỳ ai/hệ thống nào quảng cáo đạt được mức này bền vững, theo bằng chứng hiện có, gần như chắc chắn hoặc (a) không bền vững/sắp cháy tài khoản, hoặc (b) không trung thực về số liệu.

**Trần thực tế có căn cứ** cho 1 chiến lược tần suất cao, thực thi tốt, nhiều kinh nghiệm: **~8-15%/tháng**, không đảm bảo, đòi hỏi hạ tầng khớp lệnh tốt (đặc biệt quan trọng với gold) — vẫn là con số đầy tham vọng so với 1-2%/tháng của đa số trader.

## 4. Đề xuất hướng đi (không phải hỏi mở — đây là đề xuất cụ thể)

Thesis GoldFadeBreakout hiện tại (~0.46 lệnh/tháng) không thể tiệm cận trần 8-15%/tháng dù risk-size thế nào (đã chứng minh bằng mô phỏng, xem `decision_log.md`). Để tiệm cận mức trần thực tế đó cần **thesis khác hẳn** — tần suất cao hơn hàng chục-hàng trăm lần. Đề xuất: mở 1 nhánh nghiên cứu song song (không xóa GoldFadeBreakout, giữ làm baseline thấp-tần-suất, risk thấp) theo hướng:

1. Khung thời gian nhỏ hơn nhiều (M1-M5 thay vì H1) — cần research lại volatility clustering/autocorrelation ở khung này (C1/C2/E3 hiện tại đo trên H1/D1, chưa chắc còn đúng ở M1-M5).
2. Đánh giá thực tế hạ tầng: EA chạy trên VPS/latency thấp hay máy nhà mạng thường? Gold trượt giá nặng lúc biến động cao — cần biết môi trường thực thi thật trước khi tin bất kỳ số liệu backtest M1 nào (backtest M1 trên MT5 thường không mô phỏng đúng slippage/tick data thật, cần cảnh báo rủi ro "backtest đẹp, live tệ" ngay từ đầu).
3. Đặt lại mục tiêu lợi nhuận theo trần có căn cứ (8-15%/tháng ở kịch bản tốt nhất, không phải 100%/tháng) trước khi bắt đầu, để không lặp lại việc phải tăng risk% tới mức đánh bạc khi backtest không đạt kỳ vọng.

**Việc cần bạn xác nhận trước khi bắt đầu:** đồng ý đặt lại mục tiêu tham chiếu ở mức 8-15%/tháng (trần thực tế có bằng chứng) thay vì 100%/tháng, và đồng ý mở nhánh nghiên cứu tần suất cao mới (Phase 3b) song song, không thay thế GoldFadeBreakout?

## Nguồn

- [How Much Can You Make With a Prop Firm? Real Math](https://traderssecondbrain.com/guides/how-much-can-you-make-prop-firm)
- [How to Create a Realistic Profit Target Plan](https://www.fortraders.com/blog/how-to-create-a-realistic-profit-target-plan)
- [Renaissance Technologies - Wikipedia](https://en.wikipedia.org/wiki/Renaissance_Technologies)
- [Why the Medallion Fund is the Greatest Money-Making Machine of All Time](https://ofdollarsanddata.com/medallion-fund/)
- [Decoding the Medallion Fund Returns](https://www.quantifiedstrategies.com/medallion-fund-returns/)
- [Master Scalping in Volatile Forex Markets: 2026 Guide](https://brokeraudit.com/en/blog/best-scalping-strategies-for-volatile-forex-markets-in-2026-mmwe3bxa)
