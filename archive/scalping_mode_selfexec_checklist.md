# Checklist tự thực thi scalping-mode (sniper_micro) — KHÔNG đợi Cowork xác nhận realtime

**Tạo:** 2026-07-09, sau khi xác nhận case 14 (`no_trade_log.csv`) chứng minh độ trễ chat giết chết cơ hội. Đây là bản RÚT GỌN, hành động được ngay, từ mục 8 `market_analysis_method.md` — đọc mục 8 gốc nếu cần hiểu đầy đủ cơ chế/rủi ro, file này chỉ để dùng LÚC ĐANG NHÌN CHART.

**Nguyên tắc phân công mới:** Cowork lo phần A (chuẩn bị trước — không đổi nhanh) qua Decision Memo/Cập nhật cấu trúc như bình thường. Bạn tự lo phần B (thực thi tại chỗ) khi thấy điều kiện khớp — KHÔNG chờ hỏi lại. Sau khi thực thi (dù thắng/thua/không vào), báo lại phần C để ghi log đúng.

---

## PHẦN A — Bối cảnh cố định hiện tại (Cowork cập nhật mỗi lần cấu trúc đổi — xem timestamp)

**Cập nhật lúc: 2026-07-09 10:29 UTC**

**Nguồn máy đọc được (mới, 2026-07-09):** `sniper_zones.csv` (gốc project, schema `level_price,direction,reason,created_utc,expires_utc,last_confirmed_utc,tp_hint`) — bản MÁY ĐỌC ĐƯỢC của đúng nội dung dưới đây, dùng trực tiếp bởi `mcp/sniper_watcher.py` (KHÔNG đọc `watch_levels.csv` — file đó có `direction_note` dạng tường thuật, không đủ chuẩn để máy tự phân tích hướng; xem "Vì sao tách file riêng" cuối mục này). Cowork PHẢI cập nhật CẢ 2 nơi mỗi lần đổi bối cảnh: phần chữ dưới đây (cho người đọc) VÀ `sniper_zones.csv` (cho máy) — lệch nhau giữa 2 nơi là lỗi cần sửa ngay.

- **Hướng Tầng 3a:** SHORT, vẫn giữ nguyên (D1/H4 downtrend — LH gần nhất $4.134,080 CHƯA bị đe doạ, LL gần nhất H4 $4.021,718 CHƯA bị phá). Cập nhật quan trọng lúc 10:29 UTC: M15 vừa tạo higher-high mới $4.117,701 (08:15 UTC) sau nhịp bật từ đáy $4.054,046 (03:15 UTC) — nhịp tăng ngắn hạn M15 đang thật, giá chỉ còn cách $4.134,080 khoảng $16. Regime vừa giảm xuống THẤP (ATR14/median200=0,78) — khớp với quan sát "giá đang đi chậm lại" của Mduc. Hướng H4/D1 tổng thể CHƯA đổi, nhưng vùng này đang là điểm căng thẳng thật giữa 2 kịch bản: (a) giá điều chỉnh lại xuống vùng $4.080-4.092 (kiểu lấp khoảng trống của nhịp tăng 4054→4117.7) rồi mới quyết định tiếp, hoặc (b) phá thẳng qua $4.134,080 xác nhận đảo chiều. KHÔNG có công cụ FVG chính thức trong project để xác định chính xác vùng lấp — đây là suy luận cấu trúc dựa trên swing M15, không phải tính toán FVG 3-nến chuẩn.
- **Vùng chờ giá tiến vào (đối nghịch hướng SHORT — tức vùng kháng cự):** ưu tiên theo thứ tự gần nhất trước — $4.092,023 (H4 swing low, giờ là RETEST TỪ TRÊN XUỐNG vì giá đã bật lên trên nó, không còn là "vừa bị phá" như sáng nay) → $4.134,080 (H4 LH, ngưỡng phá downtrend thật sự — vùng NGHIÊM TRỌNG NHẤT, nếu SHORT tại đây mà sai thì downtrend coi như hết, và giờ đã gần hơn nhiều).
- **Vùng KHÔNG áp dụng (nếu hướng đổi thành LONG):** hiện KHÔNG áp dụng — hướng đang là SHORT. Nếu Cowork báo hướng đổi, checklist bên dưới vẫn dùng được, chỉ đảo ngược toàn bộ logic trên/dưới (và sửa `direction` trong `sniper_zones.csv` thành LONG cho các dòng còn hiệu lực).
- **Hạn dùng bối cảnh này:** tự động hết hiệu lực nếu quá 4 giờ chưa có cập nhật mới (~14:29 UTC) — lúc đó KHÔNG tự thực thi nữa (cả thủ công lẫn qua `sniper_watcher.py`, vì `expires_utc` trong `sniper_zones.csv` đặt trùng mốc này nên script tự dừng bắn), chờ Cowork cập nhật lại trước.

**Vì sao tách file riêng khỏi `watch_levels.csv`:** `watch_levels.csv` (14 dòng hiện tại) chứa nhiều LOẠI mức khác nhau — kháng cự chờ rejection để SHORT (đúng loại checklist này dùng), NHƯNG cũng có mức hỗ trợ chờ breakdown-xác-nhận (vd $4.116,391/$4.092,023-cũ/$4.049,983 — phá xuống mới là tín hiệu, không phải rejection-để-SHORT), mức tâm lý tròn số, mức đã retired. Gộp chung sẽ khiến máy hiểu sai vai trò từng dòng. `sniper_zones.csv` CHỈ chứa đúng tập con đã qua Tầng 3 (người+AI xác nhận) là vùng rejection-entry hợp lệ ngay lúc này — đúng số dòng như Phần A ở trên, không hơn.

**Cảnh báo "sắp chạm" + cột `last_confirmed_utc` (thêm 2026-07-09, sau khi Mduc đặt câu hỏi "kịch bản lúc chạm có được xét lại không"):** `sniper_zones.csv` giờ có thêm cột `last_confirmed_utc`. Khi giá tiến vào trong $7 quanh 1 mức (rộng hơn ngưỡng chạm $1,5 dùng cho tín hiệu thật), `sniper_watcher.py` bắn 1 cảnh báo riêng "sắp chạm — kiểm tra lại bối cảnh" (1 lần/mức, không tính SL/TP vì chưa có nến rejection để tính). Đây là lúc Cowork (hoặc Mduc tự nhìn chart) nên đọc lại D1/H4/context nhanh:
- Nếu kịch bản KHÔNG đổi: Cowork cập nhật `last_confirmed_utc` = giờ hiện tại (và nên gia hạn `expires_utc` thêm 4 giờ luôn, tránh hết hạn vô lý ngay sau khi vừa xác nhận fresh).
- Nếu kịch bản ĐÃ đổi: Cowork sửa `direction`/xoá dòng/thêm dòng mới như bình thường — có hiệu lực ngay ở lượt chạy kế tiếp (script đọc file mới mỗi lần, không cache).
- Nếu KHÔNG ai xác nhận lại kịp trước khi giá chạm thật: tín hiệu full setup VẪN bắn bình thường (không chặn — giữ đúng mục tiêu chống-trễ ban đầu), nhưng thông báo sẽ tự thêm dòng cảnh báo "Bối cảnh CHƯA được xác nhận lại kể từ lúc sắp chạm" để Mduc biết độ tin cậy con số lúc đó thấp hơn bình thường.

---

**Giới hạn phạm vi máy tự động so với checklist thủ công (ghi rõ sau audit chéo 2026-07-09):** `sniper_watcher.py` CHỈ phát hiện rejection trên ĐÚNG 1 nến M1 cuối đã đóng — KHÔNG mã hoá phần "cụm 1-3 nến" mà bước 3 dưới đây cho phép khi làm thủ công. Đây là thu hẹp phạm vi có chủ đích (khớp đúng cái đã backtest ở `analysis/test_sniper_rejection_backtest.py`, tránh thêm 1 lớp composite chưa kiểm chứng), KHÔNG phải bug — nghĩa là máy sẽ có recall THẤP HƠN người làm thủ công đầy đủ (bỏ lỡ 1 số rejection dạng cụm mà mắt người thấy hợp lệ). Nếu Mduc tự quan sát thấy 1 cụm nến rejection rõ mà máy không báo, checklist Phần B thủ công vẫn dùng được như bình thường — 2 kênh chạy song song, không thay thế nhau hoàn toàn.

## PHẦN B — Checklist thực thi tại chỗ (làm theo đúng thứ tự, dừng ngay nếu 1 bước KHÔNG đạt)

1. **Giá có đang ở/gần vùng đã liệt kê ở Phần A không?** Không → dừng, không làm gì.
2. **Regime lúc này có phải CAO không?** (xem `mcp/context_snapshot_state.json`, field `volatility_regime.tercile`, hoặc tự nhìn chart biến động mạnh bất thường). Nếu CAO → thận trọng gấp đôi, cân nhắc bỏ qua lần này (mục 8 gốc cảnh báo regime CAO không phải lúc lý tưởng để bắt đầu).
3. **Quan sát M1: có 1 nến (hoặc cụm 1-3 nến) test vào vùng rồi ĐÓNG lại xa khỏi vùng không?** (rejection quan sát trực tiếp — KHÔNG suy diễn hình dạng, KHÔNG dùng làm lý do chọn hướng, hướng đã cố định ở Phần A). Không thấy rejection rõ → dừng, chờ tiếp.
4. **Gộp cụm nến M1 đó thành 1 nến M5 (hoặc M5→M15) — nến gộp có ĐÓNG GẦN ĐỈNH/ĐÁY không?** Nếu CÓ (tức không tự thể hiện rejection ở khung lớn hơn) → đây là NHIỄU M1, KHÔNG phải rejection thật, dừng lại. Đây là bước SUY YẾU nhiều tín hiệu giả nhất — đừng bỏ qua dù đang vội.
5. **Qua được cả 4 bước trên → vào lệnh ngay:**
   - SL = ngay ngoài đỉnh/đáy của chính nến/cụm nến rejection (bước 3-4).
   - TP tham khảo = mức cấu trúc gần nhất theo hướng lệnh (không dùng R:R cố định).
   - Size: dùng công thức `lots = 0.01 x (risk_dollars / SL_distance_dollars)`, làm tròn XUỐNG. Nếu SL ≤ $6, size theo đúng Mức 1-3 chuẩn (`phase2_conviction_risk_sizing.md` mục 2); nếu SL nhỏ nhưng regime/conviction chưa chắc, ưu tiên trong ngân sách $40 thử nghiệm (trần $15/lệnh).
6. **KHÔNG chờ Cowork xác nhận bước nào ở trên** — nếu qua đủ 4 bước, tự tin bấm lệnh. Đây chính là điểm khác biệt so với trước (case 14 thất bại vì chờ).

---

## PHẦN C — Báo lại SAU khi thực thi (để ghi log đúng Giai đoạn 4, dù kết quả gì)

Nhắn lại Cowork (không cần ngay lập tức, có thể vài phút/giờ sau) đủ các ý sau:
- Giờ vào lệnh (UTC nếu nhớ được, không thì giờ VN cũng được, Cowork tự quy đổi).
- Hướng, giá vào, SL đặt, size (lot).
- Vùng nào trong Phần A đã dùng (vd "$4.134,080").
- Có qua đủ 4 bước Phần B không, có bước nào miễn cưỡng/không chắc không.
- Kết quả nếu đã biết (thắng/thua/đang mở).

Cowork sẽ ghi vào `trade_journal.csv` với `sl_type=sniper_micro`, `loai_lenh` theo đúng ngân sách đã dùng — đúng kỷ luật forward-log, không bỏ sót để sau này đánh giá scalping-mode có đáng tin không.

---

## Nhắc lại ranh giới KHÔNG được phá (từ mục 8 gốc)

Nến rejection ở bước 3 **KHÔNG BAO GIỜ** được dùng để tự chọn hướng — hướng luôn lấy từ Phần A (Cowork đã xác định trước qua D1/H4). Nếu thấy mình nghĩ "nến này trông giống đảo chiều nên chọn hướng khác Phần A" — đây là G5/wick_ratio tái xuất hiện (đã Reject dứt điểm), dừng lại ngay, không tự thực thi.
