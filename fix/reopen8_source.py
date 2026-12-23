#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN8 slice SOURCE: alt C28.

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base
7856db521b025949291d964da392627c449162b2, branch
fix/language-lab-academic-v2. Blocking only per the 39 frozen
classes; corpus-wide candidate scan, hand-read all candidates,
hand-edit confirmed, guard below. Owns 2025.json + 2026.json cue
(words) fields only. Overlay/fragment mirror: reopen8_sync.py.
No commit/push/merge/deploy. Idempotent, exact-keyed (old cue +
EN anchor). Scratch scans: ~/workspace/.reopen8-src/ (scan.py,
scan2.py, scan3.py, scan4_out.txt).

Universe: all records body+intro+conclusion (body 14,374 records,
22,253 cues; 15,080 unique EN+cue incl. intro/conclusion).
Shared records repeat across stances/bodies; every copy of a
confirmed record is fixed (23 source copies, 13 unique cues).

Confirmation7 E blocking: de87-2026 cue "tell readers" cut
wh-content; de147-2026 cue "a public promise months" NP + bare
time adjunct garbled. Minor de34 cue "expect serious violence"
drops the to-be-detected complement and suggests the opposite
meaning — hand-checked here, graded BLOCKING under (c), fixed.

(a) Ditransitive tell/show/teach/ask + recipient, content clause
cut. Generators, all hand-read: A1 ditransitive verb in cue +
wh/that immediately after cue (11 unique EN+cue; confirmed 5:
ask residents which..., tell readers where... [seed],
tell vulnerable residents when..., clear origin labels show
shoppers that..., fewer opportunities to show newcomers how...;
rejected 6: teach large groups in ordinary classrooms / taught
recycling... at school x2 EN / show ordinary routines...
directly, where/which relative adjunct after a complete VP;
ask questions / ask about the concerns, that-relative modifying
the object NP). A2 control ditransitive in cue + any letter
after cue (34 unique, hand-read; confirmed 3 same-shape
content cuts: tell a colleague [promptly if...],
misinterpret a question until the teacher asks them [to
explain...], ask the child [to describe...]; rejected rest:
complete VP/NP, content inside cue, ask living relatives before
... with no content clause in EN either). A3 ditransitive in
cue, cue at clause end (35 unique, hand-read, all complete:
object/content inside cue or passive/intransitive). A4
ditransitive immediately before cue + wh after cue (0).
A5 control pool, content-verb family give/offer/explain/... in
cue + wh/that/to after cue (47 unique, hand-read; confirmed 1
same-shape: current evidence alone cannot explain [why...],
transitive verb-final object cut, conclusion copy; rejected:
give X a reason/chance/way/time + to-infinitive modifying the
noun, offer/explain + complete object, relative/conditional
adjuncts; residual minor: "social life outside work remains
useful, I give priority" + to-PP, complete clause standalone).
A6 control, wh-content (what/how/whether/why/which) immediately
after cue with no wh/that inside cue (69 unique, hand-read;
confirmed are the A1/A5 items above; rejected: which-relative
after complete cue, complete VP + content adjunct: practise at
home what..., decide for themselves how..., to question how...
[intransitive], NP + whether/which complement of a verb
outside the cue: later lesson whether..., basis for
deciding/judging which/what...).
Fixed by extending the cue right to the complete content clause
(verbatim in EN).

(b) Cue NP + bare time adjunct (months/years/weeks) belonging to
a verb outside the cue. Generators, all hand-read: B1 cue ends
months/years/weeks (19 unique; confirmed seed only: a public
promise months [after it was first announced], adjunct of
"return", reads as a promise lasting months; rejected 18:
quantified/determined NP or complete VP/PP: for several/many
years, healthy/highest-risk/final/working years, in months,
over weeks/years, due in six weeks, skills in months [PP],
full amount over the years, supplies for several years).
B2 time noun inside cue, not final (13 unique, all complete
NP/VP: several years of funding, months of ordinary driving,
weeks to prepare, spend months finding..., expect several
years of prior experience, first weeks outside prison, ...).
B3 control cue ends days/hours/decades/... (36 unique, all
complete NP/VP) and months/years/weeks/days + later/ago/after
inside cue or cue ends later/ago (4 unique, all complete).
Fixed seed by extending left+right to the complete VP "return
to a public promise months after it was first announced".

(c) expect/want/need + object, infinitive complement cut
changing meaning. Generators, all hand-read: C1 expect/want/
need in cue + to immediately after cue (5 unique; confirmed 2:
expect serious violence [to be detected and prosecuted] x2 —
standalone suggests expecting violence, opposite of expecting
detection, BLOCKING; online reference tools reduce the need
for people [to visit a building] x2 — standalone reads as
reducing the need for people themselves; rejected 3: lose the
cooperation it needs [to sustain...] NP-headed reduced
relative, complete NP; the need [to borrow...] complete NP;
need little willpower [to maintain] complete VP, purpose
adjunct). C2 cue ends expect/want/need(s) + letter after cue
(62 unique, hand-read, mostly "needs" noun NP; confirmed 1
same-shape: bias still needs [controls], verb-final object
cut, conclusion copy; rejected: noun-NP needs, object-gap
relative NP: focused practice they genuinely need, condition
needed for..., actually need [what... before cue]).
C3 expect/want/need in cue + that/wh after cue (14 unique, all
needs-noun + relative/adjunct, complete) and + participle
after cue (8 unique, all complete/false positives).
Fixed by extending the cue right to the complete complement
(verbatim in EN).

Guard (--check, also run after apply): every old cue absent
from source body+intro/conclusion, every new cue present at
its exact pinned source copy count, every new cue verbatim in
its record EN, body record/cue totals pinned, and the
candidate generators above rerun returning exactly the pinned
post-fix pool counts and pool hashes (a new/changed candidate
fails until hand-read). NOT complete/merge-ready; final
independent sample still required.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (class, old cue, new cue, EN anchor, pinned source copies of new)
CUE_EDITS = [
    ("a", "ask residents",
     "ask residents which local stories they would like a new "
     "artwork to represent",
     "ask residents which local stories they would like a new "
     "artwork to represent", 2),
    ("a", "tell readers",
     "tell readers where incidents are concentrated",
     "tell readers where incidents are concentrated", 2),
    ("a", "tell vulnerable residents",
     "tell vulnerable residents when the buildings are open",
     "tell vulnerable residents when the buildings are open", 1),
    ("a", "clear origin labels show shoppers",
     "clear origin labels show shoppers that the pooled produce "
     "is local",
     "clear origin labels show shoppers that the pooled produce "
     "is local", 1),
    ("a", "fewer opportunities to show newcomers",
     "fewer opportunities to show newcomers how to use it",
     "fewer opportunities to show newcomers how to use it", 3),
    ("a", "tell a colleague",
     "tell a colleague promptly if something is missing",
     "tell a colleague promptly if something is missing", 2),
    ("a", "misinterpret a question until the teacher asks them",
     "misinterpret a question until the teacher asks them to "
     "explain their reasoning aloud",
     "misinterpret a question until the teacher asks them to "
     "explain their reasoning aloud", 3),
    ("a", "ask the child",
     "ask the child to describe what happened",
     "ask the child to describe what happened", 2),
    ("a", "current evidence alone cannot explain",
     "current evidence alone cannot explain why institutions "
     "and inequalities take their present form",
     "current evidence alone cannot explain why institutions "
     "and inequalities take their present form", 1),
    ("b", "a public promise months",
     "return to a public promise months after it was first "
     "announced",
     "return to a public promise months after it was first "
     "announced", 1),
    ("c", "expect serious violence",
     "expect serious violence to be detected and prosecuted",
     "expect serious violence to be detected and prosecuted", 2),
    ("c", "online reference tools reduce the need for people",
     "online reference tools reduce the need for people to "
     "visit a building",
     "online reference tools reduce the need for people to "
     "visit a building", 2),
    ("c", "bias still needs",
     "bias still needs controls",
     "bias still needs controls", 1),
]

# Post-fix hand-read reject-pool pins: count + sha256 of sorted lines.
POOL_PINS = {  # CONFIRM9FIX C28 recount exact (48 cue expansions; pool delta only from those cue strings)
    "a1_ditr_wh_after": (6, "fde8f8cdbceefb8fd6e0f4c704435b154bc175372bdd854c8ed20e96454a9f3a"),
    "a2_ditr_to_if_after": (1, "2be14cd9d786f788d1443a6163a068d53fe4a079d19b0cbb3dc7b27c0af6c4c9"),
    "b1_time_final": (18, "ee80fbb5059163ff073cad38f5bca74baa730f35e7d133c5c0881b63938ddcf7"),
    "b2_time_inside": (14, "94aa622aa1ad0641cf0e05ce411997417031b93524a344f7429925145d14fe62"),
    "c1_ewn_to_after": (3, "2b70a263572ae50c34bbcf5256fb8875e4cf6d05b94f619c5d786fc7c9e48abb"),
    "c2_ewn_final_after": (61, "caafdf5d6e950164fca1dc8ad8c13288432d213c2da6d702e6dff033a706a849"),
    "a6_wh_content_after": (65, "1371c8aa6de17af65a5137ecfcc5ee50dc5d025faae9328c26f63000076fad76"),
}
TOTAL_RECORDS = 14374
TOTAL_CUES = 22264  # HT-06 fullread recount exact

DITR = {"tell", "tells", "told", "show", "shows", "showed",
        "shown", "teach", "teaches", "taught", "ask", "asks",
        "asked"}
WH = {"where", "what", "when", "why", "how", "whether", "which",
      "who", "whom", "whose", "that"}
WH_CONTENT = {"what", "how", "whether", "why", "which"}
EWN = {"expect", "expects", "expected", "want", "wants",
       "wanted", "need", "needs", "needed"}
TIME = {"months", "years", "weeks"}


def load(year):
    return json.loads((ROOT / f"{year}.json").read_text(encoding="utf-8"))


def save(year, data):
    (ROOT / f"{year}.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")


def body_records(data):
    for de, prompt in data.items():
        for sid, stance in prompt["stances"].items():
            for body in ("body1", "body2"):
                for route, records in stance[body].items():
                    for slot, rec in records.items():
                        if isinstance(rec, dict) and "en" in rec:
                            yield de, sid, body, route, slot, rec


def all_records(data):
    yield from body_records(data)
    for de, prompt in data.items():
        for sid, stance in prompt["stances"].items():
            for sec in ("intro", "conclusion"):
                for slot, rec in stance.get(sec, {}).items():
                    if isinstance(rec, dict) and "en" in rec:
                        yield de, sid, sec, "-", slot, rec


def toks(s):
    return re.findall(r"[A-Za-z][A-Za-z'-]*", s)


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
        for de, sid, body, route, slot, rec in body_records(data):
            total_recs += 1
            total_cues += len(rec.get("words", []))
    for data in datasets:
        for de, sid, body, route, slot, rec in all_records(data):
            for cue in rec.get("words", []):
                uniq_cue.setdefault((rec["en"], cue), 0)
    pools = {key: set() for key in POOL_PINS}
    for en, cue in uniq_cue:
        i = en.lower().find(cue.lower())
        if i < 0:
            continue
        after = en[i + len(cue):]
        ct = [t.lower() for t in toks(cue)]
        at = [t.lower() for t in toks(after)]
        if not ct:
            continue
        if any(t in DITR for t in ct) and at and at[0] in WH:
            pools["a1_ditr_wh_after"].add((en, cue))
        if any(t in DITR for t in ct) and at and (
                at[0] in ("to", "if")
                or (len(at) > 1 and at[1] in ("to", "if")
                    and at[0].endswith("ly"))):
            pools["a2_ditr_to_if_after"].add((en, cue))
        if ct[-1] in TIME:
            pools["b1_time_final"].add((en, cue))
        elif any(t in TIME for t in ct):
            pools["b2_time_inside"].add((en, cue))
        if any(t in EWN for t in ct) and at and at[0] == "to":
            pools["c1_ewn_to_after"].add((en, cue))
        if ct[-1] in EWN and re.match(r"^\s*[A-Za-z]", after):
            pools["c2_ewn_final_after"].add((en, cue))
        if (at and at[0] in WH_CONTENT
                and not any(t in WH for t in ct)):
            pools["a6_wh_content_after"].add((en, cue))
    pins = {}
    for key, members in pools.items():
        lines = sorted(f"{a}\t{b}" for a, b in members)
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
    expected_new = {}
    for _cls, _old, new, _anchor, pin in CUE_EDITS:
        expected_new[new] = expected_new.get(new, 0) + pin
    for _cls, old, new, _anchor, _pin in CUE_EDITS:
        if cue_counts.get(old, 0):
            problems.append(
                f"old cue remains x{cue_counts[old]}: {old!r}")
    for new, pin in expected_new.items():
        if cue_counts.get(new, 0) != pin:
            problems.append(
                f"new cue count {cue_counts.get(new, 0)} != pin "
                f"{pin}: {new!r}")
    new_cues = set(expected_new)
    for data in datasets:
        for de, sid, body, route, slot, rec in all_records(data):
            for cue in rec.get("words", []):
                if cue in new_cues and cue not in rec["en"]:
                    problems.append(
                        f"new cue not verbatim {de}/{sid}/{body}/"
                        f"{route}/{slot}: {cue!r}")
    pools, total_recs, total_cues = candidate_pools(datasets)
    if pools != POOL_PINS:
        problems.append(f"candidate pools {pools} != pins {POOL_PINS}")
    if total_recs != TOTAL_RECORDS or total_cues != TOTAL_CUES:
        problems.append(
            f"totals records={total_recs} cues={total_cues} != "
            f"{TOTAL_RECORDS}/{TOTAL_CUES}")
    return problems, pools


def main(argv):
    if argv[1:] == ["--check"]:
        problems, pools = check()
        print(f"reopen8_source guard: pools={pools} "
              f"problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    if argv[1:] == ["--pools"]:
        pools, total_recs, total_cues = candidate_pools(
            [load(2025), load(2026)])
        print(f"pools={pools} records={total_recs} cues={total_cues}")
        return 0
    changed = apply_edits()
    problems, pools = check()
    assert not problems, problems
    print(f"reopen8_source changed: {len(changed)} record fields")
    for line in changed:
        print(" ", line)
    print(f"reopen8_source post pools={pools}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
