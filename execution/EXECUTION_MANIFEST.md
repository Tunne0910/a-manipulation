# EXECUTION MANIFEST — POLICY source-of-truth cho order-capability (Phase 0.1, 2026-07-16)

**Rule cốt lõi (roadmap D8):** một script chỉ được gửi lệnh (order_send MT5 / signed-POST sàn)
NẾU nó **có tên trong bảng dưới đây** VÀ **gọi `execution_gate.assert_armed()` trước mọi
code-path gửi lệnh**. Nhận diện order-capability bằng **MANIFEST này**, KHÔNG bằng tên file,
KHÔNG bằng folder, KHÔNG bằng grep substring (đã có false-positive: comment "khong order_send"
trong `mcp/*.py`). Script gửi lệnh nằm ngoài manifest = vi phạm policy, phải move vào
`execution/` + đăng ký ở đây trước khi chạy.

## Scripts order-capable (toàn bộ, sau classify 2026-07-16 — 139 file .py ngoài archive/)

| Script | Capability | Cơ chế gửi lệnh | Guard nội tại | Arming yêu cầu |
|---|---|---|---|---|
| `execution/cpi_20260714_place_orders.py` | **yes — DEMO-only** | `mt5.order_send` ×2 (TRADE_ACTION_PENDING buy-stop/sell-stop, dòng ~137-138) | Demo-guard cứng: login==433831910 + server chứa "Exness" + trade_mode==DEMO, sai → sys.exit KHÔNG đặt lệnh (dòng ~65-76). GIỮ NGUYÊN — không sửa | `ARMED` hợp lệ (per-ngày) + không có `KILL` |
| `execution/cpi_20260714_check_results.py` | **yes — demo theo ngữ cảnh, KHÔNG có guard nội tại** | `mt5.order_send` (TRADE_ACTION_DEAL đóng vị thế, dòng ~78; TRADE_ACTION_REMOVE hủy pending, dòng ~85) | **KHÔNG có demo-guard** (phát hiện khi classify — trước đây chỉ dựa vào ngữ cảnh "chỉ chạy sau place_orders"). Gate arming là lớp chặn bắt buộc duy nhất | `ARMED` hợp lệ (per-ngày) + không có `KILL` |

Mọi script khác trong `analysis/` và `mcp/` (137 file): **no** — read-only với MT5
(copy_rates/positions_get/history_*) hoặc GET public quote endpoint BingX/Binance, không có
code-path gửi lệnh reachable. `mcp/alert_watcher.py` có `requests.post` nhưng chỉ tới ntfy.sh
(notification). Live trading hiện tại = THỦ CÔNG trên BingX mobile, ngoài phạm vi code.

## Cơ chế arming (fail-safe, mặc định OFF) — implement ở `execution/execution_gate.py`

- **`execution/ARMED`** (không tồn tại mặc định): dòng 1 = ngày UTC hôm nay `YYYY-MM-DD`,
  dòng 2+ = intent. Vắng file / rỗng / ngày ≠ hôm nay (stale) → script **refuse + log + exit 2**,
  không chạm MT5. Arming là per-ngày, chống "bật một lần quên luôn".
- **`execution/KILL`** (kill-switch): tồn tại → refuse mọi send bất kể ARMED. Xóa file để gỡ.
- Mọi refuse/pass append vào `execution/execution_gate.log` (gitignored, audit trail runtime).
- Gate là **lớp thêm** (defense-in-depth) — demo-guard cũ trong từng script GIỮ NGUYÊN.
- **CHƯA** gồm pre-trade risk controls (max-size / max-position / price-tolerance / data-sanity —
  4 control FIA, roadmap D7): đó là Phase 4, không phải phase này.

## Checklist thêm script order-capable mới (bắt buộc đủ 4)

1. Đặt file trong `execution/` (không phải `analysis/`/`mcp/`).
2. Gọi `assert_armed("<tên file>")` ở đầu `main()`, TRƯỚC init kết nối sàn/MT5.
3. Thêm dòng vào bảng trên (capability + cơ chế + guard + arming).
4. Giữ/thêm guard nội tại riêng (demo-check, account-check) — gate không thay thế guard.

## Ghi chú vận hành

- 2 script CPI ở trên là script đo-slippage một-lần (sự kiện CPI 2026-07-14 đã qua); Task
  Scheduler job cũ `XAUUSD-CPI-PlaceOrders`/`XAUUSD-CPI-CheckResults`/`-Final` nếu còn thì đang
  trỏ đường dẫn `analysis/` cũ → sẽ fail-safe (file không còn ở đó), và dù trỏ đúng cũng bị gate
  chặn vì không có `ARMED`. Không cần sửa gấp; dọn job khi đụng tới Task Scheduler lần sau.
- Cả 2 file dùng `Path(__file__).parent.parent` trỏ về project root — move `analysis/` →
  `execution/` (cùng độ sâu) không đổi path `data/`/report.
