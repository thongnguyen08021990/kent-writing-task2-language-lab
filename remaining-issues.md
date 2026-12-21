# Remaining issues — Language Lab academic-v2

Status after missing-stance fix (Owner confirmed 2026-12-21) on
`tmp-stance`: `node check.js` OK, resolution 1,359 Fixed / 259 Pending /
0 Rejected (P0 20 Fixed / 0 Pending; all Pending are IPA url-recorded).
Nothing pushed/deployed.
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

## 4. Exercises: no cloze/assembly overlay data yet

The rewritten tab logic grades cloze answers from an accepted-answer list
and assembly by partial-order constraints, but no fragment supplied
cloze/assembly data (`clozeCount: 0`, `assemblyCount: 0` in check output).
Tab 3 currently shows function, frame, and example sentence only. Authoring
cloze/assembly items is separate editorial work; do not reintroduce
render-time chunking.

## 5. QA not run in this merge

- No live-browser UI QA at 390/1440 px (tab/section state, hash restore,
  long titles, Vietnamese/IPA wrapping, touch targets) — code + unit
  tests only.
- No independent semantic sample of merged primary routes; batch-level
  validators and `check.js` are structural/systemic, not meaning checks.
- Classifier flags 641 records `needsReview` (e.g. topic sentences opening
  with concession/contrast linkers, `evaluation` title); functions are
  assigned, but an editor should confirm the flagged subset.
- Audio/pronunciation listening check: none (no audio in this repo).

## 6. Release gate

Merge/deploy requires separate Owner approval. Recommended order:
IPA verification → editorial pass over the remaining systemic-only
alternative routes → cloze/assembly
authoring if wanted → UI QA + semantic sample → release.
