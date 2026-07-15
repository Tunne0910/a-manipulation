# Phương pháp đọc thị trường — bộ não phân tích cho vai trò "AI đọc dữ liệu, đề xuất lệnh"

**Đọc `market_first_principles.md` (thêm 2026-07-10) TRƯỚC file này nếu chưa đọc** — tài liệu đó trả lời TẠI SAO cascade 4 tầng dưới đây có ý nghĩa (dòng lệnh mang thông tin thật vs dòng lệnh thanh khoản/tồn kho, actor nào chi phối khung thời gian nào), không chỉ liệt kê PHẢI làm gì. File hiện tại vẫn là quy trình THỰC THI chính — không đổi cấu trúc, chỉ có thêm nền giải thích ở file kia.

**Đọc thêm `trading_method_first_principles.md` (thêm 2026-07-10)** — nền tảng gốc của tầng CHIẾN LƯỢC (sizing/exit/entry phải cùng bám 1 cơ chế nguồn, không tách rời) — giải thích lý do kỹ thuật đằng sau việc mục 5 dưới đây (Mức conviction) và Giai đoạn 2/3 cần sửa lại theo checklist bằng chứng cụ thể thay vì "Tầng 3 rõ đến đâu" cảm tính.

**Ngày tạo:** 2026-07-07. **Vị trí trong toàn hệ thống:** đây là mảnh CÒN THIẾU đã xác định — mọi giai đoạn khác (1-5) xử lý TRƯỚC hoặc SAU 1 quyết định hướng/entry, nhưng chưa có gì tạo RA quyết định đó. Tài liệu này là quy trình cụ thể tôi dùng khi Mduc đưa dữ liệu sống (đa khung), để đi tới 1 đề xuất lệnh có căn cứ: hướng, entry, SL, TP tham khảo, mức tin cậy.

**Nguyên tắc nhãn epistemic (mượn từ `domain-con-nguoi.md`) — bắt buộc dùng xuyên suốt:**
- **[Dự án Confirmed]** — đã kiểm chứng bằng dữ liệu XAUUSD thật của chính dự án này (permutation/placebo).
- **[Dự án Rejected]** — đã kiểm chứng và bác bỏ bằng dữ liệu thật của dự án này — KHÔNG được dùng làm lý do.
- **[TA tiêu chuẩn, chưa test riêng]** — kỹ thuật phân tích kỹ thuật phổ biến, dự án CHƯA tự kiểm chứng bằng dữ liệu riêng, nhưng cũng KHÔNG bị bất kỳ Reject nào của dự án mâu thuẫn trực tiếp — dùng được nhưng phải nói rõ đây là phán đoán theo quy ước ngành, không phải con số đã chứng minh.
- **[Exploratory — ý tưởng mới]** — sinh ra từ việc soát lại Reject (`ea_reject_reclassification_for_manual.md`), CHƯA kiểm chứng — dùng làm 1 điểm cân nhắc phụ, không bao giờ là lý do duy nhất.

Mọi đề xuất lệnh PHẢI gắn nhãn tương ứng cho từng lý do đưa ra — không được trộn lẫn "đã test thật" với "quy ước ngành" mà không nói rõ.

**Sửa 2026-07-07 (Mduc chỉ ra lỗi lặp lại):** bản đầu tài liệu này liệt kê 5 "bước" rồi CỘNG DỒN thành 1 điểm confluence (bước 5 cũ: "đếm số điều kiện thuận lợi") — đây CHÍNH XÁC là kiểu kết hợp PHẲNG mà dự án đã tự test và biết là kém (O1 AND-filter, ML ensemble — cả 2 đều không thêm giá trị/tệ hơn). Nhóm W đã chứng minh cách đúng: mỗi mảnh Confirmed giữ **1 vai trò cấu trúc riêng biệt, KHÔNG PHẢI phiếu bầu ngang hàng** (A1/A3 = KHI NÀO, E3 = TRIGGER, mảnh hướng = câu hỏi hoàn toàn khác). Viết lại đúng thành 1 CHUỖI theo tầng, không phải danh sách để đếm.

---

## Cấu trúc 4 tầng — mỗi tầng trả lời 1 câu hỏi KHÁC NHAU, không phải 1 phiếu bầu

### Tầng 1 — KHI NÀO đáng tin (vai trò: khung/giới hạn trần conviction, KHÔNG phải điểm cộng)

**[Dự án Confirmed]** A1/A3 (session overlap 12:00-16:00 GMT) + C1/C2 (volatility regime tercile). Vai trò của tầng này không phải "cộng 1 điểm nếu đang overlap" — mà là **ĐẶT TRẦN cho conviction tối đa có thể đạt ở Tầng 3**: ngoài overlap và không phải lúc biến động regime cao có lý do chính đáng (VD sắp tin/Fix), trần conviction nên dừng ở Mức 1-2 (`phase2_conviction_risk_sizing.md`) dù Tầng 3 có đọc đẹp đến đâu — vì cấu trúc thời gian quyết định 1 chuyển động quan sát được có đáng tin (thị trường thật đang hoạt động) hay chỉ là nhiễu phiên mỏng. Đây là bộ lọc ĐI TRƯỚC, không phải cộng SAU.

**[Thêm 2026-07-09, Exploratory — đã qua permutation, CHƯA qua placebo cùng domain nên chưa đạt chuẩn Confirmed] Bổ sung: phiên "London thuần" (7:00-12:00 GMT, trước khi NY tham gia) đã tự kiểm — KHÔNG phải khoảng trống bị bỏ sót có edge ẩn.** Trước đây `context_snapshot.py` xếp khung này vào "ngoài overlap và ngoài Á — chưa có bằng chứng riêng, coi như trung tính" chỉ vì A1/A3 gốc chỉ chia 2 phe (Á vs Overlap), chưa từng tự kiểm khung này riêng. Test permutation (n=3000, post-cutoff 2017-02-27, N=55.041 bar H1, cùng methodology A1/A3 — tự verify khớp: Overlap range ratio tính lại ra đúng 1,762x, khớp số đã có trong `research_summary.md`): range/volume khung 7-12h GMT cao hơn Á chỉ +6,6%/+9,0% (p=0,0003/p<0,0001 — có ý nghĩa vì N lớn nhưng effect size rất nhỏ, xa Overlap +76%/+96%). Phát hiện đáng chú ý hơn: tỷ lệ đỉnh/đáy NGÀY hình thành trong khung 7-12h GMT chỉ 11,95% so với kỳ vọng đều theo tỷ trọng giờ 20,83% (p=1,56e-69, cực mạnh) — đây là khung ÍT khả năng nhất trong ngày chứa điểm cực trị, xem theo từng giờ (0-16h GMT) thì cả 5 giờ 7-11h đều dưới mức kỳ vọng, không giờ nào gần bằng Overlap. **Kết luận: xử lý khung 7-12h GMT như "trung tính, gần Á" là ĐÚNG** — không nên nâng trần conviction chỉ vì đã qua giờ Á, phải đợi thật vào Overlap (12h GMT/19h giờ VN) mới nới trần. Script `context_snapshot.py` hiện chưa phân biệt rõ nhãn "trung tính vì chưa test" khỏi "trung tính vì đã test và thấy vậy" — cần Claude Code sửa label khi tiện (không đổi ngưỡng/logic, chỉ đổi câu chữ hiển thị).

### Tầng 2 — TRIGGER, khi nào cần nhìn kỹ hơn NGAY (vai trò: đồng hồ báo thức, KHÔNG phải điểm cộng)

**[Dự án Confirmed, nhưng đã Reject nếu dùng làm entry độc lập — Nhóm K]** E3 (volume spike) chỉ báo "có gì đó đang/sắp xảy ra, dừng lại nhìn kỹ Tầng 3 ngay bây giờ" — nó KHÔNG được cộng vào confluence như 1 lý do hướng, vì bản thân nó không mang thông tin hướng (đã Reject rõ ở Nhóm K). Vai trò của nó thuần túy là rút ngắn thời gian phản ứng, đưa sự chú ý đến đúng lúc — giống hệt cách Nhóm W dùng E3 làm trigger, không phải phiếu bầu.

### Tầng 3 — HƯỚNG (vai trò: LÕI của toàn hệ thống — chỗ duy nhất không có mảnh cơ học nào lấp được)

**Vì sao đây là LÕI, không phải 1 mảnh ngang hàng Tầng 1/2/4:** dự án hiện KHÔNG còn tín hiệu hướng cơ học nào Confirmed (G2, wick_ratio_down, G2-continuation đều đã Reject — xem Z5/Z5b/Z6/Z7b). Vai trò "hướng" trong cấu trúc cascade kiểu Nhóm W đang TRỐNG về mặt cơ học — đây chính xác là lý do toàn bộ hệ thống thủ công+AI tồn tại: con người (đọc đa khung, kinh nghiệm) lấp vào đúng vai trò này, KHÔNG PHẢI 1 phiếu bầu cộng thêm bên cạnh Tầng 1/2/4. Nội dung dưới đây đào sâu từ `research_trading_methods_landscape.md` (khảo sát 24 phương pháp phổ biến) — mọi thứ được giữ lại đã qua sàng lọc: hoặc có cơ sở học thuật/logic cơ chế hợp lý VÀ không bị dự án tự bác bỏ, hoặc trùng đúng phần "có lý" của 1 trường phái phổ biến mà phần "không có lý" đã bị tách ra và loại bỏ.

**3a. Cấu trúc xu hướng đa khung D1→H4→M15 — bộ khung chính**

**[TA tiêu chuẩn — nguyên tắc tổ chức, đã tự kiểm chứng gián tiếp qua Nhóm W]** Multi-Timeframe/Triple Screen (Elder) không phải bản thân 1 domain sinh edge, mà là 1 quy tắc TỔ CHỨC PHÂN TÍCH (khung dài xác định xu hướng, khung ngắn xác định entry) — giá trị của nó phụ thuộc vào chất lượng tín hiệu ở từng khung, không tự nó tạo ra edge (đã research kỹ ở `research_timeframe_methods.md`). Dự án đã áp dụng đúng tinh thần này ở Nhóm W (cascade thời gian+trigger+hướng) — kết quả R gộp/ròng TỐT NHẤT dự án, dù chưa đạt ý nghĩa thống kê (p=0.182, mẫu nhỏ). Đọc, dùng đúng định nghĩa swing đã có sẵn trong code dự án (`swing_utils.py`: fractal 5-bar, tuổi tối thiểu 20 bar):

- **D1 — xu hướng lớn:** chuỗi đỉnh sau cao hơn đỉnh trước + đáy sau cao hơn đáy trước = uptrend; ngược lại = downtrend; không rõ ràng = sideway/không có ý kiến mạnh ở khung này.
- **H4 — xu hướng trung hạn:** cùng cách đọc, đối chiếu với D1 — đồng thuận hay lệch.
- **M15/M5 — điểm entry cụ thể:** swing GẦN NHẤT trên khung này làm cơ sở entry + SL kỹ thuật (không dùng ATR-multiple — Giai đoạn 2).

**Ranh giới bắt buộc giữ (đây là lỗi phổ biến nhất khi áp dụng sai quy mô thời gian — actor-timescale mismatch, bài học Lego):** logic "xu hướng đang chạy → sẽ tiếp tục" (Turtle/Donchian breakout, MA crossover) CHỈ có cơ sở học thuật thật ở quy mô **THÁNG** (time-series momentum, Moskowitz et al. 2012 — học thuật vững nhất trong toàn bộ khảo sát, nhưng dự án tự test T1 trên D1 XAUUSD lookback 12 tháng chỉ p=0.076, không đạt ngưỡng, N=138 tháng có thể quá nhỏ để đạt power). Ở quy mô H1 — đúng khung EA/manual của dự án — **F3 (Reject) cho kết quả NGƯỢC HẲN: đảo chiều nhẹ, nhất quán 10/10 năm, không phải tiếp diễn.** Vì vậy khi đọc D1/H4 ở đây, chỉ dùng **cấu trúc swing HH/HL/LH/LL** (structural, đọc hình dạng đỉnh-đáy đã hình thành), TUYỆT ĐỐI không suy luận kiểu "N nến H1 liên tiếp cùng hướng → sẽ tiếp tục" — đó là đúng logic Turtle/MA-crossover đã bị F3 bác bỏ ở khung giờ này.

**Bổ sung 2026-07-10 (`market_first_principles.md` mục 3c, sau khi dùng skill `market-truth` tách Domain/Pattern/Constraint cho chính câu hỏi "vì sao đọc đa khung có cơ sở"):** ranh giới trên giờ có thêm 1 lớp giải thích cơ chế — Heterogeneous Market Hypothesis (Müller/Dacorogna) + HAR-RV (Corsi 2009) là domain học thuật THẬT cho việc "thông tin cascade giữa các khung thời gian", nhưng bằng chứng mạnh chỉ ở **BIẾN ĐỘNG** (đúng C1/C2/E3 dự án đã Confirmed), KHÔNG ở **HƯỚNG**. Đây là lý do cơ chế SÂU HƠN (không chỉ "F3 Reject ở H1") giải thích tại sao quy tắc "chỉ đọc cấu trúc swing, không suy luận momentum-cascade" ở trên là ĐÚNG — không phải 1 giới hạn tùy tiện, mà khớp đúng ranh giới thật giữa domain-vững (biến động) và domain-yếu/chưa rõ (hướng) của chính lý thuyết heterogeneous-actor. **Nhãn epistemic rõ ràng cho toàn bộ mục 3a (theo kỷ luật bằng chứng của skill `market-truth`):** "cấu trúc đa khung có cơ sở thật" = Supported (domain HMH/HAR + actor theory); "D1/H4 cụ thể phản ánh đúng khung thời gian CTA" = Assumed/Inferred, CHƯA Confirmed trực tiếp (G3 — momentum khung tuần trên chính XAUUSD — kết quả "Proposed, chưa đủ căn cứ" do n=650 tuần thiếu power, KHÔNG PHẢI đã Confirm hay Reject, xem `hypotheses_to_test.md` Nhóm G3) — đây là lý do 3a chỉ cho phép đọc CẤU TRÚC (ít giả định hơn), không cho phép đọc MOMENTUM (giả định nhiều hơn, chưa có bằng chứng đủ mạnh dù theo hướng nào).

**3b. Effort vs Result (Wyckoff) — CÔNG CỤ VẬN HÀNH cho câu hỏi chẩn đoán gốc (nâng tầm 2026-07-10, xem `market_first_principles.md` mục 2/6)**

**[TA tiêu chuẩn, chưa test riêng dưới tên này — nhưng cơ chế lõi trùng C1/C2/C3/E3 đã Confirmed]** Wyckoff (phương pháp lâu đời nhất trong nhóm A, hơn 100 năm) có 1 nguyên lý con logic hợp lý hơn hẳn phần còn lại của trường phái (accumulation/distribution phase-reading, đã bị chính G4 bác bỏ dưới dạng Market Profile Initial Balance): **"nỗ lực vs kết quả"** — volume cao nhưng giá không di chuyển tương ứng = có bên đang hấp thụ lệnh đối ứng. Về bản chất cơ chế, đây CHÍNH LÀ E3 (volume spike dẫn trước biến động, Confirmed) và volatility clustering C1/C2/C3 mặc áo khác — tức là phần "có lý" của Wyckoff đã được dự án khai thác dưới tên khác, còn phần "không có lý" (đọc chính xác pha Accumulation/Distribution cụ thể để dự đoán breakout — định nghĩa quá chủ quan để test khách quan) không giữ lại.

**Nâng tầm 2026-07-10, SỬA LẠI cùng ngày sau khi backtest lịch sử (`analysis/test_effort_vs_result_informed_liquidity.py`, M15 2022-2026, n=3.468 bar volume-spike):** ban đầu viết thành công cụ 2 CHIỀU đối xứng (Kyle informed↔tiếp diễn, inventory↔dội lại) — nhưng dữ liệu thật CHỈ ủng hộ 1 CHIỀU:

- **Volume cao + giá KHÔNG di chuyển proportional (nến thân nhỏ/wick dài, bị hấp thụ) → THIÊN VỀ DỘI LẠI — CÓ CƠ SỞ:** nhóm body_ratio thấp nhất (tercile) cho dịch chuyển cùng hướng trung bình sau 1 giờ = **-1,30** (tức giá thường đảo ngược hướng nến vừa hấp thụ). Outlier-check KHÔNG lật dấu (còn -2,40 sau khi loại top 1%), split-half CẢ 2 nửa thời gian đều âm — nhất quán, đáng tin dùng làm tín hiệu THẬN TRỌNG.
- **Volume cao + giá di chuyển proportional → "thiên tiếp diễn" — KHÔNG ĐỦ CƠ SỞ, đã bỏ claim này:** nhóm body_ratio cao nhất chỉ cho +0,14 (gần 0), outlier-fragile (lật dấu thành -1,14 khi loại đúng 1% lệnh), split-half đảo dấu giữa 2 nửa thời gian (-0,04 rồi +0,33) — đúng kiểu thất bại đã học từ Z7, KHÔNG dùng được.

**Kết luận đã sửa:** mục 3b là công cụ **1 CHIỀU** — chỉ dùng để PHÁT HIỆN dấu hiệu hấp thụ/dội lại (cảnh báo thận trọng với hướng đang thấy), KHÔNG dùng để xác nhận thêm cho hướng tiếp diễn khi KHÔNG thấy hấp thụ (im lặng ở trường hợp đó, không suy ra gì thêm). Đây vẫn là công cụ TRUNG TÂM cho câu hỏi chẩn đoán gốc (`market_first_principles.md` mục 2), nhưng chỉ trả lời được nửa câu hỏi ("có dấu hiệu tồn kho/thanh khoản không") — nửa còn lại ("có dấu hiệu thông tin thật không") CHƯA có công cụ đo được tin cậy. **Ranh giới vẫn giữ nguyên:** 1 lớp ĐỌC ĐỊNH TÍNH, chỉ có ý nghĩa SAU KHI Tầng 2 đã trigger, KHÔNG tự nó cho hướng.

**3c. Cảnh báo riêng về đọc nến/wick bằng mắt (price action thuần túy) — bài học đắt giá nhất của dự án về hướng diễn giải**

**[Dự án Rejected/Hỗn hợp — cảnh báo cụ thể]** Đây là phương pháp dự án đã test NHIỀU NHẤT dưới nhiều tên (G5: pin bar/engulfing folklore, Rejected hoàn toàn; Nhóm S: wick_ratio dẫn xuất đúng chuỗi Don Norman thay vì copy tên pattern — phát hiện tương quan thật NHỎ nhưng THEO HƯỚNG TIẾP DIỄN, ngược với hầu hết price-action folklore vốn diễn giải wick dài là đảo chiều kiểu pin bar; sau đó Z5 kiểm định domain-matched placebo cho thấy ngay cả hiệu ứng "đúng hướng" này cũng không vượt qua placebo — Reject dứt điểm). Bài học giữ lại KHÔNG phải "tránh nhìn nến" (vẫn cần nhìn nến để xác định swing M15 ở mục 3a) mà là: **đọc hình dạng nến/wick bằng trực giác/folklore có thể sai cả VỀ HƯỚNG diễn giải, không chỉ sai về việc có tín hiệu hay không.** Khi Tầng 3 "cảm thấy" 1 wick dài là dấu hiệu đảo chiều theo trực giác price-action phổ biến — đây chính xác là điểm dự án có bằng chứng thật để thận trọng gấp đôi, không phải điểm để tự tin thêm.

**3d. Danh sách KHÔNG dùng làm căn cứ đọc hướng ở Tầng 3 — có nguồn/bằng chứng cụ thể**

- **ICT/SMC (order block, Fair Value Gap, liquidity sweep/stop hunt, OTE, chuỗi lắp ráp đầy đủ):** dự án đã test qua 4 vòng (2026-07-10, mỗi vòng sửa 1 lỗi phương pháp research bị Mduc chỉ ra) — không chỉ liquidity sweep (E1/G1 Reject dứt điểm từ trước) mà cả Order Block riêng lẻ (Reject, không có edge), Fair Value Gap riêng lẻ (edge quá nhỏ/không bền), OTE riêng lẻ (đáng chú ý nhưng không live-tradeable như đã đo), và quan trọng nhất — **toàn bộ chuỗi lắp ráp đúng như ICT dạy (sweep→displacement→OB→retest→SL/TP theo đúng luật risk management gốc)**, test cả bản đơn khung (H1, R=-0,25, thua ngẫu nhiên có ý nghĩa p=0,0000) lẫn đa khung đúng chuẩn nguồn (H4→M15, không khác ngẫu nhiên p=0,244, tự nó không ổn định). Có lý do cơ chế SÂU hơn (không chỉ "không đúng" từng mảnh) — xem `market_first_principles.md` mục 3c: domain đa khung thật (HMH/HAR) chỉ mạnh cho BIẾN ĐỘNG, ICT dùng nó để suy HƯỚNG — sai domain ngay từ giả định gốc. Xem `confirmed_mechanisms_catalog.md` mục "Bổ sung 2026-07-10" (4 lần) cho chi tiết đầy đủ.
- **Elliott Wave:** phê bình học thuật đồng thuận cao nhất trong toàn khảo sát — Mandelbrot/Aronson chỉ rõ đây là phương pháp unfalsifiable-by-design (khớp với BẤT KỲ đoạn lịch sử nào tùy cách đếm sóng chủ quan) — không thể pre-register khách quan, không đáng đầu tư thời gian test.
- **Harmonic pattern (Gartley/Bat/Butterfly) và Fibonacci retracement độc lập:** nghiên cứu peer-review (ScienceDirect) tìm thấy xác suất bật giá tại vùng Fibonacci KHÔNG PHÂN BIỆT được với vùng không-Fibonacci ngẫu nhiên — khác hẳn E4 (mức tròn, Confirmed nhỏ) vì E4 dựa trên anchoring tập thể THẬT (số tròn dễ nhớ, nhiều người thật sự dùng), còn Fibonacci không có cơ sở toán học tự nhiên nào khiến giá "biết" tỷ lệ 61.8%.
- **Market Profile / Value Area / Initial Balance nén-giãn:** đã trực tiếp Reject (G4 — Initial Balance hẹp cho range còn lại RỘNG HƠN, ngược hoàn toàn dự đoán "lò xo nén").
- **VWAP như đường hỗ trợ/kháng cự bán lẻ:** VWAP học thuật vững CHO ĐÚNG MỤC ĐÍCH GỐC (benchmark thực thi lệnh tổ chức lớn) — dùng làm tín hiệu định hướng ở quy mô 0.01 lot là actor-mismatch kiểu Lego (đúng công cụ, sai "phòng"/ngữ cảnh sử dụng), không phải vì thiếu dữ liệu.
- **Chart pattern hình học cổ điển (head-shoulders, triangle, flag):** chưa test trực tiếp trong dự án (khoảng trống thật) nhưng ưu tiên THẤP — bằng chứng ngoài cho thấy hindsight bias cao, không có actor/bias tâm lý cụ thể để pre-register giả thuyết đúng cách (đòi hỏi domain-con-nguoi.md).
- **Grid trading / Martingale (dùng để "gỡ" lệnh thua, không liên quan đọc hướng nhưng nêu ở đây vì hay bị trộn vào cùng hệ thống):** phản bác toán học trực tiếp — drift kỳ vọng bằng 0, lỗ lũy kế tăng theo cấp số nhân, đặc biệt nguy hiểm ở vốn nhỏ $200. TUYỆT ĐỐI không dùng cho size/quản lý lệnh dù dưới bất kỳ hình thức "trung bình giá" nào.

**3e. RSI/Bollinger — ĐÃ ĐÓNG (sửa 2026-07-07, không còn là khoảng trống)**

**[Dự án Rejected — Nhóm Z/Z1, cùng ngày với bản đầu mục này]** Bản đầu của mục này (viết sớm hơn cùng ngày) liệt kê RSI/Bollinger mean-reversion là "khoảng trống lớn nhất chưa test" — dựa theo `research_trading_methods_landscape.md` viết TRƯỚC khi Nhóm Z chạy. Thực tế: Nhóm Z (`test_group_z1_rsi_bollinger_meanreversion.py`) đã test ngay trong cùng phiên và **Reject dứt điểm, tệ hơn cả placebo ngẫu nhiên cùng hướng** — RSI<30 long (−0,0156R) và Close<BB_lower long (+0,0013R) đều THẤP HƠN random long cùng n (+0,0317R/+0,0322R, do drift tăng dài hạn gold); RSI>70 short (−0,0614R) cũng tệ hơn random short (−0,0290R). Diễn giải: đúng lúc oscillator báo cực trị, XAUUSD H1 có xu hướng TIẾP DIỄN mạnh hơn trung bình — ngược hẳn tiền đề mean-reversion, khớp với F3. **TUYỆT ĐỐI không dùng RSI quá mua/quá bán hay chạm dải Bollinger làm lý do fade tại Tầng 3** — đây không phải "chưa đủ bằng chứng" mà là bằng chứng chủ động ngược hướng. Đây là bài học tự thân: 1 tài liệu mining nguồn ngoài (landscape survey) có thể lỗi thời chỉ trong VÀI GIỜ nếu dự án tự test ngay sau đó — luôn đối chiếu `confirmed_mechanisms_catalog.md`/`hypotheses_to_test.md` (bản cập nhật nhất) trước khi tin 1 khoảng trống được nêu ở tài liệu khảo sát cũ hơn.

**Khoảng trống thật còn lại sau Nhóm Z:** không còn domain/pattern nào đã khảo sát (24 phương pháp phổ biến + toàn bộ domain map A-Z7b) mà chưa được test trực tiếp bằng dữ liệu XAUUSD thật của dự án, ngoại trừ chart pattern hình học cổ điển (mục 3d, ưu tiên thấp vì hindsight bias) và order flow/stat arb (chặn bởi giới hạn vật chất — dữ liệu Level 2, vốn đa instrument). Tầng 3 hiện dựa hoàn toàn vào phán đoán con người (cấu trúc đa khung 3a + effort-vs-result 3b), không còn 1 mảnh cơ học nào khác đang chờ test.

**Ghi chú phạm vi:** F3 (Reject) chỉ nói về đảo chiều nhẹ ở lag 1-3 GIỜ trên H1 — không mâu thuẫn với đọc xu hướng đa ngày ở D1/H4 (mục 3a).

**3f. Chọn SL khi có nhiều điểm swing đối nghịch — quy tắc bổ sung 2026-07-08 (rút ra từ dogfooding thật)**

**[Quan sát sống, không phải test lịch sử]** 3 lần dogfooding đầu tiên (12:36 GMT 07-07, 16:20 GMT 07-07, 04:33 UTC 07-08 — xem `no_trade_log.csv`) đều gặp cùng 1 vấn đề: khi Tầng 3a cho ra ý hướng ở M15, thường có NHIỀU điểm swing hợp lệ có thể dùng làm SL — 1 điểm gần trên đúng M15 (chặt, nhưng đôi khi chưa đủ "chứng minh" invalidation) và 1 điểm xa hơn trên H4 (chắc chắn hơn về mặt cấu trúc, nhưng thường rộng 15-40$, tương đương 7.5-20% vốn $200 ở lot tối thiểu 0.01 — vượt trần mọi Mức đã định nghĩa ở Giai đoạn 2). Case 16:20 GMT 07-07 là ví dụ điển hình: hướng đồng thuận thật (D1+H4+M15 đều giảm, có volume support), nhưng SL cấu trúc hợp lệ gần nhất là swing M15 rộng $36.66 — fail risk check, phải bỏ lệnh dù đọc hướng đúng.

**Quy tắc:** SL PHẢI lấy từ ĐÚNG khung thời gian đã sinh ra ý tưởng ở Tầng 3a — ý tưởng entry hình thành từ swing M15 thì SL phải là swing M15 tương ứng (điểm invalidation thật của chính ý tưởng đó), KHÔNG được nhảy sang SL H4 rộng hơn chỉ vì nó "an toàn hơn" hay ngược lại nới SL đến mức nuốt luôn dao động bình thường. Nếu SL đúng khung vẫn rộng hơn ngân sách risk% của Mức hiện tại (Giai đoạn 2): hành động đúng là **CHỜ** một điểm cấu trúc chặt hơn hình thành (ví dụ: giá hồi lại gần hơn tạo swing M15 mới, hoặc chuyển sang chờ setup ở Mức conviction thấp hơn với size nhỏ hơn tương ứng) — TUYỆT ĐỐI không (a) nới risk% vượt trần Mức để "vừa" size, hay (b) chọn 1 con số SL tùy tiện không phải điểm invalidation cấu trúc thật (kiểu "cứ đặt $10 cho chắc"). Một SL không neo vào cấu trúc thật thì bản thân risk-check chỉ còn là hình thức — chính là sai lầm ATR-multiple đã bị Giai đoạn 2 sửa (constraint #2 trong `master_strategy_synthesis.md` Phần II), không nên lặp lại dưới dạng khác.

**Hệ quả chấp nhận được:** quy tắc này có nghĩa là nhiều lần Tầng 3 đọc đúng hướng vẫn sẽ KHÔNG vào lệnh vì SL không đủ chặt — đây không phải lỗi hệ thống mà là hệ quả trực tiếp của vốn thật $200. Ghi mọi trường hợp này vào `no_trade_log.csv` để sau này kiểm tra xem đây có phải rào cản cấu trúc lặp lại thường xuyên (cần xem lại toàn bộ cách định nghĩa Mức ở Giai đoạn 2) hay chỉ là ngẫu nhiên của vài lần đầu.

**3g. Addendum [Exploratory] — dùng 3b (effort-vs-result) làm SL TẠM khi chưa có fractal-swing chặt, thêm 2026-07-08 sau case 2/5/6/7 lặp lại cùng 1 rào cản**

**Vấn đề cụ thể đã lặp 4 lần:** trong 1 cú di chuyển nhanh một mạch (không có nhịp nghỉ), swing M15 fractal-confirm (mục 3a) luôn trễ ít nhất 2 bar (tới 30 phút) và thường KHÔNG hình thành gần giá — kết quả là SL theo đúng quy tắc 3f ngày càng RỘNG RA thay vì hẹp lại khi giá đi càng xa, khiến Tầng 3 đọc đúng hướng nhưng không bao giờ đủ điều kiện vào lệnh trong đúng những cú di chuyển mạnh nhất. Đây KHÔNG phải lỗi thiết kế — là đánh đổi có chủ đích (ưu tiên SL neo cấu trúc thật) — nhưng đáng có 1 lối thoát CÓ KỶ LUẬT thay vì chỉ ghi nhận và chờ.

**Lối thoát [Exploratory, CHƯA từng test như 1 tổ hợp]:** khi Tầng 2 đã bắn trigger (E3 volume spike) và 3b phát hiện dấu hiệu hấp thụ (volume cao, nến thân nhỏ/wick dài ngược hướng đang di chuyển) TẠI đúng bar đó hoặc vài bar sau — có thể dùng đỉnh/đáy của CHÍNH bar hấp thụ đó (không cần chờ đủ 2 bar sau để fractal-confirm) làm SL tạm cho ý tưởng đang hình thành.

**Ranh giới bắt buộc, để không lặp lại lỗi Constraint #6 (kết hợp 2 mảnh Confirmed-phi-hướng không tự nhiên sinh ra giá trị):**
- Đây là 1 tổ hợp MỚI (E3 + 3b) chưa hề được test như 1 tổng thể — KHÔNG được vay mượn độ tin cậy từ việc E3/C1-C3 hay 3b từng đứng vững riêng lẻ.
- Chỉ dùng ở Mức 1 hoặc trong ngân sách $40 thử nghiệm — KHÔNG BAO GIỜ ở Mức 2-3 cho tới khi có forward-log riêng đủ số lệnh để tự đánh giá.
- Mọi lệnh dùng lối thoát này PHẢI ghi `sl_type = exploratory_3b` (thêm cột nếu cần) trong `trade_journal.csv`/`no_trade_log.csv`, tách bạch khỏi SL fractal-confirm chuẩn (mục 3a/3f) — để sau này so sánh forward outcome giữa 2 loại SL, không trộn lẫn khi đánh giá.
- Nếu sau vài lần dùng thấy tệ hơn chờ fractal (win rate/R thấp hơn rõ rệt), loại bỏ ngay — đây là thử nghiệm có hạn mức, không phải luật mới mặc định.

### Tầng 4 — XÁC NHẬN/LỌC SAI SÓT (vai trò: lưới an toàn SAU CÙNG, không phải nguồn sinh ý tưởng)

Sau khi Tầng 3 đã cho ra 1 ý tưởng hướng cụ thể, tầng này chỉ làm 2 việc:
1. **[Dự án Rejected]** Tự-kiểm: lý do đang nghĩ có trùng bảng Loại A không (`ea_reject_reclassification_for_manual.md` mục 1, hoặc `phase1_pretrade_decision_framework.md` mục 4)? Nếu có — CẢNH BÁO kèm số liệu, không lặng lẽ bỏ qua.
2. **[Dự án Confirmed, effect rất nhỏ]** E4 (mức tròn) — chỉ CỘNG THÊM 1 chút tự tin nếu đã có ý tưởng từ Tầng 3, KHÔNG BAO GIỜ tự nó tạo ra ý tưởng.

**[Dự án Confirmed — cơ chế, chưa Confirmed cách khai thác]** Trường hợp đặc biệt của Tầng 2: nếu đang trong vòng 15 phút trước giờ London Gold Fix (10:30/15:00 London) hoặc tin vĩ mô lớn đã biết trước — đây là trigger MẠNH HƠN E3 thường (I2/J1, p cực nhỏ). Vai trò vẫn là TRIGGER (chờ hướng xác nhận thật rồi mới để Tầng 3 vào việc), không phải tự nó cho hướng.

---

## 5. Nối vào Mức conviction Giai đoạn 2 — theo TẦNG (cascade), không theo tổng điểm

Mức conviction (`phase2_conviction_risk_sizing.md` mục 4 — dùng "Mức" để không trùng chữ "Tầng" ở đây) được quyết bởi: **Tầng 3 (đọc đa khung) có rõ ràng/đồng thuận D1-H4 không** làm nền tảng chính, **Tầng 1 đặt TRẦN** (không cho phép vượt Mức 2 nếu ngoài overlap và không có trigger mạnh), **Tầng 4** chỉ có quyền HẠ Mức hoặc phủ quyết hoàn toàn (nếu dính cảnh báo Loại A nghiêm trọng) — không có quyền tự nâng Mức. Đây không phải phép cộng — 1 setup không thể đạt Mức 3 chỉ vì "đủ 4/4 điều kiện thuận lợi cộng dồn", nó đạt Mức 3 vì Tầng 3 đủ rõ VÀ không bị Tầng 1 giới hạn trần VÀ không bị Tầng 4 phủ quyết.

---

## 6. Định dạng đề xuất lệnh — output cụ thể tôi sẽ đưa

**Trước khi viết bất kỳ output nào dưới đây — tự kiểm tra 2 việc rẻ, không cần Claude Code (thêm 2026-07-08, sau khi tự mắc lỗi báo "ổn, không cần làm gì" trong lúc giá đã di chuyển mạnh sau đó):**
1. Đọc trực tiếp `watch_levels.csv` + `mcp/watch_levels_state.json` (có quyền đọc file trực tiếp, không cần hỏi Claude Code) — nếu tất cả mức đang "sống" đã fire hết hoặc chỉ còn mức sai hướng so với giá đang di chuyển, đây LUÔN là dấu hiệu cần thêm mức mới, không phải trạng thái bình thường bỏ qua được (xem `phase5_alerting_when_to_check_in.md` mục 6).
1b. **(Thêm 2026-07-09)** Đọc trực tiếp `mcp/context_snapshot_state.json` (Tầng 1: session/regime/volume spike/mức tròn) và `mcp/recent_swings_state.json` (swing full ladder D1/H4/H1/M30/M15/M5/M1 — mở rộng 2026-07-13) — cũng không cần hỏi Claude Code, tự ghi mỗi 5 phút qua Task Scheduler `XAUUSD-LiveStateWriter` (song song `alert_watcher.py`, xem `system_architecture.md`). CHỈ soạn prompt nhờ Claude Code chạy `context_snapshot.py`/`get_recent_swings.py` tay khi cần khung KHÁC 7 khung ladder (D1/H4/H1/M30/M15/M5/M1) hoặc chi tiết OHLCV từng bar (state chỉ giữ swing + Tầng 1, không có bar thô).
1c. **(Thêm 2026-07-12)** Chạy `python3 analysis/setup_enumerator.py` (Cowork tự chạy được trong sandbox — xem `system_architecture.md` mục 4f) và đính bảng "menu setup khả thi" vào memo: chỉ đề xuất entry/SL/TP nằm trong nhóm PASS sàn chi phí, hoặc nói rõ vì sao đề xuất nằm ngoài menu. Menu KHÔNG có thông tin hướng — nó chỉ cắt trước những setup có kỳ vọng âm sau chi phí hoặc không size nổi trên $200.
2. Kiểm tra giờ thật hiện tại (qua bash) và so với timestamp của dữ liệu đang dùng — nếu cách nhau quá xa (quá vài chục phút với 1 kết luận "hiện tại"/"vừa xảy ra"), phải nói rõ đây là dữ liệu có thể đã cũ, không khẳng định như đang live. Áp dụng cho CẢ 3 file `_state.json` (watch_levels, context_snapshot, recent_swings) — mỗi file check `generated_utc`/`_last_poll.utc` riêng, không suy ra file này fresh vì file kia fresh.

**Ghi rõ LOẠI cập nhật ở đầu output — không để ngỏ, tránh đúng cảm giác "mơ hồ" đã từng xảy ra:**
- **Decision Memo đầy đủ** — có đủ Tầng 1 (session/regime từ context_snapshot.py) + Tầng 3, đúng định dạng dưới đây.
- **Cập nhật cấu trúc** — chỉ có Tầng 3 (đọc đa khung/breakdown/swing mới), CHƯA có Tầng 1, không phải 1 đề xuất lệnh đầy đủ, chỉ để cập nhật bối cảnh.

**5a. SỬA 2026-07-11 (Mduc quyết định trực tiếp, thay thế quy tắc "Mduc đọc trước" 2026-07-10): AI làm TOÀN BỘ phân tích (Tầng 1-4 + diễn giải Tầng 3), Mduc là người QUYẾT ĐỊNH cuối và tự xử lý mọi vấn đề phát sinh.**

**Lý do đổi:** quy tắc cũ (mục 5a bản 2026-07-10) giả định Mduc có đủ vốn kiến thức để tự đọc Tầng 3 trước — thực tế Mduc không có nền tảng trading, nên bắt tự đọc trước chỉ tạo ma sát mà không xây được gì (Gulf of Execution quá rộng để tự vượt qua một mình). Mduc đã cân nhắc và CHỌN trực tiếp: chấp nhận AI làm hết phần phân tích, đổi lại tự chịu trách nhiệm quyết định vào lệnh + xử lý phát sinh, và chấp nhận rủi ro thực chiến sẽ khác backtest — đây là quyết định CÓ CÂN NHẮC (informed), không phải AI tự ý chọn.

**Điều KHÔNG đổi (Constraint #7 vẫn nguyên vẹn, chỉ đổi ai làm bước Interpret, không đổi bản chất giới hạn):** backtest vẫn không kiểm chứng được liệu tổ hợp "AI phân tích đầy đủ + Mduc quyết" có edge thật hay không — chỉ forward-log thật (Giai đoạn 4) mới trả lời được, đúng như mọi phương án khác đã bàn. Việc đổi vai trò này KHÔNG làm giảm nhu cầu ghi log/theo dõi track record theo thời gian.

**Cách AI phân tích để tránh rơi vào "quyết định hộ trá hình" (theo đúng tinh thần khung Don Norman/ACH đã thảo luận, dùng làm CẤU TRÚC trình bày chứ không phải để giấu 1 verdict đơn nhất):**
1. Luôn trình bày ÍT NHẤT 2 giả thuyết cạnh tranh (không chỉ 1 hướng), kèm bằng chứng ủng hộ/phản bác từng giả thuyết — không chốt sẵn 1 câu trả lời duy nhất rồi diễn giải một chiều.
2. **SUPERSEDED 2026-07-12 (Mduc duyệt — xem `decision_log.md` + `rule_corrections.md`):** quy tắc cũ "không dùng điểm số, chỉ nhãn định tính" bị thay thế. Lý do đổi: nhãn định tính không đo được calibration — không có con số thì không bao giờ trả lời được "AI đọc thị trường có hơn coin flip không" (Nhóm CAL, `hypotheses_to_test.md`). Quy tắc MỚI: mỗi Decision Memo đầy đủ PHẢI kết bằng **xác suất chủ quan cho hướng đang nghiêng**, chỉ dùng bucket thô 50/55/60/65/70% (không số lẻ — chống ảo giác chính xác, đúng mối lo của quy tắc cũ), kèm nhãn cố định "xác suất CHỦ QUAN để đo calibration, KHÔNG phải xác suất tính từ backtest". **Cấm trung lập NGẦM** (mô tả 2 kịch bản rồi rút lui không số) — nhưng "50%" TƯỜNG MINH là hợp lệ và có nghĩa vận hành rõ: 50-55% = tự động đứng ngoài, không trade. Điểm 4 dưới đây KHÔNG đổi: xác suất là cam kết của AI để đo lường, không phải quyết định vào lệnh — quyết định vẫn của Mduc.
3. Luôn nêu rõ điều kiện VÔ HIỆU HOÁ (invalidation) cho hướng đang nghiêng về, không chỉ nêu lý do ủng hộ.
4. Quyết định CUỐI (vào lệnh/không, size, xử lý khi có biến động ngoài dự kiến) luôn để trống cho Mduc — AI không tự điền "Quyết định:" trong bất kỳ trường hợp nào.

**Ngoại lệ tốc độ (sniper_micro/tin đang ra) không còn cần thiết theo nghĩa cũ** — vì giờ AI luôn phân tích trước, không phải chờ Mduc đọc trước nữa, nên độ trễ phân tích (bài học case 14, `no_trade_log.csv`) vẫn là rủi ro cần nhắc nhưng không còn là "ngoại lệ của quy tắc" — là rủi ro chung, cần Mduc tự cân nhắc thời gian còn lại trước khi quyết định.

**5b. Lăng kính `market-truth` theo TRẠNG THÁI — công tắc = volatility tercile (thêm 2026-07-13, Mduc duyệt; xem `rule_corrections.md` + skill `market-truth`).**

Dùng skill `market-truth` khi phân tích để có góc nhìn tốt hơn — nhưng nó là kỷ luật TƯ DUY (chậm hơn), KHÔNG phải checklist rải mọi lúc. **Trade-off cốt lõi (ghi rõ theo yêu cầu Mduc):** soi lăng kính = chậm; nhưng bỏ hẳn lúc biến động = mù đúng lúc bias người trade bùng mạnh nhất VÀ một phán đoán hướng sai đắt nhất (BINGX-001: thoát non mất 0.65R chính vì bias kích hoạt lúc tercile chuyển CAO). Giải: **tách ĐỘ NẶNG theo trạng thái, không bật/tắt nhị phân.** Công tắc KHÁCH QUAN = `vol_tercile` trong `mcp/context_snapshot_state.json` (đã đo mỗi 5 phút) — không phán đoán tay "thấy có vẻ biến động".

Ba chế độ:
- **Relay số thuần (mô tả, KHÔNG diễn giải/đề xuất) → BỎ QUA.** Đọc state, báo giá/mức/freshness, ghi field journal đã biết. Chưa diễn giải gì thì không có gì để soi. *Lỗ hổng cần canh:* nếu "status" NGẦM chứa phán đoán ("giá đang hồi, có thể test lại 4058") thì KHÔNG còn là relay thuần — là mini-memo, PHẢI soi. Phân biệt theo BẢN CHẤT (mô tả vs diễn giải), không theo độ dài hay nhãn tự gắn.
- **Yên / tercile TRUNG BÌNH-THẤP / đang macro-dựng kịch bản setup / đọc report Claude Code / quyết Confirm-Reject → FULL PASS.** Chạy đủ 3 lăng kính (vật chất: raw data + nền công thức có đúng không; thị trường: có actor thật sau dòng lệnh hay chỉ artifact đo lường/thanh khoản-tồn kho; con người: bias đối ứng + bias của chính tôi) + kỷ luật bằng chứng. Đây là lúc dồn suy nghĩ VÀ nhét kết luận sẵn vào setup tuyên-bố-trước (điểm 3 invalidation + kế hoạch quản lý tercile ở template dưới) để lúc biến động khỏi phải nghĩ lại.
- **Tercile CAO + đang có setup chạy/thực thi → CHỈ 1 phản xạ: bias-check con người** ("tôi có đang đuổi / hoảng / chốt non không?" — cắn nhanh nhất đúng lúc này, hỏi gần như tức thì). KHÔNG chạy full deliberation (giữ tốc độ). Mọi thứ nặng đã pre-load từ lúc yên.

**Ràng buộc kèm theo (trade-off của chính giải này, nói cho công bằng):** giải này DỰA VÀO việc thật sự làm full-pass lúc yên; nếu bỏ khâu chuẩn bị rồi mới vào biến động thì trắng tay, không có gì đối chiếu — đó là kịch bản tệ nhất. Nó chuyển gánh nặng kỷ luật sang "phải dựng setup TRƯỚC", không phải "ứng biến giỏi lúc nóng".

**Lỗi mẫu đã bắt (2026-07-13):** phân tích rủi ro CROSS/ISOLATED của BINGX-001 KHÔNG phải relay thuần — nó là tính toán/kết luận, nên đáng lẽ đã phải qua lăng kính vật chất ("công thức liq này đứng trên nền margin nào?") và sẽ bắt được lỗi trước khi nói. ⇒ hễ có TÍNH TOÁN/KẾT LUẬN thì vẫn soi, kể cả khi trông như một câu trả lời nhanh.


```
[Đề xuất lệnh — dựa trên dữ liệu Mduc cung cấp lúc <timestamp>]

Tầng 1 (KHI NÀO — đặt trần): <overlap/không, volatility regime> → trần conviction tối đa: Mức <X>
Tầng 2 (TRIGGER — lý do nhìn kỹ ngay): <volume spike / trước Fix-tin tức / không có trigger đặc biệt>
Chẩn đoán dòng lệnh (thêm 2026-07-10, sửa cùng ngày sau backtest — chỉ 1 chiều, xem market_first_principles.md
  mục 2/6 — CHỈ điền khi Tầng 2 CÓ trigger, dùng mục 3b effort-vs-result): <CÓ dấu hiệu hấp thụ (thân nhỏ/wick
  dài) — thận trọng hơn với hướng đang thấy, thiên dội lại / KHÔNG có dấu hiệu hấp thụ — không suy ra thêm gì,
  vẫn theo Tầng 3 bình thường / không có trigger nên bỏ qua bước này>
Tầng 3 (HƯỚNG — lõi, đọc đa khung, AI phân tích đầy đủ theo mục 5a):
  Giả thuyết A (<LONG/SHORT>): D1 <...>, H4 <...> — bằng chứng ủng hộ: <...> / bằng chứng phản bác: <...>
  Giả thuyết B (chiều ngược lại hoặc "chưa đủ rõ"): bằng chứng ủng hộ: <...> / bằng chứng phản bác: <...>
  Nghiêng về giả thuyết nào và vì sao: <...>
  Điều kiện VÔ HIỆU HOÁ giả thuyết đang nghiêng: <giá cụ thể/sự kiện cụ thể>
  entry/SL tham khảo dựa trên swing M15 <cụ thể> [TA tiêu chuẩn — phán đoán, không phải rule đã chứng minh]
Tầng 4 (XÁC NHẬN/LỌC): cảnh báo Loại A <có/không, cụ thể>; mức tròn <củng cố nhẹ/không liên quan>
Market-truth pass (mục 5b — CHỈ khi full-pass; tercile CAO đang thực thi thì rút còn 1 dòng bias-check): actor thật sau dòng lệnh? <có/không, ai> | artifact đo lường? <có/không> | bias của chính tôi đang hoạt động? <cái nào/không>

→ Tham khảo: <LONG/SHORT> tại vùng <giá>, SL kỹ thuật <giá>, TP tham khảo <giá, không phải TP cứng>
→ Trần conviction (do Tầng 1 quyết): Mức <X> — Mduc chọn Mức cuối cùng (≤ trần), có thể thấp hơn
→ Xác suất chủ quan cho hướng nghiêng (SỬA 2026-07-12, thay "Mức tin cậy" định tính): <50/55/60/65/70>%
   — xác suất CHỦ QUAN để đo calibration (Nhóm CAL), KHÔNG phải xác suất từ backtest. 50-55% = đứng ngoài.
→ Kế hoạch quản lý TUYÊN BỐ TRƯỚC theo volatility tercile hiện tại (thêm 2026-07-12): tercile <thấp/giữa/cao>
   → <vol cao: setup nhanh, thoát chặt theo <rule cụ thể> / vol thấp: giữ theo cấu trúc, trail theo <mức cụ thể>>
   — ghi TRƯỚC khi vào lệnh để forward log sau này đối chiếu được "kế hoạch đã tuyên bố vs đã làm thật"

[Quyết định vào lệnh hay không, size chính xác, và mọi hành động xử lý phát sinh do Mduc tự quyết — AI không điền phần này]
```

**Bắt buộc thêm 2026-07-11 (để dashboard `system_status.html` có dữ liệu thật cho mục "Nhận định thị trường gần nhất"):** ngay sau khi viết xong 1 Decision Memo đầy đủ ở trên (không áp dụng cho "Cập nhật cấu trúc"), Cowork PHẢI append 1 dòng vào `mcp/decision_memos_log.json` (schema: xem `system_architecture.md`; **mở rộng 2026-07-12** thêm 5 field: `asset` (mặc định "XAUUSD" — memo BTC ghi "BTC"), `stated_probability` (int, bucket 50-70), `vol_tercile`, `management_plan`, `resolution: {status: "pending", resolved_utc: null, note: ""}` — quy tắc chấm win/loss/void định nghĩa TRƯỚC ở Nhóm CAL `hypotheses_to_test.md`, Cowork điền resolution khi kiểm tra lại, không đổi định nghĩa sau khi đã có kết quả) trước khi kết thúc lượt trả lời — đây là nguồn dữ liệu DUY NHẤT cho dashboard hiển thị nhận định, không có cách nào khác để dashboard (script Python thuần, không có AI) tự tạo ra nội dung này. Nếu quên bước này, dashboard sẽ hiển thị nhận định cũ/rỗng dù Cowork vừa phân tích xong — đúng kiểu lỗi "dữ liệu cũ nhưng trông như live" đã từng bị nhắc ở mục 6 phía trên.

---

## 7. Danh sách nhanh — khuyến khích dùng vs. tránh dùng

**Khuyến khích [TA tiêu chuẩn/Dự án Confirmed]:** cấu trúc swing HH/HL-LH/LL đa khung (mục 3a), effort-vs-result/volume-price divergence tại thời điểm trigger (mục 3b, cơ chế = E3/C1-C3 Confirmed), ATR làm ngữ cảnh biến động (không làm SL), tick_volume làm ngữ cảnh (không làm tín hiệu hướng độc lập), session overlap, đồng thuận đa khung D1-H4, phản ứng thủ công quanh tin tức/Fix đã biết giờ trước.

**Tránh, có số liệu cụ thể bác bỏ [Dự án Rejected]:** liquidity sweep/stop hunt tại swing cũ (E1), ICT/SMC order block-FVG (E1/G1), RSI/Bollinger fade cực trị (Z1), pin bar/engulfing pattern-matching (G5), wick_ratio continuation sau placebo (Z5), **swing bị phá kèm volume THẤP dùng làm tín hiệu hướng — CẢ 2 HƯỚNG đều Reject dứt điểm (G2: fade percentile 0/200 dưới placebo cùng domain — Nhóm Z6; continuation percentile 100/200 ban đầu nhưng sụp sau 3 kiểm tra sâu, edge dồn hết vào 44/4400 lệnh outlier — Nhóm Z7/Z7b). Đừng vô tình đọc "phá swing + volume thấp" bằng mắt ở Tầng 3a rồi coi là 1 gợi ý hướng — bản thân filter này KHÔNG mang thông tin hướng theo cả 2 chiều đã test**, Initial Balance hẹp = lò xo nén/Market Profile Value Area (G4), breakout+volume cao = tự động tiếp diễn (Nhóm H), momentum chasing dựa trên vài bar H1 liên tiếp (F3 — chỉ đúng phạm vi ngắn hạn này, không phải trend đa ngày, xem ranh giới mục 3a), DXY correlation cố định 1 chiều (B1), seasonality tháng 1/day-of-week (L-month/L-dow), COT contrarian (M), bracket order mù tại đúng 1 bar tin tức (Type C, dùng phản ứng thủ công thay thế).

**Tránh, có bằng chứng/lý do bên ngoài (chưa test riêng nhưng không cần test — mục 3d):** Elliott Wave (unfalsifiable by design), Harmonic pattern/Fibonacci retracement độc lập (nền tảng tỷ lệ đã bác bỏ), VWAP làm đường hỗ trợ/kháng cự bán lẻ (actor-mismatch — thiết kế cho benchmark thực thi tổ chức lớn), Grid/Martingale dưới bất kỳ hình thức "gỡ lệnh"/trung bình giá nào (phản bác toán học trực tiếp, đặc biệt nguy hiểm ở vốn $200).

**Tránh, đã test và Reject (mục 3e, cập nhật):** RSI quá mua/quá bán (70/30) và chạm dải Bollinger dùng làm lý do fade (Nhóm Z/Z1) — tệ hơn cả placebo ngẫu nhiên, XAUUSD H1 tiếp diễn mạnh hơn trung bình đúng lúc oscillator báo cực trị.

**Chưa test, có thể dùng THẬN TRỌNG với nhãn rõ ràng:** chart pattern hình học cổ điển (head-shoulders/triangle — ưu tiên thấp, hindsight bias cao). Đây là khoảng trống DUY NHẤT còn lại chưa được dự án tự kiểm chứng trong toàn bộ domain map đã khảo sát.

---

## 8. ĐÃ ĐÓNG 2026-07-11 — Phương pháp "sniper/scalping" SL siêu ngắn tại rejection micro (M1/M5), thêm 2026-07-08

**[Mduc quyết định trực tiếp 2026-07-11]: dừng toàn bộ hướng scalping (mục 8/8b/8c) — dự án quay lại DUY NHẤT swing-mode (mục 3a/3f/3g + cascade đầy đủ mục 5a).** Lý do tổng hợp: (1) `scalp_range_revert` (mục 8c) đã bị hạ cấp xuống "Nghi ngờ mạnh/gần Reject" sau kiểm chứng ngược 2026-07-10 (xem `scalping_range_revert_checklist.md`); (2) `sniper_micro` (mục này) chưa hề bị Reject bằng bằng chứng, nhưng cùng chung rủi ro cấu trúc "độ trễ phân tích" đã ghi nhận bên dưới, và mục 5a (AI giờ luôn phân tích đầy đủ trước khi đề xuất) làm giảm phần lớn lý do ban đầu cần 1 kênh tự động riêng cho tốc độ; (3) Mduc chọn đơn giản hoá hệ thống thay vì duy trì 3 sl_type song song khi 2/3 chưa có bằng chứng đủ mạnh. Hạ tầng (`mcp/sniper_watcher.py`, `sniper_zones.csv`, Task Scheduler `XAUUSD-SniperWatcher`, log liên quan) đã chuyển vào `archive/` — xem `system_architecture.md` mục 6 để biết chi tiết đã tắt/di chuyển gì. Nội dung mục 8/8b/8c dưới đây GIỮ NGUYÊN làm lịch sử tham khảo (không xoá), không còn là quy trình đang vận hành.

**Cập nhật 2026-07-09 — đã có bản rút gọn để TỰ THỰC THI không qua chat:** `scalping_mode_selfexec_checklist.md` (gốc dự án) — đúng phương án (a) đã đề cập ở mục rủi ro độ trễ bên dưới. Cowork chuẩn bị Phần A (hướng + vùng, không đổi nhanh), Mduc tự làm Phần B (thực thi tại chỗ theo checklist 6 bước, KHÔNG chờ xác nhận realtime), báo lại Phần C sau đó để ghi log. Đọc file đó khi cần THỰC THI; đọc mục 8 này khi cần hiểu ĐẦY ĐỦ cơ chế/rủi ro.

**Bối cảnh:** Constraint #2 (ATR-multiple SL suýt cháy tài khoản) là bài học của EA/backtest cụ thể — CHƯA có gì chứng minh 1 phong cách SL siêu ngắn dựa trên rejection micro (kiểu scalping/sniper phổ biến) thất bại khi làm thủ công có kỷ luật. Đây là hướng thứ 2 song song với cascade chính (3a-3g), KHÔNG thay thế nó — dùng chung Tầng 1-3a (thời gian/trigger/hướng D1-H4), chỉ khác cách xây ENTRY/SL.

**Ranh giới BẮT BUỘC — để không lặp lại đúng lỗi G5/wick_ratio đã Reject:**
G5 (pin bar/engulfing) và wick_ratio_down đã Reject dứt điểm KHI dùng hình dạng nến/wick để TỰ SUY RA HƯỚNG. Phương pháp này KHÁC về vai trò cấu trúc: nến rejection micro ở đây **KHÔNG BAO GIỜ được dùng để chọn hướng** — hướng LUÔN phải đến từ Tầng 3a (D1/H4 đồng thuận) đã xác định TRƯỚC, giống hệt vai trò E3 (trigger/timing, không phải hướng — bài học K1). Nếu thấy mình nghĩ "nến này trông giống đảo chiều nên chọn SHORT" MÀ CHƯA có Tầng 3a xác nhận từ trước — đây chính là G5/wick_ratio tái xuất hiện dưới tên khác, dừng lại ngay.

**Cơ chế cụ thể:**
1. Điều kiện tiên quyết: Tầng 3a đã cho hướng rõ (D1+H4 đồng thuận, tối thiểu nền Mức 1).
2. Chờ giá tiến vào 1 vùng kháng cự/hỗ trợ đối nghịch với hướng lệnh (swing bất kỳ khung đã xác định trước, mức tròn, đỉnh/đáy phiên) — với ý tưởng SHORT thì chờ giá hồi lên đúng vùng đó.
3. Quan sát M1/M5: khi có 1 nến (hoặc cụm 1-3 nến) test vượt/vào vùng đó rồi ĐÓNG lại xa khỏi vùng (rejection quan sát được trực tiếp, không suy diễn hình dạng) — đây là điểm entry, KHÔNG cần chờ đủ 2 bar để fractal-confirm như 3a/3f.
3b. **Xác nhận đa khung nhỏ BẮT BUỘC trước khi coi rejection là hợp lệ** (thêm 2026-07-08, sau case 10 — không phải luật mới, chỉ áp dụng ĐÚNG nguyên tắc đa khung của 3a ở quy mô nhỏ hơn): gộp cụm nến M1 vừa rejection thành 1 nến của khung LỚN HƠN 1 bậc (M1→M5, hoặc M5→M15). Nếu nến khung lớn hơn ĐÓNG GẦN ĐỈNH/ĐÁY (tức là KHÔNG tự nó thể hiện rejection) — coi tín hiệu M1 là NHIỄU nội bộ, KHÔNG phải rejection thật, bỏ qua. Case 10 (16:18 UTC) là ví dụ thật: M1 trông giống rejection (H4041.431→C4039.565) nhưng gộp thành M5 (16:15-16:20) cho O4039.267 H4041.431 **L4037.564 C4040.503** — đóng sát đỉnh, xác nhận đây chỉ là nhiễu M1, không phải rejection M5 thật. Quy tắc này trực tiếp giảm tỷ lệ "rejection giả" đã cảnh báo ở mục rủi ro bên dưới.
4. SL = ngay ngoài đỉnh/đáy của CHÍNH nến/cụm nến rejection đó (chỉ sau khi đã qua bước 3b).
5. TP tham khảo = mức cấu trúc gần nhất theo hướng lệnh — KHÔNG dùng R:R cố định (bài học Constraint #3, chưa test trên nền tín hiệu thật nhưng cũng chưa có gì chứng minh ngược lại).

**Size:** vì SL rất hẹp, nếu đo được ≤ $6 (trần Mức 3, `phase2_conviction_risk_sizing.md` mục 2) có thể tính theo ĐÚNG công thức Mức 1-3 chuẩn thay vì chỉ giới hạn ngân sách $40 — nhưng NÊN bắt đầu ở Mức 1/ngân sách $40 cho tới khi có forward-log riêng đủ số lệnh.

**Rủi ro phải chấp nhận, nói thẳng:**
- Tỷ lệ "rejection giả" (giá tưởng từ chối rồi vẫn phá tiếp) cao hơn hẳn so với chờ fractal-confirm — đánh đổi cố hữu của mọi scalping/sniper, không loại bỏ được, chỉ bù bằng size nhỏ + đủ số lệnh.
- Trong regime biến động CAO (như 2026-07-08), range nến M1/M5 tự nhiên đã lớn — "rejection" quan sát được có thể chỉ là nhiễu, không phải tín hiệu thật. Cần thận trọng gấp đôi trong regime này, không phải lúc lý tưởng để bắt đầu thử.
- **Rủi ro độ trễ phân tích (phát hiện thật 2026-07-08, case 13/14 `no_trade_log.csv`):** ở quy mô M1, thời gian Cowork đọc dữ liệu + tính toán + soạn Decision Memo (vài phút) có thể đủ để giá đã di chuyển qua/gần chạm SL đề xuất TRƯỚC KHI Mduc kịp đặt lệnh thật — lần thử nghiệm sống đầu tiên của phương pháp này (17:14-17:24 UTC) là ví dụ cụ thể: lúc Decision Memo soạn xong, giá đã tiến sát/có thể đã vượt SL đề xuất (4070.75) dù nến rejection gốc chỉ mới xảy ra ~10 phút trước. Đây là giới hạn CƠ CHẾ (con người+AI qua chat không đủ nhanh cho M1), không phải lỗi phân tích — nếu muốn dùng nghiêm túc phương pháp này, cần 1 trong 2: (a) Mduc tự đặt lệnh NGAY khi thấy rejection, không chờ Cowork xác nhận đầy đủ (chấp nhận rủi ro chưa qua bước 3b), hoặc (b) chấp nhận sniper_micro qua kênh chat chỉ khả thi khi giá đứng yên tương đối vài phút sau rejection (không phải lúc breakout/rejection đang biến động nhanh như case này).

**Log tách bạch:** `sl_type = sniper_micro` trong `trade_journal.csv`/`no_trade_log.csv` — giờ có 3 loại SL chạy song song (fractal chuẩn 3a/3f, exploratory_3b, sniper_micro), PHẢI so sánh forward outcome riêng biệt theo từng loại, không trộn khi đánh giá sau này.

**Tự động hoá + backtest sơ bộ (thêm 2026-07-09, sau khi build `mcp/sniper_watcher.py`):** đã mã hoá đúng bước 3/3b thành script nền (đọc `sniper_zones.csv` — nguồn zone máy đọc được, tách khỏi `watch_levels.csv`, xem `scalping_mode_selfexec_checklist.md`), tự tính SL/TP/lots, chỉ báo động (KHÔNG tự đặt lệnh). Đã chạy 1 backtest sơ bộ mô phỏng lệnh thật (SL ngay ngoài nến rejection, TP=1.5x SL, tối đa 60 phút) trên vùng swing M15 — script tái lập được: `analysis/test_sniper_rejection_backtest.py`. Kết quả: reject=True (n=846) winrate 65,7% vs reject=False (n=1010) winrate 63,7%, SL trung bình $3,52 vs $1,21.

Đọc kỹ giới hạn của backtest này trước khi tin: (1) test trên vùng M15, còn `sniper_zones.csv` sống dùng vùng H4 — cùng logic, khác domain tần suất, CHƯA kiểm chứng riêng ở H4; (2) chỉ test M1-rejection-alone, CHƯA cô lập đóng góp riêng của bước lọc M5 (3b) — composite M1+M5 đang chạy live vẫn CHƯA có bằng chứng riêng; (3) CHƯA trừ spread/slippage thật; (4) CHƯA enforce MIN_AGE_BARS=20. Đúng tinh thần mục 9 dưới đây: backtest này chỉ là sanity-check cho quy tắc cơ học, KHÔNG thay thế forward-log — kiểm chứng thật vẫn phải chờ đủ N=20-50 tín hiệu sống qua `trade_journal.csv` (`sl_type=sniper_micro`), risk giữ nguyên Mức 1/ngân sách $40 cho tới khi có đủ log đó.

---

## 8b. ĐÃ ĐÓNG 2026-07-11 (cùng quyết định mục 8) — Scalping 2 chiều M1/M5 — người+AI đọc trực tiếp, KHÔNG khoá theo Tầng 3a (thêm 2026-07-09)

Khác mục 8 (sniper_micro, luôn khoá 1 chiều theo Tầng 3a D1/H4): đây là hướng mở rộng sang LONG/SHORT độc lập, ra đời sau khi đối chiếu Nhóm Z5/Z5b/Z6/Z7/Z7b (`hypotheses_to_test.md` dòng 1004-1057) — dự án đã test đúng dạng "tín hiệu hướng cơ học 2 chiều cân bằng" 2 lần (fade và continuation) và Reject dứt điểm cả 2 sau placebo-cùng-domain + kiểm outlier/split-half. Vì vậy hướng ở đây KHÔNG được phép đến từ công thức cơ học (RSI/EMA cross/oscillator tự quyết) — chỉ được phép đến từ người+AI đọc trực tiếp cấu trúc M5 (mini-cascade M5→M1, cùng bản chất Tầng 3a chỉ thu nhỏ khung), có tham khảo nghiên cứu ngoài về scalping phổ biến (đã lọc bỏ phần trùng ICT/SMC đã Reject).

Đọc `scalping_bidirectional_m1m5_research.md` (nghiên cứu + đối chiếu bằng chứng) và `scalping_bidirectional_m1m5_checklist.md` (khung thực thi) trước khi dùng. `sl_type = scalp_bidir` trong log, tách bạch hoàn toàn khỏi `sniper_micro` khi đánh giá forward-log. KHÔNG có bản tự động hoá — hướng cần phán đoán sống, không đóng băng được vào file zone.

## 8c. ĐÃ ĐÓNG 2026-07-11 (cùng quyết định mục 8, vốn đã hạ cấp "Nghi ngờ mạnh/gần Reject" từ 2026-07-10) — Range-revert scalp (sl_type=scalp_range_revert, thêm 2026-07-09)

Cụ thể hoá 1 nhánh "market condition → mode" của mục 8b: khi M5/M15 tạo 1 range rõ ($3-15) CHƯA bị phá, fade tại biên (long đáy/short đỉnh) khi có rejection. Khác `sniper_micro`/`scalp_bidir`: vùng không cố định trước (đọc động theo rolling window), nhưng đã có bộ tham số cụ thể qua backtest — không còn thuần phán đoán.

**Bằng chứng (`analysis/test_range_revert_scalp_backtest.py`):** n=1.995 (reject=True), avg_R=+0,0776. Qua đủ 4 lớp kiểm học từ bài học Z7: outlier-check KHÔNG lật dấu (+0,0776→+0,0389), split-half CẢ 2 nửa dương (+0,0297/+0,1255), permutation p=0,0000. Đây là kết quả bền nhất từng đo trong dự án gần đây — nhưng dữ liệu chỉ ~103 ngày, CHƯA đủ dài để loại khả năng may mắn theo mùa/quý, vẫn [Exploratory] không phải [Confirmed].

**Sửa lỗi quan trọng 2026-07-09 (phát hiện khi build watcher tự động):** công thức `range_held` gốc là 1 tautology toán học (đã verify bằng dữ liệu trending giả lập vẫn cho `held=True`) — không lọc được gì thật, kể cả với dữ liệu trend mạnh không phải range. Đã sửa: tách window thành 2 nửa độc lập (nửa cũ thiết lập biên, nửa mới phải nằm trong biên đó). Edge SỐNG SÓT sau khi sửa, thậm chí mạnh hơn (+0,0666→+0,0776) — nhưng phát hiện thêm rủi ro mới: kết quả NHẠY với kích thước cửa sổ (window dài hơn 90 phút thay vì 45 phút làm edge biến mất, avg_R=+0,0053 không ý nghĩa). Thêm 1 lớp cảnh báo do-tìm-tham-số bên cạnh TP_FRAC đã biết trước đó — chưa re-run placebo domain-vật-chất với công thức mới.

Đọc `scalping_range_revert_checklist.md` trước khi dùng — TP=25% vào range (đã test, không tự đổi thành mid-range), Mức ≤1/ngân sách $40 cho tới N=20-50 tín hiệu forward-log.

**Đối chứng đã test cùng lúc — failed-break scalp (KHÔNG đủ bằng chứng, KHÔNG dùng):** `analysis/test_failed_break_scalp_backtest.py` — mode gần G2 nhất (đã Reject percentile 0/200), test cho n=221, avg_R=+0,0111, t~0,27, permutation p=0,21 (không ý nghĩa), outlier-check LẬT DẤU chỉ với 2 lệnh (→-0,0011) — không tin được, không đưa vào live. Phát hiện phụ có giá trị: so sánh reclaim thô M1 (avg_R=-0,1599, đúng "wick folklore" đã cảnh báo) vs reclaim+M5-confirm (avg_R=+0,0111) xác nhận định lượng giá trị bộ lọc M5 (rule 3b) — gợi ý nên thêm M5-confirm vào range-revert dù chưa test riêng (cải thiện khả dĩ, không bắt buộc).

---

## 9. Giới hạn trung thực

Đây là khung PHÁN ĐOÁN CÓ KỶ LUẬT (dùng đúng những gì dự án đã kiểm chứng để tránh sai lầm đã biết + đọc cấu trúc kỹ thuật tiêu chuẩn), KHÔNG phải 1 công thức đã chứng minh thắng bằng thống kê — vì dự án đã xác nhận dứt điểm không còn tín hiệu hướng nào sống sót kiểm định thống kê ở mức edge cơ học (Z5/Z5b/Z6). Giá trị thật nằm ở việc tổng hợp nhanh, tránh đúng bẫy đã biết, và đọc cấu trúc đa khung nhất quán — không phải ở 1 con số xác suất giả khoa học. Kiểm chứng DUY NHẤT phù hợp cho phương pháp này là nhật ký forward-log (Giai đoạn 4), không phải backtest.
