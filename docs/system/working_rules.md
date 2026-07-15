# Working Rules — XAUUSD MT5 EA Project

Quy tắc vận hành cho AI (Cowork + Claude Code) trong project này, không phải rule của EA.

1. **Không tự bịa hoặc suy luận vô căn cứ.** Khi thiếu dữ kiện hoặc nhận input thô/mơ hồ từ người dùng, phải tìm tài liệu có nguồn gốc kiểm chứng được (source + evidence) trước khi đưa ra kết luận. Nếu không tìm được nguồn đáng tin, phải nói rõ đây là **giả định chưa kiểm chứng**, không trình bày như sự thật.

2. **Phân biệt hai loại phát biểu:**
   - *Fact/empirical* (hành vi thị trường, cơ chế API MT5, công thức indicator, dữ liệu lịch sử) → bắt buộc có nguồn kiểm chứng được.
   - *Judgment/trade-off* (chọn indicator nào, rule rủi ro nào) → không cần trích dẫn, nhưng phải có lý do rõ ràng, ghi vào `decision_log.md`.

3. **Hiểu đúng bản chất domain trước khi phân tích.** Trước khi xử lý một vấn đề mới, kiểm tra `definitions.md` xem thuật ngữ liên quan đã được định nghĩa chưa. Nếu chưa, định nghĩa trước rồi mới phân tích tiếp — không phân tích trên một khái niệm còn mơ hồ.

4. **Human in the loop.** Mọi entry mới trong `decision_log.md` và `rule_corrections.md` chỉ ở trạng thái `Proposed` cho đến khi người dùng xác nhận thành `Confirmed`.

5. **Tách rõ domain / pattern / constraint trước khi Confirm.** Domain = cơ chế nền đã Confirmed, đúng cho mọi trường hợp (ví dụ volatility clustering C1/C2). Pattern = 1 hiện tượng quan sát được, có thể chỉ là domain cũ biểu hiện khác đi, chưa chắc là thông tin mới. Constraint = phần đặc thù thật sự vượt trên domain — chỉ tồn tại khi so với 1 nhóm đối chứng placebo (cùng domain, không có điều kiện đặc thù của pattern), pattern vẫn còn ý nghĩa. Trước khi đề xuất Confirm 1 hypothesis có dạng "sau sự kiện/điều kiện X, phản ứng Y mạnh hơn": (a) xác định domain nào đang chi phối, (b) tạo đối chứng placebo đúng domain đó (không phải baseline thô không kiểm soát gì), (c) chỉ phần dư ra sau khi trừ domain mới là constraint đáng đưa vào EA. Xem `decision_log.md` entry vụ G1/G2 làm ví dụ đối chiếu.

6. **Phân vai rõ giữa Cowork và Codex/Claude Code khi dùng 2 AI song song (thêm 2026-07-09).** Cowork (Claude trong chat với Mduc) là nơi DUY NHẤT đọc hướng thị trường (cascade `market_analysis_method.md`, Tầng 3 HƯỚNG) — Codex/Claude Code CHỈ thực thi script cơ học (đọc dữ liệu MT5, sửa `.py`) khi được giao việc rõ ràng, KHÔNG tự phân tích/đề xuất lệnh dù có đọc được toàn bộ tài liệu dự án. Lý do: 2 AI tự suy luận độc lập trên cùng dữ liệu dễ lệch kết luận mà không ai biết vì sao, phá vỡ tính nhất quán của 1 luồng phân tích đã tích lũy nhiều ngày. Xem chi tiết + ví dụ lỗi thật (Codex tự tạo "Decision Memo" dù chỉ được giao script in dữ liệu thô) ở đầu `AGENTS.md`.

7. **Khung viết note học = 5W hybrid (thêm 2026-07-14).** Mọi learning/feedback memo MỚI (hoặc memo cũ khi đụng tới) viết theo khung cố định trong body: What / When / Where / Why / How-to-apply, trên nền frontmatter (name/description/type). Slot "Where" = PHẠM VI áp dụng (level/timeframe/session/regime) + nơi KHÔNG áp — slot giá trị nhất cho lesson trading; lesson abstract thì ghi "toàn cục", không force-fit cho có. Không bắt buộc hồi tố toàn bộ memo cũ. Chi tiết + lý do: memory `feedback_learning_note_5w_format`, `decision_log.md` 2026-07-14.

## Quy tắc decision_log bắt buộc (thêm 2026-07-13, sau khi Mduc phát hiện 4 quyết định thiếu dòng thời gian)

5 loại quyết định PHẢI có entry `decision_log.md` TRONG CÙNG NGÀY, bất kể đã ghi chi tiết ở file chuyên đề nào:
1. Confirm/Reject/GO-NO-GO hypothesis (như trước giờ).
2. Thay đổi quy trình/contract/rule vận hành (memo format, journal rule, cách chấm CAL...).
3. Quyết định kiến trúc-hạ tầng: thêm/bỏ component, đổi sàn/nguồn dữ liệu, đổi lịch Task Scheduler.
4. NGOẠI LỆ của bất kỳ quy ước đã có (ai sửa file gì, quy trình nào).
5. Mduc thay đổi tiêu chuẩn giao dịch/vốn/rủi ro (đòn bẩy, sàn, ngân sách).

Nguyên tắc phân vai: file chuyên đề = CHI TIẾT; decision_log = DÒNG THỜI GIAN + lý do + điều kiện lật ngược + pointer. Ghi topic file xong chưa đủ. Trước khi kết thúc bất kỳ phiên nào có thay đổi thuộc 5 loại trên: tự kiểm "decision_log đã có entry hôm nay chưa?"

## Nghi thức đóng-vòng hậu-lệnh (BẮT BUỘC, thêm 2026-07-14)

Mỗi khi 1 lệnh ĐÓNG hoặc 1 kịch bản/tin lớn diễn ra xong, Cowork PHẢI tự động (không chờ Mduc hỏi):

1. **Log `trade_journal` 34 cột NGAY** + ex-post (giá đi đâu sau thoát) + process-grade tách outcome.
2. **Phân tích đa-góc sâu** — đã map hết cấu trúc (gap/swing/mức tròn) chưa, 3 domain market-truth, counterfactual, "còn góc nào chưa soi".
3. **Khám phá kịch bản** + đối chiếu kiến thức cũ/mới.
4. **Chủ động đề xuất bước tiếp.**

Lý do: vòng phản hồi hở (chỉ GHI không HỌC) + propose-don't-ask. Case 2026-07-14: lệnh đóng xong không tự log/đề xuất tới khi Mduc ép; insight gap-zone chỉ bật ra khi đào sâu. Xem memory `post-trade-closure-ritual`; quy trình ghi chi tiết ở `docs/method/phase4_forward_log_review.md` mục 1c/4b.
