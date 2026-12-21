# Remaining issues — Language Lab academic-v2

Status after merge on `fix/language-lab-academic-v2`: `node check.js` OK,
resolution 1,352 Fixed / 266 Pending / 0 Rejected (P0 20 Fixed / 0 Pending). Nothing pushed/deployed.
Items below are the honest Pending set; do not present the bank as fully
verified until they are cleared or explicitly accepted by the Owner.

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
here. `resolution.csv` was not touched in this branch; its 259 IPA
rows still read Pending until the parent branch regenerates it.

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
- Classifier flags 637 records `needsReview` (e.g. topic sentences opening
  with concession/contrast linkers, `evaluation` title); functions are
  assigned, but an editor should confirm the flagged subset.
- Audio/pronunciation listening check: none (no audio in this repo).

## 6. Release gate

Merge/deploy requires separate Owner approval. Recommended order:
IPA verification → editorial pass over the remaining systemic-only
alternative routes → missing-stance decisions → cloze/assembly
authoring if wanted → UI QA + semantic sample → release.
