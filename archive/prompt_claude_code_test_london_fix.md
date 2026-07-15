# Prompt cho Claude Code — verify domain mới "London Gold Fix" bằng tick thật + EA MQL5 thật

**Ưu tiên:** SAU buffer-entry (`prompt_claude_code_test_buffer_entry.md`) — làm buffer-entry trước nếu chưa xong. Việc dưới đây là domain HOÀN TOÀN MỚI (Nhóm J), phát hiện qua Cowork dùng skill `market-truth`, đáng verify dù buffer-entry ra sao (tần suất cao hơn hẳn các domain đã test).

## Bối cảnh

London Gold Fix (LBMA AM 10:30 / PM 15:00 giờ London, mỗi ngày làm việc) là 1 phiên đấu giá tập trung luồng lệnh — literature xác nhận (đã web-search verify): biến động mở rộng quanh giờ fix là hiện tượng có thật, được ghi nhận học thuật (ScienceDirect, Cambridge Financial History Review, LBMA Alchemist).

Cowork đã test trên H1 (2017-2026, Python bar-level, `analysis/test_group_j1_london_fix.py`, `hypotheses_to_test.md` Nhóm J):
- Biến động mở rộng quanh giờ fix: **Confirmed rất mạnh** (PM 1.44x, p=1.5e-230).
- Luật straddle-breakout tại **PM fix** (pre_range = bar ngay trước 15:00 London, vào lệnh theo hướng phá đầu tiên trong K bar, SL=2×ATR, đóng cứng N bar): PnL ròng TB $+0.77 đến +$1.12/lệnh (đã trừ spread $0.24 giả định), permutation p=0.0001-0.0074, thắng placebo ở 3/4 cấu hình K/N test. n=1762-2038 sự kiện — **AM fix KHÔNG có tín hiệu, chỉ PM fix**.

**⚠️ QUAN TRỌNG — đây là ĐÚNG methodology đã dùng cho I3 (NewsStraddleBreakout), và I3 ban đầu cũng cho p<0.0001 rồi SỤP HOÀN TOÀN khi verify bằng tick thật/EA thật** (bar-level Python bỏ sót ~43% sự kiện "cả 2 mức cùng chạm 1 bar" — nhóm đó lỗ nặng thật, kéo tổng edge về p=0.174 không ý nghĩa). Cowork đã tự kiểm tra sơ bộ: tỷ lệ "cả 2 mức cùng chạm 1 bar" ở PM fix chỉ **8.2%** (thấp hơn nhiều so với ~43% của I3) — dấu hiệu tốt hơn, nhưng KHÔNG được coi là đủ để tin trước khi verify đúng quy trình đã học.

## Việc cần làm (đúng quy trình đã áp dụng cho I3, không bỏ bước nào)

1. **Kiểm tra khả thi múi giờ/DST:** xác nhận giờ fix PM = 15:00 giờ London (Europe/London, tự động chuyển BST/GMT) quy đổi đúng sang giờ UTC/server MT5 — double-check với chính terminal đang dùng (đối chiếu vài ngày cụ thể, cả mùa hè lẫn mùa đông).

2. **Backtest EA thật (Strategy Tester, Model=0 toàn bộ lịch sử H1 có, giống cách đã làm cho NewsStraddleBreakout):** implement đúng luật đã pre-register — pre_range = high/low bar H1 ngay TRƯỚC giờ PM fix (15:00 London), đặt bracket order (buy-stop tại pre_high, sell-stop tại pre_low) ngay khi bar fix bắt đầu, hủy lệnh chưa khớp sau K bar (thử K=1 và K=2 như Cowork đã test), SL=2×ATR(14) tại bar fix, đóng cứng sau N bar (thử N=1,3,6,10 khớp với Cowork). Dùng tick data thật đã có (`data/xauusd_ticks_*.csv` nếu đủ phủ, hoặc pull thêm tick quanh vài chục ngày PM fix gần đây nếu cần) để xác định ĐÚNG thứ tự chạm khi cả 2 mức cùng nằm trong 1 bar H1 — đây CHÍNH XÁC là bước đã cứu/phá I3, không được bỏ qua.

3. **So sánh PnL bar-level Python (Cowork) vs PnL EA thật/tick thật** — đúng cách đã làm ở `match_real_vs_python_trades.py` cho I3: tách riêng nhóm "cả 2 mức cùng chạm 1 bar" (8.2% theo Cowork ước tính) xem PnL thật của nhóm này là gì (lãi/lỗ), so với nhóm "1 bên chạm rõ ràng trước".

4. **Verify spread/slippage thật quanh giờ PM fix cụ thể** (khác múi giờ với NFP/CPI/FOMC) — dùng đúng phương pháp đã áp dụng cho tin tức (kiểm tra spread lịch sử không đáng tin, cần đối chiếu tick/quote thật).

5. **Permutation test chính thức trên chuỗi lệnh thật** (không phải bar-level giả lập) — sign-flip 20.000 lần như chuẩn dự án.

## Không cần làm

- KHÔNG cần test AM fix (Cowork đã thấy không có tín hiệu, không đáng tốn công verify).
- KHÔNG cần build EA hoàn chỉnh/demo ngay — chỉ cần backtest xác nhận Confirm/Reject trước, giống các bước I3 đã làm trước khi build `NewsStraddleBreakout.mq5`.

## Báo cáo lại

Theo đúng format các báo cáo trước (`phase6_news_straddle_backtest_report.md` làm mẫu) — kết luận rõ Confirm hay Reject, kèm số liệu PnL/win rate/permutation p trước và sau khi tính đúng tick thật.
