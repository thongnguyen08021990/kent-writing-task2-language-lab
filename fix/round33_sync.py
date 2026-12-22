#!/usr/bin/env python3
"""Round-33 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round33_hand2025 -> round33_hand2026 ->
round33_handoverlay -> round33_sync -> node check.js ->
node qa/ui-qa.mjs.  Idempotency is proven by rerunning that
pipeline: every script reports zero changes on the second run
and file hashes are stable.  Base cffbdca, Owner confirmed,
hand-edit order: rules scan candidates only, final content
hand-written per record in the three hand scripts.  This sync
is MECHANICAL ONLY: it generates no content.  It copies source
hand edits into the overlay, re-anchors or honestly nulls
cloze spans the EN edits removed, re-chunks assemblies whose
EN changed with the round-24 constrained chunker (join
byte-exact), and verifies.  No commit/push/merge/deploy here.

Fixer inputs integrated here: hand2025 (311 field changes),
hand2026 (115 field changes incl. handwriting cues),
handoverlay (tab2 132 hand edits, 3 exact assembly records,
docs historical labels), JS discourse/chips guards in
language-lab.js + check.js (round33 guards: as-evidence
movable 0, stacked discourse 0, than-clause discourse 0,
medial-after-verb accepted 486, chip year/contact 0).

Pre-sync check state: 6 errors.  slotSourceMismatch 98 is the
stale overlay this sync resolves (en 29, vi 36, idea 40,
structure 25, title 24, words 55); function/title mismatch 14
is the same stale overlay (source title hand edits not yet in
tab3 function / slot title) and clears when slots/tab3 sync.
tab2PosVariant 1 is 2026 de40 "populations age" labelled
clause (subject + verb, not a noun phrase): check.js POS set
now admits the precise label, as round 32 admitted past
participle labels, instead of flattening it back.  Count pins
updated in check.js to the verified new counts (reviewFn 645,
cues 25,824, movable raw groups 2456, headLabels Gan nghia
3215 / Tuong phan 20; post-sync movable raw groups 2455 /
main-adjunct 452 / alt orders 2318, cloze 5254), not weakened.  structureCollapse 2
were folded back into the owning hand scripts, not masked
here: 2025 de44 conclusion structure placeholder now masks
"sport's" whole (the "'s" tail broke token alignment), and
2026 de120 alt result structure leaves comparative "Higher"
unmasked.  The de44 record in 2025.json was patched to the
same literal the hand2025 script now carries, because that
script matches by old EN and does not re-apply fields to an
already-edited record; from base cffbdca it produces the
corrected structure directly.

Phases:
A. Verified divergence recount: profiles/branches (2025
   289/1442, 2026 339/1380), slot-source mismatches by field
   before sync (98 first run, 0 rerun), cue total over
   source + handwriting (25,824 = 12,064 + 13,760).
B. Shared sync (round23_sync, as round24-32 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly where EN changed (1 nulled: 2025 de44 integrated
   b2_synthesis_c, span "benefits" removed by the hand
   rewrite; no replacement exercise is generated), tab4
   chains rebuilt from slot VI, stance position verbatim
   quotes updated, Tab2 usage_kind attestation recomputed
   word-boundary against synced ENs (2568/672, unchanged).
   Tab1/tab2 hand content and the 3 hand assembly records
   are preserved (their ENs did not change).
B2. The overlay-owned 2026 de51 prompt title (round31_overlay
   TITLE_EDITS) is restored after the shared sync reverts it
   to the source title, so the sync output is stable across
   pipeline reruns.  (2025 de63/de91 prompt titles are source
   hand edits and sync normally.)
C. Assembly exact for EN-changed overlay slots (round27-32
   phase C logic): any tab3 assembly whose per-sentence join no
   longer equals the synced example_en is re-chunked with
   the round24 constrained chunker, movable texts preserved
   where they survive, join byte-exact.  Four sentences the
   generic chunker cannot chunk or severs (de59 reporting
   parenthetical, de85 fill out|forms, de44 when|or-connects
   coordination, de114 This is|mainly) carry exact hand
   re-chunk specs below (7 records), as in round 32; no
   learner content is generated either way.  A corpus scan then
   asserts every assembly join matches its example_en
   exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt
   question diffs (prompt title diffs == 1: overlay-owned
   de51), slot-source mismatches, tab3 sync mismatches, tab4
   chains vs rebuilt chains, cloze spans not exact at their
   offsets, attestation mismatches (2568/672), assembly join
   mismatches.

Idempotent: every write is set-to-value; a second run reports
zero divergence in A, zero net change in B/B2 and zero
re-chunks in C.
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
# 2025 de63/de91 prompt titles are source hand edits awaiting
# sync (2 first run, 0 rerun); 2026 de51 is the overlay-owned
# title (1, or 0 only in the resumable intermediate where a
# previous sync run stopped after the shared sync reverted it;
# B2 restores it).
assert counts["prompt_title_diffs_before_sync_2025"] in (0, 2), \
    dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] in (0, 1), \
    dict(counts)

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
assert slot_mismatch_before in (0, 98), dict(counts)
if slot_mismatch_before == 98:
    assert field_mismatch_before == {
        "en": 29, "vi": 36, "idea": 40, "structure": 25,
        "title": 24, "words": 55}, dict(field_mismatch_before)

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
assert counts["cues_2025"] == 12064, dict(counts)
assert counts["cues_2026"] == 13760, dict(counts)
assert cue_total == 25824, dict(counts)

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
print("round33_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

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
# Tab2 hand edits must survive the sync untouched (spot pins:
# the two term changes and the clause POS label).
tab2 = {(p["year"], p["id"]): p["tab2_vocabulary"]
        for p in acad["prompts"]}
assert any(v["term"] ==
           "embed major international events within existing subjects"
           for v in tab2[(2025, "de1")])
assert any(v["term"] == "hold officials accountable"
           for v in tab2[(2025, "de58")])
assert any(v["term"] == "populations age" and v["pos"] == "clause"
           for v in tab2[(2026, "de40")])
b2["tab2_hand_pins_ok"] = 3
save("academic-v2.json", acad, indent=1)
print("round33_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker fails or
# severs a constituent.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    # Reporting parenthetical: generic chunker returns None.
    "Film and video, some maintain, reveal past ways of life "
    "better than written documents do.":
    [[("Film and video,", "subject_np"),
      ("some maintain,", "main_clause"),
      ("reveal", "verb_phrase"),
      ("past ways of life better than written documents do.",
       "complement")]],
    # fill out|forms severed by the generic chunker; the
    # because-clause movable survives at the start.
    "Because they struggle to read medical instructions or fill "
    "out forms, adults who cannot read or write also face "
    "barriers to healthcare and public services.":
    [[("Because they struggle to read medical instructions or "
       "fill out forms,", "subordinate_clause"),
      ("adults who cannot read or write", "subject_np"),
      ("also face", "verb_phrase"),
      ("barriers to healthcare and public services.",
       "complement")]],
    # when|or-connects coordination severed, but-clause
    # swallowed into a verb_phrase chunk by the generic chunker.
    "The two views therefore describe different cases rather "
    "than one cancelling the other: sport contributes to "
    "society when participation improves health or connects a "
    "community, but a purely recreational game can remain "
    "nothing more than leisure for the people playing it.":
    [[("The two views", "subject_np"),
      ("therefore describe", "verb_phrase"),
      ("different cases rather than one cancelling the other:",
       "complement"),
      ("sport contributes to society when participation "
       "improves health or connects a community,",
       "main_clause"),
      ("but a purely recreational game can remain nothing "
       "more than leisure for the people playing it.",
       "main_clause")]],
    # This is|mainly subject/verb split by the generic chunker.
    "This is mainly because study at university or college "
    "requires independent learning and heavier academic "
    "demands, so schools, universities and colleges should "
    "all ease the transition.":
    [[("This", "subject_np"),
      ("is mainly", "verb_phrase"),
      ("because study at university or college requires "
       "independent learning and heavier academic demands,",
       "subordinate_clause"),
      ("so schools, universities and colleges should all ease "
       "the transition.", "main_clause")]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of the
    old part are preserved when the movable chunk survives at an
    end (round29-32_sync rebuild_part logic)."""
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
                old_parts = list(parts) + [{}] * (
                    len(spec) - len(parts))
                assert len(old_parts) == len(spec), \
                    (p["year"], p["id"], stance_id, t["slot"])
                new_parts = [rebuild_part(old, chunks)
                             for old, chunks in zip(old_parts, spec)]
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
assert d_counts["exact_rechunk_records_matched"] == 7, \
    dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
d_counts["multi_records_total"] = multi_records
d_counts["multi_parts_total"] = multi_parts
d_counts["cloze_total"] = cloze_total
d_counts["cloze_null"] = cloze_null
d_counts["movable_groups_total"] = movable_groups
assert assembly_records == 8294, dict(d_counts)
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts),
                   ("cloze", cloze_total)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("cloze_span_boundary_reanchored") \
        or d_counts.get("cloze_nulled_span_in_word") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated") \
        or d_counts.get("counts_cloze_updated"):
    save("academic-v2.json", acad, indent=1)
print("round33_sync phase C:",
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

assert (att_in, att_exp) == (2568, 672), (att_in, att_exp)
print("round33_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}")
assert not e, dict(e)
