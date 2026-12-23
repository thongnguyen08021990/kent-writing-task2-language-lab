#!/usr/bin/env python3
"""Round-29 integrator sync: overlay (academic-v2.json) from source.

Pipeline (integrator round 29): round29_source2025 ->
round29_source2026 -> round29_sync -> round29_overlay ->
node check.js -> node qa/ui-qa.mjs.  (Round-28 source/sync
scripts are superseded, not rerun after round 29.  Idempotency
is proven by rerunning the round-29 pipeline itself: every
script reports zero changes on the second run.)

Fixer inputs integrated here: JS/index (however-final 29 cases
rejected in assembly order, chip typing incl. multi-token
modifier chips, movable derivation/rejection with alt orders
2850 in the overlay metric, Tab-4 chain/relation derivation
overriding 47 title functions on sentence evidence), source2025
(stance differentiation de55/de67, new title Khuyen nghi x2 on
de27 primary+alt, de38 limitation retitle, de3 Minh hoa x6
For-example markers, solution heads retitled
"Luan diem chinh (giai phap)", alt minors), source2026 (de138
duplicate alt route rewritten, de63/de76 forbidden collocations,
minors de40/de115/de74/de31/de104), overlay (Tab2 example
rewrites x5, IPA/POS unification, source-attestation labels,
assembly re-chunk 49 records / 31 unique sentences; slot
content deliberately left to this sync).

Integrator JS/check work integrated alongside: Khuyen nghi maps
to function recommendation with relation solution in
language-lab.js (FUNCTION_TABLE/FUNCTION_LABELS/
FUNCTION_RELATION/deriveRelationToPrev) and check.js
(ENUMS.function); check.js functionMismatch now compares the
overlay function against derivedFunctionTitle (the semantic
derivation normalizeOverlay itself uses) instead of the raw
title table, so the 47 evidence-backed overrides are verified,
not flagged; the badFrame guard accepts the round-29
multi-token modifier chip label as a subject-NP fragment.

Pre-sync check state: functionMismatch 47 (the derived
overrides above), badFrame 2 (modifier-chip subject fragments,
frame correct), slotSourceMismatch 173 (en 21, vi 71, idea 70,
structure 21, title 13, words 109), cues 25848 (12037 + 13811)
vs the round-28 guard 25826, altOrdersChecked 1985 vs 2008.

Phases:
A. Verified divergence recount: profiles/branches (2025
   289/1442, 2026 339/1380), slot-source mismatches by field
   before sync (173 first run, 0 rerun), Khuyen nghi records in
   source (exactly de27 body2 primary b2s4 + alt distinct_3)
   and overlay (1 primary slot, title synced here), cue total
   over source + handwriting (25848; every cue verbatim
   word-boundary per check.js invalidCues 0, truncated/severed
   guards 0, so the +22 over round 28 is the source fixers'
   restored/added cues, not noise).
B. Shared sync (round23_sync, as round24-28 wrapped it): prompt
   title/question and slot en/vi/idea/words/structure/title/
   mark from source, tab3 example_en/formula/function :=
   en/structure/title, cloze span re-anchored or nulled honestly
   where EN changed (21 EN-changed overlay slots), tab4 chains
   rebuilt from slot VI, stance position verbatim quotes
   updated, Tab2 usage_kind attestation recomputed word-boundary
   against synced ENs.  Tab1/tab2 content and the round29
   overlay assembly re-chunks are preserved, so rerunning
   round29_overlay after this sync is a no-op.
C. Assembly exact for EN-changed overlay slots (round27/28
   phase D verbatim): any tab3 assembly whose per-sentence join
   no longer equals the synced example_en is re-chunked with
   the round24 constrained chunker.  The generic chunker severs
   the subject relative clause in the de3 manufacturer sentence
   ("a manufacturer that cannot / recruit / trained technicians
   may leave"), so exact hand re-chunks keyed by example EN are
   applied for that sentence and for every other corpus record
   in the same unambiguous defect class the JS report sampled
   (subject_np chunk ending in a modal whose verb sits in the
   next chunk, severing a relative/whether clause or stranding
   the modal outside the verb phrase): 12 unique sentences /
   23 records, covering the 8 sampled exact assemblies as a
   subset, movable text/variants preserved, join byte-exact.
   One cloze hint quoting a phrase the de55 EN edit removed
   ("national laws" -> "its own laws") is re-quoted exact.  A
   corpus scan then asserts every assembly join matches its
   example_en exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt title/
   question diffs, slot-source mismatches, tab3 sync mismatches,
   tab4 chains vs rebuilt chains, cloze spans not exact at
   their offsets, attestation mismatches, assembly join
   mismatches; Khuyen nghi overlay slot title synced.

Idempotent: every write is set-to-value; a second run reports
zero divergence in A, zero sync counts in B and zero re-chunks
in C.  No commit.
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

counts = collections.Counter()


def bump(k, n=1):
    counts[k] += n


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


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


# ---------------------------------------------------------- phase A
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
assert counts["prompt_title_diffs_before_sync_2025"] == 0, dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] == 0, dict(counts)

slot_mismatch_before = 0
field_mismatch_before = collections.Counter()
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
counts["slot_source_mismatch_before_sync"] = slot_mismatch_before
for field, n in sorted(field_mismatch_before.items()):
    counts[f"slot_{field}_mismatch_before_sync"] = n
assert slot_mismatch_before in (0, 173), dict(counts)
if slot_mismatch_before:
    assert field_mismatch_before == {
        "en": 21, "vi": 71, "idea": 70, "structure": 21,
        "title": 13, "words": 109}, dict(field_mismatch_before)

# Khuyen nghi: exactly the two de27 source records; one overlay
# primary slot whose title this sync brings over.
khuyen_source = []
for year in (2025, 2026):
    for de, topic in source[f"{year}.json"].items():
        for stance_id, sv in topic["stances"].items():
            for section in ("body1", "body2"):
                for route, slots in sv[section].items():
                    for slot_id, rec in slots.items():
                        if rec["title"] == "Khuyến nghị":
                            khuyen_source.append(
                                (year, de, stance_id, section,
                                 route, slot_id))
assert khuyen_source == [
    (2025, "de27", "default", "body2", "primary", "b2s4"),
    (2025, "de27", "default", "body2",
     "g7_n22_de27_body2_distinct_development",
     "b2g7_n22_de27_default_body2_distinct_3")], khuyen_source
counts["khuyen_nghi_source_records"] = len(khuyen_source)
khuyen_overlay_before = sum(
    1 for p in acad["prompts"] for st in p["stances"].values()
    for s in st["slots"] if s["title"] == "Khuyến nghị")
counts["khuyen_nghi_overlay_slots_before_sync"] = \
    khuyen_overlay_before
assert khuyen_overlay_before in (0, 1), dict(counts)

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
assert counts["cues_2025"] == 12037, dict(counts)
assert counts["cues_2026"] == 13811, dict(counts)
assert cue_total == 25848, dict(counts)

counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)
print("round29_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

# ---------------------------------------------------------- phase B
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# ---------------------------------------------------------- phase C
# Exact hand re-chunks: subject_np chunk ending in a modal severed
# from its verb (see header).  Keyed by exact example EN; every
# record carrying the sentence is re-chunked, join byte-exact.
EXACT_RECHUNK = {
    "For example, a manufacturer that cannot recruit trained "
    "technicians may leave machinery idle even while "
    "degree-holders struggle to find suitable work.":
    [[("For example,", "linker"),
      ("a manufacturer that cannot recruit trained technicians",
       "subject_np"),
      ("may leave", "verb_phrase"),
      ("machinery idle", "complement"),
      ("even while degree-holders struggle to find suitable "
       "work.", "subordinate_clause")]],
    "Whether charitable organisations should focus exclusively "
    "on domestic aid or extend their support globally remains "
    "a subject of debate.":
    [[("Whether charitable organisations should focus "
       "exclusively on domestic aid or extend their support "
       "globally", "subject_np"),
      ("remains", "verb_phrase"),
      ("a subject of debate.", "complement")]],
    "Households facing that cliff edge may therefore turn down "
    "extra work or a pay rise, since earning slightly more "
    "would leave them worse off overall.":
    [[("Households facing that cliff edge", "subject_np"),
      ("may therefore turn down", "verb_phrase"),
      ("extra work or a pay rise,", "complement"),
      ("since earning slightly more would leave them worse off "
       "overall.", "subordinate_clause")]],
    "Anti-smoking programmes, for instance, prevent cancers "
    "that treatment can only try to cure later.":
    [[("Anti-smoking programmes, for instance,", "subject_np"),
      ("prevent", "verb_phrase"),
      ("cancers that treatment can only try to cure later.",
       "complement")]],
    "Someone who might otherwise postpone revision now has a "
    "reason to start early enough to contribute to the "
    "discussion.":
    [[("Someone who might otherwise postpone revision",
       "subject_np"),
      ("now has", "verb_phrase"),
      ("a reason to start early enough to contribute to the "
       "discussion.", "complement")]],
    "The context in which a product appears can suggest what "
    "it is for or which of its qualities deserves attention.":
    [[("The context in which a product appears", "subject_np"),
      ("can suggest", "verb_phrase"),
      ("what it is for or which of its qualities deserves "
       "attention.", "complement")]],
    "Habitat destruction, pollution, overharvesting and "
    "introduced species can remove populations faster than "
    "ecosystems can adapt.":
    [[("Habitat destruction, pollution, overharvesting and "
       "introduced species", "subject_np"),
      ("can remove", "verb_phrase"),
      ("populations faster than ecosystems can adapt.",
       "complement")]],
    "Some may then choose to stay in touch or offer support "
    "when someone faces a difficulty unrelated to the project.":
    [[("Some", "subject_np"),
      ("may then choose", "verb_phrase"),
      ("to stay in touch or offer support", "complement"),
      ("when someone faces a difficulty unrelated to the "
       "project.", "subordinate_clause")]],
    "Whether individuals can do nothing to improve the "
    "environment and only governments and large companies can "
    "make a real difference remains a subject of debate.":
    [[("Whether individuals can do nothing to improve the "
       "environment and only governments and large companies "
       "can make a real difference", "subject_np"),
      ("remains", "verb_phrase"),
      ("a subject of debate.", "complement")]],
    "This can complicate the simple picture that an audience "
    "might otherwise form from news headlines or brief visits.":
    [[("This", "subject_np"),
      ("can complicate", "verb_phrase"),
      ("the simple picture that an audience might otherwise "
       "form from news headlines or brief visits.",
       "complement")]],
    "A place that would previously have been impractical can "
    "therefore become a genuine educational option.":
    [[("A place that would previously have been impractical",
       "subject_np"),
      ("can therefore become", "verb_phrase"),
      ("a genuine educational option.", "complement")]],
    "A customer whose washing machine has failed may need to "
    "find a repair service quickly.":
    [[("A customer whose washing machine has failed",
       "subject_np"),
      ("may need", "verb_phrase"),
      ("to find a repair service quickly.", "complement")]],
}

CLOZE_HINT_FIX = {
    # (year, de, stance, slot, old hint, new hint): de55 EN edit
    # replaced "national laws" with "its own laws".
    (2025, "de55", "view_b_stronger", "intro2",
     "Động từ kết hợp với “national laws” trong câu mẫu.",
     "Động từ kết hợp với “its own laws” trong câu mẫu."),
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of the
    old part are preserved when the movable chunk survives at an
    end (round29_overlay rebuild_part logic)."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    old_by_id = {c["id"]: c for c in old_part.get("chunks", [])}
    movable, movable_ids = [], set()
    for group in old_part.get("movable", []):
        old_texts = [old_by_id[i]["text"] for i in group.get("ids", [])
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
            en = t["example_en"]
            for year, de, st, slot, old_hint, new_hint in \
                    CLOZE_HINT_FIX:
                if (p["year"], p["id"], stance_id, t["slot"]) == \
                        (year, de, st, slot) and t.get("cloze"):
                    if t["cloze"].get("hintVi") == old_hint:
                        t["cloze"]["hintVi"] = new_hint
                        d_counts["cloze_hint_requoted"] += 1
                    else:
                        assert t["cloze"].get("hintVi") == new_hint, \
                            t["cloze"]
                        d_counts["cloze_hint_already_requoted"] += 1
            sents = _r23.split_sentences(en)
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            d_counts["assembly_records_scanned"] += 1
            d_counts["assembly_parts_scanned"] += len(parts)
            if en in EXACT_RECHUNK:
                exact_matched.add(en)
                spec = EXACT_RECHUNK[en]
                assert len(spec) == len(parts), \
                    (p["year"], p["id"], stance_id, t["slot"])
                new_parts = [rebuild_part(old, chunks)
                             for old, chunks in zip(parts, spec)]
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
                        (p["year"], p["id"], stance_id, t["slot"],
                         [[c["text"] for c in part["chunks"]]
                          for part in new_parts]))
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
                    d_counts["assembly_rechunked_residual_parts"] += 1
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
                (p["year"], p["id"], stance_id, t["slot"],
                 [[c["text"] for c in part["chunks"]]
                  for part in new_parts]))

assembly_records = assembly_parts = 0
for p in acad["prompts"]:
    for stance in p["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            if parts:
                assembly_records += 1
                assembly_parts += len(parts)
            joined = " ".join(c["text"] for part in parts
                              for c in part["chunks"])
            if joined != t["example_en"]:
                d_counts["assembly_join_mismatch"] += 1
assert d_counts["assembly_join_mismatch"] == 0, dict(d_counts)
assert exact_matched == set(EXACT_RECHUNK), \
    set(EXACT_RECHUNK) - exact_matched
assert d_counts["exact_rechunk_records_matched"] == 23, \
    dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("exact_rechunk_records_changed") \
        or d_counts.get("cloze_hint_requoted") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated"):
    save("academic-v2.json", acad, indent=1)
print("round29_sync phase C:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
for year, de, stance_id, slot, chunk_sets in rechunked:
    print(f"  rechunked {year}/{de}/{stance_id}/{slot}: "
          f"{chunk_sets}")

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

khuyen_overlay_after = 0
for p in acad["prompts"]:
    slot_texts = [s["en"] for st in p["stances"].values()
                  for s in st["slots"]]
    for v in p["tab2_vocabulary"]:
        want = "in_sentence" if any(
            word_boundary_contains(v["term"], t) for t in slot_texts) \
            else "expansion"
        if v["usage_kind"] != want:
            e["attestation_mismatch"] += 1
    for stance_id, stance in p["stances"].items():
        tab3 = {t["slot"]: t
                for t in stance["tab3_sentence_structure"]}
        for slot in stance["slots"]:
            if slot["title"] == "Khuyến nghị":
                khuyen_overlay_after += 1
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

assert khuyen_overlay_after == 1, khuyen_overlay_after
print("round29_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"khuyen_nghi_overlay_slots={khuyen_overlay_after}")
assert not e, dict(e)
