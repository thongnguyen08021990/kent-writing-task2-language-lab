#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN7 slice SOURCE: alt C28/C31.

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base
b88af31ae174e9b8e010233619a04d32b1e3c32d, branch
fix/language-lab-academic-v2. Blocking only per the 39 frozen
classes; corpus-wide candidate scan, hand-read all candidates,
hand-edit confirmed, guard below. Owns 2025.json + 2026.json cue
(words) fields plus the three de48 alt-route records in
RECORD_EDITS (EN/VI/idea/words/structure). Overlay/fragment
mirror: reopen7_sync.py. No commit/push/merge/deploy. Idempotent,
exact-keyed (old string + EN anchor; record edits keyed by exact
year/de/stance/body/route/slot + old EN). Scratch scans:
~/workspace/.reopen7-src/ (scan.py, scan2.py, scan3.py,
d3_unique.txt).

Universe: alt+primary body routes (14,374 records, 22,253 cues,
12,115 unique EN+cue) for cue pools (a)-(c); alt (non-primary)
routes S4-S7 for (d). Shared records repeat across stances/
bodies; every copy of a confirmed record is fixed. One intro copy
of the (a) shape found via the sync scan (de13-2026 intro2
"cannot easily control") is fixed too and declared below.

Confirmation6 E blocking: de48-2025 C31 stale S4 cost claim after
S3 changed mechanism; de112-2025 cue "engineering calculations
alone miss" object cut; de78-2026 cue "aptitude than in practice
time" comparative fragment, "pupil the same ear" NP+NP, "sounds
considerably more slowly" verb cut. (de78 S1 "little usable skill
for the time" was graded minor there; left, documented residual.)

(a) Cue transitive verb final, object cut in a relative clause
(object = antecedent before the relative pronoun), so the cue
reads as a clause/VP missing its object. Generators, all
hand-read: A2 relative pronoun immediately before cue, cue at
clause end (83 unique EN+cue); A3f relative pronoun within 6
tokens, verb-final cue at clause end (167; 124 with no determiner
in cue + 43 with, both hand-read); A4 cue starts with relative
pronoun at clause end (6, all complete demonstrative/wh-clause).
Confirmed 12 unique cues / 17 source copies incl. seed and the
de13 intro copy: engineering calculations alone miss,
individuals cannot easily control + cannot easily control (same
EN, alt/primary), cannot easily control (de13 intro, ways that
people...), no alternative route combines, remaining unemployed
would interrupt, local shop stocks, measure achieves, public
still needs to understand, repeatedly require, take for granted
(idiom object cut), does not supply. Fixed by extending the cue
left to the antecedent + relative pronoun (complete NP, verbatim
in EN), except measure achieves, replaced by the complete claim
phrase "reduces crashes caused by impulsivity as well as
inexperience" from the same EN. Rejected: subject-gap relative
VP with object inside cue (broaden their worldview, need the
electricity), that-clause complements (anyone can create art,
wealth arrives...), demonstrative that + NP (exposure altogether,
scarce time), NP-headed reduced relatives (options students
seriously consider, skills those occupations actually require,
amount the household needs — complete NP), intransitive/
complete clauses (emergency placement expires, public ceremony
took place), tough-construction AdjP (hard to replace, harder to
follow), PP cues (through modest membership fees), VP+adverb
readable phrases (buy regularly, make differently, ordered only
occasionally), passive/aux VP fragments (was measured, should be
stopped).

(b) Cue comparative than-fragment missing more/less. Generator:
than in cue with no comparative marker before it (1 unique, the
seed; completed to "more in aptitude than in practice time").
Control pool B2 cue immediately before "than" in EN (33 unique,
hand-read): all contain the comparative or are complete NP/VP
with the comparative earlier in EN, except the (c) seed sounds
considerably more slowly. Same-family finds in (c) scan:
"requires less energy overall, the longer" (cue spans clause
boundary, ends on comparative fragment) shortened to "requires
less energy overall"; "could produce faster" (object after cue
cut) completed to "could produce faster environmental gains";
"If the coach sees only" (clause cut after only) completed to
the full conditional clause.

(c) Cue NP+NP juxtaposition / NP+adverb with verb (and complement)
cut before the cue. Generators, all hand-read: C1b determiner
before cue + noun+determiner-NP inside cue (31 unique; confirmed
seed pupil the same ear only — rest verb+object VP or NP-headed
reduced relative); C1c DET-noun-DET cue (5, all complete); C1d
ditransitive verb before cue + NP+detNP (4; seed + benefits that
science alone cannot deliver, complete NP, + PP); C2/B2 above;
C3 cue contains more/less+adverb (25; confirmed sounds seed +
housing demand more widely); C4 cue ends comparative adverb
(28; confirmed online banking, shopping and socialising faster,
food stalls harder, could produce faster, requires less energy
overall, the longer); C5 cue ends -ly adverb, no aux (178;
confirmed NP+adverb family: current record instantly, fast food
occasionally, parental approval too closely, practical skills
independently, routine information quickly, same food shortage
differently, scheduled physics tutorial remotely, unsafe action
immediately, public-service information hard to use
independently, If the coach sees only). Fixed by extending the
cue left to the verb (complete VP, verbatim), except housing
demand more widely -> "housing demand" and parental approval too
closely -> "parental approval" (complete NP; extending left
would nest the sibling cue / span a coordination). Rejected:
verb+adverb/object complete VP (progress much more slowly,
produce embarrassment more readily, consume... in other copies),
NP+participle (parent leaving work early, school-leaver paid
weekly), noun -ly false positives (food supply, family, reply),
AdjP (hard to assess fairly), adverb phrases (even voluntarily,
just as reliably, considerably more slowly than classmates),
main responsibility for good behaviour generally (NP head clear,
minor).

(d) Alt route S4/S5/S6 stale mechanism vs S3. Generators, all
hand-read against route S3 (and S1/S2): D anaphoric measure/
this-claim noun in alt S4-S7 (9 records / 4 unique EN); D3
anaphoric subject This/These/Those/Such/It starting alt S4-S7
(220 records / 139 unique EN+S3); D2 alt S4-S7 EN identical to
primary while alt S3 differs from primary S3 (54 records / 36
unique EN); D4 cost claim in alt S4-S6 with no cost mechanism in
S3 (34 records). Confirmed only de48-2025: S4 "These measures
can make healthier choices more realistic by reducing costs or
improving people's understanding of food" in BOTH alt copies
(integrated body2 alt + view_a_stronger body1 alternative; S3 =
school nutrition lessons, no cost reduction, plural measures
stale; primary copy after tax/subsidy/labelling S3 is correct
and untouched) and integrated alt S6 synthesis "makes nutritious
options affordable" (shared with primary, unsupported in alt
route). Fixed route-keyed: S4 rewritten to the lessons mechanism
(EN/VI/idea/structure; cue "make healthier choices more
realistic" kept, verbatim in new EN), alt S6 rewritten without
the affordability claim (EN/VI/idea/cue/structure). Route labels
already name the lessons mechanism in both stances; no label
change needed. Rejected: de38 this restriction (postponing
driving, antecedent in S3), de95 such changes (movement + food),
de124 this arrangement (station parking), all other D3
antecedents present in route, D2 synthesis S6/S7 stance-level
claims consistent across S3 mechanisms (de3/de4/de10/de12/de42/
de50/de60/de95 S4/S5 follow alt S3), D4 cost mentions supported
by route (de48 view_b practical lessons recognise affordable
meals = recognition, not price reduction).

Guard (--check, also run after apply): every old cue absent from
source body+intro/conclusion, every new cue present at its exact
pinned source copy count, every new cue verbatim in its record
EN, record edits present at exact locations with old EN remaining
only in the pinned primary copies, route labels pinned, body
record/cue totals pinned, and the candidate generators above
rerun returning exactly the pinned post-fix pool counts and pool
hashes (a new/changed candidate fails until hand-read).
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
    ("a", "engineering calculations alone miss",
     "barriers that engineering calculations alone miss",
     "barriers that engineering calculations alone miss", 1),
    ("a", "individuals cannot easily control",
     "risks that individuals cannot easily control",
     "risks that individuals cannot easily control", 2),
    ("a", "cannot easily control",
     "risks that individuals cannot easily control",
     "risks that individuals cannot easily control", 1),
    ("a", "cannot easily control",
     "ways that people cannot easily control",
     "ways that people cannot easily control", 1),
    ("a", "no alternative route combines",
     "networks that no alternative route combines",
     "networks that no alternative route combines", 2),
    ("a", "remaining unemployed would interrupt",
     "a pattern that remaining unemployed would interrupt",
     "a pattern that remaining unemployed would interrupt", 1),
    ("a", "local shop stocks",
     "equipment that no local shop stocks",
     "equipment that no local shop stocks", 1),
    ("a", "measure achieves",
     "reduces crashes caused by impulsivity as well as inexperience",
     "reduces crashes caused by impulsivity as well as inexperience", 1),
    ("a", "public still needs to understand",
     "issues that the public still needs to understand",
     "issues that the public still needs to understand", 1),
    ("a", "repeatedly require",
     "duties that a full-time role would repeatedly require",
     "duties that a full-time role would repeatedly require", 3),
    ("a", "take for granted",
     "process that better-equipped households take for granted",
     "process that better-equipped households take for granted", 2),
    ("a", "does not supply",
     "compulsion that a screen at home does not supply",
     "compulsion that a screen at home does not supply", 1),
    ("b", "aptitude than in practice time",
     "more in aptitude than in practice time",
     "more in aptitude than in practice time", 1),
    ("c", "pupil the same ear",
     "give a pupil the same ear for sounds",
     "give a pupil the same ear for sounds", 1),
    ("c", "sounds considerably more slowly",
     "memorise words and sounds considerably more slowly",
     "memorise words and sounds considerably more slowly", 1),
    ("c", "housing demand more widely",
     "housing demand",
     "distributing jobs and housing demand more widely", 1),
    ("c", "current record instantly",
     "retrieve an accurate, current record instantly",
     "retrieve an accurate, current record instantly", 2),
    ("c", "fast food occasionally",
     "consume fast food occasionally",
     "consume fast food occasionally", 2),
    ("c", "parental approval too closely",
     "parental approval",
     "parental approval too closely", 1),
    ("c", "practical skills independently",
     "learn many practical skills independently",
     "learn many practical skills independently", 4),
    ("c", "routine information quickly",
     "sort large volumes of routine information quickly",
     "sort large volumes of routine information quickly", 1),
    ("c", "same food shortage differently",
     "describe the same food shortage differently",
     "describe the same food shortage differently", 3),
    ("c", "scheduled physics tutorial remotely",
     "attend a scheduled physics tutorial remotely",
     "attend a scheduled physics tutorial remotely", 2),
    ("c", "unsafe action immediately",
     "stop an unsafe action immediately",
     "stop an unsafe action immediately", 1),
    ("c", "online banking, shopping and socialising faster",
     "make online banking, shopping and socialising faster",
     "make online banking, shopping and socialising faster", 2),
    ("c", "food stalls harder",
     "make traditional food stalls harder to maintain",
     "make traditional food stalls harder to maintain", 1),
    ("c", "public-service information hard to use independently",
     "make routine health and public-service information hard to use independently",
     "make routine health and public-service information hard to use independently", 1),
    ("c", "could produce faster",
     "could produce faster environmental gains",
     "could produce faster environmental gains", 2),
    ("c", "requires less energy overall, the longer",
     "requires less energy overall",
     "requires less energy overall, the longer", 1),
    ("c", "If the coach sees only",
     "If the coach sees only that the child continues practising",
     "If the coach sees only that the child continues practising", 2),
]

# (year, de, stance, body, route, slot, old EN, new fields)
RECORD_EDITS = [
    (2025, "de48", "integrated", "body2",
     "g7_n30_de48_integrated_body2_alternative",
     "b2g7_n30_de48_integrated_body2_alternative_s4",
     "These measures can make healthier choices more realistic by "
     "reducing costs or improving people's understanding of food.",
     {"en": "These lessons can make healthier choices more realistic "
            "by improving teenagers' understanding of food.",
      "vi": "Những tiết học như vậy có thể giúp các lựa chọn lành "
            "mạnh trở nên khả thi hơn bằng cách cải thiện hiểu biết "
            "của thanh thiếu niên về thực phẩm.",
      "idea": "Hệ quả: Những tiết học như vậy có thể giúp các lựa "
              "chọn lành mạnh trở nên khả thi hơn bằng cách cải "
              "thiện hiểu biết của thanh thiếu niên về thực phẩm "
              "(ý chính)",
      "words": ["make healthier choices more realistic"],
      "structure": "These lessons can make healthier choices more "
                   "realistic by improving [nội dung] understanding "
                   "of [nội dung]."}),
    (2025, "de48", "view_a_stronger", "body1", "alternative", "b1s4",
     "These measures can make healthier choices more realistic by "
     "reducing costs or improving people's understanding of food.",
     {"en": "These lessons can make healthier choices more realistic "
            "by improving teenagers' understanding of food.",
      "vi": "Những tiết học như vậy có thể giúp các lựa chọn lành "
            "mạnh trở nên khả thi hơn bằng cách cải thiện hiểu biết "
            "của thanh thiếu niên về thực phẩm.",
      "idea": "Hệ quả: Những tiết học như vậy có thể giúp các lựa "
              "chọn lành mạnh trở nên khả thi hơn bằng cách cải "
              "thiện hiểu biết của thanh thiếu niên về thực phẩm "
              "(ý chính)",
      "words": ["make healthier choices more realistic"],
      "structure": "These lessons can make healthier choices more "
                   "realistic by improving [nội dung] understanding "
                   "of [nội dung]."}),
    (2025, "de48", "integrated", "body2",
     "g7_n30_de48_integrated_body2_alternative", "b2_synthesis_c",
     "Government action is most effective when it makes nutritious "
     "options affordable and understandable, leaving individuals "
     "with realistic choices they can sustain in daily life.",
     {"en": "Public support is most effective when it makes healthy "
            "options understandable, leaving individuals with "
            "realistic choices they can sustain in daily life.",
      "vi": "Hỗ trợ của nhà nước hiệu quả nhất khi giúp các lựa chọn "
            "lành mạnh dễ hiểu hơn, qua đó để mỗi người có những lựa "
            "chọn thực tế mà họ có thể duy trì hằng ngày.",
      "idea": "Tổng hợp hai phía: Hỗ trợ của nhà nước hiệu quả nhất "
              "khi giúp các lựa chọn lành mạnh dễ hiểu hơn, qua đó "
              "để mỗi người có những lựa chọn thực tế mà họ có thể "
              "duy trì hằng ngày",
      "words": ["makes healthy options understandable"],
      "structure": "Public [nội dung] is most effective when it "
                   "makes healthy options understandable, leaving "
                   "individuals with realistic choices they can "
                   "sustain in daily [nội dung]."}),
]
# Old record EN remaining copies after fix (primary routes only).
OLD_RECORD_EN_PINS = {
    "These measures can make healthier choices more realistic by "
    "reducing costs or improving people's understanding of food.": 1,
    "Government action is most effective when it makes nutritious "
    "options affordable and understandable, leaving individuals "
    "with realistic choices they can sustain in daily life.": 1,
}
LABEL_PINS = {
    (2025, "de48", "integrated", "body2",
     "g7_n30_de48_integrated_body2_alternative"):
        "Thay thế — các tiết học về dinh dưỡng ở trường cũng có thể "
        "dạy thanh thiếu niên đối chiếu nhãn thực phẩm và lựa chọn "
        "ăn uống tốt hơn hằng ngày",
    (2025, "de48", "view_a_stronger", "body1", "alternative"):
        "Thay thế — các tiết học về dinh dưỡng ở trường cũng có thể "
        "dạy thanh thiếu niên đối chiếu nhãn thực phẩm và lựa chọn "
        "ăn uống tốt hơn hằng ngày",
}

# Post-fix hand-read reject-pool pins: count + sha256 of sorted lines.
POOL_PINS = {  # CONFIRM9FIX C28 recount exact (48 cue expansions; pool delta only from those cue strings)
    "a2_rel_before": (81, "9dd9b97b3da03d67814ca7d34b642e0b872d4a41ea62ed4e30d9f31984b76613"),
    "b_than_no_comp": (0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    "c1b_det_npnp": (31, "9f2168b5f26a8adc43f13b79f8b9bc81898e965a668047c755a723c8a560e2dc"),
    "c3_more_less_adv": (24, "9e338297c1a82f404496526169e00123b5c0cb9ba02d9ffb67e4357430703e5d"),
    "c5_ly_final": (174, "97903bc572dc7c1c4938a53d99b03705f71f8e0fe58154a089e864d66bfa3bee"),
    "d2_shared_s456": (52, "f6857bf47620f64c50b00a22b2c916589b08801f28513d0ce61eda9dba5fb18c"),
    "d3_anaphoric_s456": (141, "127bbeeac84c1e79c20ce7ef8d1162901a44be1705287b8a73063c3480c5885c"),
    "d4_cost_claim": (31, "69d76b85429b4ea29ddc19cf2131941a50066444862025da607a741cd6714ad7"),
}
TOTAL_RECORDS = 14374
TOTAL_CUES = 22264  # HT-06 fullread recount exact

REL = {"that", "which", "who", "whom"}
DET = {"the", "a", "an", "this", "that", "these", "those", "their",
       "its", "his", "her", "our", "your", "my"}
PREP = {"of", "to", "in", "on", "for", "with", "from", "by", "at",
        "as", "into", "over", "under", "about", "between", "through",
        "against", "without", "within", "than"}
AUX = {"is", "are", "was", "were", "be", "been", "can", "could",
       "may", "might", "must", "should", "will", "would", "has",
       "have", "had", "do", "does", "did", "cannot"}
COMP = {"more", "less", "fewer", "better", "worse", "rather",
        "higher", "lower", "greater", "larger", "smaller",
        "stronger", "weaker", "faster", "slower", "earlier",
        "later", "sooner", "harder", "easier", "cheaper", "richer",
        "poorer", "older", "younger", "longer", "shorter", "wider",
        "narrower", "deeper", "further", "farther", "other",
        "another"}
ER_OK = {"other", "rather", "together", "over", "after", "under",
         "either", "neither", "whether", "further", "however",
         "whatever", "whenever", "wherever", "moreover",
         "furthermore", "forever", "never", "ever", "paper",
         "water", "number", "member", "matter", "order", "offer",
         "cover", "power", "career"}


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
        for (eyear, de, sid, body, route, slot, old_en,
             fields) in RECORD_EDITS:
            if eyear != year:
                continue
            rec = data[de]["stances"][sid][body][route][slot]
            if rec["en"] == old_en:
                rec.update(fields)
                changed.append(
                    f"{year}/{de}/{sid}/{body}/{route}/{slot} record "
                    f"{old_en!r} -> {fields['en']!r}")
                dirty = True
            elif rec["en"] != fields["en"]:
                raise AssertionError(
                    f"record edit target drifted {year}/{de}/{sid}/"
                    f"{body}/{route}/{slot}: {rec['en']!r}")
        if dirty:
            save(year, data)
    return changed


def candidate_pools(datasets):
    uniq_cue = {}
    total_recs = 0
    total_cues = 0
    routes = {}
    for yi, data in enumerate(datasets):
        year = (2025, 2026)[yi]
        for de, sid, body, route, slot, rec in body_records(data):
            total_recs += 1
            total_cues += len(rec.get("words", []))
            routes.setdefault((year, de, sid, body, route),
                              []).append((slot, rec))
            for cue in rec.get("words", []):
                uniq_cue.setdefault((rec["en"], cue), 0)
    pools = {key: set() for key in POOL_PINS}
    for en, cue in uniq_cue:
        i = en.lower().find(cue.lower())
        if i < 0:
            continue
        before, after = en[:i], en[i + len(cue):]
        bt = [t.lower() for t in toks(before)]
        ct = [t.lower() for t in toks(cue)]
        if not ct:
            continue
        if (bt and bt[-1] in REL and ct[0] not in REL
                and re.match(r"^\s*([.!?;,]|$)", after)):
            pools["a2_rel_before"].add((en, cue))
        if "than" in ct:
            pre = ct[:ct.index("than")]
            if not any(t in COMP or (t.endswith("er")
                                     and t not in ER_OK
                                     and len(t) > 3) for t in pre):
                pools["b_than_no_comp"].add((en, cue))
        if (len(ct) >= 3 and bt and bt[-1] in DET and ct[1] in DET
                and ct[0] not in PREP | AUX):
            pools["c1b_det_npnp"].add((en, cue))
        if re.search(r"\b(more|less)\s+\w+ly\b", cue.lower()):
            pools["c3_more_less_adv"].add((en, cue))
        if (len(ct) >= 2 and ct[-1].endswith("ly")
                and not any(t in AUX for t in ct)):
            pools["c5_ly_final"].add((en, cue))
    cost = re.compile(
        r"\b(reduc\w+ costs?|lower\w* costs?|affordable|cheaper|"
        r"save money|saving money|cut costs?|costs? fall|"
        r"less expensive)\b", re.I)
    mech = re.compile(
        r"\b(cost|price|tax|subsid|fund|pay|fee|charge|cheap|"
        r"expens|afford|money|budget|financ|free)\b", re.I)
    for (year, de, sid, body, route), recs in routes.items():
        if route == "primary":
            continue
        s3 = [r["en"] for _s, r in recs if r.get("mark") == "S3"]
        prim = routes.get((year, de, sid, body, "primary"))
        prim_en = {r["en"] for _s, r in prim} if prim else set()
        prim_s3 = [r["en"] for _s, r in prim
                   if r.get("mark") == "S3"] if prim else []
        for slot, rec in recs:
            if rec.get("mark") not in ("S4", "S5", "S6", "S7"):
                continue
            loc = f"{year}/{de}/{sid}/{body}/{route}/{slot}"
            if re.match(r"^(This|These|Those|Such|It)\b", rec["en"]):
                pools["d3_anaphoric_s456"].add(
                    (rec["en"], s3[0] if s3 else ""))
            if prim and s3 != prim_s3 and rec["en"] in prim_en:
                pools["d2_shared_s456"].add((loc, rec["en"]))
            if (rec.get("mark") in ("S4", "S5", "S6")
                    and cost.search(rec["en"])
                    and not (s3 and mech.search(s3[0]))):
                pools["d4_cost_claim"].add((loc, rec["en"]))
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
    en_counts = {}
    for data in datasets:
        for _de, _sid, _body, _route, _slot, rec in all_records(data):
            en_counts[rec["en"]] = en_counts.get(rec["en"], 0) + 1
            for cue in rec.get("words", []):
                cue_counts[cue] = cue_counts.get(cue, 0) + 1
    # New-cue pins are per-edit edited copies; total per new cue is
    # the sum over edits sharing it plus pre-existing copies, pinned
    # here as the exact expected total.
    expected_new = {}
    for _cls, _old, new, _anchor, pin in CUE_EDITS:
        expected_new[new] = max(expected_new.get(new, 0), pin) \
            if new in ("retrieve an accurate, current record instantly",
                       "consume fast food occasionally") \
            else expected_new.get(new, 0) + pin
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
    for (year, de, sid, body, route, slot, _old_en,
         fields) in RECORD_EDITS:
        rec = datasets[year - 2025][de]["stances"][sid][body][route][slot]
        for key, value in fields.items():
            if rec.get(key) != value:
                problems.append(
                    f"record edit drift {year}/{de}/{sid}/{body}/"
                    f"{route}/{slot}.{key}: {rec.get(key)!r}")
        for cue in rec.get("words", []):
            if cue not in rec["en"]:
                problems.append(
                    f"record cue not verbatim {year}/{de}/{sid}/"
                    f"{body}/{route}/{slot}: {cue!r}")
    for old_en, pin in OLD_RECORD_EN_PINS.items():
        if en_counts.get(old_en, 0) != pin:
            problems.append(
                f"old record EN count {en_counts.get(old_en, 0)} "
                f"!= pin {pin}: {old_en!r}")
    for (year, de, sid, body, route), label in LABEL_PINS.items():
        actual = datasets[year - 2025][de]["stances"][sid] \
            .get("route_labels", {}).get(body, {}).get(route)
        if actual != label:
            problems.append(
                f"label drift {year}/{de}/{sid}/{body}/{route}: "
                f"{actual!r}")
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
        print(f"reopen7_source guard: pools={pools} "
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
    print(f"reopen7_source changed: {len(changed)} record fields")
    for line in changed:
        print(" ", line)
    print(f"reopen7_source post pools={pools}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
