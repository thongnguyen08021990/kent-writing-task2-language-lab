#!/usr/bin/env python3
"""Round-23 integrator sync: overlay (academic-v2.json) from source.

Pipeline (integrator round 24): ... round23_source ->
round23_sync -> round23_overlay -> round24_source ->
round24_sync -> round24_overlay -> node check.js.
This shared sync logic runs after both source rounds:
as round23_sync here and as round24_sync (wrapper) after
round24_source.

Syncs every overlay slot's en/vi/idea/words/structure/title/mark
from its corresponding source record (primary/named route slot in
2025.json/2026.json, guided slots from handwriting.json), sets the
matching tab3 entry's example_en/formula/function to the synced
en/structure/title (formula == structure invariant), rebuilds tab4
chains from the actual slot VI, and updates stance position where
it quoted a changed intro2/conclusion VI verbatim.

Preserved: tab1 paraphrases, tab2 vocabulary (except usage_kind
attestation recomputed word-boundary against the synced slot ENs),
tab3 cloze/assembly except where EN changed (cloze span re-anchored
or nulled with a reason; assembly is re-chunked by
round23_overlay, which runs after this script).

Guided divergence: handwriting is token-aligned/full-VI after
round23_source, so it wins for structure/idea/words.  The one
exception encoded here: if the handwriting negative-conclusion
idea were a truncated proper substring of the fuller overlay idea,
the overlay idea would be adopted into handwriting.  After
round23_source the handwriting idea is already the full VI (the
overlay copy differs only by an erroneous "; vì"), so no adoption
fires and the overlay syncs to the correct handwriting text.

Idempotent: every write is set-to-source-value; a second run
reports zero changes.  No commit.
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = {2025: json.loads((ROOT / "2025.json").read_text(encoding="utf-8")),
       2026: json.loads((ROOT / "2026.json").read_text(encoding="utf-8"))}
HAND = json.loads((ROOT / "handwriting.json").read_text(encoding="utf-8"))
ACAD = json.loads((ROOT / "academic-v2.json").read_text(encoding="utf-8"))

counts = collections.Counter()


def bump(k, n=1):
    counts[k] += n


def source_record(year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" else "negative"
        return HAND[side][slot["slot"]]
    sv = SRC[year][de]["stances"][stance_id]
    section = slot["section"]
    if section in ("intro", "conclusion"):
        return sv[section][slot["slot"]]
    rows = sv[section][slot["route"]]
    if slot["slot"] in rows:
        return rows[slot["slot"]]
    # Body-swap state before round24_source remaps slot keys
    # (2026 de72 view_a: b2* keys under body1): the overlay slot
    # b1* takes the record now sitting in body1 under its b2* key,
    # which is exactly the content the remap will rename to b1*.
    swapped = re.sub(r"^b[12]",
                     "b2" if slot["slot"].startswith("b1") else "b1",
                     slot["slot"])
    bump("slot_source_body_swap_key_fallback")
    return rows[swapped]


def word_boundary_contains(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None


# --- guided negative-conclusion idea: adopt fuller overlay only if
# handwriting is truncated (see header; does not fire post-source).
for p in ACAD["prompts"]:
    if (p["year"], p["id"]) != (2026, "de1"):
        continue
    ov = next(s for s in p["stances"]["guided-negative"]["slots"]
              if s["slot"] == "conclusion")
    hand = HAND["negative"]["conclusion"]
    hand_core = re.sub(r"^[^:]{1,40}:\s*", "", hand["idea"]).strip()
    ov_core = re.sub(r"^[^:]{1,40}:\s*", "", ov["idea"]).strip()
    vi_core = hand["vi"].strip().rstrip(".")
    if hand_core != vi_core and ov_core.startswith(hand_core) \
            and len(ov_core) > len(hand_core):
        hand["idea"] = ov["idea"]
        bump("guided_neg_conclusion_idea_adopted_to_handwriting")

for p in ACAD["prompts"]:
    year, de = p["year"], p["id"]
    src_prompt = SRC[year][de]
    for field in ("title", "question"):
        if p[field] != src_prompt[field]:
            p[field] = src_prompt[field]
            bump(f"prompt_{field}_synced")
    for stance_id, stance in p["stances"].items():
        tab3 = {t["slot"]: t for t in stance["tab3_sentence_structure"]}
        changed_vi = []  # (old, new) for position quoting
        for slot in stance["slots"]:
            rec = source_record(year, de, stance_id, slot)
            old_en, old_vi = slot["en"], slot["vi"]
            for field in ("en", "vi", "idea", "structure", "title",
                          "mark"):
                if slot.get(field) != rec.get(field):
                    slot[field] = rec.get(field)
                    bump(f"slot_{field}_synced")
            if slot.get("words") != list(rec["words"]):
                slot["words"] = list(rec["words"])
                bump("slot_words_synced")
            if old_vi != slot["vi"]:
                changed_vi.append((old_vi, slot["vi"]))
            entry = tab3.get(slot["slot"])
            if entry is None:
                bump("tab3_missing_entry")
                continue
            if entry["example_en"] != slot["en"]:
                entry["example_en"] = slot["en"]
                bump("tab3_example_en_synced")
            if entry["formula"] != slot["structure"]:
                entry["formula"] = slot["structure"]
                bump("tab3_formula_synced_to_structure")
            if entry["function"] != slot["title"]:
                entry["function"] = slot["title"]
                bump("tab3_function_synced")
            # Cloze preserved unless EN changed under it.
            if old_en != slot["en"] and entry.get("cloze"):
                cloze = entry["cloze"]
                span = cloze.get("span") or {}
                text = span.get("text", "")
                if slot["en"][span.get("start", 0):span.get("end", 0)] \
                        != text:
                    m = re.search(
                        r"(?<![A-Za-z’'])" + re.escape(text)
                        + r"(?![A-Za-z’'])", slot["en"]) if text else None
                    if m:
                        span["start"], span["end"] = m.start(), m.end()
                        bump("cloze_span_reanchored")
                    else:
                        entry["cloze"] = None
                        entry["clozeReasonVi"] = (
                            "Câu đã được biên tập lại nên không còn yếu "
                            "tố cấu trúc an toàn để che mà không cắt "
                            "giữa cụm cố định.")
                        bump("cloze_nulled_en_changed")
            # Cloze hint quoting a phrase the EN edit removed:
            # drop the stale quote, keep the hint type.
            if entry.get("cloze"):
                hint = entry["cloze"].get("hintVi", "")
                m = re.search(r"“([^”]+)”", hint)
                if m and m.group(1).lower() not in slot["en"].lower():
                    entry["cloze"]["hintVi"] = re.sub(
                        r"\s*đi với “[^”]+”", "", hint)
                    bump("cloze_hint_stale_quote_removed")
        # Position: replace verbatim quotes of changed VI; curated
        # summaries that do not quote the old VI are preserved.
        for old_vi, new_vi in changed_vi:
            if stance["position"] == old_vi:
                stance["position"] = new_vi
                bump("position_synced_exact")
            elif old_vi.rstrip(".") in stance["position"]:
                stance["position"] = stance["position"].replace(
                    old_vi.rstrip("."), new_vi.rstrip("."))
                bump("position_synced_quote")
        # Tab4 chains rebuilt from actual slot VI.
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
        if chains and stance["tab4_argument_chain"] != chains:
            stance["tab4_argument_chain"] = chains
            bump("tab4_chain_rebuilt")
        # Route labels live in source route_labels (JS routeMenuEntries
        # reads them there; overlay has no copy).  Verify coverage
        # for the routes the overlay actually uses.
        if not stance_id.startswith("guided-"):
            labels = SRC[year][de]["stances"][stance_id].get(
                "route_labels", {})
            for s in stance["slots"]:
                if s["section"] in ("body1", "body2"):
                    if labels.get(s["section"], {}).get(s["route"]):
                        bump("route_label_present")
                    else:
                        bump("route_label_missing_derived_by_js")
    # Tab2 attestation vs synced slot ENs, word-boundary, both ways.
    slot_texts = [s["en"] for st in p["stances"].values()
                  for s in st["slots"]]
    for v in p["tab2_vocabulary"]:
        want = "in_sentence" if any(
            word_boundary_contains(v["term"], t) for t in slot_texts) \
            else "expansion"
        if v["usage_kind"] != want:
            v["usage_kind"] = want
            bump(f"tab2_attestation_to_{want}")
        bump(f"tab2_usage_{want}")

# Counts block: cloze total after any nulling (assembly counts are
# refreshed by round23_overlay).
cloze_total = sum(
    1 for p in ACAD["prompts"] for st in p["stances"].values()
    for t in st["tab3_sentence_structure"] if t.get("cloze"))
if ACAD["counts"].get("cloze") != cloze_total:
    ACAD["counts"]["cloze"] = cloze_total
    bump("counts_cloze_updated")
counts["cloze_total"] = cloze_total

(ROOT / "academic-v2.json").write_text(
    json.dumps(ACAD, ensure_ascii=False, indent=1) + "\n",
    encoding="utf-8")
(ROOT / "handwriting.json").write_text(
    json.dumps(HAND, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
print(json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False, indent=1))
