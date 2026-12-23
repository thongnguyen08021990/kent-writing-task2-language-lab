#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN5 slice SOURCE: alt C28 (a/b/c/d/e).

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base
24cf57c6066590e34abe9b009f39d7375780ce05, branch
fix/language-lab-academic-v2. Blocking only per the 39 frozen
classes; corpus-wide candidate scan, hand-read all candidates,
hand-edit confirmed, guard below. Owns ONLY 2025.json + 2026.json
cue (words) fields. Overlay/fragment mirror: reopen5_sync.py.
No commit/push/merge/deploy. Idempotent, exact-keyed (old string +
EN anchor = completed cue verbatim in EN; exact copy counts pinned
in guard). Scratch scans: ~/workspace/.reopen5-src/ (pools.txt,
pool_a.txt, pool_c.txt, pools_def.py).

Universe: alt = non-primary body routes (8,318 records, 11,809
cues; 7,184 unique EN+cue). Shared records repeat across
stances/bodies and into primary copies; every copy of a confirmed
record is fixed (source copies counted per edit below;
overlay/fragment copies in sync).

Confirmation4 E blocking, all confirmed in scan: de39-2025
"priority or road" (a), de32-2025 "turn casual viewers" (b),
de51-2026 "starts to fall" (c) + "reduce inequality by giving
teenagers" (d).

(a) Cue ends on a noun/adjective modifier whose head noun stands
immediately after the cue, so the cue-final word is attributive in
the EN, not the head of its own phrase (garbled where the modifier
is bare/coordinated: priority or road, brief written, working
hours and irregular; meaning-shifted where the truncated chunk
reads as a different NP: A television, contemporary street,
protect the food). Generator, all hand-read: next EN token is a
content word outside the function/common-verb stoplist (508
unique EN+cue), plus the two stoplist leaks hand-read separately:
next token a verb/noun-ambiguous form (needs/helps/makes/...,
98; only staffing and facilities >> needs is a head noun, the
rest are finite verbs) and next token more/most/other/... (54;
all comparative/adjunct continuations, none a head noun).
Confirmed 24 unique cues / 43 source copies incl. seed, completed
verbatim by appending the head noun (has replaced the core ->
...core lending and reference functions, head functions).
Rejected: cue-final head noun with finite verb / participle /
adverb / PP / relative continuation (bus route >> serving, class
size >> pays, equipment and expertise >> needed), complete
coordinations (deforestation and pollution >> destroys),
possessive/recipient NPs whose continuation is a separate phrase
(young adults >> early experience, slower player >> enough time:
verb outside cue, not this class).

(b) turn/convert/transform X with the into-complement cut.
Generator, all hand-read: cue contains a turn/convert/transform
form (18 unique). Confirmed 1 / 1 source copy: turn casual
viewers (seed; or visitors into regular supporters and
participants cut). Rejected: into/to complement inside cue
(turn approved building sites into completed homes, convert the
land to more profitable agricultural use), transform + complete
object with no into-frame, noun compounds (right-turn lane,
turn-taking, take turns), turn to + NP complete.

(c) Phrasal-verb particle cut, standalone cue changes meaning.
Generators, all hand-read: next EN token a true particle
(behind/up/down/out/off/away/back/ahead/apart/together/aside/
forward/along, 12 unique — exhaustive for a particle immediately
after the cue, incl. object-intervening shapes); verb-in-cue +
particle/preposition next (on/in/into/over/through/about/across/
under/beyond/around/below, 67; carry on / bring about / come
across shapes); cue ends on a particle with an obligatory
preposition next (to/with/of/for/from, 2; look forward to /
come up with shapes). Confirmed 1 / 1 source copy: starts to
fall (seed, behind cut; fall alone = drop, fall behind = lag).
Rejected: together/behind/away adjuncts and prepositional
phrases (prepares meals together, probe the reasoning behind a
wrong answer, repeat offender away from...), PP adjunct cut only
(keep additional staff >> on duty, already rejected reopen4),
complete verb + PP complement (follow an idea >> through several
stages, find a relevant section without working >> through every
page), bring communities together >> to celebrate (purpose
clause), putting a shared goal ahead >> of... (ahead complete
standalone).

(d) give/offer/show + recipient with the theme object cut.
Generator, all hand-read: cue contains a give/offer/show form
and is not at EN end (80 unique; at EN end the theme is inside
the cue by construction). Confirmed 3 unique / 5 source copies:
reduce inequality by giving teenagers (seed; relative clause +
the time and support... cut), offering displaced staff
(retraining cut), show future employers (or colleges what the
teenager has learned... cut). Rejected: theme inside cue (give
children time to review feedback, offer patients additional
appointment times, already give them strong English), noun
offer (accept the first offer), phrasal give up, show + clausal
object inside cue (Age alone does not show whether...skills).
Cues completed verbatim from EN.

(e) Integrator add-on (outside the source slice, same C28 shape):
cue ends on a transitive verb (bare infinitive / coordinated
conjunct) whose object NP stands immediately after the cue, so
the standalone cue is an incomplete predicate (agree to report
>> catches, ask candidates to demonstrate >> relevant abilities,
control pace, annotate and revisit >> detailed material, force
the applicant to disclose >> details, strengthen independence
and clarify >> educational goals). Corpus scan same shape:
cue-final token preceded by to/and/or/modal (or single-token
cue) with a content word next in EN, 48 unique EN+cue, all
hand-read. Confirmed 5 unique / 8 source copies, completed
verbatim by appending the object NP. Rejected: noun-final
subject NPs with finite verb next (deforestation and pollution
>> destroys), intransitive-final + adverbial (can happen >>
outside, want to move >> far), participle adjuncts (equipment
and expertise >> needed), PP/adverb continuations, recipient-
only NPs whose verb stands outside the cue and which read
complete standalone (young adults >> early experience, slower
player >> enough time — not blocking), primary-route control
pace, annotate (annotate intransitive-able, cue reads complete;
object shared with revisit), and the (a)/(c) cases above.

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
CUE_EDITS = [
    ("a", "A television", "A television report",
     "A television report may repeat", 2),
    ("a", "analytical ability to compare the long-term",
     "analytical ability to compare the long-term trade-offs",
     "compare the long-term trade-offs of competing investments", 1),
    ("a", "better-informed decision about long-term",
     "better-informed decision about long-term fit",
     "decision about long-term fit", 1),
    ("a", "brief written", "brief written summary",
     "a brief written summary cannot capture", 1),
    ("a", "bus or rail", "bus or rail stop",
     "a distant bus or rail stop", 4),
    ("a", "contemporary street", "contemporary street recording",
     "a contemporary street recording may show", 2),
    ("a", "environmental measures around local land",
     "environmental measures around local land use",
     "around local land use, livelihoods", 1),
    ("a", "funded university", "funded university places",
     "publicly funded university places could allow", 1),
    ("a", "has replaced the core",
     "has replaced the core lending and reference functions",
     "has replaced the core lending and reference functions of libraries", 1),
    ("a", "initial construction", "initial construction grant",
     "the initial construction grant may be easier", 2),
    ("a", "may reduce some communication",
     "may reduce some communication delays",
     "may reduce some communication delays, provided", 1),
    ("a", "nearest accessible bus", "nearest accessible bus stop",
     "the nearest accessible bus stop", 2),
    ("a", "performing dangerous, repetitive and highly precise",
     "performing dangerous, repetitive and highly precise tasks",
     "performing dangerous, repetitive and highly precise tasks more efficiently", 3),
    ("a", "priority or road", "priority or road positioning",
     "priority or road positioning can create collision risks", 9),
    ("a", "protect the food", "protect the food supply",
     "protect the food supply of thousands of families", 1),
    ("a", "publish jointly verified water-quality",
     "publish jointly verified water-quality results",
     "publish jointly verified water-quality results before agreeing", 2),
    ("a", "Reducing the income", "Reducing the income gap",
     "Reducing the income gap alone cannot guarantee", 1),
    ("a", "separated cycle", "separated cycle crossing",
     "A separated cycle crossing with clear signals", 1),
    ("a", "shopper facing several unfamiliar",
     "shopper facing several unfamiliar breakfast cereals",
     "facing several unfamiliar breakfast cereals may notice", 1),
    ("a", "short cycle", "short cycle rides",
     "starts with short cycle rides may gradually gain", 2),
    ("a", "short outdoor", "short outdoor break",
     "a short outdoor break between demanding lessons", 1),
    ("a", "staffing and facilities", "staffing and facilities needs",
     "the urgent staffing and facilities needs of other departments", 1),
    ("a", "unaffordable tuition", "unaffordable tuition borrowing",
     "without taking on unaffordable tuition borrowing", 1),
    ("a", "working hours and irregular",
     "working hours and irregular schedules",
     "working hours and irregular schedules push many people", 1),
    ("b", "turn casual viewers",
     "turn casual viewers or visitors into regular supporters and participants",
     "turn casual viewers or visitors into regular supporters and participants", 1),
    ("c", "starts to fall", "starts to fall behind",
     "when work starts to fall behind rather than waiting", 1),
    ("d", "reduce inequality by giving teenagers",
     "reduce inequality by giving teenagers who face financial or practical barriers the time and support to complete a qualification",
     "reduce inequality by giving teenagers who face financial or practical barriers the time and support to complete a qualification", 2),
    ("d", "offering displaced staff", "offering displaced staff retraining",
     "without offering displaced staff retraining", 1),
    ("d", "show future employers",
     "show future employers or colleges what the teenager has learned beyond the immediate job",
     "show future employers or colleges what the teenager has learned beyond the immediate job", 2),
    ("e", "agree to report", "agree to report catches",
     "may agree to report catches and allow inspectors", 3),
    ("e", "ask candidates to demonstrate",
     "ask candidates to demonstrate relevant abilities",
     "ask candidates to demonstrate relevant abilities under comparable conditions", 2),
    ("e", "control pace, annotate and revisit",
     "control pace, annotate and revisit detailed material",
     "control pace, annotate and revisit detailed material;", 1),
    ("e", "force the applicant to disclose",
     "force the applicant to disclose details",
     "force the applicant to disclose details they would prefer", 1),
    ("e", "strengthen independence and clarify",
     "strengthen independence and clarify educational goals",
     "strengthen independence and clarify educational goals when", 1),
]

# Post-fix hand-read reject-pool pins (candidate generators on alt
# routes, unique EN+cue): count + sha256 of sorted "EN\tcue" lines.
POOL_PINS = {
    "a_content_next": (480, "a6180a33f9cc68e1dad18a1dd9c3c8e9dda7bead6ed2247a3690f54bd25a7880"),  # REOPEN6 recount: completed cue "find a relevant section without working through every page" >> manually, hand-read complete
    "a_ambig_next": (97, "65b00bf7c67f2cbee48110a281e401785a08dbd07c952d45f1da7bfe62643302"),
    "a_more_next": (56, "4bdc8813e18e189a6b1c18a1aba5518bdcc3adea933c586e177f0edab074a057"),
    "b_turn_convert_transform": (18, "8f2d5d9f8b70ac770c493e54a90326c76848269641c36fb88228062512a09aba"),
    "c_true_particle": (11, "b97909ef26bc0ca32b820de766bbd28dcd6df0c97c04eb0a7fd5553bf715d243"),
    "c_verb_particle": (66, "f5bb97c2c27da598d81cac47a0e34d6746e8a8360dd0a8455c8786ac10ee96c6"),  # REOPEN6 recount: same completed cue leaves pool (through now inside cue)
    "c_particle_prep": (2, "4defbd14ceae2f383e041fbc9a51ab1c24a6cb5744acc2c663b23ceb69e1155c"),
    "d_give_offer_show": (78, "fa0e28faab87bc3ecfc9b1544800c3a5eee711b27bf46736c7b9b58c64fc7c75"),  # REOPEN7 recount: completed cue "give a pupil the same ear for sounds" enters pool, recipient+object inside cue, hand-read complete
    "e_transitive_final": (32, "9076746b65101fa1469b854bfd9952aaec796f037113639aef5b9ad06f28d00a"),
}
ALT_RECORDS = 8318
ALT_CUES = 11809

STOP=set("the a an this that these those their its his her our your my and or but can may could might would should will shall must is are was were be been being has have had do does did cannot in on at for with without through by from to of as than then so if when while because before after during between across over under beyond about into instead rather even also often therefore however although though since unless until where who whom whose which what how why they it he she we you i there here more most less much many such same other another each every any no not only just still already always never sometimes usually really very too quite meanwhile otherwise besides finally first second argue argues gives give makes make offers offer shows show becomes become remains remain seems seem feels feel looks look sounds sound gets get comes come goes go takes take needs need helps help allows allow lets let keeps keep leaves leave puts put brings bring turns turn leads lead causes cause creates create provides provide requires require includes include involves involve means mean represents represent contains contain depends depend relies rely belongs belong exists exist happens happen occurs occur works work lives live stays stay grows grow falls fall rises rise begins begin starts start continues continue ends end".split())
AMB=set("needs helps makes offers shows gives takes keeps leaves means contains includes requires provides creates causes leads turns brings puts remains becomes seems looks feels gets comes goes falls rises".split())
TRUEP={"behind","up","down","out","off","away","back","ahead","apart","together","aside","forward","along"}
PART=TRUEP|{"on","in","into","over","through","about","across","under","beyond","around","below"}
BASES="fall keep set bring take come go look put carry point lead get make give turn move work build cut hold stand run pass draw lay leave pick sort step stay stick break check close fill follow grow hang join let live open pay pull push reach roll send show shut sit speak speed switch throw try wake walk watch rely depend count deal cope focus result consist belong amount add base centre center concentrate insist persist prevent protect recover refer relate respond search suffer think worry apply arrive ask believe care complain dream hear hope know laugh listen plan prepare smile talk wait aim".split()
VERB=re.compile(r"\b("+"|".join(sorted(set(BASES)))+r")(s|es|ed|ing|d)?\b")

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
        m = re.match(r"\s*([A-Za-z']+)", after)
        nxt = m.group(1).lower() if m else ""
        if nxt and nxt not in STOP:
            pools["a_content_next"].add((en, cue))
        if nxt in AMB:
            pools["a_ambig_next"].add((en, cue))
        if nxt in {"more", "most", "less", "other", "another", "same",
                   "each", "every", "any", "much", "many"}:
            pools["a_more_next"].add((en, cue))
        if re.search(r"\b(turn|turns|turned|turning|convert|converts|"
                     r"converted|converting|transform|transforms|"
                     r"transformed|transforming)\b", cue.lower()):
            pools["b_turn_convert_transform"].add((en, cue))
        if nxt in TRUEP:
            pools["c_true_particle"].add((en, cue))
        if nxt in PART and VERB.search(cue.lower()):
            pools["c_verb_particle"].add((en, cue))
        toks = re.findall(r"[A-Za-z']+", cue.lower())
        if (toks and toks[-1] in TRUEP | {"over", "through", "about",
                                          "across", "around"}
                and nxt in {"to", "with", "of", "for", "from"}):
            pools["c_particle_prep"].add((en, cue))
        if (re.search(r"\b(give|gives|gave|given|giving|offer|offers|"
                      r"offered|offering|show|shows|showed|shown|"
                      r"showing)\b", cue.lower())
                and after.strip() not in ("", ".")):
            pools["d_give_offer_show"].add((en, cue))
        toks_e = re.findall(r"[A-Za-z']+", cue.lower())
        prev_e = toks_e[-2] if len(toks_e) >= 2 else ""
        if (nxt and nxt not in STOP
                and (prev_e in {"to", "and", "or", "can", "may",
                                "could", "might", "would", "should",
                                "will", "must", "cannot"}
                     or len(toks_e) == 1)):
            pools["e_transitive_final"].add((en, cue))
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
        print(f"reopen5_source guard: pools={pools} problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_edits()
    problems, pools = check()
    assert not problems, problems
    print(f"reopen5_source changed: {len(changed)} record fields")
    for line in changed:
        print(" ", line)
    print(f"reopen5_source post pools={pools}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
