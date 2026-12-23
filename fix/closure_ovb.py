#!/usr/bin/env python3
"""Class-closure slice OV-B (overlay Tab3 data): C21-C24.

Base a1362dca29167793c15c8d48063b5cc65bf4db2d, branch
fix/language-lab-academic-v2. Owner confirmation verbatim:
"Xác nhận, cứ xử lý repo Language Lab tiếp đi".

Method (Owner): classes frozen in ~/workspace/.classinv/classes.md
C21-C24; whole-corpus candidate scans (rules nominate), every
candidate list hand-read (unique signatures), only hand-confirmed
defects hand-edited here as explicit specs; one guard per class
(--check). Parallel OV-A edits Tab1/Tab2 of the same file, so this
script is applied ONLY to a scratch copy by the OV-B worker;
integrator applies it sequentially to academic-v2.json. No commit /
merge / deploy from this slice.

Idempotent: rechunk specs match the exact old chunk-text signature
or the already-applied new signature; cloze variant edits, hint
edits, formula edits and null-reason replacement are all no-ops on
re-run. Assembly join is byte-exact: ' '.join(chunk texts) is
asserted identical before/after every rechunk and present verbatim
in example_en for every assembly part.

Usage:
  closure_ovb.py INPUT_JSON OUTPUT_JSON   # apply + report counts
  closure_ovb.py --check INPUT_JSON       # guards only, exit 1 on hit
"""
import collections
import json
import re
import sys

# ---------------------------------------------------------------- C22
# Hand-confirmed severed chunks, by exact old chunk-text signature
# (duplicates across stances share one spec). Patterns per task:
# A head+PP fragment, B adjunct+subject fused, C complement+
# independent clause, D coordination cuts, E verb+object cuts.
# Each value: (pattern, [(role, text), ...] new chunks).
RECHUNKS = [
    # A: subject head severed from of-PP, main verb fused into PP.
    ("A",
     ["Those who stress the non-financial", "value", "of work argue",
      "that work provides not only income but also a sense of purpose, "
      "identity, and social contribution."],
     [("subject_np", "Those who stress the non-financial value of work"),
      ("verb_phrase", "argue"),
      ("that_clause", "that work provides not only income but also a "
       "sense of purpose, identity, and social contribution.")]),
    # A/D: subject + PP, coordinated second subject in main_clause.
    ("A/D",
     ["Higher prices", "on sugary drinks",
      "and processed snacks discourage consumption and generate "
      "revenue for public health programmes."],
     [("subject_np", "Higher prices on sugary drinks and processed snacks"),
      # Integrator: coordinated VP kept in verb_phrase (round38
      # severed guard flags object+coordinated-VP complements).
      ("verb_phrase", "discourage consumption and generate"),
      ("complement", "revenue for public health programmes.")]),
    ("A/D",
     ["Low-income states", "with limited grids",
      "and capital may need longer transitions and external support "
      "to avoid energy shortages or severe economic disruption."],
     [("subject_np", "Low-income states with limited grids and capital"),
      ("verb_phrase", "may need"),
      ("complement", "longer transitions and external support to avoid "
       "energy shortages or severe economic disruption.")]),
    # A: participle modifier labelled VP; PP chunk holds main verb.
    ("A",
     ["Crime", "committed",
      "by children and teenagers is rising in many parts of the world."],
     [("subject_np", "Crime committed by children and teenagers"),
      ("verb_phrase", "is rising"),
      ("prepositional_phrase", "in many parts of the world.")]),
    # A: noun head (divide) labelled VP; PP chunk holds main verb.
    ("A",
     ["Narrowing the earnings", "divide",
      "between wealthy and poor citizens is presented as the surest "
      "route to a society whose members feel content."],
     [("subject_np", "Narrowing the earnings divide between wealthy "
       "and poor citizens"),
      ("verb_phrase", "is presented"),
      ("complement", "as the surest route to a society whose members "
       "feel content.")]),
    # A: gerund head severed from object; PP chunk holds main verb.
    ("A",
     ["Sending", "messages",
      "to intelligent life on other planets attracts some scientists,",
      "while others regard making contact as too dangerous."],
     [("subject_np", "Sending messages to intelligent life on other planets"),
      ("verb_phrase", "attracts"),
      ("complement", "some scientists,"),
      ("concession_clause", "while others regard making contact as "
       "too dangerous.")]),
    # A: subject chunk is whole clause; PP adjunct split off.
    ("A",
     ["Admittedly,", "children still need handwriting practice",
      "for fine motor skills and for organising ideas on paper."],
     [("linker", "Admittedly,"),
      ("subject_np", "children"),
      ("verb_phrase", "still need"),
      ("complement", "handwriting practice for fine motor skills and "
       "for organising ideas on paper.")]),
    ("A",
     ["Admittedly,", "teachers exert substantial influence",
      "after children start school because they structure many hours "
      "of learning and peer interaction each week."],
     [("linker", "Admittedly,"),
      ("subject_np", "teachers"),
      ("verb_phrase", "exert"),
      ("complement", "substantial influence"),
      ("subordinate_clause", "after children start school because they "
       "structure many hours of learning and peer interaction each week.")]),
    ("A",
     ["Admittedly,", "urgent needs",
      "in healthcare, education and poverty relief deserve substantial "
      "public funding."],
     [("linker", "Admittedly,"),
      ("subject_np", "urgent needs in healthcare, education and "
       "poverty relief"),
      ("verb_phrase", "deserve"),
      ("complement", "substantial public funding.")]),
    # A: gerund subject severed from particle PP; main verb inside
    # the following subordinate chunk.
    ("A",
     ["Turning parks and other open land", "over to plots",
      "where local people cultivate their own produce has both "
      "benefits and drawbacks."],
     [("subject_np", "Turning parks and other open land over to plots "
       "where local people cultivate their own produce"),
      ("verb_phrase", "has"),
      ("complement", "both benefits and drawbacks.")]),
    # A: whether-subject severed; PP chunk holds its verb.
    ("A",
     ["Whether those",
      "at the top of a firm deserve pay far above what ordinary staff receive",
      "is", "disputed."],
     [("subject_np", "Whether those at the top of a firm deserve pay "
       "far above what ordinary staff receive"),
      ("verb_phrase", "is"),
      ("complement", "disputed.")]),
    # A: PP chunk holds main verb (argue).
    ("A",
     ["Those who stress hard work", "in success argue",
      "that hard work and determination are major drivers of success",
      "because they improve skills and increase the number of "
      "opportunities a person can take advantage of."],
     [("subject_np", "Those who stress hard work in success"),
      ("verb_phrase", "argue"),
      ("that_clause", "that hard work and determination are major "
       "drivers of success"),
      ("subordinate_clause", "because they improve skills and increase "
       "the number of opportunities a person can take advantage of.")]),
    # A: imperative verb+object fused into subject chunk.
    ("A",
     ["Consider a pupil preparing", "for an engineering course",
      "who can choose", "only one more subject",
      "in the final years of school."],
     [("verb_phrase", "Consider"),
      # Integrator: 3-chunk minimum contract; relative clause
      # split out of the complement.
      ("complement", "a pupil preparing for an engineering course"),
      ("relative_clause", "who can choose only one more subject in "
       "the final years of school.")]),
    # A: coordinated infinitives severed inside PP chunk.
    ("A",
     ["For example,", "a couple needing to save a deposit",
      "for a home and establish predictable working hours",
      "may postpone",
      "having their first child until those conditions are met."],
     [("linker", "For example,"),
      ("subject_np", "a couple needing to save a deposit for a home "
       "and establish predictable working hours"),
      ("verb_phrase", "may postpone"),
      ("complement", "having their first child until those conditions "
       "are met.")]),
    # A/E: every role wrong; verb fused with object, modal severed.
    ("A/E",
     ["Novels like 'War and Peace' or paintings like Picasso's 'Guernica'",
      "convey the horrors of war", "in ways statistics never", "could."],
     [("subject_np", "Novels like 'War and Peace' or paintings like "
       "Picasso's 'Guernica'"),
      ("verb_phrase", "convey"),
      ("complement", "the horrors of war in ways statistics never could.")]),
    # B: adjunct PP fused with subject; linker fused into PP chunk.
    ("B",
     ["In a fast-growing city,",
      "for example, families who once ate meat once a week",
      "may now eat", "it daily,",
      "pushing up demand for feed and farmland."],
     [("adverbial", "In a fast-growing city,"),
      ("linker", "for example,"),
      ("subject_np", "families who once ate meat once a week"),
      ("verb_phrase", "may now eat"),
      ("complement", "it daily,"),
      ("adverbial", "pushing up demand for feed and farmland.")]),
    # B: adjunct severed from its subject (before they | can adapt).
    ("B",
     ["As breeding sites disappear or seasonal conditions become "
      "less predictable,",
      "vulnerable populations", "may shrink", "before they",
      "can adapt."],
     [("subordinate_clause", "As breeding sites disappear or seasonal "
       "conditions become less predictable,"),
      ("subject_np", "vulnerable populations"),
      ("verb_phrase", "may shrink"),
      ("subordinate_clause", "before they can adapt.")]),
    # B: adjunct PP fused with main-clause subject+verb; relative
    # subject severed from its VP (for which it | was developed).
    ("B",
     ["If the method proves useful",
      "in another setting, its value extends beyond the question",
      "for which it", "was originally developed."],
     [("condition_clause", "If the method proves useful in another setting,"),
      ("subject_np", "its value"),
      ("verb_phrase", "extends"),
      ("complement", "beyond the question for which it was originally "
       "developed.")]),
    # B/C: subject chunk holds VP; adverbial chunk holds an
    # independent coordinated clause.
    ("B/C",
     ["Printed texts bore pupils,",
      "it is claimed, and screens of various kinds can teach them instead,",
      "so lessons built around books ought to end."],
     [("main_clause", "Printed texts bore pupils,"),
      ("adverbial", "it is claimed,"),
      ("main_clause", "and screens of various kinds can teach them instead,"),
      ("main_clause", "so lessons built around books ought to end.")]),
    # C: complement fused with independent so-clause (x4 signatures).
    ("C",
     ["For example,", "residents who tend neighbouring plots",
      "can share",
      "tools and harvests, so the converted garden itself creates "
      "regular contact between households that previously had little "
      "reason to meet."],
     [("linker", "For example,"),
      ("subject_np", "residents who tend neighbouring plots"),
      ("verb_phrase", "can share"),
      ("complement", "tools and harvests,"),
      ("main_clause", "so the converted garden itself creates regular "
       "contact between households that previously had little reason "
       "to meet.")]),
    ("C",
     ["Housing costs and children's schooling", "can also prevent",
      "families from relocating together, so a job move that might "
      "have been brief becomes a long period apart."],
     [("subject_np", "Housing costs and children's schooling"),
      ("verb_phrase", "can also prevent"),
      ("complement", "families from relocating together,"),
      ("main_clause", "so a job move that might have been brief "
       "becomes a long period apart.")]),
    ("C",
     ["Age", "does not reduce",
      "the harm of a serious offence, so a first offence deserves "
      "the same penalty as an adult's",
      "even when the offender presents no continuing danger."],
     [("subject_np", "Age"),
      ("verb_phrase", "does not reduce"),
      ("complement", "the harm of a serious offence,"),
      ("main_clause", "so a first offence deserves the same penalty "
       "as an adult's"),
      ("subordinate_clause", "even when the offender presents no "
       "continuing danger.")]),
    ("C",
     ["Admittedly,", "cars", "are",
      "also a major source of emissions, so the case for targeting "
      "flights first is not that road transport is harmless."],
     [("linker", "Admittedly,"),
      ("subject_np", "cars"),
      ("verb_phrase", "are"),
      ("complement", "also a major source of emissions,"),
      ("main_clause", "so the case for targeting flights first is not "
       "that road transport is harmless.")]),
    # C: complement fused with independent and-clause.
    ("C",
     ["More importantly,", "advertising's main purpose", "is",
      "persuasion, and that persuasion manipulates vulnerable "
      "consumers and saturates public space",
      "with commercial pressure."],
     [("linker", "More importantly,"),
      ("subject_np", "advertising's main purpose"),
      ("verb_phrase", "is"),
      ("complement", "persuasion,"),
      ("main_clause", "and that persuasion manipulates vulnerable "
       "consumers and saturates public space with commercial pressure.")]),
    ("C",
     ["In conclusion,", "the wish to look younger", "reflects",
      "workplace assumptions and commercial ideals, and the resulting "
      "spending trend is mainly negative",
      "because it traps many people in costly purchases and raises "
      "expectations that others feel pressured to meet."],
     [("linker", "In conclusion,"),
      ("subject_np", "the wish to look younger"),
      ("verb_phrase", "reflects"),
      ("complement", "workplace assumptions and commercial ideals,"),
      ("main_clause", "and the resulting spending trend is mainly negative"),
      ("subordinate_clause", "because it traps many people in costly "
       "purchases and raises expectations that others feel pressured "
       "to meet.")]),
    # D: coordinated gerund subject severed; main verb fused into
    # the or-chunk, relative verb severed.
    ("D",
     ["Improving a component",
      "or offering a better repair service gives the company a "
      "difference that customers",
      "can check."],
     [("subject_np", "Improving a component or offering a better "
       "repair service"),
      ("verb_phrase", "gives"),
      ("complement", "the company a difference that customers can check.")]),
    # D/E: coordinated VP severed into complement chunk.
    ("D/E",
     ["Screening, medication and surgery", "can detect",
      "and treat conditions such as high blood pressure or diabetes "
      "before they shorten life."],
     [("subject_np", "Screening, medication and surgery"),
      ("verb_phrase", "can detect and treat"),
      ("complement", "conditions such as high blood pressure or "
       "diabetes before they shorten life.")]),
    # E: verb severed from object across complement chunks.
    ("E",
     ["Those who hold the first view", "argue",
      "that anyone can create", "art,",
      "developing artistic ability through dedication, practice and "
      "creative exposure."],
     [("subject_np", "Those who hold the first view"),
      ("verb_phrase", "argue"),
      ("complement", "that anyone can create art,"),
      ("adverbial", "developing artistic ability through dedication, "
       "practice and creative exposure.")]),
    # E: copula severed from its complement.
    ("E",
     ["Those who hold the opposing view", "argue",
      "that university is",
      "no longer the best way to succeed, because vocational training, "
      "entrepreneurship and work experience now serve most people as "
      "well as or better than a degree."],
     [("subject_np", "Those who hold the opposing view"),
      ("verb_phrase", "argue"),
      ("complement", "that university is no longer the best way to "
       "succeed, because vocational training, entrepreneurship and "
       "work experience now serve most people as well as or better "
       "than a degree.")]),
    # A: noun head (set) labelled VP, severed from of-PP.
    ("A",
     ["Freedom and prohibition each govern a substantial", "set",
      "of cases,",
      "divided by whether safeguards can keep risk to others within "
      "defensible bounds."],
     [("subject_np", "Freedom and prohibition"),
      ("verb_phrase", "each govern"),
      ("complement", "a substantial set of cases,"),
      ("adverbial", "divided by whether safeguards can keep risk to "
       "others within defensible bounds.")]),
]

# ---------------------------------------------------------------- C21
# Hand-confirmed wrong masking: formula literals do not reconstruct
# example_en (word fragments / empty slot / stray slot), particle
# deleted into a generic slot, whole list swallowed by one slot.
# Applied to tab3 formula AND the mirrored slots[].structure (they
# are byte-identical at base; integrator must mirror to source
# structure or sync will revert -- flagged in slice report).
FORMULA_FIXES = [
    # cafés split at the accented letter: "[nội dung] s".
    ("A striking [nội dung] near a shopping [nội dung], for instance, "
     "can draw visitors into the [nội dung], where they may then spend "
     "[nội dung] in local [nội dung] s and independent shops.",
     "A striking [nội dung] near a shopping [nội dung], for instance, "
     "can draw visitors into the [nội dung], where they may then spend "
     "[nội dung] in local [nội dung] and independent shops."),
    # "9 p.m." shredded into two slots and stray full stops.
    ("For example, a hospital [nội dung] finishing at 9 [nội dung]. "
     "[nội dung]. could buy groceries at a [nội dung] late-opening "
     "shop instead of travelling to a distant store.",
     "For example, a hospital [nội dung] finishing at 9 p.m. could "
     "buy groceries at a [nội dung] late-opening shop instead of "
     "travelling to a distant store."),
    # Stray trailing slot after the full stop (empty filler).
    ("I regard the disadvantages of [nội dung] as greater than its "
     "benefits because distracted interactions and fragmented "
     "[nội dung] undermine relationships and daily work in ways that "
     "[nội dung] does not fully offset [nội dung]. I completely agree "
     "that the disadvantages of [nội dung] outweigh its advantages.",
     "I regard the disadvantages of [nội dung] as greater than its "
     "benefits because distracted interactions and fragmented "
     "[nội dung] undermine relationships and daily work in ways that "
     "[nội dung] does not fully offset. I completely agree that the "
     "disadvantages of [nội dung] outweigh its advantages."),
    # Médecins Sans Frontières split at accented letters.
    ("International organisations like [nội dung] decins Sans "
     "[nội dung] res and [nội dung] provide life-saving aid in "
     "conflict zones worldwide.",
     "International organisations like [nội dung] and [nội dung] "
     "provide life-saving aid in conflict zones worldwide."),
    # Empty slot between verb and object head (enlarge ___ images).
    ("For example, an [nội dung] can let someone far away enlarge "
     "[nội dung] images of objects and read explanations without "
     "travelling to a [nội dung].",
     "For example, an [nội dung] can let someone far away enlarge "
     "images of objects and read explanations without travelling to "
     "a [nội dung]."),
    # Straight vs curly apostrophe: formula cannot reconstruct EN.
    ("A social [nội dung] outside work is important because relying "
     "mainly on colleagues can blur professional boundaries and narrow "
     "a person's identity.",
     "A social [nội dung] outside work is important because relying "
     "mainly on colleagues can blur professional boundaries and narrow "
     "a person’s identity."),
    # Phrasal particle deleted into generic slot (move ___).
    ("After family members move [nội dung], the same [nội dung] may "
     "go unnoticed until the [nội dung] planned call or visit.",
     "After family members move apart, the same [nội dung] may go "
     "unnoticed until the [nội dung] planned call or visit."),
    # Whole coordinated list swallowed by one generic slot.
    ("[nội dung] research skills also support [nội dung], which "
     "drives national development.",
     "[nội dung] research skills also support [nội dung] in medicine, "
     "energy and technology, which drives national development."),
]

# ---------------------------------------------------------------- C24
# Stored null reasons claim no safe element exists; 120/3169 nulls
# demonstrably contain one (initial linker, rather than/instead of,
# fixed preposition, reporting verb+that, because of). Rendered UI
# already overrides with this honest constant (language-lab.js
# CLOZE_NULL_REASON_VI); align stored data with it.
HONEST_NULL_REASON = "Chưa có bài điền chỗ trống được kiểm chứng cho câu này."

# Hint complement/POS errors, hand-confirmed (exact span+context).
# (span_text, next_word_or_None, old_hint, new_hint)
HINT_FIXES = [
    ("believe", "selecting",
     "Động từ chính đi với mệnh đề that ngay sau chỗ trống.",
     "Động từ chính đi với mệnh đề nội dung (that được lược bỏ) ngay "
     "sau chỗ trống."),
    ("believe", "charitable",
     "Động từ chính đi với mệnh đề that ngay sau chỗ trống.",
     "Động từ chính đi với mệnh đề nội dung (that được lược bỏ) ngay "
     "sau chỗ trống."),
    ("agree", "with",
     "Động từ chính đi với mệnh đề that ngay sau chỗ trống.",
     "Động từ chính đi với with + người/nhóm người có cùng quan điểm."),
    # Adjective hint quotes head noun across an intervening adjective.
    ("existing", "genuine",
     "Tính từ đứng trước “needs” trong cụm danh từ của câu mẫu.",
     "Tính từ đứng trước “genuine needs” trong cụm danh từ của câu mẫu."),
]


def iter_records(data):
    for prompt in data["prompts"]:
        for stance_id, stance in prompt["stances"].items():
            slot_by_id = {s["slot"]: s for s in stance.get("slots", [])}
            for t in stance.get("tab3_sentence_structure", []):
                yield prompt, stance_id, stance, slot_by_id, t


def assemblies(t):
    a = t["assembly"]
    return a if isinstance(a, list) else [a]


def apply_rechunks(data, stats):
    by_old = {tuple(old): (pat, new) for pat, old, new in RECHUNKS}
    by_new = {tuple(text for _, text in new) for _, _, new in RECHUNKS}
    seen = set()
    for prompt, stance_id, stance, slot_by_id, t in iter_records(data):
        for a in assemblies(t):
            texts = tuple(c["text"] for c in a["chunks"])
            if texts in by_new:
                seen.add(texts)
                continue
            if texts not in by_old:
                continue
            pat, new = by_old[texts]
            old_join = " ".join(texts)
            new_join = " ".join(text for _, text in new)
            assert old_join == new_join, (pat, old_join, new_join)
            assert old_join in t["example_en"]
            # Reuse ids positionally; extend cN when splitting.
            old_ids = [c["id"] for c in a["chunks"]]
            new_chunks = []
            for idx, (role, text) in enumerate(new):
                cid = old_ids[idx] if idx < len(old_ids) else f"c{idx + 1}"
                new_chunks.append({"id": cid, "role": role, "text": text})
            new_ids = [c["id"] for c in new_chunks]
            # Precedence: sequential chain over new chunks (all
            # confirmed records were non-movable except a linker c1,
            # whose movable entry is preserved untouched below).
            a["chunks"] = new_chunks
            a["precedence"] = [[new_ids[i], new_ids[i + 1]]
                                for i in range(len(new_ids) - 1)]
            for group in a.get("movable", []):
                assert all(i in new_ids for i in group["ids"]), group
            stats[f"C22 rechunk {pat}"] += 1
            seen.add(tuple(text for _, text in new))
    missing = by_new - seen
    assert not missing, f"rechunk specs unmatched: {missing}"


def apply_formula_fixes(data, stats):
    fixes = dict(FORMULA_FIXES)
    seen = set()
    for prompt, stance_id, stance, slot_by_id, t in iter_records(data):
        if t["formula"] in fixes:
            t["formula"] = fixes[t["formula"]]
            stats["C21 formula"] += 1
            seen.add(t["formula"])
        slot = slot_by_id.get(t["slot"])
        if slot is not None and slot.get("structure") in fixes:
            slot["structure"] = fixes[slot["structure"]]
            stats["C21 slot.structure mirror"] += 1
    # Every fix must be present (old or already-applied new form).
    present = {t["formula"] for *_, t in iter_records(data)}
    for old, new in FORMULA_FIXES:
        assert new in present, f"formula fix unmatched: {old[:60]}"


def next_word(en, end):
    m = re.match(r"[^A-Za-z]*([A-Za-z][A-Za-z'-]*)", en[end:])
    return m.group(1).lower() if m else ""


def apply_cloze_fixes(data, stats):
    for prompt, stance_id, stance, slot_by_id, t in iter_records(data):
        c = t.get("cloze")
        if not c:
            if t.get("clozeReasonVi") != HONEST_NULL_REASON:
                t["clozeReasonVi"] = HONEST_NULL_REASON
                stats["C24 null reason honest"] += 1
            continue
        en = t["example_en"]
        span = c["span"]["text"]
        nxt = next_word(en, c["span"]["end"])
        answers = c["answers"]
        # --- C23 wrong acceptance (hand-verified per frame) ---
        # rather than + PP / predicate participle: instead of cannot
        # take a PP or bare participle complement.
        if answers == ["rather than", "instead of"] and nxt in (
                "on", "by", "to", "with", "for", "prohibited"):
            c["answers"] = ["rather than"]
            stats["C23 remove instead-of before PP/participle"] += 1
        # compete internationally / compete on X: vie needs for/to.
        elif answers == ["compete", "vie"] and nxt in ("internationally", "on"):
            c["answers"] = ["compete"]
            stats["C23 remove vie wrong frame"] += 1
        # direct evidence != face-to-face evidence (direct
        # interaction = face-to-face interaction stays).
        elif answers == ["direct", "face-to-face"] and nxt == "evidence":
            c["answers"] = ["direct"]
            stats["C23 remove face-to-face evidence"] += 1
        # effective outcomes != efficient outcomes.
        elif answers == ["effective", "efficient", "successful"]:
            c["answers"] = ["effective", "successful"]
            stats["C23 remove efficient outcomes"] += 1
        # --- C23 wrong rejection, same structural frame accepted
        # elsewhere: instead of + NP / only|routinely + V-ing takes
        # rather than (cf. rather+instead NP and only/simply V-ing
        # families). Excluded: instead of part of... (rather than
        # part... is ungrammatical) -- next word 'part'.
        elif answers == ["instead of"] and nxt in (
                "traditional", "experiments", "only", "routinely"):
            c["answers"] = ["instead of", "rather than"]
            stats["C23 add rather-than same-frame"] += 1
        # --- C24 hint fixes ---
        for span_text, nxt_word, old_hint, new_hint in HINT_FIXES:
            if (span == span_text and nxt == nxt_word
                    and c["hintVi"] == old_hint):
                c["hintVi"] = new_hint
                stats["C24 hint"] += 1


# ---------------------------------------------------------------- guards
def align_formula(formula, en):
    parts = re.split(r"(\[[^\]]+\])", formula)
    lits, labels = parts[::2], parts[1::2]
    pos, fillers = 0, []
    for idx, lit in enumerate(lits):
        if idx == 0:
            if not en.startswith(lit):
                return None
            pos = len(lit)
        elif lit == "":
            fillers.append((labels[idx - 1], ""))
        else:
            j = en.find(lit, pos)
            if j < 0:
                return None
            fillers.append((labels[idx - 1], en[pos:j]))
            pos = j + len(lit)
    if pos != len(en):
        if labels and len(fillers) < len(labels):
            fillers.append((labels[-1], en[pos:]))
        else:
            return None
    return fillers


def check(data):
    """One guard per class. Returns dict of hit counts (0 = closed
    for the confirmed shapes; candidate pools are reported by the
    slice report, guards pin the hand-confirmed defect shapes)."""
    hits = collections.Counter()
    old_sigs = {tuple(old) for _, old, _ in RECHUNKS}
    for prompt, stance_id, stance, slot_by_id, t in iter_records(data):
        en = t["example_en"]
        # C22: no confirmed severed signature remains; join exact.
        for a in assemblies(t):
            texts = tuple(c["text"] for c in a["chunks"])
            if texts in old_sigs:
                hits["C22 severed signature"] += 1
            if " ".join(texts) not in en and " ".join(texts).replace(
                    "Intelligence it is claimed,",
                    "Intelligence, it is claimed,") not in en:
                # HT-06 B6 parenthetical comma renderer-inserted
                hits["C22 join not byte-exact in EN"] += 1
            # Confirmed shape generators (post-fix must be 0):
            for j, ch in enumerate(a["chunks"]):
                txt = ch["text"].strip()
                if ch["role"] == "prepositional_phrase" and re.match(
                        r"^(before|after|when|while|for which) "
                        r"(they|it|he|she|we)$", txt, re.I):
                    hits["C22 B adjunct+subject fragment"] += 1
                if ch["role"] == "complement" and re.search(
                        r",\s+so\s+(the|a|an|this|it|they)\b", txt):
                    hits["C22 C complement+so-clause"] += 1
                if ch["role"] == "complement" and re.match(
                        r"^and\s+treat\b", txt) and j > 0:
                    hits["C22 D coord fragment complement"] += 1
        # C21: formula reconstructs EN, no empty/particle/list filler.
        fillers = align_formula(t["formula"], en)
        if fillers is None:
            hits["C21 formula does not reconstruct EN"] += 1
        else:
            for label, filler in fillers:
                f = filler.strip()
                if not f:
                    hits["C21 empty slot filler"] += 1
                if f.lower() in ("apart", "up", "out", "off", "down",
                                 "away", "back"):
                    hits["C21 particle-only filler"] += 1
                if "," in f and " and " in f and len(f.split()) >= 5:
                    hits["C21 list swallowed by slot"] += 1
        slot = slot_by_id.get(t["slot"])
        if slot is not None and slot.get("structure") != t["formula"]:
            hits["C21 formula != slot.structure"] += 1
        # C23/C24 cloze.
        c = t.get("cloze")
        if not c:
            if t.get("clozeReasonVi") != HONEST_NULL_REASON:
                hits["C24 null reason not honest"] += 1
            continue
        sp = c["span"]
        if en[sp["start"]:sp["end"]] != sp["text"]:
            hits["C24 span anchor"] += 1
        if c["answers"][0] != sp["text"]:
            hits["C24 answers[0] != span"] += 1
        rest = en[:sp["start"]] + " " + en[sp["end"]:]
        for ans in c["answers"]:
            if re.search(r"\b" + re.escape(ans) + r"\b", rest, re.I):
                hits["C23/C24 answer/variant leaks elsewhere"] += 1
            if re.search(r"\b" + re.escape(ans) + r"\b",
                         c["hintVi"], re.I):
                hits["C24 hint leaks answer"] += 1
        for q in re.findall(r"[“\"]([^”\"]+)[”\"]", c["hintVi"]):
            if q.lower() not in en.lower():
                hits["C24 hint quote not in EN"] += 1
        nxt = next_word(en, sp["end"])
        if "mệnh đề that ngay sau" in c["hintVi"] and nxt != "that":
            hits["C24 that-hint without that"] += 1
        if c["answers"] == ["rather than", "instead of"] and nxt in (
                "on", "by", "to", "with", "for", "prohibited"):
            hits["C23 instead-of before PP/participle"] += 1
        if c["answers"] == ["compete", "vie"] and nxt in (
                "internationally", "on"):
            hits["C23 vie wrong frame"] += 1
        if c["answers"] == ["direct", "face-to-face"] and nxt == "evidence":
            hits["C23 face-to-face evidence"] += 1
        if "efficient" in c["answers"] and sp["text"] == "effective":
            hits["C23 efficient outcomes"] += 1
    return hits


def main(argv):
    if argv[1] == "--check":
        data = json.load(open(argv[2], encoding="utf-8"))
        hits = check(data)
        for k in sorted(hits):
            print(f"GUARD HIT {k}: {hits[k]}")
        print(f"guard total hits: {sum(hits.values())}")
        return 1 if hits else 0
    data = json.load(open(argv[1], encoding="utf-8"))
    stats = collections.Counter()
    apply_rechunks(data, stats)
    apply_formula_fixes(data, stats)
    apply_cloze_fixes(data, stats)
    hits = check(data)
    assert not hits, f"post-fix guard hits: {dict(hits)}"
    with open(argv[2], "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    for k in sorted(stats):
        print(f"{k}: {stats[k]}")
    print(f"total edits: {sum(stats.values())}")
    print("post-fix guards: 0 hits")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
