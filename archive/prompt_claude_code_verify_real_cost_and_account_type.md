# Prompt cho Claude Code — Xác minh chi phí giao dịch thật + đánh giá đổi account type

**Bối cảnh:** Toàn bộ kết luận "chưa tìm được chiến lược khả thi" của dự án (G2, Nhóm S/wick_ratio, và mọi test PnL trước đó) đều dùng 1 hằng số chi phí cố định `LIVE_SPREAD_DOLLAR = 0.24` (nguồn: `spread_verification_report.md`, đo 2026-07-03). Cowork vừa rà soát lại và phát hiện con số này có 3 giới hạn chưa từng được giải quyết:

1. Đo trên tài khoản **DEMO** (login 433831910, Exness-MT5Trial7, đòn bẩy 1:2000) — KHÔNG phải tài khoản $200 thật (1:1000).
2. Đã có dữ liệu tick 1 ngày cho thấy spread gần như CỐ ĐỊNH ~240 điểm ở mọi phiên (Á/London/overlap/NY), chỉ có vài đột biến hiếm tới 700 điểm ở overlap — tức giả thuyết "chọn phiên để giảm chi phí" nhiều khả năng KHÔNG có nhiều dư địa trên account type Standard (dữ liệu hiện có đã gợi ý điều này, cần THÊM ngày để chắc chắn không phải trùng hợp 1 ngày).
3. **Chưa từng đánh giá account type khác (Raw Spread/Zero)** — đây là hướng hoàn toàn chưa thử, có tiềm năng cao vì 2 tín hiệu gần nhất (G2 R gộp ~0 tới +0,03R, wick_ratio_down R gộp +0,015R, p=0,0215) đang bị đúng con số $0,24 này đẩy từ dương gộp sang âm ròng — chỉ cần giảm chi phí/lệnh 1 lượng vừa phải cũng có thể lật lại kết luận mà KHÔNG cần tìm tín hiệu mới nào.

**Việc cần làm (theo đúng kỷ luật bằng chứng của dự án — verify từ dữ liệu thật, không suy đoán, gán nhãn epistemic rõ ràng Observed/Supported/Inferred):**

## 1. Xác nhận lại spread Standard trên tài khoản REAL (ưu tiên cao nhất)

Nếu có quyền truy cập tài khoản $200 thật (hoặc demo cùng server/account type real dùng): đo spread live (spot-check nhiều lần, cách nhau vài giây, ở ít nhất 2-3 thời điểm trong ngày khác session) + xác nhận account type (Standard/Raw Spread/Zero) qua `symbol_info` hoặc account info, KHÔNG suy đoán từ demo cũ. Nếu chưa có quyền truy cập real, ghi rõ đây vẫn là giới hạn Inferred, không tự nâng cấp thành Observed.

## 2. Đo/nghiên cứu chi phí round-turn của Raw Spread (hoặc Zero) account, XAUUSDm, ở 0,01 lot

- Nếu có thể mở/kết nối 1 tài khoản demo Raw Spread hoặc Zero (Exness cho phép tạo demo bất kỳ account type nào miễn phí) — đo spread live thật (tương tự cách đã làm với Standard ở `spread_verification_report.md` mục 3) trong vài phút ở 2-3 thời điểm.
- Tra commission chính thức của Exness cho Raw Spread/Zero XAUUSD (thường tính theo $/lot round-turn, cần xác nhận số chính xác hiện tại từ trang chính thức Exness, không dùng số cũ có thể đã đổi).
- Tính tổng chi phí round-turn ở 0,01 lot = (spread đo được quy đổi ra $) + (commission $/lot round-turn × 0,01). So sánh trực tiếp với $0,24 hiện tại của Standard.

## 3. Nếu tổng chi phí Raw Spread/Zero thấp hơn rõ rệt — tính lại R ròng cho 2 test gần nhất

Dùng lại đúng cấu trúc code đã có (`analysis/test_group_q1_g2_narrow_sl.py` cho G2, `analysis/test_group_s1_wick_gulf_evaluation.py` cho wick_ratio_down/Nhóm S) — chỉ đổi `LIVE_SPREAD_DOLLAR` sang con số chi phí mới, chạy lại phần R ròng (permutation test giữ nguyên), báo cáo cả 2 con số (Standard cũ vs account type mới) song song, không chỉ báo cáo cái "đẹp hơn".

## 4. Xác nhận chi phí có scale tuyến tính theo lot size không

Kiểm tra nhanh (đọc contract spec hoặc demo test 0,01 vs 0,02 lot) xem $0,24 (hoặc con số Raw Spread mới) có đúng là scale tuyến tính theo lot không — hiện dự án CHƯA từng xác nhận điều này dù toàn bộ backtest quy ước cố định 0,01 lot.

**Không cần làm:** không cần re-test lại toàn bộ 14 nhóm domain hay optimize thêm tham số — chỉ cần con số chi phí đúng, áp lại cho 2 test đã có (G2, Nhóm S). Ghi kết quả vào 1 file report mới (ví dụ `real_cost_and_account_type_report.md`), giữ trạng thái Proposed, để Cowork verify độc lập trước khi Confirm.
