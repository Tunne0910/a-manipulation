# Kế hoạch tiếp theo (2026-07-05) — sau khi rà soát toàn dự án bằng skill market-truth

Trạng thái: **Proposed** — đề xuất của Cowork sau rà soát, theo đúng thói quen "propose, don't ask" (`working_rules.md` #4, chờ Mduc xác nhận thành Confirmed nếu đồng ý, hoặc chỉnh nếu không).

## Bối cảnh (tóm tắt để không phải đọc lại toàn bộ log)

- Domain I2 (biến động mở rộng quanh tin vĩ mô, p<1e-100) vẫn Confirmed, generalize tốt qua 6 loại tin.
- 2 pattern khai thác domain đó đã Rejected: I1 (continuation), I3 (bracket order bắt đúng bên chạm trước).
- Pattern thứ 3 (buffer-entry, đặt lệnh cách xa range gốc theo bội số ATR) đã gửi Claude Code verify (`prompt_claude_code_test_buffer_entry.md`), **chưa có kết quả** — đã đóng khung là "lần thử cuối" trước khi đóng hẳn domain.
- G1 còn 1 khoản nợ bằng chứng treo từ 2026-07-03: phần "sweep-and-reverse gộp, ~2.6 điểm %, p<0.0001" chưa decluster — đúng loại lỗi (overlap sự kiện) đã hạ gục toàn bộ Nhóm H sau này.
- CPI 2026-07-14 chưa diễn ra (hôm nay 2026-07-05); hạ tầng đo slippage đã chuẩn bị xong (3 scheduled task).

## Track A — Cowork làm ngay, không cần chờ ai (song song)

### A1. Đóng nợ G1 (rẻ, dùng lại script đã có)

Tái sử dụng phương pháp decluster của `test_group_g1_declustered.py` (decluster theo `reaction_bar`, gap<5 bar loại), áp lại cho đúng phần CHƯA làm: so sánh "sweep-and-reverse gộp vs placebo mức giá ngẫu nhiên" (không phải phần equal-vs-single đã xong). Nếu hiệu ứng 2.6 điểm % biến mất/giảm mạnh sau decluster → Reject dứt điểm, khớp với toàn bộ pattern các phát hiện tương tự trong dự án. Nếu sống sót → Confirm chính thức, đóng hồ sơ G1. Cập nhật `hypotheses_to_test.md`, `rule_corrections.md`, `confirmed_mechanisms_catalog.md` theo kết quả.

**Không tốn Claude Code, không tốn thời gian chờ — làm được ngay hôm nay.**

### A2. Test sơ bộ ý tưởng "fade whipsaw" bằng dữ liệu M5 đã có sẵn (rẻ, KHÔNG cần Claude Code)

**Ý tưởng** (đã nêu ở domain-con-nguoi.md của skill): trong nhóm sự kiện được `rel_range` dự đoán là "cả 2 mức sẽ cùng chạm" (whipsaw, đã Confirmed dự đoán đúng p=0.00000), thay vì bracket-order theo hướng chạm trước (I3, đã Reject), thử **fade** — vào lệnh NGƯỢC hướng vừa chạm trước, ngay sau khi xác nhận mức đó bị phá. Đây là pattern thứ 4 về mặt kỹ thuật, nhưng cơ chế khác hẳn 3 pattern trước (dựa trên overreaction/De Bondt-Thaler, không phải "theo hướng chạm trước").

**Vì sao KHÔNG vi phạm rào chắn "lần thử cuối" đã đặt ra:** rào chắn đó nhằm tránh đầu tư thêm round Claude Code (dev cycle thật) vô hạn định. Test này làm HOÀN TOÀN trong Cowork bằng dữ liệu M5 đã tải sẵn (`data/xauusd_m5.csv`, 2025-02-03 → 2026-07-02, ~17 tháng — đủ độ phân giải để xác định thứ tự chạm 2 mức chính xác hơn H1 nhiều, giảm mạnh vấn đề "cùng 1 bar"), không tốn thêm 1 dev cycle nào của Claude Code. Coi đây là "free look" TRƯỚC khi quyết định có đáng gửi Claude Code verify đầy đủ hay không — đúng tinh thần thận trọng đã có (walking skeleton trước khi đầu tư sâu).

**Giới hạn cần nói rõ ngay từ đầu (tránh HARKing/quá tự tin):** M5 chỉ phủ ~17 tháng, 1 giai đoạn — CHƯA đạt ngưỡng ≥2 giai đoạn hội tụ của dự án. Kết quả ở bước này CHỈ để quyết định "có đáng gửi Claude Code verify đầy đủ (tick thật, decluster, permutation, walk-forward) hay không" — không phải để Confirm bất cứ điều gì.

**Cách làm:** lọc events NFP/CPI/FOMC/Claims rơi trong khoảng M5 có dữ liệu, tính `rel_range` (range bar trước/ATR) như đã làm ở I3, xác định bằng M5 bên nào chạm trước, với nhóm dự đoán whipsaw (`rel_range` thấp) mô phỏng rule fade (vào ngược hướng chạm trước tại đúng mức đó, SL=2×ATR như I5, đóng cứng N bar), so với (a) placebo ngẫu nhiên và (b) chính rule I3 gốc trên cùng subgroup này để biết fade có thật sự đảo ngược được tình thế hay không.

## Track B — đang chờ, không cần làm gì thêm ngoài theo dõi

### B1. Buffer-entry (task #42) — chờ Claude Code

Không có việc gì thêm phải làm phía Cowork ngoài kiểm tra định kỳ xem `prompt_claude_code_test_buffer_entry.md` đã có phản hồi chưa.

### B2. CPI 2026-07-14 (task #43) — đã lên lịch, chỉ cần nhắc

3 scheduled task đã xác nhận tồn tại (đặt lệnh 19:20 VN, kiểm tra 19:45 VN, dọn dẹp cuối 20:15 VN). Việc cần làm: nhắc Mduc mở app Claude Code quanh khung giờ đó (rủi ro vận hành đã tự nêu trong `decision_log.md` [2026-07-04]). Sau sự kiện: verify độc lập kết quả (đọc `cpi_20260714_slippage_result.md` khi sinh ra, không chỉ tin báo cáo).

## Cây quyết định — sau khi có đủ kết quả A2 (fade-whipsaw sơ bộ) VÀ B1 (buffer-entry)

```
Buffer-entry Confirmed (tick thật, decluster, permutation đều qua)?
├── CÓ → Build EA thật theo buffer-entry, Cowork code-review trước demo,
│         demo tại sự kiện tiếp theo sau CPI 14/7, đúng GO/NO-GO checklist
│         (ky-luat-van-hanh.md mục 6). fade-whipsaw (A2) gác lại làm backup.
│
└── KHÔNG →
    Fade-whipsaw sơ bộ (A2) có tín hiệu đủ mạnh để đáng đầu tư thêm?
    ├── CÓ → Gửi Claude Code verify ĐẦY ĐỦ (tick thật 6 tháng đã có +
    │         Model=0 full-history + decluster + permutation) — ĐÂY mới là
    │         lúc thật sự "tốn" 1 round Claude Code cho pattern thứ 4,
    │         nhưng đã được lọc trước bằng free-look nên rủi ro lãng phí thấp.
    │
    └── KHÔNG → Đóng hẳn domain I2 cho mục đích giao dịch (giữ làm tài sản
                nghiên cứu, đúng cam kết đã đặt ra 2026-07-04). Pivot sang
                tìm domain hoàn toàn mới — quay lại working_rules.md #5,
                bắt đầu lại từ bước "xác định domain nào đang chi phối"
                cho 1 lĩnh vực chưa khai thác (gợi ý ban đầu, chưa nghiên cứu
                sâu: order flow/footprint nếu hạ tầng cho phép, hoặc
                cross-asset — phản ứng DXY/real yield dẫn trước gold ở
                khung ngắn, dựa trên domain B1 đã Confirmed nhưng chưa
                từng khai thác ở tần suất cao).
```

## Backup, deprioritized (chỉ xét nếu CẢ 2 nhánh chính đều thất bại và chưa tìm được domain mới ngay)

**Multi-feature ML classifier** (đã note ở `domain-vat-chat.md` skill market-truth) — dùng nhiều feature cùng lúc thay vì 1 threshold (`rel_range`) để phân loại whipsaw. Deprioritized vì: (a) cần hạ tầng Python-MQL5 bridge chưa xây (constraint kỹ thuật thật, xem `domain-vat-chat.md`), (b) rủi ro overfitting cao hơn 1 threshold đơn (nhiều bậc tự do hơn), (c) chưa có literature chuẩn hóa riêng cho bài toán này (đã tự gắn nhãn Unknown khi research web) — nên chỉ đáng đầu tư sau khi các hướng rẻ hơn (A1, A2) đã cạn.

## Việc luôn làm, không phụ thuộc nhánh nào

- B2 (verify CPI 14/7) — độc lập với toàn bộ câu chuyện chiến lược, đây thuần là đo slippage thật quanh 1 sự kiện, giá trị dữ liệu không phụ thuộc buffer-entry/fade-whipsaw thành hay bại.
- Cập nhật `roadmap.md` Phase 3b checkpoint sau khi có kết quả A1/A2 (dù hướng nào).

## Thứ tự thực hiện ngay

1. A1 (đóng nợ G1) — Cowork làm ngay.
2. A2 (fade-whipsaw sơ bộ M5) — Cowork làm ngay, song song A1.
3. Theo dõi B1 (buffer-entry) — không cần hành động, chỉ chờ.
4. Theo dõi B2 (CPI 14/7) — nhắc lịch, chờ sự kiện.
5. Khi có đủ B1 + A2 → áp cây quyết định ở trên, đề xuất bước cụ thể tiếp theo (đúng thói quen propose, don't ask).
