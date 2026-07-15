# Prompt Claude Code — Redesign dashboard `build_dashboard_html()` (shell layout + 3 khối mới + fix)

## Mục tiêu
Thay TOÀN BỘ template + CSS trong `build_dashboard_html()` (file `mcp/live_state_writer.py`) bằng thiết kế MỚI đã chốt, sửa 3 vấn đề Mduc nêu (nhận-định-cũ trưng như hiện tại, chữ không dấu, khó đọc) + thêm 3 khối (đồng hồ phiên, sự kiện tin, CAL calibration).

## CHUẨN THIẾT KẾ = đọc file này (đừng đoán)
`docs/dashboard_prototype_v4.html` — đây là **thiết kế đích chính xác** (bố cục shell: sidebar + topbar + KPI grid + split cấu-trúc/watch + nhận-định + grid-3 hiệu-năng; token crypto light+dark; green/red đã validate CVD/contrast; accent vàng; ▲/▼; Δ giá + flash; đồng hồ phiên; sự kiện tin; CAL). **Port HTML structure + CSS gần như VERBATIM** vào `build_dashboard_html()`, chỉ thay các giá trị SAMPLE (hardcode trong prototype) bằng DỮ LIỆU THẬT. Giữ self-contained (inline CSS, font `-apple-system` = font hệ thống, KHÔNG asset/CDN/font ngoài), `<meta refresh=60>`, nút ◐ toggle theme inline (không localStorage — chạy file://).

## Wiring dữ liệu (SAMPLE trong prototype → data thật)
Tham số `build_dashboard_html(*, snapshot, swings, watch_state, watch_levels_rows, decision_memos, trade_journal_rows, no_trade_rows, errors_tail, asset_registry, prev_bid=None)` — **thêm `prev_bid`** (xem dưới).

- **KPI Giá + Δ:** `bid` từ snapshot. **Δ = bid − prev_bid**; `%Δ = Δ/prev_bid*100`; class `flash-up`/`flash-dn` + mũi tên ▲/▼ theo dấu. `prev_bid` = **đọc `context_snapshot_state.json` CŨ (bid) TRƯỚC khi ghi đè cycle này** (trong `main()`, trước khi overwrite) rồi truyền vào. First-run/không có file cũ → KHÔNG hiện Δ/flash (không crash).
- **KPI Bối cảnh phiên:** session + biến động + volume_spike từ snapshot (như `_render_context_section` đang lấy).
- **KPI thứ 3:** BỎ ô "Vùng playbook" của prototype (cần nạp mức, chưa làm) → thay bằng **"Mức tròn gần nhất"** (đã có trong snapshot). Giữ grid-4.
- **KPI Hệ thống:** "N/3 OK" + mốc tươi, từ `_freshness_components`.
- **⑥ Đồng hồ phiên (TÍNH từ now UTC, không cần data mới):** 3 phiên theo cửa sổ UTC (xấp xỉ, KHÔNG chỉnh DST — chấp nhận, ghi chú "xấp xỉ"): Á/Tokyo 00:00–08:00Z, London 07:00–16:00Z, New York 12:00–21:00Z. Đánh dấu phiên đang mở (now trong cửa sổ) = `.seg.active`; tính **đếm ngược tới phiên KẾ mở** ("mở sau ~Xh"). Hiển thị giờ VN = UTC+7.
- **② Sự kiện tin:** đọc `mcp/upcoming_events.json` (schema: list `{event, datetime_utc (ISO Z), impact, note}`). Lọc event có `datetime_utc > now`, lấy GẦN NHẤT, tính đếm ngược "còn Xh Ym", hiện event + giờ VN + impact + note. Rỗng/không file/toàn quá khứ → empty-state gọn ("Không có tin sắp tới"), KHÔNG crash.
- **Cấu trúc:** từ `swings` — render **TẤT CẢ khung có trong swings** (thật là 7: D1/H4/H1/M30/M15/M5/M1), mỗi khung 1 `.tf-row`, mỗi điểm 1 `.pt.up`(▲ đỉnh)/`.pt.dn`(▼ đáy), **điểm mới nhất mỗi khung = `.pt.last`** (viền vàng). Giữ đúng dữ liệu `_render_structure_section` đang dùng, chỉ đổi markup.
- **Mức watch:** từ `watch_levels_rows` (như `_render_watch_levels_section`), markup mới `.wl`.
- **③ Nhận định (memo):** từ `decision_memos` (như `_render_memo_section`) NHƯNG:
  - **Badge tuổi:** tính `now − timestamp_utc` → "cách đây X giờ/phút". Nếu > 2 giờ → badge đỏ `.age-old` "CŨ" + hiện `.callout` cảnh báo (như prototype). Nếu ≤ 2 giờ → badge xanh "tươi", ẩn callout.
  - **Vị trí:** đặt memo XUỐNG DƯỚI các khối tươi (đúng thứ tự prototype), eyebrow cam "THỦ CÔNG (không tự cập nhật)".
  - **Có dấu:** nội dung memo render qua `html.escape` NGUYÊN VĂN (UTF-8) — KHÔNG ASCII-fold/normalize. (Nội dung có dấu hay không là do khâu GHI memo; Cowork sẽ ghi có dấu — writer chỉ hiển thị trung thực.)
- **Nhật ký:** từ `trade_journal_rows`+`no_trade_rows` (như `_render_activity_section`), markup mới `.act-*`.
- **③ CAL calibration (MỚI — derivable từ `decision_memos`):** ĐỌC `mcp/decision_memos_log.json` + spec memo-contract (`docs/method/market_analysis_method.md` mục 5a/6) để lấy ĐÚNG tên field (`asset/stated_probability/vol_tercile/management_plan/resolution/timestamp_utc` + field mô tả nếu có). Lọc memo có `resolution ∈ {win,loss,void}`; hiện N gần nhất (3–5) dạng `.cal-item` (stated_probability + nhãn ngắn + badge `.res.win/.loss/.void`); đếm W/L/V; note honest "n nhỏ → chưa kết luận calibration" + caveat anti-double-count (memo thực-thi-lại không tính mẫu độc lập — nếu log có cờ đánh dấu thì dùng, không thì ghi chú chung). Render defensive: field thiếu → "—".
- **Hạ tầng:** từ `_freshness_components` + `errors_tail` (như `_render_infra_section`), markup bảng mới `.infra` (OK/TRỄ = `.st.ok/.late`).
- **Registry đa-asset:** giữ như cũ nếu có (prototype v4 tạm bỏ — có thể để dạng `<details>` cuối, KHÔNG bắt buộc).

## INVARIANT — giữ nguyên, KHÔNG phá
1. `build_dashboard_html()` bọc try/except RIÊNG cuối `main()` — lỗi dashboard KHÔNG được chặn 2 write JSON chính (isolation hiện có). Giữ.
2. Ghi `system_status.html` **atomic** (`_atomic_write_text` `.tmp`+`os.replace`). Giữ.
3. **No-console guard** (risk #9, `sys.stdout is not None`) — chạy đúng dưới `pythonw.exe`. Giữ.
4. Self-contained: inline CSS, KHÔNG font/asset/CDN ngoài (font `-apple-system` là system). Ghi UTF-8.
5. KHÔNG thêm ô "hướng/trend tự động" (VD "Xu hướng: GIẢM") — vi phạm nguyên tắc gốc *hướng do người đọc Tầng-3, không phải công thức*. Chỉ trưng cấu trúc thô.
6. KHÔNG đụng logic 2 JSON writer / gọi MT5 / script khác. Chỉ sửa `build_dashboard_html` + helper của nó + đọc `prev_bid` + đọc `upcoming_events.json` + tính CAL.

## VERIFY (báo BẰNG CHỨNG, không chỉ khẳng định)
(a) Render offline file:// — bố cục khớp prototype (sidebar+topbar+KPI+split+grid-3), **cả light & dark** (◐ toggle chạy), 0 asset ngoài, 0 lỗi console.
(b) Data thật wired đúng: chụp/dump 1 run thật — giá/Δ, đồng hồ phiên (đúng phiên cho UTC hiện tại + đếm ngược), sự kiện (CPI đếm ngược từ upcoming_events.json), CAL (từ decision_memos_log), badge tuổi memo (đúng "cách đây X"), cấu trúc ▲/▼ + last, watch, nhật ký, hạ tầng.
(c) Isolation: ép `build_dashboard_html` raise → 2 file JSON vẫn ghi `generated_utc` mới, dashboard skip, lỗi vào `live_state_writer_errors.log`, `system_status.html` giữ bản tốt cũ (chạy lại test cô lập cũ).
(d) Có dấu: 1 chuỗi memo/context có dấu tiếng Việt render đúng (không mojibake/ASCII).
(e) prev_bid/Δ: 2 run liên tiếp bid khác → Δ + hướng flash đúng; run đầu (không prev) → không Δ, không crash.
(f) Events edge: `upcoming_events.json` rỗng/thiếu/toàn quá khứ → empty-state, không crash; event quá khứ bị lọc.
(g) pythonw no-console OK (risk #9); atomic (không sót `.tmp`).
(h) Chu kỳ Task Scheduler thật: chạy `XAUUSD-LiveStateWriter` → `Last Result: 0`, `system_status.html` sinh lại thiết kế mới, đúng nhịp 5 phút.

Báo lại: tóm tắt ngắn + bằng chứng từng mục (a)–(h), đặc biệt (a)(b)(c).
