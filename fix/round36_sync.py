#!/usr/bin/env python3
"""Round-36 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round36_hand2025 -> round36_hand2026 ->
round36_handoverlay -> round36_sync -> (node check.js ->
node qa/ui-qa.mjs).  Base a546f47 (round 35 pushed), Owner
confirmed hand-edit order: rules scan candidates only, final
content hand-written per record in the three hand scripts plus
the literal mirrors in phase M below.  This sync is MECHANICAL
ONLY apart from those mirrors: it generates no learner content.
It copies source hand edits into the overlay, re-anchors or
honestly nulls cloze spans the EN edits removed, re-chunks
assemblies whose EN changed with the round-24 constrained
chunker (join byte-exact), and verifies.

Fixer inputs integrated here: hand2025 (307 changes / 190
records), hand2026+handwriting (280 field changes),
handoverlay (tab2 44 edits + 6 topic-pair IPA, tab1 11 + 1
analysis, stance label/position 11 incl. de8 integrated
neither, formula merges 4, cloze hint edits 17, assembly
94 full rechunk records + 60 chunk-role relabels + 132
even/especially/particularly head moves), JS (named 40/40,
snapshot check 0 pre-sync).

Phases:
M. Hand-written mirrors (literal set-to-value, no generation;
   4 fields on the from-base run, 0 on rerun): the four
   handoverlay formula merges mirrored into source structure
   (2025 de18 guidance/socialisation/supervision fixed,
   2026 de107 people far greater, de103 depend on one
   another, de75 self-study) so the shared sync does not
   revert the merged-slot formulas.  (The 2025 de88
   conclusion structure guard -- slot masks education, not
   the -ing noun teaching -- lives in the hand2025 spec
   itself; the phase-M entry below is a set-to-value guard.)
A. Verified divergence recount after the mirror: profiles/
   branches, slot-source mismatches by field before sync,
   cue total over source + handwriting.
B. Shared sync (round23_sync, as round24-35 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly (span removed by the hand rewrite, no replacement
   exercise generated), tab4 chains rebuilt from slot VI,
   stance position verbatim quotes updated, Tab2 usage_kind
   attestation recomputed word-boundary against synced ENs
   (2026 de76 international language and de29 deliberate
   transmission: expansion -> in_sentence, both now in slot
   ENs; de76 global language stays expansion; net
   2539/701 -> 2541/699).  Overlay-owned Tab1/Tab2/
   stance hand edits, cloze hint edits, the four merged
   formulas and hand assembly rechunks on EN-unchanged
   records are preserved (verified in phase D).
B2. The overlay-owned 2026 de51 prompt title (round31_overlay
   TITLE_EDITS) is restored after the shared sync reverts it
   to the source title, so the output is stable across reruns.
C. Assembly exact for EN-changed overlay slots: any tab3
   assembly whose per-sentence join no longer equals the
   synced example_en is re-chunked with the round-24
   constrained chunker, movable texts preserved where they
   survive, join byte-exact; sentences the generic chunker
   severs carry exact hand re-chunk specs below.  Cloze spans
   exact at their offsets but inside a word are re-anchored
   at a word boundary or nulled honestly.  A corpus scan
   then asserts every assembly join matches its example_en
   exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt
   question diffs (prompt title diffs == 1: overlay-owned
   de51), slot-source mismatches, tab3 sync mismatches, tab4
   chains vs rebuilt chains, cloze spans not exact at their
   offsets, cloze answer multi-occurrence in example_en,
   attestation mismatches, assembly join mismatches,
   handoverlay tab1/tab2/stance/formula/cloze/assembly hand
   edits not preserved byte-exact (assembly/cloze specs on
   records whose EN the source hand edits changed are
   sync-owned and counted separately, not asserted against
   the spec).

Idempotent per script: every write is set-to-value; a second
run of this script alone reports zero mirror changes, zero
divergence in A, zero net change in B/B2 and zero re-chunks
in C, and each hand script alone re-run on the synced tree
is likewise zero-hash-change (handoverlay specs carry the
final checked values; no flip-flop with this sync).
"""
import collections
import json
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent
sys.path.insert(0, str(FIX))

import round24_overlay as _r24  # regen_part/movable machinery; no writes
import round23_overlay as _r23  # split_sentences


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


MIRROR_FIELDS_PIN = 4

# ---------------------------------------------------------- phase M
# Hand-written mirrors, keyed by exact EN.  The structures
# below were written per record (handoverlay FORMULA_EDITS);
# nothing is generated.  Mirroring them in source structure
# keeps phase B from reverting the merged-slot formulas.
SRC_EDITS = [(2025, 'de18', 'While I acknowledge that online resources and home study can replace some classroom functions for motivated learners, I largely disagree that schools are no longer necessary, because most children still need the guidance, socialisation and supervision schools provide.', {'structure': 'While I acknowledge that [nội dung] resources and [nội dung] study can replace some [nội dung] functions for motivated learners, I largely disagree that schools are no longer necessary, because most children still need the guidance, socialisation and supervision schools provide.'}), (2026, 'de107', 'Although living without face-to-face contact can make relationships harder to build, I consider this development mainly positive because online shopping, work and communication give people far greater access and independence, especially when distance, disability or rigid schedules make in-person arrangements difficult.', {'structure': 'Although living without [nội dung] can make relationships harder to build, I consider this development mainly positive because [nội dung] shopping, work and [nội dung] give people far greater [nội dung] and [nội dung], especially when [nội dung], [nội dung] or [nội dung] schedules make [nội dung] arrangements difficult.'}), (2026, 'de103', 'I consider environmental protection the main benefit of international cooperation because many sources of harm cannot be controlled by the affected country alone. Common rules also help business, but shared standards and monitoring are especially valuable when countries depend on one another to make environmental progress.', {'structure': 'I consider environmental [nội dung] the main benefit of international [nội dung] because many sources of harm cannot be controlled by the affected [nội dung]. Common rules also help [nội dung], but shared standards and monitoring are especially valuable when countries depend on one another to make environmental progress.'}), (2026, 'de75', 'Overall, self-study suits straightforward low-risk skills, whereas complex or safety-critical skills justify expert feedback and structured instruction.', {'structure': 'Overall, self-study suits straightforward [nội dung] skills, whereas [nội dung] or safety-critical skills justify [nội dung] and structured [nội dung].'})]

SRC_EDITS += [
 (2025, "de88",
  "Overall, I largely disagree that face-to-face classroom "
  "teaching will disappear by 2050, because it retains a "
  "role in supervised practice, social learning and "
  "personal support, although technology will continue to "
  "change education.",
  {"structure": "Overall, I largely disagree that "
                "face-to-face classroom teaching will "
                "disappear by 2050, because it retains a "
                "role in supervised practice, social "
                "learning and personal support, although "
                "technology will continue to change "
                "[nội dung]."}),
]

def _records(data, pid):
    out = []

    def walk(o, p):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}")
    walk(data[pid], pid)
    return out


m_counts = collections.Counter()
_src = {2025: load("2025.json"), 2026: load("2026.json")}
_dirty = set()
for _year, _de, _en, _fields in SRC_EDITS:
    _matched = 0
    for _path, _r in _records(_src[_year], _de):
        if _r["en"] == _en:
            _matched += 1
            for _f, _v in _fields.items():
                if _r.get(_f) != _v:
                    _r[_f] = _v
                    m_counts["mirror_source_fields_changed"] += 1
                    _dirty.add(_year)
    if not _matched and "en" in _fields:
        # Synced-tree rerun: the hand EN rewrite is already in
        # place; count it matched, change nothing.
        _matched = sum(1 for _path, _r in _records(_src[_year], _de)
                       if _r["en"] == _fields["en"])
    assert _matched >= 1, (_year, _de, _en)
    m_counts["mirror_source_records_matched"] += _matched
for _year in sorted(_dirty):
    save(f"{_year}.json", _src[_year], indent=2)
# From-base run changes exactly MIRROR_FIELDS_PIN fields and
# a synced-tree rerun changes 0; a resumable intermediate
# (some mirrors already applied) changes fewer.
assert m_counts["mirror_source_fields_changed"] \
    <= MIRROR_FIELDS_PIN, dict(m_counts)
print("round36_sync phase M:",
      json.dumps(dict(sorted(m_counts.items())),
                 ensure_ascii=False))

# Frozen recount pins (first sync run from the a546f47 base +
# hand scripts; rerun on the synced tree is the 0 entry).
SLOT_MISMATCH_OK = (0, 1, 187)  # 1 = resumable intermediate
FIELD_MISMATCH_OK = {"en": 33, "idea": 35,
                     "structure": 37, "vi": 35, "words": 180}
CUES_OK = (12101, 13839, 25940)
ATTESTATION_OK = (2541, 699)
EXACT_MATCHED_OK = 15
ASSEMBLY_RECORDS_OK = 8294

# ---------------------------------------------------------- phase A
counts = collections.Counter()
source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}


def source_record(year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return source["handwriting.json"][side][slot["slot"]]
    sv = source[f"{year}.json"][de]["stances"][stance_id]
    if slot["section"] in ("intro", "conclusion"):
        return sv[slot["section"]][slot["slot"]]
    return sv[slot["section"]][slot["route"]][slot["slot"]]


for year in (2025, 2026):
    bank = source[f"{year}.json"]
    profiles = branches = 0
    for topic in bank.values():
        for stance in topic["stances"].values():
            profiles += 1
            for section in ("body1", "body2"):
                branches += len(stance[section])
    counts[f"profiles_{year}"] = profiles
    counts[f"branches_{year}"] = branches
    counts[f"prompt_title_diffs_before_sync_{year}"] = sum(
        1 for de, topic in bank.items()
        if prompts[(year, de)]["title"] != topic["title"])
assert counts["profiles_2025"] == 289, dict(counts)
assert counts["branches_2025"] == 1442, dict(counts)
assert counts["profiles_2026"] == 339, dict(counts)
assert counts["branches_2026"] == 1380, dict(counts)
# 2026 de51 is the overlay-owned title (1, or 0 only in the
# resumable intermediate where a previous sync run stopped
# after the shared sync reverted it; B2 restores it).
assert counts["prompt_title_diffs_before_sync_2025"] == 0, \
    dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] in (0, 1), \
    dict(counts)

slot_mismatch_before = 0
field_mismatch_before = collections.Counter()
en_changed_records = []
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for slot in stance["slots"]:
            rec = source_record(p["year"], p["id"], stance_id, slot)
            diffs = [f for f in
                     ("en", "vi", "idea", "structure", "title", "mark")
                     if slot.get(f) != rec.get(f)]
            if slot.get("words") != list(rec["words"]):
                diffs.append("words")
            if diffs:
                slot_mismatch_before += 1
                field_mismatch_before.update(diffs)
                if "en" in diffs:
                    en_changed_records.append(
                        (p["year"], p["id"], stance_id, slot["slot"]))
counts["slot_source_mismatch_before_sync"] = slot_mismatch_before
for field, n in sorted(field_mismatch_before.items()):
    counts[f"slot_{field}_mismatch_before_sync"] = n
counts["en_changed_records"] = len(en_changed_records)
assert slot_mismatch_before in SLOT_MISMATCH_OK, dict(counts)
if slot_mismatch_before == 187:
    assert field_mismatch_before == FIELD_MISMATCH_OK, \
        dict(field_mismatch_before)

# Cue total over canonical records (source routes + handwriting),
# matching check.js cueStats (handwriting counted under 2026).
cue_total = 0
for year in (2025, 2026):
    year_cues = 0
    for topic in source[f"{year}.json"].values():
        for sv in topic["stances"].values():
            for sec in ("intro", "conclusion"):
                for rec in sv[sec].values():
                    year_cues += len(rec["words"])
            for sec in ("body1", "body2"):
                for slots in sv[sec].values():
                    for rec in slots.values():
                        year_cues += len(rec["words"])
    if year == 2026:
        for side in source["handwriting.json"].values():
            for rec in side.values():
                year_cues += len(rec["words"])
    counts[f"cues_{year}"] = year_cues
    cue_total += year_cues
counts["cues_total"] = cue_total
assert (counts["cues_2025"], counts["cues_2026"],
        cue_total) == CUES_OK, dict(counts)

counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_stances_total"] = sum(
    len(p["stances"]) for p in acad["prompts"])
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)
print("round36_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))
print(f"  en-changed records: {en_changed_records}")

# ---------------------------------------------------------- phase B
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# --------------------------------------------------------- phase B2
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
b2 = collections.Counter()
# Overlay-owned title the shared sync reverts to source.
if prompts[(2026, "de51")]["title"] != \
        "Full-Time Education Until 18":
    prompts[(2026, "de51")]["title"] = \
        "Full-Time Education Until 18"
    b2["overlay_title_restored_de51"] += 1
# Overlay hand edits must survive the sync untouched (spot
# pins: tab2 interaction IPA / mainstream near-synonym, de18
# merged-slot formula, de8 integrated neither label/position,
# de76 renamed terms).
tab2 = {(p["year"], p["id"]): p["tab2_vocabulary"]
        for p in acad["prompts"]}
assert any(v["term"] == "social interaction"
           and v["ipa_br"] == "/ˈsəʊʃəl ˌɪntəˈrækʃən/"
           for v in tab2[(2025, "de87")])
assert any(v["term"] == "mainstream"
           and v["near_synonym"] == "mainstream opinion"
           for v in tab2[(2025, "de73")])
_de18 = next(t for t in prompts[(2025, "de18")]["stances"]
             ["largely_disagree"]["tab3_sentence_structure"]
             if t["slot"] == "intro2")
assert "the guidance, socialisation and supervision" \
    in _de18["formula"]
_de8 = prompts[(2026, "de8")]["stances"]["integrated"]
assert "không bên nào hơn nói chung" in _de8["label"]
assert _de8["position"].startswith("Không yếu tố nào thắng")
assert {v["term"] for v in tab2[(2026, "de76")]} >= \
    {"global language", "international language"}
b2["overlay_hand_pins_ok"] = 6

# Integrator overlay hand literals: none needed at round 36
# beyond the phase-M mirrors (any future literal that
# supersedes a handoverlay spec must update that spec to the
# final value in the same commit, so per-script reruns stay
# zero-hash-change; see round35 flip-flop fix).
CLOZE_EXPANSIONS = {}
CLOZE_HINT_EDITS = {}
TAB2_LITERALS = []
for (year, pid, stance_id, slot), (term, hint) in \
        CLOZE_EXPANSIONS.items():
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    hits = [m.start() for m in re.finditer(
        r"(?<![A-Za-z'’-])" + re.escape(term)
        + r"(?![A-Za-z'’-])", rec["example_en"], re.I)]
    assert len(hits) == 1, (year, pid, slot, term, hits)
    new_cloze = {
        "span": {"start": hits[0], "end": hits[0] + len(term),
                 "text": rec["example_en"][hits[0]:
                                           hits[0] + len(term)]},
        "target": "collocation_head", "answers": [term],
        "hintVi": hint}
    if rec.get("cloze") != new_cloze:
        rec["cloze"] = new_cloze
        b2["cloze_expanded_to_term"] += 1
for (year, pid, stance_id, slot), hint in \
        CLOZE_HINT_EDITS.items():
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    assert rec.get("cloze"), (year, pid, slot)
    if rec["cloze"]["hintVi"] != hint:
        rec["cloze"]["hintVi"] = hint
        b2["cloze_hint_rewritten"] += 1
for year, pid, term, fields in TAB2_LITERALS:
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] == term]
    assert len(vs) == 1, (year, pid, term)
    for field, value in fields.items():
        if vs[0].get(field) != value:
            vs[0][field] = value
            b2["tab2_literal_fields"] += 1
save("academic-v2.json", acad, indent=1)
print("round36_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    # Generic chunker severing, hand re-chunked (join exact):
    # coordinated VPs/NPs split at and (de12/de50/de77/de29),
    # linker or fronted clause swallowed into subject_np
    # (de48/de29), because/although/colon clause swallowed
    # into complement or that_clause (de36/de50/de78/de113),
    # concession swallowing main clause (de82), even stranded
    # at complement end + so-clause swallowed (de84),
    # whatever-clause in complement (de140), purpose-so
    # mislabelled main_clause (de84 2025).
    "Overall, I largely agree that advertising's main purpose "
    "is to stimulate demand, often for products people do not "
    "genuinely need, even though it also informs consumers, "
    "supports competition and helps fund free media.":
    [[("Overall,", "linker"),
      ("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that advertising's main purpose is to stimulate "
       "demand, often for products people do not genuinely "
       "need,", "that_clause"),
      ("even though it also informs consumers, supports "
       "competition and helps fund free media.",
       "concession_clause")]],
    "On balance, online news is largely a positive "
    "development, because faster, broader access to "
    "information outweighs the risks created by "
    "misinformation.":
    [[("On balance,", "linker"),
      ("online news", "subject_np"),
      ("is", "verb_phrase"),
      ("largely a positive development,", "complement"),
      ("because faster, broader access to information "
       "outweighs the risks created by misinformation.",
       "subordinate_clause")]],
    "On balance, governments should ensure that citizens "
    "have access to healthy food and lifestyles, because "
    "individuals cannot take responsibility for daily "
    "choices when healthy food is unaffordable or their "
    "environment is unsafe; once that access is secured, "
    "everyday diet and activity remain each person's own "
    "responsibility.":
    [[("On balance,", "linker"),
      ("governments", "subject_np"),
      ("should ensure", "verb_phrase"),
      ("that citizens have access to healthy food and "
       "lifestyles,", "that_clause"),
      ("because individuals cannot take responsibility for "
       "daily choices when healthy food is unaffordable or "
       "their environment is unsafe;", "subordinate_clause"),
      ("once that access is secured, everyday diet and "
       "activity remain each person's own responsibility.",
       "main_clause")]],
    "While some value printed books for their physical "
    "reading experience and device-free access, I believe "
    "printed books are not necessary in the digital era, "
    "because all writing can be stored, searched and "
    "distributed electronically.":
    [[("While some value printed books for their physical "
       "reading experience and device-free access,",
       "concession_clause"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("printed books are not necessary in the digital era,",
       "complement"),
      ("because all writing can be stored, searched and "
       "distributed electronically.", "subordinate_clause")]],
    "On balance, printed books are not necessary in the "
    "digital era: electronic storage, search and "
    "distribution do everything print once did, faster and "
    "more cheaply, so keeping printed copies is now a "
    "preference rather than a need.":
    [[("On balance,", "linker"),
      ("printed books", "subject_np"),
      ("are", "verb_phrase"),
      ("not necessary in the digital era:", "complement"),
      ("electronic storage, search and distribution do "
       "everything print once did, faster and more cheaply,",
       "main_clause"),
      ("so keeping printed copies is now a preference rather "
       "than a need.", "main_clause")]],
    "Overall, I largely disagree that only government "
    "action can solve housing shortages: government action "
    "is essential, but private developers and community "
    "providers are also necessary contributors.":
    [[("Overall,", "linker"),
      ("I", "subject_np"),
      ("largely disagree", "verb_phrase"),
      ("that only government action can solve housing "
       "shortages:", "that_clause"),
      ("government action is essential,", "main_clause"),
      ("but private developers and community providers are "
       "also necessary contributors.", "main_clause")]],
    "Overall, I largely disagree that people are generally "
    "losing the ability to communicate face to face, "
    "because work, education and personal relationships "
    "still provide regular in-person practice, even though "
    "excessive device use can reduce those opportunities.":
    [[("Overall,", "linker"),
      ("I", "subject_np"),
      ("largely disagree", "verb_phrase"),
      ("that people are generally losing the ability to "
       "communicate face to face,", "that_clause"),
      ("because work, education and personal relationships "
       "still provide regular in-person practice,",
       "subordinate_clause"),
      ("even though excessive device use can reduce those "
       "opportunities.", "concession_clause")]],
    "Although families model everyday waste habits, I "
    "believe children should be taught recycling and waste "
    "avoidance at school, because only schools can give "
    "organised lessons to children from a wide range of "
    "backgrounds on equal terms.":
    [[("Although families model everyday waste habits,",
       "concession_clause"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("children should be taught recycling and waste "
       "avoidance at school,", "complement"),
      ("because only schools can give organised lessons to "
       "children from a wide range of backgrounds on equal "
       "terms.", "subordinate_clause")]],
    "Overall, I largely agree that schools should teach "
    "financial literacy so every student can develop "
    "practical money skills, although curriculum time is "
    "limited and families also shape money habits.":
    [[("Overall,", "linker"),
      ("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that schools should teach financial literacy",
       "that_clause"),
      ("so every student can develop practical money "
       "skills,", "subordinate_clause"),
      ("although curriculum time is limited and families "
       "also shape money habits.", "concession_clause")]],
    "In conclusion, I largely agree that spending public "
    "money on promoting a healthy lifestyle to prevent "
    "illness is more important than spending it on treating "
    "people who are already ill, although people who are "
    "already ill must still receive proper care.":
    [[("In conclusion,", "linker"),
      ("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that spending public money on promoting a healthy "
       "lifestyle to prevent illness is more important than "
       "spending it on treating people who are already ill,",
       "that_clause"),
      ("although people who are already ill must still "
       "receive proper care.", "concession_clause")]],
    "Listening should continue, and a deliberate "
    "transmission should be allowed only after broad "
    "international agreement and a rigorous risk "
    "assessment, because a verified reply could produce "
    "major scientific benefits.":
    [[("Listening", "subject_np"),
      ("should continue,", "verb_phrase"),
      ("and a deliberate transmission should be allowed only "
       "after broad international agreement and a rigorous "
       "risk assessment,", "main_clause"),
      ("because a verified reply could produce major "
       "scientific benefits.", "subordinate_clause")]],
    "Until that agreement and assessment exist, actively "
    "announcing Earth's presence would create an unknown "
    "security risk because the intentions and capabilities "
    "of extraterrestrial life cannot be assessed.":
    [[("Until that agreement and assessment exist,",
       "subordinate_clause"),
      ("actively announcing Earth's presence", "subject_np"),
      ("would create", "verb_phrase"),
      ("an unknown security risk", "complement"),
      ("because the intentions and capabilities of "
       "extraterrestrial life cannot be assessed.",
       "subordinate_clause")]],
    "Teachers may therefore see more impatience even when "
    "the programme itself contained nothing aggressive; "
    "duration can thus worsen behaviour without supplying "
    "any specific conduct to copy, so neither content nor "
    "duration matters more in general.":
    [[("Teachers", "subject_np"),
      ("may therefore see", "verb_phrase"),
      ("more impatience", "complement"),
      ("even when the programme itself contained nothing "
       "aggressive;", "concession_clause"),
      ("duration can thus worsen behaviour without "
       "supplying any specific conduct to copy,",
       "main_clause"),
      ("so neither content nor duration matters more in "
       "general.", "main_clause")]],
    "The common part of education should build civic and "
    "practical foundations that every learner needs, "
    "whatever ambition they later pursue.":
    [[("The common part of education", "subject_np"),
      ("should build", "verb_phrase"),
      ("civic and practical foundations that every learner "
       "needs,", "complement"),
      ("whatever ambition they later pursue.",
       "subordinate_clause")]],
    "Choice within that room can increase motivation and "
    "let people develop specialised talents that central "
    "planners could not predict, without removing the "
    "shared core.":
    [[("Choice within that room", "subject_np"),
      ("can", "verb_phrase"),
      ("increase motivation and let people develop "
       "specialised talents that central planners could not "
       "predict,", "complement"),
      ("without removing the shared core.", "adverbial")]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of
    the old part are preserved when the movable chunk survives
    at an end (round29-33_sync rebuild_part logic)."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    old_by_id = {c["id"]: c for c in old_part.get("chunks", [])}
    movable, movable_ids = [], set()
    for group in old_part.get("movable", []):
        old_texts = [old_by_id[i]["text"]
                     for i in group.get("ids", [])
                     if i in old_by_id]
        if len(old_texts) != 1:
            continue
        if old_texts[0] not in [t for t, _ in chunks]:
            continue
        idx = [t for t, _ in chunks].index(old_texts[0])
        if idx not in (0, len(chunks) - 1):
            continue
        new_id = ids[idx]
        movable_ids.add(new_id)
        variants = {new_id: var
                    for var in group.get("variants", {}).values()}
        movable.append({"ids": [new_id], "variants": variants})
    fixed = [x for x in ids if x not in movable_ids]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    by_text = collections.defaultdict(list)
    for i, (text, _role) in enumerate(chunks):
        by_text[text.lower().rstrip(".,")].append(ids[i])
    equivalent = [g for g in by_text.values() if len(g) > 1]
    return {
        "chunks": [{"id": ids[i], "role": role, "text": text}
                   for i, (text, role) in enumerate(chunks)],
        "precedence": precedence,
        "movable": movable,
        "equivalent": equivalent,
    }


acad = load("academic-v2.json")
d_counts = collections.Counter()
rechunked = []
exact_matched = set()
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for t in stance["tab3_sentence_structure"]:
            # Cloze span exact at its offsets but inside a word:
            # re-anchor at a word boundary or null honestly
            # (round30_sync phase C logic).
            if t.get("cloze"):
                span = t["cloze"].get("span") or {}
                text = span.get("text", "")
                en0 = t["example_en"]
                if text and en0[span.get("start", 0):
                                span.get("end", 0)] == text:
                    before = en0[span["start"] - 1] \
                        if span.get("start", 0) > 0 else ""
                    after = en0[span["end"]] \
                        if span.get("end", 0) < len(en0) else ""
                    if (before.isalpha() and text[:1].isalpha()) \
                            or (after.isalpha()
                                and text[-1:].isalpha()):
                        m = re.search(
                            r"(?<![A-Za-z’'])" + re.escape(text)
                            + r"(?![A-Za-z’'])", en0)
                        if m:
                            span["start"], span["end"] = \
                                m.start(), m.end()
                            d_counts["cloze_span_boundary_"
                                     "reanchored"] += 1
                        else:
                            t["cloze"] = None
                            t["clozeReasonVi"] = (
                                "Câu đã được biên tập lại nên "
                                "không còn yếu tố cấu trúc an "
                                "toàn để che mà không cắt "
                                "giữa cụm cố định.")
                            d_counts["cloze_nulled_span_in_word"] \
                                += 1
            en = t["example_en"]
            sents = _r23.split_sentences(en)
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            d_counts["assembly_records_scanned"] += 1
            d_counts["assembly_parts_scanned"] += len(parts)
            if en in EXACT_RECHUNK:
                exact_matched.add(en)
                spec = EXACT_RECHUNK[en]
                if len(parts) > len(spec) == 1:
                    # EN rewrite merged sentences: one spec part;
                    # movable groups from every old part are
                    # carried over (ids namespaced per part) so
                    # rebuild_part can preserve surviving ones.
                    merged = {"chunks": [], "movable": []}
                    for pi, part in enumerate(parts):
                        for c in part["chunks"]:
                            merged["chunks"].append(
                                {**c, "id": f"p{pi}{c['id']}"})
                        for g in part.get("movable", []):
                            merged["movable"].append({
                                "ids": [f"p{pi}{i}"
                                        for i in g["ids"]],
                                "variants": {
                                    f"p{pi}{k}": v for k, v in
                                    g.get("variants", {}).items()}})
                    old_parts = [merged]
                else:
                    old_parts = list(parts) + [{}] * (
                        len(spec) - len(parts))
                assert len(old_parts) == len(spec), \
                    (p["year"], p["id"], stance_id, t["slot"])
                new_parts = [rebuild_part(old, chunks)
                             for old, chunks
                             in zip(old_parts, spec)]
                assert " ".join(c["text"] for part in new_parts
                                for c in part["chunks"]) == en
                assert all(3 <= len(part["chunks"]) <= 6
                           for part in new_parts)
                d_counts["exact_rechunk_records_matched"] += 1
                if new_parts != parts:
                    d_counts["exact_rechunk_records_changed"] += 1
                    t["assembly"] = new_parts if isinstance(
                        a, list) else new_parts[0]
                    rechunked.append(
                        (p["year"], p["id"], stance_id, t["slot"]))
                continue
            join_ok = len(parts) == len(sents) and all(
                " ".join(c["text"] for c in part["chunks"]) == sent
                for part, sent in zip(parts, sents))
            if join_ok:
                continue
            d_counts["assembly_en_changed_records"] += 1
            mov = [x for part in parts
                   if not _r24.embedded_movable(part)
                   for x in _r24.movable_texts_of(part)]
            new_parts = []
            for sent in sents:
                part = _r24.regen_part(sent, mov)
                assert part is not None, (
                    p["year"], p["id"], stance_id, t["slot"], sent)
                assert " ".join(c["text"] for c in part["chunks"]) \
                    == sent, (p["year"], p["id"], stance_id,
                              t["slot"], sent)
                assert 3 <= len(part["chunks"]) <= 6
                d_counts["assembly_parts_rechunked"] += 1
                if _r24.score(part, sent) > 0:
                    d_counts["assembly_rechunked_residual_parts"] \
                        += 1
                new_parts.append(part)
            for part in new_parts:
                d_counts["movable_embedded_stripped"] += \
                    _r24.strip_embedded_movable(part)
                d_counts["assembly_movable_groups_rechunked"] += \
                    len(part.get("movable") or [])
            t["assembly"] = new_parts if len(new_parts) > 1 \
                else new_parts[0]
            d_counts["assembly_records_rechunked"] += 1
            rechunked.append(
                (p["year"], p["id"], stance_id, t["slot"]))

assembly_records = assembly_parts = 0
cloze_total = cloze_null = movable_groups = 0
multi_records = multi_parts = 0
for p in acad["prompts"]:
    for stance in p["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            if t.get("cloze"):
                cloze_total += 1
            else:
                cloze_null += 1
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            if parts:
                assembly_records += 1
                assembly_parts += len(parts)
            if len(parts) > 1:
                multi_records += 1
                multi_parts += len(parts)
            movable_groups += sum(
                len(part.get("movable") or []) for part in parts)
            joined = " ".join(c["text"] for part in parts
                              for c in part["chunks"])
            if joined != t["example_en"]:
                d_counts["assembly_join_mismatch"] += 1
            for part in parts:
                for c in part["chunks"][:-1]:
                    toks = re.findall(r"[A-Za-z][A-Za-z'-]*",
                                      c["text"])
                    if toks and toks[-1].lower() in (
                            "who", "which", "whose", "whom",
                            "where", "such", "a", "an", "the",
                            "and", "or"):
                        d_counts["assembly_bad_end_after_sync"] += 1
assert d_counts["assembly_join_mismatch"] == 0, dict(d_counts)
assert exact_matched == set(EXACT_RECHUNK), \
    set(EXACT_RECHUNK) - exact_matched
assert d_counts["exact_rechunk_records_matched"] \
    == EXACT_MATCHED_OK, dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
d_counts["multi_records_total"] = multi_records
d_counts["multi_parts_total"] = multi_parts
d_counts["cloze_total"] = cloze_total
d_counts["cloze_null"] = cloze_null
d_counts["movable_groups_total"] = movable_groups
assert assembly_records == ASSEMBLY_RECORDS_OK, \
    dict(d_counts)
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts),
                   ("cloze", cloze_total)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("exact_rechunk_records_changed") \
        or d_counts.get("cloze_span_boundary_reanchored") \
        or d_counts.get("cloze_nulled_span_in_word") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated") \
        or d_counts.get("counts_cloze_updated"):
    save("academic-v2.json", acad, indent=1)
print("round36_sync phase C:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
print(f"  rechunked records: {len(rechunked)} {rechunked}")

# ---------------------------------------------------------- phase D
source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
e = collections.Counter()


def word_boundary_contains(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) \
        is not None


for year in (2025, 2026):
    for de, topic in source[f"{year}.json"].items():
        if prompts[(year, de)]["title"] != topic["title"]:
            e["prompt_title_diffs"] += 1
        if prompts[(year, de)]["question"] != topic["question"]:
            e["prompt_question_diffs"] += 1
# Only the overlay-owned de51 title may differ from source.
assert e.pop("prompt_title_diffs", 0) == 1, dict(e)
assert prompts[(2026, "de51")]["title"] == \
    "Full-Time Education Until 18"

att_in = att_exp = 0
for p in acad["prompts"]:
    slot_texts = [s["en"] for st in p["stances"].values()
                  for s in st["slots"]]
    for v in p["tab2_vocabulary"]:
        want = "in_sentence" if any(
            word_boundary_contains(v["term"], t) for t in slot_texts) \
            else "expansion"
        if v["usage_kind"] != want:
            e["attestation_mismatch"] += 1
        if want == "in_sentence":
            att_in += 1
        else:
            att_exp += 1
    for stance_id, stance in p["stances"].items():
        tab3 = {t["slot"]: t
                for t in stance["tab3_sentence_structure"]}
        for slot in stance["slots"]:
            rec = source_record(p["year"], p["id"], stance_id, slot)
            if any(slot.get(f) != rec.get(f) for f in
                   ("en", "vi", "idea", "structure", "title", "mark")) \
                    or slot.get("words") != list(rec["words"]):
                e["slot_source_mismatch"] += 1
            entry = tab3[slot["slot"]]
            if entry["example_en"] != slot["en"] \
                    or entry["formula"] != slot["structure"] \
                    or entry["function"] != slot["title"]:
                e["tab3_sync_mismatch"] += 1
            cloze = entry.get("cloze")
            if cloze:
                span = cloze.get("span") or {}
                if slot["en"][span.get("start", 0):
                              span.get("end", 0)] != span.get("text"):
                    e["cloze_span_not_exact"] += 1
            a = entry["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            joined = " ".join(c["text"] for part in parts
                              for c in part["chunks"])
            if joined != entry["example_en"]:
                e["assembly_join_mismatch"] += 1
        by_section = collections.defaultdict(list)
        for s in stance["slots"]:
            by_section[s["section"]].append(s)
        chains = []
        if by_section.get("intro"):
            chains.append("Mở bài: " + " → ".join(
                s["vi"].rstrip(".") for s in by_section["intro"]) + ".")
        for i, section in enumerate(("body1", "body2"), 1):
            if by_section.get(section):
                chains.append(f"Thân bài {i}: " + " → ".join(
                    s["vi"].rstrip(".")
                    for s in by_section[section]) + ".")
        if by_section.get("conclusion"):
            chains.append("Kết bài: " + " → ".join(
                s["vi"].rstrip(".")
                for s in by_section["conclusion"]) + ".")
        if stance["tab4_argument_chain"] != chains:
            e["tab4_chain_mismatch"] += 1

# Handoverlay hand edits preserved byte-exact: tab1/tab2 field
# values, formula, cloze variants/retargets and assembly
# rechunk parts.  Specs on records whose EN the source hand
# edits changed are sync-owned (phase B/C re-anchored, nulled
# or re-chunked them); those are counted, not asserted.
import round36_handoverlay as _hov  # data tables only; no writes
for year, pid, idx, fields in _hov.TAB1_EDITS:
    para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
    for field, value in fields.items():
        if para.get(field) != value:
            e["handoverlay_tab1_not_preserved"] += 1
for year, pid, idx, text in _hov.TAB1_ANALYSIS_EDITS:
    if prompts[(year, pid)]["tab1_paraphrase"]["analysis"][idx - 1] != text:
        e["handoverlay_tab1_not_preserved"] += 1
for year, pid, term, fields in _hov.TAB2_EDITS:
    names = {term, fields.get("term", term)}
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] in names]
    if len(vs) != 1:
        e["handoverlay_tab2_not_preserved"] += 1
        continue
    for field, value in fields.items():
        if vs[0].get(field) != value:
            e["handoverlay_tab2_not_preserved"] += 1
for year, pid, field, value in _hov.TPC_IPA_EDITS:
    if prompts[(year, pid)]["topic_pair_correction"].get(field) != value:
        e["handoverlay_tpc_not_preserved"] += 1
for year, pid, stance_id, fields in _hov.STANCE_EDITS:
    stance = prompts[(year, pid)]["stances"][stance_id]
    for field, value in fields.items():
        if stance.get(field) != value:
            e["handoverlay_stance_not_preserved"] += 1


def _tab3(year, pid, stance_id, slot):
    return next(t for t in prompts[(year, pid)]["stances"]
                [stance_id]["tab3_sentence_structure"]
                if t["slot"] == slot)


for year, pid, stance_id, slot, formula in _hov.FORMULA_EDITS:
    if _tab3(year, pid, stance_id, slot)["formula"] != formula:
        e["handoverlay_formula_not_preserved"] += 1
for year, pid, stance_id, slot, span, answers, hint in \
        _hov.CLOZE_HINT_EDITS:
    cloze = _tab3(year, pid, stance_id, slot).get("cloze")
    if cloze and cloze["span"]["text"] == span \
            and cloze["answers"] == answers \
            and cloze["hintVi"] == hint:
        e["handoverlay_cloze_hint_preserved"] += 1
    else:
        # EN changed under the hint edit: phase B re-anchored
        # or honestly nulled it; counted for the report.
        e["handoverlay_cloze_hint_sync_owned"] += 1
for records, movable, chunk_specs in _hov.ASSEMBLY_SPECS:
    chunks = [{"id": f"c{i + 1}", "role": role, "text": text}
              for i, (role, text) in enumerate(chunk_specs)]
    spec_join = " ".join(c["text"] for c in chunks)
    movable_groups = []
    for midx, initial, final in movable:
        cid = f"c{midx}"
        movable_groups.append({"ids": [cid], "variants": {cid: {
            "initial": initial, "final": final}}})
    fixed = [c["id"] for c in chunks
             if c["id"] not in [g["ids"][0]
                                for g in movable_groups]]
    expected = {
        "chunks": chunks,
        "precedence": [[fixed[i], fixed[i + 1]]
                       for i in range(len(fixed) - 1)],
        "movable": movable_groups,
        "equivalent": [],
    }
    for year, pid, stance_id, slot, part_idx in records:
        rec = _tab3(year, pid, stance_id, slot)
        assembly = rec["assembly"]
        parts = assembly if isinstance(assembly, list) else [assembly]
        if part_idx >= len(parts) or " ".join(
                c["text"] for c in parts[part_idx]["chunks"]) \
                != spec_join:
            e["handoverlay_assembly_sync_owned"] += 1
            continue
        if parts[part_idx] != expected:
            e["handoverlay_assembly_not_preserved"] += 1
        else:
            e["handoverlay_assembly_preserved"] += 1
for (year, pid, stance_id, slot, part_idx), idx, text, old, new \
        in _hov.CHUNK_ROLE_EDITS:
    rec = _tab3(year, pid, stance_id, slot)
    parts = rec["assembly"] if isinstance(rec["assembly"], list) \
        else [rec["assembly"]]
    if part_idx >= len(parts) or idx > len(parts[part_idx]["chunks"]) \
            or parts[part_idx]["chunks"][idx - 1]["text"] != text:
        e["handoverlay_chunk_role_sync_owned"] += 1
    elif parts[part_idx]["chunks"][idx - 1]["role"] != new:
        e["handoverlay_chunk_role_not_preserved"] += 1
    else:
        e["handoverlay_chunk_role_preserved"] += 1
for (year, pid, stance_id, slot, part_idx), idx, word \
        in _hov.EVEN_MOVE_EDITS:
    rec = _tab3(year, pid, stance_id, slot)
    parts = rec["assembly"] if isinstance(rec["assembly"], list) \
        else [rec["assembly"]]
    if part_idx >= len(parts) or idx >= len(parts[part_idx]["chunks"]):
        e["handoverlay_even_move_sync_owned"] += 1
        continue
    chunks = parts[part_idx]["chunks"]
    if chunks[idx]["text"].lower().startswith(word + " "):
        e["handoverlay_even_move_preserved"] += 1
    elif chunks[idx - 1]["text"].lower().endswith(" " + word):
        e["handoverlay_even_move_not_preserved"] += 1
    else:
        e["handoverlay_even_move_sync_owned"] += 1

# Cloze answer multi-occurrence corpus scan (masked render
# must show exactly one blank; repeat would leak the answer).
for p in acad["prompts"]:
    for stance in p["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            cloze = t.get("cloze")
            if not cloze:
                continue
            hits = set()
            for a in cloze["answers"]:
                for mm in re.finditer(
                        r"(?<![A-Za-z'’-])" + re.escape(a)
                        + r"(?![A-Za-z'’-])",
                        t["example_en"], re.I):
                    hits.add((mm.start(), mm.end()))
            if len(hits) > 1:
                e["cloze_multi_occurrence"] += 1

assert (att_in, att_exp) == ATTESTATION_OK, \
    (att_in, att_exp)
print("round36_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}",
      f"handoverlay_assembly_specs={len(_hov.ASSEMBLY_SPECS)}")
_info = {k: e.pop(k, 0) for k in (
    "handoverlay_cloze_hint_preserved",
    "handoverlay_cloze_hint_sync_owned",
    "handoverlay_assembly_preserved",
    "handoverlay_assembly_sync_owned",
    "handoverlay_chunk_role_preserved",
    "handoverlay_chunk_role_sync_owned",
    "handoverlay_even_move_preserved",
    "handoverlay_even_move_sync_owned")}
assert not e, dict(e)
