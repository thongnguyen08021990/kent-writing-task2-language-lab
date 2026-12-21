# Integration guide — Language Lab academic-v2

Branch `fix/language-lab-academic-v2`, base commit `db5ccee`.
Nothing here is deployed; publish/deploy needs separate Owner approval.

## Files

| File | Role |
|---|---|
| `2025.json`, `2026.json` | Merged base data (115 + 155 prompts, IDs preserved). Primary slots + slot patches applied; systemic pass on all routes. |
| `handwriting.json` | Guided de1 samples, rewritten (positive Body 2 = `b2s1–b2s5` + `conclusion`; negative 15 slots). |
| `lab-topics.js` | Topic pairs, replaced verbatim from `fragments/lab-topics-fixed.js` (270 entries). |
| `academic-v2.json` | Overlay: 270 prompts, each with tab 1 (2 paraphrases + analysis/pitfalls), tab 2 (12 vocab), topic-pair correction or pending note, and per-stance primary `slots`, tab 3 sentence structures, tab 4 argument chain. 2026 de1 also carries `guided-positive`/`guided-negative` stances and `guided` tab 1/tab 2. |
| `language-lab.js` | Four-tab renderer + pure logic (classifier, cue boundary check, linker detection, cloze/assembly grading, overlay normaliser). No render-time invented phrases/patterns/fallback frames. |
| `index.html` | Preview shell: year/topic/stance/route selects, hash state incl. tab+section, guided samples injected as `guided-positive`/`guided-negative` stances of 2026 de1. |
| `check.js` | Validator: structure counts, classifier coverage, systemic asserts (cues/idea/placeholder), overlay validation, logic unit tests. |
| `resolution.csv` | 1,618 findings with status/resolution/location. |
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

Topic-pair display: if a prompt has `topic_pair_correction`, its IPA and
near-synonym condition are shown; if it has `topic_pair_pending`
(IPA `url-recorded`), the UI falls back to the `lab-topics.js` pair
without displaying unverified IPA and warns the related phrase is not a
direct substitute. Full relation/condition data is in tab 2 and
`ipa-sources.csv` either way.

## Re-running the merge

From a clean checkout of the base commit plus `fragments/` + `pilot/`:

```sh
python3 fix/merge.py        # writes 2025/2026/handwriting/lab-topics/academic-v2
python3 fix/cloze_assembly.py  # tab-3 cloze/assembly overlay into academic-v2
python3 fix/resolution.py   # writes resolution/coverage-after/ipa-sources
node check.js
```

`fix/merge.py` is deterministic and idempotent on its own output, but the
canonical input is the base-commit data; do not hand-edit merged JSON and
then re-run expecting edits to survive — edit fragments (or the systemic
rules) and re-merge.

## Integrating into production (not done here)

1. Owner approval to merge/deploy (separate from this branch).
2. Serve `academic-v2.json` alongside `2025.json`/`2026.json`/
   `handwriting.json`/`lab-topics.js`, or fold the overlay into the LMS
   data layer preserving the canonical record keys above.
3. Keep stance/route/slot IDs stable; the two documented exceptions are
   guided-positive Body 2 slot IDs and the inserted de67
   `b2_synthesis_c` slots (see `FIX_REPORT.md`).
4. Before learner-facing release: clear or explicitly accept the Pending
   set in `remaining-issues.md` (IPA dictionary verification,
   alternative-route semantics, missing stances), run UI QA at
   390/1440 px, and take an independent semantic sample of primary routes.
5. Rollback is a plain git revert of the merge commits; no schema
   migration is involved.
