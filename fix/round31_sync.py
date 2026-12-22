#!/usr/bin/env python3
"""Round-31 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round31_source2025 -> round31_source2026 ->
round31_sync -> round31_overlay -> node check.js ->
node qa/ui-qa.mjs.  Idempotency is proven by rerunning that
pipeline: every script reports zero changes on the second run
and file hashes are stable.  Owner confirmed 2026-12-21.
No commit/push/merge/deploy.

Fixer inputs integrated here: JS (chips/head/cloze/because/
instead/For-example title/chip numbering/movable although-
while-as-however-overall; altOrders 1926 -> 2176, round31
guards all 0 pre-integrator), source2025 (640 changes: cue
fragments systemic 564 + structure 41 + de79/de71/de103),
source2026+handwriting (358 changes: cue defects 280 -> 0,
structure verbs 17, de72 complementarity explicit, de93/
de127/de144/de66, guided cues), overlay (tab1 35 edits, max
ratio .596; tab2 42 items, attestation 2570/670, headLabels
Gan 3225 / Tuong phan 10; assembly 75 parts rechunked).

Pre-sync check state: 12 errors.  slotSourceMismatch 416 is
the stale overlay this sync resolves (en 16, vi 18, idea 17,
structure 42, words 385); structureCollapse 3 (2026 de144
intro1 x3, override masked subject head "people" before
"are") and truncatedCue 3 (2026 de90 detail x2 ending "what
an apology does", de112 alt ending "before repair is") were
source-side and are folded back into round31_source2026
(mask "number" instead; cues completed verbatim).  The exact
pins (round14 serious-accident IPA, round19 de144 rigid-
ceiling example, round20 de76/de101 tab1, round9 de93
unconditional verdict) and verified counts (attestation
2570/670, cues 25851 recount, assembly 8294/8647, multi
343/696, alt 2176, headLabels) are updated in check.js to
the verified new text/counts, not weakened.

Phases:
A. Verified divergence recount: profiles/branches (2025
   289/1442, 2026 339/1380), slot-source mismatches by field
   before sync (416 first run, 0 rerun), cue total over
   source + handwriting (2025 12053 + 2026 13742 + hand 56
   = 25851; round-30's 25917 - 66 net from cue dedupe /
   containment drops in the systemic fragment repair; every
   cue verbatim word-boundary per check.js invalidCues 0).
B. Shared sync (round23_sync, as round24-30 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly where EN changed (16 EN-changed overlay slots:
   2025 de71 x6, 2026 de66/de72/de93 x2 each, de127, de144
   x3), tab4 chains rebuilt from slot VI, stance position
   verbatim quotes updated, Tab2 usage_kind attestation
   recomputed word-boundary against synced ENs (stays
   2570/670, no flips).  Tab1/tab2 content and the round31
   overlay assembly re-chunks are preserved.
B2. Stance label/position alignment the source fixers left
   to the integrator: 2026 de72 integrated label/position
   now state complementarity (neither source better overall,
   the two complement each other), distinct from view_b's
   priority verdict; 2026 de93 advantages label/position are
   unconditional (advantages greater overall; authorised
   access / accurate records strengthen, not condition, the
   verdict).  The overlay-owned 2026 de51 prompt title
   (round31_overlay TITLE_EDITS) is restored after the
   shared sync reverts it to the source title, so the sync
   output is stable across pipeline reruns.
C. Assembly exact for EN-changed overlay slots (round27-30
   phase C verbatim): any tab3 assembly whose per-sentence
   join no longer equals the synced example_en is re-chunked
   with the round24 constrained chunker, movable texts
   preserved where they survive, join byte-exact.  Four exact
   hand re-chunks keyed by example EN where the generic
   chunker severs a constituent (de72 conclusion outside|work,
   de71 reduced|or-replaced coordination x2, de93 privacy,
   surveillance|and-security-risks).  de93 intro2/conclusion
   each gained a sentence, so assembly parts 8645 -> 8647
   (multi 343 records / 696 parts).  A corpus scan then
   asserts every assembly join matches its example_en exactly
   and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt question
   diffs (prompt title diffs == 1: overlay-owned de51),
   slot-source mismatches, tab3 sync mismatches, tab4 chains
   vs rebuilt chains, cloze spans not exact at their offsets,
   attestation mismatches (2570/670), assembly join
   mismatches; de72/de93 label/position exact.

Idempotent: every write is set-to-value; a second run reports
zero divergence in A, zero net change in B/B2 and zero
re-chunks in C.  No commit.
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
# Overlay-owned de51 title (round31_overlay TITLE_EDITS).
assert counts["prompt_title_diffs_before_sync_2025"] == 0, dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] == 1, dict(counts)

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
assert slot_mismatch_before in (0, 416), dict(counts)
if slot_mismatch_before:
    assert field_mismatch_before == {
        "en": 16, "vi": 18, "idea": 17, "structure": 42,
        "words": 385}, dict(field_mismatch_before)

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
assert counts["cues_2025"] == 12053, dict(counts)
assert counts["cues_2026"] == 13798, dict(counts)  # 13742 + hand 56
assert cue_total == 25851, dict(counts)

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
print("round31_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

# ---------------------------------------------------------- phase B
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# --------------------------------------------------------- phase B2
# Stance label/position alignment + overlay-owned prompt title.
STANCE_ALIGN = {
    (2026, "de72", "integrated"): (
        "Tích hợp: hai nguồn bổ sung cho nhau, không nguồn nào "
        "tốt hơn xét tổng thể",
        "Không nguồn nào tốt hơn xét tổng thể: quan hệ nơi làm "
        "việc và tình bạn ngoài công việc bổ sung cho nhau, vì "
        "đồng nghiệp tạo tiếp xúc hằng ngày và niềm tin xây qua "
        "hợp tác, còn tình bạn bên ngoài tạo sự độc lập và gắn "
        "kết bền vững khi thay đổi việc làm."),
    (2026, "de93", "advantages_outweigh"): (
        "Lợi ích lớn hơn bất lợi xét tổng thể",
        "Đúng là cơ sở dữ liệu lớn tạo rủi ro về quyền riêng "
        "tư, giám sát và an ninh mà cá nhân khó kiểm soát. Tuy "
        "nhiên, lợi ích lớn hơn bất lợi xét tổng thể, vì lưu "
        "trữ số giúp dịch vụ nhanh hơn, dễ xác minh hơn và sửa "
        "sai tốt hơn; truy cập được cấp quyền và hồ sơ chính "
        "xác, cập nhật làm lợi thế đó mạnh thêm."),
}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
b2 = collections.Counter()
for (year, de, stance_id), (label, position) in \
        STANCE_ALIGN.items():
    stance = prompts[(year, de)]["stances"][stance_id]
    if stance.get("label") != label:
        stance["label"] = label
        b2["stance_label_aligned"] += 1
    else:
        b2["stance_label_already_aligned"] += 1
    if stance.get("position") != position:
        stance["position"] = position
        b2["stance_position_aligned"] += 1
    else:
        b2["stance_position_already_aligned"] += 1
# view_b priority verdict stays distinct from de72 integrated.
assert "tốt hơn" in prompts[(2026, "de72")]["stances"][
    "view_b_stronger"]["label"]
# Overlay-owned title the shared sync reverts to source.
if prompts[(2026, "de51")]["title"] != \
        "Full-Time Education Until 18":
    prompts[(2026, "de51")]["title"] = \
        "Full-Time Education Until 18"
    b2["overlay_title_restored_de51"] += 1
save("academic-v2.json", acad, indent=1)
print("round31_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    # outside|work severed by the generic chunker.
    "Overall, neither workplace friendships nor a social life "
    "outside work is better overall; the best approach "
    "combines both, because collegial relationships enrich "
    "working life through daily contact, while outside ties "
    "remain resilient when jobs, teams or workplace "
    "hierarchies change.":
    [[("Overall,", "linker"),
      ("neither workplace friendships nor a social life "
       "outside work", "subject_np"),
      ("is better overall;", "verb_phrase"),
      ("the best approach combines both, because collegial "
       "relationships enrich working life through daily "
       "contact,", "main_clause"),
      ("while outside ties remain resilient when jobs, teams "
       "or workplace hierarchies change.",
       "subordinate_clause")]],
    # reduced|or-replaced coordination severed.
    "In conclusion, I largely agree that policy should "
    "discourage non-essential flights instead of imposing "
    "restrictions on car use, since discretionary flying can "
    "be reduced or replaced far more readily than essential "
    "daily travel.":
    [[("In conclusion,", "linker"),
      ("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that policy should discourage non-essential flights "
       "instead of imposing restrictions on car use,",
       "that_clause"),
      ("since discretionary flying can be reduced or replaced "
       "far more readily than essential daily travel.",
       "subordinate_clause")]],
    "I completely agree with prioritising reductions in "
    "non-essential flights rather than imposing restrictions "
    "on car use, because unnecessary long-distance trips can "
    "be reduced or replaced by remote meetings, while "
    "substitutable short-haul routes can also shift demand "
    "to rail.":
    [[("I", "subject_np"),
      ("completely agree with", "verb_phrase"),
      ("prioritising reductions in non-essential flights "
       "rather than imposing restrictions on car use,",
       "complement"),
      ("because unnecessary long-distance trips can be "
       "reduced or replaced by remote meetings,",
       "subordinate_clause"),
      ("while substitutable short-haul routes can also shift "
       "demand to rail.", "subordinate_clause")]],
    # privacy, surveillance|and-security-risks severed; the
    # However movable of sentence 2 must survive at its start.
    "It is true that large databases create privacy, "
    "surveillance and security risks that individuals cannot "
    "easily control. However, I believe the advantages "
    "outweigh the disadvantages overall, because digital "
    "storage makes services faster, easier to verify and "
    "better able to correct errors. Authorised access and "
    "accurate, current records strengthen that advantage.":
    [[("It is true", "main_clause"),
      ("that large databases create privacy, surveillance and "
       "security risks", "that_clause"),
      ("that individuals cannot easily control.",
       "relative_clause")],
     [("However,", "linker"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("the advantages outweigh the disadvantages overall,",
       "that_clause"),
      ("because digital storage makes services faster, easier "
       "to verify and better able to correct errors.",
       "subordinate_clause")],
     [("Authorised access and accurate, current records",
       "subject_np"),
      ("strengthen", "verb_phrase"),
      ("that advantage.", "complement")]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of the
    old part are preserved when the movable chunk survives at an
    end (round29/30_sync rebuild_part logic)."""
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
                # de93 intro2 gained a sentence: old parts 2,
                # spec parts 3; rebuild the extra part from an
                # empty old part (no movable to preserve).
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
assert d_counts["exact_rechunk_records_matched"] == 4, \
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
assert assembly_parts == 8647, dict(d_counts)
assert multi_records == 343 and multi_parts == 696, dict(d_counts)
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts),
                   ("cloze", cloze_total)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("cloze_span_boundary_reanchored") \
        or d_counts.get("cloze_nulled_span_in_word") \
        or d_counts.get("exact_rechunk_records_changed") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated") \
        or d_counts.get("counts_cloze_updated"):
    save("academic-v2.json", acad, indent=1)
print("round31_sync phase C:",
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

for (year, de, stance_id), (label, position) in \
        STANCE_ALIGN.items():
    stance = prompts[(year, de)]["stances"][stance_id]
    if stance.get("label") != label \
            or stance.get("position") != position:
        e["stance_align_mismatch"] += 1
assert (att_in, att_exp) == (2570, 670), (att_in, att_exp)
print("round31_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}")
assert not e, dict(e)
