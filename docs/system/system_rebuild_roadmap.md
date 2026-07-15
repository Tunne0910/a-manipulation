# SYSTEM REBUILD — MASTER ROADMAP (canonical)

**Tạo:** 2026-07-15 · **Chủ:** Cowork soạn spec/prompt · Claude Code build · Mduc duyệt gate.
**Vai trò:** đây là ANCHOR của dự-án-rebuild (dogfood kiến trúc mới — roadmap = 1 "Case" có lifecycle). ĐỌC FILE NÀY ĐẦU TIÊN mỗi thread rebuild.
**Sống ở:** folder git-tracked (canonical) + mirror `[[project_system_rebuild]]` (Cowork-memory, cache). Git thắng khi lệch.

---

## 0. RESUME RITUAL (thread mới / context đầy)
1. Đọc file này TRƯỚC. Re-anchor theo §10 (Current Position) + §3 (Decision Log) TRƯỚC khi làm gì.
2. Update tại **CHECKPOINT** (xong phase-step / chốt decision / gặp friction) — KHÔNG tick-by-tick.
3. Ghi qua **đường an toàn**: Cowork → `device_commit_files` (mtime-guard, verify byte-exact); code/git → Claude Code native. KHÔNG mount-write.
4. Live-trade LUÔN ưu tiên; rebuild là background, tạm dừng khi có kèo, roadmap giữ chỗ.

## 1. WHY / NORTH STAR / NON-GOALS
- **System = vòng lặp** `THÔNG TIN → QUYẾT ĐỊNH → KẾT QUẢ → HỌC`, tiền thật, người+AI. **Mục đích = decision integrity**: `survive → learn → validate/reject edge → scale HOẶC stop`.
- **North Star:** tỷ lệ quyết định thật đi ĐỦ VÒNG (case→snapshot→pre-flight→action/no-action→outcome→review→lesson→state-update).
- **Non-goals:** KHÔNG phải tool dự báo giá; KHÔNG over-build; operator phục vụ quyết định, KHÔNG phục vụ cỗ máy (spine vô hình).

## 2. KIẾN TRÚC (hướng đã chốt, evidence-backed)
- **7 bounded capabilities** (Z1-Z7) = bản đồ cho người; atomic component nằm BÊN TRONG.
- **Hub kỹ thuật = `case_id` + append-only event ledger + state reducer** (KHÔNG phải anchor-god-object).
- **Event-sourcing CHỌN LỌC:** chỉ case/decision/order pipeline; **file thường** cho config/docs/method/knowledge. *(Azure: selective, not all-or-nothing)*
- **Anchor = 1 object immutable + versioned** (freeze vN → append outcome → tạo vN+1; chống hindsight).
- **`method_id/method_version`** tách method khỏi control-plane (method tiến hóa, plane bất biến).
- **Current-state = materialized view rebuild từ event history** (+ snapshot mỗi N event cho replay cost).

## 3. DECISION LOG (append-only — ĐÃ CHỐT, KHÔNG re-litigate)
- **D1** 7 zone = bounded capabilities, KHÔNG phải atomic/runtime-step. *(review)*
- **D2** Anchor KHÔNG làm hub; hub = case+ledger+reducer. *(review + Azure)*
- **D3** Anchor immutable/versioned (anti-hindsight): freeze vN → append outcome → vN+1.
- **D4** Z1 = **Evidence & Constraints** (provenance/freshness/epistemic-label), KHÔNG gọi "Reality".
- **D5** KHÔNG hard-code method (driver→structure→tape) vào plane; dùng `method_version`.
- **D6** Event-source **CHỌN LỌC** case-pipeline; hybrid với file. *(Azure evidence)*
- **D7** Pre-flight = **4 control FIA cụ thể** (max-size / max-position / price-tolerance / data-sanity) + kill-switch + arming — KHÔNG checklist mơ hồ. *(FIA)*
- **D8** Real-order execution **ISOLATED** (ra khỏi `analysis/`), policy-gated + arming — Phase-0. *(FIA)*
- **D9** Idempotency-key + **scope ordering per case_id** (KHÔNG total-order global). *(Cockroach)*
- **D10** Ràng buộc project: single-writer/KHÔNG-mount-write (Cowork→device_commit_files only); git qua Claude-Code-native; build=Claude-Code, Cowork=design/contracts/prompts; spine vô hình với operator.
- **D11** Build **minimal-first + evolve** (versioned schema); KHÔNG paper-perfect contract; **strangler-fig** (KHÔNG BAO GIỜ gãy live path).
- **D12** git-init + roadmap canonical = Phase 0.0.

## 4. PHASES (status)
| Phase | Nội dung | Status |
|---|---|---|
| **0.0** Continuity | git-init + roadmap canonical (file này) | **DONE 2026-07-16** (commit 9778ea3; .gitignore loại churn/state/tick>50MB; verify: status sạch + writer sống sau commit) |
| **0.1** Safety | isolate `place_orders.py` (FIA pattern) + arming + kill-switch | **DONE 2026-07-16** (commit 08d78c1; `execution/` + `EXECUTION_MANIFEST.md` policy + `execution_gate.py` ARMED-per-ngày/KILL; phát hiện `check_results.py` cũng order-capable KHÔNG guard → đã gate cả 2; 4 kịch bản refuse test PASS) |
| **0.2** Re-baseline | bảng finding cũ → lifecycle (§5) | OPEN |
| **1** Contracts | object model (~5 core) + state machine lõi + event contract (~8 field, scope-per-case) + permission matrix + naming/namespace | OPEN |
| **2** Canonical state | machine-readable state trong folder + human view; memory = cache | OPEN |
| **3** Event spine | append-only ledger + idempotency + replay/rebuild + missing-step checker | OPEN |
| **4** Guard & safety | pre-flight action/no-action + override event + real-order isolation hoàn chỉnh + watcher→event model | OPEN |
| **5** Learning loop | resolve memo pending + tách outcome/review/lesson + version anchor/rule + cost model từ fill thật | OPEN |
| **6** UX | dashboard theo mode/job + open-loops center; search/NLP support-only | OPEN |

## 5. RE-BASELINE (finding cũ → status) — hoàn thiện ở Phase 0.2
- AGENTS.md / CLAUDE.md-cut / BTC-arch-stale / asset_registry-BTC-label: **FIXED** (Tier-0 15/7).
- watcher audit-trail: **FIXED** (đã có sẵn `writer_health_alerts.log`, review outdated).
- `place_orders.py` isolation: **OPEN** (Phase 0.1).
- git repo: **OPEN** (Phase 0.0).
- operating_state canonical-in-folder: **OPEN** (Phase 2).
- memo 2026-07-13T03:33Z pending: **OPEN** (Phase 5 / CAL session).
- cost placeholder 0.05R: **ACCEPTED-RISK** (conservative; đo từ fill thật, Phase 5).
- pre-flight: **OPEN** (Phase 4).
- event spine / state machine: **OPEN** (Phase 1-3).
- poll-gap watcher: **ACCEPTED-RISK** (known limitation).

## 6. OPEN LOOPS (sống)
- **Lệnh short 4062 đang mở** (SL-BE) — quản lý riêng, ưu tiên hơn rebuild.
- memo 03:33Z pending → CAL session.
- CAL BINGX-003 chấm honest → chưa làm.
- Lệnh long lỗ + short (hôm nay) → journal/rollup honest chưa làm.

## 7. FRICTION REGISTER + mitigation ([Q]=đã quan sát 15/7)
1. Context đầy/thread chết mất anchor [Q] → roadmap + checkpoint write-through + resume-ritual §0.
2. Bridge rớt giữa chừng [Q] → roadmap git-committed; bridge-down = PAUSE + note chat, resume khi lên.
3. Mount-write corrupt [Q] → Cowork chỉ device_commit_files; code/git Claude-Code.
4. Chưa git → không rollback [Q] → Phase-0 git-init trước; mỗi bước 1 commit.
5. Crash giữa bước → state nửa vời [Q] → mỗi step atomic+idempotent+verify rồi commit.
6. Rebuild làm gãy LIVE path → **strangler-fig**: build song song, cut-over slice đã proven, không gãy live giữa 2 session.
7. Method tiến hóa giữa build [Q] → `method_version`, plane method-agnostic.
8. Cowork lặp lỗi cũ trên meta-work [Q] → cùng kỷ luật: roadmap=anchor, verify-mỗi-claim (search khi thiếu), ship-gate=pre-flight.
9. Scope creep / over-build → phased minimal-first + ship-gate + defer polish.
10. Live-trade chen ngang [Q] → live ưu tiên; rebuild background; roadmap giữ chỗ.

## 8. EVIDENCE LINKS (đã verify — không search lại)
- Event-sourcing selective/trade-offs: Microsoft Azure Event Sourcing Pattern.
- Order-execution safety (pre-trade controls, kill-switch, isolation): FIA Automated Trading Risk Controls.
- Idempotency + scope-ordering: CockroachDB.
- Trading-system separation/audit: TuringFinance algo architecture.
- Review kiến trúc gốc: `claude_7_zone_architecture_review_20260715.md`.

## 9. SHIP GATE (phải trả lời HẾT trước big-rewrite — từ review)
Object nào là source-of-truth cho từng loại info? Ai được create/freeze/override/resolve/supersede? Anchor cũ immutable? Action ref đúng snapshot? No-action là first-class event? Trigger có idempotency/expiry/dedup? Current-state rebuild được sau crash? Manual vs scripted khác guard? Real-order nhận diện bằng policy (không phải tên folder)? Có rollback nếu rebuild hỏng live? Metric nào chứng minh giảm drift/deviation/open-loop? Thất bại buộc quay lại giả định nào?
→ Chưa trả lời hết = **REFINE BEFORE BUILD**.

## 10. CURRENT POSITION / NEXT STEP
- **Position:** Phase 0.0 + 0.1 **DONE** (2026-07-16, Claude Code): git baseline (9778ea3) + execution isolation/arming (08d78c1). §5 re-baseline: `place_orders.py` isolation → FIXED, git repo → FIXED.
- **Next:** Phase 0.2 (re-baseline table) hoặc Phase 1 (contracts).
- **Chờ Mduc:** duyệt kết quả Phase 0.0/0.1 + chọn bước kế.
