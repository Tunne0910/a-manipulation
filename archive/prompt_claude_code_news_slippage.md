# Prompt cho Claude Code — Xác minh slippage/execution THẬT quanh giờ tin tức (NFP/CPI/FOMC)

## Bối cảnh

Cowork vừa tìm được 1 domain hoàn toàn mới (khác price-action/swing đã Rejected trước đó): biến động giá vàng mở rộng RẤT MẠNH ngay sau giờ công bố NFP/CPI/FOMC (đã confirm thống kê, p<1e-100 trên H1). Từ đó thiết kế thử 1 chiến lược "straddle breakout" — đặt lệnh chờ mua/bán 2 phía quanh range trước giờ tin, bên nào bị phá trước thì vào lệnh theo hướng đó. Backtest cho kết quả rất mạnh (PnL ròng dương, p<0.0001, sống sót slippage giả định tới ~$8-10) — NHƯNG backtest giả định **fill hoàn hảo tại đúng mức giá lệnh chờ, không có slippage** — đây là giả định không thực tế, đặc biệt nguy hiểm vì đúng lúc thanh khoản xấu nhất (ngay khi tin ra).

Đây chính là lý do EA GoldFadeBreakout gốc (Phase 6-7) từng chủ động tránh trade quanh giờ tin (news blackout filter) — giờ Cowork muốn thử hướng ngược lại (khai thác thay vì né), nên cần biết rõ mức độ rủi ro slippage thật trước khi tin kết quả backtest.

## Việc cần làm

1. **Xác nhận execution mode của symbol XAUUSDm (Standard, Exness)** — market execution hay instant execution? Có cho phép đặt buy-stop/sell-stop pending order không, hay chỉ market order?

2. **Đo slippage thật quanh 1-2 sự kiện tin tức GẦN NHẤT có thể** (ví dụ NFP gần nhất — theo lịch BLS chính thức, NFP tháng 6/2026 công bố 2026-07-02 08:30 ET; hoặc FOMC/CPI gần nhất phù hợp thời gian bạn chạy việc này):
   - Nếu tài khoản demo/real đang mở lúc sự kiện xảy ra: thử đặt 1 pending order nhỏ (buy-stop hoặc sell-stop, khối lượng tối thiểu, KHÔNG phải lệnh thật với vốn thật — chỉ để đo, hoặc dùng demo) ngay trước giờ tin, xem giá fill thực tế lệch bao nhiêu so với mức đặt.
   - Nếu không kịp làm real-time: dùng tick data đã có (`data/xauusd_ticks_sample_2026-07-02.csv` nếu trùng ngày có tin, hoặc kéo thêm tick data quanh 1-2 mốc NFP/CPI/FOMC gần đây) — đo trực tiếp: (a) spread có giãn đột biến ngay trước/trong/sau giờ công bố không (so với spread bình thường ~240 điểm đã biết), (b) có "gap" giá (nhảy cóc, thiếu tick liên tục) ngay tại giờ công bố không — đây là dấu hiệu trực tiếp của slippage tiềm tàng cho lệnh chờ.

3. **Nếu có thể, kiểm tra chính sách broker về lệnh chờ quanh tin tức** — 1 số broker tự động hủy/requote pending order quanh high-impact news, hoặc mở rộng spread yêu cầu margin cao hơn. Đọc điều khoản Exness nếu có công khai, hoặc quan sát trực tiếp qua terminal.

## Định dạng trả về

Báo cáo trung thực: slippage đo được là bao nhiêu $ (nếu đo được), spread có giãn đột biến quanh giờ tin không (giãn bao nhiêu so với ~$0.24 bình thường), có gap giá không, và pending order có hoạt động bình thường quanh giờ tin hay bị hạn chế. Nếu KHÔNG đo được trực tiếp (chưa tới giờ tin tiếp theo lúc bạn làm việc này), nói rõ ngay và đề xuất phương án thay thế (ví dụ để lại 1 lệnh demo chờ sẵn đến giờ NFP/CPI/FOMC tiếp theo rồi báo cáo sau).

---

## Việc riêng (hạ tầng, không liên quan chart/trading) — đừng để MT5 tự hiện cửa sổ lên nữa

Mduc để sẵn 1 terminal MT5 mở, đăng nhập sẵn, rồi minimize (ẩn) xuống taskbar theo cách thủ công. Vấn đề: mỗi lần bạn (Claude Code) chạy script liên quan MT5, cửa sổ đó lại tự hiện/pop lên (focus/restore), gây khó chịu. Từ giờ áp dụng các quy tắc sau cho MỌI script đụng tới MT5:

1. **Luôn kiểm tra đã có `terminal64.exe` đang chạy trước khi làm gì** (ví dụ `tasklist | findstr terminal64` hoặc tương đương trong Python `psutil`). Nếu đã có sẵn, KHÔNG launch thêm instance mới — chỉ gọi `mt5.initialize()` (không truyền `path` khác, hoặc truyền đúng path của terminal đang chạy) để nó tự gắn (attach) vào instance đang mở, không mở cửa sổ mới.

2. **`mt5.initialize()` / `mt5.shutdown()` bản thân KHÔNG được restore/focus cửa sổ** — nếu thấy cửa sổ tự hiện lên sau khi gọi các hàm này, khả năng cao là do KHÔNG có terminal nào chạy sẵn (path không khớp, hoặc terminal đã bị đóng trước đó) nên `mt5.initialize()` tự launch bản mới (mặc định sẽ hiện cửa sổ, có focus). Kiểm tra kỹ điều kiện này trước khi gọi.

3. **TUYỆT ĐỐI không tự đóng/kill terminal64.exe MÀ MDUC ĐANG DÙNG** (không `taskkill`, không code nào tắt tiến trình) — `mt5.shutdown()` chỉ ngắt kết nối Python-terminal (IPC), không đóng terminal, đây là hành vi đúng cần giữ. Để terminal của Mduc luôn sống, Mduc tự quản lý việc mở/ẩn.
   - **Ngoại lệ (làm rõ 2026-07-04, sau vụ PID 1724):** nếu CHÍNH Claude Code tự spawn 1 instance terminal64.exe riêng (ví dụ để warm-up test/Strategy Tester `/config`) và instance đó KHÔNG phải cái Mduc đang dùng (Mduc xác nhận chưa từng đụng tới) — được phép tự đóng bằng `Stop-Process` bình thường (không force `taskkill /F`) khi nó bị kẹt/no-op và cần retry. Nếu không chắc PID nào là của Mduc, hỏi trước khi đóng — không tự đoán.

4. **Nếu bắt buộc phải launch terminal mới** (ví dụ lần đầu chưa có terminal nào chạy, hoặc cần 1 instance riêng cho Strategy Tester `/config`): dùng `start /min "" terminal64.exe ...` (hoặc tương đương trong Python: `subprocess.Popen([...], creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=...)` với `startupinfo.wShowWindow = win32con.SW_SHOWMINNOACTIVATE`) để nó mở SẴN Ở TRẠNG THÁI MINIMIZED, không cướp focus màn hình đang dùng.

5. Nếu code hiện tại có bất kỳ chỗ nào gọi API kiểu `ShowWindow`/`SetForegroundWindow`/`BringWindowToTop` nhắm vào cửa sổ MT5 (ví dụ để chụp screenshot Strategy Tester) — kiểm tra lại xem có cần thiết không, và nếu cần, đảm bảo minimize lại cửa sổ ngay sau khi xong việc, khôi phục trạng thái ẩn ban đầu.

Không cần báo cáo riêng cho phần này — chỉ cần áp dụng vào các script/thói quen làm việc từ giờ.
