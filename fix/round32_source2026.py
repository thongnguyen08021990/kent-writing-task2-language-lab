#!/usr/bin/env python3
"""Round-32 SOURCE-2026 + handwriting fixes (Owner confirmed
2026-12-21).  Owns ONLY 2026.json + handwriting.json (+ this
script).  No overlay (academic-v2.json), JS, check.js, docs/
reports, commit/push/merge/deploy: the integrator syncs overlay
slots from the EN/VI/idea/title/words/structure paths printed
here.  IDs/slot names preserved.

B blocking de51: largely_agree and largely_disagree were the
same compromise (norm + supervised-work exception) with the
label flipped.  Differentiated: largely_agree = a requirement
to remain in full-time education until at least 18, including
full-time practical courses, with only a very small, tightly
defined token exception; largely_disagree = supervised paid
work combined with part-time study as a mainstream route of
equal status, not a small exception.  "required" / "at least
18" restored in intro1 (all stances), both positions and
conclusions, and the body topic sentences (agree concession
narrowed to a very small number; disagree body2 topic sentence
states mainstream equal status).

Minors: de61 intro1 "ought to be required" trap removed (the
prompt says parents should take courses, not that attendance
is required); de46/de53 intro1 VI "phần lớn" (majority) fixed
to "nhiều" / "rất nhiều" matching many / a lot (EN aligned);
de127 largely_disagree position now says full course fees /
toàn bộ học phí (overlay label sync later; every stance
position + conclusion now carries full); de117 intro1 restored
minimum legal age + best way (was preventing younger people /
surest way) with VI fixed.

D label de49: largely_agree body2 b2s2 title + idea prefix
"Nhượng bộ" (concession) -> "Cơ chế" (mechanism) in source,
both routes, so the overlay label can sync from source.

E alt cues STRICT systemic, same standard: every cue in the
non-primary 2026 routes (alternative,
editorial_2026_alternative, illustrate,
illustrate_and_evaluate) plus every guided handwriting cue
must be a complete collocation of at most 6 tokens: no clause
fragment (subject + finite/modal/copula/base verb, subordinate
/ wh / that clause), no wrong subject (compound-subject cut,
subject-verb mismatch, object NP + main verb), no single
token / single verb, no dangling end/start (preposition,
conjunction, determiner, modal, auxiliary, degree adverb,
comparative or adjective severed from its complement/head),
no governed-complement cut (attention to, evidence from,
depend on, argue that, comes when, locative enter/select/
put/store + object + in/on/into...), and the round31 detector
as a subset.  Named: de153 "government-funded school
transport argue", de16 "games are not inherently" (+ the
comparison "matter more than the medium itself"), de99
"fashion trends reflect more than simple", de29 "provide
evidence unavailable", de62 single verb "extend" (dropped;
sibling cue retained), de24 "produces visits that would
otherwise" / "longer-term benefit comes", de108 "society
prevents further harm" / "pay little attention".  Guided:
"digital devices are faster", "enter comments", "selecting
the letter" and every other failing guided cue.
Regeneration is constrained: a verbatim subspan of the same
sentence only, 2-6 tokens, passing the same detector, scored
by content overlap with the original cue, containment /
expansion, phrase type (verb phrase / noun phrase / adjective
phrase / prepositional phrase) and proximity; cues nested in
or duplicating a sibling cue are excluded, and a cue with no
non-nested complete replacement is dropped only when the
record keeps another cue (counted).

EN-changed slots get words cues inside the new EN and a
regenerated structure frame (round25 machinery, read-only
import) plus the round31 structure verb-blank repair.
Idempotent: set-by-slot / exact replacement; repaired cues
pass the detector; run twice, second run 0 changes.
"""
import collections
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "round31_source2026", Path(__file__).resolve().parent /
    "round31_source2026.py")
r31 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r31)  # detectors/machinery; no writes
r25 = r31.r25

FILES = ["2026.json", "handwriting.json"]
DATA = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8"))
        for fn in FILES}
D = DATA["2026.json"]
H = DATA["handwriting.json"]
counts = collections.Counter()
changes = []          # (path, field) for overlay/report sync
warnings = []
replacements = []     # (kind, old, new, path)
DRY = "--dry-run" in sys.argv
ALT_ROUTES = {"alternative", "editorial_2026_alternative",
              "illustrate", "illustrate_and_evaluate"}


def records2026(de=None):
    for d, dv in D.items():
        if de and d != de:
            continue
        for st, sv in dv["stances"].items():
            for sec, val in sv.items():
                if sec in ("intro", "conclusion"):
                    for slot, r in val.items():
                        yield (f"2026.json/{d}/stances/{st}/{sec}/{slot}",
                               st, sec, "-", slot, r)
                elif isinstance(val, dict) and sec != "route_labels":
                    for rt, slots in val.items():
                        if isinstance(slots, dict):
                            for slot, r in slots.items():
                                if isinstance(r, dict) and "en" in r:
                                    yield (f"2026.json/{d}/stances/{st}/"
                                           f"{sec}/{rt}/{slot}",
                                           st, sec, rt, slot, r)


def records_handwriting():
    for side, slots in H.items():
        for slot, r in slots.items():
            yield (f"handwriting.json/{side}/{slot}", side, slot, r)


def _set(path, rec, field, new):
    if rec.get(field) == new:
        return
    rec[field] = new
    changes.append((path, field))
    counts[f"changed_{field}"] += 1


def S(de, st, sec, slot, en=None, vi=None, idea=None, words=None,
      title=None, routes=None):
    sv = D[de]["stances"][st]
    targets = []
    if sec in ("intro", "conclusion"):
        targets.append((f"2026.json/{de}/stances/{st}/{sec}/{slot}",
                        sv[sec][slot]))
    else:
        for rt, slots in sv[sec].items():
            if slot in slots and (routes is None or rt in routes):
                targets.append((f"2026.json/{de}/stances/{st}/{sec}/"
                                f"{rt}/{slot}", slots[slot]))
    if not targets:
        warnings.append(f"missing {de} {st} {sec} {slot} {routes}")
        return
    for path, rec in targets:
        for field, new in (("en", en), ("vi", vi), ("idea", idea),
                           ("title", title)):
            if new is not None:
                _set(path, rec, field, new)
        if words is not None and rec["words"] != list(words):
            rec["words"] = list(words)
            changes.append((path, "words"))
            counts["changed_words"] += 1


# ------------------------------------------------ strict cue detector
VERBS = set(r31.VERBS)
AUX = set(r31.AUX)
MODAL = set(r31.MODAL)
PREP = set(r31.PREP)
DET = set(r31.DET)
CONJ = set(r31.CONJ)
ADJ = set(r31.ADJ)
FINITE = AUX | MODAL
COMP = set(
    "faster slower better worse greater higher lower fewer bigger "
    "smaller stronger weaker easier harder longer shorter wider "
    "narrower deeper heavier lighter richer poorer safer healthier "
    "happier busier earlier later sooner further farther more less"
    .split())
NOUN_HOMOGRAPH = set(
    "work form shape attempt use access support change increase "
    "decrease result effect impact influence pressure focus approach "
    "design plan report review study research practice exercise "
    "experience control cost price value level rate risk benefit harm "
    "damage loss gain growth development education health care service "
    "system process programme program course class lesson subject topic "
    "issue problem question answer example reason way thing place time "
    "day week month year hour minute word letter number policy measure "
    "method solution alternative option choice decision action step "
    "stage phase area field sector industry business company "
    "organisation organization institution school university college "
    "hospital facility network route road street building home house "
    "room office shop market product material resource tool device "
    "machine vehicle car bus train flight trip journey transport "
    "traffic safety security freedom justice equality opportunity "
    "ability skill knowledge information data evidence science "
    "technology language culture history society economy environment "
    "nature animal species plant food water energy money income wage "
    "salary tax law rule standard quality quantity amount range "
    "variety type kind sort part piece degree extent ratio proportion "
    "percentage majority minority population community family parent "
    "child student teacher worker employee employer customer patient "
    "visitor resident citizen official agency government authority "
    "council department ministry committee group team record check "
    "limit demand practice writing reading speaking listening watching "
    "driving housing funding training teaching learning living "
    "retirement employment unemployment judgement judgment behaviour "
    "behavior inclusion homelessness awareness confidence independence "
    "flexibility responsibility entertainment object point meaning "
    "coverage role society supply business lending rail design "
    "publication health classroom evening discussion opportunity "
    "chain service stage count rule library care promise past "
    "future present gathering finding funds places values costs "
    "reports experiences limits backup timetable proposal unit core "
    "walk drive block budget test offer claim shift use arrangement "
    "workshop freeze journey exchange figure print help fit conduct "
    "waste account neighbourhood apartment science council income "
    "evening classroom lunch delivery class tree gains designs "
    "studies drafts openings links hours charges interviews labels "
    "books returns matters supplies turns lives estimates imports "
    "exports finance fabric approval vacancy session produce floor "
    "provision refund screen protection economies cycles scales "
    "safety bus".split())
PLURAL_NOUN = set(
    "people children students pupils workers users patients visitors "
    "families parents teachers officials agencies services tools "
    "standards candidates decisions interventions goods products habits "
    "routines values skills jobs occupations crimes risks drivers "
    "journeys towns cities countries systems records errors shops "
    "residents processes spaces incomes attitudes conditions societies "
    "customers benefits costs effects results changes opportunities "
    "resources activities programmes courses classes lessons subjects "
    "topics issues problems questions answers examples reasons ways "
    "things places times days weeks months hours minutes words letters "
    "numbers levels rates prices wages salaries taxes rules laws "
    "policies measures methods approaches solutions alternatives "
    "options choices actions steps stages phases areas fields sectors "
    "industries businesses companies organisations organizations "
    "institutions schools universities colleges hospitals facilities "
    "networks routes roads streets buildings homes houses rooms "
    "offices markets materials devices machines vehicles cars buses "
    "trains flights trips trends games advantages disadvantages "
    "relationships friendships qualifications responsibilities "
    "expectations circumstances situations experiences memories "
    "abilities technologies languages cultures traditions customs "
    "beliefs behaviours behaviors patterns structures ingredients "
    "dishes meals foods items objects slips notes forms replies "
    "comments chains breaks plans concerns sessions trips walks "
    "drives blocks calls launches functions budgets wear fits rises "
    "entertainment challenges demands tests faces accounts shifts "
    "claims signals causes rewards needs stops trips counts funds "
    "places values costs reports experiences limits imports exports "
    "gains designs studies drafts openings links hours charges "
    "interviews labels books returns matters supplies turns lives "
    "estimates economies cycles scales delays concerns shortages residents pauses text".split())
NOUN_SUFFIX = ("ment", "ness", "tion", "sion", "ance", "ence",
               "ship", "hood", "dom", "ism", "ist", "ity", "age",
               "ure", "sis")
GOV = {}


def _gov(heads, preps):
    for h in heads.split():
        forms = ([h] if h in NOUN_HOMOGRAPH or h in ADJ
                 else r25._r23._verb_forms(h))
        for f in forms:
            GOV.setdefault(f, set()).update(preps)


_gov("depend rely focus concentrate insist", ["on"])
_gov("benefit recover suffer separate distinguish differ graduate "
     "retire resign escape", ["from"])
_gov("result lead contribute belong refer respond react adapt "
     "adjust object amount", ["to"])
_gov("consist approve accuse", ["of"])
_gov("apply listen participate succeed specialise specialize "
     "invest engage believe", ["in", "to", "for"])
_gov("cope deal comply interfere", ["with"])
_gov("worry care think dream talk speak", ["about", "of", "for", "to"])
_gov("ask search prepare account allow call wait hope", ["for"])
_gov("aim point", ["at", "to", "for"])
_gov("move fall turn convert translate divide split",
     ["to", "into", "on"])
_gov("extend", ["beyond", "to"])
_gov("argue claim suggest show indicate mean expect assume suppose "
     "believe think say note state report find", ["that"])
for _h, _ps in {
        "attention": ["to"], "access": ["to"], "response": ["to"],
        "solution": ["to"], "alternative": ["to"],
        "approach": ["to"], "effect": ["on"], "impact": ["on"],
        "influence": ["on"], "pressure": ["on"],
        "dependence": ["on"], "focus": ["on"], "reason": ["for"],
        "need": ["for"], "demand": ["for"], "support": ["for"],
        "respect": ["for"], "concern": ["about", "for"],
        "evidence": ["of", "for", "from"], "example": ["of"],
        "lack": ["of"], "amount": ["of"], "number": ["of"],
        "range": ["of"], "risk": ["of"], "chance": ["of"],
        "opportunity": ["to", "for"], "ability": ["to"],
        "decision": ["to"], "attempt": ["to"],
        "available": ["from", "to", "for"],
        "unavailable": ["from"], "responsible": ["for"],
        "aware": ["of"], "capable": ["of"], "similar": ["to"],
        "different": ["from"], "equal": ["to"],
        "relevant": ["to", "for"], "essential": ["for", "to"],
        "necessary": ["for", "to"], "important": ["for", "to"],
        "useful": ["for", "to", "in"], "difficult": ["to", "for"],
        "likely": ["to"], "able": ["to"], "willing": ["to"],
        "ready": ["to"], "safe": ["for"], "suitable": ["for"],
        "appropriate": ["for"], "affordable": ["for"],
        "accessible": ["to", "for"], "free": ["from"],
        "full": ["of"], "proud": ["of"], "afraid": ["of"],
        "sure": ["of", "that"], "certain": ["that"],
        "interested": ["in"], "involved": ["in"],
        "engaged": ["in"], "based": ["on"],
        "dependent": ["on"], "reliant": ["on"],
        "harmful": ["to"], "beneficial": ["to", "for"],
        "vital": ["for", "to"], "crucial": ["for", "to"],
        "eligible": ["for"],
}.items():
    GOV.setdefault(_h, set()).update(_ps)
LOCATIVE_IN = set()
for _v in ("enter select put place insert attach file store write "
           "type record add move").split():
    LOCATIVE_IN |= r25._r23._verb_forms(_v)
LOCATIVE_TO_FROM = set()
for _v in ("send take bring remove transfer return deliver add "
           "remove").split():
    LOCATIVE_TO_FROM |= r25._r23._verb_forms(_v)
CLAUSE_COMPLEMENT_END = set(
    "comes come depends depend happens happen occurs occur arises "
    "arise emerges emerge matters matter counts count works work "
    "begins begin starts start ends end continues continue remains "
    "remain stays stay seems seem appears appear feels feel looks "
    "look sounds sound becomes become proves prove grows grow falls "
    "fall rises rise increases increase decreases decrease changes "
    "change improves improve worsens worsen succeeds succeed fails "
    "fail".split())
STANCE_VERBS = set(
    "agree disagree support oppose believe consider regard think "
    "favour favor prefer".split())
ADJ_HEAD = set(
    "simple single certain particular specific general common "
    "ordinary regular normal typical special main major minor full "
    "free clear essential important necessary possible difficult "
    "easy hard local national international global social political "
    "economic cultural historical environmental technological "
    "scientific medical educational professional flexible short-term "
    "long-term".split())
IRREG_PAST = set(
    "went came took gave made found left kept held stood sat taught "
    "caught bought sought fought thought brought became began chose "
    "drove fell felt grew knew led lost met paid ran said saw sent "
    "spent spoke told understood won wrote had did was were".split())


def _is_finite_lexical(t):
    if t in PLURAL_NOUN or t.endswith(NOUN_SUFFIX):
        return False
    if t in VERBS and t.endswith("s") and not t.endswith(
            ("ss", "us", "is")):
        return True
    return t in IRREG_PAST


def cue_defect32(en, cue):
    """Strict complete-collocation defect kind or None."""
    ct = r25.cue_tokens(cue)
    if not ct:
        return "empty"
    span = r25._cue_span(en, cue)
    if span is None:
        return "not_in_en"
    etoks, start, end = span
    lows = [t[0].lower() for t in etoks]
    prev = lows[start - 1] if start else ""
    nxt = lows[end + 1] if end + 1 < len(lows) else ""
    if len(cue.split()) > 6:
        return "over6"
    if len(ct) == 1:
        return ("single_verb" if ct[0] in VERBS | FINITE
                else "single_token")
    d31 = r31.cue_defect(en, cue)
    if d31:
        # r31 end_function on "at least 18" (digit excluded from
        # cue_tokens) is a false positive: complete phrase
        if not (d31 == "end_function" and ct[-1] == "least" and
                nxt.isdigit()):
            return "r31:" + d31
    last = ct[-1]
    # both/either/neither without its pair; though clauses;
    # end pronoun / one (another cut) / time-noun tail
    if "both" in ct and "and" not in ct and nxt == "and":
        return "both_without_and"
    if "either" in ct and "or" not in ct and nxt == "or":
        return "either_without_or"
    if "neither" in ct and "nor" not in ct and nxt == "nor":
        return "neither_without_nor"
    if any(x in ct for x in ("though", "whereas")):
        return "subordinate_clause"
    if last in ("they", "he", "she", "we", "you", "i"):
        return "pronoun_end"
    if last == "one" and nxt == "another":
        return "dangling_end"
    if last in ("months", "years", "weeks", "days") and \
            len(ct) >= 2 and ct[-2] not in PREP | DET and \
            not any(x in ct for x in ("for", "over", "during",
                                      "after", "before", "in")) and \
            not any(x in VERBS | MODAL | AUX for x in ct[:-1]):
        return "time_tail"
    if last in ("even", "also", "just", "routinely", "typically",
                "normally", "progressively") and len(ct) >= 2:
        return "dangling_adverb_end"
    if last in ("already", "still", "often", "always", "usually",
                "sometimes", "rarely", "frequently", "regularly",
                "generally", "mainly", "largely", "increasingly",
                "gradually", "steadily", "directly", "entirely",
                "simply", "merely", "especially", "particularly",
                "formally", "commercially", "physically",
                "unevenly", "genuinely", "truly", "really",
                "actually", "basically", "essentially") and \
            nxt and nxt[0].isalpha() and \
            nxt not in PREP | CONJ | MODAL | AUX:
        return "dangling_adverb_end"
    if last == "long" and len(ct) >= 2 and \
            ct[-2] in NOUN_HOMOGRAPH | PLURAL_NOUN:
        return "dangling_adverb_end"
    if cue.rstrip().endswith(("'s", "’s", "'", "’")):
        return "possessive_end"
    if "," in cue and not any(x in ct for x in ("and", "or")):
        # adjective list before noun head (flexible,
        # task-specific practice) is a complete NP
        if not (len(ct) == 3 and ct[-1] in
                NOUN_HOMOGRAPH | PLURAL_NOUN and
                ct[0] in ADJ and "-" in ct[1]):
            return "comma_fragment"
    if ", but " in cue.lower() or ", so " in cue.lower():
        return "subordinate_clause"
    if len(ct) >= 2 and ct[-2] == "than" and last in (
            "it", "they", "he", "she", "we", "you", "this",
            "that", "these", "those"):
        return "than_clause_cut"
    if ct[0] in ("well", "even", "just", "also", "still") and \
            len(ct) >= 2 and ct[1] in DET:
        return "dangling_start"
    if ct[0] in ("is", "are", "was", "were") and len(ct) >= 2 and \
            ct[1] in ("one", "that", "this", "it", "there"):
        return "copula_fragment_start"
    if len(ct) >= 3 and ct[-2] in ("or", "and") and \
            ct[-3] in ADJ | {"unmet", "available", "possible",
                              "necessary", "important",
                              "essential", "useful", "safe",
                              "difficult", "easy", "hard",
                              "likely", "able", "willing",
                              "ready", "free"} and \
            last in NOUN_HOMOGRAPH | PLURAL_NOUN:
        return "coordination_fragment"
    if len(ct) >= 3 and ct[1] in ("or", "and") and \
            ct[0] not in VERBS | ADJ | DET | PREP and \
            ct[2] in VERBS and ct[2] not in \
            NOUN_HOMOGRAPH | PLURAL_NOUN:
        return "coordination_fragment"
    if len(ct) >= 3 and ct[-2] == "than":
        return "than_clause_cut"
    # NP + to/into + NP fragment (other people to danger,
    # lesson into evening, jobs to towns)
    if len(ct) >= 4 and not any(
            x in VERBS | MODAL | AUX for x in ct) and \
            any(ct[i] in ("to", "into") and
                ct[i - 1] in NOUN_HOMOGRAPH | PLURAL_NOUN | {
                    "people", "lesson", "jobs", "students",
                    "children", "workers", "users", "patients",
                    "visitors", "families", "parents",
                    "teachers", "officials", "individuals"}
                for i in range(1, len(ct) - 1)):
        return "np_pp_fragment"
    if ct[0] in ("aside", "apart") and \
            len(ct) >= 2 and ct[1] not in VERBS | MODAL | AUX:
        return "dangling_start"
    if ct[0] in ("together", "alone") and len(ct) >= 2 and \
            ct[1] in MODAL | AUX | VERBS:
        return "dangling_start"
    if ct[0] == "to" and len(ct) >= 3 and \
            any(x in MODAL | AUX for x in ct[2:]):
        return "infinitive_clause_fragment"
    if ", so " in cue.lower() or cue.lower().startswith("so "):
        return "subordinate_clause"
    if len(ct) >= 3 and ct[1] == "and" and \
            ct[0] in ADJ and ct[2] in DET | ADJ:
        return "adj_coordination_fragment"
    if len(ct) >= 3 and ct[-2] == "and" and \
            last in VERBS and last not in PLURAL_NOUN and \
            (last not in NOUN_HOMOGRAPH or last in (
                "place", "measure", "control", "use", "match",
                "change", "increase", "decrease", "support",
                "work", "study", "research", "practice",
                "exercise", "experience", "focus", "approach",
                "design", "plan", "report", "review", "cost",
                "price", "value", "level", "rate", "risk",
                "benefit", "harm", "damage", "loss", "gain",
                "growth", "need", "want")) and \
            not last.endswith(("ed", "ing")) and \
            last not in ("sent", "written", "spoken", "broken",
                         "forgotten", "understood", "begun",
                         "thrown", "sold", "told", "heard",
                         "meant", "led", "paid", "built", "won",
                         "lost", "met", "seen", "known", "had",
                         "done", "said", "got", "chosen", "felt",
                         "grown", "become", "thought", "brought",
                         "found", "left", "kept", "held", "stood",
                         "sat", "gone", "come", "taught", "caught",
                         "bought", "sought", "fought", "made",
                         "taken", "given") and \
            nxt and nxt[0].isalpha() and \
            nxt not in CONJ | MODAL | AUX | PREP:
        return "coordination_verb_end"
    if len(ct) >= 3 and ct[-2] == "as" and \
            last in ("children", "people", "students", "adults",
                     "workers", "users", "patients", "visitors",
                     "families", "parents", "teachers",
                     "officials", "individuals", "residents"):
        return "subordinate_clause"
    if last in ("qualified", "trained", "skilled", "experienced",
                "educated", "employed", "unemployed", "retired",
                "regulated", "specialised", "specialized") and \
            len(ct) >= 2 and ct[-2] in PREP | DET | ADJ:
        return "adj_before_head"
    if last.endswith("ing") and last not in (
            "spending", "learning", "teaching", "training",
            "funding", "planning", "building", "housing",
            "reading", "writing", "listening", "speaking",
            "thinking", "feeling", "living", "working",
            "studying", "banking", "shopping", "socialising",
            "socializing", "recycling", "cooking", "cleaning",
            "farming", "fishing", "hunting", "travelling",
            "traveling", "driving", "parking", "waiting",
            "meeting", "training", "coaching", "mentoring") and \
            len(ct) >= 2 and ct[-2] in ADJ | DET and \
            nxt and nxt[0].isalpha() and \
            nxt not in PREP | CONJ | MODAL | AUX:
        return "gerund_object_cut"
    if ct[0] in ("even", "just", "also", "still") and \
            len(ct) >= 3 and ct[1] in ADJ and \
            ct[2] in NOUN_HOMOGRAPH | PLURAL_NOUN:
        return "dangling_start"
    if len(ct) >= 3 and ct[1] == "to" and \
            ct[0] in ("anyone", "someone", "everyone", "no-one",
                      "nobody", "anybody", "somebody",
                      "everybody") and ct[2] in VERBS:
        return "np_to_infinitive_fragment"
    if len(ct) >= 3 and ct[1] in ("and", "or") and \
            ct[0] in NOUN_HOMOGRAPH | PLURAL_NOUN and \
            ct[2] in DET:
        return "coordination_fragment"
    if len(ct) >= 3 and ct[-2] in ("or", "and") and \
            last in VERBS and last not in \
            NOUN_HOMOGRAPH | PLURAL_NOUN and \
            not last.endswith(("ed", "ing")) and last not in (
                "sent", "written", "spoken", "broken",
                "forgotten", "understood", "begun", "thrown",
                "sold", "told", "heard", "meant", "led", "paid",
                "built", "won", "lost", "met", "seen", "known",
                "had", "done", "said", "got", "chosen", "felt",
                "grown", "become", "thought", "brought", "found",
                "left", "kept", "held", "stood", "sat", "gone",
                "come", "taught", "caught", "bought", "sought",
                "fought", "made", "taken", "given"):
        return "coordination_verb_end"
    if last in ("one", "ones") and len(ct) >= 2 and \
            ct[-2] in PREP | DET | ADJ:
        return "dangling_end"
    if last in ("highly", "very", "quite", "rather", "almost",
                "nearly", "too", "so", "such", "more", "less",
                "most", "least", "much", "far", "well") and \
            len(ct) >= 2:
        return "dangling_adverb_end"
    if last in ("monthly", "weekly", "daily", "annual",
                "yearly", "hourly", "regular", "frequent",
                "occasional", "rare", "common", "usual",
                "normal", "typical", "special", "particular",
                "specific", "main", "major", "minor", "full",
                "clear", "essential", "important", "necessary",
                "possible", "difficult", "easy", "hard",
                "likely", "able", "willing", "ready", "free",
                "safe", "suitable", "appropriate", "affordable",
                "accessible", "reliable", "realistic",
                "attractive", "expensive", "effective",
                "efficient", "practical", "useful", "valuable",
                "significant", "substantial", "considerable",
                "serious", "strong", "weak") and len(ct) >= 2 and \
            ct[-2] in DET | ADJ | PREP and nxt and \
            nxt[0].isalpha() and nxt not in PREP | CONJ | \
            MODAL | AUX:
        return "adj_before_head"
    if len(ct) >= 2 and ct[-2] in ("come", "comes", "came") and \
            last in ("first", "second", "third", "last", "next"):
        pass
    elif last in ("become", "becomes", "became", "remain",
                  "remains", "remained", "seem", "seems",
                  "seemed", "appear", "appears", "appeared",
                  "look", "looks", "looked", "sound", "sounds",
                  "sounded", "feel", "feels", "felt", "stay",
                  "stays", "stayed", "grow", "grows", "grew",
                  "turn", "turns", "turned", "prove", "proves",
                  "proved", "go", "goes", "went", "come",
                  "comes", "came") and len(ct) >= 2 and \
            ct[-2] not in MODAL | AUX | VERBS:
        return "verb_complement_cut"
    elif len(ct) >= 2 and ct[-2] in ("become", "becomes",
                                   "became", "remain", "remains",
                                   "remained", "seem", "seems",
                                   "seemed", "appear", "appears",
                                   "appeared", "look", "looks",
                                   "looked", "sound", "sounds",
                                   "sounded", "feel", "feels",
                                   "felt", "stay", "stays",
                                   "stayed", "grow", "grows",
                                   "grew", "turn", "turns",
                                   "turned", "prove", "proves",
                                   "proved", "go", "goes", "went",
                                   "come", "comes", "came"):
        return "verb_complement_cut"
    if last in ("engaging", "performing", "dangerous",
                "repetitive", "computer", "specialised",
                "specialized", "therefore", "however",
                "moreover", "nevertheless", "meanwhile",
                "consequently", "instead", "rather") and \
            len(ct) >= 2:
        return "dangling_end"
    if len(ct) >= 2 and ct[-2] in MODAL | AUX and \
            last in ("therefore", "however", "moreover",
                     "nevertheless", "meanwhile", "consequently",
                     "instead", "rather", "also", "even", "just",
                     "still", "already", "often", "always",
                     "usually", "sometimes", "rarely",
                     "routinely", "typically", "normally",
                     "generally", "frequently", "regularly",
                     "mainly", "largely", "increasingly",
                     "gradually", "steadily", "progressively",
                     "directly", "entirely", "simply", "merely",
                     "especially", "particularly", "formally",
                     "commercially", "physically", "unevenly",
                     "genuinely", "truly", "really", "actually",
                     "basically", "essentially"):
        return "dangling_adverb_end"
    if ct[0] in ("even", "just", "also", "still") and \
            len(ct) >= 2:
        return "dangling_start"
    if len(ct) >= 2 and ct[-2] in ("before", "after", "until",
                                   "since", "as", "if", "when",
                                   "while", "because", "although",
                                   "unless", "though") and \
            last in ("it", "they", "he", "she", "we", "you",
                     "there", "children", "people", "students",
                     "adults", "workers", "users", "patients",
                     "visitors", "families", "parents",
                     "teachers", "officials", "individuals",
                     "residents"):
        return "subordinate_clause"
    if last in ("check", "assess", "review", "examine",
                "investigate", "consider", "decide",
                "determine", "identify", "establish",
                "confirm", "verify", "test", "measure",
                "evaluate", "analyse", "analyze", "compare",
                "explain", "describe", "discuss", "argue",
                "claim", "suggest", "show", "indicate",
                "mean", "hope", "assume", "suppose", "believe",
                "know", "understand", "remember", "forget",
                "notice", "realise", "realize", "recognise",
                "recognize") and nxt in (
            "when", "where", "whether", "how", "why", "what",
            "which", "who", "that"):
        return "verb_complement_cut"
    if last in ("likely", "able", "willing", "ready", "free",
                "difficult", "easy", "hard", "possible",
                "necessary", "important", "essential",
                "useful", "safe", "affordable", "accessible",
                "reliable", "realistic", "attractive",
                "expensive", "effective", "efficient",
                "practical", "valuable", "significant",
                "substantial", "considerable", "serious",
                "strong", "weak", "normal", "common",
                "ordinary", "regular", "typical", "special",
                "particular", "specific", "main", "major",
                "minor", "full", "clear") and nxt in (
            "that", "to", "for", "as", "than"):
        return "adj_complement_cut"
    if last == "than":
        return "than_clause_cut"
    if ct[0] == "to" and len(ct) >= 3 and ct[2] in (
            "differ", "differs", "change", "changes", "rise",
            "rises", "fall", "falls", "increase", "increases",
            "decrease", "decreases", "improve", "improves",
            "worsen", "worsens", "remain", "remains", "seem",
            "seems", "appear", "appears", "become", "becomes",
            "exist", "exists", "occur", "occurs", "happen",
            "happens", "arise", "arises", "emerge", "emerges",
            "matter", "matters", "count", "counts", "need",
            "needs", "require", "requires", "work", "works",
            "live", "lives", "play", "plays", "speak",
            "speaks", "listen", "listens", "read", "reads",
            "write", "writes", "learn", "learns", "teach",
            "teaches", "help", "helps", "support", "supports",
            "start", "starts", "end", "ends", "continue",
            "continues", "stay", "stays", "look", "looks",
            "sound", "sounds", "feel", "feels", "grow",
            "grows", "prove", "proves", "come", "comes", "go",
            "goes", "arrive", "arrives", "return", "returns",
            "move", "moves", "travel", "travels", "wait",
            "waits", "sleep", "sleeps", "wake", "wakes", "sit",
            "sits", "stand", "stands", "die", "dies",
            "express", "expresses", "proceed", "proceeds"):
        return "infinitive_clause_fragment"
    if len(ct) >= 2 and ct[0].endswith("ing") and \
            last in ("pedestrians", "residents", "students",
                     "pupils", "children", "people", "workers",
                     "users", "patients", "visitors", "families",
                     "parents", "teachers", "officials",
                     "individuals", "learners", "customers",
                     "readers", "viewers", "households",
                     "employers", "athletes", "graduates",
                     "candidates", "applicants") and nxt in (
            "how", "what", "when", "where", "whether", "why",
            "which", "who", "that", "to"):
        return "ditransitive_object_cut"
    if last in ("lending", "overcrowded", "wider", "narrower",
                "broader", "deeper", "higher", "lower",
                "longer", "shorter", "larger", "smaller",
                "bigger", "stronger", "weaker", "richer",
                "poorer", "busier", "quieter", "louder",
                "faster", "slower", "quicker", "earlier",
                "later", "engaging", "performing", "dangerous",
                "repetitive", "computer", "specialised",
                "specialized") and nxt in ("and", "or"):
        return "adj_before_head"
    if last in ("children", "people", "students", "pupils",
                "workers", "users", "patients", "visitors",
                "families", "parents", "teachers", "officials",
                "residents", "individuals") and len(ct) >= 2 and \
            ct[-2] in ("scales", "amount", "time", "text",
                       "classes", "child", "applicant", "pupil",
                       "recruit", "community", "shortages",
                       "current", "much", "many", "few",
                       "several", "various", "numerous"):
        return "np_apposition_fragment"
    if len(ct) >= 2 and ct[-2] in ("as", "than", "until",
                                   "before", "after", "since",
                                   "if", "when", "while",
                                   "because", "although",
                                   "unless", "though"):
        return "subordinate_clause"
    if last in ("development", "fixed", "precise",
                "established", "convenient", "public-transport",
                "transferable") and len(ct) >= 2 and \
            (ct[-2] in DET | ADJ | PREP | NOUN_HOMOGRAPH | \
             PLURAL_NOUN or ct[-2].endswith(
                 ("able", "ible", "al", "ic", "ive", "ous",
                  "ful", "less", "ary", "ory", "ent", "ant"))) and \
            nxt and nxt[0].isalpha():
        return "adj_before_head"
    if last in ("worth", "until", "before", "after", "since",
                "as", "than", "if", "when", "while", "because",
                "although", "unless", "though", "evade",
                "specify", "control", "match", "repay",
                "depend", "compensate", "produce", "report") and \
            len(ct) >= 2 and ct[-2] not in VERBS | {"to"} and \
            nxt and nxt[0].isalpha():
        return "adj_before_head"
    if ct[0] in ("as", "than", "until", "before", "after",
                 "since", "if", "when", "while", "because",
                 "although", "unless", "though"):
        return "subordinate_clause"
    if len(ct) >= 3 and ct[1] in ("still", "also", "even",
                                  "just", "already", "often",
                                  "always", "usually",
                                  "sometimes", "rarely",
                                  "routinely", "typically",
                                  "normally", "generally",
                                  "frequently", "regularly",
                                  "mainly", "largely",
                                  "increasingly", "gradually",
                                  "steadily", "progressively",
                                  "directly", "entirely",
                                  "simply", "merely",
                                  "especially", "particularly") and \
            ct[0] in VERBS and ct[2] in VERBS:
        return "verb_adverb_verb_fragment"
    if len(ct) >= 3 and ct[-2] in ("and", "or") and \
            last in ("produce", "report", "control", "use",
                     "match", "earn", "repay", "depend",
                     "attend", "measure", "compensate",
                     "specify", "evade", "check", "assess",
                     "review", "examine", "investigate",
                     "consider", "decide", "determine",
                     "identify", "establish", "confirm",
                     "verify", "test", "evaluate", "analyse",
                     "analyze", "compare", "explain",
                     "describe", "discuss", "argue", "claim",
                     "suggest", "show", "indicate", "mean",
                     "hope", "assume", "suppose", "believe",
                     "know", "understand", "remember",
                     "forget", "notice", "realise", "realize",
                     "recognise", "recognize"):
        return "coordination_verb_end"
    if len(ct) >= 2 and ct[-2] in ("easily", "otherwise",
                                   "directly", "entirely",
                                   "mainly", "largely",
                                   "generally", "increasingly",
                                   "regularly", "often",
                                   "already", "simply", "merely",
                                   "especially", "particularly",
                                   "frequently", "gradually",
                                   "steadily", "usually",
                                   "sometimes", "rarely",
                                   "always", "still", "just",
                                   "even", "also", "formally",
                                   "commercially", "physically",
                                   "unevenly", "genuinely",
                                   "truly", "really", "actually",
                                   "basically", "essentially",
                                   "routinely", "typically",
                                   "normally", "progressively") and \
            last in ("control", "use", "match", "earn",
                     "repay", "depend", "attend", "measure",
                     "compensate", "specify", "evade",
                     "produce", "report", "check", "assess",
                     "review", "examine", "investigate",
                     "consider", "decide", "determine",
                     "identify", "establish", "confirm",
                     "verify", "test", "evaluate", "analyse",
                     "analyze", "compare", "explain",
                     "describe", "discuss", "argue", "claim",
                     "suggest", "show", "indicate", "mean",
                     "hope", "assume", "suppose", "believe",
                     "know", "understand", "remember",
                     "forget", "notice", "realise", "realize",
                     "recognise", "recognize"):
        return "transitive_verb_end"
    if len(ct) >= 3 and ct[1] == "and" and ct[0] in ADJ and \
            ct[2] in ADJ:
        return "adj_coordination_fragment"
    if any(x in ("as", "until", "before", "after",
                 "since", "if", "when", "while", "because",
                 "although", "unless", "though")
           for x in ct[1:]) and not any(
            x in FINITE or _is_finite_lexical(x) or
            x.endswith("ed") or x in IRREG_PAST
            for x in ct[ct.index(next(
                x for x in ct[1:] if x in (
                    "as", "until", "before", "after",
                    "since", "if", "when", "while", "because",
                    "although", "unless", "though"))) + 1:]):
        # PP/comparative tail without verb (as the membership,
        # than families, until at least) is subordinate fragment
        if ct[0] != "as" or len(ct) > 3:
            return "subordinate_clause"
    if ct[0] in PREP and last.endswith("ed"):
        return "pp_clause_fragment"
    if last in ("children", "people", "students", "pupils",
                "workers", "users", "patients", "visitors",
                "families", "parents", "teachers", "officials",
                "residents", "individuals") and len(ct) >= 2 and \
            ct[-2] in ("content", "amount", "time", "text",
                       "classes", "scales", "shortages",
                       "current", "much", "many", "few",
                       "several", "various", "numerous", "child",
                       "applicant", "pupil", "recruit",
                       "community"):
        return "np_apposition_fragment"
    # clause/adverb/coordination junk starts and ends
    if ct[0] in ("whose", "which", "who", "whom", "when",
                 "where", "whether", "how", "why", "what"):
        if not (ct[0] == "how" and len(ct) >= 2 and
                ct[1] == "to"):
            return "wh_clause_fragment"
    if last in ("other", "another", "same", "own", "first",
                "second", "third", "next", "last", "previous",
                "following") and len(ct) >= 2 and \
            ct[-2] in PREP | DET | ADJ:
        return "dangling_end"
    if last in ("less", "more", "most", "least", "few",
                "several", "many", "much", "all", "both",
                "either", "neither", "each", "every", "any",
                "some", "no") and len(ct) >= 2 and \
            ct[-2] in VERBS | MODAL | AUX | PREP:
        if nxt and nxt[0].isalpha() and \
                nxt not in PREP | CONJ | MODAL | AUX:
            return "dangling_end"
    if len(ct) >= 3 and ct[-2] == "all" and \
            last.endswith("ing"):
        return "participle_fragment"
    if len(ct) >= 2 and ct[-2] in ("come", "comes", "came") and \
            last in ("first", "second", "third", "last", "next"):
        pass
    elif last in ("become", "becomes", "became", "remain",
                  "remains", "remained", "seem", "seems",
                  "seemed", "appear", "appears", "appeared",
                  "look", "looks", "looked", "sound", "sounds",
                  "sounded", "feel", "feels", "felt", "stay",
                  "stays", "stayed", "grow", "grows", "grew",
                  "turn", "turns", "turned", "prove", "proves",
                  "proved", "go", "goes", "went", "come",
                  "comes", "came") and len(ct) >= 2 and \
            ct[-2] not in MODAL | AUX | VERBS:
        return "verb_complement_cut"
    elif len(ct) >= 2 and ct[-2] in ("become", "becomes",
                                   "became", "remain", "remains",
                                   "remained", "seem", "seems",
                                   "seemed", "appear", "appears",
                                   "appeared", "look", "looks",
                                   "looked", "sound", "sounds",
                                   "sounded", "feel", "feels",
                                   "felt", "stay", "stays",
                                   "stayed", "grow", "grows",
                                   "grew", "turn", "turns",
                                   "turned", "prove", "proves",
                                   "proved", "go", "goes", "went",
                                   "come", "comes", "came") and \
            ct[0] not in VERBS | MODAL | AUX:
        return "clause_subject_verb"
    # verb + finite verb (watch matters)
    if len(ct) >= 2 and ct[-2] in VERBS and \
            last in ("matters", "counts", "differs", "remains",
                     "seems", "appears", "becomes", "exists",
                     "occurs", "happens", "arises", "emerges",
                     "rises", "falls", "increases", "decreases",
                     "changes", "improves", "worsens", "succeeds",
                     "fails", "lives", "works", "plays", "speaks",
                     "listens", "reads", "writes", "learns",
                     "teaches", "helps", "supports", "needs",
                     "requires", "starts", "ends", "continues",
                     "stays", "looks", "sounds", "feels", "grows",
                     "proves", "comes", "goes", "arrives",
                     "returns", "moves", "travels", "waits",
                     "sleeps", "wakes", "sits", "stands", "dies"):
        return "verb_finite_fragment"
    # NP + NP apposition / ditransitive fragment (scales
    # individuals, pupil the same ear, amount of time children)
    if not any(x in MODAL | AUX for x in ct):
        for i in range(1, len(ct)):
            if ct[i] in ("the", "a", "an") and \
                    ct[i - 1] in NOUN_HOMOGRAPH | PLURAL_NOUN and \
                    ct[0] not in VERBS and \
                    not ct[0].endswith("ing") and \
                    not any(x in PREP | CONJ | VERBS
                            for x in ct[:i - 1]):
                return "np_apposition_fragment"
        if last in ("children", "people", "students", "pupils",
                    "workers", "users", "patients", "visitors",
                    "families", "parents", "teachers",
                    "officials", "teenager", "individuals") and \
                len(ct) >= 2 and \
                ct[-2] in NOUN_HOMOGRAPH | PLURAL_NOUN | ADJ | DET:
            if ct[0] not in ("future", "young", "too",
                             "community") and \
                    ct[-2] in NOUN_HOMOGRAPH | PLURAL_NOUN and \
                    not any(x in MODAL | AUX | CONJ
                            for x in ct[:-1]):
                return "np_apposition_fragment"
        if ct[0] in ("child", "applicant", "pupil",
                     "recruit", "scales", "amount",
                     "classes") and len(ct) >= 2 and \
                not any(x in MODAL | AUX for x in ct):
            if ct[0] in ("amount", "much", "classes") or \
                    ct[1] in NOUN_HOMOGRAPH | PLURAL_NOUN | ADJ or \
                    ct[1].endswith(("able", "ible", "al", "ic",
                                    "ive", "ous", "ful", "less",
                                    "ary", "ory", "ent", "ant")):
                return "np_apposition_fragment"
        if len(ct) >= 3 and ct[0] in PLURAL_NOUN and \
                ct[-1] in ("children", "people", "students",
                           "pupils", "workers", "users",
                           "patients", "visitors", "families",
                           "parents", "teachers", "officials",
                           "residents", "individuals") and \
                not any(x in VERBS | MODAL | AUX | PREP | CONJ
                        for x in ct):
            return "np_apposition_fragment"
        # NP + NP ditransitive tail (a child access, the
        # applicant access, pupil the same ear)
        if len(ct) >= 3 and ct[0] in ("a", "an", "the") and \
                ct[1] in ("child", "applicant", "pupil",
                          "student", "person", "shopper",
                          "patient", "visitor", "worker") and \
                ct[2] in NOUN_HOMOGRAPH | PLURAL_NOUN | DET:
            return "np_apposition_fragment"
    # before/after/until/since/as/if/when/while + subject + verb
    for i, t in enumerate(ct):
        if t in ("before", "after", "until", "since", "as",
                 "if", "when", "while", "because", "although",
                 "unless", "though") and i + 2 < len(ct):
            if any(x in FINITE or _is_finite_lexical(x) or
                   x.endswith("ed") or x in IRREG_PAST or x in (
                       "needs", "requires", "matters", "counts",
                       "differs", "remains", "seems", "appears",
                       "becomes", "exists", "occurs", "happens",
                       "rises", "falls", "increases", "decreases",
                       "changes", "improves", "worsens",
                       "succeeds", "fails", "lives", "works",
                       "plays", "reads", "writes", "learns",
                       "teaches", "helps", "supports", "starts",
                       "ends", "continues", "stays", "looks",
                       "sounds", "feels", "grows", "proves",
                       "comes", "goes", "arrives", "returns",
                       "moves", "travels", "waits", "sleeps",
                       "wakes", "sits", "stands", "dies", "proceeds", "continues")
                   for x in ct[i + 2:]):
                return "subordinate_clause"
        if t in ("before", "after", "until", "since", "as",
                 "if", "when", "while", "because", "although",
                 "unless", "though") and i == len(ct) - 2 and \
                ct[i + 1] in ("it", "they", "he", "she", "we",
                              "you", "there"):
            return "subordinate_clause"
    if ct[0] in PREP and any(x in AUX | MODAL for x in ct):
        return "pp_clause_fragment"
    # adjective/participle end severed from head noun, and
    # noun-modifier end severed from head noun
    ADJ_LIKE = ADJ | ADJ_HEAD | COMP | set(
        "assigned imported advanced independent safe wider full "
        "different formal risky further flexible short-term "
        "long-term social local financial commonly stated shared "
        "similar enough existing remaining following preceding "
        "lending overcrowded fuller early eligible "
        "written spoken broken forgotten understood begun thrown "
        "sold told heard meant led paid built won lost met seen "
        "known had done said got chosen felt grown become thought "
        "brought found left kept held stood sat gone come taught "
        "caught bought sought fought available uncertain concrete "
        "common productive itself regulated qualified trained "
        "skilled experienced educated employed unemployed retired "
        "unfair fair just unjust equal unequal fragile".split())
    adj_like = (last in ADJ_LIKE or last.endswith(
        ("al", "ic", "ive", "ous", "ful", "less", "able",
         "ible"))) and not last.endswith(NOUN_SUFFIX)
    if adj_like and last not in NOUN_HOMOGRAPH:
        has_verb = any(x in VERBS | FINITE for x in ct[:-1])
        if nxt and nxt[0].isalpha() and nxt not in \
                PREP | CONJ | MODAL | AUX and \
                nxt not in ("even", "also", "just", "still",
                            "already", "often", "always",
                            "usually", "sometimes", "rarely",
                            "routinely", "typically", "normally",
                            "generally", "frequently", "regularly",
                            "mainly", "largely", "increasingly",
                            "gradually", "steadily",
                            "progressively", "directly",
                            "entirely", "simply", "merely",
                            "especially", "particularly") and \
                not nxt.endswith("ly") and \
                (nxt not in VERBS or nxt in \
                 NOUN_HOMOGRAPH | PLURAL_NOUN or
                 nxt.endswith(("ing", "s")) or nxt in (
                     "work", "employment", "housing", "teaching",
                     "learning", "training", "funding", "planning",
                     "building", "care", "support", "help",
                     "assistance", "guidance", "advice",
                     "information", "evidence", "research",
                     "study", "practice", "experience", "control",
                     "access", "use", "change", "increase",
                     "decrease", "result", "effect", "impact",
                     "influence", "pressure", "focus", "approach",
                     "design", "plan", "report", "review", "cost",
                     "price", "value", "level", "rate", "risk",
                     "benefit", "harm", "damage", "loss", "gain",
                     "growth", "need", "want", "share", "portion",
                     "part", "amount", "number", "recall",
                     "memory", "knowledge", "understanding",
                     "awareness", "confidence", "trust", "attention",
                     "interest", "concern", "respect", "recognition",
                     "approval", "acceptance", "tolerance",
                     "patience", "courage", "strength", "weakness",
                     "health", "wealth", "happiness", "success",
                     "failure", "progress", "development",
                     "improvement", "decline", "reduction", "rise",
                     "fall", "influences", "guides", "history", "function", "range", "housing",
                     "context", "objects")):
            return "adj_before_head"
        if not has_verb and nxt in CONJ | {"", ".", ",", ";"}:
            if ct[0] in ("not", "mainly", "largely", "more",
                         "less", "very", "quite", "rather",
                         "almost", "nearly", "commercially",
                         "formally", "physically", "costly",
                         "neither", "free", "difficult", "easy",
                         "hard", "able", "likely", "willing",
                         "ready", "safe", "suitable",
                         "appropriate", "affordable",
                         "accessible", "reliable", "realistic",
                         "attractive", "expensive", "effective",
                         "efficient", "practical", "useful",
                         "valuable", "significant", "substantial",
                         "considerable", "serious", "strong",
                         "weak", "normal", "common", "ordinary",
                         "regular", "typical", "special",
                         "particular", "specific", "main",
                         "major", "minor", "full", "clear",
                         "essential", "important", "necessary",
                         "possible"):
                pass
            elif len(ct) >= 2 and ct[-2] in \
                    NOUN_HOMOGRAPH | PLURAL_NOUN:
                pass  # postpositive adjective (teacher present)
            else:
                return "adj_end_np"
        if nxt in ("and", "or") and has_verb and last in (
                "early", "late", "recent", "current", "modern",
                "traditional", "ancient", "contemporary", "small",
                "large", "big", "high", "low", "long", "short",
                "wide", "narrow", "broad", "deep", "heavy",
                "light", "rich", "poor", "busy", "quiet", "loud",
                "fast", "slow", "quick", "rapid", "gradual",
                "sudden", "immediate", "direct", "indirect",
                "formal", "informal", "rural", "urban", "foreign",
                "domestic", "personal", "individual",
                "collective", "mutual", "shared", "joint", "sole",
                "single", "double", "multiple", "various",
                "numerous", "true", "false", "right", "wrong",
                "healthy", "separate", "additional", "specialist",
                "distinctive", "flexible", "fragile", "unfair",
                "fair", "just", "unjust", "equal", "unequal",
                "regulated", "qualified", "trained", "skilled",
                "experienced", "educated", "employed",
                "unemployed", "retired", "lending",
                "overcrowded", "wider", "narrower", "broader",
                "deeper", "higher", "lower", "longer",
                "shorter", "larger", "smaller", "bigger",
                "stronger", "weaker", "richer", "poorer",
                "busier", "quieter", "louder", "faster",
                "slower", "quicker", "earlier", "later"):
            return "adj_before_head"
        if nxt in PREP | {"to"} and not has_verb and \
                ct[0] not in ("not", "mainly", "largely", "more",
                              "less", "free", "difficult", "easy",
                              "hard", "able", "likely", "willing",
                              "ready", "safe", "suitable",
                              "appropriate", "affordable",
                              "accessible", "reliable",
                              "realistic", "attractive",
                              "expensive", "effective",
                              "efficient", "practical", "useful",
                              "valuable", "significant",
                              "substantial", "considerable",
                              "serious", "strong", "weak",
                              "normal", "common", "ordinary",
                              "regular", "typical", "special",
                              "particular", "specific", "main",
                              "major", "minor", "full", "clear",
                              "essential", "important",
                              "necessary", "possible"):
            return "adj_end_np"
    MODIFIER_NOUN = set(
        "supply business lending rail design publication health "
        "classroom evening food school paper permission routine "
        "digital social public private local national global "
        "general common special particular specific main major "
        "minor full free clear essential important necessary "
        "possible difficult easy hard better second further "
        "future later early recent current modern traditional "
        "ancient contemporary small large big high low long "
        "short wide narrow broad deep heavy light rich poor "
        "happy sad busy quiet loud fast slow quick rapid "
        "gradual sudden immediate direct indirect formal "
        "informal rural urban foreign domestic personal "
        "individual collective mutual shared joint sole single "
        "double multiple various numerous true false right "
        "wrong safe healthy affordable accessible reliable "
        "realistic attractive expensive effective efficient "
        "practical useful valuable significant substantial "
        "considerable serious strong weak separate additional "
        "specialist distinctive flexible delivery class tree "
        "evening classroom lunch apartment science council "
        "income neighbourhood guided core safety bus computer "
        "lending training hospital market".split())
    HEAD_NOUN = PLURAL_NOUN | set(
        "care library services stage counts rule discussion "
        "opportunities chains accommodation range facilities "
        "cost part stage counts fuel novel opinion function "
        "games housing range influences date environments stay rent".split())
    if last in MODIFIER_NOUN and nxt in HEAD_NOUN and \
            len(ct) >= 2:
        return "modifier_before_head"
    if last in ("neighbourhood", "apartment", "science",
                "council", "income", "evening", "classroom",
                "lunch", "delivery", "class", "tree") and \
            nxt in HEAD_NOUN | {"walk", "drive", "block",
                                "budget", "test", "offer",
                                "claim", "shift", "use",
                                "arrangement", "workshop",
                                "freeze", "journey", "exchange",
                                "figure", "print", "help", "fit",
                                "conduct", "waste", "account",
                                "discussion", "charges",
                                "planting"}:
        return "modifier_before_head"
    # verb end severed from object/complement/particle/wh
    # (narrow: plural-noun objects, noun-homograph heads,
    # intransitive verbs and participle phrases are complete)
    if last in VERBS and last not in AUX | MODAL:
        prev_ct = ct[-2] if len(ct) >= 2 else ""
        np_end = (prev_ct in DET | ADJ | PREP | NOUN_HOMOGRAPH |
                  PLURAL_NOUN and
                  last in NOUN_HOMOGRAPH | PLURAL_NOUN)
        object_end = (last in PLURAL_NOUN and
                      any(x in VERBS | MODAL | AUX
                          for x in ct[:-1]))
        participle_phrase = (
            (last.endswith("ed") or last in (
                "sent", "written", "spoken", "broken",
                "forgotten", "understood", "begun", "thrown",
                "sold", "told", "heard", "meant", "led", "paid",
                "built", "won", "lost", "met", "seen", "known",
                "had", "done", "said", "got", "chosen", "felt",
                "grown", "become", "thought", "brought", "found",
                "left", "kept", "held", "stood", "sat", "gone",
                "come", "taught", "caught", "bought", "sought",
                "fought", "made", "taken", "given")) and
            (nxt in PREP | CONJ | {"", ".", ",", ";"} or
             prev_ct in AUX | CONJ))
        intransitive = last in (
            "publish", "function", "attend", "study", "decide",
            "speeds", "live", "work", "play", "speak", "listen",
            "read", "write", "learn", "teach", "help", "support",
            "occur", "occurs", "happen", "happens", "arise",
            "arises", "emerge", "emerges", "matter", "matters",
            "count", "counts", "begin", "begins", "start",
            "starts", "end", "ends", "continue", "continues",
            "remain", "remains", "stay", "stays", "seem",
            "seems", "appear", "appears", "feel", "feels",
            "look", "looks", "sound", "sounds", "become",
            "becomes", "prove", "proves", "grow", "grows",
            "fall", "falls", "rise", "rises", "increase",
            "increases", "decrease", "decreases", "change",
            "changes", "improve", "improves", "worsen",
            "worsens", "succeed", "succeeds", "fail", "fails",
            "come", "comes", "go", "goes", "arrive", "arrives",
            "return", "returns", "move", "moves", "travel",
            "travels", "wait", "waits", "sleep", "sleeps",
            "wake", "wakes", "sit", "sits", "stand", "stands",
            "die", "dies", "exist", "exists", "differ",
            "differs", "worsen", "worsens", "change", "changes")
        if not np_end and not object_end and \
                not participle_phrase:
            if nxt and (nxt[0].isalpha() or nxt.isdigit()):
                if last.endswith("ing") and last not in (
                        "spending", "learning", "teaching",
                        "training", "funding", "planning",
                        "building", "housing", "reading",
                        "writing", "listening", "speaking",
                        "thinking", "feeling", "living",
                        "working", "studying", "banking",
                        "shopping", "socialising", "socializing",
                        "recycling", "cooking", "cleaning") and \
                        nxt in DET | {"a", "an", "the", "this",
                                      "that", "these", "those",
                                      "my", "your", "his", "her",
                                      "its", "our", "their"}:
                    if prev_ct not in DET | ADJ | \
                            NOUN_HOMOGRAPH | PLURAL_NOUN:
                        return "gerund_object_cut"
                elif nxt in ("when", "where", "whether", "how",
                             "why", "what", "which", "who",
                             "that"):
                    if last.endswith("ed") and prev_ct in AUX:
                        pass
                    elif prev_ct in MODAL | AUX | {"to", "not",
                                                 "never"} or \
                            prev_ct.endswith("ly"):
                        return "verb_complement_cut"
                elif nxt in ("on", "up", "out", "off", "down",
                             "away", "back", "over", "into",
                             "onto"):
                    if prev_ct in MODAL | AUX | {"to", "not",
                                                 "never"} or \
                            prev_ct.endswith("ly"):
                        return "verb_complement_cut"
                elif prev_ct in MODAL | AUX | {"to", "not",
                                               "never"} or \
                        prev_ct.endswith("ly"):
                    if not intransitive and \
                            nxt not in CONJ | MODAL | AUX | \
                            PREP and not nxt.endswith("ly"):
                        return "verb_complement_cut"
        # NP + to-infinitive subject fragment (head nouns exempt)
    for i in range(len(ct) - 2):
        if ct[i + 1] == "to" and ct[i + 2] in VERBS and \
                ct[i + 2] not in PLURAL_NOUN and \
                ct[i] not in (
                    "opportunity", "ability", "decision",
                    "attempt", "need", "way", "basis", "reason",
                    "chance", "time", "duty", "right", "freedom",
                    "power", "capacity", "tendency", "effort",
                    "plan", "proposal", "requirement", "pressure",
                    "incentive", "access", "role", "ear", "cover",
                    "support", "help", "chance", "opportunity",
                    "ability", "decision", "attempt", "need",
                    "way", "basis", "reason", "time", "duty",
                    "right", "freedom", "power", "capacity",
                    "tendency", "effort", "plan", "proposal",
                    "requirement", "pressure", "incentive",
                    "permission", "likely", "able", "willing",
                    "ready", "free", "difficult", "easy", "hard",
                    "possible", "necessary", "important",
                    "essential", "useful", "safe", "affordable",
                    "accessible", "reliable", "realistic",
                    "attractive", "expensive", "effective",
                    "efficient", "practical", "valuable",
                    "significant", "substantial", "considerable",
                    "serious", "strong", "weak", "normal",
                    "common", "ordinary", "regular", "typical",
                    "special", "particular", "specific", "main",
                    "major", "minor", "full", "clear",
                    "opportunities", "plans", "operations",
                    "reasons", "ways", "chances", "abilities",
                    "decisions", "attempts", "needs", "duties",
                    "rights", "efforts", "proposals",
                    "requirements", "pressures", "incentives",
                    "permissions", "motivation", "place", "room") and \
                (i == 0 or ct[i - 1] in DET | ADJ | \
                 NOUN_HOMOGRAPH | PLURAL_NOUN) and \
                ct[i] not in VERBS | MODAL | AUX and \
                not ct[i].endswith(("ing", "ed")) and \
                ct[i] not in ADJ and \
                not any(x in VERBS | MODAL | AUX
                        for x in ct[:i]):
            return "np_to_infinitive_fragment"
    PHRASAL_END = {("carry", "out"), ("draw", "on"),
                   ("take", "over"), ("put", "off"),
                   ("set", "up"), ("bring", "about"),
                   ("point", "out"), ("find", "out"),
                   ("work", "out"), ("look", "after"),
                   ("look", "for"), ("look", "at"),
                   ("look", "into"), ("deal", "with"),
                   ("cope", "with"), ("comply", "with"),
                   ("rely", "on"), ("depend", "on"),
                   ("focus", "on"), ("benefit", "from"),
                   ("result", "in"), ("lead", "to"),
                   ("contribute", "to"), ("belong", "to"),
                   ("consist", "of"), ("apply", "to"),
                   ("listen", "to"), ("participate", "in"),
                   ("succeed", "in"), ("engage", "in"),
                   ("invest", "in"), ("specialise", "in"),
                   ("specialize", "in"), ("accuse", "of"),
                   ("approve", "of"), ("think", "of"),
                   ("think", "about"), ("worry", "about"),
                   ("ask", "for"), ("search", "for"),
                   ("prepare", "for"), ("account", "for"),
                   ("allow", "for"), ("call", "for"),
                   ("aim", "at"), ("point", "to"),
                   ("refer", "to"), ("respond", "to"),
                   ("react", "to"), ("adapt", "to"),
                   ("adjust", "to"), ("object", "to"),
                   ("move", "to"), ("fall", "on"),
                   ("turn", "to"), ("convert", "to"),
                   ("separate", "from"), ("distinguish", "from")}
    if len(ct) >= 2 and (ct[-2], last) in PHRASAL_END and \
            nxt and nxt[0].isalpha() and \
            nxt not in MODAL | AUX:
        return "phrasal_verb_end"
    # governed verb + object + prep/to cut
    GOV_OBJ = {
        "expose": ["to"], "prevent": ["from"],
        "protect": ["from"], "stop": ["from"], "keep": ["from"],
        "discourage": ["from"], "save": ["from"],
        "allow": ["to"], "require": ["to"], "force": ["to"],
        "encourage": ["to"], "expect": ["to"], "want": ["to"],
        "need": ["to"], "help": ["to"], "enable": ["to"],
        "persuade": ["to"], "convince": ["to"],
        "remind": ["to"], "warn": ["to"], "advise": ["to"],
        "recommend": ["to"], "propose": ["to"],
        "insist": ["on"], "depend": ["on"], "rely": ["on"],
        "focus": ["on"], "benefit": ["from"],
        "result": ["in", "from"], "lead": ["to"],
        "contribute": ["to"], "belong": ["to"],
        "consist": ["of"], "apply": ["to", "for"],
        "listen": ["to"], "participate": ["in"],
        "succeed": ["in"], "cope": ["with"], "deal": ["with"],
        "comply": ["with"], "recover": ["from"],
        "suffer": ["from"], "argue": ["that"],
        "believe": ["that", "in"], "claim": ["that"],
        "suggest": ["that"], "show": ["that"],
        "indicate": ["that"], "mean": ["that"],
        "hope": ["that"], "assume": ["that"],
        "suppose": ["that"],
    }
    if nxt and nxt[0].isalpha():
        for v, ps in GOV_OBJ.items():
            if nxt in ps and any(
                    x in r25._r23._verb_forms(v) for x in ct):
                # verb must precede an object in the cue
                vi = [j for j, x in enumerate(ct)
                      if x in r25._r23._verb_forms(v)]
                if vi and vi[0] < len(ct) - 1:
                    return "governed_object_complement_cut"
    # dangling ends (narrow; idioms at all / one another / come
    # first / switched on / as ... as before are complete)
    if last in PREP | {"to", "than", "as", "not", "no", "very",
                       "quite", "rather", "almost", "nearly", "too",
                       "so", "such", "cannot", "another", "own",
                       "both", "all", "first", "second", "third",
                       "next", "last", "previous", "following",
                       "same"}:
        if last == "all" and len(ct) >= 2 and ct[-2] == "at":
            pass
        elif last == "another" and len(ct) >= 2 and ct[-2] == "one":
            pass
        elif last in ("first", "second", "third", "next", "last") \
                and len(ct) >= 2 and ct[-2] in VERBS | MODAL | AUX:
            pass
        elif last in PREP and len(ct) >= 2 and ct[-2] in (
                "switched", "turned", "draw", "drawn", "based",
                "relied", "depended", "focused", "built", "made",
                "taken", "given", "brought", "put", "set", "kept",
                "left", "held", "sent", "spent", "written", "spoken",
                "broken", "forgotten", "understood", "begun",
                "thrown", "sold", "told", "heard", "meant", "led",
                "paid", "built", "won", "lost", "met", "seen",
                "known", "had", "done", "said", "got", "chosen",
                "felt", "grown", "become", "thought", "found",
                "stood", "sat", "gone", "come", "taught", "caught",
                "bought", "sought", "fought", "available",
                "uncertain", "concrete", "common", "productive",
                "itself", "them", "they", "we", "you", "he", "she",
                "it", "i", "there", "that", "which", "who", "when",
                "where", "while", "because", "although", "if",
                "unless", "since", "whether", "how", "why", "what"):
            pass
        elif last == "before" and "as" in ct:
            pass
        else:
            return "dangling_end"
    if last in DET | MODAL | AUX | CONJ:
        if last in ("first", "second", "third", "next", "last",
                    "previous", "following", "same", "other",
                    "another", "own", "least", "most", "more",
                    "less", "few", "several", "many", "much",
                    "all", "both", "either", "neither") and \
                len(ct) >= 2 and ct[-2] in \
                VERBS | MODAL | AUX | DET | ADJ | PREP | \
                NOUN_HOMOGRAPH | PLURAL_NOUN:
            pass
        elif last in ("each", "every", "any", "some", "no",
                      "many", "much", "few", "several", "more",
                      "less", "most", "least") and \
                nxt and nxt[0].isalpha() and \
                nxt not in PREP | CONJ | MODAL | AUX:
            return "dangling_end"
        else:
            return "dangling_end"
    if last in ("inherently", "otherwise", "directly", "entirely",
                "mainly", "largely", "generally", "increasingly",
                "regularly", "often", "already", "simply", "merely",
                "especially", "particularly", "frequently",
                "gradually", "steadily", "usually", "sometimes",
                "rarely", "always", "still", "just", "even", "also",
                "formally", "commercially", "physically",
                "unevenly", "genuinely", "truly", "really",
                "actually", "basically", "essentially",
                "routinely", "typically", "normally",
                "progressively"):
        if last in ("inherently", "otherwise"):
            return "dangling_adverb_end"
        if nxt in PREP | {"to"}:
            return "adverb_before_complement"
        if len(ct) >= 2 and ct[-2] in AUX | MODAL | {"not"}:
            return "copula_adverb_end"
    # comparative / adjective complement cut
    if last in COMP and nxt in ("than", "for", "to", "as"):
        # VP object complement (make X easier) and verb+object+
        # comparative adverb (reach people sooner) are complete
        # unless the comparative is predicate after copula or
        # takes a to-infinitive complement
        if nxt == "to":
            return "comparative_complement_cut"
        if any(x in AUX for x in ct):
            return "comparative_complement_cut"
        if len(ct) >= 2 and ct[-2] in ("more", "less"):
            return "comparative_complement_cut"
    if last in ADJ_HEAD and nxt and nxt[0].isalpha() and \
            nxt not in PREP | CONJ | DET | MODAL | AUX and \
            not nxt.endswith("ly") and nxt not in VERBS:
        return "adj_before_head"
    # modal/aux + transitive verb end, object/coordination follows
    if last in VERBS and last not in AUX | MODAL and \
            last not in PLURAL_NOUN and \
            (last not in NOUN_HOMOGRAPH or last in (
                "measure", "control", "use", "match", "change",
                "increase", "decrease", "support", "study",
                "research", "practice", "exercise", "experience",
                "focus", "approach", "design", "plan", "report",
                "review", "cost", "price", "value", "level",
                "rate", "risk", "benefit", "harm", "damage",
                "loss", "gain", "growth", "need", "want",
                "place", "compensate")) and \
            not last.endswith(("ed", "ing")) and \
            last not in ("live", "work", "play", "speak", "listen",
                         "read", "write", "learn", "teach", "help",
                         "support", "occur", "happen", "arise",
                         "emerge", "matter", "count", "begin",
                         "start", "end", "continue", "remain",
                         "stay", "seem", "appear", "feel", "look",
                         "sound", "become", "prove", "grow", "fall",
                         "rise", "increase", "decrease", "change",
                         "improve", "worsen", "succeed", "fail",
                         "come", "go", "arrive", "return", "move",
                         "travel", "wait", "sleep", "wake", "sit",
                         "stand", "die", "exist", "differ",
                         "function", "attend", "study", "decide",
                         "publish", "depend", "rely", "focus",
                         "belong", "consist", "participate",
                         "specialise", "specialize", "worsen",
                         "change", "differ", "matter") and \
            len(ct) >= 2 and \
            any(x in MODAL | AUX for x in ct[:-1]) and \
            nxt and nxt[0].isalpha() and \
            nxt not in PREP | MODAL | AUX and \
            not nxt.endswith("ly"):
        return "transitive_verb_end"
    if len(ct) >= 2 and any(x in MODAL | AUX for x in ct[:-1]) and \
            last in ("control", "use", "match", "earn", "repay",
                     "depend", "attend", "measure", "compensate",
                     "change", "increase", "decrease", "support",
                     "study", "research", "practice", "exercise",
                     "experience", "focus", "approach", "design",
                     "plan", "report", "review", "cost", "price",
                     "value", "level", "rate", "risk", "benefit",
                     "harm", "damage", "loss", "gain", "growth",
                     "need", "want"):
        return "transitive_verb_end"
    # generic clause subject + finite/base/past verb
    for i, t in enumerate(ct):
        if i == 0 or ct[i - 1] in MODAL | AUX | {"to", "not",
                                                "never"}:
            continue
        if t in ("differ", "differs", "change", "changes",
                 "rise", "rises", "fall", "falls", "increase",
                 "increases", "decrease", "decreases",
                 "improve", "improves", "worsen", "worsens",
                 "remain", "remains", "seem", "seems", "appear",
                 "appears", "become", "becomes", "exist",
                 "exists", "occur", "occurs", "happen",
                 "happens", "arise", "arises", "emerge",
                 "emerges", "matter", "matters", "count",
                 "counts", "need", "needs", "require",
                 "requires", "work", "works", "live", "lives",
                 "play", "plays", "speak", "speaks", "listen",
                 "listens", "read", "reads", "write", "writes",
                 "learn", "learns", "teach", "teaches", "help",
                 "helps", "support", "supports", "start",
                 "starts", "end", "ends", "continue",
                 "continues", "stay", "stays", "look", "looks",
                 "sound", "sounds", "feel", "feels", "grow",
                 "grows", "prove", "proves", "come", "comes",
                 "go", "goes", "arrive", "arrives", "return",
                 "returns", "move", "moves", "travel",
                 "travels", "wait", "waits", "sleep", "sleeps",
                 "wake", "wakes", "sit", "sits", "stand",
                 "stands", "die", "dies", "express",
                 "expresses", "proceed", "proceeds") or \
                t.endswith("ed") or t in IRREG_PAST:
            seg = ct[:i]
            if t.endswith("ed") and any(
                    x in PREP for x in seg) and (
                    ct[i + 1] if i + 1 < len(ct) else nxt) in (
                    "fuel", "food", "goods", "products",
                    "materials", "equipment", "technology",
                    "information", "evidence", "research",
                    "study", "practice", "experience",
                    "control", "access", "use", "change",
                    "increase", "decrease", "result", "effect",
                    "impact", "influence", "pressure", "focus",
                    "approach", "design", "plan", "report",
                    "review", "cost", "price", "value", "level",
                    "rate", "risk", "benefit", "harm", "damage",
                    "loss", "gain", "growth", "need", "want",
                    "support", "work", "housing", "teaching",
                    "learning", "training", "funding",
                    "planning", "building", "care", "help",
                    "assistance", "guidance", "advice", "address", "proof", "record", "document"):
                continue
            if seg[0] in MODAL | AUX | CONJ:
                continue
            if seg[0] in PREP and seg[0] not in (
                    "outside", "inside", "near", "beyond",
                    "despite", "unlike", "within", "without",
                    "through", "during", "after", "before",
                    "between", "among", "against", "towards",
                    "toward", "upon", "per", "via", "across",
                    "along", "around", "behind", "beside",
                    "besides"):
                continue
            if seg[0] in VERBS and seg[0] not in (
                    "influences", "impacts", "changes", "results",
                    "effects", "needs", "spaces", "generations",
                    "transitions", "residents", "individuals",
                    "officials", "teachers", "parents", "families",
                    "visitors", "patients", "users", "workers",
                    "students", "children", "people", "shared",
                    "showing", "development", "enrolment",
                    "capacity", "proof", "address", "evidence",
                    "record", "document", "report", "result",
                    "effect", "impact", "influence", "pressure",
                    "focus", "approach", "design", "plan",
                    "review", "study", "research", "practice",
                    "experience", "control", "cost", "price",
                    "value", "level", "rate", "risk", "benefit",
                    "harm", "damage", "loss", "gain", "growth",
                    "need", "want", "support", "work", "use",
                    "access", "change", "increase", "decrease",
                    "text", "factory"):
                continue
            if any(x in ("make", "makes", "made", "let", "lets",
                         "help", "helps", "helped", "allow",
                         "allows", "allowed", "keep", "keeps",
                         "kept", "leave", "leaves", "left",
                         "find", "finds", "found", "enable",
                         "enables", "enabled", "require",
                         "requires", "required", "force",
                         "forces", "forced", "encourage",
                         "encourages", "encouraged", "expect",
                         "expects", "expected", "want", "wants",
                         "wanted", "need", "needs", "needed")
                   for x in seg):
                continue
            if any(x in NOUN_HOMOGRAPH | PLURAL_NOUN or
                   x.endswith(NOUN_SUFFIX) or x in (
                       "people", "children", "students",
                       "workers", "users", "patients",
                       "visitors", "families", "parents",
                       "teachers", "officials", "residents",
                       "individuals", "spaces", "needs",
                       "generations", "transitions", "factory",
                       "enrolment", "enrollment", "capacity",
                       "development", "proof", "address",
                       "evidence", "record", "document",
                       "report", "result", "effect", "impact",
                       "influence", "pressure", "focus",
                       "approach", "design", "plan", "review",
                       "study", "research", "practice",
                       "experience", "control", "cost", "price",
                       "value", "level", "rate", "risk",
                       "benefit", "harm", "damage", "loss",
                       "gain", "growth", "need", "want",
                       "support", "work", "use", "access",
                       "change", "increase", "decrease",
                       "influences", "impacts", "text")
                   for x in seg):
                return "clause_subject_verb"
    # ditransitive verb + person end, second object follows
    if last in ("pedestrians", "residents", "students", "pupils",
                "children", "people", "workers", "users",
                "patients", "visitors", "families", "parents",
                "teachers", "officials", "individuals",
                "learners", "customers", "readers", "viewers",
                "households", "employers", "athletes",
                "graduates", "candidates", "applicants") and \
            len(ct) >= 2 and (ct[0] in VERBS or
                              ct[0].endswith(("ing", "ed"))) and \
            ct[-2] not in PREP and \
            nxt and nxt[0].isalpha() and \
            nxt not in PREP | CONJ | MODAL | AUX:
        return "ditransitive_object_cut"
    if last in ("pedestrians", "residents", "students", "pupils",
                "children", "people", "workers", "users",
                "patients", "visitors", "families", "parents",
                "teachers", "officials", "individuals",
                "learners", "customers", "readers", "viewers",
                "households", "employers", "athletes",
                "graduates", "candidates", "applicants") and \
            len(ct) >= 2 and ct[0] in VERBS and \
            ct[-2] not in PREP and nxt == ",":
        return "ditransitive_object_cut"
    # transitive verb end before wh/that complement
    if last in VERBS and last not in NOUN_HOMOGRAPH | \
            PLURAL_NOUN and nxt in (
            "when", "where", "whether", "how", "why", "what",
            "which", "who", "that") and len(ct) >= 2 and \
            ct[-2] not in DET | ADJ | PREP | AUX | MODAL | {"to"} and \
            not last.endswith(("ed", "ing")):
        return "verb_complement_cut"
    # gerund end before object (putting a goal, engaging
    # museums, arranging a meeting, showing residents how)
    if last.endswith("ing") and nxt and nxt[0].isalpha() and \
            nxt not in PREP | CONJ | MODAL | AUX and \
            nxt not in ("when", "where", "whether", "how", "why",
                        "what", "which", "who", "that", "because",
                        "although", "while", "if", "unless",
                        "since") and \
            not nxt.endswith("ly") and \
            len(ct) >= 2 and ct[-2] in PREP | VERBS | AUX | \
            MODAL | {"without", "before", "after", "while",
                     "by", "in", "on", "for", "to"}:
        return "gerund_object_cut"
    # transitive verb end (unambiguous verb, object follows)
    if last in r25.TRANS_END and last not in NOUN_HOMOGRAPH and \
            last not in PLURAL_NOUN and last not in (
                "address", "proof", "evidence", "record",
                "document", "report", "result", "effect",
                "impact", "influence", "pressure", "focus",
                "approach", "design", "plan", "review", "study",
                "research", "practice", "experience", "control",
                "cost", "price", "value", "level", "rate",
                "risk", "benefit", "harm", "damage", "loss",
                "gain", "growth", "need", "want", "support",
                "work", "use", "access", "change", "increase",
                "decrease") and nxt and nxt[0].isalpha() \
            and nxt not in PREP | CONJ | MODAL | AUX | {"that", "to"}:
        if not (len(ct) >= 2 and (ct[-2] in DET | ADJ | PREP or
                ct[-2].endswith(("ed", "able", "ible", "al",
                                 "ic", "ive", "ous", "ful",
                                 "less", "ary", "ory", "ent",
                                 "ant")))):
            return "transitive_verb_end"
    # subordinate / wh / that clause fragments
    for i, t in enumerate(ct):
        if t in ("because", "although", "unless", "whereas"):
            return "subordinate_clause"
        if t == "while" and i > 0:
            return "subordinate_clause"
        if t in ("when", "where", "whether", "how", "why", "what",
                 "which", "who", "whom"):
            if t == "how" and i + 1 < len(ct) and ct[i + 1] == "to":
                continue
            return "wh_clause_fragment"
        if t == "if" and i > 0:
            return "if_clause"
        if t == "that" and i > 0:
            if i == len(ct) - 1:
                return "dangling_end"
            after = ct[i + 1:]
            if after[0] in FINITE:
                return "that_clause_fragment"
            if any(x in FINITE or _is_finite_lexical(x)
                   for x in after):
                return "that_clause_fragment"
            if ct[i - 1] in VERBS and after[0] in (
                    "i", "we", "you", "he", "she", "it", "they",
                    "there", "this", "these", "those"):
                return "that_clause_fragment"
    # clause subject + finite/modal/copula/base verb (broad scan:
    # subject segment after last boundary, compound/PP subjects,
    # single-noun subjects, verb+verb sequences)
    if not (ct[0] == "i" and len(ct) <= 4 and
            any(x in STANCE_VERBS for x in ct[1:])):
        BOUNDARY = PREP | CONJ | {"to", "that", "when", "where",
                                  "whether", "how", "why", "what",
                                  "which", "who", "because",
                                  "although", "while", "if",
                                  "unless", "since", "before",
                                  "after", "until", "as", "though"}
        ADV = {"admittedly", "simply", "often", "usually",
               "generally", "frequently", "regularly", "mainly",
               "largely", "increasingly", "gradually", "steadily",
               "sometimes", "rarely", "always", "already",
               "still", "just", "even", "also", "therefore",
               "however", "moreover", "nevertheless", "meanwhile",
               "consequently", "instead", "rather", "together",
               "alone", "particularly", "especially", "clearly",
               "obviously", "certainly", "probably", "possibly",
               "significantly", "substantially", "considerably",
               "seriously", "strongly", "weakly", "directly",
               "indirectly", "formally", "informally", "privately",
               "personally", "individually", "collectively",
               "mutually", "jointly", "solely", "truly", "falsely",
               "rightly", "wrongly", "safely", "effectively",
               "efficiently", "practically", "usefully",
               "valuably", "never", "not", "long", "far", "well"}
        OBJECT_COMP = {"make", "makes", "made", "let", "lets",
                       "help", "helps", "helped", "allow",
                       "allows", "allowed", "keep", "keeps",
                       "kept", "leave", "leaves", "left", "find",
                       "finds", "found", "render", "renders",
                       "consider", "considers", "see", "sees",
                       "saw", "hear", "hears", "heard", "watch",
                       "watches", "watched", "feel", "feels",
                       "felt", "enable", "enables", "enabled",
                       "require", "requires", "required",
                       "force", "forces", "forced", "encourage",
                       "encourages", "encouraged", "expect",
                       "expects", "expected", "want", "wants",
                       "wanted", "need", "needs", "needed"}
        for i, t in enumerate(ct):
            if i == 0:
                continue
            is_modal_aux = t in MODAL | AUX
            is_finite = _is_finite_lexical(t)
            is_base = ((t in VERBS or t in (
                       "differ", "matter", "count", "occur",
                       "happen", "arise", "emerge", "exist",
                       "remain", "seem", "appear", "become",
                       "rise", "fall", "increase", "decrease",
                       "change", "improve", "worsen", "succeed",
                       "fail", "live", "work", "play", "speak",
                       "listen", "read", "write", "learn",
                       "teach", "help", "support", "start",
                       "end", "continue", "stay", "look",
                       "sound", "feel", "grow", "prove", "come",
                       "go", "arrive", "return", "move",
                       "travel", "wait", "sleep", "wake", "sit",
                       "stand", "die")) and
                       not t.endswith(("ing", "ed", "s")) and
                       t not in FINITE and
                       t not in NOUN_HOMOGRAPH and
                       not t.endswith(NOUN_SUFFIX) and
                       t not in ("open", "close", "free",
                                 "clear"))
            if not (is_modal_aux or is_finite or is_base):
                continue
            # modal/aux/to complement verb: subject flagged at
            # the modal itself; infinitive after to is phrase
            if ct[i - 1] in MODAL | AUX | {"to"}:
                continue
            if ct[i - 1] in ("not", "never") and i >= 2 and \
                    ct[i - 2] in MODAL | AUX:
                continue
            # NP head noun homograph at end (urgent needs,
            # familiar faces, root causes, overtime pay)
            if i == len(ct) - 1 and \
                    t in NOUN_HOMOGRAPH | PLURAL_NOUN:
                continue
            if i == len(ct) - 1 and is_base and \
                    t in NOUN_HOMOGRAPH:
                continue
            # segment since last boundary
            b = -1
            for j in range(i - 1, -1, -1):
                if ct[j] in BOUNDARY:
                    b = j
                    break
            seg = [x for x in ct[b + 1:i] if x not in ADV]
            if not seg:
                continue
            if t in ("address", "proof", "evidence", "record",
                     "document", "report", "result", "effect",
                     "impact", "influence", "pressure", "focus",
                     "approach", "design", "plan", "review",
                     "study", "research", "practice",
                     "experience", "control", "cost", "price",
                     "value", "level", "rate", "risk", "benefit",
                     "harm", "damage", "loss", "gain", "growth",
                     "need", "want", "support", "work", "use",
                     "access", "change", "increase", "decrease",
                     "complete", "own", "same", "other",
                     "another", "each", "every", "any", "some",
                     "no", "more", "most", "less", "least",
                     "few", "several", "many", "much", "all",
                     "both", "either", "neither", "first",
                     "second", "third", "last", "next",
                     "previous", "following", "screen",
                     "vacancy", "session", "produce", "floor",
                     "provision", "refund", "protection",
                     "economies", "cycles", "scales") and \
                    i < len(ct) - 1:
                continue
            # object noun head (accept offer, compare designs,
            # printed books, working lives, supervised paid
            # employment, sustained reading)
            if t in NOUN_HOMOGRAPH | PLURAL_NOUN and \
                    (i == len(ct) - 1 or nxt in PREP | CONJ |
                     MODAL | AUX | {"", ".", ",", ";", "that",
                                    "which", "who", "when",
                                    "where", "while", "because",
                                    "although", "if", "unless",
                                    "since", "whether", "how",
                                    "why", "what"}):
                continue
            # gerund/VP + plural-noun object (restricting
            # imports, reviewing estimates, direct funds)
            if seg[0].endswith("ing") and \
                    t in PLURAL_NOUN | NOUN_HOMOGRAPH:
                continue
            if b < 0 and len(seg) == 1 and seg[0] in VERBS and \
                    seg[0] not in NOUN_HOMOGRAPH and \
                    t in PLURAL_NOUN | NOUN_HOMOGRAPH:
                continue
            # subject + homograph verb (teachers need, growth
            # can is modal; communities need to function)
            if i == len(ct) - 1 and len(seg) >= 2 and \
                    seg[-1] in ADJ | NOUN_HOMOGRAPH | \
                    PLURAL_NOUN:
                pass
            elif t in ("need", "needs", "want", "wants", "support",
                     "supports", "work", "works", "use", "uses",
                     "access", "change", "changes", "increase",
                     "increases", "decrease", "decreases",
                     "result", "results", "effect", "effects",
                     "impact", "impacts", "influence",
                     "influences", "pressure", "focus",
                     "approach", "design", "plan", "report",
                     "review", "study", "research", "practice",
                     "exercise", "experience", "control", "cost",
                     "price", "value", "level", "rate", "risk",
                     "benefit", "harm", "damage", "loss", "gain",
                     "growth") and seg and \
                    seg[0] not in VERBS | MODAL | AUX | DET:
                after = ct[i + 1] if i + 1 < len(ct) else nxt
                if after in ("to", "that") or \
                        (after and after[0].isalpha()):
                    return "clause_subject_base_verb"
            # VP start: segment begins with unambiguous verb
            # and t is object noun / complement, not finite
            if seg[0] in VERBS and \
                    seg[0] not in NOUN_HOMOGRAPH and \
                    seg[0] not in PLURAL_NOUN and \
                    seg[0] not in ADJ and b < 0:
                # verb + object + finite/base verb = object
                # complement only for make/help/let etc.
                if seg[0] in OBJECT_COMP:
                    continue
                if is_finite or is_modal_aux:
                    return "clause_subject_verb"
                if is_base and len(seg) >= 2:
                    return "clause_subject_base_verb"
                continue
            # object complement: make/help/let + object + verb
            if any(x in OBJECT_COMP for x in ct[:i]) and \
                    not is_modal_aux:
                continue
            # subject segment must contain a noun/pronoun head
            if not any(x in NOUN_HOMOGRAPH | PLURAL_NOUN or
                       x in ("i", "we", "you", "he", "she",
                             "it", "they", "there", "people",
                             "children", "students", "workers",
                             "users", "patients", "visitors",
                             "families", "parents", "teachers",
                             "officials", "agencies", "services",
                             "tools", "standards", "candidates",
                             "decisions", "interventions",
                             "goods", "products", "habits",
                             "routines", "values", "skills",
                             "jobs", "occupations", "crimes",
                             "risks", "drivers", "journeys",
                             "towns", "cities", "countries",
                             "systems", "records", "errors",
                             "shops", "residents", "processes",
                             "spaces", "incomes", "attitudes",
                             "conditions", "societies",
                             "customers", "benefits", "costs",
                             "effects", "results", "changes",
                             "opportunities", "resources",
                             "activities", "programmes",
                             "courses", "classes", "lessons",
                             "subjects", "topics", "issues",
                             "problems", "questions", "answers",
                             "examples", "reasons", "ways",
                             "things", "places", "times",
                             "days", "weeks", "months", "hours",
                             "minutes", "words", "letters",
                             "numbers", "levels", "rates",
                             "prices", "wages", "salaries",
                             "taxes", "rules", "laws",
                             "policies", "measures", "methods",
                             "approaches", "solutions",
                             "alternatives", "options",
                             "choices", "actions", "steps",
                             "stages", "phases", "areas",
                             "fields", "sectors", "industries",
                             "businesses", "companies",
                             "schools", "universities",
                             "colleges", "hospitals",
                             "facilities", "networks", "routes",
                             "roads", "streets", "buildings",
                             "homes", "houses", "rooms",
                             "offices", "markets", "materials",
                             "devices", "machines", "vehicles",
                             "cars", "buses", "trains",
                             "flights", "trips", "trends",
                             "games", "advantages",
                             "disadvantages", "relationships",
                             "friendships", "qualifications",
                             "responsibilities", "expectations",
                             "circumstances", "situations",
                             "experiences", "memories",
                             "abilities", "technologies",
                             "languages", "cultures",
                             "traditions", "customs", "beliefs",
                             "attitudes", "patterns",
                             "structures", "ingredients",
                             "dishes", "meals", "foods",
                             "items", "objects", "slips",
                             "notes", "forms", "replies",
                             "comments", "chains", "breaks",
                             "plans", "concerns", "sessions",
                             "walks", "drives", "blocks",
                             "calls", "launches", "functions",
                             "budgets", "challenges", "demands",
                             "tests", "faces", "accounts",
                             "shifts", "claims", "signals",
                             "causes", "rewards", "needs",
                             "stops") or
                       x.endswith(NOUN_SUFFIX) or
                       (x.endswith("s") and x not in VERBS)
                       for x in seg):
                continue
            if seg[-1] in DET | PREP | CONJ | MODAL | AUX:
                continue
            if len(seg) == 1 and seg[0] in ADJ:
                continue
            if is_modal_aux:
                return "clause_subject_modal_aux"
            if is_finite:
                if i == len(ct) - 1 and \
                        t in NOUN_HOMOGRAPH | PLURAL_NOUN:
                    continue
                return "clause_subject_verb"
            if is_base:
                return "clause_subject_base_verb"
        # subject NP + past-tense verb (proof excluded, object
        # acquired, factory reopened, generations lived)
        for i, t in enumerate(ct):
            if i == 0 or not (t.endswith("ed") or
                              t in IRREG_PAST):
                continue
            if ct[i - 1] in AUX | MODAL | {"to", "not", "never"}:
                continue
            seg = ct[:i]
            if seg[0] in VERBS and seg[0] not in \
                    NOUN_HOMOGRAPH | PLURAL_NOUN | ADJ | DET:
                continue
            if any(x in CONJ | MODAL | AUX | {"to", "that"}
                   for x in seg):
                continue
            if seg[-1] in DET | ADJ | PREP:
                continue
            # participle modifier before noun head is NP
            if i < len(ct) - 1 and ct[i + 1] in \
                    NOUN_HOMOGRAPH | PLURAL_NOUN and \
                    seg[-1] in DET | ADJ:
                continue
            if any(x in NOUN_HOMOGRAPH | PLURAL_NOUN or
                   x.endswith(NOUN_SUFFIX) for x in seg):
                return "clause_subject_verb"
    if not (ct[0] == "i" and len(ct) <= 4 and
            any(x in STANCE_VERBS for x in ct[1:])):
        for i, t in enumerate(ct):
            if i == 0:
                continue
            subj = ct[:i]
            # strip leading discourse adverb / allow one adverb
            # between subject and verb (Consumers often buy)
            core = [x for x in subj if x not in (
                "admittedly", "simply", "often", "usually",
                "generally", "frequently", "regularly", "mainly",
                "largely", "increasingly", "gradually", "steadily",
                "sometimes", "rarely", "always", "already", "still",
                "just", "even", "also", "therefore", "however",
                "moreover", "nevertheless", "meanwhile",
                "consequently", "instead", "rather", "together",
                "alone", "particularly", "especially", "clearly",
                "obviously", "certainly", "probably", "possibly",
                "significantly", "substantially", "considerably",
                "seriously", "strongly", "weakly", "directly",
                "indirectly", "formally", "informally", "privately",
                "personally", "individually", "collectively",
                "mutually", "jointly", "solely", "truly", "falsely",
                "rightly", "wrongly", "safely", "effectively",
                "efficiently", "practically", "usefully", "valuably")]
            if not core:
                continue
            if any(x in PREP | CONJ | MODAL | AUX |
                   {"to", "that", "when", "where", "whether", "how",
                    "why", "what", "which", "who", "because",
                    "although", "while", "if", "unless", "since"}
                   for x in core):
                # compound subject with and: check modal/aux only
                if t in MODAL | AUX and "and" in core and not any(
                        x in PREP | MODAL | AUX | {"to", "that"}
                        for x in core):
                    return "clause_subject_modal_aux"
                continue
            if core[-1] in DET | PREP | CONJ | MODAL | AUX or \
                    core[-1].endswith("ly"):
                continue
            if len(core) == 1 and core[0] in ADJ:
                continue
            if t in MODAL | AUX:
                if core[0] in VERBS and \
                        core[0] not in NOUN_HOMOGRAPH and \
                        core[0] not in PLURAL_NOUN:
                    continue
                return "clause_subject_modal_aux"
            if _is_finite_lexical(t):
                if i == len(ct) - 1 and t in \
                        NOUN_HOMOGRAPH | PLURAL_NOUN and \
                        nxt in PREP | CONJ | {
                        "", ".", ",", ";", "that", "which", "who",
                        "when", "where", "while", "because",
                        "although", "if", "unless", "since",
                        "whether", "how", "why", "what"}:
                    continue
                if core[0] in VERBS and \
                        not core[0].endswith("ing") and \
                        core[0] not in NOUN_HOMOGRAPH and \
                        core[0] not in PLURAL_NOUN and \
                        len(core) <= 3:
                    continue
                return "clause_subject_verb"
            if t in VERBS and not t.endswith(("ing", "ed", "s")) \
                    and t not in FINITE and \
                    t not in NOUN_HOMOGRAPH and \
                    not t.endswith(NOUN_SUFFIX) and \
                    t not in ("open", "close", "free", "clear"):
                after = ct[i + 1] if i + 1 < len(ct) else nxt
                if i == len(ct) - 1 and t in \
                        NOUN_HOMOGRAPH | PLURAL_NOUN:
                    if after not in ("that", "to"):
                        continue
                if core[0] in VERBS and \
                        core[0] not in NOUN_HOMOGRAPH and \
                        core[0] not in PLURAL_NOUN:
                    continue
                if core[-1] in ADJ | DET:
                    continue
                if core[-1].endswith("s") or core[0] in (
                        "they", "we", "you", "i") or \
                        after in ("that", "to") or len(core) >= 2:
                    return "clause_subject_base_verb"
    if ct[0] in ("it", "they", "he", "she", "we", "you", "there") \
            and len(ct) >= 2 and ct[1] in FINITE | VERBS:
        return "pronoun_clause_fragment"
    if ct[0] in ("them", "him", "her", "us", "me"):
        return "object_pronoun_start"
    # governed complement next
    if nxt and nxt[0].isalpha():
        if nxt in GOV.get(last, set()):
            # noun-homograph head after determiner/adjective is
            # a noun, not the governing verb (recognise the point)
            if not (len(ct) >= 2 and ct[-2] in DET | ADJ and
                    last in NOUN_HOMOGRAPH):
                return "governed_complement_cut"
        if nxt in ("in", "on", "into", "onto") and \
                any(x in LOCATIVE_IN for x in ct):
            if not any(x in ct for x in (
                    "time", "money", "effort", "responsibilities",
                    "part", "use", "advantage", "care", "place",
                    "account", "note", "action", "steps",
                    "measures")):
                vi = [j for j, x in enumerate(ct)
                      if x in LOCATIVE_IN]
                if vi and vi[0] < len(ct) - 1 and not (
                        vi[0] == 0 and ct[0].endswith("ed") and
                        len(ct) >= 2 and ct[1] in
                        PLURAL_NOUN | NOUN_HOMOGRAPH):
                    # move far from / moving people into: move
                    # with a person/object is locative; move far
                    # is intransitive + source phrase
                    if not ("move" in ct and "far" in ct):
                        return "locative_complement_cut"
        if nxt in ("to", "from") and \
                any(x in LOCATIVE_TO_FROM for x in ct):
            if not any(x in ct for x in (
                    "time", "money", "effort", "part", "use",
                    "advantage", "care", "place", "account",
                    "note", "action", "steps", "measures")):
                vi = [j for j, x in enumerate(ct)
                      if x in LOCATIVE_TO_FROM]
                if vi and vi[0] < len(ct) - 1:
                    return "locative_complement_cut"
        if nxt == "from" and any(x in ct for x in (
                "prevent", "prevents", "prevented", "preventing",
                "protect", "protects", "protected", "protecting",
                "stop", "stops", "stopped", "stopping", "keep",
                "keeps", "kept", "keeping", "discourage",
                "discourages", "discouraged", "discouraging",
                "save", "saves", "saved", "saving")):
            return "governed_complement_cut"
        if nxt == "that" and any(
                x in GOV and "that" in GOV[x] and
                x not in ("meaning", "support", "access", "work",
                          "use", "change", "increase", "decrease",
                          "result", "effect", "impact",
                          "influence", "pressure", "focus",
                          "approach", "design", "plan", "report",
                          "review", "study", "research",
                          "practice", "exercise", "experience",
                          "control", "cost", "price", "value",
                          "level", "rate", "risk", "benefit",
                          "harm", "damage", "loss", "gain",
                          "growth")
                for x in ct):
            return "that_complement_cut"
        if nxt in ("when", "where", "because", "if", "whether",
                   "how", "why", "what", "which", "who") and \
                last in CLAUSE_COMPLEMENT_END:
            return "clause_complement_cut"
        if nxt == "to" and last in (
                "harder", "easier", "better", "worse", "likely",
                "able", "willing", "ready", "free", "difficult",
                "easy", "hard", "possible", "necessary",
                "important", "essential", "useful", "safe",
                "affordable", "accessible", "reliable",
                "realistic", "attractive", "expensive",
                "effective", "efficient", "practical", "valuable",
                "significant", "substantial", "considerable",
                "serious", "strong", "weak", "normal", "common",
                "ordinary", "regular", "typical", "special",
                "particular", "specific", "main", "major", "minor",
                "full", "clear"):
            return "adj_to_complement_cut"
    # dangling start
    if ct[0] in ("and", "or", "but", "so", "yet", "because",
                 "although", "while", "when", "where", "if",
                 "unless", "since", "whether", "how", "why",
                 "what", "which", "who", "that", "than", "as",
                 "up", "down", "out", "off", "away", "back",
                 "rather"):
        if ct[0] == "as" and len(ct) >= 3:
            pass
        elif ct[0] == "how" and len(ct) >= 2 and ct[1] == "to":
            pass
        elif ct[0] == "away" and len(ct) >= 2 and ct[1] == "from":
            pass
        else:
            return "dangling_start"
    if ct[0] in PREP and last in PREP | DET | MODAL | AUX | CONJ:
        return "dangling_pp"
    if ct[0] in ("more", "less", "most", "least") and len(ct) < 2:
        return "comparative_start_cut"
    if ct[0] in ("back", "up", "out", "off", "down", "away") \
            and prev in VERBS:
        return "particle_start"
    if prev == "no" and ct[0] in ("longer", "more", "less",
                                  "fewer", "better", "worse"):
        return "no_cut"
    return None


# ------------------------------------------------- constrained regeneration
STOP = set(
    "the a an this that these those my your his her its our their "
    "same other another each every any some no more most less least "
    "few several many much all both either neither first second "
    "third last next previous following of for to in on at with from "
    "by through during without over under about after before into "
    "against between among towards toward upon per via as than "
    "across along around inside onto outside behind beside besides "
    "near beyond despite unlike and or but so yet because although "
    "while when where if unless since whether how why what which "
    "who whom can could may might should would will must shall is "
    "are was were be been being am has have had do does did not "
    "very quite rather almost nearly too also just even still "
    "already often always usually sometimes rarely".split())
GENERIC = set(
    "thing things way ways time people person one ones other same "
    "part parts kind kinds type types sort sorts".split())
DISCOURSE = set(
    "admittedly however therefore moreover nevertheless meanwhile "
    "consequently instead rather".split())

MANUAL_CUES = {
    "carry out the duties on which colleagues must depend": ["gives planners a reason"],
    "borrowers spend beyond what they can repay": ["high interest charges"],
    # named E cases
    "government-funded school transport argue":
        ["government-funded school transport",
         "improve access for children"],
    "games are not inherently":
        ["not inherently harmful",
         "matter more than the medium itself"],
    "fashion trends reflect more than simple":
        ["reflect more than simple imitation"],
    "provide evidence unavailable": ["provide evidence"],
    "extend": [],  # single verb; sibling cue retained
    "produces visits that would otherwise":
        ["would otherwise not have taken place"],
    "longer-term benefit comes": ["longer-term benefit"],
    "society prevents further harm":
        ["Removing violent offenders from society"],
    "pay little attention": ["pay little attention to the length"],
    # guided handwriting
    "digital devices are faster": ["faster for communication"],
    "enter comments": ["enter comments in one file"],
    "selecting the letter": ["selecting the letter on a keyboard"],
    "can now be typed, edited, copied and shared instantly":
        ["copied and shared instantly"],
    "stores its records": ["stores its records in the portal"],
    "can be corrected, searched and sent to many people":
        ["corrected, searched and sent"],
    "rather than everyday study or administration":
        ["everyday study or administration"],
    "spend less time copying and filing information":
        ["spend less time copying"],
    "matters": ["consideration for other users"],
    "workplaces": ["far from their workplaces"],
    "create pressure to ask": ["ask for the toy"],
    "protect shops": ["a sudden local shortage"],
    "essential role in protecting society":
        ["protecting society from dangerous criminals"],
    "convey moral and cultural meaning":
        ["moral and cultural meaning"],
    "reduce a country's dependence":
        ["dependence on imported fuel"],
    "therefore save later researchers":
        ["researchers from investing in an assumption"],
    "basic coverage available":
        ["basic coverage available to readers"],
    "recount what happened": ["use some of those words"],
    "remove one car trip": ["one car trip"],
    "digital resources allow flexible, task-specific practice":
        ["flexible, task-specific practice"],
}


def _candidate_score(en, cue, cand, cstart, cend, siblings):
    ct = r25.cue_tokens(cand)
    ot = r25.cue_tokens(cue)
    if any(cand.lower() in s.lower() or s.lower() in cand.lower()
           for s in siblings):
        return None
    if cand.lower() == cue.lower():
        return None
    if ct[0] in DISCOURSE:
        return None
    if ct[0] in ("it", "they", "he", "she", "we", "you", "there",
                 "them", "him", "her", "us", "me", "i"):
        return None
    content = [x for x in ct if x not in STOP]
    if len(content) < 1:
        return None
    if len(content) == 1 and len(ct) > 3:
        return None
    ocontent = set(x for x in ot if x not in STOP)
    if not (set(content) & ocontent):
        return None  # no zero-overlap junk from elsewhere
    score = 10 * len(set(content) & ocontent)
    score += 3 * len(set(ct) & set(ot))
    span = r25._cue_span(en, cue)
    if span:
        _et, ostart, oend = span
        if ostart <= cstart and cend <= oend:
            score += 8
        if cstart <= ostart and oend <= cend:
            score += 12
        score -= 0.3 * abs(cstart - ostart)
    score += {2: 1, 3: 4, 4: 4, 5: 4, 6: 2}.get(len(ct), 0)
    # phrase type bonus
    first, last = ct[0], ct[-1]
    if first in VERBS | MODAL or first.endswith("ing"):
        score += 8  # verb phrase
    if last in NOUN_HOMOGRAPH | PLURAL_NOUN or \
            last.endswith(NOUN_SUFFIX):
        score += 6  # noun phrase head
    if last in ADJ | COMP:
        score += 5  # adjective phrase
    if first in PREP:
        score -= 2  # prepositional phrase, weaker collocation
    if first in AUX:
        score -= 1  # predicate phrase
        if last in ADJ | COMP:
            score += 4
    if len(content) == 1 and first in DET:
        score -= 6
    if first in MODAL:
        score -= 1  # modal verb phrase
    if "," in cand:
        score -= 2
    if any(x in ("than", "for", "to") for x in ct) and \
            any(x in COMP for x in ct):
        score += 4
    score -= 3 * sum(1 for x in ct if x in GENERIC)
    if first.endswith("ly") and first not in (
            "mainly", "largely", "not", "more", "less"):
        score -= 4
    if last.endswith("ly") and last not in (
            "fluently", "instantly", "actively", "together",
            "alone", "well", "directly"):
        score -= 2
    if sum(1 for x in ct if x in STOP) > len(ct) / 2:
        score -= 6
    return score


def regenerate(en, cue, siblings):
    """Best complete verbatim subspan, or None."""
    etoks = r25._en_tokens(en)
    best = None
    for i in range(len(etoks)):
        if not etoks[i][0][0].isalnum():
            continue
        for j in range(i + 1, min(len(etoks), i + 9)):
            if etoks[j][0] in ".;:!?%)":
                break
            cand = en[etoks[i][1]:etoks[j][2]].strip()
            ct = r25.cue_tokens(cand)
            if not (2 <= len(ct) <= 6):
                continue
            if any(ch in cand for ch in ".;:!?()\"“”"):
                continue
            if "," in cand:
                # allow NP adjective lists / participle lists
                if cand.startswith(",") or cand.endswith(","):
                    continue
            if cue_defect32(en, cand):
                continue
            score = _candidate_score(en, cue, cand, i, j, siblings)
            if score is None:
                continue
            key = (score, -abs(len(ct) - 4), -i)
            if best is None or key > best[0]:
                best = (key, cand)
    return best[1] if best else None


def repair_cues(path, rec):
    siblings = [c for c in rec["words"]
                if not cue_defect32(rec["en"], c)]
    new_words = []
    for cue in rec["words"]:
        kind = cue_defect32(rec["en"], cue)
        if not kind:
            if cue not in new_words:
                new_words.append(cue)
            continue
        counts[f"cue_defect_{kind}"] += 1
        if cue in MANUAL_CUES:
            repl = list(MANUAL_CUES[cue])
            counts["cue_manual"] += 1
        else:
            one = regenerate(rec["en"], cue,
                             siblings + new_words)
            repl = [one] if one else []
            counts["cue_regenerated" if one else
                   "cue_no_replacement"] += 1
        if not repl:
            if siblings or new_words:
                counts["cue_dropped"] += 1
                replacements.append((kind, cue, "(dropped)", path))
                continue
            warnings.append(f"cue unrepaired, sole cue {path}: "
                            f"{cue!r} {kind}")
            new_words.append(cue)
            continue
        for new in repl:
            after = cue_defect32(rec["en"], new)
            if after:
                warnings.append(
                    f"replacement still defective {path}: "
                    f"{cue!r} -> {new!r} {after}")
            if new.lower() not in rec["en"].lower():
                warnings.append(
                    f"replacement not verbatim {path}: {new!r}")
            if new in new_words or any(
                    new.lower() in s.lower() or
                    s.lower() in new.lower()
                    for s in siblings + new_words):
                counts["cue_nested_dropped"] += 1
                continue
            new_words.append(new)
            replacements.append((kind, cue, new, path))
    # final nested/dup sweep (manual second cues etc.)
    kept = []
    for cue in new_words:
        if cue in kept or any(
                other != cue and cue.lower() in other.lower()
                for other in new_words):
            counts["cue_nested_dropped"] += 1
            continue
        kept.append(cue)
    if not kept:
        warnings.append(f"all cues dropped {path}")
        kept = new_words[:1]
    if kept != rec["words"]:
        rec["words"] = kept
        changes.append((path, "words"))
        counts["changed_words"] += 1


# ------------------------------------------------------------- guards
NAMED_FRAGMENTS = [
    "government-funded school transport argue",
    "games are not inherently",
    "fashion trends reflect more than simple",
    "provide evidence unavailable",
    "produces visits that would otherwise",
    "longer-term benefit comes",
    "society prevents further harm",
    "pay little attention",
    "digital devices are faster",
    "enter comments",
    "selecting the letter",
]


def guards():
    kinds = collections.Counter()
    routes = collections.Counter()
    uniq = set()
    named = not_in_en = over6 = single = nested = 0
    pairs = []
    for path, st, sec, rt, slot, r in records2026():
        if rt not in ALT_ROUTES:
            continue
        pairs.append((path, r["words"]))
        for cue in r["words"]:
            if cue in NAMED_FRAGMENTS:
                named += 1
            if cue.lower() not in r["en"].lower():
                not_in_en += 1
            if len(r25.cue_tokens(cue)) > 6:
                over6 += 1
            if len(r25.cue_tokens(cue)) == 1:
                single += 1
            kind = cue_defect32(r["en"], cue)
            if kind:
                kinds[kind] += 1
                routes[rt] += 1
                uniq.add((r["en"], cue))
    hw_kinds = collections.Counter()
    for path, side, slot, r in records_handwriting():
        pairs.append((path, r["words"]))
        for cue in r["words"]:
            if cue in NAMED_FRAGMENTS:
                named += 1
            if cue.lower() not in r["en"].lower():
                not_in_en += 1
            if len(r25.cue_tokens(cue)) > 6:
                over6 += 1
            if len(r25.cue_tokens(cue)) == 1:
                single += 1
            kind = cue_defect32(r["en"], cue)
            if kind:
                hw_kinds[kind] += 1
                routes["handwriting"] += 1
                uniq.add((r["en"], cue))
    for _path, words in pairs:
        if len(words) != len(set(words)) or any(
                a != b and a.lower() in b.lower()
                for a in words for b in words):
            nested += 1
    de51a = D["de51"]["stances"]["largely_agree"]
    de51d = D["de51"]["stances"]["largely_disagree"]
    de49 = D["de49"]["stances"]["largely_agree"]["body2"]
    return {
        "alt_hand_cue_defects_occ": sum(kinds.values()) +
        sum(hw_kinds.values()),
        "alt_hand_cue_defects_unique": len(uniq),
        "cue_kinds": dict(sorted(
            (kinds + hw_kinds).items())),
        "cue_routes": dict(sorted(routes.items())),
        "named_fragments": named,
        "cues_not_in_en": not_in_en,
        "cues_over_6_tokens": over6,
        "single_token_cues": single,
        "nested_dup_records": nested,
        "de51_agree_requirement_token_exception": bool(
            "required to remain in full-time education until "
            "at least 18" in de51a["intro"]["intro2"]["en"] and
            "very small, tightly defined exception" in
            de51a["intro"]["intro2"]["en"] and
            "required to remain in full-time education until "
            "at least 18" in de51a["conclusion"]["conclusion"]["en"]),
        "de51_disagree_mainstream_equal": bool(
            "mainstream route of equal status" in
            de51d["intro"]["intro2"]["en"] and
            "mainstream route of equal status" in
            de51d["conclusion"]["conclusion"]["en"] and
            "at least 18" in de51d["intro"]["intro2"]["en"] and
            all("mainstream route of equal status" in
                de51d["body2"][rt]["b2s1"]["en"]
                for rt in de51d["body2"])),
        "de51_intro1_required_at_least": all(
            "required to remain in full-time education until "
            "at least 18" in sv["intro"]["intro1"]["en"]
            for sv in D["de51"]["stances"].values()),
        "de61_no_required_trap": all(
            "ought to be required" not in
            sv["intro"]["intro1"]["en"] and
            "bắt buộc" not in sv["intro"]["intro1"]["vi"]
            for sv in D["de61"]["stances"].values()),
        "de46_no_majority_vi": all(
            "phần lớn" not in sv["intro"]["intro1"]["vi"]
            for sv in D["de46"]["stances"].values()),
        "de53_no_majority_vi": all(
            "phần lớn" not in sv["intro"]["intro1"]["vi"].lower()
            for sv in D["de53"]["stances"].values()),
        "de127_position_full_all": all(
            "full" in sv["intro"]["intro2"]["en"] and
            "full" in sv["conclusion"]["conclusion"]["en"]
            for sv in D["de127"]["stances"].values()),
        "de117_intro1_minimum_best": all(
            "minimum legal age for driving" in
            sv["intro"]["intro1"]["en"] and
            "best way to improve road safety" in
            sv["intro"]["intro1"]["en"]
            for sv in D["de117"]["stances"].values()),
        "de49_title_mechanism": all(
            de49[rt]["b2s2"]["title"] == "Cơ chế" and
            de49[rt]["b2s2"]["idea"].startswith("Cơ chế:")
            for rt in de49),
    }


# ------------------------------------------------------------- exacts
def exacts():
    # B de51 intro1: restore required / at least (all stances)
    for st in D["de51"]["stances"]:
        S("de51", st, "intro", "intro1",
          en=("Some argue that every young person should be "
              "required to remain in full-time education until "
              "at least 18."),
          vi=("Một số người cho rằng mọi thanh thiếu niên phải "
              "bắt buộc học toàn thời gian ít nhất đến 18 tuổi."),
          idea=("Diễn đạt lại đề: Mọi thanh thiếu niên phải bắt "
                "buộc học toàn thời gian ít nhất đến 18 tuổi"),
          words=["required to remain in full-time education",
                 "until at least 18"])
    # B de51 largely_agree: requirement + token exception
    S("de51", "largely_agree", "intro", "intro2",
      en=("I largely agree that young people should be required "
          "to remain in full-time education until at least 18, "
          "including full-time practical courses, with only a "
          "very small, tightly defined exception for teenagers "
          "in supervised work combined with part-time study."),
      vi=("Tôi phần lớn đồng ý rằng người trẻ phải bắt buộc học "
          "toàn thời gian ít nhất đến 18 tuổi, kể cả các khóa "
          "thực hành toàn thời gian, và chỉ có một ngoại lệ rất "
          "nhỏ, được xác định chặt chẽ cho thiếu niên làm việc "
          "có giám sát kết hợp học bán thời gian."),
      idea=("Lập trường của bài: Phần lớn đồng ý bắt buộc học "
            "toàn thời gian ít nhất đến 18 tuổi; chỉ một ngoại lệ "
            "rất nhỏ, xác định chặt chẽ"),
      words=["required to remain in full-time education",
             "very small, tightly defined exception"])
    S("de51", "largely_agree", "conclusion", "conclusion",
      en=("On balance, young people should be required to "
          "remain in full-time education until at least 18 so "
          "that they can complete a useful qualification. Only "
          "a very small, tightly defined exception should "
          "allow supervised work with protected part-time study "
          "where that route credibly leads to the same goal. I "
          "largely agree with the requirement until at least "
          "18."),
      vi=("Xét tổng thể, người trẻ phải bắt buộc học toàn thời "
          "gian ít nhất đến 18 tuổi để hoàn tất một chương "
          "trình có bằng cấp hữu ích. Chỉ một ngoại lệ rất nhỏ, "
          "được xác định chặt chẽ mới nên cho phép làm việc có "
          "giám sát kết hợp học bán thời gian được bảo đảm khi "
          "lộ trình đó đáng tin cậy dẫn tới cùng mục tiêu. Tôi "
          "phần lớn đồng ý với yêu cầu bắt buộc ít nhất đến 18 "
          "tuổi."),
      idea=("Khép lập luận: Bắt buộc học toàn thời gian ít nhất "
            "đến 18 tuổi; chỉ ngoại lệ rất nhỏ, xác định chặt chẽ"),
      words=["largely agree with the requirement",
             "protected part-time study"])
    S("de51", "largely_agree", "body1", "b1s1",
      en=("Admittedly, a very small number of teenagers may be "
          "better suited to a tightly defined exception "
          "combining supervised paid work with part-time "
          "study."),
      vi=("Phải thừa nhận rằng một số rất ít thanh thiếu niên "
          "có thể phù hợp hơn với một ngoại lệ được xác định "
          "chặt chẽ, kết hợp làm việc có trả lương, có người "
          "hướng dẫn và học bán thời gian."),
      idea=("Luận điểm chính: Phải thừa nhận rằng một số rất ít "
            "thanh thiếu niên có thể phù hợp hơn với ngoại lệ "
            "xác định chặt chẽ kết hợp làm việc có giám sát và "
            "học bán thời gian"),
      words=["very small number of teenagers",
             "tightly defined exception"])
    S("de51", "largely_agree", "body2", "b2s1",
      en=("More importantly, being required to remain in "
          "full-time education until at least 18 can give young "
          "people more time to complete qualifications and "
          "prepare for later opportunities."),
      vi=("Quan trọng hơn, việc bắt buộc học toàn thời gian ít "
          "nhất đến 18 tuổi có thể cho người trẻ thêm thời gian "
          "để hoàn thành bằng cấp và chuẩn bị cho cơ hội sau "
          "này."),
      idea=("Luận điểm chính: Quan trọng hơn, bắt buộc học toàn "
            "thời gian ít nhất đến 18 tuổi cho người trẻ thêm "
            "thời gian hoàn thành bằng cấp và chuẩn bị cho cơ "
            "hội sau này"),
      words=["required to remain in full-time education",
             "complete qualifications"])
    # B de51 largely_disagree: mainstream equal alternative
    S("de51", "largely_disagree", "intro", "intro2",
      en=("Although continued education can improve "
          "qualifications, I largely disagree that every young "
          "person should be required to remain in full-time "
          "education until at least 18, because supervised paid "
          "work combined with part-time study should be a "
          "mainstream route of equal status, not a small "
          "exception."),
      vi=("Dù tiếp tục học có thể cải thiện bằng cấp, tôi phần "
          "lớn không đồng ý rằng mọi người trẻ phải bắt buộc "
          "học toàn thời gian ít nhất đến 18 tuổi, vì làm việc "
          "có trả lương, có giám sát kết hợp học bán thời gian "
          "nên là một lộ trình phổ biến có vị thế ngang bằng, "
          "không phải một ngoại lệ nhỏ."),
      idea=("Lập trường của bài: Phần lớn không đồng ý bắt buộc "
            "học toàn thời gian ít nhất đến 18 tuổi; làm việc có "
            "giám sát kết hợp học bán thời gian là lộ trình phổ "
            "biến, ngang bằng"),
      words=["mainstream route of equal status",
             "supervised paid work"])
    S("de51", "largely_disagree", "conclusion", "conclusion",
      en=("Full-time education until at least 18 benefits many "
          "teenagers, but supervised paid work combined with "
          "part-time study should be a mainstream route of "
          "equal status for suitable 16- and 17-year-olds, not "
          "a small exception to a universal requirement. I "
          "largely disagree that every young person should be "
          "required to remain in full-time education until at "
          "least 18."),
      vi=("Giáo dục toàn thời gian ít nhất đến 18 tuổi có lợi "
          "cho nhiều thanh thiếu niên, nhưng làm việc có trả "
          "lương, có giám sát kết hợp học bán thời gian nên là "
          "một lộ trình phổ biến có vị thế ngang bằng cho các "
          "em 16–17 tuổi phù hợp, không phải một ngoại lệ nhỏ "
          "của yêu cầu áp dụng cho mọi người. Tôi phần lớn "
          "không đồng ý rằng mọi người trẻ phải bắt buộc học "
          "toàn thời gian ít nhất đến 18 tuổi."),
      idea=("Khép lập luận: Làm việc có giám sát kết hợp học "
            "bán thời gian là lộ trình phổ biến, ngang bằng; "
            "không bắt buộc học toàn thời gian ít nhất đến 18 "
            "tuổi cho mọi người"),
      words=["mainstream route of equal status",
             "largely disagree"])
    S("de51", "largely_disagree", "body1", "b1s1",
      en=("Admittedly, remaining in full-time education until "
          "at least 18 can help teenagers complete "
          "qualifications and prepare for adult "
          "responsibilities."),
      vi=("Phải thừa nhận rằng học toàn thời gian ít nhất đến "
          "18 tuổi có thể giúp thanh thiếu niên hoàn thành "
          "bằng cấp và chuẩn bị cho trách nhiệm của người "
          "trưởng thành."),
      idea=("Luận điểm chính: Phải thừa nhận rằng học toàn thời "
            "gian ít nhất đến 18 tuổi giúp hoàn thành bằng cấp "
            "và chuẩn bị cho trách nhiệm người trưởng thành"),
      words=["remaining in full-time education",
             "complete qualifications"])
    S("de51", "largely_disagree", "body2", "b2s1",
      en=("Supervised paid employment combined with part-time "
          "study should be a mainstream route of equal status "
          "for 16- and 17-year-olds, not merely an exception "
          "for a few who struggle at school."),
      vi=("Làm việc có trả lương, có giám sát kết hợp học bán "
          "thời gian nên là một lộ trình phổ biến có vị thế "
          "ngang bằng cho các em 16–17 tuổi, không chỉ là "
          "ngoại lệ cho một số ít em gặp khó khăn ở trường."),
      idea=("Luận điểm chính: Làm việc có giám sát kết hợp học "
            "bán thời gian là lộ trình phổ biến, ngang bằng cho "
            "em 16–17 tuổi, không chỉ là ngoại lệ"),
      words=["mainstream route of equal status",
             "paid employment"])
    # de51 completely_agree: restore required / at least
    S("de51", "completely_agree", "intro", "intro2",
      en=("I completely agree that young people should be "
          "required to remain in full-time education until at "
          "least 18 because the additional time can help them "
          "complete useful qualifications and avoid decisions "
          "forced by early financial pressure."),
      vi=("Tôi hoàn toàn đồng ý rằng người trẻ phải bắt buộc "
          "học toàn thời gian ít nhất đến 18 tuổi, vì thời gian "
          "học thêm có thể giúp họ hoàn thành bằng cấp hữu ích "
          "và tránh quyết định bị áp lực tài chính sớm ép "
          "buộc."),
      idea=("Lập trường của bài: Hoàn toàn đồng ý bắt buộc học "
            "toàn thời gian ít nhất đến 18 tuổi để hoàn thành "
            "bằng cấp và tránh áp lực tài chính sớm"),
      words=["required to remain in full-time education",
             "complete useful qualifications"])
    S("de51", "completely_agree", "conclusion", "conclusion",
      en=("I support compulsory full-time schooling until at "
          "least 18, including full-time vocational programmes, "
          "because it gives young people time to qualify and "
          "can reduce disadvantages linked to leaving early. I "
          "completely agree that young people should be "
          "required to remain in full-time education until at "
          "least 18."),
      vi=("Tôi ủng hộ việc bắt buộc học toàn thời gian ít nhất "
          "đến 18 tuổi, kể cả qua chương trình nghề toàn thời "
          "gian, vì chính sách này cho người trẻ thời gian lấy "
          "bằng và có thể giảm bất lợi do nghỉ học sớm. Tôi "
          "hoàn toàn đồng ý rằng người trẻ phải bắt buộc học "
          "toàn thời gian ít nhất đến 18 tuổi."),
      idea=("Khép lập luận: Ủng hộ bắt buộc học toàn thời gian "
            "ít nhất đến 18 tuổi, kể cả chương trình nghề toàn "
            "thời gian"),
      words=["completely agree",
             "compulsory full-time schooling"])
    # minor de61 ought/required trap
    for st in D["de61"]["stances"]:
        S("de61", st, "intro", "intro1",
          en=("Parents, it is suggested, should attend a "
              "parenting course every year so that family life "
              "remains happy for children."),
          vi=("Cha mẹ, theo đề xuất, nên tham gia một khóa học "
              "nuôi dạy con mỗi năm để đời sống gia đình vẫn "
              "hạnh phúc cho trẻ."),
          idea=("Diễn đạt lại đề: Cha mẹ nên tham gia một khóa "
                "học nuôi dạy con mỗi năm để đời sống gia đình "
                "vẫn hạnh phúc cho trẻ."),
          words=["attend a parenting course", "every year"])
    # minor de46 majority VI (many, not most)
    for st in D["de46"]["stances"]:
        S("de46", st, "intro", "intro1",
          en=("It is claimed that many people would sooner have "
              "no work at all than stay in employment they find "
              "unrewarding."),
          vi=("Có ý kiến cho rằng nhiều người thà không có việc "
              "làm còn hơn ở lại công việc họ thấy không đáng "
              "làm."),
          idea=("Diễn đạt lại đề: Có ý kiến cho rằng nhiều người "
                "thà không có việc làm còn hơn ở lại công việc "
                "họ thấy không đáng làm."),
          words=["have no work at all", "stay in employment"])
    # minor de53 majority VI (a lot, not most)
    for st in D["de53"]["stances"]:
        S("de53", st, "intro", "intro1",
          en=("Much of the research conducted today, critics "
              "argue, squanders both time and funding."),
          vi=("Rất nhiều nghiên cứu được thực hiện ngày nay, "
              "theo người phê phán, lãng phí cả thời gian lẫn "
              "kinh phí."),
          idea=("Diễn đạt lại đề: Rất nhiều nghiên cứu được thực "
                "hiện ngày nay, theo người phê phán, lãng phí cả "
                "thời gian lẫn kinh phí."),
          words=["research conducted today",
                 "squanders both time and funding"])
    # minor de127 position full (overlay label sync later)
    S("de127", "largely_disagree", "intro", "intro2",
      en=("While I acknowledge that free tuition can improve "
          "access, I largely oppose paying every student's "
          "full course fees because public costs are "
          "substantial and households differ in their need for "
          "assistance."),
      vi=("Dù thừa nhận miễn học phí có thể tăng cơ hội tiếp "
          "cận, tôi phần lớn phản đối việc trả toàn bộ học phí "
          "cho mọi sinh viên vì chi phí công lớn và nhu cầu "
          "hỗ trợ khác nhau giữa các hộ."),
      idea=("Lập trường của bài: Dù thừa nhận miễn học phí có "
            "thể tăng cơ hội tiếp cận, tôi phần lớn phản đối trả "
            "toàn bộ học phí cho mọi sinh viên vì chi phí công "
            "lớn và nhu cầu hỗ trợ khác nhau giữa các hộ"),
      words=["paying every student's full course fees",
             "need for assistance"])
    # minor de117 intro1 minimum legal age / best way
    for st in D["de117"]["stances"]:
        S("de117", st, "intro", "intro1",
          en=("Raising the minimum legal age for driving cars "
              "or motorbikes is proposed as the best way to "
              "improve road safety."),
          vi=("Việc tăng độ tuổi tối thiểu hợp pháp để lái ô tô "
              "hoặc xe máy được đề xuất như cách tốt nhất để cải "
              "thiện an toàn đường bộ."),
          idea=("Diễn đạt lại đề: Tăng độ tuổi tối thiểu hợp "
                "pháp lái ô tô hoặc xe máy là cách tốt nhất cải "
                "thiện an toàn đường bộ."),
          words=["minimum legal age for driving",
                 "best way to improve road safety"])
    # D label de49 concession -> mechanism (title source)
    rec = D["de49"]["stances"]["largely_agree"]["body2"]
    for rt in rec:
        old_idea = rec[rt]["b2s2"]["idea"]
        new_idea = ("Cơ chế:" + old_idea.split(":", 1)[1]
                    if old_idea.startswith("Nhượng bộ:")
                    else old_idea)
        S("de49", "largely_agree", "body2", "b2s2",
          title="Cơ chế", idea=new_idea, routes=[rt])


def main():
    before = guards()
    exacts()
    # E strict systemic: alt routes + guided handwriting
    for path, st, sec, rt, slot, r in records2026():
        if rt in ALT_ROUTES:
            repair_cues(path, r)
    for path, side, slot, r in records_handwriting():
        repair_cues(path, r)
    # EN-changed slots: regenerate structure frame
    en_paths = {p for p, f in changes if f == "en"}
    by_path = {p: r for p, st, sec, rt, slot, r in records2026()}
    by_path.update({p: r for p, side, slot, r in
                    records_handwriting()})
    for path in sorted(en_paths):
        rec = by_path[path]
        for cue in rec["words"]:
            if cue.lower() not in rec["en"].lower():
                warnings.append(f"words not in EN {path}: {cue}")
        new = r25.make_structure25(rec["en"])
        new, _kinds = r25.repair_structure(rec["en"], new)
        new, _found = r31.repair_structure31(rec["en"], new)
        if new != rec.get("structure"):
            rec["structure"] = new
            changes.append((path, "structure"))
            counts["changed_structure"] += 1
        if "[" not in new:
            warnings.append(f"structure no placeholder {path}")
    # Integrator fold-back (round32 sync pre-check): regenerated
    # frames masked the subject head "people/person" before
    # "should/would" (structureCollapse: de46 intro1 x3, de51
    # people x4; de51 "every young person" x3 same class).
    # Unmask the subject head; de46 masks "work" instead so the
    # frame keeps a placeholder, de51 frames keep their other
    # placeholders.
    for path, st, sec, rt, slot, r in records2026():
        struct = r.get("structure") or ""
        new = struct
        if "every young [nội dung] should" in new:
            new = new.replace("every young [nội dung] should",
                              "every young person should")
        if "young [nội dung] should" in new:
            new = new.replace("young [nội dung] should",
                              "young people should")
        if "many [nội dung] would sooner have no work" in new:
            new = new.replace(
                "many [nội dung] would sooner have no work",
                "many people would sooner have no [nội dung]")
        if new != struct:
            r["structure"] = new
            changes.append((path, "structure"))
            counts["changed_structure_integrator"] += 1
    after = guards()
    if not DRY:
        for fn in FILES:
            out = json.dumps(DATA[fn], ensure_ascii=False,
                             indent=2) + "\n"
            if (ROOT / fn).read_text(encoding="utf-8") != out:
                (ROOT / fn).write_text(out, encoding="utf-8")
                counts[f"file_written_{fn}"] += 1
    print("guards before:", before)
    print("guards after: ", after)
    print("counts:", dict(sorted(counts.items())))
    by_field = collections.Counter(f for _p, f in changes)
    print(f"slots changed: {len(changes)} {dict(by_field)}")
    for path, field in changes:
        print(f"  {field}: {path}")
    uniq_repl = {}
    for kind, old, new, path in replacements:
        uniq_repl.setdefault((kind, old, new), []).append(path)
    print(f"cue replacements occ: {len(replacements)} "
          f"unique: {len(uniq_repl)}")
    for (kind, old, new), paths in sorted(uniq_repl.items()):
        print(f"  [{kind}] {old!r} -> {new!r} x{len(paths)}")
    for w in warnings:
        print("WARNING:", w)


if __name__ == "__main__":
    main()
