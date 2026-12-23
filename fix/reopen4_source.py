#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN4 slice SOURCE: alt C28 (a/b/c).

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base
be070429b8664052c75bfc2bb1685442325804ba, branch
fix/language-lab-academic-v2. Blocking only per the 39 frozen
classes; corpus-wide candidate scan, hand-read all candidates,
hand-edit confirmed, guard below. Owns ONLY 2025.json + 2026.json
cue (words) fields. Overlay/fragment mirror: reopen4_sync.py.
No commit/push/merge/deploy. Idempotent, exact-keyed (old string +
EN anchor; exact copy counts pinned in guard). Scratch scans:
~/workspace/.reopen4-src/ (scan.py, scan2.py, counts.py + pool
dumps sub_in_last6.txt / sub_broad.txt / ing_frame.txt /
frame_any.txt).

Universe: alt = non-primary body routes (1,631 routes, 8,318
records, 11,809 cues; 7,185 unique EN+cue). Shared records repeat
across stances/bodies and into primary copies; every copy of a
confirmed record is fixed (source copies counted per edit below;
overlay/fragment copies in sync).

Confirmation3 E blocking, both confirmed in scan: de8-2025
"fall further behind as new tasks" (a), de15-2026
"leaving the first journey" (b).

(a) Cue ends as/when/while/because/if + NP subject, no verb.
(c) Cue ends mid-dependent-clause generally: subordinator
(as/when/while/because/if/although/though/since/unless/until/
whereas/whenever/where/whether/once/before/after/that/which/who/
whom/whose/how/what/why) + subject NP, verb outside cue.
Generators, all hand-read: subordinator in last 6 cue tokens
(206 unique EN+cue); broad last-subordinator tail <=9 tokens with
no auxiliary and cue not at EN end (109; tail>9 no-auxiliary = 0,
so no long-subject case escapes). Confirmed criterion: the NP
after the subordinator is subject of the verb immediately after
the cue (or the cue ends on the subordinator itself, whether),
so standalone the cue is a subject fragment / garbled. Confirmed
14 unique cues / 28 source copies incl. both seeds' class:
fall further behind as new tasks x2, Age alone does not show
whether x2, after the person x1, asking what type of design
work x1, better appreciate why apparently similar circumstances
x1, showing how competing duties x1, design before rainfall
data x2, low occupancy once visiting supporters x3, Once basic
financial needs x4 (2 alt + 2 primary copies), move vulnerable
people before roads x3, recognise experiences that a collection
x2, retain people whose decisions x2, adopt sustainable
routines before illness x2, help clinicians intervene before
preventable complications x2. Rejected: complete dependent
clauses (When a series ends; until the closing tasks are
finished; Once an opportunity exists; where a degree is not
essential...), as-frame complete (treats unkind behaviour as
normal; Custody as the default; such as lists), that/who/how/
what clauses with verb inside cue, before/after + NP that is
not subject of the following verb (Prevention before exposure;
necessity after illness; exclusion after release; establishment
... after the Second World War), comparative as...as chunk
(every bit as credible). Object-cut after a verb inside the
dependent clause was noted outside this slice's (a)/(b)/(c)
definition; integrator hand-check confirmed both named cases
blocking C28 (cue ends on transitive attract/outweigh, obligatory
object cut) and corpus scan (cue-final token + determiner/that
continuation, 226+ unique hand-read, noun+relative rejects) found
5 more of the same shape: help learners picture, equal
opportunity requires, Quieter streets inside (preposition cut),
reduce mathematics practice to add, government commission has
already fixed. Class (d) below: 7 unique cues / 15 source copies,
completed verbatim from EN; object_cut reject pool pinned.
Cues completed verbatim from EN.

(b) Cue leaving/making/keeping (+ inflected leave/make/keep/
render forms in the broad generator) + NP, adjective/adverb
complement cut. Generators, all hand-read: leaving|making|
keeping word-boundary (30 unique, incl. noun compounds
art-making / decision-making / school-leaving false hits);
leave/leaves/left/make/makes/made/keep/keeps/kept/render forms
(194 unique). Confirmed 5 unique cues / 6 source copies:
Keeping a school place (open cut) x1, leaving many applicants
(no better off than before cut) x1, leaving slower learners
(behind cut) x1, leaving the first journey (less affected cut,
seed) x1, leaving users (mentally occupied cut) x2. Rejected:
complement already inside cue (Making art compulsory; making
heavy discretionary consumption more expensive; keep its
stories and memories alive), depart/create/retain senses
(leaving an unsafe household; leaving home; make decisions;
keep promises), PP adjunct cut only (Supporters of keeping
students in school / until 18; keep additional staff / on
duty). Cues completed verbatim from EN.

Guard (--check, also run after apply): every old cue absent from
source, every new cue present at its exact pinned source copy
count, every new cue verbatim in its record EN, alt cue/record
totals pinned, and the candidate generators above rerun on alt
routes returning exactly the pinned post-fix pool counts and
pool hashes (a new/changed candidate fails until hand-read).
NOT complete/merge-ready; final independent sample still required.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (class, old cue, new cue, EN anchor, pinned source copies of new)
# adopt...develops pin 3 = 2 fixed copies + 1 pre-existing copy of
# the completed cue in a sibling record.
CUE_EDITS = [
    ("a", "fall further behind as new tasks",
     "fall further behind as new tasks depend on the same unfinished learning",
     "may fall further behind as new tasks depend on the same unfinished learning", 2),
    ("c", "Age alone does not show whether",
     "Age alone does not show whether continued schooling or supervised work-based learning will develop a particular teenager's skills",
     "Age alone does not show whether continued schooling", 2),
    ("c", "after the person",
     "long after the person who first owned it is gone",
     "alive long after the person who first owned it is gone", 1),
    ("c", "asking what type of design work",
     "asking what type of design work appeals to him",
     "before asking what type of design work appeals to him", 1),
    ("c", "better appreciate why apparently similar circumstances",
     "better appreciate why apparently similar circumstances are lived differently by different people",
     "better appreciate why apparently similar circumstances are lived", 1),
    ("c", "showing how competing duties",
     "showing how competing duties affect believable individuals",
     "by showing how competing duties affect believable individuals", 1),
    ("c", "design before rainfall data",
     "choose a flood-control design before rainfall data are complete",
     "choose a flood-control design before rainfall data are complete", 2),
    ("c", "low occupancy once visiting supporters",
     "low occupancy once visiting supporters return home",
     "may have low occupancy once visiting supporters return home", 3),
    ("c", "Once basic financial needs",
     "Once basic financial needs are met",
     "Once basic financial needs are met, a higher salary", 4),
    ("c", "move vulnerable people before roads",
     "move vulnerable people before roads become dangerous",
     "move vulnerable people before roads become dangerous", 3),
    ("c", "recognise experiences that a collection",
     "recognise experiences that a collection of prominent figures alone might overlook",
     "recognise experiences that a collection of prominent figures alone might overlook", 2),
    ("c", "retain people whose decisions",
     "retain people whose decisions create exceptional value",
     "attract and retain people whose decisions create exceptional value", 2),
    ("c", "adopt sustainable routines before illness",
     "adopt sustainable routines before illness develops",
     "adopt sustainable routines before illness develops", 3),
    ("c", "help clinicians intervene before preventable complications",
     "help clinicians intervene before preventable complications become severe",
     "help clinicians intervene before preventable complications become severe", 2),
    ("b", "Keeping a school place",
     "Keeping a school place open",
     "Keeping a school place open until 18", 1),
    ("b", "leaving many applicants",
     "leaving many applicants no better off than before",
     "leaving many applicants no better off than before", 1),
    ("b", "leaving slower learners",
     "leaving slower learners behind",
     "while leaving slower learners behind", 1),
    ("b", "leaving the first journey",
     "leaving the first journey less affected",
     "while leaving the first journey less affected", 1),
    ("b", "leaving users",
     "leaving users mentally occupied",
     "leaving users mentally occupied even during shared leisure time", 2),
    ("d", "engaging experiences that attract",
     "engaging experiences that attract a broad public audience",
     "should be engaging experiences that attract a broad public audience", 4),
    ("d", "I largely disagree that the disadvantages outweigh",
     "I largely disagree that the disadvantages outweigh the benefits",
     "I largely disagree that the disadvantages outweigh the benefits", 3),
    ("d", "help learners picture",
     "help learners picture the physical settings in which people lived in the past",
     "help learners picture the physical settings in which people lived in the past", 3),
    ("d", "equal opportunity requires",
     "equal opportunity requires that a woman who meets the full standard for a post is appointed on the same terms as a man",
     "equal opportunity requires that a woman who meets the full standard", 2),
    ("d", "Quieter streets inside",
     "Quieter streets inside the zone",
     "Quieter streets inside the zone may then coincide", 1),
    ("d", "reduce mathematics practice to add",
     "reduce mathematics practice to add a weekly financial-terms class",
     "reduce mathematics practice to add a weekly financial-terms class", 1),
    ("d", "government commission has already fixed",
     "government commission has already fixed their number, price and occupants",
     "government commission has already fixed their number, price and occupants", 1),
]

# Post-fix hand-read reject-pool pins (candidate generators on alt
# routes, unique EN+cue): count + sha256 of sorted "EN\tcue" lines.
POOL_PINS = {
    "sub_in_last6": (209, "8fcfb182f38cb3754b8e31c02532533d6bb115af73e64a91b78ff36edcf7b380"),  # REOPEN7 recount 208 (4 completed relative-NP cues enter); REOPEN8 recount 209: completed cues "return to a public promise months after it was first announced" + "tell readers where incidents are concentrated" enter, hand-read complete, completed "misinterpret a question until the teacher asks them to explain..." leaves
    "sub_broad": (93, "96eeffa05a3ba0af74085d1530206aa91edb985bd0db7dcc4d6bcc874cddbdc8"),  # REOPEN8 recount: completed until-cue leaves pool (see sub_in_last6)
    "ing_frame": (30, "75fb5429c4b6b5295c0393b14d341aed896ed081af9ac8bbf75d0f47abaff52e"),
    "frame_any": (195, "91c4b770657e862e07104552e5e5ce630d2e3903f463931e4b00bd41540b776f"),  # REOPEN7 recount: completed make-frame cues + de48 EN rewrite net +1, hand-read complete
    "object_cut": (219, "55df557589be5264d238b08311eddffe499f7f6649b9614bd9e4ad5a52adfc26"),
}
ALT_RECORDS = 8318
ALT_CUES = 11809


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


def alt_records(data):
    for item in all_records(data):
        if item[3] != "primary":
            yield item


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


SUB = {"as", "when", "while", "because", "if", "although", "though",
       "since", "unless", "until", "whereas", "whenever", "where",
       "wherever", "whether", "once", "before", "after", "that",
       "which", "who", "whom", "whose", "how", "what", "why"}
AUX = {"is", "are", "was", "were", "be", "been", "being", "am",
       "has", "have", "had", "can", "could", "will", "would",
       "may", "might", "must", "should", "do", "does", "did"}


def candidate_pools(datasets):
    uniq_cue = {}
    alt_recs = 0
    alt_cues = 0
    for data in datasets:
        for _de, _sid, _body, _route, _slot, rec in alt_records(data):
            alt_recs += 1
            alt_cues += len(rec.get("words", []))
            for cue in rec.get("words", []):
                uniq_cue.setdefault((rec["en"], cue), 0)
    pools = {key: set() for key in POOL_PINS}
    for en, cue in uniq_cue:
        i = en.lower().find(cue.lower())
        if i < 0:
            continue
        after = en[i + len(cue):]
        ct = re.findall(r"[A-Za-z']+", cue.lower())
        subs = [j for j, t in enumerate(ct) if t in SUB]
        if subs and len(ct) - subs[-1] <= 6:
            pools["sub_in_last6"].add((en, cue))
        if subs and after.strip() not in ("", "."):
            tail = ct[subs[-1] + 1:]
            if len(tail) <= 9 and not any(x in AUX for x in tail):
                pools["sub_broad"].add((en, cue))
        if re.search(r"\b(leaving|making|keeping)\b", cue.lower()):
            pools["ing_frame"].add((en, cue))
        if re.search(r"\b(leaves?|left|makes?|made|keeps?|kept|"
                     r"renders?|rendered)\b", cue.lower()):
            pools["frame_any"].add((en, cue))
        if re.match(r"(the|a|an|this|that|these|those|their|its|"
                    r"his|her|our|your|my)\b", after.strip().lower()):
            pools["object_cut"].add((en, cue))
    pins = {}
    for key, members in pools.items():
        lines = sorted(f"{en}\t{cue}" for en, cue in members)
        digest = hashlib.sha256("\n".join(lines).encode()).hexdigest()
        pins[key] = (len(members), digest)
    return pins, alt_recs, alt_cues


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
    pools, alt_recs, alt_cues = candidate_pools(datasets)
    if pools != POOL_PINS:
        problems.append(f"candidate pools {pools} != pins {POOL_PINS}")
    if alt_recs != ALT_RECORDS or alt_cues != ALT_CUES:
        problems.append(f"alt totals records={alt_recs} cues={alt_cues} "
                        f"!= {ALT_RECORDS}/{ALT_CUES}")
    return problems, pools


def main(argv):
    if argv[1:] == ["--check"]:
        problems, pools = check()
        print(f"reopen4_source guard: pools={pools} problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_edits()
    problems, pools = check()
    assert not problems, problems
    print(f"reopen4_source changed: {len(changed)} record fields")
    for line in changed:
        print(" ", line)
    print(f"reopen4_source post pools={pools}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
