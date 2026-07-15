# Giai đoạn 3 — Quản lý lệnh sau entry: AI hỗ trợ debias, KHÔNG đề xuất rule mới

**Ngày tạo:** 2026-07-07. **Vì sao KHÔNG có 1 công thức TP/SL/trailing mới ở giai đoạn này (khác hẳn cách EA vẫn làm):**

Dự án đã test đúng hướng "tìm rule quản lý lệnh tốt hơn" 4 lần (Nhóm Z2, Z3, Z4) và cả 4 đều thất bại — không phải vì thiếu ý tưởng, mà vì đây là **category error** khi áp cho thủ công+AI:
- Z2 (breakeven/trailing/chốt 1 phần): không cải thiện gì so với thoát động gốc.
- Z3 (R:R cố định 1:1/1:2/1:3): đều tệ hơn thoát động.
- Z4 (extend-if-momentum — "giữ lệnh nếu đà còn tốt"): LÚC ĐẦU trông rất hứa hẹn (R gộp +0,0286R) nhưng placebo bắt buộc lộ ra: random long dùng ĐÚNG quy tắc extend còn tốt hơn (+0,0392R) — quy tắc này chỉ đang cưỡi lên drift tăng dài hạn của gold, không phải giá trị quản lý lệnh thật.

**Bài học rút ra (đã thống nhất với Mduc):** backtest có thể tìm ra pattern, nhưng "có pattern" không đồng nghĩa "hiểu cơ chế" — và quản lý lệnh thủ công không nên bị ép thành thêm 1 rule cơ học nữa để test. Giá trị thật của AI ở giai đoạn NÀY không phải đề xuất công thức mới, mà là hỗ trợ đúng Stage 6-7 (Interpret/Evaluate) của Seven Stages Don Norman — giúp Mduc diễn giải đúng trạng thái sống và đánh giá đúng so với kế hoạch gốc, thay vì để thiên kiến tâm lý (đã có tên, có nghiên cứu thật) bóp méo đánh giá đó.

**Bổ sung 2026-07-10 (`trading_method_first_principles.md` mục 3/5) — LÝ DO KỸ THUẬT vì sao cả 4 lần trên thất bại, không chỉ "category error" chung chung:** Z2/Z3/Z4 đều là 1 công thức PHỔ QUÁT (breakeven cố định, R:R cố định, trailing cố định) áp cho MỌI lệnh, tách rời khỏi lý do cụ thể đã kích hoạt entry — đúng loại lỗi thiết kế hệ thống trade first-principles cảnh báo (exit phải đúng lúc CHÍNH CƠ CHẾ đã tạo ra entry hết tác dụng, không phải 1 con số chung). Đây không phải bằng chứng "không có rule nào đúng" — chỉ là bằng chứng "rule tách rời cơ chế nguồn luôn thất bại".

**[Exploratory — Ý TƯỞNG MỚI, CHƯA backtest, KHÔNG dùng ngay] Nhánh exit-theo-cơ-chế-kích-hoạt:** khác về bản chất với Z2/Z3/Z4 vì KHÔNG phải 1 công thức chung — cửa sổ thoát lệnh gắn với ĐÚNG cơ chế đã đưa ra lý do vào lệnh (Tầng 2 ở `market_analysis_method.md`):
- Entry vì **E3 volume spike** → cơ chế đã đo có cửa sổ tác dụng 1-3 kỳ (bar hiện tại) — nếu qua 1-3 kỳ mà thesis chưa xác nhận, cần đánh giá lại (không nhất thiết đóng ngay, nhưng cơ sở gốc đã hết hiệu lực thống kê).
- Entry vì **tin vĩ mô/London Fix đã biết trước (I2/J1)** → cửa sổ biến động đã đo quanh đúng thời điểm đó — quá 30-60 phút chưa xác nhận, cơ sở gốc cũng hết hiệu lực.
- Entry KHÔNG có Tầng 2 cụ thể (thuần đọc cấu trúc D1/H4) → không có cửa sổ thời gian đã đo, giữ nguyên cách hiện tại (invalidation cấu trúc, mục 2-3 dưới đây).

**Trước khi dùng nhánh này:** phải backtest trên dữ liệu M15/H1 sẵn có (so sánh "đóng sau 1-3 kỳ kể từ E3 trigger" vs "giữ tới invalidation cấu trúc") — làm được ngay, không cần chờ forward-log, đúng bài học vừa rút ra ở `market_first_principles.md` mục 7 (Mduc chỉ ra: đo được thì test bằng dữ liệu lịch sử trước, đừng chờ dùng thật).

**ĐÃ BACKTEST 2026-07-10 (`analysis/test_exit_mechanism_window_vs_structural.py`, M15 n=1.156 tín hiệu hấp thụ mục 3b) — KẾT QUẢ: KHÔNG dùng nhánh này.** Trên đúng tập tín hiệu hướng thật duy nhất của dự án (mục 3b, LOW body_ratio sau volume spike, fade hướng nến spike):
- **Cách B (giữ tới invalidation cấu trúc — giá đóng cửa vượt qua cực trị nến spike, trần an toàn 12 kỳ):** mean=+0,8226 nhưng outlier-check LẬT DẤU (-1,0043 sau loại top 1%) — kém ổn định hơn cả cách A ở k=4.
- **So trực tiếp (paired, cùng 1.156 tín hiệu):** B chỉ tốt hơn A(k=4) 27,9% số lần (bootstrap) — tức là **cách A(k=4) — thoát cố định sau 4 kỳ (~1 giờ), đã dùng từ trước — vẫn tốt hơn** nhánh mới này, không phải ngược lại.
- **Cảnh báo bổ sung phát hiện khi làm test này:** ngay cả cách A(k=4) (đã gọi "đủ tin cậy" trước đây) split-half lệch khá lớn (+0,4362 nửa đầu vs +2,1709 nửa sau — gấp gần 5 lần) — dấu không đổi nhưng độ lớn rất không ổn định theo thời gian, nên coi mức tin cậy là "vừa phải", không phải "vững chắc".

**Kết luận:** giữ nguyên cách thoát hiện tại (thời gian cố định ~4 kỳ/1 giờ cho tín hiệu mục 3b, hoặc invalidation cấu trúc thủ công do Mduc tự đọc cho lệnh thuần Tầng 3 — KHÔNG dùng công thức "giữ tới giá vượt cực trị nến trigger" vừa test). Đây là ví dụ tốt của nguyên tắc dự án: ý tưởng có lý luận hợp lý (mục 3 first-principles) vẫn PHẢI qua kiểm định thật trước khi dùng — không phải vì lý luận đúng mà công thức cụ thể tự động đúng.

---

## 1. Cơ sở tâm lý học cụ thể — disposition effect

**Định nghĩa và nguồn (đã dùng trong skill `market-truth`, không phải khái niệm mới):** Shefrin & Statman (1985), *"The Disposition to Sell Winners Too Early and Ride Losers Too Long"* — đặt tên hiện tượng. Odean (1998), *Journal of Finance*, khảo sát 10.000 tài khoản môi giới Mỹ thật (1987-1993): đo trực tiếp tỷ lệ bán cổ phiếu LÃI cao hơn hệ thống so với tỷ lệ bán cổ phiếu LỖ — nhà đầu tư có xu hướng hiện thực hóa lãi sớm và trì hoãn hiện thực hóa lỗ, một cách BẤT ĐỐI XỨNG so với kỳ vọng thuần túy thống kê.

**Ánh xạ vào Seven Stages (suy luận của dự án, đã ghi nhãn Inferred trong `domain-con-nguoi.md`):** disposition effect vỡ ở **Stage 7 — Evaluate outcome**. Con người đánh giá 1 lệnh đang lãi khác về chất so với 1 lệnh đang lỗ, dù về logic quyết định "giữ hay đóng" phải dựa trên: kế hoạch gốc còn hợp lệ không, không phải dựa trên cảm giác được/mất tại đúng thời điểm đang xem.

**Vai trò của AI ở đây:** KHÔNG phải quyết định hộ "nên đóng hay giữ" — mà là phơi bày rõ: quyết định đang cân nhắc có khớp với kế hoạch đã ghi TRƯỚC khi vào lệnh không, và nếu lệch, lý do lệch là thông tin kỹ thuật mới thật hay là chính disposition effect đang vận hành.

---

## 1b. (Them 2026-07-13) Bang chung DO DUOC tu chinh lenh that cua Mduc — KHONG phai rule moi, la tu-hieu-minh

**Canh bao formula-creep (dung tinh than dau tai lieu + muc 4):** phan nay KHONG de ra cong thuc "chot X% + trail" — do chinh la loai rule Z2 (breakeven/trailing/chot-1-phan) DA test va Reject. Bai hoc 001/002 KHONG duoc bien thanh rule co hoc; no chi lam SAC them khau debias Stage 7.

**Du lieu moi (BINGX-001, BINGX-002 — xem `../../logs/trade_review_rollup.md` + `../../trade_journal.csv`):** disposition effect (muc 1 — Shefrin/Statman/Odean, von do tren 10.000 tai khoan nguoi KHAC) gio da DO DUOC tren chinh Mduc: **2/2 lenh dong winner TRUOC target** (001 truoc TP1; 002 truoc TP roi gia xuyen TP + day D1 kem volume ~40 phut sau). Khong con la hien tuong chung cua "nha dau tu" — la **xu huong ca nhan da xac nhan cua Mduc**, dung "kinh nghiem giong con nguoi" ma journal moi dung de tich luy.

**Y nghia cho debias (KHONG phai action-rule):** khi Mduc thay minh MUON dong lenh DANG LAI som hon ke hoach cau 1 (muc 2), prior nen nghieng MANH ve "day la disposition" (da 2/2), tru khi co invalidation THAT. Hai cau tu van sac hon o Check-in (muc 3):
- Ly do dong la invalidation that (cau 3, muc 2) hay cam giac chot-cho-chac? Voi tien su 2/2 -> mac dinh nghi ve sau.
- Thi truong vua cho tin hieu trend THAT theo huong lenh (vd volume-break) chua? Neu CO ma minh dang muon dong -> gan nhu chac la disposition cat mat trend, khong phai quan tri rui ro (bai hoc 002: volume-break xac nhan trend den NGAY SAU khi dong non).

**Van de Mduc quyet (muc 4 nguyen ven):** AI phoi bay "ban co tien su 2/2 chot-non + thi truong vua xac nhan trend" — KHONG bam lenh, KHONG dat %-runner cung. Cach sua dung ban chat nam o khau dien cau 1 pre-commitment (muc 2): NGHI TRUOC ke hoach cho winner (giu toi dau, co de phan chay tiep trong trend khong) — roi luc dong, doi chieu xem co dang bo ke hoach do vi disposition khong. Sua bang NHAN THUC, khong bang cong thuc.

---

## 2. Pre-commitment — điền ngay khi vào lệnh (nối tiếp quyết định Giai đoạn 2)

Ngay lúc vào lệnh (đã qua Giai đoạn 1 + 2), Mduc tự trả lời ngắn gọn 4 câu sau — không cần hệ thống lưu trữ phức tạp (Giai đoạn 4 sẽ chính thức hóa việc ghi chép), chỉ cần tự ghi hoặc nhớ đủ rõ để đối chiếu lúc check-in:

1. **Kế hoạch nếu giá đi ĐÚNG hướng và đạt vùng lãi đáng kể (ví dụ ~1R):** giữ nguyên tới đâu, hay có điều kiện cụ thể nào để chốt 1 phần/toàn phần?
2. **Kế hoạch nếu giá đi NGƯỢC hướng nhưng chưa chạm SL:** có kịch bản nào khiến Mduc thoát SỚM hơn SL gốc không (VD: cấu trúc giá phá vỡ thesis trước khi chạm SL kỹ thuật)? Nếu không có kịch bản nào, mặc định là "giữ nguyên SL, không dời."
3. **Điều kiện HỦY thesis (invalidation):** giá/thời gian nào cho biết lý do vào lệnh ban đầu đã sai, bất kể P&L hiện tại dương hay âm?
4. **Thời gian tối đa chờ đợi hợp lý:** nếu đi ngang quá lâu không đạt cả mục tiêu lẫn SL, có mốc thời gian nào để coi thesis "hết hạn" không?

**Nguyên tắc:** 4 câu trả lời này CHÍNH LÀ "cố định" theo nghĩa đã thống nhất — quyết định trước, viết ra, dùng để đối chiếu sau. Việc quản lý sau đó có thể "linh hoạt" (phản ứng đúng theo diễn biến sống) nhưng luôn đối chiếu lại 4 câu này trước khi hành động khác đi.

---

## 3. Định dạng "Check-in Memo" — khi Mduc hỏi AI review 1 lệnh đang mở

AI kéo 2 nguồn dữ liệu SỐNG (không cần thêm state lưu trữ mới ở bước này):
- `get_positions()` (đã có, chỉ đọc) → entry price, SL/TP hiện tại, giá hiện tại, P&L nổi, thời gian đã mở.
- `context_snapshot.py` (Giai đoạn 1, đã verify) → bối cảnh session/volatility/volume/mức tròn TẠI THỜI ĐIỂM review (không phải lúc vào lệnh).

```
[Check-in vị thế — 2026-07-07 15:10 GMT]
- BUY 0,02 lot XAUUSDm @ 4128.50, SL 4126.00, TP (nếu có) — hiện tại 4131.20
- P&L nổi: +$5.40, đã mở 3,5 giờ
- Bối cảnh hiện tại (khác lúc vào lệnh, xem context_snapshot.py): overlap London/NY, volatility TRUNG BÌNH, không volume spike, không gần mức tròn

[Đối chiếu Stage 7 — Mduc tự trả lời, AI không đoán hộ]
- Kế hoạch gốc của bạn cho tình huống "đang lãi" (câu 1, mục 2) là gì — hành động hiện tại có khớp không?
- Nếu đang có ý định đóng sớm/dời SL/dời TP NGAY BÂY GIỜ: lý do là (a) điều kiện invalidation (câu 3) đã xảy ra thật, hay (b) cảm giác "chốt cho chắc"/"sợ mất lãi vừa có"? Nếu là (b) — đây đúng là disposition effect (Shefrin & Statman 1985, Odean 1998): xu hướng bán lệnh lãi sớm hơn logic thuần túy đòi hỏi.
- Nếu đang lỗ: có đang cân nhắc dời SL RA XA hơn để "cho nó thêm cơ hội"? Đây là mặt gương của disposition effect (ride losers too long) — cùng 1 nghiên cứu, chiều ngược lại. Đối chiếu câu 2 (mục 2): kịch bản này có nằm trong kế hoạch gốc không, hay là phản ứng tại chỗ?
- Đã quá thời gian tối đa (câu 4) chưa mà vẫn chưa đạt mục tiêu lẫn SL?

[AI KHÔNG tự đề xuất SL/TP mới, KHÔNG tự động điều chỉnh lệnh] — chỉ phơi bày sự khớp/lệch giữa hành động đang cân nhắc và kế hoạch gốc, cộng với cơ sở tâm lý học có tên nếu phát hiện lệch.
```

---

## 4. Ranh giới rõ ràng — Phase 3 KHÔNG làm gì

- KHÔNG đề xuất công thức breakeven/trailing/TP cố định/extend mới — đã test và Reject 4 lần (Z2-Z4), không lặp lại sai lầm áp tư duy EA.
- KHÔNG tự động sửa SL/TP qua MT5 (đúng ràng buộc an toàn `mt5_readonly_server.py` — chỉ đọc, mọi thao tác sửa lệnh do Mduc tự bấm).
- KHÔNG thay quyết định GIỮ hay ĐÓNG — chỉ phơi bày thông tin + cơ sở tâm lý học để Mduc tự quyết có ý thức hơn.
- CHƯA xây hệ thống lưu trữ pre-commitment chính thức (4 câu mục 2 hiện tại Mduc tự nhớ/tự ghi tạm) — đây là việc của Giai đoạn 4 (nhật ký forward-log), cố ý chưa làm ở đây theo đúng yêu cầu làm từng giai đoạn một.

---

## 5. Việc cần Claude Code làm (mở rộng nhẹ, tái dùng tool đã có)

Không cần script mới — `get_positions()` đã có sẵn trong `mt5_readonly_server.py` (đọc-only, đã verify không có order_send/order_check). Việc cần làm chỉ là: khi Mduc muốn check-in 1 lệnh, gọi `get_positions()` + chạy lại `context_snapshot.py`, ghép 2 output theo đúng định dạng mục 3 — không cần code thêm, chỉ cần quy trình dùng đúng 2 tool đã build xong ở Giai đoạn 1.

**Việc DUY NHẤT có thể cần code thêm (tùy chọn, không bắt buộc để dùng Phase 3 ngay):** nếu Mduc muốn AI tự tính R-multiple hiện tại (P&L nổi / risk gốc đã định ở Giai đoạn 2) thay vì tự nhẩm, cần 1 chỗ lưu lại risk gốc lúc vào lệnh (VD: 1 dòng text). Đây chính là hạt giống của Giai đoạn 4 — cố ý để dành, không xây trước.

---

## 6. Biến thể theo Mode — scalping-mode (sniper_micro) chưa được tính tới khi viết tài liệu gốc, thêm 2026-07-09

**Bối cảnh:** tài liệu này viết 2026-07-07, TRƯỚC khi scalping-mode (sniper_micro, mục 8 `market_analysis_method.md`) ra đời 2026-07-08 và trước khi khái niệm Mode được hình thức hoá (`decision_hierarchy.md`, Cấp 2). Toàn bộ mục 2-3 phía trên ngầm giả định 1 khung thời gian đủ để "Mduc chủ động mở chat" xem xét — đúng với swing-mode (SL fractal M15/H4, thường giữ lệnh nhiều giờ) nhưng KHÔNG chắc đúng với scalping-mode.

**Bằng chứng cụ thể (case 14, `no_trade_log.csv`, 2026-07-08):** lần thử sniper_micro đầu tiên, thời gian đọc dữ liệu + tính SL/TP + soạn Decision Memo (vài phút) đã đủ để giá chạy qua vùng SL đề xuất TRƯỚC KHI kịp đặt lệnh thật. Giới hạn CƠ CHẾ này (đã ghi ở mục 8 `market_analysis_method.md`) áp dụng NGUYÊN VẸN cho việc QUẢN LÝ lệnh ở đây, không chỉ lúc entry: nếu 1 lệnh sniper_micro vào được, khả năng cao nó chạm SL/TP trong khung vài phút — nhanh hơn hẳn 1 chu kỳ Check-in Memo qua chat (mục 3) có thể hoàn thành.

**Điều chỉnh câu hỏi 4 (mục 2, "thời gian tối đa chờ đợi hợp lý"):** với swing-mode, câu trả lời hợp lý thường tính bằng GIỜ (khớp khung M15/H4 sinh ra ý tưởng). Với scalping-mode, câu trả lời hợp lý cần tính bằng PHÚT — nếu giá chưa đạt TP/SL/invalidation trong vài phút, "rejection" ban đầu (mục 8 bước 3) đã mất tính thời sự, giữ lệnh lâu hơn không còn đúng logic đã dùng để vào lệnh.

**Cảnh báo thẳng — Check-in Memo (mục 3) nhiều khả năng KHÔNG kịp dùng cho scalping-mode:** cơ chế "Mduc chủ động mở chat, AI kéo dữ liệu, đối chiếu Stage 7" cần tối thiểu vài phút để hoàn thành 1 vòng — đúng bằng hoặc dài hơn cả thời gian sống dự kiến của 1 lệnh sniper_micro. Hệ quả thực tế: quản lý lệnh scalping-mode gần như phải là quyết định TỨC THỜI của Mduc tại chỗ (tự đối chiếu 4 câu pre-commitment trong đầu, không đợi AI xác nhận), hoặc đặt sẵn SL/TP cứng ngay lúc vào lệnh và để lệnh tự đóng theo đó — KHÔNG kỳ vọng có 1 vòng Check-in Memo giữa chừng như swing-mode. Đây không phải nhược điểm cần "sửa" — là giới hạn đã biết của việc quản lý qua kênh chat, đúng tinh thần mục 8 đã cảnh báo ở bước entry, giờ nói rõ nó áp dụng cả ở bước quản lý lệnh.

**Không đổi gì ở mục 1-5 phía trên** — 4 câu pre-commitment, cơ sở disposition effect, và ranh giới "KHÔNG đề xuất rule TP/SL mới" vẫn đúng nguyên vẹn cho CẢ 2 mode. Chỉ khác về ĐƠN VỊ THỜI GIAN kỳ vọng và mức độ khả thi của việc AI kịp tham gia giữa chừng.

---

## Trạng thái: HOÀN TẤT thiết kế (2026-07-07). Không cần vòng verify kỹ thuật với Claude Code vì không có tool mới — `get_positions()` và `context_snapshot.py` đã verify sống ở các giai đoạn trước.

**Chưa làm:** Giai đoạn 4 (nhật ký forward-log — lưu 4 câu pre-commitment + kết quả thật, review định kỳ để tự kiểm chứng cách quyết định thủ công của Mduc, KHÔNG phải để backtest 1 rule).
