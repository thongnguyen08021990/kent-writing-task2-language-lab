# Language Lab academic-v2 — fix report

Branch: `fix/language-lab-academic-v2` (Owner confirmed). Base commit `db5ccee`.
No push, no deploy, no merge to main. Local commits only.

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
| Stances in academic-v2 | 621 (619 base + guided-positive/negative) |
| Primary/guided slots in academic-v2 (tab 3) | 8,177 |
| Tab 4 argument chains | 621 stances |
| Primary slots applied from fragments | 4,615 |
| Slot-patch targets applied | 1,170 (+2 inserted synthesis slots) |
| Records total after merge | 16,024 |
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
- `lab-topics.js` replaced verbatim with `fragments/lab-topics-fixed.js`
  (270 entries; 471/540 IPA strings changed from the eSpeak original).

### ID preservation and exceptions

Topic/stance/route/slot IDs are preserved, including mapping fragment
shorthand/generic slot names onto long base IDs (batch H `b2s3–b2s5`,
`alt_s3`). Two documented exceptions, both from the fragments themselves:

1. Guided-positive (`handwriting.json`): old Body 2 slots
   `benefit/concede/compare` + conclusion `overall` are replaced by the
   rewritten five-sentence Body 2 `b2s1–b2s5` + `conclusion` (pilot/batch H).
2. 2025 de67 integrated: `b2_synthesis_c` inserted after `b2s5` in both
   Body 2 routes (batch E insert patches).

Stance counts are unchanged (2025: 283, 2026: 336; branches 1,407/1,368).
The proposed new `positive` stance for 2026 de1 and other missing stances
were **not** added — see `remaining-issues.md`.

## Findings resolution (`resolution.csv`, 1,618 rows)

| Status | Count |
|---|---:|
| Fixed | 1,352 |
| Pending | 266 |
| Rejected | 0 |

Pending breakdown: 259 topic-pair/IPA findings whose IPA is
`url-recorded` only (217 entries; relation/condition fixed, dictionary-page
verification pending) and 7 missing-stance findings. The 62
alternative-route semantic findings are Fixed (see below); P0 is now
20 Fixed / 0 Pending. No finding was rejected; unresolved items are
Pending rather than rejected. Mapping: topic-pair → `lab-topics.js` +
academic-v2 tab 2; slot → patch/primary slot in base JSON + tab 3/tab 4;
tab logic → `language-lab.js`; UI → `index.html`. Each row carries
`status`, `resolution`, and `location`.

`coverage-after.csv`: 16,060 rows (year/topic/stance/section/route/tab),
11,629 `pass`, 4,431 `issue` (alternative routes outside the 60 reviewed
units: vocab/structure/linking are systemic-only). `ipa-sources.csv`: 270 entries from `ipa-full.csv` —
20 verified, 1 verified phrase-entry, 32 composed from verified parts,
217 pending dictionary verification.

## Check output (`node check.js`, exit 0)

```
{ year: 2025, topics: 115, profiles: 283, branches: 1407 }
{ year: 2026, topics: 155, profiles: 336, branches: 1368 }
systemic: { ideaEqualsVi: 0, placeholderRecords: 0, emptyWords: 0, invalidCues: 0 }
classifier: { records: 16024, unknownFn: 0, reviewFn: 637, titles: 94 }
cue coverage: 2025 records 8087 cues 11584 invalid 0; 2026 records 7937 cues 13673 invalid 0
overlay: { source: 'academic-v2.json', topics: 270, stances: 621, records: 8177,
  coveragePct: 51.03, vocabRecords: 4440, relationRecords: 8177,
  clozeCount: 0, assemblyCount: 0, functionMismatch: 0, unmatchedRecords: 0 }
check.js: OK
```

`check.js` was strengthened: unknown sentence function, empty/invalid
cues, `idea == vi`, and placeholder text are now failures, not warnings.

## Honest limits

- Structural/systemic validation only in this merge; no independent
  semantic sample of the merged primary routes was run here. The 62
  named alternative-route findings were editorially reviewed and fixed
  (below); alternative routes outside those 60 units remain
  systemic-only.
- Derived cues/gists/frames on systemic-only records are mechanical and
  attested/function-specific, but they are not editorial writing; they
  need spot-checking before learner-facing release.
- Tab-2 IPA source URLs are recorded per item; dictionary pages were not
  fetched per item in this merge (hence the `url-recorded` Pending set).
- No cloze/assembly overlay data exists yet (`clozeCount: 0`,
  `assemblyCount: 0`); the UI shows frames/examples and does not invent
  exercises or grade alternative word orders wrong.
- UI was not visually QA'd at 390/1440 px in this merge (no live browser
  in this session); tab/state logic is covered by `check.js` unit tests
  and code inspection only.
- Nothing was pushed or deployed. Merge/deploy needs separate Owner approval.

## Alternative-route semantic fix (62 findings, Owner-confirmed)

Script: `fix/alt_route_fix.py` (idempotent; keys in
`fix/alt-route-editorial-keys.json`). Scope: the 60 alternative-route
units named by the 62 Pending findings, 313 slots in `2025.json` /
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
- `resolution.csv`: 62 findings Pending → Fixed (1,352 Fixed / 266
  Pending; P0 20/0). `coverage-after.csv`: the 60 reviewed units pass
  vocab/structure/linking (180 rows); 4,431 `issue` rows remain for
  alternative routes outside this scope. `fix/resolution.py` regenerates
  both files with these results.
- `academic-v2.json` holds primary routes only and was not rebuilt.
  `node check.js` exit 0 (output above). Nothing pushed/deployed/merged.

## Missing-stance fix (7 findings + 2026 de1 positive, Owner-confirmed 2026-12-21)

Script: `fix/add_missing_stances.py` (idempotent; keys in
`fix/new-stance-editorial-keys.json`). Owner explicitly confirmed
proceeding after the execution-risk warning. Nothing pushed/deployed/merged.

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
  (1,359 Fixed / 259 Pending, all Pending now IPA url-recorded).
  `coverage-after.csv`: +252 rows, all pass (new-stance routes are
  editorially authored); 4,431 systemic-only alt-route issue rows remain.

Check output (`node check.js`, exit 0):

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
  applied. Resolution now **1,618 Fixed / 0 Pending / 0 Rejected**.
- Missing stances: 9 stances added (7 findings + 2026 de1 positive),
  IDs preserved; 2025 stances 289, 2026 stances 339.
- Cloze/assembly overlay generated and rendered in tab 3: cloze 5,272
  (1,294 with accepted variants), assembly 8,211 records (3,523 movable /
  alternative orders), answers hidden until first attempt.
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
  Cloze 5,272 → 5,388; with accepted variants 1,294 → 2,108. Hints now
  name the actual blank type in context (verb/adjective/noun modifier/
  noun/gerund/participle).
- Learner-facing dev meta purged corpus-wide (sau vá, finding/P-tags,
  lỗi gốc, pilot, xem position, dữ liệu gốc, không tự thêm, cue/eSpeak/
  IPA cũ, stance keys, machine chain codes); Tab 4 chains rendered as
  Vietnamese learner prose. `check.js` now guards `[NP]`, invalid movable
  starters/final while, and dev-meta patterns in learner fields.
- `node check.js` OK: overlay records 8,294; cloze 5,388 (variants 2,108,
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
  5,402 (variants 2,052, null 2,892).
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
  clause (22 stated cases). Scan 0/0. Movable overlay records 2,552.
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
semantic sample remains the release gate. Nothing pushed/merged/
deployed.
