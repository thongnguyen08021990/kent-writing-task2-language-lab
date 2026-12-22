#!/usr/bin/env python3
"""Round-30 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round30_source2025 -> round30_source2026 ->
round30_sync -> round30_overlay -> node check.js ->
node qa/ui-qa.mjs.  Idempotency is proven by rerunning that
pipeline: every script reports zero changes on the second run
and file hashes are stable.

Fixer inputs integrated here: JS (slot typing 94 flips, cloze
budget hint, movable on-balance/when/PP/because+and,
although-semicolon reject, title/function overrides; check
exit 1 with 22 errors pre-integrator), source2025 (55 intro1
rewritten, similarity max .638, severed cues 54->0, idea/title
fixes, Khuyen nghi titles), source2026 (14 stance prompts +
conditional corpus + 51 intro1 rewritten, cover>=.70/run>=8
->0, severed cues), overlay (51 tab1 paraphrases rewritten,
max ratio .645/run 10, assembly rechunk 206 parts, movable
2513->2510, tab2 minors, headLabels Gan 3227/Dang sai 2).

Integrator fixes folded back into the fixer scripts (so the
pipeline stays idempotent per script, not just end to end):
source2025 structure blanks no longer mask gerund nouns
(training/funding/schooling/offending/reporting/need/housing/
teaching/spending/Spending/Schooling/Advertising: 35 records
of structureCollapse), de47 intro1 drops scope-narrowing
'major', de58 intro1 'uplifting' -> 'positive' (question:
positive news stories), de16 intro2 idea carries its final
clause (truncatedIdea), de41 alt cue merged so it no longer
ends in stranded 'from' and the contained cue is dropped
(truncated/severed cue, cues 12093->12090); source2026 de89
cue completed past 'bounded by', de124 cue no longer ends in
'around', structure overrides unmask people/children/grown
(8 records of structureCollapse); overlay tab1 modal drift:
5 paraphrases that turned the question's 'should' into
'is/are proposed' (2026 de49/de61/de100/de121/de154) rewritten
keeping 'should' (de100 also restores governments/should for
the round9 exact), detector max ratio .645/run 10 preserved.

Pre-sync check state: 22 errors.  Slot-source mismatch 369
(en 336, vi 337, idea 345, structure 336, title 8, words
352) is the stale overlay this sync resolves; functionMismatch
7 is the Khuyen nghi title set (de60/de71x2/de112x2/de113
overlay slots still titled Tong hop hai phia, plus de27
already synced in round 29); truncatedCue 5 / severedCue 6 /
truncatedIdea 1 / structureCollapse 43 were source-side and
are fixed in the source scripts above (all zero after);
assemblyBadEnd 2 is the de95 chunk severed at 'and', exact
re-chunked in phase C; paraphraseModalDrift 5 and the exact
guards are handled in the overlay script / check.js.

Phases:
A. Verified divergence recount: profiles/branches (2025
   289/1442, 2026 339/1380), slot-source mismatches by field
   before sync (369 first run, 0 rerun), Khuyen nghi records
   in source (9: de27 primary+alt, de60 primary+alt, de71
   largely b2s4 + completely b1s4, de112 largely primary +
   completely alt, de113 primary) and overlay (1 before, 7
   after), cue total over source + handwriting (12090 +
   13827 = 25917; every cue verbatim word-boundary per
   check.js invalidCues 0, truncated/severed guards 0).
B. Shared sync (round23_sync, as round24-29 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly where EN changed (336 EN-changed overlay slots),
   tab4 chains rebuilt from slot VI, stance position verbatim
   quotes updated, route labels verified present in source
   (JS reads them there; overlay carries stance label only),
   Tab2 usage_kind attestation recomputed word-boundary
   against synced ENs.  Tab1/tab2 content and the round30
   overlay assembly re-chunks are preserved, so rerunning
   round30_overlay after this sync only repairs severed
   chunks the phase-C re-chunk may have produced.
C. Assembly exact for EN-changed overlay slots (round27-29
   phase C verbatim): any tab3 assembly whose per-sentence
   join no longer equals the synced example_en is re-chunked
   with the round24 constrained chunker, movable texts
   preserved where they survive, join byte-exact.  One exact
   hand re-chunks keyed by example EN for the de95 subject
   relative clause severed at 'and' (assemblyBadEnd) and the
   ten EN-changed sentences the generic chunker cannot chunk
   or severs (parenthetical it-is-suggested, because-clause,
   coordination; 36 records in total).
   A corpus scan then asserts every assembly join matches its
   example_en exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt title/
   question diffs, slot-source mismatches, tab3 sync
   mismatches, tab4 chains vs rebuilt chains, cloze spans not
   exact at their offsets, attestation mismatches, assembly
   join mismatches; Khuyen nghi overlay slots == 7.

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
assert slot_mismatch_before in (0, 369), dict(counts)
if slot_mismatch_before:
    assert field_mismatch_before == {
        "en": 336, "vi": 337, "idea": 345, "structure": 336,
        "title": 8, "words": 352}, dict(field_mismatch_before)

# Khuyen nghi: nine source records; seven overlay slots after
# sync (de27 primary from round 29 plus the six round-30
# retitles the overlay carries).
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
     "b2g7_n22_de27_default_body2_distinct_3"),
    (2025, "de60", "disagree", "body2", "primary", "b2s4"),
    (2025, "de60", "disagree", "body2", "g7_11_main", "b2s4"),
    (2025, "de71", "largely_disagree", "body2", "primary", "b2s4"),
    (2025, "de71", "completely_disagree", "body1", "primary",
     "b1s4"),
    (2025, "de112", "largely_agree", "body2", "primary", "b2s3"),
    (2025, "de112", "completely_agree", "body2", "g7_n15_labs_1",
     "b2g7_n15_de112_completely_agree_body2_labs_1_s3"),
    (2025, "de113", "largely_agree", "body2", "primary", "b2s3"),
], khuyen_source
counts["khuyen_nghi_source_records"] = len(khuyen_source)
khuyen_overlay_before = sum(
    1 for p in acad["prompts"] for st in p["stances"].values()
    for s in st["slots"] if s["title"] == "Khuyến nghị")
counts["khuyen_nghi_overlay_slots_before_sync"] = \
    khuyen_overlay_before
assert khuyen_overlay_before in (1, 7), dict(counts)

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
assert counts["cues_2025"] == 12090, dict(counts)
assert counts["cues_2026"] == 13827, dict(counts)
assert cue_total == 25917, dict(counts)

counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_stance_labels"] = sum(
    1 for p in acad["prompts"] for st in p["stances"].values()
    if st.get("label"))
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)
print("round30_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

# ---------------------------------------------------------- phase B
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# ---------------------------------------------------------- phase C
# Exact hand re-chunk: subject relative clause severed at 'and'
# (assemblyBadEnd x2).  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    "An older adult who follows a balanced diet and remains "
    "physically active is more likely to avoid some "
    "preventable health problems than someone with "
    "consistently unhealthy habits.":
    [[("An older adult who follows a balanced diet and "
       "remains physically active", "subject_np"),
      ("is more likely to avoid", "verb_phrase"),
      ("some preventable health problems than someone with "
       "consistently unhealthy habits.", "complement")]],
    # Generic chunker returns None for de59 and severs the
    # parenthetical / because-clause / coordination in the
    # rest (residual defect score > 0 on probe); hand chunks
    # keep constituents whole.  36 records in total.
    "Film and video, some maintain, reveal past ways of life "
    "better than written records do.":
    [[("Film and video, some maintain,", "subject_np"),
      ("reveal", "verb_phrase"),
      ("past ways of life better than written records do.",
       "complement")]],
    "Who should teach youngsters to recycle and cut down on "
    "waste, their teachers or their families, divides "
    "opinion.":
    [[("Who should teach youngsters to recycle and cut down "
       "on waste, their teachers or their families,",
       "subject_np"),
      ("divides", "verb_phrase"),
      ("opinion.", "complement")]],
    "Public money, it is suggested, should be used for "
    "artworks in shared spaces, such as paintings and "
    "statues, so that urban areas become pleasanter places "
    "to live.":
    [[("Public money, it is suggested,", "subject_np"),
      ("should be used", "verb_phrase"),
      ("for artworks in shared spaces, such as paintings "
       "and statues,", "prepositional_phrase"),
      ("so that urban areas become pleasanter places to "
       "live.", "subordinate_clause")]],
    "Ending global poverty is possible only through "
    "economic growth, it is claimed, whereas critics would "
    "halt growth because of the environmental harm it "
    "causes.":
    [[("Ending global poverty", "subject_np"),
      ("is", "verb_phrase"),
      ("possible only through economic growth, it is "
       "claimed,", "complement"),
      ("whereas critics would halt growth because of the "
       "environmental harm it causes.",
       "subordinate_clause")]],
    "Urban housing shortages can have serious effects, and "
    "government intervention alone, it is argued, can "
    "resolve them.":
    [[("Urban housing shortages", "subject_np"),
      ("can have", "verb_phrase"),
      ("serious effects,", "complement"),
      ("and government intervention alone, it is argued, "
       "can resolve them.", "main_clause")]],
    "Removing most cars from city centres would cut "
    "pollution and raise quality of life, it is argued.":
    [[("Removing most cars from city centres", "subject_np"),
      ("would cut", "verb_phrase"),
      ("pollution and raise quality of life, it is argued.",
       "complement")]],
    "Because journeys by air over long distances burn "
    "enormous quantities of fuel and pollute, discouraging "
    "discretionary trips such as holidays is proposed in "
    "preference to curbing driving.":
    [[("Because journeys by air over long distances burn "
       "enormous quantities of fuel and pollute,",
       "subordinate_clause"),
      ("discouraging discretionary trips such as holidays",
       "subject_np"),
      ("is proposed", "verb_phrase"),
      ("in preference to curbing driving.",
       "prepositional_phrase")]],
    "Big employers, it is suggested, ought to open sporting "
    "and social amenities to the neighbourhoods around "
    "them.":
    [[("Big employers, it is suggested,", "subject_np"),
      ("ought to open", "verb_phrase"),
      ("sporting and social amenities to the "
       "neighbourhoods around them.", "complement")]],
    "Annual classes in how to raise children, it is "
    "suggested, ought to be required of every mother and "
    "father so that home life stays harmonious.":
    [[("Annual classes in how to raise children, it is "
       "suggested,", "subject_np"),
      ("ought to be required of every mother and father",
       "verb_phrase"),
      ("so that home life stays harmonious.",
       "subordinate_clause")]],
    "Admittedly, schools teach and maintain classroom "
    "conduct so that children can learn together, but the "
    "main responsibility for good behaviour generally lies "
    "with families.":
    [[("Admittedly,", "linker"),
      ("schools", "subject_np"),
      ("teach and maintain", "verb_phrase"),
      ("classroom conduct", "complement"),
      ("so that children can learn together,",
       "subordinate_clause"),
      ("but the main responsibility for good behaviour "
       "generally lies with families.", "main_clause")]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of the
    old part are preserved when the movable chunk survives at an
    end (round29_sync rebuild_part logic)."""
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


# Cloze hints quoting a phrase the EN edit removed, where the
# shared sync's stale-quote removal cannot rewrite the hint
# shape: re-quote the phrase now in the sentence (span exact).
CLOZE_HINT_FIX = {
    (2026, "de78", "agree", "b1_six_p_detail",
     "Tính từ đứng trước “failure” trong cụm danh từ của "
     "câu mẫu.",
     "Tính từ đứng trước “lack” trong cụm danh từ của "
     "câu mẫu."),
    (2026, "de95", "largely_agree", "intro1",
     "Động từ kết hợp với “no useful purpose” trong câu mẫu.",
     "Động từ kết hợp với “no worthwhile end” trong câu mẫu."),
    (2026, "de95", "largely_disagree", "intro1",
     "Động từ kết hợp với “no useful purpose” trong câu mẫu.",
     "Động từ kết hợp với “no worthwhile end” trong câu mẫu."),
    # de105 intro1 rewrite moved the span to sentence-final
    # 'some claim.'; no that-clause follows it any more.
    (2025, "de105", "agree", "intro1",
     "Động từ chính đi với mệnh đề that ngay sau chỗ trống.",
     "Động từ chính sau chủ ngữ “some” ở cuối câu mẫu."),
    (2025, "de105", "disagree", "intro1",
     "Động từ chính đi với mệnh đề that ngay sau chỗ trống.",
     "Động từ chính sau chủ ngữ “some” ở cuối câu mẫu."),
}

acad = load("academic-v2.json")
d_counts = collections.Counter()
rechunked = []
exact_matched = set()
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for t in stance["tab3_sentence_structure"]:
            for year, de, st_id, slot, old_hint, new_hint in \
                    CLOZE_HINT_FIX:
                if (p["year"], p["id"], stance_id, t["slot"]) == \
                        (year, de, st_id, slot) and t.get("cloze"):
                    if t["cloze"].get("hintVi") == old_hint:
                        t["cloze"]["hintVi"] = new_hint
                        d_counts["cloze_hint_requoted"] += 1
                    else:
                        assert t["cloze"].get("hintVi") == new_hint, \
                            t["cloze"]
                        d_counts["cloze_hint_already_requoted"] += 1
            # Cloze span exact at its offsets but inside a word
            # (de34 'on' inside 'economies' after the intro1
            # rewrite): re-anchor at a word boundary or null
            # honestly; spanIsSafe in check.js rightly rejects it.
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
                                "toàn để che mà không cắt giữa "
                                "cụm cố định.")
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
                (p["year"], p["id"], stance_id, t["slot"]))

assembly_records = assembly_parts = 0
cloze_total = cloze_null = movable_groups = 0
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
assert d_counts["exact_rechunk_records_matched"] == 36, \
    dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
d_counts["cloze_total"] = cloze_total
d_counts["cloze_null"] = cloze_null
d_counts["movable_groups_total"] = movable_groups
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts),
                   ("cloze", cloze_total)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("cloze_span_boundary_reanchored") \
        or d_counts.get("cloze_nulled_span_in_word") \
        or d_counts.get("cloze_hint_requoted") \
        or d_counts.get("exact_rechunk_records_changed") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated") \
        or d_counts.get("counts_cloze_updated"):
    save("academic-v2.json", acad, indent=1)
print("round30_sync phase C:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
print(f"  rechunked records: {len(rechunked)}")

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

assert khuyen_overlay_after == 7, khuyen_overlay_after
print("round30_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"khuyen_nghi_overlay_slots={khuyen_overlay_after}")
assert not e, dict(e)
