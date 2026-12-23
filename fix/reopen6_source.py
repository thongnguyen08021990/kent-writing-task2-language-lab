#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN6 slice SOURCE: alt+primary C28 gerund cut.

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base
3e375f4da1ebde80187122f364c442676d9759ab, branch
fix/language-lab-academic-v2. Blocking only per the 39 frozen
classes; corpus-wide candidate scan, hand-read all candidates,
hand-edit confirmed, guard below. Owns ONLY 2025.json + 2026.json
cue (words) fields. Overlay/fragment mirror: reopen6_sync.py.
No commit/push/merge/deploy. Idempotent, exact-keyed (old string +
EN anchor = completed cue verbatim in EN; exact copy counts pinned
in guard). Scratch scans: ~/workspace/.reopen6-src/ (scan.py,
scan2.py, G1/G2/G3/P1/P2/P3 pool dumps).

Universe: alt+primary body routes (14,374 records = 8,318 alt +
6,056 primary, 22,253 cues, 12,115 unique EN+cue). Shared records
repeat across stances/bodies; every copy of a confirmed record is
fixed (source copies counted per edit below; overlay/fragment
copies in sync).

Confirmation5 E blocking: de23-2026 "find a relevant section
without working" >> through every page (particle+object cut;
cue alone = without working at all, meaning distorted; reopen5
pool (c) had rejected this shape as complete verb+PP — superseded
for prep+gerund where the particle is part of the phrasal verb).
Out-of-sample minor de26-2025 primary "reduce food at nearby"
>> sites hand-checked: BLOCKING (stranded prep + attributive
modifier, head noun cut, garbled standalone), fixed.

Generators, all hand-read (unique EN+cue, alt+primary):
G1 cue ends gerund, particle/prep next in EN (58): most -ing are
nouns (funding/housing/training/teaching/understanding/screening/
monitoring/crossing/evening/warning/reading/finding/reasoning/
grieving) with PP adjunct/complement cut, cue complete; true
gerunds with object inside cue and adjunct/recipient/direction PP
cut, sense preserved (Redirecting funding >> towards, committing
spending >> across, providing housing >> for, offer screening >>
to, without cutting spending >> on, without fixing a ceiling >>
for, concentrate teaching >> on, keep paying >> for, research
teams working >> on, spends evenings worrying >> about, stop
trying >> to, losing habit of meeting >> in). Confirmed 1 (seed).
P1 (without|by|before|after|while|when|instead of|rather than|
despite|through|for|from|upon|on) + gerund at cue end, next token
exists (12): confirmed seed + "financial stability before
starting" >> a family (before+gerund, transitive object cut).
Rejected: basis for deciding/judging >> wh-clause (noun phrase
complete, gerund intransitive), break from sitting, ban on
competing, income from offending, regulations on packaging,
pay for staffing, pressure on housing, emissions from commuting
(all complete, adjunct/coordination/finite-verb continuation).
P2 cue ends gerund+particle, object next (5): confirmed
"filtering out" >> irrelevant advertising (by+gerund+particle,
object cut) and "make a housing commitment without setting
aside" >> enough money (without+gerund+particle, object cut).
Rejected: clearing up >> instead, getting up >> remains
(intransitive complete), training together (noun).
P3 (without|by|before|after) + gerund inside cue, continuation
exists (30): confirmed, same C28 shape, "human development by
performing dangerous, repetitive" >> and highly precise tasks
(modifier+head cut; primary copy of the reopen5 alt fix) and
"without pretending pollution" >> has disappeared (clause cut,
cue garbled). Rejected: object inside cue with adjunct/relative/
coordination continuation (protecting a species >> whose,
widening a road >> when, moving every item >> between,
resolving the insecurity >> that, gaining control >> over,
ranking young people >> against, exploiting concerns >> about,
cutting spending >> on, fixing a ceiling >> for, denying
families water >> for, waiting for material >> to, etc. — sense
preserved standalone).
G3 cue ends gerund, object/clause-initial next token
(determiner/wh/enough/more/...) (21 of 243 gerund-final with
other continuation; rest noun subject + finite verb/adjunct):
confirmed "cannot recycle leaves households discarding" >>
more material and "write a short message confirming" >> when
they can attend (transitive gerund/participle, object/clause
cut, incomplete predicate) + before-starting above. Rejected:
noun + relative/adjunct (training >> that, meaning >> that,
spending >> that, learning >> more), basis for deciding/judging.
Plus de26 modifier seed above. Total confirmed 9 unique cues /
18 source copies, each completed verbatim from EN (appending
particle+object / object / head noun only).

Guard (--check, also run after apply): every old cue absent from
source, every new cue present at its exact pinned source copy
count, every new cue verbatim in its record EN, record/cue
totals pinned, and the candidate generators above rerun on
alt+primary returning exactly the pinned post-fix pool counts
and pool hashes (a new/changed candidate fails until hand-read).
NOT complete/merge-ready; final independent sample still required.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (class, old cue, new cue, EN anchor, pinned source copies of new)
CUE_EDITS = [
    ("g1", "find a relevant section without working",
     "find a relevant section without working through every page",
     "find a relevant section without working through every page manually", 3),
    ("de26", "reduce food at nearby",
     "reduce food at nearby sites",
     "reduce food at nearby sites", 1),
    ("p2", "filtering out",
     "filtering out irrelevant advertising",
     "By filtering out irrelevant advertising", 2),
    ("p2", "make a housing commitment without setting aside",
     "make a housing commitment without setting aside enough money",
     "without setting aside enough money to cover", 3),
    ("p1", "financial stability before starting",
     "financial stability before starting a family",
     "financial stability before starting a family", 1),
    ("g3", "cannot recycle leaves households discarding",
     "cannot recycle leaves households discarding more material",
     "leaves households discarding more material instead", 1),
    ("g3", "write a short message confirming",
     "write a short message confirming when they can attend",
     "write a short message confirming when they can attend", 1),
    ("p3", "human development by performing dangerous, repetitive",
     "human development by performing dangerous, repetitive and highly precise tasks",
     "human development by performing dangerous, repetitive and highly precise tasks", 3),
    ("p3", "without pretending pollution",
     "without pretending pollution has disappeared",
     "without pretending pollution has disappeared", 3),
]

# Post-fix hand-read reject-pool pins (candidate generators on
# alt+primary, unique EN+cue): count + sha256 of sorted lines.
POOL_PINS = {  # HT-06 fullread recount exact after A source cue/EN edits
    "g1_gerund_particle_next": (56, "bc6aedd38a22d54af0b4e4d1a48be40d3e242f06d980e04c6d481a0da460767c"),
    "p1_prep_gerund_end": (10, "29c1a019255b981e953a078c98c03071a31f65711ffcb96336a4658f32bdb235"),
    "p2_gerund_particle_end": (4, "9d53384cad49cb19e75df96c1c8f3c33a71d87f0c2a5ae48b7fe300dc7f192b6"),
    "p3_prep_gerund_inside": (29, "5416d5f03210e75935c57f382022cad19b142251307228b0f03bc579c9b32973"),
    "g3_gerund_object_next": (20, "b7eabfcd8c9ba0ae01cae5e0243f8da834946e92cdce87081948b6d935a9e1d7"),
}
TOTAL_RECORDS = 14374
TOTAL_CUES = 22264  # HT-06 fullread recount exact

PART = {"through", "with", "for", "on", "in", "into", "over",
        "about", "across", "under", "around", "beyond", "against",
        "from", "to", "of", "up", "down", "out", "off", "away",
        "back", "ahead", "apart", "together", "aside", "forward",
        "along", "behind", "upon", "within", "between", "towards",
        "toward", "onto", "at", "by"}
OBJ_NEXT = {"a", "an", "the", "this", "that", "these", "those",
            "their", "its", "his", "her", "our", "your", "which",
            "what", "whether", "how", "why", "when", "where", "who",
            "enough", "more", "all", "any", "each", "every", "it",
            "them", "him", "us"}


def load(year):
    return json.loads((ROOT / f"{year}.json").read_text(encoding="utf-8"))


def save(year, data):
    (ROOT / f"{year}.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")


def all_records(data):
    for de, prompt in data.items():
        for sid, stance in prompt["stances"].items():
            for body in ("body1", "body2"):
                for route, records in stance[body].items():
                    for slot, rec in records.items():
                        if isinstance(rec, dict) and "en" in rec:
                            yield de, sid, body, route, slot, rec


def apply_edits():
    changed = []
    for year in (2025, 2026):
        data = load(year)
        dirty = False
        for de, sid, body, route, slot, rec in all_records(data):
            where = f"{year}/{de}/{sid}/{body}/{route}/{slot}"
            for _cls, old, new, anchor, _pin in CUE_EDITS:
                if anchor not in rec["en"]:
                    continue
                words = rec.get("words", [])
                if old in words:
                    words[words.index(old)] = new
                    rec["words"] = words
                    changed.append(f"{where}.words {old!r} -> {new!r}")
                    dirty = True
        if dirty:
            save(year, data)
    return changed


def candidate_pools(datasets):
    uniq_cue = {}
    total_recs = 0
    total_cues = 0
    for data in datasets:
        for _de, _sid, _body, _route, _slot, rec in all_records(data):
            total_recs += 1
            total_cues += len(rec.get("words", []))
            for cue in rec.get("words", []):
                uniq_cue.setdefault((rec["en"], cue), 0)
    pools = {key: set() for key in POOL_PINS}
    for en, cue in uniq_cue:
        i = en.lower().find(cue.lower())
        if i < 0:
            continue
        after = en[i + len(cue):]
        m = re.match(r"\s*([A-Za-z][A-Za-z'-]*)", after)
        nxt = m.group(1).lower() if m else ""
        toks = re.findall(r"[A-Za-z][A-Za-z'-]*", cue.lower())
        if not toks:
            continue
        last = toks[-1]
        gerund = last.endswith("ing") and len(last) > 4
        cl = cue.lower()
        if gerund and nxt in PART:
            pools["g1_gerund_particle_next"].add((en, cue))
        if (re.search(r"\b(without|by|before|after|while|when|"
                      r"instead of|rather than|despite|through|for|"
                      r"from|upon|on)\s+(\w+ly\s+)?\w+ing$", cl)
                and nxt):
            pools["p1_prep_gerund_end"].add((en, cue))
        if (re.search(r"\b\w+ing\s+(through|with|for|on|in|into|"
                      r"over|about|across|under|around|against|from|"
                      r"to|of|up|down|out|off|away|back|ahead|apart|"
                      r"together|aside|forward|along|behind|upon|at|"
                      r"by)$", cl) and nxt):
            pools["p2_gerund_particle_end"].add((en, cue))
        if re.search(r"\b(without|by|before|after)\b[^.]*\b\w+ing\b",
                     cl) and nxt:
            pools["p3_prep_gerund_inside"].add((en, cue))
        if gerund and nxt in OBJ_NEXT:
            pools["g3_gerund_object_next"].add((en, cue))
    pins = {}
    for key, members in pools.items():
        lines = sorted(f"{en}\t{cue}" for en, cue in members)
        digest = hashlib.sha256("\n".join(lines).encode()).hexdigest()
        pins[key] = (len(members), digest)
    return pins, total_recs, total_cues


def check():
    problems = []
    datasets = [load(2025), load(2026)]
    cue_counts = {}
    for data in datasets:
        for _de, _sid, _body, _route, _slot, rec in all_records(data):
            for cue in rec.get("words", []):
                cue_counts[cue] = cue_counts.get(cue, 0) + 1
    for _cls, old, new, _anchor, pin in CUE_EDITS:
        if cue_counts.get(old, 0):
            problems.append(f"old cue remains x{cue_counts[old]}: {old!r}")
        if cue_counts.get(new, 0) != pin:
            problems.append(
                f"new cue count {cue_counts.get(new, 0)} != pin {pin}: {new!r}")
    new_cues = {new for _c, _o, new, _a, _p in CUE_EDITS}
    for data in datasets:
        for de, sid, body, route, slot, rec in all_records(data):
            for cue in rec.get("words", []):
                if cue in new_cues and cue not in rec["en"]:
                    problems.append(
                        f"new cue not verbatim {de}/{sid}/{body}/{route}/{slot}: {cue!r}")
    pools, total_recs, total_cues = candidate_pools(datasets)
    if pools != POOL_PINS:
        problems.append(f"candidate pools {pools} != pins {POOL_PINS}")
    if total_recs != TOTAL_RECORDS or total_cues != TOTAL_CUES:
        problems.append(f"totals records={total_recs} cues={total_cues} "
                        f"!= {TOTAL_RECORDS}/{TOTAL_CUES}")
    return problems, pools


def main(argv):
    if argv[1:] == ["--check"]:
        problems, pools = check()
        print(f"reopen6_source guard: pools={pools} problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_edits()
    problems, pools = check()
    assert not problems, problems
    print(f"reopen6_source changed: {len(changed)} record fields")
    for line in changed:
        print(" ", line)
    print(f"reopen6_source post pools={pools}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
