# Prompt cho Claude Code — Vá lỗ hổng nhỏ: thêm scheduled task dọn dẹp cuối cho bài test CPI 07-14

## Bối cảnh

Đã review `cpi_20260714_place_orders.py`/`cpi_20260714_check_results.py` — an toàn tốt (kiểm tra demo account đúng vị trí, chọn `type_filling` động). Phát hiện 1 gap: `check_results.py` chỉ chờ tối đa 8 phút/lần gọi, và nếu chưa lệnh nào khớp thì thoát ra KHÔNG hủy lệnh chờ (chỉ hủy khi có cờ `--final`). Hiện chỉ có đúng 1 scheduled task gọi script này (19:45 VN, 1 lần) — nếu CPI phản ứng chậm hơn 8 phút, lệnh chờ có thể treo không ai dọn.

## Việc cần làm

Thêm 1 scheduled task thứ 3: gọi `cpi_20260714_check_results.py --final` lúc **~20:15 giờ VN (13:15 UTC, tức ~45 phút sau giờ công bố)** — đủ trễ để hầu như chắc chắn đã có kết quả (khớp hoặc không), dùng cờ `--final` để đảm bảo hủy sạch mọi lệnh chờ còn sót và đóng vị thế nếu có, bất kể 2 task trước đã chạy thành công hay chưa.

Xác nhận lại qua `list_scheduled_tasks` sau khi thêm, báo lại đủ 3 task đang có.

## Ràng buộc

Không đổi logic 2 script đã có, chỉ thêm task lịch thứ 3.
