#!/usr/bin/env python3
"""Round-28 integrator sync: overlay (academic-v2.json) from source.

Pipeline (integrator round 28): round28_source2025 ->
round28_source2026 -> round28_sync -> round28_overlay ->
node check.js -> node qa/ui-qa.mjs.  (Round-27 source scripts are
superseded, not rerun after round 28: a dry run of
round27_source2026 reverts the round-28 de133 prompt title, and
round27_sync's title-diff guard predates the round-28 titles.
Idempotency is proven by rerunning the round-28 pipeline itself:
every script reports zero changes on the second run.)

Fixer inputs integrated here: JS/index (movable derivation and
dead/scope-wrong movable rejection, chip typing, de108/de112
route_guidance pairing locks in index.html FORBIDDEN_COMBOS),
source2025 (VI 229 / idea 281 / words 177 / label 32 /
route_guidance 4 for de108, no EN changes), source2026 (280
changes incl. slot order 52 routes, alt S1 title qualifier 111,
prompt titles de52/de84/de133), overlay (tab1 5 paraphrases,
tab2 10 entries; titles deliberately left to this sync).

Pre-sync check state: slotSourceMismatch 269 (idea 189, vi 124,
words 108, en 6, structure 6 -- title/mark 0 because the 111
qualifier restores are alt routes with no overlay slots),
tab2PosSameTerm 2, truncatedCue 5, severedCue 3, cues 25826
(12027 + 13799) vs the round-27 guard 25900, altOrders 2008 vs
1988, headLabels Gan nghia 3226 / Tuong phan 8 vs 3227 / 7.

Phases:
A. Root fixes for the three detector classes, set-by-exact-old
   value so a rerun counts 0 already-fixed:
   - truncated/severed cues: 2025 de73 x3 copies cue "to fit in"
     (phrasal-verb particle severed from its concessive tail)
     becomes the complete "to fit in despite already owning a
     serviceable pair"; 2026 de93 intro2 x2 cues ending in
     "when" are extended through their condition clause
     ("...when information is retained on a large scale" /
     "...when access is restricted to authorised staff", second
     cues replaced with non-overlapping EN spans).  Fixed in
     source before sync so the overlay copies inherit clean cues
     (syncing first would double the counts to 10 / 6).
   - tab2PosSameTerm: "subjective experience" (2025 de98) and
     "screen time" (2026 de38) carried plain "noun phrase" while
     their other entries (2026 de130 / de133) carry
     "noun phrase [U]"; both terms are used uncountably in every
     example (no article, no plural), so the plain entries are
     unified to "noun phrase [U]" in the overlay (tab2 has no
     source copy; round23_sync preserves tab2 except attestation).
B. Verified divergence + order/guidance sync prep: profiles /
   branches recounted (2025 289/1442, 2026 339/1380), prompt
   title diffs before sync (2025 0; 2026 3 first run, 0 rerun),
   slot-source mismatches before sync (269 first run, 0 rerun),
   overlay slot-order mismatches vs source route order (17
   primary routes first run -- the other 35 of the 52 reordered
   routes are alt routes the JS reads straight from source --
   0 rerun).  Overlay slots and tab3 records are reordered to
   source order here, before the shared sync rebuilds tab4
   chains from slot order.  route_guidance coverage asserted:
   exactly de108 + de112 (2025), 4 stances each, and every route
   named in the index.html pairing locks exists in source.
   Marks are then renumbered positionally (S1..Sn in route
   order) in the 59 routes where they were not: the 52 routes
   whose illustration moved before the result kept S6/S5, 6 de23
   routes carry the illustration third with S6, and de108
   largely_disagree body2 primary duplicated S5.  The JS sorts
   entries by mark number, so without renumbering the display
   order would contradict the synced source/tab4 order and
   check.js slotOrder would flag 16 overlay stances; marks are
   positional labels, so renumbering changes no content.
C. Shared sync (round23_sync, as round24-27 wrapped it): prompt
   title/question and slot en/vi/idea/words/structure/title/mark
   from source, tab3 example_en/formula/function := en/structure/
   title, cloze span re-anchored or nulled honestly where EN
   changed (6 EN-changed overlay slots: de69 x2, de93 x4), tab4
   chains rebuilt from slot VI in the phase-B order, stance
   position verbatim quotes updated, Tab2 usage_kind attestation
   recomputed word-boundary against synced ENs.  Tab1/tab2
   content from round28_overlay is preserved, so rerunning
   round28_overlay after this sync is a no-op.
D. Assembly exact for EN-changed overlay slots (round27 phase D
   verbatim): any tab3 assembly whose per-sentence join no
   longer equals the synced example_en is re-chunked with the
   round24 constrained chunker; a corpus scan then asserts
   every assembly join matches its example_en exactly and
   refreshes the overlay counts block.
E. Post-sync verification, all asserted zero: prompt title
   diffs, slot order mismatches, slot-source mismatches,
   tab2PosSameTerm, truncated cues, severed cues (check.js
   round-17/19/21 detector logic replicated over source +
   overlay + handwriting), tab4 chains vs rebuilt chains,
   cloze spans not exact at their offsets, attestation
   mismatches.

Idempotent: every write is set-to-value; a second run reports
zero changes in A/B/D and zero sync counts in C.  No commit.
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
dirty = set()

# ---------------------------------------------------------- phase A
CUE_FIXES = [
    # (file, de, stance, section, route-or-None, slot, old, new)
    ("2025.json", "de73", "largely_disagree", "body1", "primary",
     "b1s5", ["to fit in"],
     ["to fit in despite already owning a serviceable pair"]),
    ("2025.json", "de73", "largely_agree", "body2", "primary",
     "b2s5", ["to fit in"],
     ["to fit in despite already owning a serviceable pair"]),
    ("2025.json", "de73", "completely_agree", "body1", "primary",
     "b1s5", ["to fit in"],
     ["to fit in despite already owning a serviceable pair"]),
    ("2026.json", "de93", "disadvantages_outweigh", "intro", None,
     "intro2",
     ["disadvantages outweigh those gains when",
      "retained on a large scale"],
     ["disadvantages outweigh those gains when information is "
      "retained on a large scale",
      "decisions a person cannot challenge"]),
    ("2026.json", "de93", "advantages_outweigh", "intro", None,
     "intro2",
     ["advantages outweigh the disadvantages when",
      "restricted to authorised staff"],
     ["advantages outweigh the disadvantages when access is "
      "restricted to authorised staff",
      "records are kept accurate and current"]),
]
for fn, de, stance, section, route, slot, old, new in CUE_FIXES:
    sv = source[fn][de]["stances"][stance]
    rec = sv[section][slot] if route is None \
        else sv[section][route][slot]
    for cue in new:
        assert cue in rec["en"], (fn, de, stance, slot, cue, rec["en"])
    if rec["words"] == old:
        rec["words"] = list(new)
        bump("truncated_severed_cue_fixed")
        dirty.add(fn)
    else:
        assert rec["words"] == new, (fn, de, stance, slot, rec["words"])
        bump("truncated_severed_cue_already_fixed")

for fn in sorted(dirty):
    save(fn, source[fn], indent=2)

acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
POS_FIXES = [
    # (year, de, term) plain noun phrase -> noun phrase [U],
    # matching the term's other entry (asserted below).
    (2025, "de98", "subjective experience"),
    (2026, "de38", "screen time"),
]
POS_COUNTERPARTS = [
    (2026, "de130", "subjective experience"),
    (2026, "de133", "screen time"),
]
acad_dirty = False
for year, de, term in POS_COUNTERPARTS:
    hits = [v for v in prompts[(year, de)]["tab2_vocabulary"]
            if v["term"] == term]
    assert len(hits) == 1 and hits[0]["pos"] == "noun phrase [U]", \
        (year, de, term, [h["pos"] for h in hits])
    bump("pos_counterpart_verified_u")
for year, de, term in POS_FIXES:
    hits = [v for v in prompts[(year, de)]["tab2_vocabulary"]
            if v["term"] == term]
    assert len(hits) == 1, (year, de, term, len(hits))
    if hits[0]["pos"] == "noun phrase":
        hits[0]["pos"] = "noun phrase [U]"
        bump("pos_same_term_unified_u")
        acad_dirty = True
    else:
        assert hits[0]["pos"] == "noun phrase [U]", \
            (year, de, term, hits[0]["pos"])
        bump("pos_same_term_already_unified")

# ---------------------------------------------------------- phase B
def source_record(year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return source["handwriting.json"][side][slot["slot"]]
    sv = source[f"{year}.json"][de]["stances"][stance_id]
    if slot["section"] in ("intro", "conclusion"):
        return sv[slot["section"]][slot["slot"]]
    return sv[slot["section"]][slot["route"]][slot["slot"]]


def desired_order(year, de, stance_id, stance):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return list(source["handwriting.json"][side].keys())
    sv = source[f"{year}.json"][de]["stances"][stance_id]
    order = list(sv["intro"].keys())
    for section in ("body1", "body2"):
        routes = {s["route"] for s in stance["slots"]
                  if s["section"] == section}
        assert len(routes) == 1, (year, de, stance_id, section, routes)
        order += list(sv[section][routes.pop()].keys())
    order += list(sv["conclusion"].keys())
    return order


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
assert counts["prompt_title_diffs_before_sync_2026"] in (0, 3), \
    dict(counts)

slot_mismatch_before = 0
order_mismatch_before = 0
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for slot in stance["slots"]:
            rec = source_record(p["year"], p["id"], stance_id, slot)
            if any(slot.get(f) != rec.get(f) for f in
                   ("en", "vi", "idea", "structure", "title", "mark")) \
                    or slot.get("words") != list(rec["words"]):
                slot_mismatch_before += 1
        want = desired_order(p["year"], p["id"], stance_id, stance)
        have = [s["slot"] for s in stance["slots"]]
        assert sorted(want) == sorted(have), \
            (p["year"], p["id"], stance_id, want, have)
        if want != have:
            # Count section-level mismatches (the 17 primary
            # routes), then reorder slots + tab3 to source order.
            by_section = collections.defaultdict(list)
            for s in stance["slots"]:
                by_section[s["section"]].append(s["slot"])
            want_by_section = collections.defaultdict(list)
            section_of = {s["slot"]: s["section"]
                          for s in stance["slots"]}
            for slot_id in want:
                want_by_section[section_of[slot_id]].append(slot_id)
            order_mismatch_before += sum(
                1 for sec in by_section
                if by_section[sec] != want_by_section[sec])
            rank = {slot_id: i for i, slot_id in enumerate(want)}
            stance["slots"].sort(key=lambda s: rank[s["slot"]])
            stance["tab3_sentence_structure"].sort(
                key=lambda t: rank[t["slot"]])
            bump("overlay_stances_reordered")
            acad_dirty = True
counts["slot_source_mismatch_before_sync"] = slot_mismatch_before
counts["overlay_order_section_mismatches_before_sync"] = \
    order_mismatch_before
assert slot_mismatch_before in (0, 269), dict(counts)
assert order_mismatch_before in (0, 17), dict(counts)

# route_guidance coverage + pairing-lock routes exist in source.
guidance_topics = {}
for year in (2025, 2026):
    for de, topic in source[f"{year}.json"].items():
        have = [st for st, sv in topic["stances"].items()
                if isinstance(sv.get("route_guidance"), str)
                and sv["route_guidance"].strip()]
        if have:
            guidance_topics[(year, de)] = sorted(have)
assert guidance_topics == {
    (2025, "de108"): ["completely_agree", "completely_disagree",
                      "largely_agree", "largely_disagree"],
    (2025, "de112"): ["completely_agree", "completely_disagree",
                      "largely_agree", "largely_disagree"],
}, guidance_topics
counts["route_guidance_stances_verified"] = 8
LOCK_ROUTES = {
    ("de112", "largely_agree", "body1"):
        ["g7_n15_balance_1", "g7_n15_balance_2"],
    ("de112", "largely_agree", "body2"): ["primary"],
    ("de112", "largely_disagree", "body1"):
        ["g7_n15_science_1", "g7_n15_science_2"],
    ("de112", "largely_disagree", "body2"): ["primary"],
    ("de108", "largely_agree", "body1"):
        ["g7_n28_de108_largely_agree_body1_primary",
         "g7_n28_de108_largely_agree_body1_alternative"],
    ("de108", "largely_agree", "body2"):
        ["g7_n28_de108_largely_agree_body2_primary",
         "g7_n28_de108_largely_agree_body2_alternative"],
    ("de108", "largely_disagree", "body1"):
        ["primary", "g7_n28_de108_largely_disagree_body1_alternative"],
    ("de108", "largely_disagree", "body2"):
        ["primary", "g7_n28_de108_largely_disagree_body2_alternative"],
}
for (de, stance_id, section), routes in LOCK_ROUTES.items():
    have = source["2025.json"][de]["stances"][stance_id][section]
    for route in routes:
        assert route in have, (de, stance_id, section, route)
        bump("pairing_lock_routes_verified")

counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)
if acad_dirty:
    save("academic-v2.json", acad, indent=1)
print("round28_sync phases A/B:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

# Mark renumber (see header): positional S1..Sn per route/section,
# after the divergence counts above so slot_mismatch_before_sync
# stays the pre-sync 269 on a fresh run.  Overlay marks sync in
# phase C; alt routes are read from source by the JS.
mark_counts = collections.Counter()
for fn in ("2025.json", "2026.json"):
    for topic in source[fn].values():
        for sv in topic["stances"].values():
            sections = [(sec, [sv[sec]])
                        for sec in ("intro", "conclusion")]
            sections += [(sec, list(sv[sec].values()))
                         for sec in ("body1", "body2")]
            for _sec, routes in sections:
                for slots in routes:
                    want = [f"S{i + 1}" for i in range(len(slots))]
                    have = [r["mark"] for r in slots.values()]
                    if have == want:
                        continue
                    mark_counts["mark_routes_renumbered"] += 1
                    for rec, mark in zip(slots.values(), want):
                        if rec["mark"] != mark:
                            rec["mark"] = mark
                            mark_counts["mark_records_renumbered"] += 1
                    dirty.add(fn)
assert mark_counts["mark_routes_renumbered"] in (0, 59), \
    dict(mark_counts)
for fn in sorted(dirty):
    save(fn, source[fn], indent=2)
print("round28_sync mark renumber:",
      json.dumps(dict(sorted(mark_counts.items())),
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
print("round28_sync phase D:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))

# ---------------------------------------------------------- phase E
source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
e = collections.Counter()

for year in (2025, 2026):
    for de, topic in source[f"{year}.json"].items():
        if prompts[(year, de)]["title"] != topic["title"]:
            e["prompt_title_diffs"] += 1
        if prompts[(year, de)]["question"] != topic["question"]:
            e["prompt_question_diffs"] += 1

FUNC_END = set(
    ("whose the a an of to for with without and or but than as in "
     "on at by from into over under that which who whom when where "
     "while because although if so such more most less very not no "
     "their its his her our your my this these those is are was "
     "were be been being can could may might should would will do "
     "does did have has had both either neither").split())
KEEP_END = {"paying for", "depend on", "needs to have",
            "matter more", "sleep less", "share less",
            "receive less", "flown in"}
PREP_END = set(
    ("through during before between after across beyond near "
     "towards toward around among within along against upon per "
     "via of to for with without in on at by from into over under "
     "about until since despite besides except onto as "
     "than").split())
SEVERED_EXACT = {
    "that making international", "and policy", "or cinema",
    "but constant availability can displace",
    "which cultural sites require", "which evidence supports each",
    "which working conditions produced", "which models",
    "whose peer", "who cannot give", "who face long medical",
    "links makes international events"}


def scan_cues(en, words):
    low = en.lower()
    for cue in words or []:
        toks = [re.sub(r"[^a-z'-]", "", w)
                for w in cue.lower().split()]
        toks = [t for t in toks if t]
        if not toks:
            continue
        idx = low.find(cue.lower())
        after = en[idx + len(cue):] if idx >= 0 else ""
        if toks[-1] in FUNC_END and cue.lower() not in KEEP_END \
                and re.match(r"\s+[A-Za-z]", after):
            e["truncated_cue"] += 1
        sev_toks = re.findall(r"[a-z][a-z'-]*", cue.lower())
        if cue in SEVERED_EXACT:
            e["severed_cue"] += 1
        if sev_toks and sev_toks[-1] in PREP_END \
                and re.match(r"\s+[A-Za-z]", after):
            e["severed_cue"] += 1
        if sev_toks and (sev_toks[0] in ("and", "or", "but")
                         or (sev_toks[0] == "that"
                             and len(sev_toks) > 1
                             and sev_toks[1].endswith("ing"))):
            e["severed_cue"] += 1
        if sev_toks and sev_toks[-1] in ("they", "he", "she", "we",
                                         "you") and re.match(
                r"\s+(is|are|was|were|can|could|may|might|should|"
                r"would|will|has|have|had)\b", after):
            e["severed_cue"] += 1


def all_source_records():
    for year in (2025, 2026):
        for topic in source[f"{year}.json"].values():
            for sv in topic["stances"].values():
                for sec in ("intro", "conclusion"):
                    yield from sv.get(sec, {}).values()
                for sec in ("body1", "body2"):
                    for slots in sv.get(sec, {}).values():
                        yield from slots.values()
    for side in source["handwriting.json"].values():
        yield from side.values()


for rec in all_source_records():
    if isinstance(rec, dict) and rec.get("words") is not None:
        scan_cues(rec["en"], rec["words"])
for year in (2025, 2026):
    for topic in source[f"{year}.json"].values():
        for sv in topic["stances"].values():
            sections = [[sv[sec]] for sec in ("intro", "conclusion")]
            sections += [list(sv[sec].values())
                         for sec in ("body1", "body2")]
            for routes in sections:
                for slots in routes:
                    if [r["mark"] for r in slots.values()] != \
                            [f"S{i + 1}" for i in range(len(slots))]:
                        e["mark_not_positional"] += 1

pos_by_term = collections.defaultdict(set)
for p in acad["prompts"]:
    for v in p["tab2_vocabulary"]:
        pos_by_term[v["term"].lower()].add(v["pos"])
for term, labels in pos_by_term.items():
    if term != "safeguard" and len(labels) > 1 \
            and all(l.startswith("noun") for l in labels):
        e["tab2_pos_same_term"] += 1


def word_boundary_contains(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) \
        is not None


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
        want_order = desired_order(p["year"], p["id"], stance_id,
                                   stance)
        if [s["slot"] for s in stance["slots"]] != want_order:
            e["slot_order_mismatch"] += 1
        if [t["slot"] for t in stance["tab3_sentence_structure"]] \
                != want_order:
            e["tab3_order_mismatch"] += 1
        tab3 = {t["slot"]: t
                for t in stance["tab3_sentence_structure"]}
        for slot in stance["slots"]:
            scan_cues(slot["en"], slot["words"])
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

print("round28_sync phase E:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False))
assert not e, dict(e)
