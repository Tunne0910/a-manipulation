# Review Phase 1 · Mảnh 1/5 — Object Model (VÒNG 2)

**Ngày:** 2026-07-16
**Đối tượng:** proposal **v2** (7 core object).
**Verdict:** `APPROVE WITH AMENDMENTS` → sinh ra **v2.1**.
**Provenance:** review ngoài (AI reviewer), Mduc route vào; Cowork thẩm định + fold. Bản ghi verbatim để giữ trail v1→v2→v2.1→v2.2. *(Các ref dòng gốc trỏ attachment cục bộ của reviewer đã lược, giữ nội dung.)*

---

**Kết luận:** v2.1 [v2] tốt hơn rất nhiều và đã xử lý đúng cả 6 blocker cũ. Kiến trúc lõi hiện đã hợp lý. Chỉ duyệt ở mức `APPROVE WITH AMENDMENTS`. Nên bổ sung 5 invariant còn thiếu trước khi tuyên bố `CLEAR` và thiết kế state machine.

## Findings

### 1. Manual path mâu thuẫn với persist-before-side-effect
Contract quy định mọi `ActionCommand` được persist trước side effect, nhưng ví dụ lại dùng `path=MANUAL` và có thể ghi sau thao tác thực tế. Với thao tác thủ công ngoài system, không thể đảm bảo persist trước hoặc chống double-action bằng idempotency key.

Nên tách:
```
ActionCommand
  chỉ dùng khi đã persist trước action
ExternalActionObserved
  dùng cho manual action được ghi nhận post-hoc
  có occurred_at, recorded_at, integrity_warning
```
Hoặc tối thiểu thêm `recording_mode=PRE_ACTION|POST_HOC`, nhưng không được tuyên bố idempotency guarantee cho `POST_HOC`.

### 2. Thiếu invariant nối Setup → Guard → Decision → Command
Các object đã tách đúng nhưng chưa khóa sự nhất quán giữa chúng. Cần thêm:
```
EXECUTE → ref_setup_version_id bắt buộc
SCRIPTED + guard BLOCK → Decision phải BLOCKED
MANUAL + guard BLOCK → chỉ EXECUTE nếu có override_id
ActionCommand intent/params phải khớp SetupVersion
Sai khác → bắt buộc Override/Deviation event
```
`guard_verdict` cũng cần `NOT_RUN`, vì ví dụ NO_ACTION đang dùng "guard n/a". Tốt hơn là Decision trỏ `guard_evaluation_id`, trong đó có policy version, kết quả từng control và enforcement mode. Đây là invariant quan trọng nhất để system thực sự bắt deviation, thay vì chỉ liên kết object cho đẹp.

### 3. Case boundary vẫn có một mâu thuẫn nhỏ
Contract nói: AnchorVersion mới được tạo khi thesis thay đổi lúc Case còn mở; nhưng khác governing thesis/invalidation thì phải tách Case. Hai rule này cần ranh giới materiality rõ ràng. Nên chốt:
```
Refinement cùng falsifiable question + terminal window
→ AnchorVersion mới trong cùng Case
Thay governing hypothesis, invalidation hoặc evaluation window
→ supersede/close Case và mở Case mới
```
Đồng thời thêm `evaluation_deadline_utc` vào Case và coi `terminal_condition` là immutable.

### 4. CaseResolution immutable chưa xử lý late report
Contract cho phép nhiều ExecutionReport nhưng chỉ có một CaseResolution không sửa sau finalize. Nếu fee, funding hoặc broker reconciliation đến muộn sau finalize thì không có đường sửa trung thực. Chọn một trong hai:
```
RESOLUTION_PENDING → reconcile complete → tạo một CaseResolution immutable
```
Hoặc:
```
CaseResolutionVersion / ResolutionAdjustment / supersedes_resolution_id
```
Với quy mô hiện tại, phương án đầu đơn giản hơn. Late correction hiếm thì dùng `ResolutionAdjustment` append-only.

### 5. Track A/B đang dùng risk/equity số ít dù Case có nhiều action
`equity_at_decision`, `initial_risk_usd`, `actual_risk_usd` không rõ thuộc Decision nào nếu Case có nhiều entry/partial exit/modify. Nên lưu risk context trên từng exposure-changing Decision hoặc ActionCommand:
```
equity_at_decision + requested_risk_usd + approved_risk_usd + risk_basis_version
```
CaseResolution chỉ aggregate qua `risk_leg_refs[]` hoặc `decision_risk_refs[]`. Như vậy R mới tái lập được khi có nhiều leg.

## Đồng bộ source of truth
Attachment nói D3 đã ratify, nhưng roadmap trên disk vẫn giữ wording cũ "outcome → Anchor vN+1" và vẫn nói khoảng 5 core object. Khi duyệt v2, cần **atomically** cập nhật: D3 mới · Phase 1 từ ~5 thành 7 core · Current position · Link tới canonical contracts file. Nếu không, source-of-truth drift sẽ xuất hiện ngay trong chính đợt rebuild chống drift.

## Verdict cuối
Bản v2 đã đủ đúng về kiến trúc, không cần thiết kế lại. Chỉ cần amendment **v2.1** gồm:
1. Manual post-hoc semantics.
2. Cross-object guard/override/deviation invariants.
3. Ranh giới Anchor revision và new Case.
4. Resolution pending/adjustment.
5. Risk context theo từng decision leg.
6. Đồng bộ roadmap.

Sau các amendment này, có thể chuyển sang state machine. Riêng câu "Review/Lesson không bypass" hiện mới là contract placeholder vì Phase 5 chưa build; **state machine mảnh 2 phải có đường `RESOLVED → REVIEW_PENDING → LEARNED/CLOSED`** để biến nó thành invariant thật.
