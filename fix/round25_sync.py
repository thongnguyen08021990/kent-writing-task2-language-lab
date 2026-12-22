#!/usr/bin/env python3
"""Round-25 integrator sync: overlay (academic-v2.json) from source.

Pipeline (integrator round 25): ... round24_overlay ->
round25_source -> round25_sync -> round25_overlay -> node check.js.

Phases:
A. Source residuals the round-25 source pass left severed, fixed
   in the source records (all routes) before syncing, so the
   overlay inherits the repair instead of duplicating the defect:
   - 8 truncated cues (ending both/such/very) and 13 severed cues
     (ending across) extended rightwards in their own EN to the
     minimal complete fragment (both X and Y / across + NP head).
     Nested cues the extension swallows are dropped, mirroring
     round25_source's own extension policy (4 dropped:
     learning environment x2, school timetable, original piece),
     so rerunning round25_source afterwards is a no-op; cue
     total 25833 -> 25829.
   - 2025 de82 b2s1 structure (both routes): subject head
     "children" unmasked before finite "should" (structureCollapse
     x2); the masked run was the clause subject, not content.
   - 2026 de109 essay VI: "hoan von" (payback) for commercial
     returns corrected to the Tab2 gloss "khoan loi nhuan thu ve
     tu thuong mai" / "khong de mang lai khoan thu tai chinh"
     (vi x5, idea x1), matching round25_overlay's Tab2 fix.
B. Overlay title propagation back to source (round24 pattern):
   round25_overlay retitled 50 overlay slots (38 TITLE_EDITS + 6
   named sentences + 6 de31 branch) plus the integrator's 3 de31
   "For example," detail slots, none of which round25_source knew
   about; syncing titles from source would undo them, so they are
   first written into the corresponding source records (exact EN
   match asserted; idea prefix moves with the title).  Formula
   needs no propagation: round25_overlay made no formula edits
   (verified tab3 formula == overlay structure for every slot;
   the 482 formula/source-structure diffs are round25_source
   structure edits), so phase C syncing formula := source
   structure preserves the newer text.
C. Shared sync (round23_sync, as round24_sync wrapped it): slot
   en/vi/idea/words/structure/title/mark from source, tab3
   example_en/formula/function := en/structure/title, cloze span
   re-anchored or nulled honestly where EN changed (de82 b2s1:
   "organised" re-anchored), tab4 chains rebuilt from slot VI,
   stance position verbatim quotes updated, Tab2 usage_kind
   attestation recomputed word-boundary against synced ENs.
D. Assembly exact for the one EN-changed overlay slot (de82
   b2s1): chunk c3 text updated to the where-clause wording,
   roles/movable preserved, join asserted == example_en.  A
   corpus scan then asserts every assembly join matches its
   example_en, so a future EN change fails loudly here instead
   of silently shipping a stale assembly.

Idempotent: every write is set-to-value; a second run reports
zero changes in A/B/D and zero sync counts in C.  No commit.
"""
import collections
import importlib.util
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location(
    "round25_overlay", FIX / "round25_overlay.py")
_r25o = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_r25o)  # TITLE_EDITS etc.; no writes

counts = collections.Counter()


def bump(k, n=1):
    counts[k] += n


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


def all_records(data):
    """Yield every record dict with en/vi/idea, any nesting."""
    if isinstance(data, dict):
        if "en" in data and "vi" in data and "idea" in data:
            yield data
        for v in data.values():
            yield from all_records(v)
    elif isinstance(data, list):
        for v in data:
            yield from all_records(v)


# ---------------------------------------------------------- phase A
# (severed/truncated cue, completed cue).  Each completed cue is a
# verbatim substring of every EN that carries the old cue.
CUE_EXTENSIONS = [
    ("communicating across", "communicating across cultures"),
    ("Free access to such", "Free access to such records"),
    ("damage to the very", "damage to the very communities"),
    # Extended past "duty" through its to-complement clause;
    # stopping at "duty" leaves the complement cut off.
    ("I believe that the state has both",
     "I believe that the state has both the power and the duty "
     "to ensure citizens have a healthy diet"),
    ("families should address both",
     "families should address both the learning environment "
     "and the routines"),
    ("social attitudes developed helps people explain why current "
     "conditions differ across",
     "social attitudes developed helps people explain why current "
     "conditions differ across societies"),
    ("Exemption therefore protects both",
     "Exemption therefore protects both the pupil's confidence "
     "and the value of the school timetable"),
    ("gain access to both",
     "gain access to both the original piece and knowledge"),
    ("coordinate routes and schedules across",
     "coordinate routes and schedules across several "
     "neighbourhoods"),
    ("sense of belonging across",
     "sense of belonging across generations"),
]

DE82_STRUCTURE_OLD = (
    "I believe [nội dung] should be taught recycling and waste "
    "[nội dung] at [nội dung], where organised lessons can reach "
    "pupils from many backgrounds, reinforced by practice at "
    "[nội dung].")
DE82_STRUCTURE_NEW = (
    "I believe children should be taught recycling and waste "
    "[nội dung] at [nội dung], where organised lessons can reach "
    "pupils from many backgrounds, reinforced by practice at "
    "[nội dung].")

DE109_VI_FIXES = [
    ("Khi hoàn vốn thương mại quyết định",
     "Khi khoản lợi nhuận thu về từ thương mại quyết định"),
    ("không dễ hoàn vốn tài chính",
     "không dễ mang lại khoản thu tài chính"),
]

source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
dirty = set()

for fn, data in source.items():
    for rec in all_records(data):
        words = rec.get("words") or []
        for old, new in CUE_EXTENSIONS:
            if old in words:
                assert new in rec["en"], (fn, old, rec["en"])
                kept = []
                for w in words:
                    if w == old:
                        kept.append(new)
                    elif w.lower() in new.lower():
                        # Nested duplicate created by the extension
                        # (round25_source drops these too).
                        bump("cue_nested_dropped")
                    else:
                        kept.append(w)
                rec["words"] = kept
                words = rec["words"]
                bump("cue_extended")
                dirty.add(fn)
        if rec.get("structure") == DE82_STRUCTURE_OLD:
            assert rec["en"].startswith("I believe children should")
            rec["structure"] = DE82_STRUCTURE_NEW
            bump("de82_structure_subject_unmasked")
            dirty.add(fn)

for rec in all_records(source["2026.json"]["de109"]):
    for field in ("vi", "idea"):
        for old, new in DE109_VI_FIXES:
            if old in rec[field]:
                rec[field] = rec[field].replace(old, new)
                bump(f"de109_{field}_hoan_von_fixed")
                dirty.add("2026.json")

# ---------------------------------------------------------- phase B
acad = load("academic-v2.json")
banks = {2025: source["2025.json"], 2026: source["2026.json"]}
hand = source["handwriting.json"]


def source_record(year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return hand[side][slot["slot"]]
    sv = banks[year][de]["stances"][stance_id]
    if slot["section"] in ("intro", "conclusion"):
        return sv[slot["section"]][slot["slot"]]
    return sv[slot["section"]][slot["route"]][slot["slot"]]


def wanted_title(year, de, stance_id, slot):
    key = (year, de, stance_id, slot["slot"])
    if key in _r25o.TITLE_EDITS:
        return _r25o.TITLE_EDITS[key]
    for y, pid, prefix, _old, title, _n in \
            _r25o.SENTENCE_RETITLES:
        if (y, pid) == (year, de) \
                and slot["en"].startswith(prefix):
            return title
    if (year, de) == (2026, "de31") \
            and slot["slot"].endswith("_six_p_branch"):
        return "Cụ thể hóa"
    return None


formula_equals_overlay_structure = 0
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        tab3 = {t["slot"]: t
                for t in stance["tab3_sentence_structure"]}
        for slot in stance["slots"]:
            entry = tab3.get(slot["slot"])
            if entry is not None \
                    and entry["formula"] == slot["structure"]:
                formula_equals_overlay_structure += 1
            want = wanted_title(p["year"], p["id"], stance_id, slot)
            if want is None:
                continue
            bump("title_propagation_targets")
            rec = source_record(p["year"], p["id"], stance_id, slot)
            # Exact-sentence match: never retitle an alt-route
            # record that merely shares the slot key.
            assert rec["en"] == slot["en"], (
                p["year"], p["id"], stance_id, slot["slot"])
            if rec["title"] != want:
                old = rec["title"]
                rec["title"] = want
                if rec.get("idea", "").startswith(old + ":"):
                    rec["idea"] = want + rec["idea"][len(old):]
                    bump("title_idea_prefix_propagated")
                bump("title_propagated_to_source")
                dirty.add(f"{p['year']}.json")
counts["formula_equals_overlay_structure"] = \
    formula_equals_overlay_structure
counts["formula_propagated_to_source"] = 0

for fn in sorted(dirty):
    save(fn, source[fn], indent=2)
print("round25_sync phases A/B:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

# ---------------------------------------------------------- phase C
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# ---------------------------------------------------------- phase D
ASSEMBLY_EXACTS = {
    (2025, "de82", "view_a_stronger", "b2s1"): [
        ("c1", "subject_np", "I"),
        ("c2", "verb_phrase", "believe"),
        ("c3", "complement",
         "children should be taught recycling and waste avoidance "
         "at school, where organised lessons can reach pupils "
         "from many backgrounds,"),
        ("c4", "adverbial", "reinforced by practice at home."),
    ],
}

acad = load("academic-v2.json")
d_counts = collections.Counter()
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for t in stance["tab3_sentence_structure"]:
            key = (p["year"], p["id"], stance_id, t["slot"])
            parts = t["assembly"] if isinstance(
                t["assembly"], list) else [t["assembly"]]
            joined = " ".join(c["text"] for part in parts
                               for c in part["chunks"])
            if key in ASSEMBLY_EXACTS and joined != t["example_en"]:
                chunks = [{"id": cid, "role": role, "text": text}
                          for cid, role, text
                          in ASSEMBLY_EXACTS[key]]
                assert " ".join(c["text"] for c in chunks) \
                    == t["example_en"], key
                assert len(parts) == 1, key
                parts[0]["chunks"] = chunks
                parts[0]["precedence"] = [
                    [chunks[i]["id"], chunks[i + 1]["id"]]
                    for i in range(len(chunks) - 1)]
                t["assembly"] = parts[0]
                d_counts["assembly_exact_applied"] += 1
                joined = t["example_en"]
            d_counts["assembly_records_scanned"] += 1
            if joined != t["example_en"]:
                d_counts["assembly_join_mismatch"] += 1
assert d_counts["assembly_join_mismatch"] == 0, dict(d_counts)
if d_counts["assembly_exact_applied"]:
    save("academic-v2.json", acad, indent=1)
print("round25_sync phase D:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
