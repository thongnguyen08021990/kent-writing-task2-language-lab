#!/usr/bin/env python3
"""Round-27 integrator sync: overlay (academic-v2.json) from source.

Pipeline (integrator round 27): ... round26_source2025 ->
round26_source2026 -> round26_sync -> round26_overlay ->
round27_source2025 -> round27_source2026 -> round27_sync ->
round27_overlay -> node check.js -> node qa/ui-qa.mjs.

Fixer inputs integrated here: JS (abroad / cloze mask leak 0 /
numbered chips / movable, altOrders 2000 -> 1989 in check.js),
source2025 (route labels, de69, de52 two NEW body2 routes /
10 slots, de10, de22; 2025 branches 1440 -> 1442), source2026
(de27/de114/de120/de61, 95 prompt titles rewritten, de153 b2s1
idea), overlay (tab1 48 paraphrases rewritten, tab2 36 entries).

Phases:
A. Source residual flagged by the source2026 pass: de153
   view_a_stronger body2 b2s2 idea ("Duong dai, it phuong tien,
   tuyen khong toi nha xa" -- long distance / few vehicles /
   route does not reach remote homes) contradicts its own EN/VI
   (regular route+timetable, same dependable journey, shared
   vehicles more consistent than separate family trips), exactly
   as b2s1's idea did before that pass rewrote it.  Both route
   copies (primary + alternative, identical EN/VI) get an idea
   gist matching the sentence, before sync, so the overlay
   primary slot inherits the repair.  Set-by-exact-old-value:
   a rerun counts 0.  Same phase, round26 pattern: 3 regenerated
   structures from the source2026 EN rewrites masked a frame
   element inside [noi dung] (de90 x2 participle "given" in
   "being left out or given an unfair share", de114 clause
   subject head "people are more likely"); those anchors are
   unmasked (given/people are frame, unfair/one stay masked),
   clearing check.js structureCollapse 3 -> 0.  Source scripts
   only regenerate structure for slots whose EN changed in
   that run, so the repair persists on rerun.
B. de52 new-route overlay decision, verified not assumed: the
   two new completely_disagree body2 routes
   (round27_overuse_mitigation, round27_displacement_mitigation,
   labels "Thay the 2/3") are alternative routes.  The overlay
   carries only the main route per stance/section (here body2
   g7_13_main, labelled "Chinh"), and every other alternative
   route in the corpus likewise has no overlay slots/tab3
   records: the JS overlay lookup is route-exact, so selecting
   an alt route shows the honest "chua co phan tich" notice
   instead of borrowing the main route's analysis.  Consistent
   decision: do NOT create overlay records for the 10 new alt
   slots.  This phase asserts that state (routes present with
   alt labels, 5 slots each, no overlay slot on either route,
   overlay body2 route still the main route) and recounts
   2025 profiles/branches (289 / 1442) and overlay slot/tab3
   record totals, so the check.js branch guard update to 1442
   rests on a verified count, not the fixer summary.
   Prompt-title divergence is also counted here (95 titles
   rewritten in 2026.json by round27_source2026, overlay not
   yet synced on the first run; 0 on rerun) -- phase C syncs
   them source -> overlay.
C. Shared sync (round23_sync, as round24/25/26 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly where EN changed, tab4 chains rebuilt from slot
   VI, stance position verbatim quotes updated, Tab2
   usage_kind attestation recomputed word-boundary against
   synced ENs.  Tab1 paraphrases and Tab2 vocabulary content
   from round27_overlay are preserved (only usage_kind is
   recomputed), so rerunning round27_overlay after this sync
   is a no-op.
D. Assembly exact for EN-changed overlay slots (round26
   phase D verbatim): any tab3 assembly whose per-sentence
   join no longer equals the synced example_en is re-chunked
   with the round24 constrained chunker; a corpus scan then
   asserts every assembly join matches its example_en exactly
   and refreshes the overlay counts block.

Idempotent: every write is set-to-value; a second run reports
zero changes in A/D and zero sync counts in C.  No commit.
"""
import collections
import json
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
dirty = set()

# ---------------------------------------------------------- phase A
DE153_B2S2_OLD_IDEA = "Đường dài, ít phương tiện, tuyến không tới nhà xa"
DE153_B2S2_NEW_IDEA = (
    "Lý do trực tiếp: tuyến và lịch trình đều đặn cho mọi học sinh "
    "cùng một chuyến đi đáng tin cậy mỗi ngày, xe dùng chung dùng "
    "tài xế, nhiên liệu và không gian đường nhất quán hơn những "
    "chuyến đi riêng của từng gia đình")
body2 = source["2026.json"]["de153"]["stances"]["view_a_stronger"]["body2"]
for route, slots in body2.items():
    rec = slots["b2s2"]
    assert "regular route and timetable" in rec["en"], (route, rec["en"])
    if rec["idea"] == DE153_B2S2_OLD_IDEA:
        rec["idea"] = DE153_B2S2_NEW_IDEA
        bump("de153_b2s2_idea_fixed")
        dirty.add("2026.json")
    else:
        assert rec["idea"] == DE153_B2S2_NEW_IDEA, (route, rec["idea"])
        bump("de153_b2s2_idea_already_fixed")
# b2s1 idea was rewritten by round27_source2026; verify it no
# longer carries the old contradictory gist either.
for route, slots in body2.items():
    assert "Đường dài" not in slots["b2s1"]["idea"], route
    bump("de153_b2s1_idea_verified")

STRUCTURE_UNMASKS = [
    # 2026 de90 alt detail x2: reduced participle given is frame.
    ("being left out or [nội dung] an unfair share",
     "being left out or given an [nội dung] share"),
    # 2026 de114 alt b1s2: main-clause subject head people.
    ("genuinely open, [nội dung] are more likely",
     "genuinely open, people are more likely"),
]


def all_records(data):
    if isinstance(data, dict):
        if "en" in data and "vi" in data and "idea" in data:
            yield data
        for v in data.values():
            yield from all_records(v)
    elif isinstance(data, list):
        for v in data:
            yield from all_records(v)


for fn, data in source.items():
    for rec in all_records(data):
        structure = rec.get("structure") or ""
        for old, new in STRUCTURE_UNMASKS:
            if old in structure:
                assert new.split("[")[0].strip() in rec["en"] \
                    or new in rec["en"], (fn, old, rec["en"])
                rec["structure"] = structure.replace(old, new)
                structure = rec["structure"]
                bump("structure_frame_unmasked")
                dirty.add(fn)

for fn in sorted(dirty):
    save(fn, source[fn], indent=2)

# ---------------------------------------------------------- phase B
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}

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
    title_diffs = sum(
        1 for de, topic in bank.items()
        if prompts[(year, de)]["title"] != topic["title"])
    counts[f"prompt_title_diffs_before_sync_{year}"] = title_diffs
assert counts["profiles_2025"] == 289, dict(counts)
assert counts["branches_2025"] == 1442, dict(counts)
assert counts["prompt_title_diffs_before_sync_2025"] == 0, dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] in (0, 95), \
    dict(counts)

# de52: new routes are alt; overlay stays main-route only.
de52_src = source["2025.json"]["de52"]["stances"]["completely_disagree"]
de52_ov = prompts[(2025, "de52")]["stances"]["completely_disagree"]
NEW_ROUTES = ("round27_overuse_mitigation",
              "round27_displacement_mitigation")
for route in NEW_ROUTES:
    slots = de52_src["body2"][route]
    assert len(slots) == 5, (route, sorted(slots))
    label = de52_src["route_labels"]["body2"][route]
    assert label.startswith("Thay thế"), (route, label)
    bump("de52_new_alt_routes_verified")
    counts["de52_new_alt_slots_no_overlay"] += len(slots)
overlay_routes = {(s["section"], s["route"])
                  for s in de52_ov["slots"]
                  if s["section"] in ("body1", "body2")}
assert not any(route in NEW_ROUTES for _, route in overlay_routes), \
    overlay_routes
assert ("body2", "g7_13_main") in overlay_routes, overlay_routes
counts["de52_overlay_body2_route_main_only"] = 1
counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)

# Formula needs no propagation: round27_overlay made no tab3
# edits, so phase C syncing formula := source structure is safe.
counts["formula_equals_overlay_structure"] = sum(
    1 for p in acad["prompts"] for stance in p["stances"].values()
    for slot in stance["slots"]
    for entry in stance["tab3_sentence_structure"]
    if entry["slot"] == slot["slot"]
    and entry["formula"] == slot["structure"])
print("round27_sync phases A/B:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

# ---------------------------------------------------------- phase C
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# ---------------------------------------------------------- phase D
acad = load("academic-v2.json")
d_counts = collections.Counter()
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for t in stance["tab3_sentence_structure"]:
            en = t["example_en"]
            sents = _r23.split_sentences(en)
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            d_counts["assembly_records_scanned"] += 1
            d_counts["assembly_parts_scanned"] += len(parts)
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

# Corpus assertion: every assembly join equals its example_en.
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
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated"):
    save("academic-v2.json", acad, indent=1)
print("round27_sync phase D:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
