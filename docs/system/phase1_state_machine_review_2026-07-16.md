# REVIEW PHASE 1 - MANH 2/5: STATE MACHINE LOI

**Ngay review:** 2026-07-16  
**Pham vi:** review draft v1 cua Claude, doi chieu `system_contracts.md` manh 1 v2.2 va `system_rebuild_roadmap.md`.  
**Ket luan:** **CHUA APPROVE - can draft v2 truoc khi append vao canonical contract.**

Draft da di dung huong o ba diem lon: `NO_ACTION` la Decision chu khong phai state; world-fact UNPLANNED khong bi tu choi; va Case khong duoc terminal neu chua qua review. Tuy nhien may hien tai con cac lo hong co the lam an exposure that bi an, reducer khong deterministic sau crash, hoac state terminal mang sai ngu nghia.

---

## 1. Cac blocker phai sua

### B1 - Mot transition dang bi kich boi boi nhieu event, con mot event lai bi dung cho hai transition

**Vi tri draft:** T6, T8, T9, T10, T11.

- T6 dung `ExposureClosed + ResolutionFinalized` cho mot canh.
- T8 dung `ReconcileComplete -> ResolutionFinalized`.
- T9 lai dung chinh `ResolutionFinalized` de di tiep `RESOLVED -> REVIEW_PENDING`.
- T10/T11 dung `ReviewRecorded + LessonResolved` cho mot canh.

Trong event-sourced reducer, can quy uoc ro: **moi event da append chi tao mot transition xac dinh**. Neu `ResolutionFinalized` vua dua Case vao `RESOLVED`, vua tu dong dua tiep sang `REVIEW_PENDING`, thi `RESOLVED` khong phai state ben co the quan sat. Neu crash giua hai side effect, replay co the cho ket qua khac nhau tuy implementation.

**Sua bat buoc:**

1. `ResolutionFinalized`: `RESOLUTION_PENDING -> RESOLVED`, hoac `OPEN -> RESOLVED` voi counterfactual no-exposure.
2. `ReviewRequested`: `RESOLVED -> REVIEW_PENDING`. Day la event thu hai, idempotent, do orchestrator phat.
3. Neu crash sau `ResolutionFinalized` ma truoc `ReviewRequested`, missing-step checker nhin thay Case ket o `RESOLVED` va retry. Day chinh la ly do hop le de giu state `RESOLVED`.
4. `ReviewCompleted`: mot event duy nhat dua `REVIEW_PENDING -> CLOSED`, voi guard kiem tra Review va learning outcome.

Khong nen mo ta hai event bang dau `+` hay `->` trong cot trigger. Cac event trung gian co the la self-transition, nhung event nao thuc su doi state phai duoc neu duy nhat.

### B2 - `LEARNED` va `CLOSED` khong phai hai lifecycle state loai tru nhau

**Vi tri draft:** bang state §2, T10/T11, cau hoi chot so 1.

Mot Case da hoc duoc bai hoc van dong thoi la mot Case da dong. `LEARNED` la **ket qua cua review**, khong phai mot giai doan lifecycle khac `CLOSED`. Tach hai terminal state se gay state explosion ve sau (`CLOSED_WITH_OVERRIDE`, `CLOSED_NEED_MORE`, v.v.) va lam query lifecycle kho hon.

**De xuat chot:** chi co **mot terminal state `CLOSED`**. Luu ket qua o Review/closure projection:

```text
learning_outcome = LESSON_APPROVED | NO_CHANGE | REJECTED | NEED_MORE_EVIDENCE
lesson_proposal_id = required khi LESSON_APPROVED
follow_up_open_loop_id = required khi NEED_MORE_EVIDENCE
```

UI van co the hien badge `LEARNED` de thay nhanh, nhung badge la projection, khong phai Case state.

### B3 - Draft dang dong nhat Decision EXECUTE voi exposure that

**Vi tri draft:** dinh nghia `EXPOSED`, T3.

`Decision(EXECUTE)`, `ActionCommand(SENT)` hay order `ACCEPTED` **chua tao exposure**. Chi Fill/position reconciliation/world-fact cho thay quantity khac 0 moi duoc dua Case sang `EXPOSED`. Neu lenh bi reject, cancel hoac khong fill, Case phai van `OPEN`.

**Sua bat buoc:** guard T3 phai dua tren broker/account truth:

```text
aggregate_live_exposure(case risk scope) != 0
```

Event co the ten tam la `ExposureObservedOpen`; schema chuan de manh 3. Decision chi la causation/reference, khong phai bang chung exposure.

### B4 - Cam `RESOLUTION_PENDING -> EXPOSED` vi pham nguyen tac reality-first

**Vi tri draft:** illegal transition §4.

Trong luc reconcile, broker co the cho thay lenh close chi partial-fill, fill den tre, hoac position thuc ra chua flat. Day khong phai "mo exposure moi"; day la **sua mot nhan dinh flat sai**. Neu may cam quay lai `EXPOSED`, system se an vi the that, trai thang P-H: world-fact luon phai duoc ghi va reality precedes design.

**Sua bat buoc:** cho phep:

```text
RESOLUTION_PENDING -> EXPOSED
on ExposureStillOpenObserved
guard: reconciled live exposure != 0 and CaseResolution chua finalize
```

Sau khi Case da `RESOLVED`, `REVIEW_PENDING` hoac `CLOSED`, khong reopen lich su. Neu world-fact tre cho thay live exposure, van phai ghi fact, bat integrity incident va materialize mot **recovery Case** lien ket voi Case cu. Illegal state khong bao gio duoc dung de tu choi world-fact.

### B5 - Thieu duong materialize Case khi world-fact xuat hien ngoai moi Case

**Vi tri draft:** T1 chi `empty -> OPEN`; T3 chi `OPEN -> EXPOSED`.

Mảnh 1 v2.2 da chot: action ngoai moi ke hoach phai materialize Case moi, khong de `case_id=null`. Draft chua mo ta cach mot Fill/ExternalActionObserved den khi chua co Case se vao may.

**Sua bat buoc:** manh 2 phai khoa mot trong hai contract sau:

- `empty -> EXPOSED` bang event `CaseMaterializedFromWorldFact`; hoac
- mot handler atomic/idempotent append `CaseOpened` roi world-fact, reducer di `empty -> OPEN -> EXPOSED`.

Phuong an mot event materialization de an toan hon voi crash. Ten/schema chi tiet co the de manh 3, nhung duong lifecycle khong duoc defer.

### B6 - `TRIGGERED` khong nen la terminal state cua Setup

**Vi tri draft:** §7.

Trigger la mot quan sat, khong phai ket thuc setup. Sau `TriggerObserved`, operator co the `DEFER`, `NO_ACTION`, bi `BLOCKED`, order bi reject, hoac trigger xuat hien lai trong thoi han. Neu `TRIGGERED` terminal ngay, setup khong con cach tiep tuc hop le; neu cho no quay `ACTIVE` thi lai vi pham rule "khong un-terminal".

**De xuat gon nhat:**

```text
PROPOSED -> ACTIVE -> {CONSUMED | EXPIRED | CANCELLED}
```

- `TriggerObserved` la point-event; Setup van `ACTIVE`.
- `Decision(EXECUTE)` co the `ACTIVE -> CONSUMED` de ngan execute lap.
- `NO_ACTION/DEFER/BLOCKED` khong tu dong terminal; operator cancel, expiry, hoac tao SetupVersion moi neu noi dung thay doi.

Neu Claude muon giu `TRIGGERED`, no phai la **nonterminal** va can dinh nghia ro `TRIGGERED -> CONSUMED/ACTIVE/CANCELLED/EXPIRED`. Khong duoc de `TRIGGERED` terminal nhu draft v1.

### B7 - Chua chot mot Case co duoc co nhieu exposure episode hay khong

May hien tai ngam dinh: Case flat sau mot exposure la di resolution va khong bao gio expose lai. Tuy nhien mảnh 1 chi chot `1 Case = 1 opportunity`, chua noi ro opportunity do cho phep mot hay nhieu lan vao-flat-vao lai.

**Can chot invariant ngay:**

> Mot Case chi co toi da mot exposure episode. Scale-in/partial-exit duoc phep khi chua flat; sau lan dau aggregate exposure ve 0, Case bat dau resolution. Moi co hoi vao lai la Case moi `follow_up_of_case_id`.

Day la phuong an khuyen nghi cho v1 vi don gian, audit ro va tranh gom nhieu decision episode vao mot Resolution. Neu khong chap nhan invariant nay, may mot chieu hien tai khong du; phai tach hai truc orthogonal: `case_workflow_state` va `exposure_state`.

---

## 2. Cac finding quan trong khac

### H1 - `Superseded` dang bi mo ho giua Anchor va Case

AnchorVersion moi trong cung falsifiable-question/window la refinement hop le, Case van `OPEN`. Vi vay event `Superseded` o T7 co the vo tinh dong Case khi chi AnchorVersion cu bi supersede.

Can dung ten co scope ro:

- `AnchorVersionSuperseded`: Case self-transition, xu ly setup phu thuoc.
- `CaseSuperseded`: Case co terminal reason va tao counterfactual resolution.
- Tuong tu, tach `SetupInvalidated`, `AnchorInvalidated`, `CaseInvalidated`.

Guard T7 cung phai giu dung mảnh 1: no exposure tung ton tai, khong con Setup song, va Case terminal condition/deadline da dat.

### H2 - Setup dua tren AnchorVersion cu co the con ACTIVE

Draft noi "anchor doi -> CANCELLED" nhung chua thanh cross-object invariant. Khi seal AnchorVersion moi, moi SetupVersion dua tren AnchorVersion cu phai:

1. `CANCELLED`, hoac
2. duoc revalidate ro rang va tao SetupVersion moi dua tren AnchorVersion current.

Khong cho `Decision(EXECUTE)` tham chieu SetupVersion dua tren AnchorVersion da superseded, tru khi co explicit override/deviation. Neu khong, system co anchor versioning nhung van execute theo thesis cu.

### H3 - Nghia cua `OPEN` va guard T1 chua khop

Bang state noi `OPEN` vua "da framed" vua "dang frame", trong khi T1 khong yeu cau Anchor. Nen dinh nghia `OPEN` don thuan:

> Case da ton tai, chua co live exposure, chua bat dau resolution, chua terminal.

`FRAMING/READY/WATCHING` nen la readiness projection, khong can them lifecycle state. T1 phai co toi thieu `instrument_id`, `horizon`, `terminal_condition`, `evaluation_deadline_utc`; Case materialize tu world-fact co the dung gia tri fallback co provenance ro.

### H4 - Order skeleton coi `PARTIALLY_FILLED` nhu terminal

`PARTIALLY_FILLED` con co the nhan them fill, fill het, hoac cancel remainder. Skeleton an toan hon:

```text
REQUESTED -> SENT -> ACKNOWLEDGED | REJECTED
ACKNOWLEDGED -> PARTIALLY_FILLED | FILLED | CANCELLED
PARTIALLY_FILLED -> PARTIALLY_FILLED | FILLED | CANCELLED_REMAINDER
```

Chi tiet duoc defer, nhung skeleton trong contract khong nen khoa sai huong tu Phase 1.

### H5 - Claim exactly-once/idempotency dang manh hon nhung gi draft chung minh

"Replay cung event -> cung state" moi chi la deterministic reduction. No chua dam bao:

- event khong bi append trung;
- event order dung;
- moi Case chi co mot `CaseResolution`;
- side effect khong bi gui lai sau crash.

Can viet dung muc: state machine **yeu cau** unique constraint `CaseResolution.case_id`, event identity/dedup va optimistic sequence check o manh 3; chua duoc self-check la da giai quyet exactly-once.

### H6 - Review gate dung, nhung `LessonProposal` khong nen bat buoc cho moi Case

`REVIEW_PENDING` nen co nghia "cho Review hoan tat". LessonProposal chi bat buoc khi review de xuat lesson. Case `NO_CHANGE` hoac light-ack khong can tao object lesson gia de thoat cong.

Can them `review_due_at`/aging projection de review debt nhin thay duoc. `NEED_MORE_EVIDENCE` cho phep Case `CLOSED`, nhung phai tao linked open-loop/follow-up; neu khong, no chi la cach day viec dang do ra khoi man hinh.

---

## 3. State machine v2 de xuat

### 3.1 Case states

| State | Ban chat | Terminal |
|---|---|---:|
| `OPEN` | Case ton tai; khong live exposure; chua bat dau resolution | No |
| `EXPOSED` | Broker/account truth cho thay live exposure trong risk scope | No |
| `RESOLUTION_PENDING` | Da quan sat flat/terminal intent, dang reconcile va chua co CaseResolution | No |
| `RESOLVED` | CaseResolution da finalize dung mot lan; cho routing sang review | No |
| `REVIEW_PENDING` | Cho Review hoan tat; LessonProposal co dieu kien | No |
| `CLOSED` | ReviewCompleted da ghi; lich su immutable | Yes |

`LEARNED` la projection/badge tu `learning_outcome=LESSON_APPROVED`.

### 3.2 Transition toi thieu

| From -> To | Event duy nhat | Guard chinh |
|---|---|---|
| `empty -> OPEN` | `CaseOpened` | identity + scope + deadline hop le |
| `empty -> EXPOSED` | `CaseMaterializedFromWorldFact` | world-fact cho thay live exposure |
| `OPEN -> OPEN` | control/event khong tao exposure | Case boundary van giu nguyen |
| `OPEN -> EXPOSED` | `ExposureObservedOpen` | reconciled exposure != 0 |
| `EXPOSED -> EXPOSED` | `ExposureObservedChanged` | exposure van != 0 |
| `EXPOSED -> RESOLUTION_PENDING` | `ExposureObservedFlat` | exposure = 0; CaseResolution chua co |
| `RESOLUTION_PENDING -> EXPOSED` | `ExposureStillOpenObserved` | reconciliation cho thay exposure != 0 |
| `RESOLUTION_PENDING -> RESOLVED` | `ResolutionFinalized` | flat + reconciliation policy dat + unique CaseResolution |
| `OPEN -> RESOLVED` | `CounterfactualResolutionFinalized` | chua tung exposed + terminal condition dat + khong live setup |
| `RESOLVED -> REVIEW_PENDING` | `ReviewRequested` | idempotent; bat buoc |
| `REVIEW_PENDING -> CLOSED` | `ReviewCompleted` | Review hop le; outcome-specific refs day du |

Voi close sach, Case van di qua `RESOLUTION_PENDING`, nhung orchestrator co the phat `ResolutionFinalized` ngay sau do. UI co the an state ton tai vai mili-giay. No-action/counterfactual van duoc di thang `OPEN -> RESOLVED`, dung mảnh 1 v2.2.

### 3.3 Termination khi Case dang EXPOSED

Expiry/invalidation/supersession khong duoc bi bo qua khi co exposure. Can event self-transition nhu `CaseTerminationRequested`:

```text
EXPOSED -> EXPOSED
required_next_action = reconcile/exit decision
termination_reason = EXPIRED | INVALIDATED | SUPERSEDED
```

No khong tu dong dong exposure va cung khong cho phep Case resolution khi exposure con song. Health/missing-step checker phai nhin thay termination request qua han.

---

## 4. Tra loi 3 cau Claude xin chot

### Cau 1 - Hai terminal `LEARNED/CLOSED` hay mot `CLOSED`?

**Chot mot `CLOSED` + `learning_outcome`.** `LEARNED` la semantic outcome, khong phai lifecycle phase. Visibility giai quyet bang projection/badge, khong nen lam phinh state machine.

### Cau 2 - Review co bat buoc, depth do operator chon?

**Dong y co dieu kien.** Moi Case phai co `ReviewCompleted`; depth co the `LIGHT|FULL`. Can minimal schema cho LIGHT, `review_due_at`, va `NEED_MORE_EVIDENCE` bat buoc tao linked open-loop. Khong bat buoc LessonProposal khi outcome la `NO_CHANGE`.

### Cau 3 - Chi vao `RESOLUTION_PENDING` khi con open-fact?

**Khong dong y hoan toan.** Voi Case da tung co exposure, nen luon qua `RESOLUTION_PENDING` de co mot reconciliation gate duy nhat; close sach co the auto-finalize ngay nen khong tao friction cho user. Chi Case counterfactual/no-exposure moi skip PENDING va di thang `OPEN -> RESOLVED`.

Ly do: neu T6 cho phep `ExposureClosed + ResolutionFinalized` trong mot canh, contract phai giai quyet compound event/atomicity; loi partial-fill den tre cung de bi bo sot. Mot gate thong nhat an toan va de replay hon.

---

## 5. Acceptance tests bat buoc truoc khi approve v2

1. `Decision(EXECUTE)` nhung khong co fill: Case van `OPEN`.
2. Order `ACCEPTED` nhung chua fill: Case van `OPEN`.
3. Manual fill ngoai moi Case: world-fact duoc ghi va Case materialize thang `EXPOSED`.
4. Close report bao flat, sau do reconcile thay partial position: `RESOLUTION_PENDING -> EXPOSED`.
5. Replay `ResolutionFinalized` khong tao CaseResolution thu hai.
6. Crash sau `ResolutionFinalized`, truoc `ReviewRequested`: Case o `RESOLVED`; missing-step retry dua sang `REVIEW_PENDING`.
7. Case khong the `CLOSED` neu chua co `ReviewCompleted`.
8. `NEED_MORE_EVIDENCE` khong close neu thieu linked open-loop.
9. `TriggerObserved` + `DEFER` khong lam Setup bi terminal vo ly.
10. AnchorVersion moi khong de Setup cu ACTIVE ma van EXECUTE im lang.
11. Case da terminal nhan late world-fact van ghi duoc fact; live exposure tao recovery Case + health alert, khong reopen lich su.
12. Case no-action het deadline tao counterfactual CaseResolution, qua review, roi `CLOSED`.
13. Case EXPOSED qua deadline tao termination-request/open-loop, khong tu dong gia-closed.
14. Partial fill lap nhieu lan khong bi coi la order terminal cho toi khi FILLED/cancel remainder.

---

## 6. Verdict gui Claude

**Draft v1 dung huong nhung chua du an toan de lam canonical.** Can Claude sua thanh v2 voi bon thay doi kien truc chinh:

1. Mot event doi mot state; tach `ResolutionFinalized`, `ReviewRequested`, `ReviewCompleted`.
2. Gop terminal ve `CLOSED`; `LEARNED` thanh learning outcome/projection.
3. Reality-first: exposure chi tu world-fact; cho `RESOLUTION_PENDING -> EXPOSED`; co duong materialize/recovery Case.
4. Bo `TRIGGERED` terminal; khoa invariant mot exposure episode moi Case hoac thiet ke hai truc state ro rang.

Sau khi sua cac blocker va 14 acceptance test co ket qua mong doi ro, manh 2 co the approve de sang manh 3 event contract.
