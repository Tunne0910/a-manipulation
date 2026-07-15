# Thread Handoff — chỉ còn là pointer (rút gọn 2026-07-15)

Khối handoff dán tay đã NGHỈ. Trạng thái SỐNG (Part B cũ) nay do **`operating_state.md` trong project memory** giữ (Cowork-owned, tự cập nhật) — mở thread mới KHÔNG cần dán gì.

**Việc đầu tiên mỗi thread:**
1. Đọc `operating_state.md` (project memory) — có sẵn freshness ritual + trạng thái sống mới nhất.
2. Rule vận hành đứng-yên: `CLAUDE.md` (bản đồ file, gốc dự án) + `docs/system/working_rules.md`.

Lịch sử: bản handoff đầy đủ cuối cùng (Part A/B, cập nhật 2026-07-14) đã được thay thế bởi cơ chế trên — nội dung rule Part A cũ nằm trong `working_rules.md`/`market_analysis_method.md`, trạng thái Part B cũ nằm trong `operating_state.md` + `logs/decision_log.md`.
