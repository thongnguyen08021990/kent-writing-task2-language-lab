# Remaining issues — Language Lab academic-v2

Status after merge on `fix/language-lab-academic-v2`: `node check.js` OK,
resolution 1,352 Fixed / 266 Pending / 0 Rejected (P0 20 Fixed / 0 Pending). Nothing pushed/deployed.
Items below are the honest Pending set; do not present the bank as fully
verified until they are cleared or explicitly accepted by the Owner.

## 1. IPA dictionary verification — Pending (217 entries, 259 findings)

`ipa-sources.csv` verification status: 20 verified, 1 verified
phrase-entry, 32 composed from verified parts, **217 `url-recorded`** —
Cambridge/Oxford source URLs are recorded per entry and the corrected IPA
strings are already in `lab-topics.js`, but the dictionary pages were not
fetched/checked per entry in this merge. Tab-2 vocabulary IPA likewise
carries a Cambridge URL per item without per-page fetch evidence.
Next step: fetch/check each `url-recorded` entry (unique word types, not
540 strings), flip status in `ipa-sources.csv`, and re-run
`fix/resolution.py` + `node check.js`. Until then the UI hides unverified
topic-pair IPA (`topic_pair_pending` prompts).

## 2. Alternative-route semantics — 62 named findings Fixed; rest systemic-only

The 62 Pending alternative-route findings (60 units / 313 slots) were
editorially reviewed in full and patched by `fix/alt_route_fix.py`:
stale shared s1/s2 synced to the editorial primary route (including the
five P0 “Supporters of this view…” attributions in 2026
de31/de35/de40/de50/de59, now “Supporters of the opposing view…”),
authored linking fixes (de82, de108, de144), title/function corrections
(de29/de35/de108), verbatim complete-phrase cues, function+linker
structures, idea gists. Those units pass vocab/structure/linking in
`coverage-after.csv` (180 rows).

Alternative routes **outside** those 60 units were not editorially
reviewed: they still carry only the systemic pass, and
`coverage-after.csv` still shows 4,431 `issue` rows for them. Argument
logic across body1×body2 combinations, stance compatibility and
example/consequence fit on those routes still need editorial review
before learner-facing release; derived cues/gists/frames there are
mechanical. Do not present the whole bank's alternative routes as
editorially verified on the strength of the 62-finding fix.

## 3. Missing stances — Pending (7 findings + 1 proposal)

Not added, because stance counts/IDs were preserved and adding stances is
a product decision:

- 2025 de33, de35 (no `completely_agree`), de53 (no completely
  agree/disagree), de95, de108 (no `completely_disagree`);
  2026 de95, de102 — findings 291, 296, 361, 641, 642, 1046, 1047.
- 2026 de1: batch I drafted a full `positive` stance (13 slots,
  `new_stance_positive` in `fragments/batch-I.json`) and batch H asked to
  expose it; the base bank still has only `default` (negative) plus the
  guided samples. Adding it changes 2026 stance count 336 → 337 and the
  `check.js` asserts; needs Owner/dev decision.

## 4. Exercises: cloze/assembly overlay generated (2026-12-21)

`fix/cloze_assembly.py` (deterministic, stdlib-only, idempotent) generates
tab-3 exercises from each primary-route example sentence into
`tab3_sentence_structure[].cloze/assembly` in `academic-v2.json`; the
renderer converts them into overlay records. Current `node check.js`
counts over 8,177 overlay records:

- Cloze: 5,205 records (linker 1,109 / verb pattern 914 / collocation head
  2,314 / dependent preposition 868); 1,275 accept a checked variant
  (e.g. argue/contend, for example/for instance, however/nevertheless).
  2,972 records are explicit `cloze: null` + Vietnamese reason (no safe
  structural span without cutting a fixed phrase).
- Assembly: 7,863 records / 8,105 sentence parts, 3–6 semantic/syntactic
  chunks each; 3,472 parts declare a movable linker/subordinate/adverbial
  chunk and accept alternative orders under partial-order precedence.
  314 records are explicit `assembly: null` + reason.
- Answers stay hidden until the first attempt: frame/idea/note text is
  masked for accepted cloze answers, and "Xem đáp án" / "Xem câu minh họa"
  are disabled until a Kiểm tra attempt; feedback is aria-live.
- `check.js` fails if cloze/assembly counts, accepted variants, or
  alternative-order assemblies drop to zero, and validates spans, hint
  non-leakage, null reasons, reconstruction (per sentence for two-sentence
  records), and movable variants.

Generated chunking is rule-based, not hand-edited per record: a stratified
sample was read and the heuristics fixed (noun homographs such as
"opposing view argue", list commas inside fronted segments, modal verb
phrases), but an independent semantic sample of exercises is still part of
the release gate in §5–6. Alternative routes still have no overlay (§2).

## 5. QA not run in this merge

- UI QA at 390/1440 px was run 2026-12-21 (`qa/ui-qa.mjs`, screenshots +
  `qa/ui-qa-report.json`), including tab-3 cloze/assembly interaction:
  answer/example hidden until first attempt, wrong/correct feedback,
  accepted variant, assembly check/reset, no horizontal overflow, clean
  console. Hash restore/long-title stress beyond the de57 shot and real
  user-browser/HTTP serving remain unverified (sandbox Chromium limits in
  `qa/README.md`).
- No independent semantic sample of merged primary routes; batch-level
  validators and `check.js` are structural/systemic, not meaning checks.
- Classifier flags 637 records `needsReview` (e.g. topic sentences opening
  with concession/contrast linkers, `evaluation` title); functions are
  assigned, but an editor should confirm the flagged subset.
- Audio/pronunciation listening check: none (no audio in this repo).

## 6. Release gate

Merge/deploy requires separate Owner approval. Recommended order:
IPA verification → editorial pass over the remaining systemic-only
alternative routes → missing-stance decisions → independent semantic
sample (including generated cloze/assembly) → release.
