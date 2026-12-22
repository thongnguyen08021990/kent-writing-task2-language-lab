#!/usr/bin/env python3
"""Round-26 integrator sync: overlay (academic-v2.json) from source.

Pipeline (integrator round 26): ... round25_source ->
round25_sync -> round25_overlay -> round26_source2025 ->
round26_source2026 -> round26_sync -> round26_overlay ->
node check.js.

Phases:
A. Source residuals the round-26 source passes left severed /
   collapsed, fixed in the source records (all routes) before
   syncing, so the overlay inherits the repair:
   - 1 truncated+severed cue (2026 de69 largely_disagree intro2
     "pay for rank rather than") extended rightwards in its own
     EN to the complete parallel fragment "...rather than for
     the responsibility actually carried" (also fixed at root in
     round26_source2026's words list, so in-pipeline this phase
     normally counts 0; standalone it repairs the cue).
   - 10 structureCollapse records: the regenerated structure
     masked a clause-subject head (people/children/Children x5)
     or a participle modifier (written x4, driven x1) inside
     [noi dung].  Those anchors are unmasked in the structure
     (subject head / reduced-relative participle is frame, not
     content), mirroring round25_sync's de82 repair.  Source
     scripts only regenerate structure for slots whose EN
     changed in that run, so the repair persists on rerun.
   (badFrame x2 and tab2PosVariant x2 are not data defects
   here: badFrame was a check-guard false positive on correct
   "cum danh tu chu ngu" because-subject chips, fixed in
   check.js; the POS variants were introduced by
   round26_overlay itself and are normalised there to the
   corpus POS vocabulary.)
B. Overlay title propagation back to source (round25 pattern):
   round26_overlay retitled 37 overlay slots by exact EN
   (de129/de30/de93/de94/de65/de29 function mismatches);
   syncing titles from source would undo them, so they are
   first written into the corresponding source records.
   Exact-EN match only: 2 targets (2026 de65 largely_agree
   branch/detail) whose EN round26_source2026 rewrote are
   skipped -- the branch is now a mechanism sentence already
   titled Co che, and retitling it So sanh by slot key would
   mislabel the new sentence.  Idea prefix moves with the
   title where it carries the old title.  Formula needs no
   propagation: round26_overlay made no formula edits
   (verified tab3 formula == overlay structure per slot), so
   phase C syncing formula := source structure preserves the
   newer text.
C. Shared sync (round23_sync, as round24/25 wrapped it): slot
   en/vi/idea/words/structure/title/mark from source, tab3
   example_en/formula/function := en/structure/title, cloze
   span re-anchored or nulled honestly where EN changed,
   tab4 chains rebuilt from slot VI, stance position verbatim
   quotes updated, Tab2 usage_kind attestation recomputed
   word-boundary against synced ENs.
D. Assembly exact for EN-changed overlay slots: any tab3
   assembly whose per-sentence join no longer equals the
   synced example_en (or whose part count no longer matches
   the sentence count) is re-chunked with the round24
   constrained chunker (regen_part: lowest extended-defect
   candidate, exact join, 3-6 chunks; movable chunk texts
   survive only where the exact text still sits at an end,
   embedded because/even-if movable groups stripped).  A
   corpus scan then asserts every assembly join matches its
   example_en exactly, so a future EN change fails loudly
   here instead of silently shipping a stale assembly.
   Assembly record/part counts in the overlay counts block
   are refreshed from the scan.

Idempotent: every write is set-to-value; a second run reports
zero changes in A/B/D and zero sync counts in C.  No commit.
"""
import collections
import importlib.util
import json
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent
sys.path.insert(0, str(FIX))

_spec = importlib.util.spec_from_file_location(
    "round26_overlay", FIX / "round26_overlay.py")
_r26o = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_r26o)  # TITLE_RETITLES etc.; no writes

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
# (severed/truncated cue, completed cue).  The completed cue is a
# verbatim substring of every EN that carries the old cue.
CUE_EXTENSIONS = [
    ("pay for rank rather than",
     "pay for rank rather than for the responsibility "
     "actually carried"),
]

# (masked structure fragment, unmasked fragment, records expected
# on the first run).  Each unmasked fragment is verbatim in the
# EN of every record whose structure carries the masked form.
STRUCTURE_UNMASKS = [
    # 2025 de11 disagree b1s4: reduced relative "economy driven
    # by individual initiative" -- driven is frame.
    ("more dynamic [nội dung] by individual initiative",
     "more dynamic [nội dung] driven by individual initiative", 1),
    # 2026 de7 largely_disagree intro2: what-clause subject.
    ("limits what [nội dung] can afford",
     "limits what people can afford", 1),
    # 2026 de11 largely_agree intro2: because-clause subject.
    ("because [nội dung] can access",
     "because children can access", 1),
    # 2026 de11 largely_agree b2s2 (primary + alternative):
    # sentence-initial subject head.
    ("[nội dung] can search for an [nội dung]",
     "Children can search for an [nội dung]", 2),
    # 2026 de14 largely_agree intro2/conclusion/b1s1 (x2 routes):
    # attributive participle written.
    ("Although [nội dung] documents can provide",
     "Although written documents can provide", 1),
    ("[nội dung] documents can explain",
     "Written documents can explain", 1),
    ("Admittedly, [nội dung] records can provide",
     "Admittedly, written records can provide", 2),
    # 2026 de76 largely_disagree b2 result: when-clause subject
    # (the final "their [noi dung]" object stays masked).
    ("When those [nội dung] become parents",
     "When those children become parents", 1),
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
                        bump("cue_nested_dropped")
                    else:
                        kept.append(w)
                rec["words"] = kept
                words = rec["words"]
                bump("cue_extended")
                dirty.add(fn)
        structure = rec.get("structure") or ""
        for old, new, _expected in STRUCTURE_UNMASKS:
            if old in structure:
                assert new.split("[")[0].strip() in rec["en"] \
                    or new in rec["en"], (fn, old, rec["en"])
                rec["structure"] = structure.replace(old, new)
                structure = rec["structure"]
                bump("structure_subject_participle_unmasked")
                dirty.add(fn)

# ---------------------------------------------------------- phase B
acad = load("academic-v2.json")
banks = {2025: source["2025.json"], 2026: source["2026.json"]}
hand = source["handwriting.json"]
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}


def source_record(year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return hand[side][slot["slot"]]
    sv = banks[year][de]["stances"][stance_id]
    if slot["section"] in ("intro", "conclusion"):
        return sv[slot["section"]][slot["slot"]]
    return sv[slot["section"]][slot["route"]][slot["slot"]]


formula_equals_overlay_structure = 0
for p in acad["prompts"]:
    for stance in p["stances"].values():
        tab3 = {t["slot"]: t
                for t in stance["tab3_sentence_structure"]}
        for slot in stance["slots"]:
            entry = tab3.get(slot["slot"])
            if entry is not None \
                    and entry["formula"] == slot["structure"]:
                formula_equals_overlay_structure += 1
counts["formula_equals_overlay_structure"] = \
    formula_equals_overlay_structure
counts["formula_propagated_to_source"] = 0

for year, pid, en, title, expected in _r26o.TITLE_RETITLES:
    p = prompts[(year, pid)]
    hits = 0
    for stance_id, stance in p["stances"].items():
        for slot in stance["slots"]:
            if slot["en"] != en:
                continue
            hits += 1
            bump("title_propagation_targets")
            rec = source_record(year, pid, stance_id, slot)
            # Exact-sentence match only: never retitle a record
            # whose EN the source pass rewrote (de65 largely_agree
            # branch/detail) or an alt-route record that merely
            # shares the slot key.
            if rec["en"] != en:
                bump("title_propagation_skipped_en_changed")
                continue
            if rec["title"] != title:
                old = rec["title"]
                rec["title"] = title
                if rec.get("idea", "").startswith(old + ":"):
                    rec["idea"] = title + rec["idea"][len(old):]
                    bump("title_idea_prefix_propagated")
                bump("title_propagated_to_source")
                dirty.add(f"{year}.json")
            else:
                bump("title_already_in_source")
    assert hits <= expected, (year, pid, en[:60], hits, expected)
    if hits == 0:
        bump("title_propagation_entries_missing_en")

for fn in sorted(dirty):
    save(fn, source[fn], indent=2)
print("round26_sync phases A/B:",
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
            # EN changed under the assembly: re-chunk every
            # sentence exact.  Movable texts survive only where
            # the exact chunk text still sits at an end
            # (mk_part enforces that inside regen_part).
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
print("round26_sync phase D:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
