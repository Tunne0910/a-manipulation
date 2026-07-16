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
- **North Star:** tỷ lệ quyết định thật đi ĐỦ VÒNG (case→snapshot→**anchor+cascade→setup(s)**→pre-flight→action/no-action→outcome→review→lesson→state-update). *Vòng BẮT ĐẦU ở chặng SẢN XUẤT phân tích (anchor-first), KHÔNG giả định phân tích đã đúng (D13).*
- **Non-goals:** KHÔNG phải tool dự báo giá; KHÔNG over-build; operator phục vụ quyết định, KHÔNG phục vụ cỗ máy (spine vô hình).

## 2. KIẾN TRÚC (hướng đã chốt, evidence-backed)
- **7 bounded capabilities** (Z1-Z7) = bản đồ cho người; atomic component nằm BÊN TRONG.
- **Hub kỹ thuật = `case_id` + append-only event ledger + state reducer** (KHÔNG phải anchor-god-object).
- **Event-sourcing CHỌN LỌC:** chỉ case/decision/order pipeline; **file thường** cho config/docs/method/knowledge. *(Azure: selective, not all-or-nothing)*
- **Anchor = 1 object immutable + versioned** (version mới chỉ từ evidence/thesis đổi lúc Case mở; outcome KHÔNG chạm lineage — học qua Review/Lesson; chống hindsight). *(xem D3 amended)*
- **`method_id/method_version`** tách method khỏi control-plane (method tiến hóa, plane bất biến).
- **Current-state = materialized view rebuild từ event history** (+ snapshot mỗi N event cho replay cost).

## 3. DECISION LOG (append-only — ĐÃ CHỐT, KHÔNG re-litigate)
- **D1** 7 zone = bounded capabilities, KHÔNG phải atomic/runtime-step. *(review)*
- **D2** Anchor KHÔNG làm hub; hub = case+ledger+reducer. *(review + Azure)*
- **D3** AnchorVersion immutable/versioned (anti-hindsight): version mới CHỈ khi thesis đổi do evidence mới lúc Case còn MỞ (cùng falsifiable-question+window); outcome KHÔNG append vào anchor & KHÔNG tự tạo version; learning qua CaseResolution→Review→LessonProposal (Phase 5); terminal → đóng Case, tiếp diễn → Case mới `follow_up_of_case_id`. *(amended 2026-07-16 review#2; purpose anti-hindsight KHÔNG đổi)*
- **D4** Z1 = **Evidence & Constraints** (provenance/freshness/epistemic-label), KHÔNG gọi "Reality".
- **D5** KHÔNG hard-code method (driver→structure→tape) vào plane; dùng `method_version`.
- **D6** Event-source **CHỌN LỌC** case-pipeline; hybrid với file. *(Azure evidence)*
- **D7** Pre-flight = **4 control FIA cụ thể** (max-size / max-position / price-tolerance / data-sanity) + kill-switch + arming — KHÔNG checklist mơ hồ. *(FIA)*
- **D8** Real-order execution **ISOLATED** (ra khỏi `analysis/`), policy-gated + arming — Phase-0. *(FIA)* → **validated Phase 0.1**: nhận diện real-order bằng POLICY (không phải tên file) bắt được `check_results.py` cũng order-capable — filename-reasoning đã bỏ sót nó. D8 giữ nguyên, được củng cố.
- **D9** Idempotency-key + **scope ordering per case_id** (KHÔNG total-order global). *(Cockroach)*
- **D10** Ràng buộc project: single-writer/KHÔNG-mount-write (Cowork→device_commit_files only); git qua Claude-Code-native; build=Claude-Code, Cowork=design/contracts/prompts; spine vô hình với operator.
- **D11** Build **minimal-first + evolve** (versioned schema); KHÔNG paper-perfect contract; **strangler-fig** (KHÔNG BAO GIỜ gãy live path).
- **D12** git-init + roadmap canonical = Phase 0.0.
- **D13** RE-SCOPE: **analysis-production gate (Phase 1.5)** nâng lên mặt-tiền (trước infra 2/3/4). North Star loop cũ bắt đầu ở snapshot→pre-flight = giả định phân tích ĐÃ đúng, BỎ QUA chặng sản-xuất anchor+setup. Blind-spot gốc (bằng chứng: BINGX-004 thua OFF-workflow + Cowork quên-anchor/hỏi-"đúng-chưa"). Fix = forcing-function **TỐI THIỂU** (Tầng-0 trong case_worksheet: anchor+invalidation-con-số → cascade 4 tầng → self-check; load mỗi lần; tự-check KHÔNG hỏi), KHÔNG hard-proceduralize. Contract đã cho anchor NHÀ (`AnchorVersion`); Tầng-0 thêm CỔNG. CẢ Mduc (live) LẪN Cowork (soạn) buộc load+conform+tự-verify trước mọi setup/entry. Mảnh 4-5 + infra 2/3/4 defer sau. *(Mduc duyệt 2026-07-16; ràng buộc KHÔNG sai D1-D12+contract, chỉ thêm cổng.)*

## 4. PHASES (status)
| Phase | Nội dung | Status |
|---|---|---|
| **0.0** Continuity | git-init + roadmap canonical (file này) | **DONE 2026-07-16** (commit 9778ea3; .gitignore loại churn/state/tick>50MB; verify: status sạch + writer sống sau commit) |
| **0.1** Safety | isolate `place_orders.py` (FIA pattern) + arming + kill-switch | **DONE 2026-07-16** (commit 08d78c1; `execution/` + `EXECUTION_MANIFEST.md` policy + `execution_gate.py` ARMED-per-ngày/KILL; phát hiện `check_results.py` cũng order-capable KHÔNG guard → đã gate cả 2; 4 kịch bản refuse test PASS) |
| **0.2** Re-baseline | bảng finding cũ → lifecycle (§5) | **DONE 2026-07-16** (ledger §5: 20 finding + P0-P3 + giả định; nguồn 3 review doc) |
| **1** Contracts | object model (**7 core**) + state machine lõi + event contract (~8 field, scope-per-case) + permission matrix + naming/namespace | **IN-PROGRESS** (mảnh 1 object model v2.2 + mảnh 2 state machine v3 + **mảnh 3 event contract v3 minimal-canonical DONE 2026-07-16** → `docs/system/system_contracts.md`, APPROVED sau 3+2+2 vòng review; mảnh 4 permission DEFER sau Phase 1.5 — (C) RESOLVED: quay operating-workflow qua cổng phân-tích, D13) |
| **1.5** Analysis-production gate | Tầng-0 "dựng setup" trong `case_worksheet.md`: anchor-first (thesis+invalidation CON SỐ) → cascade 4 tầng (KHI NÀO/TRIGGER/HƯỚNG/XÁC NHẬN) → self-check; forcing-function cho CẢ Mduc (live) lẫn Cowork (soạn). Minimal, KHÔNG hard-proceduralize. | **SHIP-artifact 2026-07-16** (D13; Tầng-0 v3.1 ship cadfcd8/36d5f5f; validation prospective-pending; news-check patch → D14) |
| **2** Canonical state | machine-readable state trong folder + human view; memory = cache | OPEN |
| **3** Event spine | append-only ledger + idempotency + replay/rebuild + missing-step checker | OPEN |
| **4** Guard & safety | pre-flight action/no-action + override event + real-order isolation hoàn chỉnh + watcher→event model | OPEN |
| **5** Learning loop | resolve memo pending + tách outcome/review/lesson + version anchor/rule + cost model từ fill thật | OPEN |
| **6** UX | dashboard theo mode/job + open-loops center; search/NLP support-only | OPEN |

## 5. RE-BASELINE LEDGER (mọi finding cũ → lifecycle) — Phase 0.2 DONE 2026-07-16
> Nguồn: `project_true_problem_diagnosis` + solution-doc (8 evidence) · 7-zone review §13 · design-review 11/7. Legend: **FIXED** / **PARTIAL** / **OPEN→phase** / **ACCEPTED-RISK** / **SUPERSEDED** / **STALE**. §3 model-corrections (9 mục) đã hoá thành D1-D11 → xem §3, KHÔNG lặp ở đây.

| # | Finding | Nguồn | Status | Evidence / Next |
|---|---|---|---|---|
| 1 | AGENTS.md stale (entrypoint lệch) | diag#1 / 7z§13 | **FIXED** | Tier-0 15/7 → pointer CLAUDE.md |
| 2 | CLAUDE.md gãy format + section-5 cụt | diag#2 / 7z§13 | **FIXED** | Tier-0 15/7 (reconstruct docs-map) |
| 3 | system_architecture BTC status stale | diag#3 / 7z§13 | **FIXED** | Tier-0 15/7 (A/B-BTC ran+approved 12/7) |
| 4 | BTC context/swing state chưa nhãn lifecycle | diag#5 / 7z§13 | **FIXED** | Tier-0 15/7 (asset_registry `_note_state_files` on-demand) |
| 5 | Dead-man watcher thiếu audit trail | diag#4 / 7z§13 | **FIXED** | ĐÃ CÓ SẴN `writer_health_alerts.log` (review outdated; proven stall 14min 15/7 bắt+recover) |
| 6 | Real-order scripts trong active `analysis/` | 7z§13 | **FIXED** | Phase 0.1 (08d78c1): `execution/`+gate policy; bắt cả `check_results.py` |
| 7 | Project chưa Git (không rollback) | 7z§13 / 11/7 | **FIXED** | Phase 0.0 (9778ea3) — git history LOCAL |
| 8 | Concurrency/race | 11/7§4 | **FIXED** | atomic-write + single-writer, test đa tiến trình 11/7 |
| 9 | Dead-man switch 3 Task-Scheduler job (risk#5) | 11/7§3 | **FIXED** | local dashboard `system_status.html` (Mduc chọn no-3rd-party, verify 11/7) |
| 10 | Lệnh thật lệch kế hoạch (execution deviation) | diag#6 | **PARTIAL** | Tier-1 reframed: Mduc owns risk + advisory card; residual pre-flight action/no-action → Phase 4 |
| 11 | operating_state không canonical-in-folder | diag#2 / 7z§13 | **OPEN→Phase 2** | interim Cowork-memory CÓ CHỦ ĐÍCH; Phase 2 = folder machine-readable + memory=cache |
| 12 | Memo 2026-07-13T03:33Z pending (no linked/superseded/resolved) | diag#7 / 7z§13 | **OPEN→Phase 5** | gộp phiên CAL (open-loop §6) |
| 13 | Pre-flight mới ở doc, chưa implement | 7z§13 | **OPEN→Phase 4** | 4-control FIA (D7) |
| 14 | Event spine + state machine chưa tồn tại | 7z§13 | **OPEN→Phase 1-3** | contracts→canonical→ledger |
| 15 | Lifecycle registry đầy đủ (component sống/chết) | diag#5 / P3 | **OPEN→Phase 2** | interim: asset_registry labels một phần |
| 16 | Off-machine backup (CSV log chỉ 1 máy) | 11/7§4 | **FIXED** | remote GitHub PRIVATE `Tunne0910/a-manipulation` (push 16/7, HEAD 80a7e72); point-in-time → giữ current bằng `git push` native sau mỗi phiên |
| 17 | Cost gate placeholder `SPREAD_SLIPPAGE_R=0.05` | diag#8 / 7z§13 | **ACCEPTED-RISK** | conservative; đo từ fill thật → Phase 5 |
| 18 | Poll-gap watcher | 7z§13 / §4 | **ACCEPTED-RISK** | known limitation |
| 19 | CPI Task-Scheduler job (risk#11, hạn 14/7) | 11/7§3 | **STALE** | hạn 14/7 đã qua, CPI đã ra; residual = cleanup one-shot job (verify/remove qua Windows — KHÔNG check được từ VM) |
| 20 | Chuyển sang database (SQLite) | 11/7§5 | **SUPERSEDED** | quyết KHÔNG ở scale này → event-source CHỌN LỌC (D6) |

**Meta-problem (diag P0-P3):** P0 source-of-truth-drift = **PARTIAL** (Tier-0 done; full = Phase 2) · P1 execution-discipline-gap = **PARTIAL** (0.1 isolation + Tier-1 advisory done; pre-flight = Phase 4) · P2 monitoring-without-evidence = **FIXED** (audit log) · P3 lifecycle-ambiguity = **PARTIAL** (labels done; registry = Phase 2).

**Giả định đang test (7z§12 — validate bằng metric Phase 6):** canonical-state giảm drift? · pre-flight không bị click-bỏ-qua? · event-routing giảm open-loop không tạo alert-fatigue? · versioned-anchor dùng được lúc gấp? · người dùng hiểu state trong vài phút?

## 6. OPEN LOOPS (sống)
- ~~Lệnh short 4062 đang mở~~ → **CLOSED 16/7** (đóng 4038.36, journal BINGX-005; position FLAT).
- memo 03:33Z pending → CAL session.
- CAL BINGX-003 chấm honest → chưa làm.
- ~~Lệnh long lỗ + short → journal/rollup~~ → **DONE 16/7** (BINGX-004 grade F / BINGX-005 B+ journaled + verified).
- ~~006/007 short thắng 16/7~~ → CLOSED + journaled (trade_journal 001-007 committed 41e93f6; FLAT). Grade process≠luck 006/007 → Phase 5.
- Gate#1 verify_journal live-fire ở CC-session → chưa confirm (5% cuối).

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
11. git-write qua Cowork `device_bash` HỎNG [Q 16/7] → Windows-mount CẤM unlink → mọi lệnh git (kể cả `git status`) tạo `.git/index.lock` không xóa được → jam lệnh git kế. Fix: `git add/commit` = **Claude Code NATIVE only** (D10; CC chạy trên D:\, unlink OK); Cowork chỉ `device_commit_files` cho CONTENT; lỡ jam thì `mv .git/index.lock` aside (rename được, unlink KHÔNG).
12. Cowork mount-vs-stage đọc lệch bản file [Q 16/7] → `device_stage_files` trả **stale cache** (roadmap bản cũ) trong khi `device_bash`+git = bản thật mới. Trọng-tài read-only = `git show HEAD:<path>`+`git log` (immune cache; KHÔNG cần ghi để xác định bản thật).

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
- **Position:** Phase 0.0/0.1/0.2 DONE + **Phase 1 mảnh 1 (object model v2.2) + mảnh 2 (state machine v3) DONE 2026-07-16** → `docs/system/system_contracts.md`. Mảnh 2 APPROVED sau 2 vòng review: reality-first (exposure chỉ từ world-fact) + 1-event-1-transition (RESOLVED=crash checkpoint) + **fact-identity** (`exposure_scope`+`exposure_episode_id`, flat=gross-0, ≤1 Case live/scope) + cổng `RESOLVED→REVIEW_PENDING→CLOSED` không bypass + Setup `PROPOSED→ACTIVE→{CONSUMED|EXPIRED|CANCELLED}`. Bộ 16 acceptance-test = spec verify.
- **Mảnh 3 event contract v3 DONE (minimal-canonical, 2 vòng review):** ledger lưu nguyên-nhân/state là hệ-quả; 2-stream (scope raw-fact + case control) giải orphan-fact; identity-nơi-được-biết; router=saga (không projection) + materialization_key; dedup typed; episode từ position-inventory; append≠domain-order; **effectively-once + reconciliation** (không exactly-once); operational-vs-reconciled không viết-lại-quá-khứ. **Kỷ luật minimal-first:** khóa mọi invariant đúng nhưng đánh dấu LIVE vs SCHEMA-READY-DEFERRED (reversal-split/gap-detection/fencing/multi-writer = SR, không build Phase-1).
- **Next (D13, Mduc duyệt 16/7):** **Phase 1.5 analysis-production gate** = việc kế (mặt-tiền). Design Tầng-0 XONG → append `case_worksheet.md` v3.1 (anchor→cascade→self-check). Mảnh 4 (permission) + mảnh 5 (naming) + infra Phase 2/3/4 = **DEFER sau 1.5**. Câu quyết (C) cũ [tiếp contract vs quay operating-workflow] = RESOLVED → quay operating-workflow qua CỔNG phân-tích.
- **Canonical contract:** `docs/system/system_contracts.md` (mảnh 1+2 done; mảnh 3–5 append). Cowork soạn, duyệt từng mảnh.
