# Trade Review Rollup — tong hop HOC tu lenh that

> Co may tich luy note (phase4 muc 4b). Moi ~10 lenh hoac cuoi tuan. KHAC Nhom CAL (CAL do calibration huong cua AI; rollup do qua-trinh Mduc + edge phuong phap).

## Rollup #1 — 2026-07-13 (n=2 lenh, mau RAT nho -> chi emerging flag, KHONG Confirm)

**Mau:** BINGX-001 (+0.60R/+$6.35), BINGX-002 (+2.83R/+$32.91). 2/2 thang, tong +$39.26 net (+19.6% von $200).

**Tang NGUOI (bias_tags):**
- `leverage-override(200x-CROSS)` = **2/2** — Mduc LUON override guard sang 200x CROSS. Emerging: day la chuan thuc thi de-facto, khong phai ngoai le. -> can quyet: chinh thuc hoa (cap nhat guard) HOAC siet lai ky luat.
- Timing loi: `disposition-exit` (001, thoat non truoc TP1) + `FOMO-entry` (002, on-touch lan 2) — moi loai 1 lan, CHUA pattern, nhung ca 2 dau (entry som + exit som) deu la "thieu kien nhan o 2 dau lenh".

**Tang CHIEN LUOC (outcome_reason + process_grade):**
- 2/2 thang NHUNG **KHONG cay nao right-reason-win sach:** 001 bi cat R do thoat non; 002 = right-reason-win-**weak** (thang nho drift, khong phai momentum leg, entry-edge chua xac nhan). -> **Edge phuong phap CHUA duoc chung minh sach** du P&L dep. Canh bao: dung de 2/2 win update niem tin qua muc (n=2 + ca 2 co caveat).
- `process_grade`: B, B. Chua co cay A (lam dung hoan toan plan tuyen-bo). Ca 2 deu dinh deviation entry/exit + leverage.

**Tang THI TRUONG (regime_tag):**
- 2/2 deu `downtrend-range`. **Chua co du lieu regime khac** (trend, event-vol, uptrend). Edge hien chi "quan sat duoc" trong downtrend-range — KHONG suy ra regime khac.

**Tang VAT CHAT (reality_vs_plan):**
- Cost that: fee ~0.27-0.28/lenh, funding ~0 (hold <8h). Track A vs Track B khop tot (lenh nho, cost an it %). -> n=2 chua du thay placeholder 0.05R; tich tiep GOLD+BTC.

**VERDICT (n=2, KHONG Confirm gi):**
- Ket qua tot nhung **process co 2 lo hong lap (leverage-override + timing 2 dau) ma win dang che.** Uu tien phien sau: (1) ep cho nen M15 reject-confirm truoc khi entry; (2) quyet dut diem chuyen 200x-CROSS (chinh thuc hoa hay siet); (3) can lenh o regime KHAC de test edge ngoai downtrend-range.
- Dieu kien doc lai: sau ~8 lenh nua (du n~10) hoac khi co lenh regime khac.

### [Cap nhat 2026-07-13 14:55Z — sau ex-post BINGX-002]

**NANG flag: disposition-exit / "chot non truoc target" = 2/2 -> PATTERN CHINH (khong con 1-off).**
- BINGX-001: thoat 4075.2 truoc TP1 (4064.5) — cat R.
- BINGX-002: dong 4034.48 truoc TP 4024; ex-post gia thung TP + day D1 4021.72 xuong 4008 KEM volume spike (~40 phut SAU khi thoat) -> volume-break (tin hieu giu runner) den ngay sau exit.
-> Lo hong LON HON cua Mduc dang o phia THOAT (chot non), ro hon phia vao. Ca 2 lenh deu roi truoc target.

**QUY TAC rut ra (de xuat nap vao phase3 position management):** trong trend DA XAC NHAN, KHONG dong sach o target dau — **chot phan + de 1 runner nho + trail** theo cau truc, dac biet khi vua co **volume-break** (dau hieu momentum leg that). Ban-som-ne-bounce chi dung khi CHUA co tin hieu trend; trend da confirm thi de winner chay.

**Chong outcome-bias (giu ky luat):** quyet chot som cua CA 2 lenh EX-ANTE deu hop ly tren thong tin luc do — KHONG ha process_grade theo hindsight. Day la BIAS XU HUONG (thien chot-non), khong phai "2 quyet dinh sai". Sua bang quy tac pre-declared (runner + trail), khong bang tu trach.

**Diem manh xac nhan them:** huong D1-downtrend dung o CA 2 lenh (002 gia xuyen TP tiep tuc voi volume) -> tang DOC HUONG (Tang 3) dang tot; NUT THAT la TIMING vao/ra, khong phai doc huong. => Uu tien cai tien = ky luat entry (cho reject-confirm) + exit (runner+trail), khong phai doc huong.


### [Cap nhat 2026-07-13 15:00Z — framing correction]
Dong "QUY TAC rut ra: chot phan + de runner + trail" o tren de bi doc thanh CONG THUC exit — ma phase3 da Reject loai rule co hoc do (Z2/Z3/Z4, gom ca chot-1-phan/trailing). SUA framing: bai hoc 001/002 nap vao **phase3 muc 1b** duoi dang DEBIAS (bang chung disposition 2/2 tren chinh Mduc + cau hoi tu van sac hon), KHONG phai rule "de X% runner". Quyet dinh exit van cua Mduc; sua bang NHAN THUC, khong bang cong thuc.
### [Bayesian layer — trade_review_bayes.py] n=2 (W=2 L=0), prior Beta(1,1)
- **Posterior win-rate:** mean **0.75**, 90% CI **[0.37, 0.98]** — CI RONG = chua ket luan duoc gi (dung nhu ky vong o n nho).
- P(win-rate > 0.5) = 88% — 'co ve tot hon coin flip' nhung KHONG phai bang chung edge.
- Mean R quan sat = +1.72R (n=2). O n nay KHONG tinh CI expectancy dang tin (2 diem) — de danh khi n lon.
- Theo regime: {'downtrend-range': '2W/0L'}
- **DIEN GIAI:** 2/2 thang tho -> nhung posterior noi rang khoang tin cay win-rate that su van trai rong; dung update niem tin 'co edge' tren n=2. win-rate != edge; can expectancy R-based khi n~30+.
