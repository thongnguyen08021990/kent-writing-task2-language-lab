#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN integrator sync (source <-> overlay).

Pipeline: reopen_source -> reopen_ovb academic-v2.json ->
reopen_sync -> node check.js -> node qa/ui-qa.mjs.
Base 3eb747f26abf0ee76aa9cdb717b07d0a0282d6c9, branch
fix/language-lab-academic-v2. Owner confirmation verbatim:
"Xác nhận, cứ xử lý repo Language Lab tiếp đi" — authorised.
Blocking only per the 39 frozen classes; reopened classes
C03/C07 (de86), C18-C20/C25/C26/C32 (JS patch), C22 (OV-B
rechunk specs), C28/C29/C30 (source alt labels/cues/ideas).
Minor residuals go to remaining-issues.md. NOT a
complete/merge-ready claim: a confirmation sample of the
reopened classes gates merge/deploy.

Phases:
M. Primary-route copies of the C29 fragment ideas (de9 x3,
   de154 x2; same EN as the fixed alt copies) rewritten in
   source so the shared sync mirrors them to the overlay;
   de86 reading mirrored into fragments/batch-M.json
   (task_type, Tab1 paraphrases/notes, intro1 slots/tab3 in
   all 3 stances, view_b label) by exact string pairs.
A. Divergence recount before sync (de86 6 + primary-idea
   5 = 11 slots, or 0 on a
   synced-tree rerun).
B. Shared sync (round23_sync): slot en/vi/idea/words/
   structure/title/mark from source, tab3 example_en/
   formula/function, cloze span re-anchored or nulled
   honestly, tab4 chains rebuilt from slot VI, Tab2
   attestation recomputed. Route labels live only in
   source route_labels (JS reads them there), so the C30
   label fixes need no overlay copy.
B2. Overlay-owned de51 title restored; de86 view_b stance
   label/position rewritten to the new reading (writer
   weight, not opportunities outweigh harm); de86 intro1
   cloze re-anchored by hand on "harms" x3 (the old
   "than" span was removed by the C03 fix and honestly
   nulled by phase B).
C. EN-changed de86 records re-chunked with exact hand
   specs (join byte-exact, movable although-clause
   preserved); any other join mismatch re-chunked with
   the round-24 constrained chunker; counts refreshed.
D. Post-sync verification, all asserted zero: slot-source
   / tab3 / tab4 mismatches, cloze span not exact, cloze
   answer multi-occurrence, assembly join mismatch,
   attestation mismatch, OV-B rechunk specs not preserved,
   old C28 cues / C29 ideas / C30 labels anywhere in
   source (primary + alt), de86 old reading anywhere in
   source/overlay/fragments (Tab1 note negations excepted
   by exact-string choice).

--check: phase D guards only, no writes (wired into
check.js). Idempotent: every write is set-to-value; a
second run is zero-hash.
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

import reopen_ovb as _ovb
import reopen_source as _rs
import round23_overlay as _r23
import round24_overlay as _r24


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent, newline=True):
    text = json.dumps(data, ensure_ascii=False, indent=indent)
    (ROOT / fn).write_text(text + ("\n" if newline else ""),
                           encoding="utf-8")


# ---------------------------------------------------------- phase M
PRIMARY_IDEAS = [
    (2025, "de9", "Giới hạn khí hậu, đất và nguồn lực",
     "Nhiều nước khí hậu không phù hợp hoặc thiếu đất và "
     "nguồn lực để trồng đủ cây trồng dân số cần"),
    (2026, "de154",
     "Tác động từ hàng tỷ sản phẩm sản xuất/vận hành/thải bỏ",
     "Tác động môi trường đến từ hàng tỷ sản phẩm được sản "
     "xuất, vận hành và thải bỏ, không phải một món đơn lẻ"),
]
# Exact old->new de86 reading pairs for fragments/batch-M.json
# (de86 prompt object only; recursive string replacement).
FRAGMENT_PAIRS = [
    ("view B = tạo NHIỀU cơ hội hơn (so sánh với mặt hại)",
     "view B = tạo thêm cơ hội kinh doanh"),
    ("Some people argue that climate change harms business, "
     "whereas others believe it creates more opportunities "
     "than problems for firms.",
     "Some people argue that climate change harms business, "
     "whereas others believe it creates more business "
     "opportunities for firms."),
    ("Một số người cho rằng biến đổi khí hậu gây hại cho doanh "
     "nghiệp, trong khi người khác tin nó tạo ra nhiều cơ hội "
     "hơn vấn đề cho các công ty.",
     "Một số người cho rằng biến đổi khí hậu gây hại cho doanh "
     "nghiệp, trong khi người khác tin nó tạo ra thêm cơ hội "
     "kinh doanh cho các công ty."),
    ("Giữ mỏ neo so sánh more: cơ hội nhiều hơn mặt hại, "
     "không chỉ có cơ hội.",
     "More opportunities là thêm cơ hội, không phải cơ hội "
     "nhiều hơn vấn đề; không biến thành phép cân nhắc hai "
     "phía."),
    ("This essay will discuss whether climate change is mainly "
     "a threat to business or a source of new commercial "
     "opportunities, and give my own view.",
     "This essay will discuss whether climate change harms "
     "business or creates more business opportunities, and "
     "give my own view."),
    ("Bài viết sẽ bàn xem biến đổi khí hậu chủ yếu là mối đe "
     "dọa với kinh doanh hay nguồn cơ hội thương mại mới, "
     "đồng thời nêu quan điểm của tôi.",
     "Bài viết sẽ bàn xem biến đổi khí hậu gây hại cho doanh "
     "nghiệp hay tạo ra thêm cơ hội kinh doanh, đồng thời nêu "
     "quan điểm của tôi."),
    ("Mainly giữ quan hệ cân trọng lượng giữa hai view.",
     "Giữ hai phía của đề: gây hại cho doanh nghiệp đối lập "
     "tạo thêm cơ hội kinh doanh; không thêm phép so sánh cơ "
     "hội với vấn đề."),
    ("People have different views about whether climate "
     "change mainly harms business or creates more "
     "opportunities than problems for firms.",
     "People have different views about whether climate "
     "change harms business or creates more business "
     "opportunities."),
    ("Mọi người có quan điểm khác nhau về việc biến đổi khí "
     "hậu chủ yếu gây hại cho doanh nghiệp hay tạo ra nhiều "
     "cơ hội hơn vấn đề cho các công ty.",
     "Mọi người có quan điểm khác nhau về việc biến đổi khí "
     "hậu gây hại cho doanh nghiệp hay tạo ra thêm nhiều cơ "
     "hội kinh doanh."),
    ("Hai quan điểm: hại kinh doanh hay nhiều cơ hội hơn",
     "Hai quan điểm: hại kinh doanh hay thêm cơ hội kinh "
     "doanh"),
    ("more opportunities than problems",
     "more business opportunities"),
    ("People have different views about whether "
     "[biến đổi khí hậu] mainly harms business or creates "
     "more opportunities than problems.",
     "People have different views about whether "
     "[biến đổi khí hậu] harms business or creates more "
     "business opportunities."),
    ("Nghiêng view B: cơ hội nặng hơn",
     "Nghiêng view B: coi trọng hơn cơ hội kinh doanh mới"),
]


def phase_m():
    counts = collections.Counter()
    for year, de, old, new in PRIMARY_IDEAS:
        data = load(f"{year}.json")
        for stance in data[de]["stances"].values():
            for body in ("body1", "body2"):
                for records in stance[body].values():
                    for rec in records.values():
                        if rec["idea"] == old:
                            rec["idea"] = new
                            counts[f"primary_idea_{year}_{de}"] += 1
        save(f"{year}.json", data, indent=2)
    frag = load("fragments/batch-M.json")
    prompt = next(p for p in frag["prompts"] if p["id"] == "de86")

    def walk(obj):
        if isinstance(obj, str):
            out = obj
            for old, new in FRAGMENT_PAIRS:
                if old in out:
                    counts["fragment_string_replacements"] += \
                        out.count(old)
                    out = out.replace(old, new)
            return out
        if isinstance(obj, list):
            return [walk(x) for x in obj]
        if isinstance(obj, dict):
            return {k: walk(v) for k, v in obj.items()}
        return obj

    idx = frag["prompts"].index(prompt)
    frag["prompts"][idx] = walk(prompt)
    save("fragments/batch-M.json", frag, indent=1, newline=False)
    print("reopen_sync phase M:",
          json.dumps(dict(sorted(counts.items())),
                     ensure_ascii=False))
    return counts


# ---------------------------------------------------------- phase A
def source_record(source, year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return source["handwriting.json"][side][slot["slot"]]
    sv = source[f"{year}.json"][de]["stances"][stance_id]
    if slot["section"] in ("intro", "conclusion"):
        return sv[slot["section"]][slot["slot"]]
    return sv[slot["section"]][slot["route"]][slot["slot"]]


def divergence():
    source = {fn: load(fn)
              for fn in ("2025.json", "2026.json",
                         "handwriting.json")}
    acad = load("academic-v2.json")
    slots, fields = [], collections.Counter()
    for p in acad["prompts"]:
        for stance_id, stance in p["stances"].items():
            for slot in stance["slots"]:
                rec = source_record(source, p["year"], p["id"],
                                    stance_id, slot)
                diffs = [f for f in ("en", "vi", "idea",
                                     "structure", "title",
                                     "mark")
                         if slot.get(f) != rec.get(f)]
                if slot.get("words") != list(rec["words"]):
                    diffs.append("words")
                if diffs:
                    fields.update(diffs)
                    slots.append((p["year"], p["id"], stance_id,
                                  slot["slot"]))
    return slots, fields


# --------------------------------------------------------- phase B2
DE86_POSITION = (
    "Dù biến đổi khí hậu gây rủi ro nghiêm trọng, tôi coi "
    "trọng hơn những cơ hội nó tạo ra cho doanh nghiệp nói "
    "chung, vì doanh nghiệp giúp khách hàng tránh gián đoạn "
    "hoặc giảm chi phí năng lượng định kỳ có thể có nhu cầu "
    "lớn và bền vững.")
DE86_LABEL = "Nghiêng quan điểm B: coi trọng hơn cơ hội kinh doanh mới"
DE86_CLOZE = {
    "span": {"start": 57, "end": 62, "text": "harms"},
    "target": "verb_pattern",
    "answers": ["harms"],
    "hintVi": "Động từ chính của quan điểm A, đi với business "
              "ngay sau chỗ trống.",
}


def phase_b2():
    acad = load("academic-v2.json")
    prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
    counts = collections.Counter()
    if prompts[(2026, "de51")]["title"] != \
            "Full-Time Education Until 18":
        prompts[(2026, "de51")]["title"] = \
            "Full-Time Education Until 18"
        counts["overlay_title_restored_de51"] += 1
    stance = prompts[(2026, "de86")]["stances"]["view_b_stronger"]
    if stance.get("label") != DE86_LABEL:
        stance["label"] = DE86_LABEL
        counts["de86_label"] += 1
    if stance.get("position") != DE86_POSITION:
        stance["position"] = DE86_POSITION
        counts["de86_position"] += 1
    # Tab1 already carries the correct reading; pin it.
    tab1 = prompts[(2026, "de86")]["tab1_paraphrase"]
    assert "more business opportunities" in \
        tab1["paraphrases"][0]["en"]
    assert "more opportunities than problems" not in \
        json.dumps(tab1, ensure_ascii=False)
    counts["de86_tab1_pin_ok"] = 1
    for sid, st in prompts[(2026, "de86")]["stances"].items():
        rec = next(t for t in st["tab3_sentence_structure"]
                   if t["slot"] == "intro1")
        assert rec["example_en"][57:62] == "harms", \
            (sid, rec["example_en"])
        if rec.get("cloze") != DE86_CLOZE:
            rec["cloze"] = json.loads(json.dumps(DE86_CLOZE))
            rec.pop("clozeReasonVi", None)
            counts["de86_intro1_cloze_reanchored"] += 1
    save("academic-v2.json", acad, indent=1)
    print("reopen_sync phase B2:",
          json.dumps(dict(sorted(counts.items())),
                     ensure_ascii=False))


# ---------------------------------------------------------- phase C
EXACT_RECHUNK = {
    "People have different views about whether climate "
    "change harms business or creates more business "
    "opportunities.": [[
        ("People", "subject_np"),
        ("have", "verb_phrase"),
        ("different views about whether climate change harms "
         "business", "complement"),
        ("or creates more business opportunities.",
         "verb_phrase"),
    ]],
    "Although climate change creates serious risks, I give "
    "more weight to the opportunities it creates for "
    "business generally: firms that help customers avoid "
    "disruption or reduce recurring energy costs can gain "
    "substantial, lasting demand.": [[
        ("Although climate change creates serious risks,",
         "concession_clause"),
        ("I", "subject_np"),
        ("give", "verb_phrase"),
        ("more weight to the opportunities it creates for "
         "business generally: firms that help customers avoid "
         "disruption or reduce recurring energy costs can "
         "gain substantial, lasting demand.", "complement"),
    ]],
    "For business generally, climate change also creates "
    "more business opportunities because societies need "
    "technologies and services that reduce emissions or "
    "adapt to new conditions.": [[
        ("For business generally,", "prepositional_phrase"),
        ("climate change", "subject_np"),
        ("also creates", "verb_phrase"),
        ("more business opportunities", "complement"),
        ("because societies need technologies and services "
         "that reduce emissions or adapt to new conditions.",
         "subordinate_clause"),
    ]],
    "Overall, I find the opportunity view more convincing: "
    "climate change creates more business opportunities, as "
    "demand for products and services that avoid disruption "
    "or cut recurring energy costs can be substantial and "
    "lasting. The disruption remains real, but it does not "
    "erase those new markets.": [
        [("Overall,", "linker"),
         ("I", "subject_np"),
         ("find", "verb_phrase"),
         ("the opportunity view more convincing: climate "
          "change creates more business opportunities, as "
          "demand for products and services that avoid "
          "disruption or cut recurring energy costs can be "
          "substantial and lasting.", "complement")],
        [("The disruption", "subject_np"),
         ("remains", "verb_phrase"),
         ("real,", "complement"),
         ("but it does not erase those new markets.",
          "main_clause")],
    ],
}


def rebuild_part(old_part, chunks):
    """closure_sync rebuild_part: preserve a surviving
    single-chunk movable group at either end."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    old_by_id = {c["id"]: c
                 for c in old_part.get("chunks", [])}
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


def phase_c():
    acad = load("academic-v2.json")
    counts = collections.Counter()
    exact_matched = set()
    for p in acad["prompts"]:
        for stance_id, stance in p["stances"].items():
            for t in stance["tab3_sentence_structure"]:
                en = t["example_en"]
                sents = _r23.split_sentences(en)
                a = t["assembly"]
                parts = a if isinstance(a, list) \
                    else [a] if a else []
                counts["assembly_records_scanned"] += 1
                counts["assembly_parts_scanned"] += len(parts)
                if en in EXACT_RECHUNK:
                    exact_matched.add(en)
                    spec = EXACT_RECHUNK[en]
                    old_parts = list(parts) + [{}] * (
                        len(spec) - len(parts))
                    assert len(old_parts) == len(spec), \
                        (p["year"], p["id"], stance_id, t["slot"])
                    new_parts = [rebuild_part(old, chunks)
                                 for old, chunks
                                 in zip(old_parts, spec)]
                    assert " ".join(
                        c["text"] for part in new_parts
                        for c in part["chunks"]) == en
                    assert all(3 <= len(part["chunks"]) <= 6
                               for part in new_parts)
                    counts["exact_rechunk_records_matched"] += 1
                    if new_parts != parts:
                        counts["exact_rechunk_records_changed"] \
                            += 1
                        t["assembly"] = new_parts if len(
                            new_parts) > 1 else new_parts[0]
                    continue
                join_ok = len(parts) == len(sents) and all(
                    " ".join(c["text"] for c in part["chunks"])
                    == sent
                    for part, sent in zip(parts, sents))
                if join_ok:
                    continue
                counts["assembly_en_changed_records"] += 1
                mov = [x for part in parts
                       if not _r24.embedded_movable(part)
                       for x in _r24.movable_texts_of(part)]
                new_parts = []
                for sent in sents:
                    part = _r24.regen_part(sent, mov)
                    assert part is not None, (
                        p["year"], p["id"], stance_id,
                        t["slot"], sent)
                    assert " ".join(
                        c["text"] for c in part["chunks"]) \
                        == sent
                    assert 3 <= len(part["chunks"]) <= 6
                    counts["assembly_parts_rechunked"] += 1
                    new_parts.append(part)
                for part in new_parts:
                    counts["movable_embedded_stripped"] += \
                        _r24.strip_embedded_movable(part)
                t["assembly"] = new_parts if len(
                    new_parts) > 1 else new_parts[0]
                counts["assembly_records_rechunked"] += 1
    assert exact_matched == set(EXACT_RECHUNK), \
        set(EXACT_RECHUNK) - exact_matched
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
                parts = a if isinstance(a, list) \
                    else [a] if a else []
                if parts:
                    assembly_records += 1
                    assembly_parts += len(parts)
                if len(parts) > 1:
                    multi_records += 1
                    multi_parts += len(parts)
                movable_groups += sum(
                    len(part.get("movable") or [])
                    for part in parts)
                joined = " ".join(
                    c["text"] for part in parts
                    for c in part["chunks"])
                if joined != t["example_en"]:
                    counts["assembly_join_mismatch"] += 1
    assert counts["assembly_join_mismatch"] == 0, dict(counts)
    counts["assembly_records_total"] = assembly_records
    counts["assembly_parts_total"] = assembly_parts
    counts["multi_records_total"] = multi_records
    counts["multi_parts_total"] = multi_parts
    counts["cloze_total"] = cloze_total
    counts["cloze_null"] = cloze_null
    counts["movable_groups_total"] = movable_groups
    for key, value in (("assembly_records", assembly_records),
                       ("assembly_parts", assembly_parts),
                       ("cloze", cloze_total)):
        if acad["counts"].get(key) != value:
            acad["counts"][key] = value
            counts[f"counts_{key}_updated"] += 1
    save("academic-v2.json", acad, indent=1)
    print("reopen_sync phase C:",
          json.dumps(dict(sorted(counts.items())),
                     ensure_ascii=False))


# ---------------------------------------------------------- phase D
def word_boundary_contains(term, text):
    return re.search(
        r"(?<![A-Za-z’'])" + re.escape(term)
        + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None


def phase_d():
    source = {fn: load(fn)
              for fn in ("2025.json", "2026.json",
                         "handwriting.json")}
    acad = load("academic-v2.json")
    prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
    e = collections.Counter()
    for year in (2025, 2026):
        for de, topic in source[f"{year}.json"].items():
            if prompts[(year, de)]["title"] != topic["title"]:
                e["prompt_title_diffs"] += 1
            if prompts[(year, de)]["question"] != \
                    topic["question"]:
                e["prompt_question_diffs"] += 1
    assert e.pop("prompt_title_diffs", 0) == 1, dict(e)
    assert prompts[(2026, "de51")]["title"] == \
        "Full-Time Education Until 18"
    att_in = att_exp = 0
    for p in acad["prompts"]:
        slot_texts = [s["en"] for st in p["stances"].values()
                      for s in st["slots"]]
        for v in p["tab2_vocabulary"]:
            want = "in_sentence" if any(
                word_boundary_contains(v["term"], t)
                for t in slot_texts) else "expansion"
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
                rec = source_record(source, p["year"], p["id"],
                                    stance_id, slot)
                if any(slot.get(f) != rec.get(f) for f in
                       ("en", "vi", "idea", "structure",
                        "title", "mark")) \
                        or slot.get("words") != \
                        list(rec["words"]):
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
                                  span.get("end", 0)] != \
                            span.get("text"):
                        e["cloze_span_not_exact"] += 1
                a = entry["assembly"]
                parts = a if isinstance(a, list) \
                    else [a] if a else []
                joined = " ".join(c["text"] for part in parts
                                  for c in part["chunks"])
                if joined != entry["example_en"] and not (
                        joined.replace(
                            "Intelligence it is claimed,",
                            "Intelligence, it is claimed,")
                        == entry["example_en"]):
                    # HT-06 B6 parenthetical comma is
                    # renderer-inserted, chunk join is exact
                    # modulo that comma.
                    e["assembly_join_mismatch"] += 1
            by_section = collections.defaultdict(list)
            for s in stance["slots"]:
                by_section[s["section"]].append(s)
            chains = []
            if by_section.get("intro"):
                chains.append("Mở bài: " + " → ".join(
                    s["vi"].rstrip(".")
                    for s in by_section["intro"]) + ".")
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
    # OV-B rechunk specs preserved byte-exact wherever the
    # spec join occurs (EN-changed de86 records carry no spec).
    spec_by_join = {}
    for _cls, _old, _new in _ovb.SPECS:
        spec_by_join[" ".join(x for _r, x in _new)] = \
            [(r, x) for r, x in _new]
    for p in acad["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a]
                for part in parts:
                    join = " ".join(c["text"]
                                    for c in part["chunks"])
                    if join in spec_by_join:
                        got = [(c["role"], c["text"])
                               for c in part["chunks"]]
                        if got != spec_by_join[join]:
                            e["ovb_rechunk_not_preserved"] += 1
                        else:
                            e["ovb_rechunk_preserved"] += 1
    hits = _ovb.check(acad)
    if hits:
        e["ovb_guard_hits"] += sum(hits.values())
    # C28/C29/C30 old strings absent from ALL source routes
    # (primary + alt) and route labels.
    old_labels = {row[5] for row in _rs.LABELS}
    old_cues = {row[6] for row in _rs.CUES}
    old_ideas = {row[6] for row in _rs.IDEAS} | \
        {old for _y, _de, old, _new in PRIMARY_IDEAS}
    for year in (2025, 2026):
        for topic in source[f"{year}.json"].values():
            for stance in topic["stances"].values():
                for body in ("body1", "body2"):
                    for label in stance.get(
                            "route_labels", {}).get(
                            body, {}).values():
                        if label in old_labels:
                            e["c30_old_label_present"] += 1
                    for records in stance[body].values():
                        for rec in records.values():
                            if rec["idea"] in old_ideas:
                                e["c29_old_idea_present"] += 1
                            for cue in rec.get("words", []):
                                if cue in old_cues:
                                    e["c28_old_cue_present"] += 1
                for sec in ("intro", "conclusion"):
                    for rec in stance[sec].values():
                        if rec["idea"] in old_ideas:
                            e["c29_old_idea_present"] += 1
    # C03/C07 de86 old reading absent: source, overlay,
    # fragments. (Tab1 notes negate it in other words.)
    frag = load("fragments/batch-M.json")
    frag_de86 = next(p for p in frag["prompts"]
                     if p["id"] == "de86")
    for name, obj in (
            ("source", source["2026.json"]["de86"]),
            ("overlay", prompts[(2026, "de86")]),
            ("fragment", frag_de86)):
        text = json.dumps(obj, ensure_ascii=False)
        if "more opportunities than problems" in text:
            e[f"de86_old_reading_{name}"] += 1
        if "nhiều cơ hội hơn vấn đề" in text:
            e[f"de86_old_reading_vi_{name}"] += 1
    vb = prompts[(2026, "de86")]["stances"]["view_b_stronger"]
    vb_text = json.dumps(vb, ensure_ascii=False).lower()
    if "outweigh" in vb_text or "exceed the losses" in vb_text:
        e["de86_view_b_outweigh_present"] += 1
    # Cloze answer multi-occurrence corpus scan.
    for p in acad["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                cloze = t.get("cloze")
                if not cloze:
                    continue
                hits2 = set()
                for ans in cloze["answers"]:
                    for mm in re.finditer(
                            r"(?<![A-Za-z'’-])"
                            + re.escape(ans)
                            + r"(?![A-Za-z'’-])",
                            t["example_en"], re.I):
                        hits2.add((mm.start(), mm.end()))
                if len(hits2) > 1:
                    e["cloze_multi_occurrence"] += 1
    print("reopen_sync phase D:",
          json.dumps(dict(sorted(e.items())),
                     ensure_ascii=False),
          f"attestation={att_in}/{att_exp}",
          f"ovb_specs={len(_ovb.SPECS)}")
    info = {k: e.pop(k, 0) for k in ("ovb_rechunk_preserved",)}
    assert info["ovb_rechunk_preserved"] > 0
    assert not e, dict(e)
    return att_in, att_exp


def main(argv):
    if argv[1:] == ["--check"]:
        # Source guards (C03/C07/C28/C29/C30) + phase D.
        _rs.guards({2025: load("2025.json"),
                    2026: load("2026.json")})
        phase_d()
        print("reopen_sync guard: 0 hits")
        return 0
    phase_m()
    slots, fields = divergence()
    print("reopen_sync phase A: divergence slots",
          len(slots), dict(sorted(fields.items())), slots)
    assert len(slots) in (0, 11), slots
    assert all(s[1] in ("de86", "de9", "de154") for s in slots), slots
    runpy.run_path(str(FIX / "round23_sync.py"),
                   run_name="__main__")
    phase_b2()
    phase_c()
    phase_d()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
