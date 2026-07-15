# Giai đoạn 4 — Nhật ký forward-log: cách kiểm chứng ĐÚNG cho quyết định thủ công

**Ngày tạo:** 2026-07-07. **Vì sao giai đoạn này tồn tại (và vì sao nó không giống mọi kiểm định trước đây trong dự án):**

Toàn bộ 30+ nhóm test trước (A-Z6) dùng đúng 1 phương pháp: dữ liệu lịch sử + permutation/placebo test — vì đối tượng kiểm định là 1 RULE CƠ HỌC, có thể chạy lại y hệt trên quá khứ. Quyết định thủ công của Mduc (đa khung, kinh nghiệm, conviction) KHÔNG THỂ backtest theo cách đó — không có "rule" nào để chạy lại, chỉ có phán đoán tại từng thời điểm cụ thể. Cách kiểm chứng ĐÚNG cho loại quyết định này là **forward-log**: ghi lại có kỷ luật MỌI quyết định + kết quả thật theo thời gian, rồi review định kỳ — đây không phải "làm cho có vẻ khoa học", mà là cách duy nhất phù hợp với đúng bản chất của đối tượng đang muốn kiểm chứng (quyết định con người, không phải công thức).

**Ranh giới trung thực cần giữ xuyên suốt:** log này có N nhỏ (vài chục lệnh/năm, không phải 11.000+ bar như các test trước), nên KHÔNG được diễn giải bằng tiêu chuẩn thống kê chặt như phần còn lại của dự án (p-value, permutation N=200...). Bài học Nhóm R (ML "đẹp" hóa ra chỉ do 1 giai đoạn hẹp) và Nhóm X (bất ổn định qua walk-forward vì mẫu nhỏ) áp dụng nguyên vẹn ở đây — mọi pattern thấy được từ log này là GIẢ THUYẾT cần thêm dữ liệu, không phải kết luận.

---

## 1. Schema nhật ký — 1 dòng/lệnh, file `trade_journal.csv`

| Cột | Nguồn | Ghi chú |
|---|---|---|
| `trade_id` | tự tăng | Số thứ tự nội bộ |
| `mt5_ticket` | MT5 (`get_positions`/`get_history`) | Để đối chiếu ngược với dữ liệu MT5 gốc — KHÔNG tin số tự ghi tay khi có thể lấy từ MT5 (đúng kỷ luật "verify từ raw data" xuyên suốt dự án) |
| `entry_time_utc` | MT5 | |
| `direction` | Mduc | long/short |
| `entry_price`, `sl_price`, `sl_distance_dollars` | MT5 + Giai đoạn 2 | |
| `lots`, `risk_dollars`, `risk_pct_equity` | Giai đoạn 2 | risk_pct tính trên equity LÚC VÀO LỆNH |
| `conviction_tier` | Giai đoạn 2 | 1/2/3 |
| `conviction_factors` | Mduc (free text) | Liệt kê CỤ THỂ yếu tố nào (VD: "H4 downtrend align, overlap session, volume spike E3 lag1") — không ghi chung chung "cảm thấy đẹp" |
| `precommit_win`, `precommit_loss`, `precommit_invalidation`, `precommit_max_time` | Mduc, lúc vào lệnh | 4 câu Giai đoạn 3 mục 2, ghi ĐÚNG lúc vào lệnh, không hồi tưởng sau |
| `exit_time_utc`, `exit_price` | MT5 (`get_history`) | Lấy từ MT5, không tự ước lượng |
| `exit_reason` | Mduc | hit_sl / hit_tp / manual_discretionary / time_expired |
| `realized_pnl_dollars` | MT5 (`get_history`, field `profit`) | Số THẬT từ broker, không tự tính lại |
| `realized_r_multiple` | tính = `realized_pnl_dollars / risk_dollars` | |
| `deviated_from_plan` | Mduc | yes/no — có hành động khác 4 câu pre-commitment không |
| `deviation_reason` | Mduc, nếu yes | `genuine_new_info` hoặc `emotional` (đối chiếu Giai đoạn 3 mục 3) — trung thực với chính mình mới có giá trị |
| `post_hoc_reflection` | Mduc | 1-2 câu: điều gì xảy ra thật so với kỳ vọng, bài học gì (nếu có) |
| `loai_lenh` | Cowork, lúc vào lệnh | `chuan` (đúng công thức risk% Mức 1-3) hoặc `thu_nghiem` (dùng ngân sách học phí $40, xem `phase2_conviction_risk_sizing.md` mục 8) — bắt buộc từ 2026-07-08, tách bạch khi review để không nhầm "chiến lược tệ" với "học phí đã biết trước rủi ro cao hơn" |
| `sl_type` | Cowork, lúc vào lệnh | Thêm 2026-07-08, TRỤC KHÁC với `loai_lenh` (đó là ngân sách rủi ro, đây là CÁCH DỰNG SL): `fractal` (mặc định, SL = swing 5-bar xác nhận theo mục 3f `market_analysis_method.md`, mọi khung M5-D1), `exploratory_3b` (SL tạm dùng bar hấp thụ effort-vs-result trước khi có fractal, mục 3g), hoặc `sniper_micro` (SL siêu ngắn tại nến rejection M1/M5, mục 8) — bắt buộc ghi để sau này so sánh R-multiple/win-rate theo TỪNG cách dựng SL, không gộp chung |

**Nguyên tắc ghi:** `mt5_ticket`, giá, thời gian, PnL LUÔN lấy từ MT5 (`get_history`) sau khi lệnh đóng — không tự nhớ/tự gõ số, đúng kỷ luật `feedback_verify_raw_data_not_just_scripts`. Các cột định tính (conviction, pre-commitment, reflection) do Mduc cung cấp, AI hỗ trợ ghi lại đúng định dạng khi Mduc tường thuật bằng lời.

---

## 1b. Mở rộng — nhật ký quyết định KHÔNG vào lệnh, file `no_trade_log.csv` (thêm 2026-07-08)

**Vì sao cần:** `trade_journal.csv` chỉ ghi lệnh ĐÃ vào — nhưng 3 lần dogfooding đầu tiên của dự án đều là quyết định KHÔNG vào lệnh (Tầng 3 đọc đúng hướng nhưng fail risk check, hoặc Tầng 1/Tầng 3 tự nó chưa đủ). Nếu không ghi lại các quyết định này, dự án không có cách nào kiểm tra sau này liệu "SL cấu trúc quá rộng so với $200 vốn" (xem mục 3f `market_analysis_method.md`) là rào cản lặp lại thường xuyên hay chỉ ngẫu nhiên vài lần đầu — đúng tinh thần forward-log ở trên nhưng áp dụng cho nhánh quyết định còn lại.

**Schema `no_trade_log.csv`:** `decision_id, timestamp_utc, bid_price, tang1_ceiling, tang1_context, tang3_dong_thuan, ly_do_khong_vao, sl_candidate_gan_nhat, sl_distance_dollars, ghi_chu`. `tang3_dong_thuan` nhận 1 trong 3 giá trị: `CO` (D1/H4/M15 đồng thuận hướng), `KHONG` (chưa đồng thuận), `MAU_THUAN` (khung dài và khung ngắn ngược nhau). `ly_do_khong_vao` ghi ngắn gọn nguyên nhân chính — thường là 1 trong: trần Tầng 1 quá thấp, Tầng 3 chưa/không đồng thuận, hoặc fail risk check (SL cấu trúc đúng khung vẫn rộng hơn ngân sách Mức).

**Thêm cột `sl_type` (2026-07-08):** cùng ý nghĩa với `sl_type` của `trade_journal.csv` ở mục 1 — `fractal`/`exploratory_3b`/`sniper_micro`, mô tả CÁCH `sl_candidate_gan_nhat` được dựng. Đã backfill ngược cho 11 case cũ (đa số `fractal`; case 10 — thử nghiệm đầu tiên phương pháp mới — là `sniper_micro`; case 8 có thử đánh giá `exploratory_3b` nhưng KHÔNG đủ dữ liệu bar-level để xác nhận nên vẫn ghi `fractal`, xem `ghi_chu` gốc).

**Đã backfill 3 dòng đầu** (12:36 GMT 2026-07-07, 16:20 GMT 2026-07-07, 04:33 UTC 2026-07-08) từ 3 Decision Memo đã ra trước khi file này được tạo — xem file để đối chiếu case 16:20 GMT, ví dụ cụ thể cho quy tắc SL ở mục 3f `market_analysis_method.md`.

**Mở rộng 2026-07-08 — theo dõi kết quả GIẢ ĐỊNH, không tốn vốn thật:** thêm 4 cột vào `no_trade_log.csv`: `huong_tang3` (LONG/SHORT/khong_co — hướng Tầng 3 đọc được, nếu có), `outcome_check_utc` (thời điểm đối chiếu lại, khuyến nghị 4-24h sau quyết định), `gia_luc_check`, `ket_qua_neu_da_vao` (mô tả ngắn: nếu đã vào theo đúng hướng+SL lúc đó, kết quả thế nào — thắng/thua/chưa rõ, không cần R-multiple chính xác nếu không có TP cứng). Mục đích: biến MỌI quyết định không-vào-lệnh có hướng rõ thành 1 phép thử trên giấy, tích lũy bằng chứng về việc Tầng 3 (Mduc+AI đọc cùng nhau) có đáng tin không — hoàn toàn không rủi ro vốn thật, bổ trợ cho ngân sách thử nghiệm $40 ở `phase2_conviction_risk_sizing.md` mục 8 (dùng để quyết định lệnh thật đáng thử nghiệm hay không, dựa trên track record giấy đã tích lũy).

---

## 2. Quy trình ghi — tối thiểu ma sát, tối đa kỷ luật

1. **Lúc vào lệnh:** Mduc nói/ghi nhanh 4 câu pre-commitment (đã làm ở Giai đoạn 3) + conviction tier + factors. AI ghi ngay vào 1 dòng nháp (chưa có exit).
2. **Lúc đóng lệnh:** AI gọi `get_history(from_date, to_date)` (đã có, chỉ đọc) quanh thời điểm đó, tìm đúng deal theo `mt5_ticket` hoặc theo giờ/symbol khớp, điền các cột MT5 + hỏi Mduc 3 câu định tính còn lại (exit_reason nếu là manual, deviated_from_plan, post_hoc_reflection).
3. **Không có trade nào bị bỏ sót:** nếu Mduc quên ghi lúc vào lệnh, vẫn nên bổ sung sau (ghi rõ "ghi hồi tưởng" để tự biết độ tin cậy thấp hơn dữ liệu ghi tại chỗ) — thà có dữ liệu không hoàn hảo còn hơn không có.

---

## 3. Lịch review định kỳ — CÁCH ĐỌC, không phải CÁCH TIN

**Ngưỡng tối thiểu trước khi nhìn bất kỳ pattern nào theo tier:** ít nhất 20-30 lệnh tổng cộng (không phải 20-30 lệnh/tier — tổng). Trước ngưỡng này, review chỉ nên tập trung mục 3.1 (kỷ luật cá nhân), KHÔNG so sánh hiệu suất giữa các tier (N quá nhỏ để so sánh có ý nghĩa, đúng bài học Nhóm R/X).

### 3.1 Luôn review được, ngay cả với N nhỏ — kỷ luật cá nhân
- Tỷ lệ `deviated_from_plan = yes` theo thời gian — có giảm dần không (kỷ luật cải thiện) hay không đổi/tăng?
- Trong các lần deviate, tỷ lệ `emotional` so với `genuine_new_info` — đây là con số TRỰC TIẾP đo disposition effect có đang xảy ra thật với Mduc hay không, giá trị nhất của cả file này.
- Có streak thua liên tiếp nào chạm ngưỡng bảng risk-of-ruin (Giai đoạn 2 mục 5) chưa — nếu có, đối chiếu ngay xem có phù hợp với những gì bảng đó dự đoán không.

### 3.2 Chỉ xem SAU khi có ≥20-30 lệnh — mô tả, KHÔNG phải kết luận thống kê
- R-multiple trung bình mỗi Mức — nếu Mức 3 KHÔNG tốt hơn rõ rệt Mức 1-2, đó là tín hiệu quan trọng: có thể "conviction cao" của Mduc chưa thực sự phân biệt được chất lượng setup, cần xem lại rubric Giai đoạn 2 mục 4.
- Yếu tố nào trong `conviction_factors` xuất hiện thường xuyên ở lệnh thắng lớn — ĐÂY LÀ GIẢ THUYẾT, không phải phát hiện — muốn tin phải test lại đúng kỷ luật cả dự án đã dùng (nếu đủ mẫu để test được, có thể quay lại placebo/permutation), không tự động áp dụng ngay.
- **Luôn tự hỏi trước khi tin bất kỳ pattern nào ở đây:** "nếu tôi thấy đúng số này ở 1 nhóm test lịch sử (VD: Nhóm R), tôi có yêu cầu thêm bước verify nào không?" — nếu có, áp dụng chuẩn tương tự (dù mẫu nhỏ hơn nhiều, tinh thần hoài nghi phải giữ nguyên).

---

## 4. Việc cần Claude Code làm (tùy chọn, không bắt buộc để bắt đầu ghi log ngay)

Không bắt buộc — Mduc có thể bắt đầu ghi log ngay bằng cách tường thuật cho AI (Cowork) mỗi lần vào/đóng lệnh, AI ghi vào file CSV thủ công. Nếu muốn giảm ma sát hơn nữa:

- Script đối chiếu `mt5_ticket` trong `trade_journal.csv` với `get_history()` để TỰ ĐỘNG điền các cột MT5 (exit_price, exit_time, realized_pnl) thay vì AI phải hỏi/gõ tay — giảm sai sót nhập liệu, giữ đúng kỷ luật "PnL luôn lấy từ broker, không tự tính lại".
- KHÔNG cần làm việc này trước khi bắt đầu dùng Giai đoạn 4 — có thể vừa ghi log thủ công vừa xây script này song song.

---

## 5. File khởi tạo

Đã tạo `trade_journal.csv` (chỉ có header, chưa có dòng dữ liệu) trong project — sẵn sàng dùng ngay từ lệnh đầu tiên.

---

## Tổng kết 4 giai đoạn (2026-07-07) — hệ thống hỗ trợ quyết định thủ công+AI đã hoàn chỉnh

1. **Giai đoạn 1** (`phase1_pretrade_decision_framework.md` + `context_snapshot.py`, đã verify sống): bối cảnh trước lệnh + tự-kiểm lý do vào lệnh so với catalog Reject.
2. **Giai đoạn 2** (`phase2_conviction_risk_sizing.md`, đã verify field MT5 gốc): phân tầng conviction → risk% + công thức size lệnh chính xác trên vốn thật.
3. **Giai đoạn 3** (`phase3_position_management_debias.md`): pre-commitment lúc vào lệnh + check-in chống disposition effect, không đề xuất rule TP/SL mới.
4. **Giai đoạn 4** (tài liệu này): nhật ký forward-log — cách kiểm chứng đúng bản chất cho quyết định thủ công, thay thế backtest (không áp dụng được cho loại quyết định này).

Toàn bộ hệ thống dùng ĐÚNG những gì dự án đã Confirm bằng dữ liệu thật (A1/A3, C1/C2, E3, E4), tránh ĐÚNG những gì đã Reject (E1, F1, F3, G4, G5, wick_ratio_down, G2-as-strategy, B1, L-dow, L-month, M, N), và đặt đúng vai trò AI ở nơi nó thật sự có giá trị (Perceive/Interpret/Evaluate augmentation — Seven Stages Don Norman) thay vì cố ép thêm 1 rule cơ học nữa vào 1 bài toán đã chứng minh không còn tín hiệu hướng nào để cơ học hóa.

---

## 1c. Quy tắc nội dung bắt buộc cho MỌI entry `trade_journal.csv` (thêm 2026-07-13, Mduc yêu cầu sau lệnh BINGX-001)

Mỗi lệnh ghi journal PHẢI chứa đủ 4 phần, không chỉ số liệu — phân bổ vào field như sau:

1. **PHÂN TÍCH + CONTEXT MARKET lúc vào** → `conviction_factors`: tham chiếu memo (timestamp), cấu trúc đa khung đọc được gì, bối cảnh tin tức/kênh nào đang thắng, session/tercile/E3/basis lúc entry.
2. **TRADE-OFF đã cân nhắc** → `post_hoc_reflection` (phần đầu): các phương án đã so (entry nông vs sâu, tầng SL nào...), vì sao chọn phương án này, phương án bị loại vì lý do gì.
3. **LÝ DO vào/thoát** → `exit_reason` ngắn + chi tiết trong `post_hoc_reflection`: rule nào kích hoạt, có đúng kế hoạch tuyên bố trước không.
4. **DEVIATION trung thực** → `deviated_from_plan`/`deviation_reason`: MỌI khác biệt so với plan/guard đề xuất (leverage, mode margin, thoát sớm/muộn...) — kể cả khi kết quả thắng; deviation thắng vẫn là deviation, để pattern-check disposition effect (phase3) qua nhiều lệnh.

Ghi NGAY khi có lệnh (entry lúc vào, cập nhật lúc thoát) — không dồn cuối ngày. Field chưa có số thật ghi PENDING + bổ sung khi Mduc gửi chi tiết, không đoán.


---

## (Them 2026-07-13) Muc 4b — Note de HOC, khong chi de GHI (6 field learning + rollup)

**Van de:** journal 28 cot ghi tot nhung chua TICH LUY thanh cai tien chien luoc + kinh nghiem. 3 lo hong: (1) bai hoc nam trong free-text, tron 3 tang khac nhau; (2) outcome lam nhiem qua trinh (thang thay "dung" ke ca khi may); (3) khong co buoc rollup bien N lenh -> 1 ket luan. Thiet ke qua 3 lang kinh market-truth (skill `market-truth`).

### 6 field boc them (SAU 28 cot cu — KHONG thay cot nao)

- **`bias_tags`** (lang kinh Con nguoi — Norman Two Gulfs): bias da kich hoat, tach Gulf-of-Execution (lam khac y dinh) vs Gulf-of-Evaluation (doc/dien giai sai). Vocabulary: `FOMO-entry`, `hesitation-entry`, `oversize`, `leverage-override` (execution); `perceive-error`, `anchor` (evaluation); `disposition-exit`, `revenge` (cam xuc thoat); `none`. Nhieu tag ngan `;`.
- **`outcome_reason`** (lang kinh Thi truong — Domain/Pattern): thang/thua vi CO CHE hay vi MAY — tach skill khoi luck. Gia tri: `right-reason-win` / `right-reason-win-weak` (huong dung nhung edge chua xac nhan) / `lucky-win` / `right-reason-loss` / `unlucky-loss` / `scratch-void`. + 1 cau vi sao.
- **`regime_tag`** (lang kinh Thi truong — Meadows): regime luc lenh song. Gia tri: `downtrend-trend`, `downtrend-range`, `uptrend-trend`, `uptrend-range`, `event-vol`, `chop`. Edge luon theo regime.
- **`reality_vs_plan`** (lang kinh Vat chat — reality-precedes-design): fill that vs entry du kien; SL-dist that; cost that (fee+funding) vs gia dinh 0.05R; Track A (R gross) vs Track B ($ net). Co neu lech lon. Chong "matched-vs-extra" thoi edge ao.
- **`process_grade`** (cross-cutting A — ky luat quyet dinh): cham QUA TRINH A-F, DOC LAP P&L. A=lam dung plan tuyen-bo; F=danh bac/khong plan. + 1 dong ly do. **Day la diem cot loi de xay ky nang that: thuong qua-trinh, khong thuong may.**
- **`one_lesson`**: 1 takeaway duy nhat (ep co dong).

### 3 rule ky luat di kem (cross-cutting)
1. **Dien NGAY luc dong** (fail-safe): neu ban/het quota, loi toi thieu = `outcome_reason` + `process_grade` + `one_lesson`; phan con lai bo sung trong 24h. Tri nho + cam nhan phan ra nhanh.
2. **CAM HARK:** khong viet lai thesis sau khi biet ket qua. `outcome_reason` so voi thesis da tuyen bo o Decision Memo, KHONG "giai thich" cay thang cho hop ly.
3. **process_grade DOC LAP P&L:** cay thang process te van diem thap; cay thua process tot van diem cao.

### Co may tich luy — Rollup review (`logs/trade_review_rollup.md`)
Moi **~10 lenh da dong HOAC cuoi tuan** (cai nao toi truoc), tong hop 4 tang:
- **Nguoi:** `bias_tags` nao lap -> chu ky loi ca nhan cua Mduc.
- **Chien luoc:** phan bo `outcome_reason` (% lucky-win vs right-reason-win); `process_grade` trung binh; setup archetype nao co edge that.
- **Thi truong:** win-rate + R trung binh theo `regime_tag` -> phuong phap an o boi canh nao.
- **Vat chat:** cost that tich luy -> cap nhat `spread_slippage_R` (thay placeholder 0.05).
- **Verdict + dieu kien lat:** ket luan tam + n mau; n nho -> chi "emerging flag", KHONG Confirm.

Rollup KHAC Nhom CAL: CAL do calibration HUONG cua AI (Cowork); rollup do QUA-TRINH cua Mduc + EDGE cua phuong phap + su truong thanh.

---

## (Thêm 2026-07-14) Mục 4c — Nghi thức đóng-vòng hậu-lệnh (BẮT BUỘC)

Mỗi khi 1 lệnh ĐÓNG hoặc 1 kịch bản/tin lớn diễn ra xong, Cowork tự động (không chờ Mduc hỏi) chạy đủ 4 bước: (1) log journal 34 cột ngay + ex-post + process-grade (theo mục 1c + 4b file này); (2) phân tích đa-góc sâu; (3) khám phá kịch bản + đối chiếu kiến thức cũ/mới; (4) chủ động đề xuất bước tiếp. **Rule đầy đủ + lý do + case gốc: `docs/system/working_rules.md` mục "Nghi thức đóng-vòng hậu-lệnh"** — mục này chỉ là pointer, không lặp nội dung.
