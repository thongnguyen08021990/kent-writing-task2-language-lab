# Language Lab academic-v2 — fix report

Branch: `fix/language-lab-academic-v2` (Owner confirmed). Base commit `db5ccee`.
Rounds 7–32 were pushed to the PR #1 branch as `cffbdca`, round 33 as `475352d`, round 34 as `7d275c5`, round 35 as `a546f47` and round 36 as `de22bb0`, round 37 as `80354c4`, round 38 as `bcbe3e3`, round 39 as `2813cae`, round 40 as `024cf88`, round 41 as `01bf6a0`; round 42 (hand-edit + sync + JS + integrator, class-closure base) pushed as `a1362dc`; class closure (39 frozen classes, five slices + integrator) was pushed as `3eb747f`; reopen-classes integration (final samples A–F) was pushed as `00b4d0c`; reopen2 integration (confirmation samples reopened C03/C11, C18/C19, C21, C22, C25–C27, C31–C33) was pushed as `2f9aaee`; reopen3 integration (confirmation2 samples reopened C18–C20, C22, C23, C25–C29, C32) was pushed as `be07042`; reopen4 integration (confirmation3 samples reopened C18–C22, C25–C28, C32) was pushed as `24cf57c`; reopen5 integration (confirmation4 samples reopened C22, C28, C32) was pushed as `3e375f4`; reopen6 integration (confirmation5 samples reopened C22, C18/C19, C28) was pushed as `b88af31`; reopen7 integration (confirmation6 samples reopened C18/C19, C25/C26, C28, C31) was pushed as `7856db5`; reopen8 integration (confirmation7 samples reopened C18, C24, C28) was pushed as `87bb821`; confirm9fix integration (confirmation9 samples reopened C18, C24, C25, C28, plus C25+59 to-infinitive scan) was pushed as `f9d1b10`; confirm10fix integration (confirmation10 samples reopened C18, C24, C25/C26, C28) was pushed as `4b9afdd`; confirm11fix integration (confirmation11 samples reopened C15, C18, C22, C24, C25/C26/C27) was pushed as `b1a2823`; confirm12fix integration (confirmation12 samples reopened C01/C08/C11, C25, plus integrator C25 extension) was pushed as `70eef50`; confirm13fix integration (confirmation13 samples reopened C18, C25) was pushed as `1c78feb`; confirm14fix integration (confirmation14 samples reopened C18, C25, C27, plus both fullread residuals) is committed and pushed to the same PR #1 branch in this commit; no merge to main, no deploy.


## HT-06 final integration shape A + B (2026-12-24 night, base `44e37d2`)

Shape A (Poet A01-A13 signature-locked + Bright CONFIRM15 rule
extended to prepositional_phrase to-V with base-verb gate, 13 ID,
overlap de68-2025 refuse deduped, pending pin 13 -> 0): render-diff
vs HEAD over 8,588 parts = 27 role diffs = 26 complement (incl.
de148-2026 adverbial "create reasons for existing customers | to
buy again", de33-2025 "asks | to be obeyed", de29-2025 "may be
encouraged | to progress" caught by integrator diff beyond the
briefed 26, hand-read true) + 1 adverbial (de91-2025 "just to
reach a pharmacy", true purpose, not complement); movable diffs
vs HEAD 0, all 27 not movable; remaining raw PP to-V chunks
hand-scanned true prepositional. Guards: final-A PP-render 8
complement + 3 true PP, finalfixA corpus 13 + 13 + 1 = 27.

Shape B (Nam patch `.finalfix-nam-b.patch`, applied with one hunk
hand-placed after shape A in `deriveMovableAdjunctsUncached`,
signatures disjoint): 4 tight gerund-subject/main-clause relabels
de71-2025 (concession + main), de79-2025 (PP scope + subject),
de85-2026 intro1 (subject), de113-2026 (subject, movable removed)
+ de66-2025 split PP/subject (precedence +1, `checkAssemblyOrder`
accepts raw original ids and derived c1b order, rejects
subject-before-PP) + de35-2026 x3 complement -> main_clause.
Negatives unchanged: 4 fixtures / 6 corpus copies (de85 result,
de102 Working x2/Banning, de22 Living x2). Guards:
finalfix-nam-b fixtures 6, negatives 4, corpus counts exact
(de71/de79/de85intro/de113/de66 x1, de35 x3).

Pins cross-checked A vs B, recount exact, no threshold loosened:
movable 5745 (A diff 0) - 2 (B de71/de113) = 5743, precedence
18975 + 1 (de66 split) = 18976, forms 5916/5988/3657 - 2 each =
5914/5986/3655, assembly parts 8588. `node check.js` exit 0 read
to end of log (621 lines, `check.js: OK`; finalfixA total27,
finalfix-nam-b OK, C32 mutations 42/42 in-check). UI QA
`node qa/ui-qa.mjs` exit 0 at 390/1440 (no overflow, console
clean, tab3 exercise + de108/de113 pairing + guided + bad-hash
OK; screenshots byte-identical, only `qa/ui-qa-report.json`
refreshed). Mutation spot: pin -1 movable/precedence/final/
initial/medial 5/5 rejected by `isUsableOverlay` (baseline true);
shape A refuse complement/not-movable and shape B de113
subject/not-movable + de66 order mutations correct. Committed
and pushed to PR #1 branch `fix/language-lab-academic-v2` in
this commit; NOT merged/deployed. Bright final sample still
gates any complete/merge-ready claim; merge/deploy needs
separate Owner approval.

## Confirm15fix + HT-08 integration (2026-12-24 evening, base `0128869`)

Bright confirm15: 3 blocking / 17 minor / 64 clean. Slice A: 202 adverbial to-V candidates hand-read, 179 obligatory complements relabelled + movable removed (14 groups), 23 true purpose kept, guards 15 complement + 9 purpose. Slice B: corpus scan designed/intended/meant/supposed-to-V and analogues, 1 blocking (de38-2025 consequence) rewritten source-only. Nam HT-08: Tab1 630 stances/140 candidates, Tab2 3240 records (candidates 434/652/251), 26 confirmed new integrated (9 conclusions, 7 cond, 10 gloss/POS/example). Check exit 0 read to end, UI QA 390/1440 exit 0, pins recount exact (movable 5744, precedence 18976, forms 5915+5987+3657, parts 8588, frame slots 23638). Open: BAN-SUA-9-BLOCKING-HT08.md not received; Bright final sample gates. Not merged/deployed.


## HT-08 9-blocking integration (2026-12-24 night, base `906ac2d`)

Nam BAN-SUA-9-BLOCKING-HT08.md integrated B1-B9 via `fix/ht08_9blocking.py`: de144-2026 conclusion rewritten cap-only (source/overlay/tab3 assembly because-clause movable/tab4 chain synced), Tab2 mainstream/food security/cross-cultural/viable jobs/shared preference/retrain/attract attention/risk assessment fixed per Nam cond/gloss/POS/example, fragments synced, named guards in check.js, c28 pool pins recounted (confirm9 1169 digest, confirm10 1869->1868), pins movable 5745/precedence 18975/forms 5916+5988+3657. Bright final sample gates; not merged/deployed.


## Confirm14fix integration (2026-12-24, base `1c78feb`)

Confirmation14 on `1c78feb`: B stance/Tab1/Tab2/Tab4 0/30, D Tab3 4/60
blocking (C18x2, C25, C27), E alt routes clean, guided 0/2. Owner via
Clark 09:09 24/12 confirmed running the C25/C27 slice; 09:12 ordered
fixing both fullread residuals ("Sua tiep ca 2 cho"). Four slices
integrated C18 -> C25 -> C27 -> residual (residual pin hunks recounted
by integrator after C25 overlap):

- C18 modifier-as-head/head-as-modifier: 1,591 candidates hand-read,
  46 slots fixed (44 modifier-as-head + 2 head-as-modifier), 24 guard
  asserts; labels subject 3,071->3,068 object 2,708->2,691 PP-head
  3,398->3,376 modifier 1,485->1,523 amod 1,807->1,811, chips
  2,934->2,938, nmodCoord 41->53.
- C25 dangling rather-than family: 738 movable copies/477 sentences,
  283 unique fronted-accepted sentences hand-read, 83 groups/55
  adjunct shapes banned movable (seed 2026/de4 technician vs that
  information), canonical kept, 16 guard asserts.
- C27 parenthetical medial punctuation: 45 blocking orders/43 records
  (33 missing closing comma, 12 missing opening comma) fixed in
  render derivation, acceptance unchanged, rescan blocking 0, corpus
  guard checked 1,796/accepted 1,368/bad 0.
- Fullread residuals closed: 2025/de104 b1s1 by-agent PP after passive
  (rule ban movable by+NP after passive VP + guard) and 2026/de44
  conclusion when-comparing-products dead movable (9 when/while+V-ing
  implicit-subject-change groups banned corpus-wide, 182 copies/131
  sentences hand-read, diff exactly 9 parts, 0 false-ban).

Pins recounted exact, no threshold loosened: movable 5,849->5,757 /
precedence 18,991 / forms final 6,024->5,929 initial 6,096->6,001
medial 3,756->3,675 / altOrdersChecked 2,371->2,374. `node check.js`
exit 0 merged run read to end of log (595 lines, `check.js: OK`;
confirm14 C27 guards OK, C32 mutations 42/42 rejected, directBad 0,
real mutation holes 0, I15/I16 check-layer only, fake-valid 9
declared); UI QA 390/1440 exit 0, no horizontal overflow, console
clean. Bright Tab4/guided audit on `1c78feb` (HT-09, TAB 09): 0 new
blocking, 9 minor recorded in remaining-issues. NOT merged/deployed;
confirm15 independent sample by Bright (60 Tab3 seed 20261225 + 24
alt routes seed 20261226, TAB 10, 90 minutes from snapshot, residuals
not excluded) gates merge/deploy, which still needs separate Owner
approval.


## Confirm13fix integration (2026-12-23, base `70eef50`)

Owner authorisations verbatim: "Xác nhận, cứ xử lý repo Language
Lab tiếp đi"; "Tao xác nhận"; "Xử lý cho tao xong cái Language
Lab đi"; "Nâng tiến độ lên". Confirmation13 samples reopened
C18 (label-role mismatch) and C25 (adjunct chunk swallowing a
coordinated complement/main clause, movable); two slices
integrated (C18 patch -> C25 patch, both clean on `70eef50`).
No merge, no deploy.

| Class | Candidates (corpus scan, hand-read) | Fixed | Guard | Residual |
|---|---|---|---|---|
| C18 label-role mismatch | 8,294 overlay records / 23,644 frame slots; 12 context-shape pools every role direction, narrowed by linguistic exclusions to 743 candidate slots / 531 unique hand-read in full, plus supplementary pools 204 unique hand-read (caught life cycle, job interview x2, attendance alone, informed people routinely, tax revenue also, vaccine supply, make cooperation vital, opposing view argue) and small exclusion pools hand-read in full | 73 slots / 62 unique relabelled in derivation post-pass (reduced-relative subject, routine head, nmod subject before finite verb, along/such-as PP, alone/adv subject, adapt/contribute-to PP, object after governing verb, finite verb, causative/transitive object, apred->amod, make-object, verb-label object + hand-read pairs/triples for ambiguous shapes); corpus diff exactly those 73/62, 0 diffs outside the hand-read list, rescan 0 remaining; seeds de38-2025 daytime, de86-2026 retailer, de38-2026 session included | check.js 38 fixtures (25 positive + 13 negative); pins recount exact: subject 3,055->3,071, object 2,709->2,708, modifier 1,477->1,485, PP-head 3,417->3,398, amod 1,809->1,807, acomp 70->69, complement 267->266, chips 2,938->2,934, nmod+coordination 37->41 | Remaining candidates hand-read as correct labels (gerund/infinitive objects, before/after/since/as/than clauses, phrasal particles, shared-head, ditransitive recipients, possessives) |
| C25 adjunct chunk + coordinated complement/main clause movable | 8,592 assembly parts / 5,860 movable groups; pools hand-read in full: adjunct+", and that/whether" 1/1, adjunct+"and that" 1/1 keep, adjunct+", and/but/so/yet" 61/41, bound adjunct+main_clause 3/3, adjunct+that_clause 14/7 keep, adjunct+relative 13 sentences, semicolon 33/29 keep, whether 6/5 keep, coord+pronoun+finite 5/5 keep | Ban 11 groups / 11 records: de100-2025 while+and-that orphaned from argue, de23/de64/de97/de110-2026 because+and-main, de62/de63/de75-2026 bound because+main_clause, de120-2026 when+gerund-subject and-clause, de53-2025 sentential which, de28-2026 rather-than+so-that dead movable; corpus diff exactly those 11, 0 false-ban (Oxford-list, shared-subject VP, and-because, reporting-verb and-that de66-2025 kept) | check.js 13 synthetic asserts (de100/de62/de64/de53 fronted rejected + original accepted; de66 trailing, de12-2026 and-because fronted, de71-2025 Oxford by-gerund trailing accepted); pins recount exact: movable 5,860->5,849, initial/medial/final forms 6,111/3,768/6,039 -> 6,096/3,756/6,024, precedence 18,991 unchanged, altOrdersChecked 2,373->2,371 | Minor kept: de60-2025 if+main merged chunk (C22, accepted order keeps scope); merged chunks generally where accepted order is scope-correct |

Pins recounted exact, no threshold loosened (combined C18+C25
pins as above; both patches applied clean in sequence and the
merged tree passed first full check run).

Verification: `node check.js` exit 0 on the merged tree (log
read to end, 594 lines, `check.js: OK` + `exit=0`; confirm10
C18/C24 corpus guard nmodCoord 41 / hintHeads 13, confirm9 +
confirm10 C25/C26 guards OK, movableGroups40 5,849,
altOrdersChecked 2,371); `node qa/ui-qa.mjs` exit 0 at
390/1440 (console clean, no overflow, tab3 exercise, de108/de113
pairing, guided, bad-hash); C32 mutations 7/7 + 5/5 + 13/13 +
17/17 = 42/42 rejected in this check run, directBad 0 — real
mutation holes 0 (I15/I16 check-layer only and fake-valid 9
remain declared runtime residuals as before). Not merged, not
deployed; independent confirmation sample (60 Tab3 + 24 alt)
and separate Owner approval gate merge/deploy.

## Confirm12fix integration (2026-12-23, base `b1a2823`)

Owner authorisations verbatim: "Xác nhận, cứ xử lý repo Language
Lab tiếp đi"; "Tao xác nhận"; "Xử lý cho tao xong cái Language
Lab đi"; "Nâng tiến độ lên". Confirmation12 samples reopened
C01/C08/C11 (Tab 1 integrated definition) and C25 (adjunct/PP
severed from colon/relative clause); two slices integrated
(C01 patch -> C25 patch, both clean on `b1a2823`), plus the
integrator extension of the C25 out-of-scope pool the slice
declared. No merge, no deploy.

| Class | Candidates (corpus scan, hand-read) | Fixed | Guard | Residual |
|---|---|---|---|---|
| C01/C08/C11 Tab 1 integrated definition | 65 prompts with stance `integrated`, 70 analysis/pitfalls lines mentioning "tích hợp" (49 prompts) hand-read in full incl. label/position; hierarchy keyword scan over academic + all fragments | 10 edits / 3 clusters: de94-2026 analysis+label+position (education = goal, storytelling = means -> shared purpose, neither side merely a means), de41-2025 fragments analysis (education = core -> matches academic equal split), de63-2025 analysis+pitfalls+label (stronger-factor judgement -> neither stronger in general + mechanism roles); 62/65 already consistent | `fix/confirm12_c01.py --check` wired into check.js: pin 65 prompts/70 lines, hierarchy-definition regex banned on every Tab 1 line, old strings absent academic+fragments, de94/de41/de63 pins; pre-check FAIL on unfixed, CHECK OK after | Minor kept: de73-2026 foundation/reinforcement wording (matches label/position), de146-2026 "quy mô giới hạn" vs significant share each side |
| C25 adjunct/PP severed from colon/relative clause | Pool hand-read in full: colon adjunct/PP 25 copies/22 sentences, relative adjunct/PP 82/54 (that-clause complement excluded), PP/adjunct before second main clause 51/28, instead-of corpus-wide 75/55, finite-verb adverbial 23/18 | Ban independent movable 29 copies (instead-of governed by colon clause de117/de89/de108, without-gerund de132, by-participle de153/de146, finite-verb-swallowing adverbial de61/de31/de97 x3, relative-clause complement PP de14 x2/de4 x2/de2 x2/de47/de56/de111 x3, nested non-finite PP de94/de35 x3, to-infinitive complement de17/de154 x2); bound where+without 5 copies (de43 x3, de118 x2) as one movable group | check.js CONFIRM12 fixtures: de117 front reject + original accept, de14 front/final reject + original accept, de43 split reject + bound accept, de141 during frame-PP keep front accept; rescan colon 25->12 / relative 82->59, all keep, 0 blocking colon/relative left in pool | Keep hand-read minor: main-clause-governed adjunct, frame PP during/under, rather/without same-subject contrast, finite while/because fronting scope-widening |
| C25 extension (integrator): instead-of subject change / because-of severed / adjunct-PP before and-so clause | Movable single-chunk corpus scan hand-read in full: instead-of 69 copies/51 sentences, because-of 18/14, adjunct/PP immediately before and/so/but main clause 14/9; named de6/de97/de50/de36/de73/de19/de67/de131 all hand-read | Ban 30 copies: instead-of implicit subject != main subject or broken contrast pair 19 (de6-2025 reusing, de15 trend appositive, de35 limiting, de58 rumours, de59 memorising, de71 addressing x2, de15-2026 limiting car use, de73 copying x2, de79-2025 driving entire way, de97 entering low-paid work, de112 experiments, de1 passing drafts, de6-2026 rebuilding, de79-2026 solving shortages, de100 driving); because-of swallowing so-clause / severing relative that-clause 2 (de47, de56); adjunct/PP before second and/so clause reattaching to second clause at final position 9 (de36 messaging group, de73 by observing x3, de19 for its gains, de67 without travelling, de131 through lifestyle x3); rescan banned still movable 0 | check.js CONFIRM12FIX fixtures: de6 front reject + original accept, de50 because-of after that-clause keep front accept, de73 final reject + original accept, de101 among-people keep final accept | Keep hand-read minor: instead-of same-subject 35 sentences, because-of after that-clause scope-widening (de50/de69), de101 among people / de121 reporting "it is claimed" / de46 after-change (final already rejected) |

Pins recounted exact, no threshold loosened: movable groups
5,921->5,890 (C25 slice) ->5,860 (extension -30), precedence
pairs 18,991 unchanged, final/initial/medial forms
6,095/6,167/3,821 -> 6,039/6,111/3,768; altOrdersChecked
2,372->2,373 (ban de1 guided instead-of opens the natural
final "for example" order, hand-read). Cloze/frame/cue/chip
pins unchanged.

Verification: `node check.js` exit 0 first merged run (log read
to end, `check.js: OK` + `exit=0`; confirm12_c01 CHECK OK,
confirm11_c15 CHECK OK, confirm10 C18/C24 corpus guard
nmodCoord 37 / hintHeads 13, confirm9 + confirm10 C25/C26
guards OK); `node qa/ui-qa.mjs` exit 0 at 390/1440 (console
clean, no overflow, tab3 exercise, de108/de113 pairing,
guided, bad-hash); C32 mutations 7/7 + 5/5 + 13/13 + 17/17 =
42/42 rejected in this check run, directBad 0 — real mutation
holes 0 (pins exact, -1 mutation rejects; I15/I16 check-layer
only and fake-valid 9 remain declared runtime residuals as
before). Not merged, not deployed; independent confirmation
sample (60 Tab3 + 24 alt) and separate Owner approval gate
merge/deploy.

## Confirm11fix integration (2026-12-23, base `4b9afdd`)

Owner authorisations verbatim: "Xác nhận, cứ xử lý repo Language
Lab tiếp đi"; "Tao xác nhận"; "Xử lý cho tao xong cái Language
Lab đi"; "Nâng tiến độ lên"; "Language Lab này quá lâu rồi".
Confirmation11 samples reopened C15/C18/C22/C24/C25/C26/C27; two
slices integrated A (C18/C24/C15) -> B (C22/C25/C26/C27), both
patches applied clean on `4b9afdd`, no anchor conflict, pins
recounted exact by the slices and verified merged. No merge, no
deploy.

| Class | Candidates (corpus scan, hand-read) | Fixed | Guard | Residual |
|---|---|---|---|---|
| C18 PP-head object label | 163 narrow candidates (prep + article + 1-3 modifiers before object/subject/complement slot) hand-read; 14 true (level x3 de49, task de52, teacher time x2 de75, passage x3 de58-2026, society de11, system x3 de55, message de136-2026), 149 rejected (gerund object, phrasal verb, because/where/whether clause, adjective complement) | 14/14 derivation post-pass in `fullreadRelabel` (phrasal-verb particles excluded); labels object-head 2721->2709, PP-head 3405->3417; rescan 163->149, 0 overreach | 7 true + 2 keep fixtures (take on stage, spending money); label pins recount exact | — |
| C24 participle hint finite verb | 222 hints with "phân từ" + 104 wide -ed/-en spans hand-read; only moved x2 (de83-2026) wrong | 2/2: finite-verb exclusion only counts auxiliaries in the same clause segment as the span (wh-clause boundary), hint idempotent vs Homes-built rule; participle hints 222->220 | moved + 3 participle-keep fixtures + de83 corpus key | Remaining candidates hand-read true participle/passive/perfect/modifier |
| C15 device-independent vs Tab 2 | 45 Tab 2 terms with "không phải ..." condition vs model sentence hand-read; only device-independent access wrong (de58-2026 conclusion + same shape de50-2025) | `fix/confirm11_c15.py` (apply + `--check`, wired into check.js): conclusions all layers -> "need device-free access"; Tab 2 de58-2026 term -> device-free access with device-independent access as distinguished near-synonym; "không phụ thuộc thiết bị" 0 in 4 files | confirm11_c15 CHECK OK in check.js | device-independent remains only as distinguished near-synonym |
| C26 reporting parenthetical final | 20 copies / 7 sentences medial reporting chunk not movable hand-read | 17 copies / 6 sentences movable initial/medial/final, subject comma dropped when parenthetical leaves medial position; final order accepted 17/17, render clean | de59 final accept + render exact fixture | de54-2025 "some people believe," x3 after complement before while kept not movable (final scope ambiguous, minor) |
| C22 gerund subject coordination cut | Shape scan exactly 1 part (de57-2025 b2s2; de70 false positive PP) | Derivation relabels first chunk role adverbial -> subject_np (chunk copy, no data edit); only original order accepted | de57 role subject_np fixture | — |
| C25 rather/without severed | 220 rather + 208 without movable parts; governing-clause pool rather 78/65 sentences, without 46/38 hand-read in full | 40 bound groups (adjunct bound to governing because/while/when/if/since/where clause) + bans where governing clause is that-clause / second main clause / just-as / when-who complement / main-VP-swallowing chunk; 46 pool copies kept (main-clause governed, grammatical scope-reattach = minor per CONFIRM9) | de49/de127 fronting reject, de3 bound accept + split reject fixtures | 46 kept scope-reattach minor, not chased |
| C25+C27 medial subordinate + PP closing comma | 25 orders/20 parts (E2) + 49 orders/38 parts (E3) hand-read; blocking when PP attaches to subordinate clause (de113 for-space et al.) | Medial comma-closed form in UI `movableForm` + checker `renderedTextParts`, derivation adds medial form when part has movable PP, `assembleChunkText` keeps closing comma before PP while subordinate clause open; E2 rescan 1 false positive (de53-2026 original order) | de113 closing-comma render exact fixture | de113 missing opening comma minor; frame-PP sentence-final minor |

Pins recounted exact, no threshold loosened: movable groups
5,988->5,921, precedence pairs 19,027->18,991, final/initial/
medial forms 6,122/6,193/3,832 -> 6,095/6,167/3,821; labels
object-head 2,709 / PP-head 3,417; altOrdersChecked 2,367->2,372;
cloze 5,125 / answers 9,420, frame slots 23,644, cue entries
14,610, chips 2,938 unchanged.
Verification: `node check.js` exit 0 first merged run (log read
to end, `check.js: OK` + `exit=0`; confirm11_c15 CHECK OK;
confirm10 C18/C24 corpus guard nmodCoord 37 / hintHeads 13;
confirm9 + confirm10 C25/C26 guards OK); `node qa/ui-qa.mjs`
exit 0 at 390/1440 (console clean, no overflow, tab3 exercise,
de108/de113 pairing, guided, bad-hash; screenshots unchanged,
report refreshed); mutation suite 59 official — real holes 0
(I15/I16 check-layer only, declared runtime residual; I17
superseded by I17b REJECT), fake-valid 9 declared (I10 I11 I12
I13d I14 I18 I20 I25 I28), C32 mutations 7/7 + 5/5 + 13/13 +
17/17 = 42/42 rejected in this check run.
Not merged, not deployed; independent confirmation sample
(60 Tab3 + 24 alt) and separate Owner approval gate
merge/deploy.

## Confirm10fix integration (2026-12-23, base `f9d1b10`)

Owner authorisations verbatim: "Xác nhận, cứ xử lý repo Language
Lab tiếp đi"; "Tao xác nhận"; "Xử lý cho tao xong cái Language
Lab đi"; "Nâng tiến độ lên"; "Language Lab này quá lâu rồi".
Confirmation10 samples reopened C18/C24/C25/C26/C28; three
slices integrated in order C28 data (`fix/confirm10_c28.py
--apply` + `--check`) -> C18/C24 JS patch -> C25/C26 JS patch,
both patches applied clean, no anchor conflict. No merge, no
deploy.

| Class | Candidates (corpus scan, hand-read) | Fixed | Guard | Residual |
|---|---|---|---|---|
| C28 cue fragment | Expanded pool over every cue copy incl. shared intro/conclusion + fragments-only universe (18,410 unique EN+cue): 951 new candidates hand-read, 616 rejected (tough-construction, object-gap, passive/complete constituent, pure list truncation minor) | 335 edits / 541 copies (source 34 = 2025:12 + 2026:22, overlay 27, fragments 480) + 84 bracket syncs; remaining confirmed 0 | `fix/confirm10_c28.py --check` wired into check.js: old cue absent at exact EN, new-cue copy pins per layer, bracket patterns absent, expanded pool pin 1,868 / sha256 cfa45555…f42c6a31 | Reject pool hand-read kept (616); pure list-truncation minor kept by design |
| C18 coordination head label | 173 slots `danh từ bổ nghĩa` + and/or hand-read; 136 coordination heads mislabelled modifier (PP-head 63, object 49, subject 24), 37 true shared-head modifiers | 136/136 derivation post-pass (shared-head only for hand-read triples / narrow head set, governing context scanned back over lists); labels modifier 1613->1477, PP-head 3342->3405, object 2672->2721, subject 3031->3055; chips 2,938 unchanged | Named fixtures 14 positive + 6 negative shared-head; corpus guard nmodCoord 37 exact; label pins recount exact | Ambiguous shared-head judgements declared in slice report (surveillance/health modifiers kept; workload/congestion/shade heads) |
| C24 cloze hint head | 43 participial/adjective hint candidates hand-read; 13 wrong head (participle 4: supervised->training, reduced->guidance, promised->windows x2; adjective 9) | 13/13 hint derivation jumps modifier noun to true head at NP boundary; 0 correct hints changed | Named fixtures 7 positive + 4 negative; corpus guard hintHeads 13 exact | 32 remaining candidates hand-read true head/NP/complement |
| C26 medial clause | 2,928 rejected medial orders; 48 clean comma-pair shape (once 19, because 13, although 10, while 6) hand-read natural | 48/48 medial comma-pair derivation + checker acceptance; 46 verb-object wedges still rejected | confirm10 C25+C26 guards in check.js | 2,875 other medial orders still rejected (missing opening comma / scope) — minor, no blanket loosening |
| C25 at-a-time/when + gerund subject | 12 at/on time-noun + when/where candidates hand-read; gerund-subject movable scan exactly 1 (de85) | de64 bound, de69/de111/de121 restrictive-when banned, de85 gerund subject banned; de153/de101/de56 controls kept | confirm10 C25+C26 guards; pins movable 5,996->5,988, forms final 6,128->6,122 / initial 6,199->6,193 / medial 3,790->3,832, precedence 19,027 unchanged | — |

Pins recounted exact, no threshold loosened: movable groups
5,988, precedence pairs 19,027, final/initial/medial forms
6,122/6,193/3,832; cue entries 14,610 unchanged (C28
lengthened cue text, entry count same); frame slots 23,644,
cloze 5,125 / answers 9,420, chips 2,938, altOrdersChecked
2,367. Older python guards reconciled narrowly where C28 cue
completions changed copy counts / candidate pools, entrants
and leavers hand-read as confirm10 completions of the same
cues: reopen4 object_cut hash (219 unchanged); reopen5
a_content_next 469->470, a_more_next 55->54,
e_transitive_final 31->32, control-pace copies source 1->2 /
overlay 0->1; reopen7/reopen8 fragment copy pins 0->2 each
(coach / online-reference-tools); confirm9 fragment pins
0->1 x3 (public-transport / vegetable-gardens /
paying-for-students left extensions), confirm9 pool
1,171->1,168.
Verification: `node check.js` exit 0 (log read to end,
`check.js: OK` + `exit=0`; confirm10 C18/C24 corpus guard
nmodCoord 37 / hintHeads 13; confirm10 C25+C26 guards OK;
confirm10_c28 guard CHECK OK; first run exit 1 only on the
six older-guard pins above, recounted and re-run clean);
`node qa/ui-qa.mjs` exit 0 at 390/1440 (console clean, no
overflow, tab3 exercise, de108/de113 pairing, guided,
bad-hash; screenshots unchanged, report refreshed); mutation
suite 59 official — real holes 0 (I15/I16 check-layer only,
declared runtime residual; I17 superseded by I17b REJECT),
fake-valid 9 declared (I10 I11 I12 I13d I14 I18 I20 I25 I28),
C32 mutations 7/7 + 5/5 + 13/13 + 17/17 rejected.
Not merged, not deployed; independent confirmation sample
(60 Tab3 + 24 alt) and separate Owner approval gate
merge/deploy.

## Confirm9fix integration (2026-12-23, base `87bb821`)

Owner authorisations verbatim: "Xác nhận, cứ xử lý repo Language
Lab tiếp đi"; "Tao xác nhận" (apply fullread fixes); "Xử lý cho
tao xong cái Language Lab đi"; "Nâng tiến độ lên" / "Language
Lab này quá lâu rồi" (17:34 23/12). Confirmation9 samples
reopened C18/C24/C25/C28; four slices integrated in order
C28 data -> C24/C25/C18 JS (C18 check.js anchor conflict after
C24/C25 insertions resolved by hand: guard block placed after
the C18/C19/C20 guards, before the C25 block), plus the C25
out-of-scope to-infinitive scan below. No merge, no deploy.

| Class | Candidates (corpus scan, hand-read) | Fixed | Guard | Residual |
|---|---|---|---|---|
| C28 cue fragment | 1,195 generator hits over 25,951 cue copies; 48 confirmed (37 transitive/constituent cut + 11 quantified-time/constituent cut) | 48 edits / 153 copies (source 73 = 2025:24 + 2026:49, overlay 55, fragments 25); remaining confirmed 0 | `fix/confirm9_c28.py --check` wired into check.js: old cue absent at anchor, new-cue copy pins per layer, candidate pool pin 1,171 / sha256 dd842ac9…651c50 | Borderline minor kept by design (able to teach, intended to compare, cannot change alone, fundamental duty to supervise, boredom is a reason to choose, find out + wh) |
| C24 cloze masked frame | 5,125 cloze frames learner-visible; 246 masking candidates (190 wrong-span region, 177 answer/variant leak, overlap 121) | 246/246 derivation fix (`clozeFrameMaskInfo` frame↔sentence alignment before ordinal/partial; partial fallback narrowed to span text, correct side); changed set = candidate set exactly; cloze line/hint masking 0 changed | Corpus guard in check.js: exact 5,099 + placeholderLiteral 6 + insidePlaceholder 20 = 5,125, unaligned/wrongRegion/leak/blankBad 0; 6 named fixtures (de49/de138/de33/for-[PH]/than-[PH]/span-in-placeholder) | 20 span-inside-placeholder frames keep 0 blank in frame (answer covered by slot, no leak; cloze line still blanks) — declared, Owner decision if frame blank wanted |
| C25 rather/so severed complement | 344 parts containing rather-than/so-that (252 movable chunk + 92 contains-only), all accepted orders rendered, risk parts hand-read; 22 blocking parts | 22/22 ban/bound/checker-wedge; accepted-order diff: 83 orders newly rejected (all hand-read blocking/scope-change), 5 newly accepted (bound rather+and-causes fronting, natural) | 27 named asserts + negative controls (rather-Ving/so-that-complete/rather-NP fronting kept) | Grammatical scope-reattach minor kept by design (because before rather-than de15/de28/de56/de57/de83 etc.), listed in slice report |
| C25+59 to-infinitive complement | 59 parts movable to-chunk after VP with no rather/so (31 unique sentences), all accepted orders hand-read: 53 complement of catenative VP (tend 10, struggle 18, learn 7, choose 5, begin 4, continue 3, expect 2, find/make-it-easier 3, seem 1), 6 purpose adjunct after complete VP (compete 3, return/walk/go 1 each) | 53/53 movable ban + checker sever (fronting before VP, or main/relative/VP/complement/subject/that-clause wedged between VP and to-complement); 6 purpose adjuncts stay movable (fronting natural, same scope); remaining movable to-after-VP = 6 purpose only | Named asserts: tend/learn fronting rejected, which-relative wedge rejected, for-example parenthetical (want, for example, to travel) + compete/return purpose fronting accepted | Parenthetical wedges (linker/PP/because/although/while/instead-of/noticing between VP and to-complement) kept as grammatical; awkwardness minor |
| C18 slot-label derivation | 8,294 frames / 23,644 slots; precise+extra candidate lists hand-read; corpus diff 215 slots / 208 records hand-read | 215/215 (obj->subj 60, obj->PP 46, obj->nmod 37, obj->comp 15, subj->PP 14, PP->nmod 11, subj->nmod 10, subj->comp 4, obj->amod 6, subj->app 3, PP->amod 3, obj->adv 3, obj->apred 1, subj->amod 1, subj->obj 1); new label `danh từ đầu cụm đồng vị` (3); de90 frame-label override resolved (allowlist 6->5); chips 2,924->2,938 | Named guards: 3 confirm9 findings (de84 responsibility complement, de14 access appositive, de111 authority subject) + same-shape positives/negatives; label-count pins recount exact | Generic `nội dung` residual by design (does not teach wrong anatomy); remaining precise/extra candidates hand-read false positives |

Pins recounted exact, no threshold loosened: movable groups
6,060 -> 5,996 (C25 rather/so -11, C25+59 to-complement -53),
precedence pairs 19,147 -> 19,027 (-2 -118), final/initial/
medial forms 6,188/6,259/3,850 -> 6,128/6,199/3,790; cue
words 14,610 unchanged (C28 lengthened cue text, cue count
same); frame slots 23,644, cloze 5,125 / answers 9,420,
chips 2,938.
Verification: `node check.js` exit 0 (log read to end,
`check.js: OK` + `exit=0`; C24 masked-frame guard exact
5,099/placeholderLiteral 6/insidePlaceholder 20, leak 0;
confirm9 C25 guards OK; confirm9_c28 guard OK; older reopen
pool pins recounted exact where C28 cue expansions changed
candidate pools — reopen4 sub_in_last6 217->223, sub_broad
96->97, object_cut 220->219; reopen5 a_content_next
470->469, c_verb_particle 66->67; reopen7 a2_rel_before
84->81, c5_ly_final 175->174; reopen8 a6_wh_content_after
66->65, c2_ewn_final_after hash recount; reopen3 drive-
families cue pin extended to the C28 completion;
altOrdersChecked 2,364->2,367); `node qa/ui-qa.mjs` exit 0
at 390/1440 (console clean, no overflow, tab3 exercise,
de108/de113 pairing, guided, bad-hash; screenshots
unchanged, report refreshed); mutation suite 59 official —
real holes 0 (I15/I16 check-layer only, declared runtime
residual; I17 superseded by I17b REJECT), fake-valid 9
declared (I10 I11 I12 I13d I14 I18 I20 I25 I28), C28
mutations 7/7 reject.
Not merged, not deployed; independent confirmation sample
(60 Tab3 + 24 alt) and separate Owner approval gate
merge/deploy.

## Fullread integration (2026-12-23, base `1f6921c`)

Owner authorisations verbatim: 21/12 "Xác nhận, cứ xử lý repo
Language Lab tiếp đi"; 23/12 08:49 "Chốt điểm dừng: confirm8
không sạch thì đọc sửa tay 100% Tab 3 assembly và route phụ,
không vá theo mẫu nữa"; 23/12 10:35 "Tao xác nhận" (apply
fullread fixes despite execution-risk warning, no merge/deploy);
23/12 15:39 "Xử lý cho tao xong cái Language Lab đi".
Manifest 10,951 units (Tab3 8,294 + alt 1,566 + pair both-alt
1,091); findings 696 = 429 blocking / 267 minor. Slices:
A source (17 blocking + 3 raised, 160 changes, sync 53+13,
stale 0, idempotent), B overlay (102/103 blocking stored,
389 edits/340 records, join 356/356; alt-only `2025-01:B13`
applied by integrator; 23 frame overrides mirrored to source,
36 source records), C JS label (172 blocking/78 minor scope,
slot diffs 2,185, aligned null 3->0; F08 `small` hand-masked),
D JS movable (136 blocking: 131 all-units-changed, 2 some,
3 unchanged at slice stage), E guard (19/25 real holes closed
in slice, remaining 6 derivation L01/L03/H01/H03/H06/H07
closed by C + integrator H01/H07 hint fixes). Integrator
residual fixes: B6 parenthetical comma renderer, governed-PP
fronting ban, rather-than that-clause scope, discourse-after-
because ban, Oxford/list comma render, bare frame PP
`in general` derivation (`2026-01:B03`, corpus scan exactly
1 chunk), finite subordinate colon-fronting exemption
(`2026-12:F12-23`, 86/96 candidates front-accepted, sample
hand-read; reduced clauses stay rejected), and-independent-
clause exemption for although+and-main (de128).
Pins recounted exact, no threshold loosened: movable 6,060,
precedence 19,147, final/initial/medial forms
6,188/6,259/3,850, cloze 5,125 / answers 9,420, frame slots
23,644, cue words 14,610, chips 2,924, stored movable raw
2,495 / main-adjunct 426, altOrdersChecked 2,364.
Verification: `node check.js` exit 0 (log read to end,
`check.js: OK` + `exit=0`, all python class-closure guards
pass); `node qa/ui-qa.mjs` exit 0 at 390/1440 (console clean,
no overflow, tab3 exercise, de108/de113 pairing, guided,
bad-hash); mutation suite 59 official — real holes 0
(I15/I16 check-layer only, declared runtime residual),
fake-valid 9 declared, C28 7/7 reject; D harness enumeration
accepted 21,417 orders, guard capital-common-mid 0 /
fragment 0. Blocking resolution 427/429 fixed or
false-positive/misidentified; residual 2 findings / 2 units
(`2025-13:F13-B07` by-agent unit, `2026-05:2026-05-B10`
when-comparing unit) declared in `remaining-issues.md`
§fullread with minor residuals by slice. Not merged, not
deployed; coordinator independent confirmation sample and
separate Owner approval gate merge/deploy.

## Reopen8 integration (2026-12-23, base `7856db5`)

Confirmation7 samples on `7856db5` reopened C18 (slot-label
derivation: Tab3 4/60 blocking, PP-head/object labelled
modifier/subject), C24 (cloze hint POS/function mismatch, in
the same 4/60) and C28 (alt cue fragment, alt route 2/24);
guided 0/2. Owner confirmation verbatim: "Xác nhận, cứ xử lý
repo Language Lab tiếp đi" — authorised; Owner 2026-12-23
08:49: "Chốt điểm dừng: confirm8 không sạch thì đọc sửa tay
100% Tab 3 assembly và route phụ, không vá theo mẫu nữa".
Blocking only per the 39 frozen classes; minor residuals in
`remaining-issues.md` §0.8. No ovb slice this round. Slices:
JS label derivation in `language-lab.js` (PP head labelled
modifier after prep+determiner+participle/adjective, subject
head labelled modifier before finite verb, predicative
adjective labelled modifier, modifier labelled subject,
PP head labelled subject, object labelled subject after
governing verb) — integrator recount on synced data (old vs
new derivation over the synced overlay): exactly 32 label
diffs (modifier -> PP head 5, modifier -> subject 3,
adjective-modifier -> predicative 10, subject -> modifier 2,
subject -> PP head 3, subject -> object 9), every diff
hand-read in EN context, negative controls school buses /
university graduates / root causes / delivery address /
embedded-clause subjects kept, 19 positive + 6 negative named
label asserts in `check.js`; JS cloze-hint derivation
(verb hint on subject noun, adjective hint on perfect
participle, verb hint on participle modifier) — exactly 12
hint diffs (help/delay/decline -> subject noun,
demonstrated x2/caused -> perfect participle,
offered x2/added x2/sent/caught -> participle modifier),
every diff hand-read, negative controls has disadvantaged
citizens / have limited time / generate costs kept, 9
positive + 3 negative named hint asserts in `check.js`;
source `fix/reopen8_source.py` (13 unique cues / 23 source
copies: (a) ditransitive/content-verb complement cut 9,
(b) NP + bare time adjunct 1, (c) expect/need complement cut
3 — candidate pools hand-read over body+intro+conclusion
14,374 records / 22,253 cues, reject pools pinned; de34
"expect serious violence" graded minor in confirmation7,
hand-checked blocking (standalone suggests expecting
violence, opposite of expecting detection), fixed),
integrator `fix/reopen8_sync.py` (19 mirrors: overlay 14 cue
fields, fragments 5; alt-only records declared 0). Pins
recounted exact on synced data: label pins subject 2,426 /
object 2,526 / noun-modifier 1,549 / PP-head 3,232 /
adjective-modifier 1,800 / predicative 48 / adverbial 174,
chips 3,985 (3,988; self-esteem x3 loses adjective-phrase
chip); movable groups 4,885 / precedence pairs 20,413 /
record vocab 7,376 / final+initial+medial forms
5,078+5,139+2,623 / frame slots 23,643 / cue words 14,607 /
cloze answers 9,421 / analysis 1,854 / pitfalls 1,943 /
substitutionTest 108 / chain 2,520 / guided 2 / equivalent
groups 0 unchanged; altOrdersChecked 2,296, cloze 5,125
(variants 2,177, null 3,169), assembly 8,592 parts (movable
4,094, alt orders 4,021, chunks 34,317), attestation
2,534/706, classifier 16,286 records unknownFn 0 reviewFn 0,
cues 12,085+13,855, semiChunks 33 (semiMedialBad 0). Older
guard reconciled narrowly, entrants/leaver hand-read
complete, not loosened: reopen4_source sub_in_last6
208 -> 209 (completed cues "return to a public promise
months after it was first announced" and "tell readers where
incidents are concentrated" enter, hand-read complete;
completed "misinterpret a question until the teacher asks
them to explain their reasoning aloud" leaves) and sub_broad
94 -> 93 (same completed until-cue leaves). Pipeline
`reopen8_source -> reopen8_sync` (no ovb) from the `7856db5`
archive reproduces 2025/2026/academic-v2/fragments
byte-exact; re-run zero-hash. Integrator hand-read on synced
data: all 32 label diffs + all 12 hint diffs in EN context,
all 13 unique cue EN contexts (23 copies), reopen4 pool
entrants/leaver — all correct/faithful. `node check.js`
exit 0 (reopen8 python guards wired in and 0, labelBad 0,
chipBad 0); UI QA exit 0 at 390/1440 incl. guided + bad-hash
+ de108/de113 pairing locks, screenshots byte-identical
(only `qa/ui-qa-report.json` refreshed). Not
complete/merge-ready: confirmation8 sample of the reopened
classes gates merge/deploy; per Owner 2026-12-23, if
confirm8 is not clean the next step is a 100% hand-read fix
of Tab3 assembly and alt routes, not another sample patch.
No merge/deploy/main.

### Per-class reopen8 table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C18 slot labels | PP-head/object modifier/subject detectors (modifier-in-PP 73, modifier-before-finite 98, subject PP-chain 52+49, subject verb-governed 22, subject to-inf 31, modifier complement 22, subject after-adv/comma 34, reduced-relative 6, modifier object-head 9, clause-initial finite 19) over 8,294 records / 23,643 slots, every label diff hand-confirmed | JS derivation fixed 32 slots (PP head 8, subject 3, predicative 10, modifier 2, object 9), negative controls kept | 19 positive + 6 negative named asserts + expectedLabels46/chips recount in check.js | object label for PP head after `for` is existing convention; heuristic POS ambiguities remain (§0.8) |
| C24 cloze hint POS | hint derivation vs slot-role detectors over 5,125 cloze (verb-hint subject-noun 7, adj/part-hint after have 17 / after be 28, verb-hint after det 98, noun-hint verb-position 8, adj-hint prev-nounish 51, verb-hint NP-internal 82, others 0-3), every hint diff hand-confirmed | JS derivation fixed 12 hints (subject noun 3, perfect participle 3, participle modifier 6), negative controls kept | 9 positive + 3 negative named hint asserts in check.js | shapes outside the scanned derivation patterns not claimed (§0.8) |
| C28 alt cue fragment | body+intro+conclusion 14,374 records / 22,253 cues; pools (a) ditransitive wh/that/to/if + content-verb control + wh-content control, (b) time-adjunct final/inside + days/hours control, (c) expect/want/need to/that/wh/participle, all hand-read | 13 unique cues / 23 source copies completed verbatim; overlay 14 + fragment 5 mirrors | reopen8_source `--check` old absent / exact counts / pool pins + reopen8_sync `--check`, in check.js; reopen4 pool pins reconciled (entrants/leaver hand-read) | complete NP/VP cues legit (reject pools pinned); "I give priority" + to-PP minor left (§0.8) |

## Reopen7 integration (2026-12-23, base `b88af31`)

Confirmation6 samples on `b88af31` reopened C18/C19 (slot-label
derivation), C25/C26 (movable adjunct derivation/order acceptance),
C28 (alt cue fragment) and C31 (alt-route stale mechanism). Owner
confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Blocking only per the 39 frozen classes;
minor residuals in `remaining-issues.md` §0.7. No ovb slice this
round. Slices: JS label derivation in `language-lab.js`
(coordinated verb after comma; clause-initial / reporting-verb /
relative / before-clause subject head; PP head before participle /
adverb / relative postmodifier; modifier labelled object-head
before causes/address/setting/spending/gains; every+time-noun) —
integrator recount on synced data: exactly 79 label diffs
(object-head -> subject 28, noun-modifier -> subject 5,
adjective-modifier -> subject 3, noun-modifier -> PP head 14,
adjective-modifier -> PP head 6, object-head -> noun modifier 17,
object-head -> time head 4, modifier -> main verb 2; slice
reported 80 on base data, pin deltas match 79 exact; negative
controls property/ethics/university graduates/safe walking/
library building/disease risks kept), 15 named label asserts in
`check.js`; JS movable derivation (where-relative/complement
strip 17 groups, adjunct-group splits 10 groups -> +10,
rather-than derive +5 groups / -5 precedence pairs) — exactly 32
parts changed, hand-read all, 13 named order asserts (accept +
reject) in `check.js`; source `fix/reopen7_source.py` (30 unique
cues / 44 source cue copies: (a) relative-clause transitive-verb
object cut 12, (b) comparative than-fragment 1, (c) NP+NP /
NP+adverb verb cut 17 — candidate pools hand-read over
alt+primary 14,374 records / 22,253 cues, reject pools pinned —
plus 3 de48-2025 alt-route record edits: S4 stale cost claim
rewritten to the school-lessons mechanism in both alt copies,
integrated alt S6 synthesis affordability claim removed;
EN/VI/idea/words/structure, primary copies pinned unchanged),
integrator `fix/reopen7_sync.py` (31 mirrors: overlay 22 cue
fields, fragments 9; de48 alt records not mirrored, primary/new
EN pins exact). Pins recounted exact on synced data: movable
groups 4,885 (reopen6 pin 4,887; where strip -17, adjunct splits
+10, rather-than +5) / precedence pairs 20,413 (20,418, net -5;
counted AFTER derivation) / record vocab 7,376 /
final+initial+medial forms 5,078+5,139+2,623 / frame slots
23,643 / cue words 14,607 / cloze answers 9,421 / analysis 1,854
/ pitfalls 1,943 / substitutionTest 108 / chain 2,520 / guided 2
/ equivalent groups 0; altOrdersChecked 2,296, chips 3,998,
cloze 5,125 (variants 2,177, null 3,169), assembly 8,592 parts
(movable 4,094, alt orders 4,021, chunks 34,317), attestation
2,534/706, classifier 16,286 records unknownFn 0 reviewFn 0,
cues 12,085+13,855, semiChunks 33 (semiMedialBad 0), label pins
subject 2,438 / object 2,516 / noun-modifier 1,551 / PP-head
3,225 / adjective-modifier 1,813. Older guards reconciled
narrowly, each entrant hand-read complete, none loosened:
reopen3_source b_complement_adjacent 13 -> 14 (de48 alt cue
"makes healthy options understandable", complement inside cue),
reopen4_source sub_in_last6 204 -> 208 (4 completed relative-NP
cues risks/networks/barriers that ...) and frame_any 194 -> 195
(completed make-frame cues + de48 EN rewrite net +1),
reopen5_source d_give_offer_show 77 -> 78 (completed cue "give a
pupil the same ear for sounds", recipient+object inside cue).
Pipeline `reopen7_source -> reopen7_sync` (no ovb) from the
`b88af31` archive reproduces 2025/2026/academic-v2/fragments
byte-exact; re-run zero-hash. Integrator hand-sample on synced
data: 25 label diffs (seed7002, of 79), 25 movable-changed parts
with fronting accept/reject tests (seed7003, of 32), 25 edited
cue copies (seed7001) — all correct/faithful; de48 alt routes
read assembled (lessons S3 -> lessons-understanding S4 -> pupil
label example S5 -> synthesis without affordability claim;
primary route untouched and correct). `node check.js` exit 0
(reopen7 python guards wired in and 0); UI QA exit 0 at 390/1440
incl. guided + bad-hash + de108/de113 pairing locks. Not
complete/merge-ready: a confirmation sample of the reopened
classes gates merge/deploy. No merge/deploy/main.

### Per-class reopen7 table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C18/C19 slot labels | modifier/object-head before finite/participle, modifier after prep+determiner, coordinated verb after comma detectors (91/255/225/112 raw hits) over 8,294 records, every label diff hand-confirmed | JS derivation fixed 79 slots (subject 36, PP head 20, noun modifier 17, time head 4, main verb 2), negative controls kept | 15 named asserts incl. 3 negative controls + expectedLabels46 recount in check.js | predicative adjective labelled modifier + heuristic POS ambiguities remain (§0.7) |
| C25/C26 movable/order | 154 where-initial chunks, 257 multi-id groups (71 with >=2 adjunct heads), 274 rather-than chunks hand-read | 32 parts changed (17 where strip, 10 adjunct splits, 5 rather-than derive), order acceptance verified per changed shape | 13 named order asserts + movable/precedence/forms/chips pin recounts in check.js | because+even-when x4 kept bound; rather-than merely/only+V-ing not derived (§0.7) |
| C28 alt cue fragment | alt+primary 14,374 records / 22,253 cues; pools (a) 83+167+6, (b) 1+33, (c) 31+5+4+25+28+178 unique hand-read | 30 unique cues / 44 source copies completed verbatim; overlay 22 + fragment 9 mirrors | reopen7_source `--check` old absent / exact counts / pool pins + reopen7_sync `--check`, in check.js | complete NP/VP cues legit (reject pools pinned); de78 S1 minor left (§0.7) |
| C31 alt stale mechanism | alt S4-S7 pools D 9 / D3 220 / D2 54 / D4 34 records hand-read against route S3 | de48-2025 only: 3 alt records rewritten to lessons mechanism (S4 x2, S6 synthesis), primary copies pinned unchanged | reopen7_source `--check` record/route-label/primary pins + reopen7_sync de48 pins, in check.js | alt-route systemic residual §0/§2 remains |

## Reopen6 integration (2026-12-23, base `3e375f4`)

Confirmation5 samples on `3e375f4` reopened C22 (Tab3 severed/
merged chunks), C18/C19 (slot-label derivation) and C28 (alt
cue gerund cut). Owner confirmation verbatim: "Xác nhận, cứ xử
lý repo Language Lab tiếp đi" — authorised. Blocking only per
the 39 frozen classes; minor residuals in `remaining-issues.md`
§0.6. Slices: OV-B `fix/reopen6_ovb.py` (58 specs / 78 record
instances: participle/embedded-verb severed 7, object/complement
+ finite contrastive while/although/whereas/even-though merged
37 split + 6 anchored, demonstrative-that/relative severed 7,
anchored subject/VP merges; chunks 34,173 -> 34,215, raw movable
groups 2,375 unchanged), JS label derivation in
`language-lab.js` (gerund-object labelled head-after-preposition
17 fixed, 1 adjective "lasting" kept; finite/base verb labelled
noun modifier burn/bore/override/revisit/download and head noun
labelled modifier children/visitors/investigators/individuals/
Alerts/relations/critics/problems/products/freedom/criteria/
text/guidance fixed; corpus label diff exactly 44 slot diffs,
12 named asserts incl. 2 negative controls in `check.js`),
source `fix/reopen6_source.py` (9 unique cues / 18 source
copies: prep+gerund particle/object cut, gerund+particle object
cut, modifier+head cut, stranded-prep modifier cut; candidate
pools G1/P1/P2/P3/G3 hand-read, reject pools pinned),
integrator `fix/reopen6_sync.py` (overlay 11 cue mirrors,
fragment batch-K 1). Integrator flag pool because/when/if/since
(narrowed 72/199/73/6 instances): hand-sample seed6006
15/15/15/5 plus every narrowed/broad candidate hand-read —
adjunct-role even/especially when/if chunks, stacked
subordinate, that/wh-clause content, embedded-question/
relative when, because-of and since+gerund are legit design,
but complement/VP/adverbial/PP merging a constituent with a
finite because/when/if/since clause is the same blocking shape
as the contrastive splits, so it was fixed corpus-wide in
`reopen6_ovb.py` + guard (83 split + 8 anchored specs, 111
instances; merely-because inside a gerund complement in a
6-chunk part, de69, left and recorded §0.6). Total OV-B: 149
specs / 189 records / 196 rechunks, chunks 34,173 -> 34,317.
Pins recounted exact on synced data: movable groups 4,887
(reopen5 pin 4,768; slice derivation +38, flag pool +81) /
precedence pairs 20,418 (20,410, net +8; counted AFTER
derivation) / record vocab 7,376 / final+initial+medial forms
5,090+5,151+2,635 / frame slots 23,643 / cue words 14,607 /
cloze answers 9,421 / analysis 1,854 / pitfalls 1,943 /
substitutionTest 108 / chain 2,520 / guided 2 / equivalent
groups 0; altOrdersChecked 2,297, chips 3,998, cloze 5,125
(variants 2,177, null 3,169), assembly 8,592 parts (movable
4,103, alt orders 4,030, chunks 34,317), attestation 2,534/706,
classifier 16,286 records unknownFn 0 reviewFn 0, cues
12,085+13,855, semiChunks 33 (semiMedialBad 0). Older guards
reconciled narrowly, each hand-verified, none loosened:
reopen4_ovb/reopen5_ovb chunks pin 34,215 -> 34,317 (flag
pool), reopen4_source sub_in_last6 pool 203 -> 204 (completed
cue "write a short message confirming when they can attend"
enters, hand-read complete), reopen5_source a_content_next
479 -> 480 and c_verb_particle 67 -> 66 (completed cue "find a
relevant section without working through every page" >>
manually, hand-read complete; through now inside cue).
Pipeline `reopen6_source -> reopen6_ovb academic-v2.json
academic-v2.json -> reopen6_sync` from the `3e375f4` archive
reproduces 2025/2026/academic-v2/fragments byte-exact; re-run
zero-hash. Integrator hand-sample on synced data: 25 rechunk
specs (seed6007), 25 edited cue copies (seed6008, of 29
source+overlay), 25 label diffs (seed6009, of 44) — all
faithful/correct; 25 accepted fronting orders of
because/when/if/since adjuncts (seed6010) hand-read natural,
scope preserved. `node check.js` exit 0 (reopen6 python guards
wired in and 0); UI QA exit 0 at 390/1440 incl. guided +
bad-hash + de108/de113 pairing locks. Not complete/merge-ready:
a confirmation sample of the reopened classes gates
merge/deploy. No merge/deploy/main.

### Per-class reopen6 table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C22 severed/merged chunks | ~252 unique chunk sequences hand-read over 8,592 parts / 34,173 chunks, incl. flag pool because/when/if/since narrowed 72/199/73/6 + broad candidates | 149 specs / 189 records rechunked/relabelled, join byte-exact, chunks 34,317, raw movable 2,375 | reopen6_ovb `--check` signatures + narrowed detectors 0 in check.js; severed A–E 0/0 | other severed shapes may remain; merely-because gerund complement (de69) and legit adjunct designs §0.6 |
| C18/C19 slot labels | gerund-object / finite-verb / head-noun-as-modifier detectors over 8,294 records, 44 slot diffs hand-confirmed | JS derivation fixed 44 slots (17 gerund-object, verb/head-as-modifier rest), 1 adjective gerund kept | 12 named asserts incl. 2 negative controls + expectedLabels46 recount in check.js | heuristic POS ambiguities remain (§0) |
| C28 alt cue fragment | alt+primary 14,374 records / 22,253 cues; pools G1 58, P1 12, P2 5, P3 30, G3 21 unique hand-read | 9 unique cues / 18 source copies completed verbatim; overlay 11 + fragment 1 mirrors | reopen6_source `--check` old absent / exact counts / reject pools pinned + reopen6_sync `--check`, in check.js | complete gerund/NP cues legit (reject pools pinned) |

## Reopen5 integration (2026-12-23, base `24cf57c`)

Confirmation4 samples on `24cf57c` reopened C22 (Tab3 severed/
merged chunks), C28 (alt cue fragment) and C32 (invisible-format
normalisation + stance/record key-set + equivalent). Owner
confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Blocking only per the 39 frozen classes;
minor residuals in `remaining-issues.md` §0.5. Slices: JS patch
(C32 normalize NFKC + Cf/default-ignorable strip, stance/record
key-set digest pins 630/8,294, equivalent groups pin exact 0,
mutations 17/17), OV-B `fix/reopen5_ovb.py` (94 specs / 129
record instances, chunks 34,150 -> 34,173, raw movable groups
2,375 unchanged; integrator extended the de115 spec to split
the following object+coordinated-VP complement grain safely /
and irrigate, linker kept inside the subject chunk so the part
stays within 6 chunks), source `fix/reopen5_source.py` (34
unique cues / 58 source fields: 29 slice cues / 50 fields
(a) modifier-head cut 24, (b) turn-into cut 1, (c) particle cut
1, (d) give/offer/show recipient cut 3 — plus 5 integrator
(e) transitive-verb-final object-cut cues / 8 fields, corpus
scan same shape 48 unique hand-read; recipient-only young
adults / slower player hand-checked not blocking, complete NPs
with the verb outside the cue), integrator `fix/reopen5_sync.py`
(overlay 10 fields, fragments 0 changed / 1 pre-existing
completed copy pinned). Pins recounted exact on synced data:
movable groups 4,768 (reopen4 pin 4,756, C22 rechunk derivation
net +12) / precedence pairs 20,410 (20,399, rechunk net +11) /
record vocab 7,376 / final+initial+medial forms
4,956+5,017+2,524 / frame slots 23,643 / cue words 14,607 /
cloze answers 9,421 / analysis 1,854 / pitfalls 1,943 /
substitutionTest 108 / chain 2,520 / guided 2 / equivalent
groups 0; altOrdersChecked 2,297, chips 3,998, cloze 5,125
(variants 2,177, null 3,169), assembly 8,592 parts (movable
4,032, alt orders 3,956, chunks 34,173), attestation 2,534/706,
classifier 16,286 records unknownFn 0 reviewFn 0, cues
12,085+13,855. Older guards reconciled narrowly, each
hand-verified, none loosened: severed-A noun homograph travel+
costs (de145 housing and travel costs is noun coordination),
reopen C28 bad-end exact-cue exception "starts to fall behind",
reopen3_source a_before_coordination pool 103 -> 104 (agree to
report catches >> and allow), reopen4_ovb chunks pin 34,150 ->
34,173. Pipeline `reopen5_source -> reopen5_ovb academic-v2.json
academic-v2.json -> reopen5_sync` from the `24cf57c` archive
reproduces 2025/2026/academic-v2/fragments byte-exact; re-run
zero-hash. Integrator hand-sample on synced data (seeds
5005/5006): 25 rechunk specs, 25 edited cues faithful to EN;
mutation spot outside check.js: stance rename and Cf-disguised
duplicate cue rejected by isUsableOverlay on derived data.
`node check.js` exit 0 (C32 mutations 17/17, reopen5 python
guards wired in and 0); UI QA exit 0 at 390/1440 incl. guided +
bad-hash + de108/de113 pairing locks, shots byte-identical.
Not complete/merge-ready: a confirmation sample of the reopened
classes gates merge/deploy. No merge/deploy/main.

### Per-class reopen5 table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C22 severed/merged chunks | ~476 unique chunk sequences hand-read over 8,592 parts / 34,150 chunks | 94 specs / 129 records rechunked/relabelled, join byte-exact, chunks 34,173, raw movable 2,375 | reopen5_ovb `--check` signatures 0 in check.js; severed A–E 0/0 | other severed shapes may remain (declared) |
| C28 alt cue fragment | alt routes 8,318 records / 11,809 cues; pools a 479+97+56, b 18, c 11+67+2, d 77, e 32 hand-read | 34 unique cues / 58 source copies completed verbatim; overlay 10 mirrors | reopen5_source `--check` old absent / exact counts / reject pools pinned + reopen5_sync `--check`, in check.js | recipient-only / intransitive-final cues legit (reject pools pinned) |
| C32 normalisation/key-set/equivalent | invisible-format disguises (NFKC/Cf/VS), stance/record rename, fake equivalent groups | normalize NFKC+NFC+Cf/default-ignorable strip; stance/record key-set digest pins; equivalent pin exact 0 | mutations 17/17 rejected in check.js; pins exact synced (above) | fake-but-valid entries indistinguishable by contract (declared) |

## Reopen4 integration (2026-12-23, base `be07042`)

Confirmation3 samples on `be07042` reopened C18–C21 (slot
labels/chips), C22 (coordination severing), C25 (rather qua
that), C26 (because+and), C27 (capitalised subordinator
render), C28 (alt cue fragment) and C32 (normalised uniqueness
+ topic/stance key-set). Owner confirmation verbatim: "Xác
nhận, cứ xử lý repo Language Lab tiếp đi" — authorised.
Blocking only per the 39 frozen classes; minor residuals in
`remaining-issues.md` §0.4. Slices: JS patch (C18–C21 43
slots, C25 -8 rather movable, C26 +10 because orders, C27 26
render, C32 normalised uniqueness + key-set mutations 13/13;
pins on base data movable 4,743 / precedence 20,446 / forms
4,991+5,052+2,526 / chips 3,998 / altOrdersChecked 2,297),
OV-B `fix/reopen4_ovb.py` (130 specs / 157 instances / 154
records incl. integrator de53 subject-list merge, chunks
34,247 -> 34,150, raw movable groups 2,375 unchanged), source
`fix/reopen4_source.py` (26 unique cues / 49 source fields:
19 slice cues + 7 integrator object/complement-cut cues —
both named cases engaging experiences that attract / I
largely disagree that the disadvantages outweigh confirmed
blocking C28, corpus scan hand-read 219+ reject pool, 5 more
same shape fixed), integrator `fix/reopen4_sync.py` (overlay
10 fields, fragments 3 fields). Pins recounted exact on
synced data: movable groups 4,756 (JS slice 4,743 on base,
C22 rechunk derivation net +13) / precedence pairs 20,399
(20,446 base, rechunk net -47) / record vocab 7,376 /
final+initial+medial forms 4,943+5,004+2,514 / frame slots
23,643 / cue words 14,607 / cloze answers 9,421 / analysis
1,854 / pitfalls 1,943 / substitutionTest 108 / chain 2,520 /
guided 2; altOrdersChecked 2,297, chips 3,998, cloze 5,125,
assembly 8,592 parts (chunks 34,150), attestation 2,534/706.
Older guards reconciled narrowly, each hand-verified, none
loosened: by-gerund derived pin 29 -> 31 (de143 x2, subject
controls), semicolon movable chunks 30 -> 31 (medial keeps
;), conclusion although-concession movable exempt (de110
rechunked whole, natural both positions), severed-E
between-X-and-Y conjunct exempt (de42/de80), reopen3_ovb
"which is why" relative exempt (de95), reopen C28 bad-end
exact-cue exception "leaving slower learners behind".
Pipeline `reopen4_source -> reopen4_ovb academic-v2.json
academic-v2.json -> reopen4_sync` from the `be07042` archive
reproduces 2025/2026/academic-v2/fragments byte-exact; re-run
zero-hash. Integrator hand-sample on synced data (seed 4004):
25 label/chip slots, 25 accepted orders, 25 rechunk records,
26/26 edited cues faithful to EN; pre-existing residuals
found (2 heuristic labels, 2 accepted-order scope shifts, all
present at base) recorded §0.4, de53 severed subject fixed.
`node check.js` exit 0 (reopen4 corpus guards 0, C32
mutations 13/13, reopen4 python guards wired in and 0); UI
QA exit 0 at 390/1440 incl. guided + bad-hash + de113 pairing
locks. Not complete/merge-ready: a confirmation sample of the
reopened classes gates merge/deploy. No merge/deploy/main.

### Per-class reopen4 table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C18–C21 slot labels/chips | 23,643 slots; 43 slot label/chip diffs hand-read | 43 slots (partial wh-/indirect-question chips, head-noun labels) | reopen4 named units + chips pin 3,998 + label counts in check.js; integrator sample 25 slots | heuristic labels outside candidate classes (de40 access, de83 object at base; §0.4) |
| C22 coordination severing | ~680 unique chunk sequences hand-read over 8,592 parts / 34,247 chunks | 130 specs / 154 records rechunked/relabelled, join byte-exact, chunks 34,150, raw movable 2,375 | reopen4_ovb `--check` signatures 0 in check.js; severed A–E 0/0 | other severed shapes may remain (declared) |
| C25 rather qua that | rather than/instead of inside that-clause movable scan | -8 rather movable groups (fronting rejected) | reopen4 corpus guards orderBad 0 + named units in check.js | — |
| C26 because+and | because/since before independent and-clause scan | +10 because orders accepted, movable net in pins above | altOrdersChecked 2,297 pin + reopen4 guards in check.js; integrator sample 25 accepted orders | 2 pre-existing scope-shift orders at base (§0.4) |
| C27 capitalised subordinator | stacked fronted subordinate render scan | 26 render forms capitalised correctly | reopen4 renderBad 0 in check.js | — |
| C28 alt cue fragment | alt routes 1,631 / cues 11,809; pools sub 203+94, ing-frame 30+194, object-cut 219 hand-read | 26 unique cues / 49 source copies completed verbatim; overlay 10 + fragment 3 mirrors | reopen4_source `--check` old absent / exact counts / reject pools pinned + reopen4_sync `--check`, in check.js | noun+relative cue tails legit (reject pool pinned) |
| C32 normalised uniqueness/key-set | masking mutations double-space/zero-width/NFD + topic copy/delete + stance copy | isUsableOverlay normalises NFC/zero-width/whitespace, topic key-set exact vs lab-topics, stance whole-object uniqueness | mutations 13/13 rejected in check.js; pins exact synced (above) | fake-but-valid entries indistinguishable by contract (declared) |

## Reopen3 integration (2026-12-23, base `2f9aaee`)

Confirmation2 samples on `2f9aaee` reopened C18–C20 (slot
labels/chips), C22 (severed chunk), C23 (cloze instead-of
frame), C25/C27 (semicolon medial forms), C26 (rejected-natural
movable), C28/C29 (alt cue/idea) and C32 (uniqueness/cycle
masking). Owner confirmation verbatim: "Xác nhận, cứ xử lý repo
Language Lab tiếp đi" — authorised. Blocking only per the 39
frozen classes; minor residuals in `remaining-issues.md` §0.3.
Slices: JS patch (labels 270 diffs hand-read, C23 frame guard,
C25/C27 semicolon medial 30/30, C26 movable +54 net, C32
uniqueness topic/guided vocab + chain + paraphrase +
precedence cycle, mutations 5/5), OV-B `fix/reopen3_ovb.py`
(56 specs / 83 records rechunked, chunks 34,237 -> 34,247,
parts 8,592, raw movable groups 2,375 unchanged), source
`fix/reopen3_source.py` (54 unique cue/idea edits, 112 source
fields), integrator `fix/reopen3_sync.py` (overlay 32 fields,
fragments 24 fields) plus integrator fixes: 7 OV-B specs
amended so every part stays within the 3–6 chunk assembly
contract and round38 severed-B stays 0 (de49 that-clause whole,
de134 relative+VP whole, de50 relative split, de57 such-as PP,
de29/de139 VP+complement split; guard not loosened), and
`assembleChunkText` period-before-medial-linker/final-adjunct
render fix from the hand-sample (19 accepted orders rendered
". for example, …" / ". by …", now comma; 3 p.m. legit remain).
Pins recounted exact on synced data: movable groups 4,741 /
precedence pairs 20,466 (JS slice 20,456 on base data, C22
rechunk net +10) / record vocab 7,376 / final+initial+medial
forms 4,989+5,050+2,519 / frame slots 23,643 / cue words
14,607 / cloze answers 9,421 / analysis 1,854 / pitfalls
1,943 / substitutionTest 108 / chain 2,520 / guided 2;
altOrdersChecked 2,292, cloze 5,125 (variants 2,177, null
3,169), assembly 8,592 parts (movable parts 4,021, alt-order
parts 3,940, chunks 34,247), attestation 2,534/706.
Pipeline `reopen3_source -> reopen3_ovb academic-v2.json
academic-v2.json -> reopen3_sync` from the `2f9aaee` archive
reproduces 2025/2026/academic-v2/fragments byte-exact; re-run
zero-hash. Integrator hand-sample on synced data (seed 4601):
25 changed labels of 270, 25/25 correct; 25 newly accepted
orders of 215, natural after the C27 render fix above (lost
orders 3, hand-read correct rejections: 2 although-final
fragments + 1 stacked because-front); 25 cue/idea edits of 54,
25/25 faithful to EN. `node check.js` exit 0 (reopen3 corpus
guards 0, C32 mutations 5/5 + reopen2 7/7, reopen3 python
guards wired in and 0); UI QA exit 0 at 390/1440 incl. guided
+ bad-hash + de113 pairing locks. Not complete/merge-ready: a
confirmation sample (D/E/F) of the reopened classes gates
merge/deploy. No merge/deploy/main.

### Per-class reopen3 table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C18/C19/C20 slot labels/chips | 23,643 slots; label diffs 270 hand-read (trạng ngữ 322->174, chủ ngữ 2,470->2,396, tân ngữ 2,488->2,529, bổ nghĩa 1,510->1,562, sau giới từ 3,096->3,229, tính từ bổ ngữ 47->38, tính từ bổ nghĩa 1,818->1,823) | 270 labels (bare home/school/paper/stake after preposition -> head noun, subject/object/modifier heads corrected) | reopen3 label counts pinned + named units D #13/#43/#52/#54/#60 in check.js; integrator sample 25/270 correct | heuristic labels / generic nội dung outside candidate classes (minor) |
| C22 severed chunk | ~700 unique chunk sequences hand-read (detectors overlap) over 8,592 parts / 34,237 chunks | 56 specs / 83 records rechunked, join byte-exact, chunks 34,247, raw movable 2,375 unchanged; integrator 7-spec 3–6-chunk amendment | reopen3_ovb `--check` signatures 0 in check.js; round38 severed A–E 0/0 | possessive severed de133 "their \| lives treated…" + de110-2025 conclusion although-chunk subject fragment (minor, data rechunk) |
| C23 cloze instead-of frame | instead-of variant frames corpus scan | variant removed from 3 wrong frames (de24/de33-2025, de128-2026); cloze answers 9,424->9,421, variant records 2,180->2,177 | clozeVariantFrameOk corpus guard 0 + answers pin 9,421 in check.js | exact-recall synonym rejection by design |
| C25/C27 accepted-wrong / punctuation | semicolon/colon movable chunks 30; integrator render scan 19 accepted orders ". <lowercase>" | medial forms keep ;/: 30/30; assembleChunkText period->comma before medial linker/final adjunct (19 orders, 3 p.m. legit kept) | semiChunks 30 / semiMedialBad 0 + named render units in check.js | final comma before by/when/if stylistic (minor) |
| C26 rejected-natural | opener+subordinate, where-predicate, unless, while-point, because+when/while split, trailing-where classes | movable groups +54 net (4,687->4,741), forms +44 each; newly accepted orders 215, lost 3 | named orders D #30/#34/#44/#49/#56 + altOrdersChecked 2,292 pin in check.js; integrator sample 25/215 natural | 57 where-final clauses not opened (scope), 2 although-final orders lost (minor) |
| C28 alt cue fragment | alt routes 1,631 / cues 11,809; pools a 27+3+81+103, b 8+20+22+13+27+11+14+114 hand-read | 32 unique cues (a 8 + b 24) / 57 source copies completed verbatim; overlay 6 + fragment 2 mirrors | reopen3_source `--check` old absent / new exact counts / reject pools pinned + reopen3_sync `--check`, in check.js | nested cues minor |
| C29 alt idea NP-only | idea comma-list 237 + short 82 unique hand-read | 22 unique ideas / 55 source copies rewritten with predicate; overlay 26 + fragment 22 mirrors | reopen3_source/sync `--check` as C28 | terse-but-complete shorthand kept (declared) |
| C32 uniqueness/cycle masking | masking mutations -1+duplicate/fake per field class | isUsableOverlay rejects duplicate topic vocab / guided vocab / chain step / paraphrase alternative + precedence cycle; pins exact synced (above) | mutations 5/5 + reopen2 7/7 reject in check.js | fake-but-valid entries indistinguishable by contract; equivalent stripped-all hole (corpus equivalent 0, declared) |

## Reopen2 integration (2026-12-23, base `00b4d0c`)

Confirmation samples on `00b4d0c` reopened C03/C11 (de86-2026
task_type), C18/C19 (slot labels), C21 (generic-slot masking),
C22 (severed chunk), C25/C26 (assembly acceptance), C27
(capital Or), C31 (de113-2025 pairing), C32 (uniqueness/
fake-entry masking) and C33 (docs pipeline arg). Owner
confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Blocking only per the 39 frozen
classes; minor residuals in `remaining-issues.md` §0.2.
Slices: source `fix/reopen2_source.py` (de86 task_type,
de113 pairing locks + route_guidance), OV-B
`fix/reopen2_ovb.py` (C21 85 records, C22 2 rechunks), JS
patch (labels 124 slots on base data / 122 on synced,
clause-fronting movable +293 groups, C27, C32 uniqueness,
C33 arg fix), integrator `fix/reopen2_sync.py` (C21 formula
mirror to 98 source structure strings, de113 guidance
overlay parity), pins recounted exact on synced data
(movable 4,687 / precedence 20,500 / forms
4,945+5,006+2,475; JS-slice base pins 4,686/20,502/
4,944+5,005+2,474 shifted by the C22 rechunk derivation).
Pipeline `reopen2_source -> reopen2_ovb academic-v2.json
academic-v2.json -> reopen2_sync` from the `00b4d0c` archive
reproduces 2025/2026/academic-v2/index.html byte-exact;
re-run zero-hash. Integrator hand-sample on synced data
(seed 4501/4502): 25 changed labels of 122, 25/25 correct;
first 25 newly accepted orders of 565 had 5 blocking
(severed and-coordination de57/de79, semicolon run-on
de75/de64/de65) plus a 21-order fragment class
("...fast enough. when...") — all three classes closed
corpus-wide in the checker scope guard (fragment 85,
semicolon-lost 38, severed-and; newly accepted 565 -> 466,
removed 283 -> 351; the JS slice's when-before-semicolon
fronting named accept corrected to reject), fresh sample
25/25 natural. Not complete/merge-ready: a confirmation
sample of the reopened classes gates merge/deploy. No
merge/deploy/main.

### Per-class reopen2 table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C03/C11 task_type | 270 task_types: 111 trigger-word + 159 rest + 50 Tab1 negation notes | de86-2026 task_type comparative removed (1) | reopen2_source `--check` in check.js (exact de86, classification 270) | de81/de84-2026 view labels omit comparative Tab1 keeps (minor) |
| C18/C19 slot labels | 23,643 slots; subject-conjunct 2, modifier+head 10, determiner+prep 775, noun-modifier 1,549, quantifier 74, multiword modifier 163 | 124 slots / 89 unique on base data (122 synced); named fan culture/textbook chapter/water/pressure/wide/one/Big/people legitimate | reopen2 corpus guards 6 counters 0 + named units in check.js | heuristic labels outside candidate classes (minor) |
| C21 generic masking | 8,294 formulas aligned, 23,280 generic fillers; 169 NP+adverb/worth instances / 116 signatures hand-read | 52 signatures / 85 records: adverb tail exposed in formula + slot structure; integrator mirror 98 source structures | reopen2_ovb `--check` + reopen2_sync `--check` (old 0, source 98 / overlay 170) in check.js | NP+alone/abroad/ahead etc. complete constituents kept generic (declared) |
| C22 severed chunk | than+modal 8 instances hand-read (+20 broader) | 2 rechunks (de91 housing and services, de119 authorities), join byte-exact | reopen2_ovb `--check` signatures 0 in check.js | — |
| C25 accepted-wrong | trailing-adjunct scope, semicolon, because-verdict, In-conclusion scans; integrator sample classes fragment 85 / semicolon-lost 38 / severed-and | scope guards: trailing adjunct fronts with clause or rejected (9 residual front-alone rejected), when-final after semicolon rejected, fragment/semicolon-lost/severed-and rejected corpus-wide | named units (de84/de2/de47 fronting kept; de91/de57/when-semicolon rejected) in check.js | so-that fronting scope-soft (minor) |
| C26 rejected-natural | clause-fronting classes even when/if/though, whereas, when, while, although, because, since, if, unless, so that, before, after + rather-than NP, scope-guarded | movable +293 groups (when 82, because 72, while 56, rather than 26, even when 21, although 16, before 6, if 5, so that 4, after 2, whereas 2, since 1); newly accepted 466 after integrator C25 guards, removed 351 | fronted-order check 283/293 front accepted (10 medial/final only), trailing-adjunct front-alone accepted 0 | embedded/reporting/time-noun-relative/reduced/focus only-even/but-so/semicolon-colon fronting still rejected by design |
| C27 capital Or | variant scan capital And x29, Or x7 | COMMON_STARTERS + or/nor; de17 renders "...staff or set aside..." | capitalOrAndMedial 0 + named assembleChunkText in check.js | — |
| C31 pairing | 628 stances / 2,822 routes, 3 scans; 11 role-swap + 8 marker + 9 broad candidates hand-read | de113-2025 largely_agree + largely_disagree FORBIDDEN_COMBOS locks (alt B1 x primary B2) + route_guidance source + overlay parity | reopen2_source `--check` candidate set = hand-read set, locks+guidance present; UI de113 lock render | main+main cross pairing (primary B1 + alt B2) selectable by existing lock design (minor) |
| C32 uniqueness/fake-entry | masking mutations -1+duplicate/fake per field class | isUsableOverlay rejects duplicate precedence/movable/groups/variant keys/form keys/cue words/analysis/pitfall lines/cloze answers/record-vocab; pins exact synced (above) | mutations 7/7 reject in check.js | equivalent stripped-all hole: corpus equivalent legitimately 0 groups, >0 pin would be wrong (declared) |
| C33 docs | pipeline arg scan | integration-guide `fix/reopen_ovb.py academic-v2.json academic-v2.json` (apply needs INPUT OUTPUT) | grep: no one-arg form remains | — |

## Reopen-classes integration (2026-12-22, base `3eb747f`)

Final independent confirmation samples A–F on `3eb747f` reopened
classes C03/C07, C18–C20, C22, C25, C26, C28–C30 and C32
(blocking: A 0/30 stance-2025, B 1/30 stance-2026 de86,
C 0/720 Tab2, D 16/60 Tab3, E 3/24 alt + guided 0/2,
F precedence pin hole). Owner confirmation verbatim:
"Xác nhận, cứ xử lý repo Language Lab tiếp đi" — authorised.
Blocking only per the 39 frozen classes; minor residuals in
`remaining-issues.md` §0.1. Slices: source
`fix/reopen_source.py` (62 fields), OV-B `fix/reopen_ovb.py`
(88 hand rechunk specs), JS patch (slot labels/chips,
assembly acceptance, pins), integrator `fix/reopen_sync.py`
(de86 mirror to overlay Tab1/Tab3/Tab4 + `fragments/batch-M.json`
29 string replacements, primary-route C29 idea mirrors ×5,
cloze re-anchor, exact de86 re-chunks, phase-D all-zero).
Pipeline `reopen_source -> reopen_ovb -> reopen_sync` from
the `3eb747f` archive reproduces 2025/2026/academic-v2/
batch-M/handwriting byte-exact; each script re-run on the
synced tree is zero-hash. Integrator hand-sample (seed
4403/4404, base-vs-current on synced data): 25 changed
labels of 189, 0 wrong (neutral downgrades only); 25 newly
accepted orders of 449, 24 natural + 1 blocking
(because-fronting after copula "This is mainly", de114 —
fixed corpus-wide, 1 candidate, guard added; newly
accepted 448 after the fix). Not complete/merge-ready: a
confirmation sample of the reopened classes gates
merge/deploy. No merge/deploy/main.

### Per-class reopen table

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C03/C07 intro1 redefinition | 7 prompts (than/mainly/outweigh absent from question) + 1 VI-only | de86-2026 only: intro1 ×3 stances + view_b intro2/conclusion/body2 b2s1 ×2 routes (33 fields; mainly removed, more business opportunities not than problems, outweigh/exceed removed); overlay 6 slots + stance label/position, fragment mirror 29 replacements, check.js de86 pin flipped | reopen_source guard (6 faithful allowlisted) + reopen_sync `--check` old reading absent source/overlay/fragment; in check.js | view_a mainly-negative + integrated are writer opinion, kept |
| C18 slot-label role | 8,294 records / 23,646 slots; possessive-after-prep 74, coordinated/object head 71, modifier-NP-after-prep 16 | changed slots 190 on base data (189 on synced): after-possessive 74, coordinated → object-head 10 / after-preposition 32 / neutral head 36, NP-after-preposition 16 | named units (deadline/contribution/space/colour) + corpus possAfterPrep 0 | neutral-head downgrades where scope ambiguous (minor) |
| C19 slot-label POS/size | full-time education class 16 | modifier phrase → cụm danh từ sau giới từ, type noun_phrase ×16 | named unit + chip match | — |
| C20 chip | determiner that/what/either/neither 13 chip-only + 9 what | chip suppressed for determiner-that; complementizer-that chip kept; what-people subject-head, what-evidence object-head | named units + corpus thatDetChip 0 | — |
| C22 severed chunk | S1 147+144, S2 130+18, S3 72 candidates, all hand-read | 88 specs (S1 51 / S2 33 / S3 4), 127 records rechunked (72/48/7), join byte-exact, precedence remapped, movable non-intersecting | reopen_ovb `--check` signatures + named shapes 0; in check.js; rerun zero | adverb-in-VP splits read minor, not rechunked |
| C25 accepted-wrong | rather-than-after-movable + however-before-as scans | rather-than final after non-discourse movable rejected (58 remaining all discourse/fronted/medial acceptable); however medial before as/although/even though/while/whereas after because rejected (5→0); integrator: because-fronting after copula rejected (1 candidate de114) | named units + corpus ratherMisattachAccepted 0, howeverAsAccepted 0, becauseCopulaFrontAccepted 0 | final comma before by/when/if stylistic (minor) |
| C26 rejected-natural | target orders: front because/although/even though/since/if, however-final, it-is-argued front, if-medial | movable groups 4,130 → 4,386 on synced data; newly accepted target orders front-because +184, however-final +60, it-is-argued +24, if-front +16, although +10, since +10, even-though +12, if-medial +18 (JS slice, base data); original order accepted 8,592/8,592 | named orders (de15/de81/de129/de53/de60/de75/de82/de78) + origOrderBad 0 | front-because 265 / if-medial 228 still rejected, hand-classified correctly rejected (linker-first, semicolon/colon, embedded scope, verb–complement split); not exhaustive beyond scoped patterns |
| C28 alt cue fragment | 81 + 5 candidates | 9 records completed verbatim (de107 ×2, de87, de38 ×3, de118 ×3) | no alt cue ends complement-prep / modifier+locative-verb / old cue; fixed cues verbatim in EN | nested cues minor |
| C29 alt idea incomplete | 46 no-predicate + 9 NP+dù copies | 10 alt records + integrator 5 primary copies (de9 ×3, de154 ×2, same EN) | no old fragment idea on any route (primary + alt) | terse-but-complete shorthand kept (declared residual) |
| C30 alt label fragment | 179 copies / 109 unique labels | 9 copies rewritten as clauses (de71 ×2, de108, de4 ×3, de8 ×2, de53) | no old fragment label on any alt route | elliptical/arrow labels de95/de102/de16 kept minor |
| C32 contract pins | base actual precedence 21,310 vs pin 21,308 (mutation −1 HOLE-PASS, final-F) | pins recounted exact on synced derived overlay: movable 4,386, precedence 20,961, record vocab 7,376, final/initial/medial forms 4,520/4,581/2,078, frame slots 23,643; unchanged: records 8,294, parts 8,592, cue words 14,607, cloze 5,125 / answers 9,424, analysis 1,854, pitfalls 1,943, substitution 108, chain 2,520 | mutation −1 precedence/movable/final-form all rejected by isUsableOverlay on synced data; pin counts precedence AFTER derivation (addGroup filters pairs touching movable chunks) — recount whenever derivation or data slices change | — |


`node check.js` exit 0 on reopen data: classifier 16,286
records, unknownFn 0, reviewFn 0, titles 97; overlay 270
topics / 630 stances / 8,294 records; cloze 5,125
(variants 2,180, null 3,169); assembly 8,592 parts
(movable parts 3,796, alternative orders 3,747, null 0;
raw movable groups 2,375, multi-sentence 289/587);
attestation 2,534/706; severed A–E 0/0; reopen corpus
guards possAfterPrep/thatDetChip/ratherMisattachAccepted/
howeverAsAccepted/becauseCopulaFrontAccepted all 0 over
8,294 frames / 8,592 parts; closure + reopen python
guards 0. UI QA `node qa/ui-qa.mjs` exit 0 at 390/1440
incl. guided de1 both widths and bad-hash
long-token/malformed-percent/extra-parts at 390,
overflow 0, console clean.

## Current status (class closure, 2026-12-22)

- Class closure (Owner decision: only blocking per the 39 frozen classes C01–C39; corpus-wide candidate scan per class, hand-edit every confirmed candidate — rules nominate only — guard per class, then ONE final independent confirmation sample; minor residuals recorded in `remaining-issues.md`, not chased). Base `a1362dc` (round 42). Slices: S25 `fix/closure_s25.py` (2025 source, 74 field changes), S26 `fix/closure_s26.py` (2026 + guided, 59 field changes), OV-A `fix/closure_ova.py` (Tab1/Tab2, 56 edits), OV-B `fix/closure_ovb.py` (Tab3 data, 3,258 edits incl. 3,169 honest null reasons), JS (slot labels/chips, assembly acceptance, contract total pins, classifier needsReview 649→0, learner-meta strip, UI overflow/bad-hash), integrator `fix/closure_sync.py` (phase M: OV-B C21 formula mirrored to 13 source structure records incl. 1 alt copy; shared sync 55 stale slots / 15 EN-changed primaries, cloze 7 spans re-anchored 0 nulled, Tab4 chains rebuilt 17, de26 position quote synced, de113 Tab1 pitfall literal, de70/de87 cloze hint literals, assembly 11 generic + 5 exact hand re-chunks de17/de120×2/de90/de87, attestation 2,534/706; phase D all-zero: slot-source/tab3/tab4/cloze-span/multi-occurrence/attestation/join mismatches 0, OV-A edits preserved 42+14, OV-B rechunks preserved 41/41, formula 8/8). Integrator conflicts resolved in the owning script, no silent loosening: OV-B de81 coordinated-VP complement and de2 two-chunk rechunk fixed in `closure_ovb.py` specs; S25 de113 structure gerunds literalised (structureCollapse); check.js instead-variant pin recounted 155→144 (OV-B C23 removals) and round22 de86 exact updated to the C11-corrected paraphrase. Contract pins recounted on synced data: assembly parts 8,592 (de17 sentence merge −1), movable groups 4,130, precedence 21,308, record vocab 7,371, initial/medial/final forms 4,293/1,790/4,167, frame slots 23,646, cloze answers 9,424, analysis 1,854, pitfalls 1,943, cue words 14,607, substitutionTest 108, guided 2. Guards per class wired into `node check.js` (JS counters C18–C20/C25–C27/C32/C35–C38 + `--check` modes of the four closure scripts for C01–C17/C21–C24/C28–C31/C34).
- `node check.js` exit 0 at class closure: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 0, titles 97; cues 2025: 12,085, 2026: 13,855 (invalid 0, total 25,940); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,399; cloze 5,125 (variants 2,180, null 3,169, multi-occurrence 0); assembly 8,592 sentence parts (movable 3,611, alternative orders 3,564, null 0; raw movable groups 2,375, main-adjunct 416, alt orders checked 2,251; multi-sentence 289 records / 587 parts); tab2 attestation 2,534/706, head labels Gần nghĩa 3,218 / Tương phản 19 / Dạng sai 1 / Trái nghĩa 2; functionMismatch 0, structureCollapse 0, severed A–E 0/0; class-closure guards targeted bad counters 0 (genericNp overlay 1,429, ideaMetaTag stored 1,886). Integrator hand-sample on final data: 25 changed slot labels (of 1,310 semantic changes overlay; 3,619 corpus) all correct; assembly permutation diff base-vs-closure JS over 8,592 parts / 652,738 orders: newly accepted 9 (nevertheless medial, all natural), newly rejected 15 (dangling fronted-without + stacked overall/on-balance, all correct rejections) — all 24 hand-read. Pipeline `closure_s25 -> closure_s26 -> closure_ova -> closure_ovb -> closure_sync` from the `a1362dc` archive reproduces the closure data (2025/2026/handwriting/academic-v2) byte-exact; each script alone re-run on the synced tree zero-hash-change. UI QA `node qa/ui-qa.mjs` exit 0 at 390/1440 px incl. guided de1 both widths and bad-hash long-token/malformed-percent/extra-parts at 390 (overflow 0, console clean; tab3 screenshots refreshed for new slot labels). Resolution **1,618 Fixed / 0 Pending** (recounted, unchanged); coverage-after 16,320 rows (11,883 pass / 4,437 issue, recounted, unchanged — C31 systemic residual). No merge, no deploy. NOT a complete/merge-ready claim: the one final independent confirmation sample after this integration gates that.

### Per-class closure table (C01–C39)

| Class | Candidates hand-read (corpus scan) | Fixed (hand-edited) | Guard | Residual |
|---|---|---|---|---|
| C01 stance collapse | 2025: 43 pairs; 2026: 257 pairs (103 integrated~stronger / largely~completely) | 0 confirmed | S26 jac<0.40; S25/S26 `--check` in check.js | minor: nearest pair jac 0.33 (2026 de117), distinct on hand-read |
| C02 conditional narrowing | 38 + 1 marker hits | 0 | completely+conditional = 0 | — |
| C03 proposition redefinition | 156 + 171 keyword-absence | 0 (paraphrase equivalents; narrowings are stance differentiation) | hand-read closure | — |
| C04 quantifier/scope drift | 112 + 26 | 0 | hand-read closure | — |
| C05 label/position verdict | 7 + 1 | 0 | stronger/outweigh verdict marker present | — |
| C06 VI degree drift | 154 + 52 intro2/concl + 6 corpus | 2025 de54 intro2+conclusion VI/idea; 2026 de26 intro2 VI/idea (+position sync) | degree mismatch 0 | minor: can→được implicit pool |
| C07 intro1 attribution | 38 + 33 | 2025 de113 ×4 stances; 2026 de65/de120/de128 ×2 each (EN/VI/idea/structure) | `--check` pending=0 | 30 factual-premise intro1 kept (trend/cause) |
| C08 thesis–body–conclusion | 2026: 5 conclusion-contains-intro2 | de17/de27/de70/de87/de90 conclusions | post-scan 1 kept | de127 short restatement kept |
| C09 title/function | 378 + 257 marker-absent | 0 (235 Minh họa branch design etc.) | narrowed pool 9 ≤ 12 | — |
| C10 Tab4 chain | all chains | 0 truncation; sync rebuilds 17 chains from slot VI | phase D chain mismatch 0 | — |
| C11 Tab1 task change | 540/540 paraphrases vs question | 42 field edits | OV-A `--check` banned strings | — |
| C12 IPA | diffs/anomalies pool | 0 confirmed | format/AmE/same-term/topic=record | Tab2 minor residuals below |
| C13 POS/countability | shape scan | 0 confirmed | clause-as-NP 0 | minor |
| C14 gloss scope | slash/paren/long/short pool | 0 confirmed | gloss present ≤90 | minor |
| C15 near-synonym | non-substitutable pool | 0 confirmed | near present ≠ term | minor |
| C16 usage condition | absolute-claim pool | 0 confirmed | meta markers 0 | minor |
| C17 Tab2 example | term-absence/pronoun/modal/ratio pool | 14 field edits (7 examples EN+VI) | pronoun-antecedent + attestation | minor |
| C18 slot-label role | 68,937 rendered slots | semantic label/type changed 3,619 (overlay 1,310); generic-NP-after-prep → head noun, subject → head, fixed phrases → trạng ngữ | check.js counters targeted bad 0; integrator sample 25/25 correct | generic nội dung NP 4,045 corpus (overlay 1,429) heuristic residual |
| C19 slot-label POS/size | enough 23, far, predicative adj, single-token VP 107 | enough/far → trạng từ mức độ; predicative → tính từ bổ ngữ 18; single verb → động từ chính 107 | targeted residuals 0 | POS ambiguity where context silent |
| C20 chip | NP chip after determiner; redundant chips | chip-only changes 6,596; suppress NP chip after determiner | redundant/NP-after-det 0 | — |
| C21 generic [nội dung] | 23,291 generic slots / 8,270 records; alignment failures 9 | formula 12 records (+13 source-structure mirrors incl. 1 alt copy); alignment failures 0 | OV-B `--check` alignment/empty/particle/list 0 | **declared residual**: generic slots 23,281 — Owner decision, not hand-labelled |
| C22 severed chunk | 8,593 parts / 34,234 chunks, pattern pools A–E | 41 records / 30 specs + integrator exact de17/de120×2/de90/de87 + spec fixes de81/de2 | OV-B signatures 0; round38 severed A–E 0/0; join byte-exact | shapes no generator encodes |
| C23 cloze variants | 82 combos / 2,191 records; 12 inconsistent frame groups / 586 | remove wrong acceptance 15; add same-frame rather-than 5 | OV-B `--check` 0; leak scan 0 | exact-recall synonym rejection by design |
| C24 cloze hint/null | 5,125 anchors; 2,694 hint quotes; 3,169 nulls (120 contain safe element) | hints 4 + integrator 2 (de70/de87 disagree+with); honest null reason ×3,169 | span/answers/leak/quote/that-hint 0 | 120 nulls could carry a cloze; none added (pin kept) |
| C25 accepted-wrong | 8,593 parts, 660,450 orders, pattern hits 2,327 | reject stacked overall/on-balance (4 orders) + dangling fronted-without (11 moves); newly rejected 15 total on final data, all hand-read correct | named stacked/dangling cases; stackedDiscourse 0 | final comma before by/when/if stylistic in some orders |
| C26 rejected-natural | 11,087 rejected single moves | nevertheless verb-object accepted (newly accepted 9 total, all natural); however/more-importantly/therefore classes hand-read, kept rejected with reasons | named nevertheless/however/more-importantly cases | adjunct fronting/trailing class-level rejection |
| C27 punctuation variants | accepted-order pattern scan | 0 double-comma/comma-period/lowercase-initial | medial nevertheless exact render | restrictive when/if/by final-comma residual |
| C28 alt cue fragment | 2025 pools 2,004/1,991/236/21; 2026: 90+75 | cue completions 43 (2025) + 13 (2026) | every cue verbatim in EN; fixed fragments 0 | det-before NP-head cues are normal, kept |
| C29 alt idea/structure | 3,674 idea / 144 bad-pool (2025); 6 subsequence (2026, tokenisation artefacts) | 0 | pool ≤7, meta 0 | **minor systemic**: nested/long cues, (ý chính) idea tags (render-stripped) |
| C30 alt label gist | 1,442 + 702 labels read | 7 (2025) + 1 (2026 de27) labels | labels distinct/non-truncated | — |
| C31 alt argument-logic | 1,566 alt routes; 870 verbatim-from-sibling (shared slots by design) | 0 | alt s1 == primary s1 702/702 (2026) | **systemic residual**: coverage-after 4,437 issue rows; alt routes have no overlay record |
| C32 contract hollow | 100 mutations, 27 base holes | total pins analysis 1,854 / pitfalls 1,943 / cue words 14,607 / frame slots 23,646 / cloze answers 9,424 + enums/consistency | hollow mutations reject; 4 PASS are no-op/known-empty | — |
| C33 docs stale | FIX_REPORT/integration-guide/remaining-issues/qa README | updated this commit with per-class table + recounts | — | — |
| C34 guided | 28 records / 50 cues | 0 edits (stance-consistent) | stance markers + cues in EN; UI QA guided both widths | — |
| C35 sync drift | overlay vs source slot/formula/example/question | closure_sync mirrors (phase M 13, B2 literals); drift 0 post-sync (title exception de51 pinned) | phase D all-zero; pipeline byte-exact | — |
| C36 learner-meta | 40,423 broad hits (frame brackets by design); (ý chính) 6,963 | strip trailing (ý chính) at idea render | banned-meta scan 0; ideaMetaTag stored 1,886 | stored idea tags remain, render-stripped |
| C37 classifier needsReview | 649 classified (Admittedly 440/However 184/Nevertheless 25) | derivation fixed; reviewFn 649 → 0 | pin 0 + named cases | — |
| C38 UI leak/overflow | render-path inspection; bad-hash long-token/malformed/extra-parts | overflow-wrap notice/route-guidance; hash token truncation | static asserts + UI QA 390/1440 incl. bad-hash, console clean | headless CDP Fetch interception, not real HTTP |
| C39 missing stance levels | — | — | — | **product decision residual**, not defect closure |

## Status at round 42 (2026-12-22)

- Class-closure method (Owner, 2026-12-22): the 39 error classes are frozen (C01 stance collapse, C02 conditional narrowing, C03 proposition redefinition, C04 quantifier/scope drift (EN), C05 label/position losing the verdict, C06 VI degree/quantifier/modal drift, C07 intro1 attribution, C08 thesis–body–conclusion inconsistency, C09 title/function mismatch, C10 Tab4 chain truncation, C11 Tab1 paraphrase task change, C12 IPA wrong/inconsistent/missing, C13 POS/countability, C14 gloss scope (VI), C15 near-synonym non-substitutable/head-label, C16 usage condition false/overstated, C17 Tab2 example defective, C18 slot-label role, C19 slot-label POS/constituent-size, C20 chip wrong/contradicts label, C21 generic [nội dung] slot, C22 severed assembly chunk, C23 cloze variant rejection/wrong acceptance, C24 cloze hint/masking/null honesty, C25 assembly accepted-wrong order, C26 assembly rejected-natural, C27 assembly punctuation variant missing, C28 alt cue fragment/garbled, C29 alt idea/structure generic/duplicate, C30 alt route label gist/stale slots, C31 alt argument-logic combination, C32 contract stripped-hollow, C33 docs stale, C34 guided render, C35 source↔overlay sync drift, C36 learner-meta/debug text, C37 classifier needsReview residue, C38 UI render/answer-leak/overflow, C39 missing stance levels (product decision)); each class is then closed by corpus-wide candidate scan, hand-edit of every candidate (rules nominate only), a guard per class, and one final independent sample, reported by class. Round 42 lands as the closure base: it fixes the named round-36 reader findings plus each slice's own corpus scans — partial coverage of the classes, closure of none. It is NOT a complete/merge-ready claim; the final sample after class closure gates that.
- Round 42 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 139 field changes / 34 paths (de12 main-purpose proposition, de49 view_a verdict, de65 categorical most-important, de82 broad-not-universal reach, de97 unconditional support, de18 categorical no-longer-necessary, de47 categorical outweigh, de65 cue completed, route labels de49/de65/de82; integrator structure-mask fold de18 conclusion learning -> feedback), hand2026 46 field changes / 13 paths (de22 large-cities scope restored, de132 view_b stop-growth verdict distinct from integrated, de40/de29 garbled alt cues completed; integrator de40 structure mask), handoverlay Tab1 8 quantifier/scope restorations, Tab2 6 substantive minors (incl. topic/pitfall), cloze accepted variants on 1,667 class records (13 hand-verified frames + named single-verb spans; 8 hand-read exclusions where the variant word already occurs elsewhere in the sentence — masked-render leak), assembly rechunk specs 76 / 94 parts join byte-exact (1 sync-owned on EN rewrite). JS slot-label post-pass 171 label changes on synced data (174 on frozen base; integrator hand-sample 25 changed labels all correct) + movable medial for-example/for-instance/admittedly before full complement (+701 accepted alt orders, 0 lost; integrator hand-sample 25 newly accepted all natural) + more-importantly medial comma render + F contract initial/medial/substitutionTest/guidedStanceTotal pins and guided-negative sibling lookup fix; contract thresholds recounted honestly on synced data (initial 4,294 / medial 1,791 / final 4,168 / movable 4,131 / precedence 21,307 / record vocab 7,381 / substitutionTest 108 / guided 2). Integrator `fix/round42_sync.py`: 24 stale overlay slots synced (all EN-changed primaries; en/vi/idea/structure/words 24/24/24/23/23), cloze de49 argue span honestly nulled then hand re-anchored on believe/think, tab4 chains rebuilt 10, stance label/position literals 11 + Tab1 analysis/pitfall literals 4 mirroring new source propositions (old often/conditional/destructive-only restatements removed), assembly 23 generic re-chunks + 1 exact hand re-chunk (de18 which-clause severed by generic chunker), attestation net 2,534/706, handoverlay assembly preserved 93/94 parts (1 sync-owned), named cloze variants preserved 77/77. Guard fixes on real defects, no loosening: instead-of guard now encodes the hand-read complement classes (NP/adjective/PP/gerund accepted; bare VP/clause rejected; variant-record count pinned 155), by-gerund derived pin 27 -> 29 (all 29 hand-scanned subject-controlled, bad 0), de82 exact pin superseded by hand edit (equal-terms overclaim removed).
- `node check.js` exit 0 at round 42: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,085, 2026: 13,855 (invalid 0, total 25,940); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,400; cloze 5,125 (variants 2,189, null 3,169, multi-occurrence 0); assembly 8,593 sentence parts (movable 3,613, alternative orders 3,583, null 0; raw movable groups 2,377, main-adjunct 416, alt orders checked 2,260; multi-sentence 290 records / 589 parts; permutation enumeration on synced data alt orders 7,205 -> 7,906, newly accepted 701, newly rejected 0); tab2 attestation 2,534 in_sentence / 706 expansion, head labels Gần nghĩa 3,218 / Tương phản — không thay thế 19 / Dạng sai cần tránh 1 / Trái nghĩa 2; F contract thresholds cloze 5,125 / movable groups 4,131 / precedence pairs 21,307 / record vocab 7,381 / initial forms 4,294 / medial forms 1,791 / final forms 4,168 / substitutionTest 108 / guided stances 2; functionMismatch 0, structureCollapse 0, truncatedCue 0, severed A–E 0/0; round42 contract guards (initialForms42/medialForms42/substitutionTests42/guidedStances42, hollow42, forExampleVerbObjectAccepted 391, admittedlyVerbObjectAccepted42 205) all pass, severed A–E 0/0. Pipeline `round42_hand2025 -> round42_hand2026 -> round42_handoverlay -> round42_sync` from the `01bf6a0` archive reproduces the round-42 data byte-exact, each script alone re-run on the synced tree zero-hash-change; UI QA `node qa/ui-qa.mjs` exit 0 at 390/1440 px (no overflow, console clean, tab3 exercise OK, de108 pairing OK, guided de1-2026 positive/negative Tab1/Tab2 verified both widths; tab3-exercise screenshots refreshed for the new claim variant, report refreshed). No merge, no deploy. Class closure (39 classes, corpus scan + hand-edit + guard per class + one final sample) is the remaining work; no complete/merge-ready claim until that final sample is clean.

## Status at round 41 (2026-12-22)

- Round 41 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 423 field changes / 78 paths (354 slice fields: de34 completely topic full proposition, de41 integrated co-equal purposes, de64 view_b anyone-in-great-need scope, de77 largely_agree commissioned-delivery-only, de83 quantifier restored, de89 view_a unconditional best way, de56 completely unconditional only-for-science, de95 largely diet/exercise not essential, de54/de81 VI firmly, de20 cue, route labels de77/de89/de56; plus integrator hand-masked structures for the 43 unique rewritten sentences whose slice structure was EN verbatim, 69 records), hand2026 55 field changes / 15 records (de3 everyday life, de5 most-quantifier, de26/de44 conclusions de-narrowed, de46 many people, de37 general duty, de75 in general, de148 scope removed, de119 cue; de5 structure masks problems not most), handoverlay Tab1 7 records, labels de58/de129 full verdict, Tab2 6 minors, cloze de31 instead-of variant, assembly rechunk specs 22 / 33 parts (formula unchanged). JS slot-label post-pass 415 label changes on final data + assembly while/once/rather-than/if movable with without-dangling guard (integrator hand-sample 25 changed labels all correct; 25 newly accepted assembly orders: 3 medial rather-than orders lacked the closing comma, fixed with a medial variant form, then 25/25 natural) + F contract final-forms pin and guided Tab1/Tab2 render + contract; contract thresholds recounted on synced data (frozen-base 4,118/21,284/7,379/4,154 minus sync re-chunk losses). Integrator `fix/round41_sync.py`: 59 stale overlay slots synced (56 EN-changed; en/vi/idea/structure/words 56/58/51/56/50), cloze 9 spans re-anchored / 10 nulled honestly, de41 stale instead-of cloze variant removed by hand, tab4 chains rebuilt 25, stance label/position literals 18 + Tab1 analysis/pitfall literals 10 mirroring new source scope (old conditional/narrowed propositions removed), assembly 56 records re-chunked (generic chunker, join byte-exact), attestation net 2,535/705 (de41 engaging displays + historical significance, de64 transcend, de83 purchasing criteria, de37 barriers lost in-sentence), handoverlay assembly preserved 33/33 parts. Guard fixes on real defects, no loosening: instead-of guard accepts bare NP with maximum/minimum (de31), severed verb list gains distract/distort and -ed participle stems (de35 shortened/repeated), by-gerund pin 28 -> 27 (de37 by-removing-barriers chunk gone on rewrite, bad 0), exact pins superseded by hand edits (de83 some people, de46 many-people label).
- `node check.js` exit 0 at round 41: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,073, 2026: 13,855 (invalid 0, total 25,928); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,399; cloze 5,125 (variants 1,910, null 3,169, multi-occurrence 0); assembly 8,593 sentence parts (movable 3,597, alternative orders 3,566, null 0; raw movable groups 2,379, main-adjunct 417, alt orders checked 2,261; multi-sentence 290 records / 589 parts; permutation enumeration alt orders 7,111 -> 7,154, newly accepted 46, newly rejected 3 de118 without-dangling); tab2 attestation 2,535 in_sentence / 705 expansion, head labels Gần nghĩa 3,217 / Tương phản — không thay thế 20 / Dạng sai cần tránh 1 / Trái nghĩa 2; F contract thresholds cloze 5,125 / movable groups 4,111 / precedence pairs 21,280 / record vocab 7,371 / final forms 4,148; functionMismatch 0, structureCollapse 0, truncatedCue 0, severed A–E 0/0; round41 guards (hollow41, severedCoord41, severedButStill41, chipContra41) all 0 bad. Pipeline `round41_hand2025 -> round41_hand2026 -> round41_handoverlay -> round41_sync` from the `024cf88` archive reproduces the round-41 data byte-exact, each script alone re-run on the synced tree zero-hash-change; UI QA `node qa/ui-qa.mjs` exit 0 at 390/1440 px (first run hit the 15s wait budget under load, wait budget raised to 60s and re-run clean; guided de1-2026 Tab1 paraphrase + Tab2 vocab permission slip/online portal verified both widths, overflow 0, console clean; screenshots byte-identical, report refreshed). No merge, no deploy. No fresh independent semantic sample after round 41 yet — that sample gates any complete/merge-ready claim.

## Status at round 40 (2026-12-22)

- Round 40 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 235 changes, hand2026 148 field changes, handoverlay Tab1 6 fields + Tab1 analysis 2 (de24/de47 exact values folded back from source hand spec; de48 analysis kept, still accurate after conclusion rewrite), Tab2 49 fields, formula merges 3 (de100 every-weekday, de132 income measures + rechunks mirrored into source), assembly specs 20 / 36 parts; integrator supplementary hand fixes folded into owning specs byte-exact (structure unmasking schooling/justified/limited, de142 cue completed past "is", de47 exact re-chunks where generic chunker merged object + coordinated VP). JS slot-label derivation 5,383 label changes on base + movable acceptance (for example/for instance medial, while after colon, if before since/because, even though/although before and + base verb) + F contract in `isUsableOverlay` (corrected.words, assembly movable/precedence structure + thresholds, record function/relation/mark/title, frame.kind, cloze.en, record vocab); integrator fresh hand-sample 30 + 25 label changes found and fixed opener-subject heads (lane/breakdown/commuter/course), prone/abrupt/alert adjective complements, coordinated noun modifiers (food/construction/freight/bus), de148 variant plural stripping ("choices" -> "choice" double-escaped regex), deriveRelation explicit "thay được trong câu mẫu" (3 records). Integrator `fix/round40_sync.py`: formula mirrors 8 fields, 87 stale overlay slots synced (48 EN-changed; en/vi/idea/structure/words 48/48/47/53/79), cloze 10 spans re-anchored / 3 nulled honestly, tab4 chains rebuilt 19, stance label/position literals 18 mirroring new source scope, assembly 48 records re-chunked (46 generic + 2 exact de47), attestation net 2,540/700 (de24 celebrity culture + de59 productivity gain lost in-sentence), handoverlay assembly preserved 36/36 parts.
- `node check.js` exit 0 at round 40: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,067, 2026: 13,854 (invalid 0, total 25,921); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,401; cloze 5,135 (variants 1,910, null 3,159, multi-occurrence 0); assembly 8,594 sentence parts (movable 3,582, alternative orders 3,551, null 0; raw movable groups 2,385, main-adjunct 419, alt orders checked 2,267; multi-sentence 291 records / 591 parts); tab2 attestation 2,540 in_sentence / 700 expansion, head labels Gần nghĩa 3,217 / Tương phản — không thay thế 20 / Dạng sai cần tránh 1 / Trái nghĩa 2; F contract thresholds cloze 5,135 / movable groups 4,093 / precedence pairs 21,316 / record vocab 7,387; functionMismatch 0, structureCollapse 0, truncatedCue 0, severed A–E 0/0; round40 guards all 0 bad. Pipeline `round40_hand2025 -> round40_hand2026 -> round40_handoverlay -> round40_sync` from the `2813cae` archive reproduces the round-40 data byte-exact, each script alone re-run on the synced tree zero-hash-change; UI QA `node qa/ui-qa.mjs` exit 0 at 390/1440 px. No merge, no deploy. No fresh independent semantic sample after round 40 yet.

## Status at round 39 (2026-12-22)

- Round 39 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 317 changes / 314 touched paths per script log (183 literal cue edits + 2 field edits + 2 label edits; cue complements/coordinated lists hand-completed, 83 contained subset cues dropped, de59 completely_disagree degree + learning-about-the-past scope restored, de13/de106 route labels; integrator completed two cues past a function-word ending, de12 would-if / de70 less-retains, so truncatedCue stays 0), hand2026+guided 295 field changes / 95 records (de23 view_b general ranking, de31 integrated genuine split equal-role/testable vs close-combat restriction, de49 largely_agree ban as public recreation, de94 integrated shared purpose, de151 integrated split by seriousness and history, stronger general ranking de81/de146/de19/de150, de5 heatwave local adaptation, cue completions), handoverlay Tab1 10 fields, Tab2 62 records/115 fields (purchasing-power IPA /ˈpɜːtʃəsɪŋ/ x2 + minor gloss/condition/example fixes), Tab3 formula merges 6 (de8 whether-NP x3, de110 little-or-no-garden, de11 zero-tax, de60 single-optional-term), cloze hint POS 6 (final hints carry no answer literal), assembly specs 19 / 24 parts (de40/de32 + scan rechunks), JS by-contrast movable, for-example before rather/where, overall list/colon, chip classes whether/having/zero-determiner/term, cloze homograph, `isUsableOverlay` taskNoteVi/noteVi contract (scratch JS/check applied, then honest pin recounts only: cloze 5,138, assembly parts 8,594, cues 25,892, multi 291/591, movable raw 2,390/420, alt checked 2,273; structureCollapse detector exempted only the whether + or-having coordinated-NP-subject shape, no guard loosened). Integrator `fix/round39_sync.py`: hand literals only (6 formula merges mirrored into source structure, 8 fields; stance label/position mirrored to the new source scope de59/de23/de31/de49/de94/de151 + stronger de81/de146/de19/de150, 15 fields; cloze hints rewritten without the answer word, same final values in handoverlay spec; de23 cloze variant `offer` removed after the rewrite put it later in the sentence; de19 conclusion exact hand re-chunk where the generic chunker merged the coordinated VP) + mechanical sync (225 stale overlay slots synced, 30 EN-changed, cloze 2 spans re-anchored / 5 nulled honestly where hand rewrites removed the span, tab4 chains rebuilt 9, stance positions updated 5 exact + 15 literal fields, assembly 30 records re-chunked: 29 generic + 1 exact; attestation de31 individual capability lost in_sentence, de151 reoffending gained, net 2,542/698; handoverlay hand edits preserved 24/24 assembly parts, verified in sync phase D).
- `node check.js` exit 0 at round 39: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,042, 2026: 13,850 (invalid 0, total 25,892); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,138 (variants 1,910, null 3,156, multi-occurrence 0); assembly 8,594 sentence parts (movable 3,586, alternative orders 3,528, null 0; raw movable groups 2,390, main-adjunct 420, alt orders checked 2,273; multi-sentence 291 records / 591 parts); tab2 attestation 2,542 in_sentence / 698 expansion, head labels Gần nghĩa 3,214 / Tương phản — không thay thế 23 / Dạng sai cần tránh 1 / Trái nghĩa 2; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33–round39 guards all 0 bad (round39: by-contrast medial accepted 5 / final 3 / no-movable 0, for-example before rather/where accepted 36 / subordinate 0, overall list-medial 0, overall colon stance accepted 8 / plain 0, whether-indirect bad 0 / subject good 13, having-subject bad 0 / object good 3, zero-determiner generic bad 0 / subject good 136, term-object bad 0, cloze homograph verb bad 0; round38 severed A–E 0/0, person-object chip bad 0 / subject good 131, programme-modifier bad 0 / head good 803). UI QA `node qa/ui-qa.mjs` exit 0 (14 shots re-taken at 390/1440 px, byte-identical to the committed shots, report refreshed, no overflow, console clean; `qa/README.md` round-39 entry added). Pipeline `round39_hand2025 -> round39_hand2026 -> round39_handoverlay -> round39_sync` from the `bcbe3e3` archive reproduces the round-39 data byte-exact, and each script alone re-run on the synced tree is zero-hash-change. Resolution **1,618 Fixed / 0 Pending / 0 Rejected** (unchanged); coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue). All 1,618 audit findings are Fixed. No fresh independent semantic sample has been run after round 39 yet. Items below are residual risks outside the finding set, recorded honestly for the release decision.

## Status at round 38 (2026-12-22)

- Round 38 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 380 field changes / 132 records (de64 integrated rewritten as two funds — protected domestic share for continuing local services + separate cross-border emergency fund by severity; de83 largely_agree restored to the original proposition, recognition ≠ purchase; de77 degree sharpening government-led vs several contributors; E cue/structure completions de39/de53/de61/de99 + corpus scans residual 0), hand2026+guided 233 field changes / 117 records (de146 integrated two substantial separately-justified shares, de131 largely_agree prevention more important + larger share, de8 view_b job security in general, de46 completely_disagree full proposition, de7 largely_agree more reliably than any other single factor incl. income/household, de120 intro1 scope; E cues de6/de19/de9 + scans), handoverlay Tab1 8 records/22 fields (de61 ensure→guarantee blocking + scan de26/de115/de101/de65/de21), Tab2 48 records/83 fields (8 blocking + 35 minor + corpus scan extras), Tab3 49 assembly specs + formula merges 3 (de31 person, de96 one locally abundant, de131 programme), rechunk 191 hand specs / 274 record-parts (severed guard A–E 0/0 pre-sync, join mismatch 0, movable 70/70 kept, chunks 34,271), JS chip/movable derivation + `isUsableOverlay` contract F + severed guard (scratch JS/check applied verbatim — repo files were untouched by data workers — then honest pin recounts only). Integrator `fix/round38_sync.py`: hand literals only (3 formula merges mirrored into source structure; stance label/position synced by hand to the new source scope de64/de83/de77-2025 + de146/de131/de8/de46/de7-2026, overlay minors de50/de54 position + de106/de99 Tab1, de78 cloze answer `instead of` removed before finite `replaces`, de7 exact hand re-chunks x2; de13 conclusion degree restatement and structure-collapse head retention folded back into the owning hand2025/hand2026/handoverlay specs so every script re-runs zero-change) + mechanical sync (105 stale overlay slots synced, 61 EN-changed, cloze 8 spans re-anchored / 9 nulled honestly where hand rewrites removed the span, tab4 chains rebuilt 48, stance positions updated 10, assembly 61 records re-chunked: 59 generic + 2 exact; handoverlay/rechunk hand edits preserved, 2+3 sync-owned on EN-changed records, verified in sync phase D). Count pins updated only where the honest recount moved (cloze 5,143 and `EXPECTED_OVERLAY_CLOZE` likewise, assembly parts 8,597 and `EXPECTED_OVERLAY_ASSEMBLY_PARTS` likewise, cues 25,974, attestation 2,542/698, movable raw 2,396/422, alt checked 2,279, multi 294/597; whenSplitFrontAccepted 1→0 — the sole when-split movable was a severed fragment the round-38 derivation rejects — leaves the must-exist list with comment, no guard loosened); exact-regression pins updated only where round-38 hand edits superseded old wording (de64 one-criterion/severity-alone → two-fund).
- `node check.js` exit 0 at round 38: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,128, 2026: 13,846 (invalid 0, total 25,974); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,404; cloze 5,143 (variants 1,914, null 3,151); assembly 8,597 sentence parts (movable 3,580, alternative orders 3,523, null 0; raw movable groups 2,396, main-adjunct 422, alt orders checked 2,279; multi-sentence 294 records / 597 parts; chunks 34,271 before sync re-chunk); tab2 attestation 2,542 in_sentence / 698 expansion, head labels Gần nghĩa 3,214 / Tương phản — không thay thế 23 / Dạng sai cần tránh 1 / Trái nghĩa 2; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; cloze answer multi-occurrence 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33–round38 guards all 0 bad (round38: severed A–E 0/0 unique/records, person-object chip bad 0 / subject good 132, quantifier-NP chip bad 0 / modifier good 58, programme-modifier bad 0 / head good 801, subordinate+main movable bad 0, reducing-front accepted 50, for-example medial relative accepted 71; accepted-order recounts assemblyAltOrders 3,523, discourseMedial 1,383, soThatFronted 37, evenWhenWhereasWhereFront 253, forExampleMedialRelative 71, reducingFront 50).
- Pipeline verified by the integrator: `round38_hand2025 -> round38_hand2026 -> round38_handoverlay -> round38_rechunk -> round38_sync` from the `80354c4` archive reproduces the round-38 data byte-exact, and each of the five scripts alone re-run on the synced tree is zero-hash-change. Resolution unchanged: **1,618 Fixed / 0 Pending / 0 Rejected**; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue). UI QA re-run 2026-12-22 on round-38 data/code (`node qa/ui-qa.mjs` exit 0, 14 shots re-taken at 390/1440 px incl. alt-route 2025 de108 pairing guidance, no horizontal overflow, console clean, tab-3 exercise OK at both widths; `qa/README.md` round-38 entry added, and the missing round-36 entry is now recorded there too). Honest limits: no fresh independent semantic sample has been run after round 38 yet — structural guards and the fixer scans are not a substitute, and earlier rounds repeatedly passed structural checks while failing semantic sampling; 9 cloze exercises were honestly nulled (no replacement generated) where hand rewrites removed their span; alternative routes still have no overlay record (UI labels them as unanalysed rather than inventing analysis). No merge to main, no deploy; merge/deploy needs separate Owner approval.

## Status at round 37 (2026-12-22)

- Round 37 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record; fresh sample seed 3101–3104): hand2025 194 changes (de52/de56/de113 blocking cues/structure, sampled-route cue completions, de9 attribution, de98/de82/de3 restorations, Tab4 example strengthening), hand2026+handwriting 351 field changes (alone-structure retention corpus-wide, de23/de30/de93 blocking, de37/de142 stance gist, alt-route cue completions, guided handwriting), handoverlay tab2 19 edits (contrast markers family bonds/provocation, gloss/condition/example rewrites) + tab1 6 (some-people attribution, many/admiration, impossible restored) + stance label/position 11 (de67/de63/de37-2026 blocking positions; integrator generic/garbled label completion de93 disadvantages, de125 integrated/view_b, de138 all three, de37 view_a/integrated) + formula merges 3 (de114 fairness, de82 countryside) + cloze retargets 4 (de84 whereas x3, de128 deciding) + assembly de9 supplies rechunk, JS D classes (stacked-final main>concession>because and main>once>even-if rejects, fronted concession+because / main>because>concession still accepted, fairness/countryside chip derivation, cloze infinitive-to normalisation, minor false-reject/awkward fixes; snapshot check 0 pre-sync). Integrator `fix/round37_sync.py`: hand-written mirrors only (the 3 formula merges mirrored into source structure; 2025 de37 intro1 both stances sometimes-argued -> some people believe / young people / face exactly the same punishment, EN/VI/idea/words/structure consistent) + mechanical sync (148 stale overlay slots synced, 17 EN-changed, cloze 1 span re-anchored / 2 nulled honestly where the de142 own-voice rewrite removed the argue span, tab4 chains rebuilt 13, stance positions updated 4, assembly 17 records re-chunked: 10 generic + 7 exact hand re-chunks for severed constituents; handoverlay tab1/tab2/stance/formula/4 cloze-retarget/1 assembly hand edits preserved byte-exact, 0 sync-owned, verified in sync phase D). Integrator root fixes where check went red on real defects, not guard loosening: de142 b1s2/b2s1/b2s2 structure was EN verbatim (hand-masked in the hand2026 spec), de142 truncated cues completed, de118 idea completed to the new VI, de37 intro1 paraphrased off the verbatim question, de50 condition reworded to the substitutable-in-most-cases form. Count pins updated only where the honest recount moved (cloze 5,152 and `EXPECTED_OVERLAY_CLOZE` likewise; cues 25,949; reviewFn 649; movable raw groups 2,402; alt checked 2,284 — JS snapshot recount 2,285, data merge -1; head labels Gần nghĩa 3,214 / Tương phản 23); exact-regression pins updated only where round-37 hand edits intentionally superseded the old wording (de50 electronic-storage condition, de82 taught recycling and waste avoidance at home). `round35_hand2025.py` rerun no longer prints UNMATCHED for edit targets later rounds rewrote (de48/de61/de30, plus de37 from this round): it reports SUPERSEDED with changes=0, and the round-35 pipeline from `7d275c5` still reproduces the `a546f47` data byte-exact.
- `node check.js` exit 0 at round 37: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,105, 2026: 13,844 (invalid 0, total 25,949); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,404; cloze 5,152 (variants 1,918, null 3,142); assembly 8,600 sentence parts (movable 3,534, alternative orders 3,479, null 0; raw movable groups 2,402, main-adjunct 424, alt orders checked 2,284; multi-sentence 297 records / 603 parts); tab2 attestation 2,541 in_sentence / 699 expansion, head labels Gần nghĩa 3,214 / Tương phản — không thay thế 23 / Dạng sai cần tránh 1 / Trái nghĩa 2; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; cloze answer multi-occurrence 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33, round34, round35, round36 and round37 guards all 0 bad (round37: stacked concession+because final accepted 0, once-stack final accepted 0, fronted concession+because accepted 183, because+concession final accepted 185, fairness/countryside chip bad 0, cloze infinitive-to bad 0, more-importantly medial accepted 60, even-when/whereas/where front accepted 253, even-though split front 3, when split front 1).
- Pipeline verified by the integrator: `round37_hand2025 -> round37_hand2026 -> round37_handoverlay -> round37_sync` from the `de22bb0` archive reproduces the round-37 data byte-exact, and each of the four scripts alone re-run on the synced tree is zero-hash-change. Resolution unchanged: **1,618 Fixed / 0 Pending / 0 Rejected**; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue). UI QA re-run 2026-12-22 on round-37 data/code (`node qa/ui-qa.mjs` exit 0, 14 shots re-taken at 390/1440 px incl. alt-route 2025 de108 pairing guidance, no horizontal overflow, console clean, tab-3 exercise OK at both widths; the re-taken shots are byte-identical to the committed ones, `qa/ui-qa-report.json` refreshed, and `qa/README.md` now carries the round-37 entry — the round-36 entry was missing there, which is the minor-F gap this closes). Honest limits: no fresh independent semantic sample has been run after round 37 yet — structural guards and the fixer scans are not a substitute, and earlier rounds repeatedly passed structural checks while failing semantic sampling; 2 cloze exercises were honestly nulled (no replacement generated) where hand rewrites removed their span; alternative routes still have no overlay record (UI labels them as unanalysed rather than inventing analysis). No merge to main, no deploy; merge/deploy needs separate Owner approval.

## Status at round 36 (2026-12-22)

- Round 36 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record; fresh sample seed 3001–3004): hand2025 307 changes / 190 records (de48 view_b conclusion hand-rewritten neither-flip, list/ditransitive/modifier-head cue complements, duplicated conclusions de78/de12/de77/de84/de88 single-close), hand2026+handwriting 280 field changes (de84 integrated neither-ranking, de136 in-order-to and de29/de28/de41/de59/de88/de140 help+object complements, guided handwriting list cues, integrated label/position scan), handoverlay tab2 44 edits + 6 topic-pair IPA (interaction rhotic IPA corpus-wide, mainstream POS/near, verified-standards/towns/safeguarding/recurring-fault conditions, de76 terms renamed without article) + tab1 11 + 1 analysis (de87 trend paraphrase, de38/de57 attribution/degree) + stance label/position 11 (de8/de81/de84 integrated neither, de66 widened to intro strength, de50 ban-as-class, de1 guided positions, de113 VI positions) + formula merges 4 (de18 guidance/socialisation/supervision, de107 people far greater, de103 depend on one another, de75 self-study) + cloze hint edits 17 (believe/argue that-clause claims corrected) + assembly 94 full rechunks / 60 chunk-role relabels / 132 even-especially-particularly head moves, JS D/F classes (named cases 40/40; hollow-overlay content contract, discourse/chip/cloze guards). Integrator `fix/round36_sync.py`: hand-written mirrors only (the 4 formula merges mirrored into source structure) + mechanical sync (187 stale overlay slots synced, 33 EN-changed, cloze 3 spans re-anchored / 6 nulled honestly where hand rewrites removed the span, tab4 chains rebuilt 24, stance positions updated 2, assembly 33 records re-chunked: 18 generic + 15 exact hand re-chunks for severed constituents; handoverlay tab1/tab2/stance/formula/17 cloze-hint/94 assembly/60 role/132 even-move hand edits preserved byte-exact, 0 sync-owned, verified in sync phase D). Count pins updated only where the honest recount moved (attestation 2,541/699 — de76 international language and de29 deliberate transmission gained in_sentence, none lost; cloze 5,154; assembly parts 8,600; movable 2,403/424; alt checked 2,290; head labels Gần nghĩa 3,216 / Tương phản 21 / Dạng sai 1); exact-regression pins updated only where round-36 hand edits intentionally superseded the old wording (de82 organised lessons on equal terms, de29 deliberate transmission attestation sample).
- Flip-flop fix (F): round35 handoverlay vs sync disagreed on 14 fields (12 cloze spans the sync expanded to the full Tab2 term phrase, de47 outweigh IPA, de106 looting example), so re-running `round35_handoverlay.py` alone on the synced tree reverted them and the sync had to redo them — the docs' per-script idempotent claim was false for that script. The round35 handoverlay spec now carries the final checked values (expanded cloze spans/answers/hints, IPA, example; the two shared retarget entries de55/de147 split so the unexpanded 2025 records keep their spec), the sync B2 literals are set-to-value guards, and the same single-truth rule was applied in round 36 (de88 structure slot in the hand2025 spec). Proven per script, not just per pipeline: each of the four round35 scripts and each of the four round36 scripts alone re-run on its synced tree is zero-hash-change.
- `node check.js` exit 0 at round 36: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,101, 2026: 13,839 (invalid 0, total 25,940); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,154 (variants 1,916, null 3,140); assembly 8,600 sentence parts (movable 3,362, alternative orders 3,317, null 0; raw movable groups 2,403, main-adjunct 424, alt orders checked 2,290; multi-sentence 297 records / 603 parts); tab2 attestation 2,541 in_sentence / 699 expansion, head labels Gần nghĩa 3,216 / Tương phản — không thay thế 21 / Dạng sai cần tránh 1 / Trái nghĩa 2; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; cloze answer multi-occurrence 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33, round34, round35 and round36 guards all 0 bad (round36 accepted-order classes: stacked concession+because 183, because+when/where fronted 23, if+and fronted 3, when-front stance 6, while-second-clause 1, while-gerund coordinated 11, when/if medial 25, however-final-mainly 3; without+particularly+when fronted corpus 0 after the handoverlay particularly moves, named case #45 retained).
- Pipelines verified by the integrator: `round36_hand2025 -> round36_hand2026 -> round36_handoverlay -> round36_sync` from the `a546f47` tree reproduces the round-36 data byte-exact, and `round35_hand2025 -> round35_hand2026 -> round35_handoverlay -> round35_sync` (updated spec) from the `7d275c5` tree reproduces the round-35 data (`a546f47`) byte-exact; per-script rerun hash-stability for both rounds as above. Resolution unchanged: **1,618 Fixed / 0 Pending / 0 Rejected**; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue). UI QA re-run 2026-12-22 on round-36 data/code (`node qa/ui-qa.mjs` exit 0, 14 refreshed shots at 390/1440 px incl. alt-route 2025 de108 pairing guidance, no horizontal overflow, console clean, tab-3 exercise OK at both widths; see `qa/README.md`). Honest limits: no fresh independent semantic sample has been run after round 36 yet — structural guards and the fixer scans are not a substitute, and earlier rounds repeatedly passed structural checks while failing semantic sampling; 6 cloze exercises were honestly nulled (no replacement generated) where hand rewrites removed their span; alternative routes still have no overlay record (UI labels them as unanalysed rather than inventing analysis). No merge to main, no deploy; merge/deploy needs separate Owner approval.

## Status at round 35 (2026-12-22)

- Round 35 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 862 changes / 410 records (integrated==stronger collapses de66/de48/de63/de40 hand-differentiated, de54 intro1 attribution, cue complements, structure particles, list boundaries), hand2026+handwriting 1,362 field changes (21 prompts with integrated==stronger collapse hand-differentiated, cue object-drop and structure particle/list scans hand-reviewed), handoverlay tab2 111 edits (de56 discipline noun [C] academic sense, de150 bereavement [C/U], 109 minors) + tab1 3 + de66 analysis + de26 formula merge ("the rich and poor" one slot) + cloze 115 multi-occurrence retargets (corpus multi-occurrence now 0) + 4 variant edits + 141 assembly rechunks, JS D/F classes (discourse order acceptance, cloze single-blank masking, overlay full-contract `isUsableOverlay` Tab1/Tab2/cloze/assembly/chain thresholds, stale cloze learner text removed). Integrator `fix/round35_sync.py`: hand-written mirrors only (de26 source structure; structure-collapse slots unmasked at -ing/-ed/comparative words, de112 intro1 verbatim structure masked, integrated comparison verdicts de81/de84, conclusion degree de131, verbatim-question intro1 paraphrased de30/de37/de61, severed cue completed, de77 route label, de37 by-gerund subject) + mechanical sync (427 stale overlay slots synced, 223 EN-changed, cloze 27 spans re-anchored / 85 nulled honestly where hand rewrites removed the span / 12 expanded to the full Tab2 term phrase, 4 stale hints rewritten, tab4 chains rebuilt 96, stance positions updated 39, assembly 223 records re-chunked: 215 generic + 8 exact hand re-chunks for severed constituents, 34 exact-spec records matched; handoverlay tab1/tab2/141 assembly/112 cloze-retarget hand edits preserved byte-exact, 3 retargets sync-owned after EN rewrite, verified in sync phase D). Count pins updated only where the honest recount moved (attestation 2,539/701, cloze 5,160, assembly parts 8,613, movable 2,409/428, alt checked 2,293, rather-than cloze 185, head labels Gần nghĩa 3,214 / Không nên dùng 0, by-gerund derived 28 hand-scanned, cloze to-infinitive 360); exact-regression pins updated only where round-35 hand differentiation intentionally superseded the old wording (de84 integrated split, de47 outweigh verdict, de48 responsibility split, de125 integrated split, de138 embedded wording, tab2 glosses).
- `node check.js` exit 0 at round 35: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,100, 2026: 13,825 (invalid 0, total 25,925); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,160 (variants 1,915, null 3,134); assembly 8,613 sentence parts (movable 3,335, alternative orders 3,291, null 0; raw movable groups 2,409, main-adjunct 428, alt orders checked 2,293; multi-sentence 310 records / 629 parts); tab2 attestation 2,539 in_sentence / 701 expansion, head labels Gần nghĩa 3,214 / Tương phản — không thay thế 22; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; cloze answer multi-occurrence 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33, round34 and round35 guards all 0 (round35 accepted-order classes: while-gerund fronted 163, rather-than fronted 80, so-that fronted 31, however-as-because fronted 41, although-medial-before-because 110, for-example verb-to 34, however after fronted because 35, overall before although 33).
- Pipeline `round35_hand2025 -> round35_hand2026 -> round35_handoverlay -> round35_sync` verified by the integrator: from the `7d275c5` tree it reproduces the round-35 data byte-exact, and re-running it on the synced tree is zero-change with stable hashes (hand2025 0, hand2026 0, sync mirror 0, rechunked 0); per-script rerun hash-stability was only proven in round 36 after the flip-flop fix above (the handoverlay spec originally reverted 14 sync-literal fields). Resolution unchanged: **1,618 Fixed / 0 Pending / 0 Rejected**; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue). UI QA re-run 2026-12-22 on round-35 data/code (`node qa/ui-qa.mjs` exit 0, 14 refreshed shots at 390/1440 px incl. alt-route 2025 de108 pairing guidance, no horizontal overflow, console clean, tab-3 exercise OK at both widths; see `qa/README.md`). No merge to main, no deploy; merge/deploy needs separate Owner approval.

## Status at round 34 (2026-12-22)

- Round 34 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 544 changes / 326 records, hand2026+handwriting 309 fields / 187 paths, handoverlay tab2 97 edits + tab1 8 + tab4 de59 x2 + de112 formula + de151 cloze retarget + 121 assembly rechunks, JS discourse/chip/cloze guards; integrator `fix/round34_sync.py` hand-written mirrors (de59 source VI/idea, de112 source structure, de71 whole-prompt discouraging = kém hấp dẫn not hạn chế: 39 source fields + 8 overlay fields) + mechanical sync only (214 stale overlay slots synced, 46 EN-changed, cloze 6 spans re-anchored / 9 nulled honestly where hand rewrites removed the span, tab4 chains rebuilt 38, stance positions updated 9, assembly 46 records re-chunked: 30 generic + 16 exact hand re-chunks for severed constituents; handoverlay tab1/tab2/121 assembly hand edits preserved byte-exact, verified in sync phase D). Final integrator: attestation pins updated to the honest post-sync 2,561/679 (`check.js` + dual-state assert in `round34_handoverlay.py`, pre-sync 2,568/672 from the `475352d` base / post-sync 2,561/679 on rerun); 11 FE-incomplete records hand-rechunked in `round34_sync.py` phase C (2025 de20 listens-to-staff|concerns x3, de33 learned-to-repeat|approved opinions, de38 enforces-its-speed|limits x3, de70 for-a-secure|home may, de86 low-income|family can + family removes x2 — subject NP closed before the main verb, medial for example/for instance verified natural and accepted on all 11); structure masks hand-written where hand EN rewrites had left formula = EN verbatim (2026 de40/de87/de99) or masked a gerund head (2025 de71 flying); de144 cue completed to the full comparative, de151 cloze hint no longer leaks its answer; JS fixes: infinite loop in `discourseScopeBad` final-heads scan on a split/reversed two-chunk movable group (2025 de2 intro2 order c1 c2 c3 c5 c4 hung the checker — the real cause of the earlier full-check timeouts, not contention), dangling-participle heuristic no longer rejects a complete gerund subject + lexical verb (de86), empty-slot drop no longer removes a first outline slot, and identity-keyed memoization of `deriveMovableAdjuncts` (semantics unchanged) so corpus permutation guards run in ~83 s.
- `node check.js` exit 0 at round 34 (83 s): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,083, 2026: 13,759 (invalid 0, total 25,842); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,437; cloze 5,245 (variants 1,972, null 3,049); assembly 8,646 sentence parts (movable 3,238, alternative orders 3,219, null 0; raw movable groups 2,448, main-adjunct 449, alt orders checked 2,307; permutation enumeration accepts 14,771 orders, 6,125 of them alternative); tab2 attestation 2,561 in_sentence / 679 expansion, head labels Gần nghĩa 3,213 / Tương phản — không thay thế 22; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33 and round34 guards (final-stack/although-semi/for-example-before-subordinate/discourse-after-discourse/stranded-prep/be-ing-object/gerund-incomplete/however-before-but/cloze-blank/chip classes all 0, for-example medial accepted 510, however medial after fronted because 23) all 0.
- Pipeline `round34_hand2025 -> round34_hand2026 -> round34_handoverlay -> round34_sync` verified by the final integrator: from the `475352d` tree it reproduces the round-34 data byte-exact, and re-running it on the synced tree is zero-change with stable hashes. Resolution unchanged: **1,618 Fixed / 0 Pending / 0 Rejected**; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue; regeneration byte-identical). UI QA re-run 2026-12-22 on round-34 data/code (`node qa/ui-qa.mjs` exit 0, 14 refreshed shots at 390/1440 px incl. alt-route de108 pairing guidance, no horizontal overflow, console clean, tab-3 exercise OK at both widths; see `qa/README.md`). No merge to main, no deploy; merge/deploy needs separate Owner approval.

## Status at round 33 (hand-edit, 2026-12-22)

- Round 33 (Owner hand-edit order; rules scanned candidates only, final content hand-written per record): hand2025 311 field changes, hand2026 115 field changes incl. handwriting cues, handoverlay tab2 132 hand edits + 3 exact assembly records, JS discourse/chips guards; integrator `fix/round33_sync.py` mechanical sync only (98 stale overlay slots synced, 29 EN-changed, 1 cloze span re-anchored, 1 cloze nulled honestly where the hand rewrite removed its span, 22 assembly records re-chunked generic + 7 exact hand re-chunks, attestation unchanged 2,568/672). Pre-sync check errors resolved honestly: function/title 14 and slotSourceMismatch 98 cleared by sync; tab2 POS `clause` admitted for 2026 de40 `populations age`; structureCollapse 2 folded back into the owning hand scripts (2025 de44 placeholder masks `sport's` whole, 2026 de120 `Higher` unmasked); count pins updated to verified counts (reviewFn 645, cues 25,824, movable raw 2,455/452, alt 2,318, head labels 3,215/20, cloze 5,254), not weakened.
- `node check.js` exit 0 at round 33: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 645, titles 97; cues 2025: 12,064, 2026: 13,760 (invalid 0); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,447; cloze 5,254 (variants 1,974, null 3,040); assembly 8,647 sentence parts (movable 3,233, alternative orders 3,198, null 0; raw movable groups 2,455, main-adjunct 452, alt orders checked 2,318); tab2 attestation 2,568 in_sentence / 672 expansion, head labels Gần nghĩa 3,215 / Tương phản — không thay thế 20; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; systemic, re-sample, JS-derived, frame/assembly, route-label and round33 guards (as-evidence movable 0, stacked discourse 0, than-clause discourse 0, medial-after-verb accepted 486, chip year/contact 0) all 0.
- UI QA re-run 2026-12-22 on round-33 data/code (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route de108 pairing guidance, no horizontal overflow, console clean, tab-3 exercise OK at both widths; see `qa/README.md`).
- Pipeline `round33_hand2025 -> round33_hand2026 -> round33_handoverlay -> round33_sync` re-run idempotent (zero changes, hashes stable). Resolution unchanged: **1,618 Fixed / 0 Pending / 0 Rejected**. No merge to main, no deploy; merge/deploy needs separate Owner approval.

## Status at round 32 (counts refresh, 2026-12-21)

- `resolution.csv`: **1,618 Fixed / 0 Pending / 0 Rejected** (P0 20, P1 883, P2 715 — all Fixed), unchanged by round 32. No pending set remains.
- `node check.js` exit 0 at round 32: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,035, 2026: 13,756 (invalid 0); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,446; cloze 5,255 (variants 1,974, null 3,039); assembly 8,647 sentence parts (movable 3,202, alternative orders 3,137, null 0); tab2 attestation 2,568 in_sentence / 672 expansion; systemic, re-sample, JS-derived, frame/assembly and route-label guards all 0.
- `coverage-after.csv`: 16,320 rows, 11,883 `pass`, 4,437 `issue` — regenerated in round 32 incl. the 2025 de52 round27 routes; the `issue` rows are the alternative-route systemic residual, not pending audit findings.
- `ipa-sources.csv`: 270 entries — 237 verified-dictionary, 1 verified phrase-entry, 32 composed from verified parts, 0 pending.
- Round 32 (JS discourse guards; source2025 intro/degree + strict cues; source2026 de51 differentiated + alt strict cues; overlay tab2 70 / tab1 76 / assembly severed-NP; integrator sync 218 EN-changed slots, cloze restored 19, de51/de127 stance labels): docs refreshed to the counts above, UI shots 14 incl. alt-route de108.
- Round 33 (hand overlay, tab2 + docs): round-27 C tab2 sample 2 blocking + 94 minors hand-fixed, plus hand-reviewed scan extras (pronoun-subject, modal-in-VI, near-clause head, meta condition) and 3 exact assembly rechunks from reader D; no attestation change; term changes only 2025 de1 gaining its object and de58 hold officials accountable. Counts in this section are the round-32 counts; round-33 counts are in the round-33 status section above (pushed as `475352d`).
- Sections below are the chronological record; where an older section gives then-current counts, the round-32 status above supersedes it.

## What was merged

Inputs: `fragments/batch-A..P.json`, `pilot/pilot-data.json`,
`fragments/ipa-full.csv`, `fragments/lab-topics-fixed.js`, plus the already
rewritten tab logic in `language-lab.js` / `index.html` / `check.js`.
Merge script: `fix/merge.py`; resolution/coverage/IPA generator:
`fix/resolution.py`. Both are committed so the merge is reproducible.

Order of application: pilot primary slots first (2025 de21/de53/de69,
2026 de120/de151, guided de1), then batches A–P (primary slots and/or
`slot_patches` in each batch's schema variant, including batch C
`applies_to`, batch E field-level patches + 2 inserts, batch G
alternative-route patches, batch H extra patches), then a systemic pass
over **all** routes, then `academic-v2.json` is built from the merged data.

### Counts (from `fix/merge-stats.json`)

| Item | Count |
|---|---:|
| Prompts in academic-v2 | 270 (115 + 155) |
| Tab 1 paraphrases | 540 (2/prompt) |
| Tab 2 vocabulary items | 3,240 (12/prompt) |
| Stances in academic-v2 | 630 (incl. guided-positive/negative and the 9 added stances) |
| Primary/guided slots in academic-v2 (tab 3) | 8,294 |
| Tab 4 argument chains | 630 stances |
| Primary slots applied from fragments | 4,615 |
| Slot-patch targets applied | 1,170 (+2 inserted synthesis slots) |
| Records total (merge-time, check.js classifier; round-32: 16,286) | 16,276 |
| Records touched editorially | 5,727 |
| Records systemic-only (mostly alternative routes) | 10,297 |
| Cues dropped as non-verbatim | 540 |
| Attested cues derived (empty/invalid/linker-only) | 2,980 |
| Ideas re-gisted (`idea != vi`, incl. truncated editorial gists) | 12,007 |
| Function-specific structures derived | 10,335 |
| Routes reordered to fragment slot order | 7 |

### Systemic pass (all routes, incl. alternative)

- `words`: only cues occurring verbatim with word boundaries in `en` are
  kept (exact casing from the sentence, de-duplicated, contained cues
  dropped); empty/invalid/linker-only cue sets get a derived attested cue
  (tab-2 vocab term attested in the sentence first, otherwise the best
  content-word window). Result: 0 empty `words`, 0 invalid cues.
- `idea`: gist different from `vi` everywhere (0 `idea == vi`), including
  re-gisting truncated editorial ideas that ended mid-phrase.
- `structure`: generic fallback descriptions replaced with a
  function-specific frame (by canonical title function) naming the slot's
  key cue. Detailed titles (e.g. `Luận điểm chính (nhượng bộ)`,
  `Báo trước hai phần`) classify via title-prefix rules in
  `language-lab.js`, with concession/contrast modifiers.
- No `undefined`/`null`/TODO/placeholder text in displayed fields (0 records).
- `lab-topics.js` replaced with `fragments/lab-topics-fixed.js`
  (270 entries; 471/540 IPA strings changed from the eSpeak original;
  8 entries later corrected in place, so the current file is no
  longer byte-verbatim with the fragment).

### ID preservation and exceptions

Topic/stance/route/slot IDs are preserved, including mapping fragment
shorthand/generic slot names onto long base IDs (batch H `b2s3–b2s5`,
`alt_s3`). Two documented exceptions, both from the fragments themselves:

1. Guided-positive (`handwriting.json`): old Body 2 slots
   `benefit/concede/compare` + conclusion `overall` are replaced by the
   rewritten five-sentence Body 2 `b2s1–b2s5` + `conclusion` (pilot/batch H).
2. 2025 de67 integrated: `b2_synthesis_c` inserted after `b2s5` in both
   Body 2 routes (batch E insert patches).

At merge time stance counts were 2025: 283, 2026: 336 (branches
1,407/1,368); the missing-stance round below later added 9 stances
(after the missing-stance round: 289/339, branches 1,440/1,380), including 2026 de1 `positive`.

## Findings resolution (`resolution.csv`, 1,618 rows)

| Status | Count |
|---|---:|
| Fixed | 1,618 |
| Pending | 0 |
| Rejected | 0 |

All 1,618 findings are Fixed (P0 20/20, P1 883/883, P2 715/715),
including the 259 topic-pair/IPA findings (217 entries verified
page-by-page), the 7 missing-stance findings and the 62
alternative-route semantic findings. No finding was rejected and none
remains pending. Mapping: topic-pair → `lab-topics.js` +
academic-v2 tab 2; slot → patch/primary slot in base JSON + tab 3/tab 4;
tab logic → `language-lab.js`; UI → `index.html`. Each row carries
`status`, `resolution`, and `location`.

`coverage-after.csv`: 16,320 rows (year/topic/stance/section/route/tab),
11,883 `pass`, 4,437 `issue` (alternative routes outside the 60 reviewed
units: vocab/structure/linking are systemic-only — residual risk, not
pending findings; regenerated round 32 incl. 2025 de52 round27 routes). `ipa-sources.csv`: 270 entries — 237
verified-dictionary, 1 verified phrase-entry, 32 composed from verified
parts, 0 pending.

## Check output (round 32, `node check.js`, exit 0)

Counts: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,035, 2026: 13,756 (invalid 0); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,446; cloze 5,255 (variants 1,974, null 3,039); assembly 8,647 sentence parts (movable 3,202, alternative orders 3,137, null 0); tab2 attestation 2,568 in_sentence / 672 expansion. All guard classes (systemic, re-sample, JS-derived, frame/assembly, route-label, round23/24/31/32 guards) report 0 failures; full machine output is reproduced by running `node check.js`.

`check.js` fails (not warns) on unknown sentence function, empty/invalid
cues, `idea == vi`, placeholder text, and every guard class above
(systemic, re-sample, JS-derived, frame/assembly, route-label).

## Honest limits

- Cloze/assembly overlay exists and renders in tab 3 (counts above);
  it is rule-derived, sampled and guarded, not hand-edited per record.
- Alternative routes outside the 62 named findings remain systemic-only
  (4,437 `issue` coverage rows); see the residual section at the end.
  Do not present the whole bank's alternative routes as editorially
  verified.
- Derived cues/gists/frames on systemic-only records are mechanical and
  attested/function-specific, but they are not editorial writing.
- UI QA at 390/1440 px was re-run 2026-12-22 on the round-38
  data/code (`node qa/ui-qa.mjs` exit 0, 14 refreshed shots incl.
  alt-route de108 pairing guidance + `qa/ui-qa-report.json`, no
  horizontal overflow, console clean, tab-3 exercise OK at both
  widths); real user-browser/HTTP serving remains unverified
  (sandbox Chromium limits in `qa/README.md`).
- The branch was pushed as `cffbdca` (rounds 7–32, PR #1),
  `475352d` (round 33), `7d275c5` (round 34), `a546f47`
  (round 35), `de22bb0` (round 36) and `80354c4` (round 37);
  round 38 is committed and pushed to the same PR #1 branch in
  this commit. Nothing was merged or deployed. Merge/deploy
  needs separate Owner approval. No fresh independent semantic
  sample has been run after round 38 yet.

## Alternative-route semantic fix (62 findings, Owner-confirmed)

Script: `fix/alt_route_fix.py` (idempotent; keys in
`fix/alt-route-editorial-keys.json`). Scope: the 60 alternative-route
units named by the 62 then-pending findings, 313 slots in `2025.json` /
`2026.json`, IDs preserved. Every unit was read in full against its
prompt, intro2, conclusion, the other body paragraph and the primary
route before patching.

- 27 stale shared s1/s2 slots synced to the editorial primary en/vi/title.
  This removes all five P0 “Supporters of this view…” attributions
  (2026 de31/de35/de40/de50/de59 `view_a_stronger` Body 1 `b1s1` now
  “Supporters of the opposing view…”, Vietnamese corrected to
  “quan điểm đối lập” in de50/de59 where the primary vi still said
  “quan điểm này”), the same fault in de29/de31 integrated/view_b, and
  stance-weakening topic sentences (de67, de68, de69, de73, de81, de87,
  de90, de124, de130, de140, de144, de148, de34, de66).
- Authored linking fixes: de82 branch (local services as a different
  response), de108 branch/result (deterrence depends on detection),
  de144 detail (progressive tax “rather than a rigid cap”).
- Title/function corrections on de29/de35 illustrate/evaluate routes
  and de108 branch.
- Cue repair in 37 slots (verbatim, complete phrases; fragment cues such
  as “view argue” dropped/extended), structure rewritten in all 313
  slots by function + real linker + cue, idea re-gisted in 37 changed
  slots. 2025 de61 keeps “Supporters of this view” (single-proposition
  task, shared with primary, unambiguous from intro1).
- `resolution.csv`: 62 findings moved to Fixed (intermediate split then
  1,352 Fixed / 266 Pending; split after the completion round is 1,618 / 0). `coverage-after.csv`: the 60 reviewed units pass
  vocab/structure/linking (180 rows); 4,431 `issue` rows remain for
  alternative routes outside this scope. `fix/resolution.py` regenerates
  both files with these results.
- `academic-v2.json` holds primary routes only and was not rebuilt.
  `node check.js` exit 0 (output above). Nothing was pushed at that stage (the branch was later pushed as `cffbdca`); nothing merged/deployed.

## Missing-stance fix (7 findings + 2026 de1 positive, Owner-confirmed 2026-12-21)

Script: `fix/add_missing_stances.py` (idempotent; keys in
`fix/new-stance-editorial-keys.json`). Owner explicitly confirmed
proceeding after the execution-risk warning. Nothing was pushed at that stage (the branch was later pushed as `cffbdca`); nothing merged/deployed.

Decisions:

- Findings 291/296/641 (2025 de33/de35/de95): add `completely_agree`;
  642 (2025 de108): add `completely_disagree`. Each completes the
  largely/completely × agree/disagree set and has **no concession body**
  (both bodies argue the extreme; de95 "not essential" is argued as
  not-indispensable/probabilistic, de35 "responsible" as preserving both
  culture and environment, de108 rejects the more-important-than-ever
  comparison rather than the value of relations).
- Finding 361 (2025 de53) covers both missing extremes, so **two**
  stances were added, each answering both propositions:
  `completely_agree` stops growth and rejects the only-way claim;
  `completely_disagree` keeps growth as the only way and rejects
  stopping. Total new stances from the 7 findings: 8.
- Findings 1046/1047 (2026 de95/de102, previously `largely_disagree`
  only): add `largely_agree`, the symmetric opposite with a concession
  body, matching the dominant 2026 largely/largely pattern rather than
  an extreme ban stance.
- 2026 de1 `positive` was required to expose the positive verdict in the
  base bank (previously only `default` = mainly negative plus guided
  samples): added from the batch-I draft with full routes; `default`
  key preserved and relabelled "Chủ yếu tiêu cực (default)" in
  academic-v2/UI; guided-positive/negative unchanged.
- Full routes: route counts mirror the sibling stance of each prompt
  (primary + alternatives, shared s1/s2, distinct s3–s5), intro1 copied
  verbatim from the sibling stance, intro2 forecasts both bodies so any
  body1×body2 combination stays coherent. Existing topic/stance/route/
  slot IDs preserved; new alt slot IDs are stance-scoped. UI stance
  labels for `completely_agree`/`completely_disagree` added (previously
  fell back to the raw code).
- Counts: 2025 profiles 283 → 289, branches 1,407 → 1,440; 2026
  profiles 336 → 339, branches 1,368 → 1,380; academic-v2 stances
  621 → 630, primary records 8,177 → 8,294. `check.js` asserts and
  README table updated. `resolution.csv`: 7 findings Pending → Fixed
  (intermediate split then 1,359 Fixed / 259 Pending; the IPA round
  below closed the rest — 1,618 / 0 after that round).
  `coverage-after.csv`: +252 rows, all pass (new-stance routes are
  editorially authored); 4,431 systemic-only alt-route issue rows remain.

Check output at that round (`node check.js`, exit 0; cloze/assembly
were added later — round-32 output in the status section above):

```
{ year: 2025, topics: 115, profiles: 289, branches: 1440 }
{ year: 2026, topics: 155, profiles: 339, branches: 1380 }
systemic: { ideaEqualsVi: 0, placeholderRecords: 0, emptyWords: 0, invalidCues: 0 }
classifier: { records: 16276, unknownFn: 0, reviewFn: 641, titles: 95 }
cue coverage: 2025 records 8270 cues 11991 invalid 0; 2026 records 8006 cues 13834 invalid 0
overlay: { source: 'academic-v2.json', topics: 270, stances: 630, records: 8294,
  coveragePct: 50.96, vocabRecords: 4497, relationRecords: 8294,
  clozeCount: 0, assemblyCount: 0, functionMismatch: 0, unmatchedRecords: 0 }
check.js: OK
```

Honest limits: new stances were read in full as primary-route essays and
alt-route combinations checked against intro2/conclusion by the author;
no independent semantic sample, no live-browser UI QA of the new stance
selections, and other prompts' absent stance levels (not named by a
finding) remain a product decision. Re-running `fix/merge.py` would keep
the new stances in the base bank but regenerate academic-v2 tab4 chains
generically — re-run `fix/add_missing_stances.py` after any merge.

## Completion round 2026-12-21 (Owner: finish pending)

- IPA: 217/217 entries (259 findings) verified page-by-page against
  Cambridge UK / Oxford BrE (`fix/ipa_verify.py`,
  `ipa-verification-evidence.csv` 2,612 tokens, 0 mismatch); corrections
  applied. Resolution after that round: **1,618 Fixed / 0 Pending / 0 Rejected**.
- Missing stances: 9 stances added (7 findings + 2026 de1 positive),
  IDs preserved; 2025 stances 289, 2026 stances 339.
- Cloze/assembly overlay generated and rendered in tab 3 (counts at
  that round: cloze 5,272, assembly movable 3,523; round-32 counts in
  the status section above), answers hidden until first attempt.
- `node check.js` OK; UI QA 390/1440 screenshots in `qa/`.

## Independent-sample blocker round 2026-12-21

- Tab 1 stale stance analysis rewritten for 2025 de33/de35/de53/de108 and
  2026 de95/de102; single-route prompts no longer carry dev bookkeeping
  (`fix/learner_meta_cleanup.py`, idempotent).
- `[NP]` Tab 3 placeholders: 569/569 derived into sentence-specific,
  function-labelled structure frames in `academic-v2.json` and 569/569 in
  source `2026.json` (2026 de61–de80; 361 unique frames;
  `fix/structure_frames.py`; `fix/merge.py` re-derives any `[NP]`).
- Assembly movable chunks restricted to frontable subordinate/adverbial
  elements: coordinate but/and/or/yet/so clauses and when/whenever clauses
  never move, final while-contrast clauses do not front, fronted segments
  stop at the main clause. Movable records 3,523 → 2,646 generated
  (2,655 overlay records incl. guided); 0 movable chunks start
  but/and/or/yet/so/when/whenever; 0 final movable while.
- 2025 de95 completely_agree intro2 Vietnamese negation restored
  ("chứ không phải là điều không thể thiếu") in `2025.json`,
  `academic-v2.json`, and `fix/add_missing_stances.py`.
- Cloze reframed in UI as exact recall of the model sentence; safe
  synonym groups expanded (linkers, verb-that, conditional fixed patterns,
  context-whitelisted collocations; stance verbs deliberately excluded).
  Cloze 5,272 → 5,388 at that round; with accepted variants 1,294 → 2,108 (round-31: 5,255 / 1,968). Hints now
  name the actual blank type in context (verb/adjective/noun modifier/
  noun/gerund/participle).
- Learner-facing dev meta purged corpus-wide (sau vá, finding/P-tags,
  lỗi gốc, pilot, xem position, dữ liệu gốc, không tự thêm, cue/eSpeak/
  IPA cũ, stance keys, machine chain codes); Tab 4 chains rendered as
  Vietnamese learner prose. `check.js` now guards `[NP]`, invalid movable
  starters/final while, and dev-meta patterns in learner fields.
- `node check.js` OK at that round (superseded counts): overlay records 8,294; cloze 5,388 (variants 2,108,
  null 2,906); assembly parts 8,224 (movable/alternative orders 2,655,
  null 312); classifier unknown 0.
- UI QA `node qa/ui-qa.mjs` exit 0 at 390/1440: no horizontal overflow,
  console clean, exact-recall instruction present, wrong feedback
  "Chưa khớp câu mẫu", reveal distinguishes model answer from accepted
  variants, contend/maintain accepted for argue, assembly check/reset OK.

Honest limits: structure frames and cloze/assembly remain rule-derived;
samples were read and heuristics fixed, but a fresh independent semantic
sample is still the release gate. Alternative routes outside the 62 named
findings remain systemic-only (see `remaining-issues.md` §2).

## Re-sample blocker round 2026-12-21 (corpus-wide)

- Cloze variants context-whitelisted in `fix/cloze_assembly.py`:
  `instead of` only substitutes for `rather than` before an NP or
  V-ing (incl. simply/merely + V-ing), never before a bare verb, past
  form or because-clause; `growing/increasing` only before whitelisted
  head nouns (reliance/population/agency/trend/use/number…, not
  old/seasons/suburbs); `prevent/avoid` no longer interchangeable
  before `suffering`. Corpus scan: 0 invalid in each class. Cloze
  5,402 at that round (variants 2,052, null 2,892; round-31: 5,255/1,968/3,039).
- POS hints rewritten as neighbour-based parser heuristics
  (`blank_type`): noun subjects (disadvantages/needs/funding),
  noun modifiers (waste/reference/train/training facilities),
  adjective vs verb separate, verb work hard/long shifts vs noun
  modifier work experience, noun practice, past verb appeared,
  predicative crucial for, gerund subjects/objects vs participle
  postmodifiers. Collocation-head hints 2,453; known wrong-scale
  patterns scan 0 (guarded in `check.js`). Parser remains heuristic.
- Assembly movable: non-final linkers (more importantly 55, in
  conclusion 34, as a result 10, by contrast 2, moreover 1, plus
  above all/furthermore/in addition/in contrast/for this reason/
  to conclude/in summary/to sum up) never trail at the end; final
  subordinate clauses never front across a semicolon or coordinate
  clause (22 stated cases). Scan 0/0. Movable overlay records 2,552 at that round (a later count in that sequence: movable
  sentence parts 2,547, alternative orders 2,545; round-32: movable 3,202, alternative orders 3,137).
- Learner meta: Tab 4 machine codes purged (additional_lý do 22,
  B2g7/B1partialfix/B2_synthesis class 25, illustration_extension,
  synthesis/integrated/limitation/primary/default words) — chains
  3,310, underscore 0; Mặc định/English stance labels relabelled in
  learner Vietnamese (2026 de110 default → “Chủ yếu tích cực”,
  negative → “Chủ yếu tiêu cực”; content “mặc định” in 2026
  de106/de151 kept); UI menus show Vietnamese labels only (no
  largely_agree/primary/default codes, topic “Đề N — title”); Tab 2
  “Đã loại…” bookkeeping removed. Stance keys stay internal IDs.
- Verbatim formula rows 858 → 0 (academic) and base structure==en
  0/0: frames regenerated from function + sentence pattern
  (academic frames changed 1,200 incl. 594 derived-frame class;
  2025 base 51, 2026 base 1,160). Truncated idea gists: academic
  4,631 regenerated as complete phrases (task count 4,610 by its
  counting method; prefix scan now 0), base 2025 5,677 / 2026 5,587;
  editorial non-prefix gists preserved. Regenerated gists are
  complete-proposition gists, not hand-shortened.
- Frame misparse class (de68/de70): start-anchored shortening (no
  dropped subject/auxiliary), Whether-clause subject (main verb
  remains), noun-homograph subject heads (rates/labels/leave/waste),
  participle modifiers in subject NP (trained technician, arrangements
  agreed with employers), modal+be+entitled, both clauses framed
  across “;”/“, so”/“, but”. de68/de70 frames read in full.
- 2025 de95 disagree intro/conclusion strawman fixed: rejects
  “not essential” (the prompt claim), not “unnecessary”, in
  academic + 2025 base (EN/VI/idea). 2025 de1 vocab example fixed
  (“embed major international events within existing subjects”);
  subject+verb cues purged (view argue academic 75 + base 179,
  other subject+argue 8+8 → noun phrase or “argue that”).
- `fix/merge.py` systemic pass updated to not reintroduce these
  classes (complete gist, verbatim-frame derivation, cue fix,
  default label, learner chain labels); merge itself not re-run.
- Generators idempotent (hash-stable re-run). `node check.js` OK
  with new guards for every class above (re-sample guards all 0).
  UI QA `node qa/ui-qa.mjs` exit 0 at 390/1440: no overflow,
  console clean, menus Vietnamese-only, de1 vocab example correct.

Honest limits: POS/frame parsing is heuristic and sampled, not a
full POS tagger or hand edit; complete-proposition gists are longer
than editorial gists; movable removal is conservative (some
list-comma even-though cases lose movable status). Fresh independent
semantic sample remains the release gate. Nothing was pushed at that stage (later pushed as `cffbdca`); nothing merged/deployed.

## Fresh-sample round 2026-12-21 (JS-derived + data fixes)

Fixes from the fresh independent sample, in `language-lab.js` /
`check.js` (render-time derivation, so no stale derived text is stored)
and in the base/overlay data. `node check.js` exit 0 with the new
JS-derived guards all 0 (round-32 output in the status section above).

- Tab 3 frames: slot typing is context-driven (`makeFrame`/
  `normalizeFrame` against the model sentence) — `because` slots are
  clauses, `because of` is restored where the sentence has it, content
  placeholders are no longer typed `noun_phrase`, double-preposition
  patterns (`of [cụm giới từ…]`) are repaired, and new slot types
  `verb_phrase`/`content` are used where the context requires them.
- Tab 4 relations: `deriveRelationToPrev` derives the relation from
  stance structure — every `intro2` is `stance_forecast`; discuss-both-
  views `b1s1` is `concession` and `b2s1` is `weighing`
  (view_a_stronger/view_b_stronger/integrated). Guard: badIntro2 0,
  badDiscussHead 0.
- Tab 2 near-synonyms: `substitutable_in_context` is only claimed with
  a safe, article-correct substitution test built from the actual
  example (`buildNearSynonym`/`safeSubstitutionTest`); false positives
  (e.g. punished/adult-level penalties, carbon footprint/emissions,
  hedged or example-less pairs) are downgraded and carry no invented
  substitution sentence. Guard: badSubstitutable 0.
- Idea display: an `idea` that duplicates the Vietnamese translation
  (verbatim, substring, or title-label + translation) is hidden
  (`isIdeaDuplicate`) instead of shown as a separate gist.
- Tab 1 pitfalls: empty pitfall lines are filtered before rendering
  and before the "has analysis" test. Guard: emptyPitfalls 0.
- Assembly/cloze interaction: cloze answers are masked in assembly
  tray/chosen/aria/preview/feedback until the first attempt
  (`displayText`/`maskClozeAnswers`), and chunk capitalisation keeps
  proper nouns capitalised while lower-casing common starters after a
  comma (`assembleChunkText`).
- Data: tab 4 argument chains rewritten as learner prose (881 chain
  entries changed in `academic-v2.json`); sampled primary/alternative
  sentences, Vietnamese, ideas, cues and structures corrected in
  `2025.json`/`2026.json` (en changed in 75 + 23 slots, incl.
  alternative-route slots); near-synonym conditions/IPA and cloze/
  assembly precedence corrected in the overlay. Exercise counts at round 31:
  cloze 5,255 (variants 1,968, null 3,039), assembly 8,647
  parts (movable 3,199, alternative orders 3,140, null 0).

## Alternative-route residual (honest)

The 62 named alternative-route findings (60 units / 313 slots) are
Fixed and editorially reviewed. Alternative routes **outside** those
60 units were not editorially reviewed as whole routes: they carry the
systemic pass plus the sampled corrections above, and
`coverage-after.csv` still shows 4,437 `issue` rows for them
(vocab/structure/linking systemic-only). Argument logic across
body1×body2 combinations, stance compatibility and example/consequence
fit on those routes still need an editorial pass before they are
presented as verified. This is a residual quality risk outside the
1,618-finding set — resolution is 1,618 Fixed / 0 Pending — and it is
the main item for the Owner's release decision, together with a fresh
independent semantic sample. Nothing was pushed at that stage (later pushed as `cffbdca`); nothing merged/deployed.
