# SYSTEM CONTRACTS — Phase 1 (canonical draft)

**Tạo:** 2026-07-16 · **Chủ:** Cowork soạn · Claude Code build · Mduc duyệt gate.
**Vai trò:** Contract lõi của case-pipeline (rebuild). Neo vào roadmap D1–D12. File này gom 5 mảnh Phase 1; **mảnh 1 = object model** đã chốt v2.2 dưới đây, mảnh 2–5 append sau.
**Đọc cùng:** `system_rebuild_roadmap.md` (§2 kiến trúc, §3 decision-log, §9 ship-gate).

---

## MẢNH 1/5 — OBJECT MODEL (v2.2)

**Status:** v2.2 — v2.1 + **amendment review #3** (1 blocker world-fact + 2 clarification + 4 hardening chủ động). Kiến trúc lõi KHÔNG thiết kế lại. **Verdict review #3: OBJECT MODEL APPROVED** sau khi vào các sửa này.

### 0. Changelog
- **v1→v2:** tách Action→Decision/ActionCommand/ExecutionReport; Outcome→CaseResolution; Anchor→AnchorVersion+SetupVersion; Case boundary; per-item epistemic; feed-split; D3 amended; 5→7 core.
- **v2→v2.1:** ExternalActionObserved (manual); 5 cross-object deviation invariant; materiality Anchor-vs-Case; RESOLUTION_PENDING + ResolutionAdjustment; risk per-leg.
- **v2.1→v2.2:** (1) **P-H control-record vs world-fact** — world-fact LUÔN ghi được, không bao giờ bị invariant cấm; (2) `ExternalActionObserved.ref_decision_id`=**nullable** + `decision_link_status`(MATCHED|CONTRADICTS|MISSING) + `integrity_status`(PLANNED|UNPLANNED), CONTRADICTS/MISSING⇒DeviationEvent; (3) `RESOLUTION_PENDING` chuyển thành **Case.current_state**, Resolution sinh immutable đúng-một-lần; `ResolutionAdjustment.adjusts_resolution_id` (delta) vs `supersedes_` (full); (4) **ARMED≠quyền ra Decision** — script→`TriggerObserved` trừ khi Setup-sealed+deterministic+`automation_policy_id`; (5) hardening: ExecutionReport cùng luật world-fact · UNPLANNED không đẻ Decision/Snapshot giả · action-không-Case tự materialize Case · NO_ACTION skip PENDING; idempotency scope +venue.

### 1. Lập trường thiết kế
- **P-A** — object bất biến ghi-một-lần; event trỏ bằng id (hybrid D6).
- **P-B** — `Case` = identity + projection (D2); `current_state`=reduce(events).
- **P-C** — `NO_ACTION` là first-class **Decision**.
- **P-D** — tách ý-định khỏi kết-quả-broker. Hai dạng thực thi: `ActionCommand`(SCRIPTED, persist-trước-send, idempotency đảm bảo) vs `ExternalActionObserved`(MANUAL, ghi post-hoc). `ExecutionReport`=fact broker.
- **P-E** — interpretation (Z2=Anchor) tách commitment (Z3=Setup).
- **P-F** — kết quả terminal = aggregate cấp Case.
- **P-G** — deviation phải bắt được, không im lặng.
- **P-H (mới — bản chất)** — **hai loại record khác bản thể.** *Control-record* (Case, Snapshot-selection, AnchorVersion, SetupVersion, Decision, ActionCommand): do ta tạo → invariant được phép CẤM cái bất hợp lệ. *World-fact* (`ExternalActionObserved`, `ExecutionReport`/`Fill`, `TriggerObserved`, fee/funding): đã xảy ra ngoài đời → contract **LUÔN phải ghi được**, chỉ được **dán nhãn** quan hệ với plan (matched/contradicts/missing) và **phản ứng** (DeviationEvent), **KHÔNG BAO GIỜ cấm**. Ghi một world-fact có thể *materialize* Case/tạo Deviation, không bao giờ bị từ chối.

### 2. Amendment D3 (ratified 2026-07-16 — purpose KHÔNG đổi)
> "AnchorVersion immutable/versioned (anti-hindsight). Version mới CHỈ sinh khi thesis đổi do **evidence mới lúc Case còn MỞ** trong cùng falsifiable-question + terminal-window. Outcome KHÔNG append vào anchor, KHÔNG tự tạo version. Learning đi qua `CaseResolution → Review → LessonProposal` (Phase 5); KHÔNG sửa lineage. Terminal xong: đóng Case; tiếp diễn → Case mới `follow_up_of_case_id`."

### 3. Case boundary (blocker 6 + finding 3)
**1 Case = 1 opportunity:** cùng `instrument` + `horizon` + governing falsifiable-question + terminal-eval-window.
- Refinement **giữ nguyên** falsifiable-question + window → **AnchorVersion mới CÙNG Case**. Đổi **governing hypothesis / invalidation / evaluation-window** → **close + Case mới**.
- `terminal_condition` immutable; `evaluation_deadline_utc`. Đóng khi: terminal resolved / expired / invalidated & không setup sống / superseded. KHÔNG reopen bằng sửa state.
- **World-fact ngoài mọi Case** (action hoàn toàn ngoài kế hoạch): việc ghi nó **materialize một Case mới** (integrity=UNPLANNED), KHÔNG để `case_id` null.

### 4. Bảy core object

| # | Object | Sở hữu | Identity | Bất biến | Chủ |
|---|--------|--------|----------|----------|-----|
| 1 | **Case** | identity + scope + lifecycle | `case_id` | id/instrument/horizon/opened_at/terminal_condition/follow_up bất biến; `current_state`=projection | operator / materialize bởi world-fact |
| 2 | **EvidenceSnapshot** (Z1) | evidence + resolved constraints @checkpoint | `snapshot_id` | write-once | system/operator |
| 3 | **AnchorVersion** (Z2) | thesis/interpretation | `anchor_id`+`version` | write-once/version | operator author+approve; system seal(cơ học) |
| 4 | **SetupVersion** (Z3) | scenario/branch + plan | `setup_id`+`version` | write-once/version | operator |
| 5 | **Decision** | chọn setup + guard + disposition + risk-leg | `decision_id` | write-once | **operator (mặc định)**; script CHỈ khi §5.6 |
| 6a | **ActionCommand** ⟨SCRIPTED⟩ | ý định external side-effect (control-record) | `command_id`+`idempotency_key` | toàn object immutable | scripted(hard-gate) |
| 6b | **ExternalActionObserved** ⟨MANUAL⟩ | **external FACT đã xảy ra** (world-fact) | `observation_id` | write-once | operator ghi (LUÔN được ghi) |
| 7 | **CaseResolution** | terminal aggregate của Case | `resolution_id` (0..1/Case) | **sinh immutable đúng-1-lần** (không có state nội bộ) | system tổng hợp; operator xác nhận |

**Field tối thiểu v1:**

**1. Case** — `case_id`,`instrument_id`,`horizon`,`opened_at_utc`,`terminal_condition`(immutable),`evaluation_deadline_utc`,`default_method_version`(pointer),`follow_up_of_case_id`?,`current_state`(PROJECTION; gồm `RESOLUTION_PENDING`,`REVIEW_PENDING`… — enum đầy đủ = mảnh 2).

**2. EvidenceSnapshot** — `snapshot_id`,`case_id`,`captured_at_utc`,`capture_mode`(LIVE|POST_HOC),`checkpoint_reason`,`constraint_set_version_id`+resolved,`evidence_items[]`{claim,value,`epistemic_label`(OBSERVED|SUPPORTED|INFERRED|ASSUMED|UNKNOWN),source_ref,source_as_of_utc,producer,derivation_method_version?,freshness_status}. POST_HOC:+occurred_at,recorded_at,integrity_warning.

**3. AnchorVersion** — `anchor_id`,`version`,`case_id`,`sealed_at_utc`,`based_on_snapshot_id`,`thesis`,`epistemic_summary`,`invalidation`,`evidence_refs[]`,`method_version`,`authored_by`,`approved_by`,`sealed_by`,`prev_version`?.

**4. SetupVersion** — `setup_id`,`version`,`case_id`,`based_on_anchor_version_id`,`scenario_label`,`trigger`,`intended_action_type`,`entry_intent`,`exit_management_intent`,`risk_size_intent`,`expiry_utc`,`sealed_at_utc`,`state`(projection).

**5. Decision** — `decision_id`,`case_id`,`decided_at_utc`,`disposition`(EXECUTE|NO_ACTION|BLOCKED|DEFER),`ref_setup_version_id`(bắt buộc nếu EXECUTE),`ref_snapshot_id`,`guard_verdict`(PASS|BLOCK|NOT_RUN),`guard_evaluation_id`?,`override_id`?,`path`(MANUAL|SCRIPTED),`rationale`, + risk-leg (nếu exposure-changing): `equity_at_decision`,`requested_risk_usd`,`approved_risk_usd`,`risk_basis_version`.

**6a. ActionCommand ⟨SCRIPTED⟩** — `command_id`,`case_id`,`ref_decision_id`,`idempotency_key`,`intent_type`(ENTER|EXIT|EXIT_PARTIAL|MODIFY|CANCEL),`execution_venue`,`venue_symbol`,`account_id`,`risk_scope_id`,`requested_at_utc`,`params`. *Persist `ActionRequested` trước side-effect; key unique scope (account_id,risk_scope_id,execution_venue); key=broker client-order-id; crash→reconcile trước retry.*
**6b. ExternalActionObserved ⟨MANUAL / world-fact⟩** — `observation_id`,`case_id`,`ref_decision_id`**(nullable)**,`decision_link_status`(**MATCHED|CONTRADICTS|MISSING**),`integrity_status`(**PLANNED|UNPLANNED**),`intent_type`,`execution_venue`,`venue_symbol`,`account_id`,`risk_scope_id`,`occurred_at_utc`,`recorded_at_utc`,`integrity_warning`,`observed_params`,`reconciled_against`. *LUÔN ghi được; KHÔNG idempotency; sự thật=reconcile broker/account; UNPLANNED KHÔNG đẻ Decision/Snapshot giả.*

**7. CaseResolution** — `resolution_id`,`case_id`,`created_at_utc`(=finalize),`terminal_reason`,`decision_reason`,`execution_reason`,`decision_risk_refs[]`,`linked_execution_reports[]`,`linked_external_observations[]`, aggregate từ leg: `gross_pnl_usd`,`fees_usd`,`funding_usd`,`other_cost_usd`,`net_pnl_usd`,`result_R_gross`,`result_R_net`. *Sinh immutable đúng-1-lần khi Case rời `RESOLUTION_PENDING`; KHÔNG có field state nội bộ. Late correction → `ResolutionAdjustment` (`adjusts_resolution_id` cho delta fee/funding; `supersedes_resolution_id` chỉ khi thay bản đầy đủ). NO_ACTION/không-open-fact → Case đi thẳng RESOLVED, skip PENDING.*

### 5. Cross-object invariant (deviation control)
1. `EXECUTE` ⇒ `ref_setup_version_id` bắt buộc (chỉ NO_ACTION/DEFER null).
2. `SCRIPTED`+`guard=BLOCK` ⇒ disposition **phải BLOCKED** (hard gate).
3. `MANUAL`+`guard=BLOCK`+`EXECUTE` ⇒ `override_id` bắt buộc (advisory, **ghi Override**, không im lặng).
4. `ActionCommand`/`ExternalActionObserved` intent+params lệch `SetupVersion` ref ⇒ **DeviationEvent** bắt buộc.
5. **Control vs fact (P-H):** `NO_ACTION`/`DEFER`/`BLOCKED` ⇒ **không** `ActionCommand`. Nhưng **`ExternalActionObserved` & `ExecutionReport`/`Fill` LUÔN ghi được** bất kể disposition; `decision_link_status`∈{MATCHED,CONTRADICTS,MISSING}; **CONTRADICTS/MISSING ⇒ DeviationEvent + integrity=UNPLANNED**. (MATCHED ⇔ có Decision EXECUTE ref + params khớp; CONTRADICTS ⇔ có Decision nhưng non-EXECUTE hoặc params lệch; MISSING ⇔ không Decision.)
6. **Script tạo `Decision(EXECUTE)` CHỈ khi:** SetupVersion human-approve/seal + trigger evaluation deterministic + `automation_policy_id` cho phép đúng action. Không đủ ⇒ script chỉ emit `TriggerObserved`; **human tạo Decision**. ARMED = quyền *thực thi*, KHÔNG phải quyền *ra quyết định*.

*Enforcement object (`GuardEvaluation`,`Override`,`DeviationEvent`,`TriggerObserved`,`automation_policy`) build Phase 4; invariant khóa từ contract now.*

### 6. Adjacent object — đặt tên + quan hệ NGAY, build đúng phase
| Object | Vai trò | Quan hệ | Build |
|---|---|---|---|
| `ExecutionReport`/`Fill` | facts broker (world-fact, P-H) | 0..N per Command/Observed; link nullable+status | Phase 3–4 |
| `TriggerObserved` | script quan sát trigger (KHÔNG phải Decision) | feed → human Decision | Phase 4 |
| `GuardEvaluation` | policy_version + kết quả từng control + enforcement_mode | Decision→`guard_evaluation_id` | Phase 4 |
| `Override`/`DeviationEvent` | execute-qua-block / lệch setup / UNPLANNED fact | invariant §5 | Phase 4 |
| `automation_policy` | cấp quyền script ra Decision(EXECUTE) đúng action | §5.6 | Phase 4 |
| `ResolutionAdjustment` | late correction append-only | adjusts/supersedes CaseResolution | as-needed |
| `ConstraintSetVersion` | policy/risk có version | Snapshot→`constraint_set_version_id` | Phase 2/4 |
| `MethodVersion` | method config (D5) | freeze @Anchor/Setup | pointer now; registry Phase 2 |
| `Review`/`LessonProposal` | học sau Resolution (APPROVE/REJECT/NEED_MORE_EVIDENCE) | Case→Review→Lesson | Phase 5 |

### 7. Namespace / identity (feed-split)
`instrument_id`(canonical XAUUSD)@Case · `evidence_source_ids[]`/`source_symbol_ids[]`(XAUUSDm@MT5)@Snapshot · `execution_venue`+`venue_symbol`+`account_id`+`risk_scope_id`(BingX GOLD-USDT)@Command/Observed. Idempotency scope = (account_id,risk_scope_id,execution_venue). `method_version` freeze @Anchor/Setup. *(id đầy đủ = mảnh 5.)*

### 8. Cardinality
```
Case 1 ── N EvidenceSnapshot
Case 1 ── N AnchorVersion            (1 current/thời điểm)
AnchorVersion 1 ── N SetupVersion
Case 1 ── N Decision
Decision(EXECUTE) 0 ── 1 ActionCommand          (SCRIPTED)
Case 0 ── N ExternalActionObserved              (world-fact; LUÔN ghi được)
ExternalActionObserved 0 ── 1 Decision          (link nullable + status)
(ActionCommand | ExternalActionObserved) 0 ── N ExecutionReport/Fill
Case 0 ── 1 CaseResolution           (sinh 1 lần; late→Adjustment)
Case 0 ── N Review 0 ── N LessonProposal   (Phase 5)
current_state(Case) = reduce(events)
```

### 9. Neo ca LIVE — PPI 15/7 (v2.2)
Snapshot(item có label riêng) → Anchor v1(thesis, không entry) → 2 SetupVersion(bear-breakdown/bull-invalidation) → Decision pre-PPI(NO_ACTION, guard=NOT_RUN) → Decision sau PPI(EXECUTE, ref_setup=bear-breakdown, MANUAL, PASS, risk-leg) → **ExternalActionObserved**(ENTER 4062, decision_link=MATCHED, integrity=PLANNED, reconcile BingX) → Case→RESOLUTION_PENDING→CaseResolution(SL-BE, R từ leg). *Ví dụ deviation: nếu pre-PPI đang NO_ACTION mà vẫn vào tay → ExternalActionObserved(link=CONTRADICTS, integrity=UNPLANNED) + DeviationEvent — GHI ĐƯỢC, không bị cấm.*

### 10. Acceptance-gate (16 câu review #1) — v2.2 CLEAR
1.§3. 2.Decision. 3.`Decision(BLOCKED,BLOCK)` không command. 4.trước. 5.reconcile theo key. 6.0..N. 7.Case. 8.EXIT_PARTIAL/MODIFY=Decision+Command(+Report). 9.KHÔNG. 10.có id. 11.KHÔNG→Case mới. 12.không bypass (invariant mảnh2). 13.per-item. 14.tách. 15.account/risk_scope/venue. 16.scripted hard-gate vs manual world-fact.
→ **OBJECT MODEL APPROVED — sang mảnh 2 (state machine).**

### 11. Deferred (mảnh/phase sau)
- **Mảnh 2 (state machine) BẮT BUỘC:** enum `Case.current_state` gồm đường `RESOLVED→REVIEW_PENDING→LEARNED/CLOSED` (biến "Review/Lesson không bypass" thành invariant thật) + `RESOLUTION_PENDING` (chỉ khi có open-fact chờ reconcile) + Setup states + Case lifecycle đầy đủ.
- Mảnh 3: schema Event ~8 field + idempotency enforcement (scope gồm venue). Mảnh 4: permission matrix + GuardEvaluation/Override/DeviationEvent/TriggerObserved/`automation_policy`. Mảnh 5: id/namespace + schema `ResolutionAdjustment`.
- Phase 2/4/5: ConstraintSetVersion / ExecutionReport rich / Review / LessonProposal.

---
*Mảnh 2–5 append phía dưới khi duyệt xong từng mảnh.*
