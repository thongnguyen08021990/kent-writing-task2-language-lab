# Remaining issues — Language Lab academic-v2

Status at HT-06 final integration shape A+B (2026-12-24 night) on `fix/language-lab-academic-v2`: base `44e37d2`; shape A 27 role diffs (26 complement incl. de148/de33/de29 + de91 purpose adverbial, movable diff vs HEAD 0) + Nam shape B (de71/de79/de85/de113 tight relabels, de66 PP/subject split, de35 x3 main_clause; negatives 4 fixtures/6 corpus copies unchanged) integrated, B derivation hand-placed after A (signatures disjoint). Pins recount exact: movable 5743, precedence 18976, forms 5914+5986+3655, assembly parts 8588. `node check.js` exit 0 read to end (621 lines, finalfixA 27 + finalfix-nam-b guards OK, C32 mutations 42/42); UI QA 390/1440 exit 0; pin -1 mutations 5/5 rejected. Committed/pushed to PR #1 branch in this commit. Gate NOT claimed until Bright final sample (60 Tab3 seed 20261227 + 24 alt seed 20261228, exclude confirm15 84 IDs) is 0 blocking; 51 HT-08 minor remain accepted per blocking-only gate. NOT merged/deployed; merge/deploy needs separate Owner approval.

Status at HT-08 9-blocking integration (2026-12-24 night) on `fix/language-lab-academic-v2`: base `906ac2d`; Nam BAN-SUA-9-BLOCKING-HT08.md received via Clark 19:49 and integrated B1-B9 (de144-2026 conclusion cap-only scope synced source/overlay/tab3/tab4; mainstream pos, food-security/cross-intercultural/attract-attention/risk-assessment cond, viable gloss, shared-preference cond+example, retrain [I, T]), fragments synced, named ht08-9blocking guards in check.js. Pins recount exact: movable 5745, precedence 18975, forms 5916+5988+3657, assembly parts 8588. Gate NOT claimed until Bright final sample (60 Tab3 seed 20261227 + 24 alt seed 20261228, exclude confirm15 84 IDs) is 0 blocking. 51 HT-08 minor remain recorded in Nam audit, accepted per blocking-only gate. NOT merged/deployed; merge/deploy needs separate Owner approval.

Status at confirm15fix+HT-08 integration (2026-12-24 evening) on `fix/language-lab-academic-v2`: base `0128869`; Bright confirm15 3 blocking/17 minor/64 clean. Integrated slice A (179 obligatory infinitive complements relabelled complement, movable removed, 23 true purpose kept, guards 15+9), slice B (de38-2025 consequence rewritten source-only, corpus scan 1 blocking only), Nam HT-08 corpus scan 26 confirmed new (layer1 9 conclusions rewritten+synced, layer3 7 near-synonym cond, layer4 10 gloss/POS/example; candidates 140/434/652/251). `node check.js` exit 0 read to end (confirm15A guards OK, C27 accepted 1379/bad 0, C32 mutations rejected in-check), UI QA 390/1440 exit 0. Pins recount exact: movable 5744, precedence 18976, forms 5915+5987+3657, assembly parts 8588, frame slots 23638, chips 2935, altOrdersChecked 2377. OPEN: Nam file BAN-SUA-9-BLOCKING-HT08.md (fixes for the 9 sampled HT-08 blocking) not received at integration time — gate NOT claimed until those are integrated and Bright final sample (60 Tab3 seed 20261227 + 24 alt seed 20261228) is 0 blocking. NOT merged/deployed; merge/deploy needs separate Owner approval.

Status at confirm14fix integration (2026-12-24) on `fix/language-lab-academic-v2`: base `1c78feb` (confirm13fix); confirmation14 D Tab3 4/60 blocking (C18x2/C25/C27), B 0/30, E alt clean, guided 0/2 — four slices integrated C18 -> C25 -> C27 -> fullread-residual (Owner via Clark 09:09 run C25/C27, 09:12 fix both residuals), per-class detail in `FIX_REPORT.md` "Confirm14fix integration". `node check.js` exit 0 merged run read to end of log (595 lines, `check.js: OK`; confirm14 C27 guard checked 1,796/accepted 1,368/bad 0, nmodCoord 53/hintHeads 13); UI QA 390/1440 exit 0; C32 mutations 42/42 rejected, directBad 0, real mutation holes 0 (I15/I16 check-layer only, runtime residual declared; fake-valid 9 declared). Pins recounted exact, no threshold loosened: movable 5,757 / precedence 18,991 / forms 5,929+6,001+3,675 / altOrdersChecked 2,374 / labels subject 3,068 object 2,691 PP-head 3,376 modifier 1,523 amod 1,811 / chips 2,938. Fullread residuals de104-2025/de44-2026 closed (see section fullread). Bright Tab4/guided audit on `1c78feb` (HT-09 TAB 09): 0 new blocking, 9 minor accepted/recorded here per blocking-only gate (detail in Bright TAB 09 file). NOT merged/deployed; confirm15 by Bright (60 Tab3 seed 20261225 + 24 alt seed 20261226, TAB 10, 90 minutes from snapshot, residuals not excluded from sample) gates merge/deploy, which still needs separate Owner approval.

Status at confirm13fix integration (2026-12-23) on `fix/language-lab-academic-v2`: base `70eef50` (confirm12fix); confirmation13 samples reopened C18/C25 — two slices integrated C18 -> C25, both patches clean, per-class table in `FIX_REPORT.md` "Confirm13fix integration". `node check.js` exit 0 merged run, read to end of log (594 lines, `check.js: OK`, `exit=0`; confirm10 C18/C24 guard nmodCoord 41 / hintHeads 13, confirm9 + confirm10 C25/C26 guards OK); UI QA 390/1440 exit 0; C32 mutations 42/42 rejected in this check run, directBad 0, real mutation holes 0 (I15/I16 check-layer only, runtime residual declared; fake-valid 9 declared). Pins recounted exact, no threshold loosened: movable 5,849 / precedence 18,991 / forms 6,024+6,096+3,756 / altOrdersChecked 2,371 / labels subject 3,071 object 2,708 PP-head 3,398 modifier 1,485 amod 1,807 / chips 2,934. Residuals declared: C18 remaining candidates hand-read correct; C25 de60-2025 if+main merged chunk minor (C22); earlier residuals unchanged. NOT merged/deployed; independent confirmation sample (60 Tab3 + 24 alt) gates merge/deploy, which still needs separate Owner approval.

Status at confirm12fix integration (2026-12-23) on `fix/language-lab-academic-v2`: base `b1a2823` (confirm11fix); confirmation12 samples reopened C01/C08/C11/C25 — two slices integrated (C01 patch -> C25 patch, both clean) plus integrator C25 extension (instead-of subject change / because-of severed / adjunct-PP before and-so clause, named de6/de97/de50/de36/de73/de19/de67/de131 hand-read, 30 copies banned), per-class table in `FIX_REPORT.md` "Confirm12fix integration". `node check.js` exit 0 first merged run, read to end of log (`check.js: OK`, `exit=0`; confirm12_c01 CHECK OK, confirm11_c15 CHECK OK, confirm10 C18/C24 guard nmodCoord 37 / hintHeads 13, confirm9 + confirm10 C25/C26 guards OK); UI QA 390/1440 exit 0; C32 mutations 42/42 rejected in this check run, directBad 0, real mutation holes 0 (I15/I16 check-layer only, runtime residual declared; fake-valid 9 declared). Pins recounted exact, no threshold loosened: movable 5,860 / precedence 18,991 / forms 6,039+6,111+3,768 / altOrdersChecked 2,373. Residuals declared: C01 minor de73-2026/de146-2026 wording; C25 keep pools hand-read minor (main-clause-governed adjunct, frame PP, same-subject instead-of 35 sentences, because-of that-clause scope-widening de50/de69, de101/de121/de46 and-clause keep); earlier residuals unchanged. NOT merged/deployed; independent confirmation sample (60 Tab3 + 24 alt) gates merge/deploy, which still needs separate Owner approval.

Status at confirm11fix integration (2026-12-23) on `fix/language-lab-academic-v2`: base `4b9afdd` (confirm10fix); confirmation11 samples reopened C15/C18/C22/C24/C25/C26/C27 — two slices integrated A (C18/C24/C15) -> B (C22/C25/C26/C27), both patches clean, per-class table in `FIX_REPORT.md` "Confirm11fix integration". `node check.js` exit 0 first merged run, read to end of log (`check.js: OK`, `exit=0`; confirm11_c15 CHECK OK, confirm10 C18/C24 guard nmodCoord 37 / hintHeads 13, confirm9 + confirm10 C25/C26 guards OK); UI QA 390/1440 exit 0; mutation suite 59 official: real holes 0 (I15/I16 check-layer only, runtime residual declared; I17 superseded by I17b REJECT), fake-valid 9 declared, C32 mutations 42/42 rejected in this check run. Pins recounted exact, no threshold loosened: movable 5,921 / precedence 18,991 / forms 6,095+6,167+3,821 / labels object-head 2,709 PP-head 3,417 / cloze 5,125 answers 9,420 / frame slots 23,644 / cue entries 14,610 / chips 2,938 / altOrdersChecked 2,372. Residuals declared: C26 de54-2025 reporting x3 kept not movable (minor); C25 46 kept scope-reattach minor; C27 de113 missing opening comma + frame-PP minor; C24 remaining participle hints hand-read true; fullread 2 residual units unchanged (§fullread). NOT merged/deployed; independent confirmation sample (60 Tab3 + 24 alt) gates merge/deploy, which still needs separate Owner approval.

Status at confirm10fix integration (2026-12-23) on `fix/language-lab-academic-v2`: base `f9d1b10` (confirm9fix); confirmation10 samples reopened C18/C24/C25/C26/C28 — three slices integrated C28 data -> C18/C24 JS -> C25/C26 JS, both patches clean, per-class table in `FIX_REPORT.md` "Confirm10fix integration". `node check.js` exit 0 read to end of log (`check.js: OK`, `exit=0`; confirm10 C18/C24 guard nmodCoord 37 / hintHeads 13, confirm10 C25+C26 guards OK, confirm10_c28 CHECK OK; first run exit 1 only on six older-guard pins shifted by C28 cue completions, recounted exact and re-run clean); UI QA 390/1440 exit 0; mutation suite 59 official: real holes 0 (I15/I16 check-layer only, runtime residual declared; I17 superseded by I17b REJECT), fake-valid 9 declared, C32 mutations 42/42 rejected across reopen2/3/4/5. Pins recounted exact, no threshold loosened: movable 5,988 / precedence 19,027 / forms 6,122+6,193+3,832 / cloze 5,125 answers 9,420 / frame slots 23,644 / cue entries 14,610 / chips 2,938 / altOrdersChecked 2,367. Residuals declared: C28 reject pool 616 hand-read kept + pure list-truncation minor; C18 ambiguous shared-head judgements; C26 2,875 non-comma-pair medial orders still rejected (minor); C24 20 span-inside-placeholder frames 0 blank (no leak) unchanged; fullread 2 residual units unchanged (§fullread). NOT merged/deployed; independent confirmation sample (60 Tab3 + 24 alt) gates merge/deploy, which still needs separate Owner approval.

Status at confirm9fix integration (2026-12-23) on `fix/language-lab-academic-v2`: base `87bb821` (fullread); confirmation9 samples reopened C18/C24/C25/C28 — four slices integrated C28 data -> C24/C25/C18 JS (C18 check.js anchor conflict resolved by hand) plus C25 out-of-scope 59-part to-infinitive scan (53 complement banned, 6 purpose adjuncts kept), per-class table in `FIX_REPORT.md` "Confirm9fix integration". `node check.js` exit 0 read to end of log (`check.js: OK`, `exit=0`; C24 guard exact 5,099 + placeholderLiteral 6 + insidePlaceholder 20 = 5,125, leak/unaligned/wrongRegion/blankBad 0; C25 guards OK; confirm9_c28 guard OK); UI QA 390/1440 exit 0; mutation suite 59 official: real holes 0 (I15/I16 check-layer only, runtime residual declared; I17 superseded by I17b REJECT), fake-valid 9 declared, C28 mutations 7/7 reject. Pins recounted exact, no threshold loosened: movable 5,996 / precedence 19,027 / forms 6,128+6,199+3,790 / cloze 5,125 answers 9,420 / frame slots 23,644 / cue words 14,610 / chips 2,938 / altOrdersChecked 2,367. Residuals declared: C24 20 span-inside-placeholder frames 0 blank (no leak), C25 grammatical scope-reattach minor + parenthetical wedges kept, C28 borderline minor kept, C18 generic `nội dung` by design, fullread 2 residual units unchanged (§fullread). NOT merged/deployed; independent confirmation sample (60 Tab3 + 24 alt) gates merge/deploy, which still needs separate Owner approval.

Status at fullread integration (2026-12-23) on `fix/language-lab-academic-v2`: base `1f6921c` (reopen8); Owner 08:49 stop rule applied — 100% hand-read of Tab3 assembly (8,294) + alt routes (1,566) + pair both-alt (1,091) = 10,951 units, 696 findings (429 blocking / 267 minor). Five slices integrated A source -> B overlay (+ALT_ONLY, frame-override mirror) -> C JS label -> D JS movable -> E guard, pins recounted exact. `node check.js` exit 0 read to end of log (`check.js: OK`, `exit=0`); UI QA 390/1440 exit 0; mutation suite 59 official: real holes 0 at runtime+check layer (I15/I16 closed at check layer only, runtime residual declared), fake-valid 9 declared (I10 I11 I12 I13d I14 I18 I20 I25 I28), C28 mutations 7/7 reject, L01/L03/H01/H03/H06/H07 corrected. Pins: movable 6,060 / precedence 19,147 / forms 6,188+6,259+3,850 / cloze 5,125 answers 9,420 / frame slots 23,644 / cue words 14,610 / chips 2,924 / altOrdersChecked 2,364 / stored movable raw 2,495 main-adjunct 426. Blocking resolution: 427/429 fixed or false-positive/misidentified, 2 findings partially residual on 2 units (see §fullread). NOT merged/deployed; independent confirmation sample by coordinator gates merge/deploy, which still needs separate Owner approval.

Status at reopen8 integration (2026-12-23) on `fix/language-lab-academic-v2`: base `7856db5` (reopen7); confirmation7 samples reopened C18, C24, C28 (Tab3 4/60 blocking, alt route 2/24, guided 0/2) — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen8 table"), no ovb slice, committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (reopen8 python guards 0, labelBad/chipBad 0; pins exact on synced data: labels subject 2,426 / object 2,526 / noun-modifier 1,549 / PP-head 3,232 / adjective-modifier 1,800 / predicative 48, chips 3,985, movable 4,885 / precedence 20,413 / record vocab 7,376 / forms 5,078+5,139+2,623 / frame slots 23,643 / cue words 14,607 / cloze answers 9,421 / altOrdersChecked 2,296 / chunks 34,317 / equivalent groups 0; label diffs 32 + hint diffs 12 exact recount, all hand-read); pipeline `reopen8_source -> reopen8_sync` from the `7856db5` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash/de113 pairing locks exit 0, screenshots byte-identical. Minor residuals §0.8 below; confirmation8 sample gates merge/deploy, and per Owner 2026-12-23 08:49, if confirm8 is not clean the next step is a 100% hand-read fix of Tab3 assembly and alt routes, not another sample patch.

Status at reopen7 integration (2026-12-23) on `fix/language-lab-academic-v2`: base `b88af31` (reopen6); confirmation6 samples reopened C18/C19, C25/C26, C28, C31 — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen7 table"), no ovb slice, committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (reopen7 python guards 0; pins exact on synced data: movable 4,885 / precedence 20,413 / record vocab 7,376 / forms 5,078+5,139+2,623 / frame slots 23,643 / cue words 14,607 / cloze answers 9,421 / chips 3,998 / altOrdersChecked 2,296 / chunks 34,317 / equivalent groups 0; label diffs 79 exact recount); pipeline `reopen7_source -> reopen7_sync` from the `b88af31` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash/de113 pairing locks exit 0. Minor residuals §0.7 below; a confirmation sample of the reopened classes gates merge/deploy.

Status at reopen6 integration (2026-12-23) on `fix/language-lab-academic-v2`: base `3e375f4` (reopen5); confirmation5 samples reopened C22, C18/C19, C28 — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen6 table"), including the integrator flag pool because/when/if/since adjunct merges (same blocking shape as contrastive splits, fixed corpus-wide; legit designs §0.6), committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (reopen6 python guards 0; pins exact on synced data: movable 4,887 / precedence 20,418 / record vocab 7,376 / forms 5,090+5,151+2,635 / frame slots 23,643 / cue words 14,607 / cloze answers 9,421 / chips 3,998 / altOrdersChecked 2,297 / chunks 34,317 / equivalent groups 0); pipeline `reopen6_source -> reopen6_ovb -> reopen6_sync` from the `3e375f4` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash/de113 pairing locks exit 0. Minor residuals §0.6 below; a confirmation sample of the reopened classes gates merge/deploy.

Status at reopen5 integration (2026-12-23) on `fix/language-lab-academic-v2`: base `24cf57c` (reopen4); confirmation4 samples reopened C22, C28, C32 — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen5 table"), committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (C32 mutations 17/17, reopen5 python guards 0; pins exact on synced data: movable 4,768 / precedence 20,410 / record vocab 7,376 / forms 4,956+5,017+2,524 / frame slots 23,643 / cue words 14,607 / cloze answers 9,421 / chips 3,998 / altOrdersChecked 2,297 / chunks 34,173 / equivalent groups 0); pipeline `reopen5_source -> reopen5_ovb -> reopen5_sync` from the `24cf57c` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash/de113 pairing locks exit 0. Minor residuals §0.5 below; a confirmation sample of the reopened classes gates merge/deploy.

Status at reopen4 integration (2026-12-23) on `fix/language-lab-academic-v2`: base `be07042` (reopen3); confirmation3 samples reopened C18–C22, C25–C28, C32 — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen4 table"), committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (reopen4 corpus guards 0, C32 mutations 13/13, reopen4 python guards 0; pins exact on synced data: movable 4,756 / precedence 20,399 / record vocab 7,376 / forms 4,943+5,004+2,514 / frame slots 23,643 / cue words 14,607 / cloze answers 9,421 / chips 3,998 / altOrdersChecked 2,297 / chunks 34,150); pipeline `reopen4_source -> reopen4_ovb -> reopen4_sync` from the `be07042` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash/de113 pairing locks exit 0. Minor residuals §0.4 below; a confirmation sample of the reopened classes gates merge/deploy.

Status at reopen3 integration (2026-12-23) on `fix/language-lab-academic-v2`: base `2f9aaee` (reopen2); confirmation2 samples reopened C18–C20, C22, C23, C25–C29, C32 — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen3 table"), committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (reopen3 corpus guards 0, C32 mutations 5/5 + reopen2 7/7, reopen3 python guards 0; pins exact on synced data: movable 4,741 / precedence 20,466 / record vocab 7,376 / forms 4,989+5,050+2,519 / frame slots 23,643 / cue words 14,607 / cloze answers 9,421); pipeline `reopen3_source -> reopen3_ovb -> reopen3_sync` from the `2f9aaee` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash/de113 pairing locks exit 0. Minor residuals §0.3 below; a confirmation sample (D/E/F) of the reopened classes gates merge/deploy.

Status at reopen2 integration (2026-12-23) on `fix/language-lab-academic-v2`: base `00b4d0c` (reopen-classes); confirmation samples reopened C03/C11, C18/C19, C21, C22, C25–C27, C31–C33 — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen2 table"), committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (reopen2 corpus guards 0, C32 mutations 7/7, reopen2 python guards 0; pins exact on synced data: movable 4,687 / precedence 20,500 / record vocab 7,376 / forms 4,945+5,006+2,475 / frame slots 23,643); pipeline `reopen2_source -> reopen2_ovb -> reopen2_sync` from the `00b4d0c` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash/de113 pairing locks exit 0 (15 shots). Minor residuals §0.2 below; a confirmation sample of the reopened classes gates merge/deploy.

Status at reopen-classes integration (2026-12-22) on `fix/language-lab-academic-v2`: base `3eb747f` (class closure); final samples A–F reopened C03/C07, C18–C20, C22, C25, C26, C28–C30, C32 — fixed corpus-wide with guards (per-class table in `FIX_REPORT.md` "Per-class reopen table"), committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. `node check.js` exit 0 (reopen corpus guards 0; pins exact on synced data: movable 4,386 / precedence 20,961 / record vocab 7,376 / forms 4,520+4,581+2,078 / frame slots 23,643); pipeline `reopen_source -> reopen_ovb -> reopen_sync` from the `3eb747f` archive byte-exact, rerun zero-hash; UI QA 390/1440 incl. guided/bad-hash exit 0. Minor residuals §0.1 below; a confirmation sample of the reopened classes gates merge/deploy.

Status at class closure (2026-12-22) on `fix/language-lab-academic-v2`: round 42 pushed as `a1362dc` (class-closure base); class closure committed and pushed to the PR #1 branch in this commit, not merged/deployed, NOT complete/merge-ready. Owner decision: only blocking per the 39 frozen classes C01–C39 — corpus-wide candidate scan per class, hand-edit every confirmed candidate, guard per class (wired into `node check.js`), one final independent confirmation sample after integration; minor residuals are recorded here, not chased. Per-class candidates/fixed/guard/residual table: `FIX_REPORT.md` "Per-class closure table". `node check.js` exit 0: classifier 16,286 records, unknownFn 0, reviewFn 0 (C37 closed, was 649), titles 97; cues 12,085 + 13,855 = 25,940; overlay 270/630/8,294, vocabRecords 4,399; cloze 5,125 (variants 2,180, null 3,169 honest reasons); assembly 8,592 parts (movable 3,611, alt orders 3,564; raw movable 2,375, alt checked 2,251; multi 289/587); attestation 2,534/706; contract pins recounted (movable 4,130 / precedence 21,308 / record vocab 7,371 / forms 4,293+1,790+4,167 / frame slots 23,646 / cloze answers 9,424 / analysis 1,854 / pitfalls 1,943 / cue words 14,607 / substitutionTest 108 / guided 2); severed A–E 0/0. Pipeline `closure_s25 -> closure_s26 -> closure_ova -> closure_ovb -> closure_sync` from the `a1362dc` archive reproduces the data byte-exact, each script re-run zero-hash. UI QA exit 0 at 390/1440 incl. guided + bad-hash. Resolution **1,618 Fixed / 0 Pending** (recounted); coverage-after 16,320 rows (11,883 pass / 4,437 issue, recounted).

## fullread minor / declared residuals (2026-12-23, record, do not chase)

Blocking residual closed at confirm14fix residual slice (2026-12-24, Owner via Clark "Sửa tiếp cả 2 chỗ"; base `1c78feb`):
- `2025-13:F13-B07` 9/9 units closed; unit `2025/de104/largely_disagree/body1/primary/b1s1` by-agent PP `by personal impressions` after passive `can be influenced` stays in place by design (fronting strands the passive verb / changes scope): derivation now bans movable for by-agent PP after a passive VP corpus-wide (stored or derived; corpus scan by-NP movable 7 copies were by contrast/by the same criterion/by+adv+V-ing only, by-agent movable 0), guarded in check.js (front rejected, original accepted, by contrast/by+adv+V-ing kept movable).
- `2026-05:2026-05-B10` unit `2026/de44/completely_disagree/conclusion/-/conclusion` closed: `when comparing products` dead movable (initial variant offered, every alternative order rejected; fronting before `I completely disagree...` changes the implicit subject from buyers/shoppers to I) is banned in derivation, so no movable flag teaches the wrong order. Same-shape corpus scan (182 copies/131 sentences when/while+V-ing movable hand-read) banned 8 further copies/5 sentences where fronting changes the implicit subject (when making choices x3 people->goods, while ensuring enough water governments->I, while forming an early bond x2 fathers->time, while continuing to use in-person skills people->exchanges, when allocating the rest of their aid charities->severity); same-subject cases kept (when comparing it = viewer, when shopping = child). Pins recounted exact: movable 5,849->5,840, forms final/initial/medial 6,024/6,096/3,756 -> 6,015/6,087/3,747, precedence 18,991 unchanged, altOrdersChecked 2,371->2,370.
- Resolved as false-positive/misidentified (evidence checked on integrated data): `2025-07:F10` (rejected garble, no canonical clean fronting), `2026-12:F12-02`, `2026-12:F12-12`, `2026-12:F12-09` (targeted slot labels already correct). `2026-01:B03` fixed by narrow bare-frame-PP derivation (corpus scan: exactly 1 such chunk); `2026-12:F12-23` fixed by finite-clause colon-fronting exemption (86/96 colon candidates front-accepted, stratified sample hand-read natural; 10 reduced/no-finite stay rejected).

Minor residual by slice (267 minor total; not chased under blocking-only gate):
- A source 21: chunk/role `2025-03:M4`, `2025-07:M08`; shared s1/s2 stale `2025-04:M09`, `2025-09:M09`, `2025-13:M08`; long/generic cue grouped `2025-03:M6`, `2025-07:M09`, `2025-12:M04`, `2026-10:M07`, `2026-11:M-C28`; title stored!=derived `2025-12:M07`, `2026-03:M7`, `2026-05:M7`, `2026-08:F33`, `2026-11:M-C09`; cloze variant `2026-08:F30`, `2026-11:M-C24`; logic drift/label near-dup `2025-11:M9`, `2025-14:F44`, `2026-14:M03`, `2025-07:M11`.
- B overlay: 35/73 minor stored edits; 38 no edit = 4 already satisfied (`2025-11:M6`, `2026-12:F12-M07`, `2026-04:M06`, `2026-04:M07`), alt-only residual `2025-05:M06`, `2026-06:M10`, `2026-04:M08`, `2026-13:13-M10`, `2026-13:13-M11` (`2025-05:M07` fixed by integrator), derivation/render minor `2025-10:2025-10-M03/M04`, `2025-14:F38/F39/F40/F43`, `2026-04:M02/M03`, `2026-11:M-C27`, grouped `2025-02:M2/M5/M8`, `2025-08:M03-M07/M09`, `2025-12:F2025-12-M02`, `2025-13:F13-M05`, `2025-14:F42`, `2026-01:M09`, `2026-04:M05`, `2026-07:M05`, `2026-08:F34/F36`, `2026-10:M03`, `2026-11:M-C22`.
- C JS label: minor unchanged 21 findings / 50 units incl. `2026-06:M03` generic title `Minh họa` 12/20 units, `2025-07:M12` 3/3 units; frame stored-vs-derived mismatch allowlist exact 6 records (de35 x3 indirect-question subject NP, de90 conclusion, de114 x2).
- D JS movable: minor 8 all-units-changed / 39 some / 5 unchanged / 19 alt derived-only; candidate scan on integrated enumeration (accepted 21,417, guard capital-common-mid 0, fragment 0): PP-front fixed 146, to-inf-front fixed 81+59, because-final discourse 63 — mostly complement/garble shapes, some lost natural orders remain minor.
- E guard: fake-valid 9 declared; I15/I16 runtime residual (check-layer only, performance); record dup evasion by JSON key reorder; new frame label outside label table rejected at runtime until table extended at recount; frame-override allowlist exact 6 + de49/de50 pair pin.

## 0. Class-closure minor / declared residuals (Owner: record, do not chase)

- **C21 generic [nội dung]**: 23,281 generic slots in 8,270/8,294 records remain by design; hand-labelling them is an Owner product decision, not done. Wrong-masking formula defects (12 records) are fixed and guarded (alignment failures 0).
- **C29 alt idea/structure**: nested/long cues and `(ý chính)` idea tags remain stored (render-stripped, C36); no blocking instance confirmed.
- **C31 alt argument-logic systemic**: alt routes (1,566) have no overlay record; coverage-after 4,437 `issue` rows are this residual (§2). Caveat branches hand-read; no blocking combination confirmed in closure slices.
- **C39 missing stance levels**: product decision, not defect closure.
- **Tab2 minor (C12–C16)**: candidate pools hand-read, 0 blocking confirmed; minor gloss/condition/POS imperfections may remain below the blocking bar.
- **C18/C19 slot labels**: generic nội dung NP 4,045 corpus (overlay 1,429) and POS ambiguities where context does not determine role remain heuristic.
- **C24 cloze nulls**: 120/3,169 null records demonstrably contain a safe element; stored reason is now the honest rendered constant, no cloze added (5,125 pin kept).
- **C25/C27 assembly**: final comma before by/when/if remains stylistic/scope-soft in some accepted orders; fronted without/by abstract-agent cases heuristic.
- **C01/C06/C07/C08 kept pools**: nearest stance pair jac 0.33 distinct on hand-read; can→được implicit VI; 30 factual-premise intro1; de127 short conclusion restatement.

## 0.8 Reopen8 minor residuals (record, do not chase)

- **C18 object label after `for`**: head noun after `for`
  (demand for [products]) labelled object is the existing
  guard convention, outside this slice; not changed.
- **C18/C24 scanned shapes only**: no claim outside the two
  scanned shapes (PP-head/object labelled modifier/subject;
  hint POS/function mismatch per the derivation-vs-slot-role
  patterns listed in `FIX_REPORT.md`). Heuristic POS
  ambiguities where context does not determine role remain
  (§0). The §0.7 predicative-adjective residual (low-risk,
  unmet) is closed by reopen8 for the scanned shapes
  (low-risk, unmet, car-free, good x3, bad x4 now predicative).
- **C24 negative controls kept**: has disadvantaged citizens /
  have limited time / have increasing agency (possessive have,
  not perfect) and generate costs (real verb) hand-read and
  left unchanged.
- **C28 reject pools + give-priority minor**: complete NP/VP
  cues hand-read standalone (teach/show/ask with complete
  VP/NP or relative adjunct, quantified time NPs, needs-noun
  NPs); reject pools pinned in reopen8_source. "social life
  outside work remains useful, I give priority" + to-PP is a
  complete clause standalone, graded minor, left.
- **Integrator hand-read**: all 32 label diffs + all 12 hint
  diffs in EN context, all 13 unique cue EN contexts (23
  copies), reopen4_source pool entrants (2 completed cues)
  and leaver (1 completed until-cue) hand-read, no finding;
  not a completeness claim. Slice hand-samples: 25 labels
  (seed 8808; 1 blocking sign x3 caught pre-fix and fixed +
  guarded, 24/25 correct after) + 25 hints (seed 8809, 0
  blocking).

## 0.7 Reopen7 minor residuals (record, do not chase)

- **C25/C26 because+even-when kept bound x4**: even-when scopes
  over the because predicate; single fronting shifts scope
  (minor, slice-declared). Nested adjuncts otherwise kept bound
  (because+rather-than, while+since/where, de27 because+and/while
  no comma).
- **C25/C26 rather-than not derived**: rather-than merely/only+
  V-ing final (de78 replacing, de48 advising x3, de18/de36/de37/
  de144) subject control ambiguous, not derived; rather-than NP
  contrast complements not broadened.
- **C18/C19 predicative adjective labelled modifier** (low-risk,
  unmet): minor in confirmation sampling, untouched; heuristic
  POS ambiguities where context does not determine role remain
  (§0).
- **C28 reject pools + de78 minor**: complete NP/VP/gerund cues
  hand-read standalone (subject-gap relative VP, that-clause
  complements, NP-headed reduced relatives, tough-construction
  AdjP, PP cues); reject pools pinned in reopen7_source. de78
  S1 "little usable skill for the time" graded minor in
  confirmation6, left.
- **C31 other alt routes**: D/D2/D3/D4 pools hand-read against
  route S3, only de48 confirmed blocking; alt-route systemic
  residual §0/§2 (4,437 `issue` coverage rows) remains.
- **Integrator sample**: 25 label diffs (seed7002) + 25
  movable-changed parts fronting tests (seed7003) + 25 cue copies
  (seed7001) + de48 alt routes assembled hand-read, no finding;
  not a completeness claim. Label diff recount 79 exact on
  synced data (slice reported 80 on base data; pin deltas match
  79).

## 0.6 Reopen6 minor residuals (record, do not chase)

- **C22 flag pool legit designs (evidence)**: hand-sample
  seed6006 because/when/if/since 15/15/15/5 plus every
  narrowed/broad candidate hand-read. Left as design:
  adjunct-role chunks already separate ("even if no major
  company is based nearby.", "especially when enrolment
  rises…", 15/15 if-sample), stacked subordinate adjuncts
  ("where their size allows it, because…"), that/wh-clause
  content ("that career plans need to be realistic because…",
  "both when help is expected and how to offer it", "patients
  decide when and where to seek treatment"), when-relative of
  a noun ("sessions at times when people…can attend", "In an
  age when texts can be kept…"), because-of PP ("different
  outcomes because of an inherited condition;") and
  since+gerund ("long gaps since licensing"). The blocking
  subset (complement/VP/adverbial/PP + finite adjunct, e.g.
  "an ornamental kitchen gadget because a countdown ends
  tonight…", "traffic even when the family still drives…",
  "residents more willing to contribute, since they can
  see…") was fixed corpus-wide, not left here.
- **C22 merely-because gerund complement**: 2025/de69
  "punishing parents merely because their child offends;" in a
  6-chunk part left merged (splitting exceeds the 3–6 chunk
  contract without merging the main/concession chunks);
  recorded for the confirmation sample.
- **C22 other severed shapes**: reopen6_ovb guard pins the
  confirmed signatures + narrowed detectors; other severed
  shapes may remain (slice-declared).
- **C18/C19 heuristic labels**: 44 slot diffs fixed; POS
  ambiguities where context does not determine role remain
  heuristic (§0).
- **C28 reject pools**: complete gerund/NP cues hand-read
  standalone (funding/housing/training nouns, object inside
  cue with adjunct cut, basis for deciding/judging wh-clause);
  reject pools pinned in reopen6_source.
- **Integrator sample**: 25 rechunk specs (seed6007) + 25 cue
  copies (seed6008) + 25 label diffs (seed6009) + 25 fronting
  orders (seed6010) hand-read, no finding; not a completeness
  claim.

## 0.5 Reopen5 minor residuals (record, do not chase)

- **C22 other severed shapes**: reopen5_ovb guard pins the
  confirmed signatures + narrowed detectors; other severed
  shapes may remain (slice-declared).
- **C28 reject pools**: recipient-only NPs (young adults >>
  early experience, slower player >> enough time) and
  intransitive-final cues hand-read complete standalone;
  primary-route control pace, annotate kept (annotate
  intransitive-able, object shared with revisit).
- **C32 fake-valid**: fake-but-valid contract entries remain
  indistinguishable by counting/uniqueness guards (§0.3);
  raw fake equivalent groups are dropped by derivation, the
  derived equivalent pin is exact 0.
- **Integrator sample**: 25 rechunk specs + 25 edited cues
  hand-read (seeds 5005/5006), de115 object+VP complement
  split in-integration; not a completeness claim.

## 0.4 Reopen4 minor residuals (record, do not chase)

- **C18/C19 heuristic labels at base**: integrator sample
  (seed 4004) found 2025/de40 conclusion "secure [access]"
  labelled danh từ đầu cụm chủ ngữ (object of secure) and
  2026/de83 "preserve the [object]" labelled danh từ bổ
  nghĩa (head noun); both present at base `be07042`, outside
  the reopen4 candidate classes — confirmation sample decides
  whether label derivation reopens.
- **C25/C26 accepted-order scope shifts at base**: sample
  orders 2026/de95 because-fronted leaves "while funding…"
  attached to the ban (advertising in original) and
  2026/de38 although-fronted detaches "when starting at an
  older age" from gain-experience; both accepted at base,
  recorded for the confirmation sample, not fixed by
  loosening/tightening derivation in integration.
- **C22 other severed shapes**: reopen4_ovb guard pins the
  confirmed signatures + narrowed detectors; other severed
  shapes may remain (slice-declared).
- **C32 fake-valid**: fake-but-valid contract entries remain
  indistinguishable by counting/uniqueness guards (§0.3).
- **Integrator sample**: 25 label/chip + 25 accepted orders
  + 25 rechunk records + 26/26 edited cues hand-read; de53
  severed subject-list fixed in-integration, residuals above
  are the only sample findings; not a completeness claim.

## 0.3 Reopen3 minor residuals (record, do not chase)

- **C26 where-final**: 57 final where-clauses remain not
  movable (not opened in this slice's scope); natural
  fronting there stays unavailable, minor.
- **C26 although-final lost**: 2 although-final orders
  (2026 de4/de63 intro2) no longer accepted after the
  because+when/while group split — the rendered form was a
  sentence fragment ("… . Although …"), rejection is
  correct, recorded as lost-order minor.
- **C22 de110 rechunk data**: 2025 de110 conclusion
  although-chunk still carries the main-clause subject
  fragment ("although homes …, the loss of fresh air,");
  needs a data rechunk, not a JS derivation change. Same
  class: possessive severed de133 "their | lives treated…".
- **C32 fake-valid**: fake-but-valid contract entries
  (content indistinguishable from real entries) cannot be
  rejected by counting/uniqueness guards; equivalent
  stripped-all hole remains (corpus equivalent legitimately
  0 groups, a >0 pin would be wrong).
- **Confirmation2 B/D/E minor**: B stance-2026, D Tab3 and
  E alt minor residuals below the blocking bar remain
  recorded, not chased (Owner rule: blocking only); the
  D/E/F confirmation sample after this integration decides
  whether any of them reopens a class.
- **Integrator sample**: labels 25/270, accepted orders
  25/215 and cue/idea edits 25/54 hand-read clean after the
  C27 render fix; not a completeness claim.

## 0.2 Reopen2 minor residuals (record, do not chase)

- **C03/C11**: de81/de84-2026 task_type view labels omit the
  comparative Tab1 keeps explicitly; shorthand asserts nothing
  opposite.
- **C18/C19**: slot-label derivation remains heuristic outside
  the hand-read candidate classes; generic nội dung NP and
  POS ambiguities remain (§0).
- **C21**: NP+alone/itself/abroad/upstream/ahead/apart/nearby
  postmodifiers, degree/task ahead, way home, trip abroad,
  long/well enough, drift apart etc. hand-read as complete
  constituents and kept generic; other masking shapes may
  remain below the confirmed-signature guard.
- **C25/C26**: so-that fronting scope-soft in some accepted
  orders; embedded/reporting/time-noun-relative/reduced/
  focus only-even/but-so/semicolon-colon fronting rejected
  by design (natural orders there stay unavailable, minor);
  14 if-medial-before-and orders kept natural.
- **C31**: main+main cross pairing (primary B1 + alt B2)
  remains selectable in de112/de113 by design of the existing
  lock; alt routes still have no overlay (§2).
- **C32**: equivalent stripped-all masking hole not fixed —
  corpus equivalent is legitimately 0 groups, a >0 pin would
  be wrong; integrator decision needed if equivalent data
  ever lands.
- **Integrator sample**: labels 25/122 and accepted orders
  25/466 hand-read clean after C25 guard closure; not a
  completeness claim.

## 0.1 Reopen-classes minor residuals (final samples A–F + reopen slices; record, do not chase)

Final confirmation samples on `3eb747f` (blocking fixed in
the reopen integration; minor below remains, Owner rule:
blocking only):

- **A stance-2025 (seed 3701, 0 blocking/30, 20 minor/14
  prompts)**: Tab1 paraphrase drops second question/degree
  (de36/de96 positive-negative, de114 why/solutions, de29
  punishment, de79 why/better, de6 causes/measures); de104
  "cannot reliably determine" stronger; de114 body
  universities-only vs colleges in intro/conclusion; de40
  intro1 verbatim + identical-facilities; de42/de59
  integrated/largely near-pairs; de77 largely thesis
  categorical; de59 VI drops "dry" adds "chỉ đọc"; de79
  conclusion adds congestion; de113 intro1 importance→
  budget-share; de4 view_a verdict only in conclusion;
  de6 intro1 near-verbatim; de78 "skills are declining"
  weaker.
- **B stance-2026 (seed 3702, 1 blocking de86 fixed,
  minor-only 26/30)**: de73 VI superlative added; de6 Tab1
  debate framing + VI drops human; de16 can-harm softening;
  de47 premise-only paraphrases; de39 label without positive
  verdict + Minh họa titles; de122 du lịch vũ trụ + finances
  vs could; de23 integrated/view_a subtle; de95
  replaceable reframing; de113 factories implicit + urban
  added; de79 degree unmarked / limited-flexibility added;
  de107 constrained subgroups + VI ngày nay; de96 conclusion
  omits climate change + VI môi trường; de52 conditional
  advantage vs general conclusion + Hệ quả title; de9
  not-necessarily-better; de61 ensure softening + label
  conditions undeveloped; de18 teenagers→người trẻ +
  frequency claim; de70 paid-leave assumption; de55 premise
  dropped + Lý do trực tiếp title; de125 entirely-bad thin
  support; de37 view order + only-the-state overclaim; de155
  monumental narrowing; de63 credible-enforcement + VI drops
  necessarily; de130 causal intro1 + science narrowed; de100
  preserving→bảo đảm; de8 Hệ quả titles + VI security term
  shifts; de75 expert-feedback drift + position spacing.
- **C Tab2 (seed 3703, 0 blocking/720, 123 minor)**:
  patterns — antecedent-free/vague example subjects,
  meta/question/imperative examples, gloss narrowing/adding,
  VI fidelity slips, unnatural terms/collocations,
  over-cautious/irrelevant conditions, POS label imprecision.
  IDs 2025 (33): de2#2 de7#8 de7#12 de13#8 de16#8 de18#2
  de27#2 de28#3 de32#9 de34#11 de35#10 de41#11 de43#2
  de52#7 de56#9 de58#3 de61#10 de66#6 de70#1 de71#3 de77#1
  de84#11 de85#3 de86#8 de92#10 de93#2 de96#8 de99#5 de99#9
  de106#2 de108#5 de112#11 de115#2. IDs 2026 (90): de1#4
  de5#8 de5#9 de8#10 de9#2 de10#2 de15#3 de15#8 de16#2
  de19#12 de22#6 de23#11 de24#6 de26#9 de27#12 de28#1
  de28#6 de28#8 de28#11 de30#9 de30#10 de33#7 de34#8 de38#11
  de39#2 de39#12 de51#10 de52#3 de63#3 de63#7 de65#8 de65#12
  de68#5 de68#7 de71#11 de74#2 de74#12 de76#2 de77#12 de79#4
  de84#7 de88#7 de91#5 de91#8 de92#4 de96#2 de99#8 de101#4
  de102#10 de102#12 de105#3 de105#6 de108#8 de108#9 de109#6
  de111#10 de113#3 de113#8 de114#2 de117#4 de118#4 de118#11
  de119#4 de119#9 de120#7 de120#8 de121#8 de121#10 de122#12
  de126#7 de126#12 de129#1 de131#8 de132#7 de134#12 de137#3
  de139#5 de139#11 de141#4 de141#8 de144#12 de146#3 de146#10
  de149#7 de150#12 de151#2 de151#9 de153#7 de154#2 de154#11.
- **D Tab3 (seed 3704, 16 blocking/60 fixed, 18 minor)**:
  chunk split place/where; verb–admittedly–object
  parenthetical awkward ×2; rejected benefits/admittedly
  parenthetical; cloze hints "kết hợp với money after" /
  "trust in sports" missegmented; "accurate weather" label;
  for-example parenthetical awkwardness ×3; making-clause
  fronted + for-example medial; verb chunk includes object;
  over-time medial punctuation; coarse colon/main chunks;
  on-balance parenthetical rejections ×2; in-an-age medial /
  whereas stacking; stacked although+because fronting;
  medial while before because.
- **E alt+guided (seed 3705, 3 blocking/24 fixed, 3
  minor)**: de99-2025 label narrow (mechanism tail);
  de114-2026 nested duplicate cues; de86-2026 integrated alt
  idea lists 3/5 demand areas. Guided de1 clean.
- **F contract/mutation**: precedence −1 HOLE-PASS on base
  (actual 21,310 vs pin 21,308) — fixed C32, pins exact on
  synced data, −1 mutations reject. All other −1/garble
  mutations rejected on base.
- **Reopen-slice minors**: C18 neutral-head downgrades where
  coordination scope ambiguous; C22 adverb-in-VP splits;
  C25 final comma before by/when/if; C26 residual
  rejected-natural outside scoped patterns (front-because
  265 / if-medial 228, hand-classified correctly rejected);
  C28 nested cues; C29 terse-but-complete shorthand ideas;
  C30 elliptical (de95/de102) and arrow (de16) labels.

## 1. IPA dictionary verification — Done (217 entries, 259 findings)

`fix/ipa_verify.py` fetched every recorded Cambridge Dictionary (UK)
source page for the 217 formerly `url-recorded` entries (487 unique
URLs) plus Oxford Learner's Dictionaries (BrE) pages for words whose
lab form follows Oxford where Cambridge differs (e.g. surveillance
/sɜːˈveɪləns/, attitude /ˈætɪtjuːd/); Oxford URLs are recorded in
`ipa-sources.csv` for those 35 entries. Every IPA token of
`lab-topics.js` phrase + near-synonym, of `topic_pair_correction`, and
of `tab2_vocabulary[0]` duplicating the topic phrase was checked
against the dictionary UK/BrE form (inflections composed with regular
BrE rules; weak forms and optional-schwa/syllabic variants accepted).
Evidence: `ipa-verification-evidence.csv` (2,612 token rows, 0
mismatches after fixes). All 217 entries are now
`verified-dictionary`; the 164 `topic_pair_pending` prompts became
`topic_pair_correction` with the verified IPA, so the UI now shows it.

Corrections (forms matching neither dictionary): lab-topics
deterring /dɪˈterɪŋ/ → /dɪˈtɜːrɪŋ/, recycling /rɪˈsaɪklɪŋ/ →
/ˌriːˈsaɪklɪŋ/, recycled → /ˌriːˈsaɪkəld/, ideal /aɪˈdɪəl/ →
/aɪˈdiːəl/ (9 tokens, 6 entries); academic-v2 positive, charitable,
video, foreign, parenthood, imported stress, plus 12 empty and 3
copy-pasted `near_synonym_ipa_br` values filled/fixed. Tab-2 IPA
beyond `tab2_vocabulary[0]` of these 217 prompts was not page-verified
here. `resolution.csv` 259 IPA rows flipped to Fixed in the completion round.

## 2. Alternative-route semantics — 62 named findings Fixed; rest systemic-only

The 62 alternative-route findings (then pending) (60 units / 313 slots) were
editorially reviewed in full and patched by `fix/alt_route_fix.py`:
stale shared s1/s2 synced to the editorial primary route (including the
five P0 “Supporters of this view…” attributions in 2026
de31/de35/de40/de50/de59, now “Supporters of the opposing view…”),
authored linking fixes (de82, de108, de144), title/function corrections
(de29/de35/de108), verbatim complete-phrase cues, function+linker
structures, idea gists. Those units pass vocab/structure/linking in
`coverage-after.csv` (180 rows).

Alternative routes **outside** those 60 units were not editorially
reviewed as whole routes: they carry the systemic pass plus sampled
fresh-round corrections (some alternative en/vi/idea/structure slots),
and `coverage-after.csv` still shows 4,437 `issue` rows for them
(16,320 rows total, 11,883 `pass`, incl. the 2025 de52 round27 routes). Argument
logic across body1×body2 combinations, stance compatibility and
example/consequence fit on those routes still need editorial review
before learner-facing release; derived cues/gists/frames there are
mechanical. Do not present the whole bank's alternative routes as
editorially verified on the strength of the 62-finding fix.

## 3. Missing stances — Fixed (7 findings + de1 positive)

Owner confirmed 2026-12-21; implemented by `fix/add_missing_stances.py`
(full routes, existing IDs preserved, academic-v2 tab3/tab4 added):

- 2025 de33/de35/de95 `completely_agree`, de108 `completely_disagree`
  (findings 291/296/641/642) — completes the largely/completely set,
  no concession body in the completely stances.
- 2025 de53 (finding 361 covers both): `completely_agree` (stop growth,
  reject only-way) and `completely_disagree` (growth is the only way,
  reject stopping) — each answers both propositions.
- 2026 de95/de102 (1046/1047): `largely_agree`, the symmetric opposite
  of the existing `largely_disagree` (concession + main body).
- 2026 de1 `positive` (mainly positive, from the batch-I draft) beside
  `default` (mainly negative, key preserved, relabelled); guided
  samples unchanged.
- Counts: 2025 stances 283 → 289, branches 1,407 → 1,440; 2026 stances
  336 → 339, branches 1,368 → 1,380; academic-v2 stances 621 → 630.
- Other prompts still lack some stance levels by design of the base
  bank (e.g. largely-only or default-only prompts not named by a
  finding); adding those remains a product decision.

## 4. Exercises: cloze/assembly overlay generated (2026-12-21)

`fix/cloze_assembly.py` (deterministic, stdlib-only, idempotent) generates
tab-3 exercises from each primary-route example sentence into
`tab3_sentence_structure[].cloze/assembly` in `academic-v2.json`; the
renderer converts them into overlay records. Round-32 `node check.js`
counts over 8,294 overlay records (round-32 figures; round-41 counts in the header above):

- Cloze: 5,255 records; 1,974 accept a context-whitelisted
  safe variant (instead of/rather than, growing/increasing and
  prevent/avoid are context-gated; see FIX_REPORT re-sample round)
  (e.g. argue/contend/maintain, for example/for instance,
  however/nevertheless/nonetheless). UI frames cloze as exact recall of
  the model sentence, not free paraphrase. The remaining records are explicit
  `cloze: null` (3,039) + Vietnamese reason (no safe structural span without
  cutting a fixed phrase).
- Assembly: 8,294 records / 8,647 sentence parts; 3,202 sentence parts
  declare a movable frontable subordinate/adverbial chunk and 3,137
  accept alternative orders
  under partial-order precedence. Coordinate but/and/or clauses and
  when-clauses never move; final while-contrast clauses do not front;
  non-final linkers (more importantly/in conclusion/as a result/…)
  never trail, and final subordinate clauses never front across a
  semicolon or coordinate clause. 0 records are explicit
  `assembly: null`.
- Answers stay hidden until the first attempt: frame/idea/note text is
  masked for accepted cloze answers, and "Xem đáp án" / "Xem câu minh họa"
  are disabled until a Kiểm tra attempt; feedback is aria-live.
- `check.js` fails if cloze/assembly counts, accepted variants, or
  alternative-order assemblies drop to zero, and validates spans, hint
  non-leakage, null reasons, reconstruction (per sentence for two-sentence
  records), and movable variants.

Generated chunking, structure frames and cloze hints/POS parsing are
rule-based heuristics, not hand-edited per record. The fresh-sample
round additionally made frame slot typing, tab 4 relations
(intro2 = stance_forecast; discuss b1s1 concession / b2s1 weighing),
near-synonym substitutability (only with a safe article-correct
substitution test), idea-duplicate hiding, empty-pitfall filtering and
assembly cloze-answer masking render-time derivations guarded in
`check.js` (JS-derived guards all 0). Stratified samples were read and
the heuristics fixed, but a further fresh independent semantic sample
of exercises/frames is still part of the release gate in §5–6.
Alternative routes still have no overlay (§2).

- Round-33 counts (2026-12-22, `node check.js` exit 0): cloze 5,254 records (variants 1,974, null 3,040 — one cloze nulled honestly where the round-33 hand rewrite removed its span); assembly 8,294 records / 8,647 sentence parts, movable 3,233, alternative orders 3,198, null 0 (raw movable groups 2,455, main-adjunct 452, alt orders checked 2,318); attestation 2,568/672; head labels Gần nghĩa 3,215 / Tương phản 20.
- Round-35 counts (2026-12-22, `node check.js` exit 0): cloze 5,160 records (variants 1,915, null 3,134 — 85 cloze nulled honestly where round-35 hand rewrites removed their spans, 27 re-anchored, 12 expanded to the full Tab2 term phrase, answer multi-occurrence 0); assembly 8,294 records / 8,613 sentence parts, movable 3,335, alternative orders 3,291, null 0 (raw movable groups 2,409, main-adjunct 428, alt orders checked 2,293); attestation 2,539/701; head labels Gần nghĩa 3,214 / Tương phản 22.

- Round-38 counts (2026-12-22, `node check.js` exit 0): cloze 5,143 records (variants 1,914, null 3,151 — 9 cloze nulled honestly where round-38 hand rewrites removed their spans, 8 re-anchored); assembly 8,294 records / 8,597 sentence parts (movable 3,580, alternative orders 3,523, raw movable groups 2,396, main-adjunct 422, alt orders checked 2,279, multi-sentence 294/597); severed guard A–E 0/0 after 191 hand rechunk specs + 2 exact integrator re-chunks (de7). Generated chunking remains heuristic outside the hand-rechunked records; a fresh independent semantic sample is still the release gate (§5–6).
- Round-41 counts (2026-12-22, `node check.js` exit 0): cloze 5,125 records (variants 1,910, null 3,169 — 10 cloze nulled honestly where round-41 hand rewrites removed their spans, 9 re-anchored, de41 stale instead-of variant removed, de31 instead-of variant added); assembly 8,294 records / 8,593 sentence parts (movable 3,597, alternative orders 3,566, raw movable groups 2,379, main-adjunct 417, alt orders checked 2,261, multi-sentence 290/589); severed guard A–E 0/0 after 22 handoverlay rechunk specs / 33 parts + 56 sync re-chunks; slot-label post-pass changed 415 labels (integrator sample 25/25 correct), assembly permutation alt orders 7,111 -> 7,154 (newly accepted 46, sample 25/25 natural after medial rather-than comma fix; newly rejected 3 de118 without-dangling). Generated chunking and label derivation remain heuristic outside the hand-checked records; a fresh independent semantic sample is still the release gate (§5–6).

## 5. QA status / not yet verified

- UI QA at 390/1440 px was re-run 2026-12-21 on the round-32 data/code
  (`node qa/ui-qa.mjs` exit 0, 14 refreshed screenshots (incl. alt-route de108 pairing guidance) +
  `qa/ui-qa-report.json`, no horizontal overflow, console clean),
  including tab-3 cloze/assembly interaction:
  answer/example hidden until first attempt, wrong/correct feedback,
  accepted variant, exact-recall cloze wording, assembly check/reset, no
  horizontal overflow, clean console. Hash restore/long-title stress beyond the de57 shot and real
  user-browser/HTTP serving remain unverified (sandbox Chromium limits in
  `qa/README.md`).
- UI QA at 390/1440 px was re-run 2026-12-22 on the round-33 data/code (`node qa/ui-qa.mjs` exit 0, 14 refreshed screenshots (incl. alt-route de108 pairing guidance) + `qa/ui-qa-report.json`, no horizontal overflow, console clean), including tab-3 cloze/assembly interaction.
- UI QA at 390/1440 px was re-run 2026-12-22 on the round-34 and round-35 data/code (`node qa/ui-qa.mjs` exit 0 both rounds, 14 refreshed screenshots (incl. alt-route 2025 de108 pairing guidance) + `qa/ui-qa-report.json`, no horizontal overflow, console clean), including tab-3 cloze/assembly interaction and de108 pairing locks.
- UI QA at 390/1440 px was re-run 2026-12-22 on the round-38 data/code (`node qa/ui-qa.mjs` exit 0, 14 refreshed screenshots incl. alt-route 2025 de108 pairing guidance + `qa/ui-qa-report.json`, no horizontal overflow, console clean, tab-3 exercise OK at both widths; see `qa/README.md`).
- UI QA at 390/1440 px was re-run 2026-12-22 on the round-39, round-40, round-41 and round-42 data/code (`node qa/ui-qa.mjs` exit 0 each round, 14 screenshots incl. alt-route 2025 de108 pairing guidance + `qa/ui-qa-report.json`, no horizontal overflow, console clean, tab-3 exercise OK at both widths; round 41 adds guided de1-2026 Tab1 paraphrase + Tab2 vocab verification and a 60s wait budget after a 15s-budget timeout under load; round 42 refreshes tab3-exercise screenshots for the claim cloze variant; see `qa/README.md`).
- Independent semantic samples were run (blocker, re-sample and
  fresh-sample rounds; fixes in `FIX_REPORT.md`), but `check.js` itself
  is structural/systemic, not a meaning check — a final fresh sample
  after the last fixes is still the release gate.
- Classifier `needsReview` closed at class closure (C37): all 649
  flagged records classified (Admittedly/However/Nevertheless topic
  sentences with concession/contrast already assigned); reviewFn 0.
- Audio/pronunciation listening check: none (no audio in this repo).

## 6. Release gate

- UI QA re-run 2026-12-22 on class-closure data/code (`node
  qa/ui-qa.mjs` exit 0, 390/1440, guided de1 both widths, bad-hash
  long-token/malformed-percent/extra-parts at 390 overflow 0, console
  clean; tab3 screenshots refreshed for new slot labels).

Merge/deploy requires separate Owner approval. IPA verification,
missing stances and all 1,618 findings are done (0 Pending). Class
closure of the 39 frozen classes is integrated (per-class table in
`FIX_REPORT.md`; minor/declared residuals in §0 above). Remaining
before learner-facing release: a confirmation sample of the reopen2 classes
(C03/C11, C18/C19, C21, C22, C25–C27, C31–C33) after
this integration, editorial pass over (or explicit Owner acceptance
of) the systemic-only alternative routes in §2 / C31, and the C21
generic-slot + C39 stance-level product decisions → release. No
complete/merge-ready claim until that final sample is clean.
