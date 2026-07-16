# SYSTEM CONTRACTS — Phase 1 (canonical draft)

**Tạo:** 2026-07-16 · **Chủ:** Cowork soạn · Claude Code build · Mduc duyệt gate.
**Vai trò:** Contract lõi của case-pipeline (rebuild). Neo vào roadmap D1–D12. File này gom 5 mảnh Phase 1; **mảnh 1 = object model** đã chốt v2.2 dưới đây, mảnh 2–5 append sau.
**Đọc cùng:** `system_rebuild_roadmap.md` (§2 kiến trúc, §3 decision-log, §9 ship-gate).

---

## MẢNH 1/5 — OBJECT MODEL (v2.2)

**Status:** v2.2 — v2.1 + **amendment review #3** (1 blocker world-fact + 2 clarification + 4 hardening chủ động). Kiến trúc lõi KHÔNG thiết kế lại. **Verdict review #3: OBJECT MODEL APPROVED** sau khi vào các sửa này.
> ⚠ **Amended 2026-07-16 bởi MẢNH 2 v3** (nhất quán, chống-drift): §4 Case +`exposure_scope`/`exposure_episode_id` · §7 skip-PENDING rule · §11 `LEARNED/CLOSED`→`CLOSED`+`learning_outcome`. Chi tiết ở MẢNH 2 phía dưới.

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

**1. Case** — `case_id`,`instrument_id`,`horizon`,`opened_at_utc`,`terminal_condition`(immutable),`evaluation_deadline_utc`,`default_method_version`(pointer),`follow_up_of_case_id`?,`recovery_of_case_id`?(**≠ follow_up**: remediation do fact trễ/mis-attribution, KHÔNG phải opportunity kế — mảnh 3 H6),`current_state`(PROJECTION; enum đầy đủ = mảnh 2), **`exposure_scope`**{account_id,execution_venue,venue_symbol,risk_scope_id}(bind lúc open/first-exposure — mảnh 2 §1), **`exposure_episode_id`**(≤1/Case — mảnh 2 §1/§9). *flat = GROSS exposure 0.*

**2. EvidenceSnapshot** — `snapshot_id`,`case_id`,`captured_at_utc`,`capture_mode`(LIVE|POST_HOC),`checkpoint_reason`,`constraint_set_version_id`+resolved,`evidence_items[]`{claim,value,`epistemic_label`(OBSERVED|SUPPORTED|INFERRED|ASSUMED|UNKNOWN),source_ref,source_as_of_utc,producer,derivation_method_version?,freshness_status}. POST_HOC:+occurred_at,recorded_at,integrity_warning.

**3. AnchorVersion** — `anchor_id`,`version`,`case_id`,`sealed_at_utc`,`based_on_snapshot_id`,`thesis`,`epistemic_summary`,`invalidation`,`evidence_refs[]`,`method_version`,`authored_by`,`approved_by`,`sealed_by`,`prev_version`?.

**4. SetupVersion** — `setup_id`,`version`,`case_id`,`based_on_anchor_version_id`,`scenario_label`,`trigger`,`intended_action_type`,`entry_intent`,`exit_management_intent`,`risk_size_intent`,`expiry_utc`,`sealed_at_utc`,`state`(projection).

**5. Decision** — `decision_id`,`case_id`,`decided_at_utc`,`disposition`(EXECUTE|NO_ACTION|BLOCKED|DEFER),`ref_setup_version_id`(bắt buộc nếu EXECUTE),`ref_snapshot_id`,`guard_verdict`(PASS|BLOCK|NOT_RUN),`guard_evaluation_id`?,`override_id`?,`path`(MANUAL|SCRIPTED),`rationale`, + risk-leg (nếu exposure-changing): `equity_at_decision`,`requested_risk_usd`,`approved_risk_usd`,`risk_basis_version`.

**6a. ActionCommand ⟨SCRIPTED⟩** — `command_id`,`case_id`,`ref_decision_id`,`idempotency_key`,`intent_type`(ENTER|EXIT|EXIT_PARTIAL|MODIFY|CANCEL),`execution_venue`,`venue_symbol`,`account_id`,`risk_scope_id`,`requested_at_utc`,`params`. *Persist `ActionRequested` trước side-effect; key unique scope (account_id,risk_scope_id,execution_venue); key=broker client-order-id; crash→reconcile trước retry.*
**6b. ExternalActionObserved ⟨MANUAL / world-fact⟩** — `observation_id`,`case_id`,`ref_decision_id`**(nullable)**,`decision_link_status`(**MATCHED|CONTRADICTS|MISSING**),`integrity_status`(**PLANNED|UNPLANNED**),`intent_type`,`execution_venue`,`venue_symbol`,`account_id`,`risk_scope_id`,`occurred_at_utc`,`recorded_at_utc`,`integrity_warning`,`observed_params`,`reconciled_against`. *LUÔN ghi được; KHÔNG idempotency; sự thật=reconcile broker/account; UNPLANNED KHÔNG đẻ Decision/Snapshot giả.*

**7. CaseResolution** — `resolution_id`,`case_id`,`created_at_utc`(=finalize),`terminal_reason`,`decision_reason`,`execution_reason`,`decision_risk_refs[]`,`linked_execution_reports[]`,`linked_external_observations[]`, aggregate từ leg: `gross_pnl_usd`,`fees_usd`,`funding_usd`,`other_cost_usd`,`net_pnl_usd`,`result_R_gross`,`result_R_net`. *Sinh immutable đúng-1-lần khi Case rời `RESOLUTION_PENDING`; KHÔNG có field state nội bộ. Late correction → `ResolutionAdjustment` (`adjusts_resolution_id` cho delta fee/funding; `supersedes_resolution_id` chỉ khi thay bản đầy đủ). **Case từng-exposed LUÔN qua RESOLUTION_PENDING** (một gate reconcile, close-sạch auto-finalize ngay); CHỈ **counterfactual/no-exposure** mới skip `OPEN→RESOLVED` (mảnh 2 v3, đổi so với v2.2).*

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
- **Mảnh 2 (state machine) ✓ DONE 2026-07-16 (v3, APPROVED sau 2 vòng review):** enum `Case.current_state` = `OPEN→EXPOSED→RESOLUTION_PENDING→RESOLVED→REVIEW_PENDING→CLOSED` (một terminal + `learning_outcome`; LEARNED=projection). Cổng `RESOLVED→REVIEW_PENDING→CLOSED` KHÔNG bypass. Case từng-exposed luôn qua RESOLUTION_PENDING; chỉ counterfactual skip. Setup `PROPOSED→ACTIVE→{CONSUMED|EXPIRED|CANCELLED}`. Reality-first + 1-event-1-transition + fact-identity. Xem MẢNH 2 phía dưới.
- Mảnh 3: schema Event ~8 field + idempotency enforcement (scope gồm venue). Mảnh 4: permission matrix + GuardEvaluation/Override/DeviationEvent/TriggerObserved/`automation_policy`. Mảnh 5: id/namespace + schema `ResolutionAdjustment`.
- Phase 2/4/5: ConstraintSetVersion / ExecutionReport rich / Review / LessonProposal.

---
*Mảnh 4–5 append phía dưới khi duyệt xong từng mảnh.*

---

## MẢNH 2/5 — STATE MACHINE LÕI (v3)

**Ngày:** 2026-07-16 · Neo `system_contracts.md` mảnh 1 (v2.2). **Status:** v3 — gộp review #5 (5 blocker + 2 edit). Trục mới: **fact-identity** (exposure scope + episode) để reducer route world-fact deterministic. Nguyên tắc: reality-first + 1-event-1-transition + **mọi fact có nhà rõ ràng**.

### 0. Changelog v2→v3
- **§1 IDENTITY (mới):** `exposure_scope`, `exposure_episode_id`, flat=GROSS-0, invariant ≤1 Case live/scope (B1 + hardening).
- `RESOLUTION_PENDING→EXPOSED` guard theo **episode**, không chỉ exposure≠0 (B2).
- counterfactual close guard +no-working-order/pending-command/unresolved-fill (B3).
- materialize cả world-fact đã-flat/episode-kín → `∅→OPEN`/`∅→RESOLUTION_PENDING`; dedup theo `exposure_episode_id` (B4).
- Setup `CONSUMED` khi exposure thật mở, không khi Decision (edit 1).
- `LESSON_APPROVED` cần application_ref/pending-loop; `REJECTED` cần proposal ref (edit 2).
- **§Persist-plan:** amend mảnh 1 v2.2 đồng thời (B5).

## 1. IDENTITY — fact-routing (khóa TRƯỚC mọi state)
- **`exposure_scope` = {`account_id`, `execution_venue`, `venue_symbol`, `risk_scope_id`}** — Case **sở hữu/bind** exposure_scope (bind lúc open, hoặc lúc first-exposure nếu framing chưa chốt venue). `instrument_id` (canonical XAUUSD) vẫn ở Case cho domain-identity; exposure_scope là **nơi position sống**.
- **`exposure_episode_id`** = identity của một run **flat → exposed → flat cực đại** trong 1 exposure_scope. Mint khi **gross exposure rời 0**; đóng khi **gross về 0**. Case bind đúng 1 `exposure_episode_id` (invariant §9). *Mechanics derive episode từ fill lineage → mảnh 3.*
- **flat = GROSS exposure = 0** trong scope (KHÔNG phải net; tài khoản hedge net-0 vẫn còn gross → chưa flat).
- **Invariant concurrency:** **≤1 Case non-terminal có live exposure** trên mỗi `exposure_scope` tại một thời điểm. Episode mới trong cùng scope không mở được tới khi Case trước đã flat. ⇒ fill mới route deterministic về đúng Case.

## 2. Case states (6, một terminal)
| State | Bản chất (thuần cấu trúc) | Terminal |
|---|---|---|
| **OPEN** | Case tồn tại; **không** live exposure; **chưa** resolution; **chưa** terminal | không |
| **EXPOSED** | broker/account truth: **gross exposure ≠ 0** trong exposure_scope | không |
| **RESOLUTION_PENDING** | đã quan sát flat/terminal-intent, đang reconcile, **chưa** có CaseResolution | không |
| **RESOLVED** | CaseResolution finalize **đúng-1-lần**; chờ routing review | không |
| **REVIEW_PENDING** | chờ `ReviewCompleted`; LessonProposal có điều kiện | không |
| **CLOSED** | `ReviewCompleted` đã ghi; lịch sử immutable | ✅ |

`LEARNED` = projection từ `learning_outcome=LESSON_APPROVED`. Readiness (FRAMING/READY/WATCHING) = projection.

## 3. Transitions (mỗi event ĐỔI STATE là DUY NHẤT)
| From → To | Event duy nhất | Guard |
|---|---|---|
| ∅ → **OPEN** | `CaseOpened` | instrument_id + horizon + terminal_condition + evaluation_deadline_utc (+ exposure_scope nếu đã chốt) |
| ∅ → **EXPOSED** | `CaseMaterializedFromWorldFact` | world-fact: episode đang mở (gross≠0); dedup/mint theo `exposure_episode_id`; integrity=UNPLANNED+DeviationEvent |
| ∅ → **RESOLUTION_PENDING** | `CaseMaterializedFromClosedWorldFact` | world-fact: episode **đã flat/kín** quan sát post-hoc (fill+close giữa 2 poll, hoặc reconciliation cho thấy round-trip xong); integrity=UNPLANNED |
| ∅ → **OPEN** | `CaseMaterializedFromControlWorldFact` | manual cancel/modify không exposure & không Case → mở Case ghi nhận (chưa expose) |
| OPEN → OPEN | `AnchorSealed`/`SetupSealed`/`DecisionRecorded(NO_ACTION\|DEFER\|BLOCKED)`/`TriggerObserved`/`AnchorVersionSuperseded` | không tạo exposure; boundary giữ (materiality §3 mảnh 1) |
| OPEN → **EXPOSED** | `ExposureObservedOpen` | gross≠0 (world-fact); mint `exposure_episode_id`; Decision chỉ là causation ref |
| EXPOSED → EXPOSED | `ExposureObservedChanged`(scale/partial/MODIFY) · `CaseTerminationRequested` | gross vẫn ≠ 0; cùng `exposure_episode_id` |
| EXPOSED → **RESOLUTION_PENDING** | `ExposureObservedFlat` | gross=0; CaseResolution chưa có |
| RESOLUTION_PENDING → **EXPOSED** | `ExposureStillOpenObserved` | reconcile cho thấy gross≠0 **và cùng `exposure_episode_id`** (late-fill/chưa-flat-thật) **và** CaseResolution chưa finalize. *(episode MỚI → KHÔNG về đây; materialize Case mới.)* |
| RESOLUTION_PENDING → **RESOLVED** | `ResolutionFinalized` | flat(gross=0) + reconcile policy đạt + unique `CaseResolution.case_id` |
| OPEN → **RESOLVED** | `CounterfactualResolutionFinalized` | **chưa từng** exposed + terminal/deadline đạt + **no live setup + no working order + no pending command + no unresolved fill + no live exposure** |
| RESOLVED → **REVIEW_PENDING** | `ReviewRequested` | idempotent; orchestrator phát; **BẮT BUỘC** |
| REVIEW_PENDING → **CLOSED** | `ReviewCompleted` | Review hợp lệ + outcome-specific refs đủ (§5) |

**Close-sạch vẫn qua RESOLUTION_PENDING** (một gate reconcile; auto-finalize ngay). Chỉ counterfactual/no-exposure skip `OPEN→RESOLVED`.
**Termination khi EXPOSED:** `CaseTerminationRequested` self-transition (reason EXPIRED|INVALIDATED|SUPERSEDED + required_next_action) — KHÔNG auto-đóng exposure, KHÔNG cho resolution khi còn gross; missing-step checker canh.

## 4. Transition BỊ CẤM
- RESOLVED → CLOSED trực tiếp (bắt buộc `ReviewRequested`→`ReviewCompleted`).
- RESOLVED/REVIEW_PENDING/CLOSED → EXPOSED (không reopen; late live-exposure → recovery-Case §6).
- EXPOSED → CLOSED/RESOLVED trực tiếp; CLOSED → bất kỳ.
- Tạo `CaseResolution` >1/Case; event compound đổi state; auto-đóng Case khi gross còn ≠0.
- Setup `{CONSUMED|EXPIRED|CANCELLED}→ACTIVE`.
- `RESOLUTION_PENDING→EXPOSED` với **episode khác** (đó là Case mới, không phải quay lại).
- Late correction KHÔNG lùi state (`ResolutionAdjustment` append-only).
> ⚠ Illegal-state KHÔNG BAO GIỜ từ chối world-fact. Mâu thuẫn terminal → integrity incident + recovery-Case, KHÔNG drop fact.

## 5. Cổng học + learning outcome
```
Mọi Case terminal: … → RESOLVED → REVIEW_PENDING → CLOSED   (không cạnh RESOLVED→CLOSED)
```
- `REVIEW_PENDING→CLOSED` cần `ReviewCompleted` (depth `LIGHT|FULL`).
- `learning_outcome = LESSON_APPROVED | NO_CHANGE | REJECTED | NEED_MORE_EVIDENCE`.
  - `LESSON_APPROVED` ⇒ `lesson_proposal_id` **+** (`lesson_application_ref` **HOẶC** `application_pending=true` + linked open-loop). *Approve ≠ áp dụng; lifecycle áp dụng = Phase 5.*
  - `REJECTED` ⇒ `rejected_proposal_ref`.
  - `NEED_MORE_EVIDENCE` ⇒ `follow_up_open_loop_id` bắt buộc.
  - `NO_CHANGE`/light-ack ⇒ không tạo LessonProposal giả.
- `review_due_at` bắt buộc (review-debt thấy được); aging projection → Phase 5/6.

## 6. Materialize & recovery từ world-fact (B4 + B5-review#4)
- **Ngoài mọi Case, episode đang mở:** `∅→EXPOSED` (§3), mint episode_id, integrity=UNPLANNED+DeviationEvent, idempotent theo `exposure_episode_id`.
- **Ngoài mọi Case, episode đã kín:** `∅→RESOLUTION_PENDING` (fill+close giữa 2 poll / reconciliation round-trip), integrity=UNPLANNED.
- **Manual cancel/modify không exposure không Case:** `∅→OPEN` ghi nhận.
- **Dedup/materialize theo `exposure_episode_id`** (1 episode nhiều fill nhiều world_fact_id → **1 Case**), KHÔNG dedup theo world_fact_id.
- **Sau khi Case terminal** mà world-fact trễ cho thấy live exposure: ghi fact + integrity incident + **recovery-Case** (∅→EXPOSED) link **`recovery_of_case_id`** (≠ follow_up — amended mảnh 3 H6) + health alert. KHÔNG reopen Case cũ.

## 7. SetupVersion sub-lifecycle
```
PROPOSED → ACTIVE → { CONSUMED | EXPIRED | CANCELLED }
```
- `TriggerObserved` = point-event, Setup **vẫn ACTIVE**.
- **`ACTIVE → CONSUMED` khi `ExposureObservedOpen`** (exposure thật mở) — KHÔNG phải khi `Decision(EXECUTE)`. Order reject/no-fill → Setup **còn ACTIVE** (còn hợp lệ). Chống double-execute = **Decision/Command idempotency**, không phải consume sớm.
- `NO_ACTION/DEFER/BLOCKED` không auto-terminal.
- **H2:** seal AnchorVersion mới ⇒ Setup dựa anchor cũ phải `CANCELLED` hoặc revalidate; `Decision(EXECUTE)` không ref Setup trên anchor superseded (trừ explicit override).

## 8. Máy phụ (skeleton — Phase 3–4)
- **AnchorVersion:** `CURRENT`/`SUPERSEDED` (derived); `AnchorVersionSuperseded`=Case self-transition.
- **Order (SCRIPTED):** `REQUESTED→SENT→{ACKNOWLEDGED|REJECTED}` · `ACKNOWLEDGED→{PARTIALLY_FILLED|FILLED|CANCELLED}` · `PARTIALLY_FILLED→{PARTIALLY_FILLED|FILLED|CANCELLED_REMAINDER}`. MANUAL=point-fact. **Order SENT/ACKNOWLEDGED chưa fill ⇒ Case vẫn OPEN & Setup vẫn ACTIVE.**

## 9. Invariant 1-exposure-episode (B7)
> Một Case có **tối đa 1 `exposure_episode_id`**. Scale-in/partial-exit khi chưa flat OK; sau gross về 0 lần đầu, Case vào resolution. Vào lại (episode mới) = **Case mới** `follow_up_of_case_id`. Cộng invariant §1: ≤1 Case live/scope.
Escape hatch (deferred): tách 2 trục `case_workflow_state` × `exposure_state` (versioned) nếu cần campaign nhiều entry/1 thesis.

## 10. Neo LIVE — PPI 15/7
OPEN → seal Anchor v1 + 2 Setup ACTIVE → Decision pre-PPI NO_ACTION (OPEN). Sau PPI: bear `TriggerObserved`(ACTIVE) → Decision EXECUTE → order SENT (Case **vẫn OPEN**, Setup **vẫn ACTIVE**) → **fill 4062, gross≠0** → `ExposureObservedOpen` → EXPOSED, mint episode, **Setup→CONSUMED**, bull-invalidation CANCELLED. SL-BE → `ExposureObservedFlat` → RESOLUTION_PENDING → reconcile → `ResolutionFinalized`→RESOLVED→`ReviewRequested`→REVIEW_PENDING→`ReviewCompleted`→CLOSED(learning_outcome). *Reconcile lộ chưa-flat cùng episode → `ExposureStillOpenObserved`→EXPOSED lại.*

## 11. Self-check system-design (honest)
Reality-first + **fact-identity** (mọi fact route về đúng Case/episode/scope) · 1-event-1-transition (RESOLVED = crash checkpoint) · fail-safe (kẹt PENDING thấy được; deadline-khi-EXPOSED = termination-request không fake-close) · **exactly-once = YÊU CẦU mảnh 3** (unique `CaseResolution.case_id`, event dedup, episode dedup, sequence check — KHÔNG tự nhận đã giải) · feedback (REVIEW gate; NEED_MORE→open-loop; approve-lesson cần application-ref/pending) · prior-art (review-depth Phase 5).

## 12. Acceptance tests (14, +2 mới)
Giữ 14 test v2 (§13 cũ). **+15:** manual fill+close giữa 2 poll (episode kín) → `∅→RESOLUTION_PENDING`, không materialize EXPOSED sai. **+16:** 2 fill khác world_fact_id cùng episode → **1 Case** (dedup theo episode). **+ sửa test-4:** late-fill cùng episode → EXPOSED cùng Case; entry mới episode khác → Case mới (không nhầm hai ca).

## 13. Persist-plan — amend đồng thời mảnh 1 v2.2 (B5, tránh drift)
Khi mảnh 2 APPROVED, cùng một lần ghi:
- `system_contracts.md` §7 CaseResolution: skip-PENDING rule = **chỉ counterfactual/no-exposure skip; Case từng-exposed LUÔN qua RESOLUTION_PENDING**.
- terminal enum **`LEARNED/CLOSED` → `CLOSED` + `learning_outcome`** (mọi chỗ: §4/§11 mảnh 1).
- §11 deferred mảnh 1: cập nhật theo state machine v3.
- Thêm `exposure_scope` + `exposure_episode_id` vào field Case (mảnh 1 §4) — object-model amendment nhỏ.
- Append MẢNH 2 v3 vào contract; roadmap §4/§10 + memory mirror.

## 14. Deferred
Event schema/tên + dedup/sequence/unique-constraint + episode-derivation từ fill lineage (mảnh 3) · quyền transition + resolve lesson (mảnh 4) · order/fill + reconcile mechanics (Phase 3–4) · review depth + aging + lesson-application lifecycle (Phase 5/6).

---

## MẢNH 3/5 — EVENT CONTRACT (v3, minimal-canonical)

**Ngày:** 2026-07-16 · Neo mảnh 1 v2.2 + mảnh 2 v3. **Status:** v3 — gộp review #7 (6 blocker + 6 finding) **theo kỷ luật minimal-first (D11)**: khóa mọi *invariant* đúng, đánh dấu **LIVE** (path sống) vs **SR** (schema-ready, defer machinery) cho phần vượt envelope thật (NETTING 1-vị-thế, thực thi tay, 1 writer, $200).

### 0. Envelope thật (căn cứ cho LIVE vs SR)
1 account · BingX GOLD-USDT **NETTING one-way** · 1 vị thế/lần · thực thi **TAY** · **1 writer/1 máy** · vài lệnh/tuần.

## 1. Ba thành phần (B1) — tách saga khỏi projection [LIVE]
```
Producer → Durable inbox (H5) → ScopeWriter (raw fact durable, dedup/conflict)
  → ScopeReducer   = PURE projection (inventory, ordering, episode candidates) — KHÔNG side-effect
  → EpisodeRouter  = idempotent PROCESS-MANAGER/SAGA (side-effecting)
       → materialize Case theo materialization_key
       → phát WorldFactAllocation event(s)
  → CaseReducer    = PURE projection (dereference raw facts)
  → Outbox / missing-step checker
```
**3 loại state KHÔNG trộn:** (1) scope projection = broker truth + episode candidate · (2) routing allocation = fact/qty/cost thuộc Case nào, provisional/final · (3) case lifecycle projection.
**Sửa từ v2:** "Router = projection idempotent" → **SAI**; Router là **saga** (append event, phải idempotent bằng key persisted, KHÔNG replay mù). Projection thuần chỉ đọc→view rebuildable, KHÔNG append.

## 2. Materialization key (B1) [LIVE]
`materialization_key = hash(exposure_scope_id, exposure_episode_id, case_role)`. Chốt cơ chế: **case_id derive deterministic từ materialization_key** (đơn giản hơn, hợp 1-writer) — HOẶC writer enforce global-unique dưới lock. `CaseOpened/CaseMaterialized.payload` LƯU `materialization_key + causation raw_event_id`. Crash sau CaseOpened trước fact-link → EpisodeRouter re-find đúng Case bằng key (không dựa index cache).

## 3. Allocation thay link đơn (B2+B3) [model=LIVE · reversal-split=SR]
`WorldFactAllocatedToCase { raw_event_id, allocation_id, case_id, episode_id, role, allocated_qty, allocated_cost?, position_before/after_ref, allocation_status: PROVISIONAL|FINAL }`.
`WorldFactAllocationCorrected { supersedes_allocation_id, new_case_id/episode_id, reason }`.
- **role = OPEN|INCREASE|REDUCE|CLOSE|COST|RECONCILE** [LIVE] · **REVERSAL_OPEN** [SR — NETTING không sinh; giữ schema].
- **Invariant:** Σ(allocated_qty/cost của 1 raw fact) = canonical fact total, trừ phần đánh dấu `UNALLOCATED/open-loop`.
- **PROVISIONAL/FINAL gate** [LIVE]: allocation `PROVISIONAL` tới reconciliation watermark; **`ResolutionFinalized` chỉ khi mọi allocation ảnh hưởng episode = FINAL** (hoặc accepted-risk override rõ).
- **Correction machinery** [SR]: split/merge-rebuild phức tạp — Phase-1 chỉ **ghi `WorldFactAllocationCorrected` + incident/recovery**, không dựng máy re-route tự động; sau CaseResolution → `ResolutionAdjustment`+incident, KHÔNG rewrite terminal.

## 4. Operational vs Reconciled — không viết lại quá khứ (B4) [nguyên tắc=LIVE · dual-machinery=SR]
- **Nguyên tắc khóa now:** `operational_history` (điều system BIẾT + ĐÃ LÀM theo ingest order) **KHÔNG rewrite**; correction cập nhật `reconciled_truth` + current safety-state.
- Trước resolution: router phát allocation/compensation rõ. Sau resolution: `ResolutionAdjustment`+incident/recovery; **KHÔNG** biến control-history thành "chưa từng hợp lệ".
- **Review phải xem được cả `as_recorded` và `as_reconciled` khi khác nhau** [LIVE — chỉ cần 2 view đọc, rẻ].
- Dual-projection lưu-song-song đầy đủ [SR]: Phase-1 đủ khi giữ ledger immutable + derive `as_reconciled` on-demand; không cần 2 store vật lý.

## 5. Canonical stream = authority, index = cache (B5) [LIVE]
- **Canonical stream state là authority** cho uniqueness; index chỉ tăng tốc. Index missing/stale → writer **scan/rebuild stream liên quan trước khi accept**. Check-invariant + append trong **cùng writer critical section**.
- Same dedup-key + same payload-hash → return existing/no-op. **Same key + khác payload-hash → `IDEMPOTENCY_CONFLICT` + quarantine/alert, TUYỆT ĐỐI không silent no-op** (áp cả broker fact cùng source-id khác payload = source correction, không phải duplicate).

## 6. Finalize gate = reconciliation checkpoint (B6) [LIVE, rút gọn cho manual]
Thêm vào world-fact: `source_stream_id`, `source_sequence/source_position_version`, `observed_high_watermark`, `gap_status = COMPLETE|GAP_DETECTED|UNKNOWN`.
`ResolutionFinalized` guard ref **`reconciliation_checkpoint_id`** (watermark/snapshot cursor) với `gap_status=COMPLETE` HOẶC accepted-risk override.
**[LIVE rút gọn]:** thực thi tay + source không sequence đáng tin → **authoritative account snapshot tại checkpoint = bằng chứng completeness** (reviewer đồng ý). Máy dò-gap source-stream [SR] khi có feed streaming thật.

## 7. Findings [phần lớn LIVE, cheap]
- **H1 [LIVE]:** bỏ chữ "nếu" — chốt: AnchorVersion/SetupVersion **full trong `AnchorSealed/SetupSealed` payload** (đơn giản nhất ở scale này); lifecycle chỉ hiệu lực sau event commit.
- **H2 [LIVE]:** snapshot/projection mang `projection_name + reducer_version + last_stream_sequence/source_watermark`; giữ reducer cũ hoặc upcaster để replay ledger cũ (D11). KHÔNG ghi reducer_version vào raw fact.
- **H3 [LIVE]:** snapshot invalidation theo **`case_stream_sequence` + `scope_stream_watermark` + allocation/correction version** (không chỉ case sequence).
- **H4 [LIVE=OS-lock · fencing=SR]:** 1 writer/1 máy → **OS exclusive lock**; time-lease+fencing-token = SR (khi nào chạy nhiều máy).
- **H5 [LIVE]:** durable inbox là **thành phần thật** trong topology; manual observation không upstream-replay → **durable local inbox bắt buộc**; disk full → alert + **block ACK**, không giữ RAM.
- **H6 [LIVE — amend mảnh 2 NGAY]:** thêm `recovery_of_case_id` (tách khỏi `follow_up_of_case_id`) vào mảnh 2 lúc persist, kèm amendment-marker — không để 2 semantic cùng tồn tại.

## 8. Store topology (D10 no-DB) [LIVE]
```
ledger/ scopes/<scope>.jsonl · cases/<case>.jsonl · system/audit_rejections.jsonl · system/inbox/ · system/heartbeat.jsonl · snapshots/ · indexes/
```
1 writer + OS exclusive lock; framing+checksum, flush+fsync trước ACK; startup quarantine **chỉ corrupt tail**; `CommandRequested` durable-ACK **trước** side-effect. Claim = **effectively-once + reconciliation** (không exactly-once); `supports_idempotent_client_order_id = VERIFIED|NOT_SUPPORTED|UNKNOWN` per venue — **CHƯA verify BingX** → mặc định `UNKNOWN` = reconcile-trước-retry + chấp nhận residual risk.

## 9. DEFERRED-machinery register (SR — build khi scale/feed đòi, KHÔNG Phase-1)
reversal-split-2-Case · allocation auto-re-route/merge-rebuild · dual-projection lưu-song-song vật lý · source-stream gap-detection máy · time-lease fencing-token · multi-writer/multi-venue. *Mỗi cái schema-ready (field/event tên đã đặt), impl hoãn — strangler-fig.*

## 10. Reconcile mảnh 1/2 (persist-time amend)
Mảnh 1: command dedup scope = account/risk_scope/venue (giữ). Mảnh 2: map transition-label←raw-event; `case_id=null` chỉ scope/system stream; **thêm `recovery_of_case_id`** (H6). Không lật logic mảnh trước.

## 11. Acceptance tests (LIVE subset — 15 test review, đánh dấu SR)
LIVE: crash-sau-CaseOpened→re-find 1 Case · 2 router/replay→1 Case (materialization_key) · same-key-diff-payload→conflict-alert · ledger có ResolutionFinalized index-mất→rebuild không tạo resolution#2 · gap trước resolution→không finalize, checkpoint-complete→finalize · orphan-fill durable trước Case, crash trước route→1 Case · correction VOID sau CLOSED→operational giữ nguyên, reconciled adjustment đúng · writer OS-lock chỉ 1 writer append · manual obs khi writer down→inbox→restart append 1 lần · artifact orphan không commit→vô hiệu · scope-correction invalidate Case snapshot dù case-seq không đổi.
SR (khi bật): reversal split A/B · allocation cũ supersede khi late-fact đổi boundary · time-lease split-brain fencing.

---
## Câu cần Mduc chốt (đây là quyết định của anh, không phải tôi tự quyết)
**Độ sâu spine — chọn 1:**
- **(A) v3 minimal-canonical [KHUYẾN NGHỊ]:** khóa mọi invariant đúng, build LIVE-path, defer SR-machinery. *Trade-off:* spine đúng + gọn + hợp North Star (spine vô hình, minimal-first); nếu sau này chạy streaming/multi-venue thì mở SR (đã schema-ready). Rủi ro: một số edge (reversal-trong-1-fill) chỉ có schema, chưa có máy — nhưng NETTING không sinh nó.
- **(B) v3 full:** build hết cả SR ngay. *Trade-off:* bọc thép mọi edge phân tán, đổi lấy nhiều tuần build cho spine của sổ $200/thực-thi-tay, trong khi **edge giao dịch thật vẫn chưa validate** — nghịch North Star.
- **(C) tạm dừng đào spine, hỏi lại North Star:** 7 vòng review đã đẩy contract rất sâu; có đáng tiếp không, hay chốt (A) rồi quay lại phần "operating workflow" mà rebuild sinh ra để giải?
