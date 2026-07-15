Đọc file `phase1_pretrade_decision_framework.md` trong project (D:\A manipulation) trước — đó là đặc tả đầy đủ, đã có công thức chính xác cho từng chỉ số. Việc của bạn ở đây CHỈ là code hóa đúng mục 3 và mục 5 của đặc tả đó thành 1 script chạy được, không tự thêm/đổi logic.

**Yêu cầu:** Viết file `D:/A manipulation/mcp/context_snapshot.py` — script Python độc lập (không qua MCP, chạy trực tiếp `python context_snapshot.py` mỗi khi tôi muốn xem bối cảnh trước khi cân nhắc 1 lệnh), dùng đúng package `MetaTrader5` chính thức đã cài sẵn (cùng dependency với `mt5_readonly_server.py` — xem file đó để biết cách khởi tạo kết nối `mt5.initialize()`).

**Script phải:**

1. Kết nối MT5 (terminal đang mở, đã đăng nhập demo Exness-MT5Trial7 — dùng đúng cách `_ensure_initialized()` trong `mt5_readonly_server.py`).
2. Lấy 250 bar H1 gần nhất của XAUUSDm (hoặc symbol đúng tên trên broker — kiểm tra qua `mt5.symbols_get()` nếu "XAUUSDm" không khớp).
3. Tính đúng 4 chỉ số theo công thức mục 3 của `phase1_pretrade_decision_framework.md`:
   - **3.1 Session context:** giờ GMT hiện tại (dùng `datetime.now(timezone.utc)`, KHÔNG dùng giờ máy local) → overlap (12-16h) / Á (0-7h) / trung tính.
   - **3.2 Volatility regime:** ATR(14) tại bar gần nhất / median ATR(14) rolling 200 bar TRƯỚC bar hiện tại (không tính bar hiện tại vào median — tránh look-ahead). Ngưỡng CỐ ĐỊNH lấy nguyên từ Nhóm X1: thấp <0.878, trung bình 0.878-1.121, cao >=1.121 (không tính lại percentile từ dữ liệu mới — dùng đúng 2 số này).
   - **3.3 Volume spike:** mean/std tick_volume của toàn bộ 250 bar lấy được (hoặc nhiều hơn nếu lấy dễ, tối thiểu 250) → spike = tick_volume > mean + 2*std → kiểm tra bar hiện tại và 2 bar trước đó (lag 0,1,2 — tổng 3 bar gần nhất).
   - **3.4 Mức tròn:** lấy bid/ask hiện tại qua `get_symbol_info`-tương-đương (`mt5.symbol_info_tick`) → khoảng cách tới bội số $10 và $50 gần nhất → chỉ báo nếu ≤$1 (mức $10) hoặc ≤$5 (mức $50).
4. In ra CHÍNH XÁC theo định dạng "Decision Memo" ở mục 5 của đặc tả (snapshot bối cảnh, không có phần "tự-kiểm lý do" vì đó là tôi tự đối chiếu bằng mắt với bảng mục 4 — script không cần hỏi input).
5. KHÔNG được thêm bất kỳ đề xuất BUY/SELL/entry/SL/TP nào — chỉ in bối cảnh thô đúng 4 chỉ số, để nguyên phần "Không đưa ra khuyến nghị BUY/SELL" y hệt đặc tả.
6. Test bằng cách chạy thử 1 lần thật, dán output vào báo cáo gửi lại tôi (Cowork) để tôi đối chiếu logic với ví dụ tính tay ở mục 6 của đặc tả trước khi tin số ra đúng.

**Ràng buộc an toàn (giữ nguyên như file mt5_readonly_server.py):** script này KHÔNG được gọi bất kỳ hàm order_send/order_check/đặt hoặc sửa lệnh nào — chỉ đọc dữ liệu.

Sau khi xong, báo lại: (a) output thật 1 lần chạy, (b) có gặp vấn đề gì về tên symbol/kết nối không, (c) có điểm nào trong đặc tả không rõ ràng để code hóa không.
