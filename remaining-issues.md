# Remaining issues — Language Lab academic-v2

Status at round 41 (2026-12-22) on `fix/language-lab-academic-v2`: round 40 pushed as `024cf88`; round 41 hand-edit + sync + JS committed and pushed to the PR #1 branch in this commit, not merged/deployed. `node check.js` exit 0: 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,073, 2026: 13,855 (invalid 0, total 25,928); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,399; cloze 5,125 (variants 1,910, null 3,169, multi-occurrence 0); assembly 8,593 sentence parts (movable 3,597, alternative orders 3,566, null 0; raw movable groups 2,379, main-adjunct 417, alt orders checked 2,261; multi-sentence 290 records / 589 parts); tab2 attestation 2,535 in_sentence / 705 expansion, head labels Gần nghĩa 3,217 / Tương phản — không thay thế 20 / Dạng sai cần tránh 1 / Trái nghĩa 2; F contract thresholds cloze 5,125 / movable groups 4,111 / precedence pairs 21,280 / record vocab 7,371 / final forms 4,148; functionMismatch 0, structureCollapse 0, truncatedCue 0, severed A–E 0/0; round41 guards all 0 bad. UI QA `node qa/ui-qa.mjs` exit 0 (390/1440 px, no overflow, console clean, guided de1 Tab1/Tab2 verified; first run hit the 15s wait budget under load, budget raised to 60s and re-run clean; `qa/README.md` round-41 entry). Pipeline `round41_hand2025 -> round41_hand2026 -> round41_handoverlay -> round41_sync` from the `024cf88` archive reproduces the round-41 data byte-exact, each script alone re-run on the synced tree zero-hash-change. Resolution **1,618 Fixed / 0 Pending / 0 Rejected** (unchanged, recounted); coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue, recounted). All 1,618 audit findings are Fixed. No fresh independent semantic sample has been run after round 41 yet. Items below are residual risks outside the finding set, recorded honestly for the release decision.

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
- UI QA at 390/1440 px was re-run 2026-12-22 on the round-39, round-40 and round-41 data/code (`node qa/ui-qa.mjs` exit 0 each round, 14 screenshots incl. alt-route 2025 de108 pairing guidance + `qa/ui-qa-report.json`, no horizontal overflow, console clean, tab-3 exercise OK at both widths; round 41 adds guided de1-2026 Tab1 paraphrase + Tab2 vocab verification and a 60s wait budget after a 15s-budget timeout under load; see `qa/README.md`).
- Independent semantic samples were run (blocker, re-sample and
  fresh-sample rounds; fixes in `FIX_REPORT.md`), but `check.js` itself
  is structural/systemic, not a meaning check — a final fresh sample
  after the last fixes is still the release gate.
- Classifier flags 649 records `needsReview` (round-41 recount; was 647 at round 34) (e.g. topic sentences opening
  with concession/contrast linkers, `evaluation` title); functions are
  assigned, but an editor should confirm the flagged subset.
- Audio/pronunciation listening check: none (no audio in this repo).

## 6. Release gate

Merge/deploy requires separate Owner approval. IPA verification,
missing stances and all 1,618 findings are done (0 Pending). Remaining
before learner-facing release: editorial pass over (or explicit Owner
acceptance of) the systemic-only alternative routes in §2, then a final
fresh independent semantic sample (including generated cloze/assembly
and JS-derived frames/relations) → release.
