# Integration guide — Language Lab academic-v2

Branch `fix/language-lab-academic-v2`, base commit `db5ccee`; rounds 7–32 pushed to the PR #1 branch as `cffbdca`, round 33 pushed as `475352d`, round 34 pushed as `7d275c5`, round 35 pushed as `a546f47`, round 36 committed and pushed to the same PR #1 branch in this commit.
Nothing here is deployed; publish/deploy needs separate Owner approval.

## Files

| File | Role |
|---|---|
| `2025.json`, `2026.json` | Merged base data (115 + 155 prompts, IDs preserved). Primary slots + slot patches applied; systemic pass on all routes. |
| `handwriting.json` | Guided de1 samples, rewritten (positive Body 2 = `b2s1–b2s5` + `conclusion`; negative 15 slots). |
| `lab-topics.js` | Topic pairs, replaced verbatim from `fragments/lab-topics-fixed.js` (270 entries). |
| `academic-v2.json` | Overlay: 270 prompts, each with tab 1 (2 paraphrases + analysis/pitfalls), tab 2 (12 vocab), verified topic-pair correction (270/270, none pending), and per-stance primary `slots`, tab 3 sentence structures (incl. cloze/assembly), tab 4 argument chain; 630 stances / 8,294 records. 2026 de1 also carries `guided-positive`/`guided-negative` stances and `guided` tab 1/tab 2. |
| `language-lab.js` | Four-tab renderer + pure logic (classifier, cue boundary check, linker detection, cloze/assembly grading, overlay normaliser). No render-time invented phrases/patterns/fallback frames. |
| `index.html` | Preview shell: year/topic/stance/route selects, hash state incl. tab+section, guided samples injected as `guided-positive`/`guided-negative` stances of 2026 de1. |
| `check.js` | Validator: structure counts, classifier coverage, systemic asserts (cues/idea/placeholder), overlay validation, logic unit tests. |
| `resolution.csv` | 1,618 findings, all Fixed (0 Pending / 0 Rejected), with status/resolution/location. |
| `coverage-after.csv` | Per route/tab coverage after merge (pass/issue). |
| `ipa-sources.csv` | 270 topic-pair IPA rows with verification status. |
| `fragments/`, `pilot/` | Source fragments (batch A–P, pilot, IPA full set) kept for provenance. |
| `fix/merge.py`, `fix/resolution.py` | Reproducible merge + report generators. |
| `FIX_REPORT.md`, `remaining-issues.md` | Counts/check output and open items. |

## Run locally

```sh
node check.js
python3 -m http.server 8765 --bind 127.0.0.1
# open http://127.0.0.1:8765/
```

Hash format: `#year/topic/stance/route1/route2/tab/section`
(tab = `paraphrase|vocab|structure|linking`). Old 5-part hashes still work.

## How the overlay is consumed

`index.html` fetches `2025.json`, `2026.json`, `handwriting.json`, and
`academic-v2.json` (optional; missing overlay degrades honestly).
`language-lab.js` `normalizeOverlay()` converts the prompt-shaped
academic-v2 (`{prompts: [...]}`) into topics/stances/records keyed by
`year/topic/stance/section/route/slot`; slot `route` is the representative
route (`primary`, a named first route, or `sample` for guided), so tab 3
frames and tab 4 chains attach to exactly the route they were edited for.
Alternative routes have no overlay record: the UI labels them
“chưa có phân tích” instead of inventing analysis, while their base
records still carry systemic cues/gists/frames.

Topic-pair display: all 270 prompts have a verified
`topic_pair_correction` (237 verified-dictionary, 1 verified
phrase-entry, 32 composed from verified parts; no `topic_pair_pending`
remains), so its IPA and near-synonym condition are shown. Full
relation/condition data is in tab 2 and `ipa-sources.csv`.

Render-time derivation (`language-lab.js`, guarded by `check.js` JS-derived guards, all 0): tab 3 frame slot types are derived from the pattern + model sentence (because = clause, because of restored, content placeholders not typed as noun phrases, no double prepositions); tab 4 `relationToPrev` is derived from stance structure (intro2 = stance_forecast, discuss b1s1 = concession, b2s1 = weighing); tab 2 `substitutable_in_context` is only claimed with a safe article-correct substitution test from the actual example; ideas duplicating the Vietnamese translation and empty pitfall lines are not rendered; cloze answers stay masked inside assembly pieces/preview until the first attempt. Counts at round 32 (`node check.js` exit 0; superseded by round-33/34 counts below): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,035, 2026: 13,756 (invalid 0); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,446; cloze 5,255 (variants 1,974, null 3,039); assembly 8,647 sentence parts (movable 3,202, alternative orders 3,137, null 0); tab2 attestation 2,568 in_sentence / 672 expansion; systemic/re-sample/JS-derived/frame-assembly/route-label guards all 0. UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route de108 pairing guidance, no overflow, console clean; see `qa/README.md`).

Counts at round 33 (`node check.js` exit 0, 2026-12-22): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 645, titles 97; cues 2025: 12,064, 2026: 13,760 (invalid 0); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,447; cloze 5,254 (variants 1,974, null 3,040); assembly 8,647 sentence parts (movable 3,233, alternative orders 3,198, null 0; raw movable groups 2,455, main-adjunct 452, alt orders checked 2,318); tab2 attestation 2,568 in_sentence / 672 expansion, head labels Gần nghĩa 3,215 / Tương phản — không thay thế 20; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; systemic, re-sample, JS-derived, frame/assembly, route-label and round33 guards (as-evidence movable 0, stacked discourse 0, than-clause discourse 0, medial-after-verb accepted 486, chip year/contact 0) all 0. UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route de108 pairing guidance, no overflow, console clean; see `qa/README.md`). Round-33 pipeline order: `fix/round33_hand2025.py` -> `fix/round33_hand2026.py` -> `fix/round33_handoverlay.py` -> `fix/round33_sync.py` (mechanical overlay sync only, no content generation) -> `node check.js` -> `node qa/ui-qa.mjs`; re-running the four scripts is idempotent.

Counts at round 34 (`node check.js` exit 0, 2026-12-22): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,083, 2026: 13,759 (invalid 0, total 25,842); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,437; cloze 5,245 (variants 1,972, null 3,049); assembly 8,646 sentence parts (movable 3,238, alternative orders 3,219, null 0; raw movable groups 2,448, main-adjunct 449, alt orders checked 2,307; permutation enumeration accepts 14,771 orders, 6,125 of them alternative); tab2 attestation 2,561 in_sentence / 679 expansion, head labels Gần nghĩa 3,213 / Tương phản — không thay thế 22; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33 and round34 guards (final-stack/although-semi/for-example-before-subordinate/discourse-after-discourse/stranded-prep/be-ing-object/gerund-incomplete/however-before-but/cloze-blank/chip classes all 0, for-example medial accepted 510, however medial after fronted because 23) all 0. Source records: 2025: 8,280; 2026: 7,978 (+ handwriting 28); tab1 540 paraphrases, tab2 3,240 items; cloze 6 spans re-anchored, 9 nulled honestly where hand rewrites removed the span; tab2 attestation 8 terms lost in_sentence, 1 gained (see `fix/round34_sync.py` header); slot-source / tab3 / tab4 / cloze-span / assembly-join mismatches all 0 after sync; resolution unchanged 1,618 Fixed / 0 Pending; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue — regeneration is byte-identical, sync changed no coverage rows). UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route de108 pairing guidance, no overflow, console clean; see `qa/README.md`). Round-34 pipeline order: `fix/round34_hand2025.py` -> `fix/round34_hand2026.py` -> `fix/round34_handoverlay.py` -> `fix/round34_sync.py` (hand-written mirrors + mechanical overlay sync only, no content generation) -> `node check.js` -> `node qa/ui-qa.mjs`; re-running the four scripts is idempotent (zero changes, hashes stable), and running them from the `475352d` tree reproduces the round-34 data byte-exact.

Counts at round 35 (`node check.js` exit 0, 2026-12-22): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,100, 2026: 13,825 (invalid 0, total 25,925); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,160 (variants 1,915, null 3,134); assembly 8,613 sentence parts (movable 3,335, alternative orders 3,291, null 0; raw movable groups 2,409, main-adjunct 428, alt orders checked 2,293; multi-sentence 310 records / 629 parts); tab2 attestation 2,539 in_sentence / 701 expansion, head labels Gần nghĩa 3,214 / Tương phản — không thay thế 22; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; cloze answer multi-occurrence 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33, round34 and round35 guards all 0 (round35 accepted-order classes: while-gerund fronted 163, rather-than fronted 80, so-that fronted 31, however-as-because fronted 41, although-medial-before-because 110, for-example verb-to 34, however after fronted because 35, overall before although 33). Source records: 2025: 8,280; 2026: 7,978 (+ handwriting 28); tab1 540 paraphrases, tab2 3,240 items; cloze 27 spans re-anchored, 85 nulled honestly where hand rewrites removed the span, 12 expanded to the full Tab2 term phrase, answer multi-occurrence 0 corpus-wide; tab2 attestation 26 terms lost in_sentence, 4 gained (see `fix/round35_sync.py` header); slot-source / tab3 / tab4 / cloze-span / assembly-join mismatches all 0 after sync; resolution unchanged 1,618 Fixed / 0 Pending; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue). UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route 2025 de108 pairing guidance, no overflow, console clean; see `qa/README.md`). Round-35 pipeline order: `fix/round35_hand2025.py` -> `fix/round35_hand2026.py` -> `fix/round35_handoverlay.py` -> `fix/round35_sync.py` (hand-written mirrors + mechanical overlay sync only, no content generation) -> `node check.js` -> `node qa/ui-qa.mjs`; re-running the four scripts is idempotent (zero changes, hashes stable), and running them from the `7d275c5` tree reproduces the round-35 data byte-exact.

Counts at round 36 (`node check.js` exit 0, 2026-12-22): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,101, 2026: 13,839 (invalid 0, total 25,940); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,154 (variants 1,916, null 3,140); assembly 8,600 sentence parts (movable 3,362, alternative orders 3,317, null 0; raw movable groups 2,403, main-adjunct 424, alt orders checked 2,290; multi-sentence 297 records / 603 parts); tab2 attestation 2,541 in_sentence / 699 expansion, head labels Gần nghĩa 3,216 / Tương phản — không thay thế 21 / Dạng sai cần tránh 1 / Trái nghĩa 2; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; cloze answer multi-occurrence 0; systemic, re-sample, JS-derived, frame/assembly, route-label, round33, round34, round35 and round36 guards all 0 bad (round36 accepted-order classes: stacked concession+because 183, because+when/where fronted 23, if+and fronted 3, when-front stance 6, while-second-clause 1, while-gerund coordinated 11, when/if medial 25, however-final-mainly 3; without+particularly+when fronted corpus 0 after the handoverlay particularly moves, named case #45 retained). Source records: 2025: 8,280; 2026: 7,978 (+ handwriting 28); tab1 540 paraphrases, tab2 3,240 items; cloze 3 spans re-anchored, 6 nulled honestly where hand rewrites removed the span, answer multi-occurrence 0 corpus-wide; tab2 attestation 2 terms gained in_sentence, none lost (2026 de76 international language after the article-less rename, de29 deliberate transmission; see `fix/round36_sync.py` header); slot-source / tab3 / tab4 / cloze-span / assembly-join mismatches all 0 after sync; resolution unchanged 1,618 Fixed / 0 Pending; coverage-after unchanged 16,320 rows (11,883 pass / 4,437 issue). UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route 2025 de108 pairing guidance, no overflow, console clean; see `qa/README.md`). Round-36 pipeline order: `fix/round36_hand2025.py` -> `fix/round36_hand2026.py` -> `fix/round36_handoverlay.py` -> `fix/round36_sync.py` (hand-written mirrors + mechanical overlay sync only, no content generation) -> `node check.js` -> `node qa/ui-qa.mjs`; running them from the `a546f47` tree reproduces the round-36 data byte-exact, and each script alone re-run on the synced tree is zero-hash-change (proven per script, round 36 flip-flop fix).

## Re-running the merge / canonical pipeline (base + rounds 3–36)

The canonical pipeline is the ordered fix-round sequence below, not `fix/merge.py` alone. Every script in `fix/` that is needed to reproduce the committed tree is listed; `fix/check_frames.py` is a guard, not a fixer, and the `fix/*.json` files are editorial-key inputs to the scripts that read them. JS/HTML edits (`language-lab.js`, `check.js`, `index.html`, `lab-topics.js` corrections) were made alongside the data rounds and are not reproduced by these scripts; `node check.js` exit 0 is the gate after each round.

1. Base merge and reports: `fix/merge.py` (2025/2026/handwriting/lab-topics/academic-v2 from `fragments/` + `pilot/`), `fix/cloze_assembly.py`, `fix/resolution.py` (coverage-after + intermediate resolution/ipa-sources; note `fix/resolution.py` alone leaves the 259 IPA findings Pending — they were closed by `fix/ipa_verify.py --apply` plus the resolution status flip recorded in `FIX_REPORT.md`, and re-running `fix/resolution.py` today would revert `resolution.csv`/`ipa-sources.csv` to that intermediate state while leaving `coverage-after.csv` byte-identical).
2. Unnumbered completion fixes: `fix/alt_route_fix.py` (62 alt-route findings), `fix/add_missing_stances.py` (9 stances; re-run after any merge), `fix/ipa_verify.py --apply` (217 entries page-verified), `fix/learner_meta_cleanup.py`, `fix/structure_frames.py` (also imported by `fix/merge.py`).
3. Rounds 3–6: `fix/round3_2025.py`, `fix/round3_2026.py`, `fix/round3_exercises.py`, `fix/round3b_content.py`, `fix/round3b_frames.py`, `fix/round4_content.py`, `fix/round5_content.py`, `fix/round6_content.py`.
4. Rounds 7–22: `fix/round7_content.py`, `fix/round7_vocab_hints.py`, `fix/round8_js_academic.mjs`, `fix/round9_blocking.py`, `fix/round10_tab3_data.py`, `fix/round11_blocking.py`, `fix/round12_blocking.py`, `fix/round13_check_fail.mjs`, `fix/round14_blocking.py` … `fix/round22_blocking.py` in numeric order.
5. Source/overlay/sync triples, rounds 23–32, in numeric order and in each round's documented internal order: rounds 23–25 `roundN_source.py` / `roundN_overlay.py` / `roundN_sync.py`; rounds 26–32 `roundN_source2025.py` / `roundN_source2026.py` / `roundN_overlay.py` / `roundN_sync.py` (round 32 order: source2025, source2026, sync, overlay — see each script header; `round23_sync.py` is the shared sync the later sync scripts wrap, and `round23_overlay.py`/`round24_overlay.py` provide the chunker machinery the sync scripts import).
6. Round 33 hand-edit (pushed `475352d`): `fix/round33_hand2025.py` -> `fix/round33_hand2026.py` -> `fix/round33_handoverlay.py` -> `fix/round33_sync.py`.
7. Round 34 hand-edit (pushed `7d275c5`): `fix/round34_hand2025.py` -> `fix/round34_hand2026.py` -> `fix/round34_handoverlay.py` -> `fix/round34_sync.py`, then `node check.js` -> `node qa/ui-qa.mjs`.
8. Round 35 hand-edit (pushed `a546f47`): `fix/round35_hand2025.py` -> `fix/round35_hand2026.py` -> `fix/round35_handoverlay.py` -> `fix/round35_sync.py`, then `node check.js` -> `node qa/ui-qa.mjs`. The handoverlay spec in this commit carries the final checked values for the 14 fields the sync integrator literals originally imposed after it (12 expanded cloze spans, de47 outweigh IPA, de106 looting example), so the pipeline from `7d275c5` still reproduces the `a546f47` data byte-exact and each script alone is rerun hash-stable.
9. Round 36 hand-edit (committed and pushed to PR #1 in this commit): `fix/round36_hand2025.py` -> `fix/round36_hand2026.py` -> `fix/round36_handoverlay.py` -> `fix/round36_sync.py`, then `node check.js` -> `node qa/ui-qa.mjs`.

Each round script is idempotent (set-to-value / detector-merge); re-running a later round after an earlier sync is safe, but do not hand-edit merged JSON and then re-run expecting edits to survive — edit fragments, systemic rules, or the owning round script and re-run in order. Per-script rerun hash-stability is proven for rounds 35 and 36 (each of the eight scripts alone on its synced tree: zero hash change); before the round-36 flip-flop fix that claim was false for `round35_handoverlay.py` (14 fields), because the sync literals were a second truth the handoverlay spec did not carry — any future sync literal that supersedes a hand spec must update that spec to the final value in the same commit. The round-34 handoverlay attestation assert accepts both legitimate pipeline positions (pre-sync 2,568/672 from the `475352d` base, post-sync 2,561/679 on a synced-tree rerun); the round-35 handoverlay assert likewise accepts pre-sync 2,561/679 from the `7d275c5` base and post-sync 2,539/701 on rerun; the round-36 handoverlay reports pre-sync 2,539/701 / post-sync 2,541/699; `check.js` pins the final 2,541/699.

```sh
python3 fix/merge.py        # base: 2025/2026/handwriting/lab-topics/academic-v2
python3 fix/cloze_assembly.py
python3 fix/resolution.py   # coverage-after (+ intermediate resolution/ipa; see note 1)
# then steps 2-9 above in order, node check.js after each round
node check.js
```

Serving note: `academic-v2.json` is ~27 MB raw and ~2.8 MB gzipped; serve it with gzip/brotli Content-Encoding and a long-lived immutable cache header keyed by a content hash/version in the URL (e.g. `academic-v2.<hash>.json`), so learners download it once per release, not per session. Do not rely on uncompressed transfer or `no-cache` revalidation of the full overlay.

## Integrating into production (not done here)

1. Owner approval to merge/deploy (separate from this branch).
2. Serve `academic-v2.json` alongside `2025.json`/`2026.json`/
   `handwriting.json`/`lab-topics.js`, or fold the overlay into the LMS
   data layer preserving the canonical record keys above.
3. Keep stance/route/slot IDs stable; the two documented exceptions are
   guided-positive Body 2 slot IDs and the inserted de67
   `b2_synthesis_c` slots (see `FIX_REPORT.md`).
4. Before learner-facing release: there is no pending finding set
   (resolution 1,618 Fixed / 0 Pending; IPA verified, missing stances
   added, UI QA run at 390/1440 px). What remains is the
   alternative-route systemic residual in `remaining-issues.md` §2
   (4,437 `issue` coverage rows outside the 60 reviewed units; 16,320 rows total incl. the 2025 de52 round27 routes) —
   editorially review it or have the Owner explicitly accept it — and
   a final fresh independent semantic sample.
5. Rollback is a plain git revert of the merge commits; no schema
   migration is involved.
