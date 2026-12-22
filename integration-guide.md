# Integration guide — Language Lab academic-v2

Branch `fix/language-lab-academic-v2`, base commit `db5ccee`; rounds 7–32 pushed to the PR #1 branch as `cffbdca`.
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

Render-time derivation (`language-lab.js`, guarded by `check.js` JS-derived guards, all 0): tab 3 frame slot types are derived from the pattern + model sentence (because = clause, because of restored, content placeholders not typed as noun phrases, no double prepositions); tab 4 `relationToPrev` is derived from stance structure (intro2 = stance_forecast, discuss b1s1 = concession, b2s1 = weighing); tab 2 `substitutable_in_context` is only claimed with a safe article-correct substitution test from the actual example; ideas duplicating the Vietnamese translation and empty pitfall lines are not rendered; cloze answers stay masked inside assembly pieces/preview until the first attempt. Counts at round 32 (`node check.js` exit 0; integrator refreshes after round 33): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,035, 2026: 13,756 (invalid 0); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,446; cloze 5,255 (variants 1,974, null 3,039); assembly 8,647 sentence parts (movable 3,202, alternative orders 3,137, null 0); tab2 attestation 2,568 in_sentence / 672 expansion; systemic/re-sample/JS-derived/frame-assembly/route-label guards all 0. UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route de108 pairing guidance, no overflow, console clean; see `qa/README.md`).

Counts at round 33 (`node check.js` exit 0, 2026-12-22): 2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / 339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn 645, titles 97; cues 2025: 12,064, 2026: 13,760 (invalid 0); overlay 270 topics / 630 stances / 8,294 records, coverage 50.93%, vocabRecords 4,447; cloze 5,254 (variants 1,974, null 3,040); assembly 8,647 sentence parts (movable 3,233, alternative orders 3,198, null 0; raw movable groups 2,455, main-adjunct 452, alt orders checked 2,318); tab2 attestation 2,568 in_sentence / 672 expansion, head labels Gần nghĩa 3,215 / Tương phản — không thay thế 20; functionMismatch 0, structureCollapse 0, slotSourceMismatch 0; systemic, re-sample, JS-derived, frame/assembly, route-label and round33 guards (as-evidence movable 0, stacked discourse 0, than-clause discourse 0, medial-after-verb accepted 486, chip year/contact 0) all 0. UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at 390/1440 px incl. alt-route de108 pairing guidance, no overflow, console clean; see `qa/README.md`). Round-33 pipeline order: `fix/round33_hand2025.py` -> `fix/round33_hand2026.py` -> `fix/round33_handoverlay.py` -> `fix/round33_sync.py` (mechanical overlay sync only, no content generation) -> `node check.js` -> `node qa/ui-qa.mjs`; re-running the four scripts is idempotent.

## Re-running the merge / canonical pipeline (rounds 7–33)

The canonical pipeline is the ordered fix-round sequence, not `fix/merge.py` alone: base merge (`fix/merge.py`, `fix/cloze_assembly.py`, `fix/resolution.py`) then rounds 7–33 in numeric order — content/vocab rounds 7–22 (`fix/round7_*.py` … `fix/round22_blocking.py`), then the source/overlay/sync triples rounds 23–32 (`fix/round23_source.py`, `fix/round23_overlay.py`, `fix/round23_sync.py`, …, `fix/round31_source2025.py`, `fix/round31_source2026.py`, `fix/round31_overlay.py`, `fix/round31_sync.py`, `fix/round32_source2025.py`, `fix/round32_source2026.py`, `fix/round32_sync.py`, `fix/round32_overlay.py`), then the round-33 hand overlay (`fix/round33_handoverlay.py`, hand-written exact replacements only: tab2 + docs + 3 exact assembly records), with `node check.js` exit 0 as the gate after each round. Each round script is idempotent (set-to-value / detector-merge); re-running a later round after an earlier sync is safe, but do not hand-edit merged JSON and then re-run expecting edits to survive — edit fragments, systemic rules, or the owning round script and re-run in order.

```sh
python3 fix/merge.py        # base: 2025/2026/handwriting/lab-topics/academic-v2
python3 fix/cloze_assembly.py
python3 fix/resolution.py   # resolution/coverage-after/ipa-sources
# then rounds 7..33 in order, node check.js after each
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
