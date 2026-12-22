#!/usr/bin/env python3
"""Round-23 data-overlay fixer (audit round 17).

Owns ONLY academic-v2.json.  Idempotent: every edit is set-to-value or
keyed by (year, id, term); assembly/formula regeneration is driven by
detectors that the regenerated output passes, so a second run is a no-op
(apart from re-printing counts).

Scope:
  A Tab1 paraphrase exacts + 'views differ on X and Y' normative scan.
  B Tab2: population IPA, attestation word-boundary relabel, example
    exact-term fixes, sampled minors, 'khong dung' wrong-form labelling.
  C Tab3 assembly: constrained re-chunking of defective parts.
    Chunks are whole constituents/clauses; coordinated NP/PP/VP are
    never severed; join of all chunks (all sentence parts) == EN exact.
  D Tab3 formula: regenerate defective formulas from assembly chunks
    (whole-constituent slots, true labels, function words retained);
    slot.structure kept in sync with tab3 formula.
  E Guided overlay: true chunk roles + handwriting divergence fields.

No source/JS/docs files are touched.  Pipeline (integrator round 24): ... round23_source ->
round23_sync -> round23_overlay -> round24_source ->
round24_sync -> round24_overlay -> node check.js.
The integrator syncs overlay slots from source before this script
runs, so assembly/formula here match the synced EN; stance slot
en/vi are not edited here.
"""
import collections
from collections import Counter
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------------- lexicon
MODALS = {"can", "could", "may", "might", "must", "should", "would",
          "will", "shall", "cannot"}
AUX = {"am", "is", "are", "was", "were", "has", "have", "had",
       "do", "does", "did"}
BE = {"am", "is", "are", "was", "were", "be", "been", "being"}
DET = {"the", "a", "an", "this", "that", "these", "those", "their",
       "its", "his", "her", "our", "your", "my", "each", "every",
       "any", "some", "no", "other", "another", "one", "two", "more",
       "most", "much", "many", "several", "all", "both", "such",
       "few", "less", "fewer", "own", "same", "first", "second",
       "third"}
PREP = {"in", "on", "at", "for", "with", "from", "of", "to", "by",
        "about", "against", "between", "among", "under", "over",
        "into", "through", "during", "as", "than", "like", "without",
        "within", "across", "after", "before", "behind", "beyond",
        "upon", "per", "via", "towards", "toward", "onto", "off",
        "around", "along", "despite"}
PRON = {"i", "we", "they", "he", "she", "it", "you", "who", "which",
        "that", "there", "this", "these", "those", "everyone",
        "someone", "anyone", "nobody", "everybody", "others"}
ADV = set("""often usually always also still then therefore thus hence
frequently rarely seldom sometimes generally typically increasingly
largely firmly clearly undoubtedly mainly primarily particularly
especially regularly gradually rapidly easily effectively fully partly
completely entirely strongly deeply widely naturally directly
successfully properly quickly slowly merely simply only even just
already now never not rather quite very well together alone instead
however nevertheless moreover furthermore indeed consequently finally
meanwhile otherwise similarly likewise abroad ahead apart aside away
back forward home indoors outdoors overseas first second third""".split())
NOUN_HOM = set("""support study work change changes increase increases
use uses need needs demand demands access benefit benefits result
results effect effects impact process approach cost costs rate rates
level levels form type practice research experience waste damage
control concern view limit limits rise fall decrease attempt effort
price amount number part point case kind way means end start leave
account accounts influence disadvantage disadvantages advantage
advantages studies works plan plans report reports record records
list group groups share shares order orders offer offers answer
answers question questions reason reasons cause causes focus target
targets goal goals risk risks trend trends pattern patterns skill
skills service services system systems policy policies programme
programmes program programs measure measures step steps stage stages
period periods time times place places area areas field fields
sector sectors industry industries market markets community
communities society societies country countries government
governments school schools student students people children parents
teachers workers families residents citizens consumers patients
drivers users readers visitors tourists farmers companies businesses
organisations organizations authorities councils cities towns
villages homes houses buildings roads cars buses trains books
lessons classes courses subjects languages jobs careers
opportunities choices decisions problems issues challenges
difficulties pressures conditions standards rules laws rights duties
responsibilities habits routines activities events products goods
resources materials tools devices networks facilities spaces funds values services goods needs practices shift decline
gains losses influences weaknesses strengths expectations routines
pressures demands needs costs prices levels rates""".split())
BASE = set("""absorb accept access achieve act adapt add address adjust
admit adopt advertise affect afford agree aim allocate allow alter
analyse analyze anticipate apologise appear apply argue arrange
arrive ask assess assist attach attend attract avoid award ban bear
become begin behave believe belong benefit borrow break bring broaden
build buy campaign carry cause challenge change charge choose claim
classify close collaborate collect combine come commit communicate
compare compete complete compose concentrate concern conduct confirm
connect consider consist contain continue contribute control convert
convince cook copy correct cost count create cultivate cut cycle
damage deal debate decide decline decrease deepen define deliver
demand demonstrate depend describe design destroy detect determine
develop devote diagnose die differ direct disappear discover discuss
distinguish distribute divert do draw drive drop earn educate employ
enable encourage enforce engage enhance enjoy ensure enter establish
evaluate exceed exchange exclude exercise exist expand expect explain
explore expose extend face fail fall favour favor feel finance find
finish fit focus follow force form foster found function gain
generate get give go govern graduate grow guarantee guide happen harm
harvest have hear heat help hold identify ignore illustrate implement
impose improve include increase indicate influence inform insist
inspire install introduce invent invest involve isolate issue join
judge justify keep know lack land last laugh lead learn leave lend
let limit link listen live locate look lose love lower maintain make
manage manufacture mark match matter mean measure meet mention
migrate miss monitor move narrow need neglect negotiate notice obtain
occupy occur offer open operate oppose organise organize outweigh
overcome owe own participate pass pay perform permit persuade place
plan play practise practice predict prefer prepare present preserve
prevent prioritise produce promise promote protect provide publish
punish purchase pursue put qualify raise reach read realise realize
receive recognise recognize recommend recruit reduce refer reflect
refuse regard register regulate reject rely remain remember remove
rent repair repeat replace represent require research resemble resist
resolve respond restrict retain return reveal reward rise run save
say scale search secure see seek seem select sell send separate serve
set settle shape share shift show signal simplify slow solve spend
spread stand start stay stop store strengthen stress struggle study
submit succeed suffer suggest suit supply support suppose survive
sustain take talk target teach tend test think throw train transfer
transform translate travel treat try turn undergo understand
undertake unify use vary verify visit volunteer wait walk want warn
waste watch weaken wear widen win work worry write yield type sign
sort file retrieve archive browse click scroll text email message
call visit meet greet invite welcome thank congratulate celebrate
attend join enter exit depart return commute relocate reside speak
watch compete retire vote elect rule punish reward fine tax fund
borrow lend insure defend ratify monitor inspect audit evaluate
assess calculate estimate forecast summarise recommend propose assert
deny acknowledge emphasise highlight illustrate demonstrate indicate
reveal imply assume suppose expect intend decide choose refuse approve
oppose favour prefer enjoy avoid risk delay postpone cancel arrange
prepare supply deliver distribute transport import export manufacture
construct design invent discover explore investigate examine treat
cure heal recover suffer survive worsen vary differ depend rely
consist involve comprise represent constitute deserve possess belong
exist occur happen remain seem appear feel look sound stay keep turn
exploit nudge edit handle point house push pull drag lift carry
fetch bring take send deliver collect gather assemble install remove
replace repair maintain operate manage supervise oversee coordinate
facilitate enable empower encourage motivate inspire persuade convince
discourage prevent prohibit forbid allow permit require oblige force
compel urge advise warn remind inform notify announce declare state
claim argue assert contend maintain insist suggest propose recommend
conclude assume suppose expect anticipate predict estimate calculate
measure assess evaluate judge consider regard view perceive notice
observe recognise identify distinguish compare contrast relate link
connect associate combine integrate merge separate divide split share
distribute allocate assign devote dedicate commit engage participate
contribute cooperate collaborate compete negotiate compromise agree
disagree approve oppose support resist protest campaign vote elect
govern regulate legislate enforce implement administer manage fund
finance subsidise tax spend save invest borrow lend owe repay earn
pay charge cost price value assess estimate budget account audit
""".split())
BASE |= set("""experience excel dominate fear homogenise homogenize
underpin market sing ring swing sting fling wring string bring
span update upgrade upload download automate digitise standardise modernise evolve encompass encounter revise inspire admire underestimate overestimate appreciate depreciate accumulate consolidate
deteriorate fluctuate stagnate accelerate decelerate intensify
exacerbate alleviate mitigate aggravate compensate offset outweigh
undermine reinforce strengthen weaken broaden narrow deepen heighten
sharpen soften harden flatten straighten lengthen shorten widen
tighten loosen brighten darken lighten sweeten worsen lessen
""".split())
IRREG_PAST = set("""became began broke brought built bought caught
chose came dealt did drew drove fell felt found gave went grew had
heard held kept knew led left lent lost made meant met paid ran read
rose said saw sent set sold spent stood took taught thought threw
told understood wore won wrote was were arose bore beat bit blew
forgot forgave froze hid lay rode rang sang sat shook spoke stole
swam tore woke bound fed fought hung lit shot shut slid stuck struck
swore swept tore wept wound""".split())
DOUBLING = {"commit", "stop", "plan", "drop", "prefer", "refer",
            "occur", "admit", "permit", "submit", "control", "travel",
            "label", "model", "fuel", "cancel", "equal", "total",
            "signal", "initial", "format", "program", "equip", "ban",
            "bar", "beg", "chat", "chop", "clap", "drag", "fit",
            "grab", "grip", "hug", "jam", "jog", "knit", "nod",
            "pat", "pin", "plot", "plug", "rob", "rub", "scan",
            "ship", "shop", "slam", "slip", "snap", "spot", "step",
            "stir", "strap", "strip", "tap", "tip", "trap", "trip",
            "wrap", "compel", "expel", "repel", "regret", "forget"}


def verb_forms():
    s = set(BASE) | MODALS | AUX | BE | IRREG_PAST
    for b in list(BASE):
        s.add(b + "s")
        if b.endswith(("s", "x", "z", "ch", "sh")):
            s.add(b + "es")
        if b.endswith("y") and len(b) > 1 and b[-2] not in "aeiou":
            s.add(b[:-1] + "ies")
            s.add(b[:-1] + "ied")
        if b in DOUBLING:
            s.add(b + b[-1] + "ed")
            s.add(b + b[-1] + "ing")
        if b.endswith("e"):
            s.add(b + "d")
            s.add(b[:-1] + "ing")
        else:
            s.add(b + "ed")
            s.add(b + "ing")
        if b.endswith("ie"):
            s.add(b[:-2] + "ying")
    return s


VERBS = verb_forms()
ADJ_MOD = set("""early public economic political social national local
general special certain different important available possible
necessary essential effective successful popular common modern
traditional physical mental financial environmental cultural
educational professional personal individual human natural global
international urban rural young old good better best high low great
small big long short strong weak free full whole single separate
various numerous several many much more most less fewer own further
additional extra specific particular overall total complete entire
real true actual potential likely unlikely able unable willing ready
aware responsible similar large main key new other such same first
second third limited growing increasing rising demanding trained
supervised guided advanced standardised standardized guaranteed
flexible postgraduate everyday narrow broader low scarce spare
repeated shared one two certain whole full minor major single""".split())
PLURAL_SUBJ = {"people", "children", "men", "women", "some", "many",
               "few", "most", "all", "both", "others", "they", "we",
               "you", "i"}


def clean(w):
    return w.lower().strip(",;:!?()\"'’")


def words_of(text):
    return [clean(w) for w in text.split()]


def finite_candidates(raw):
    """Indices of finite verb heads in raw token list."""
    ws = [clean(w) for w in raw]
    out = []
    for i, w in enumerate(ws):
        if i == 0:
            if w in AUX | MODALS:
                out.append(i)
            continue
        prev = ws[i - 1]
        if raw[i - 1].endswith(",") and w not in AUX | MODALS:
            continue  # list item / appositive
        if w in MODALS | AUX:
            out.append(i)
            continue
        if w not in VERBS or (w.endswith("ing") and w not in BASE):
            continue
        if prev in PREP:
            continue
        if prev in DET and prev not in ("this", "that", "these",
                                         "those", "some", "many",
                                         "few", "most", "all", "both"):
            continue
        if prev in ("that", "who", "which"):
            out.append(i)  # relative verb
            continue
        if prev in ("this", "that") and w in BASE and w in NOUN_HOM:
            continue  # this view / that support = noun
        # s-form plural-noun false positives after adjective modifier:
        # "early influences shape", "public funds must", "economic gains,"
        if w.endswith("s") and w not in BASE and prev in ADJ_MOD:
            continue
        if w in NOUN_HOM and prev in ADJ_MOD:
            continue
        if w in NOUN_HOM and w.endswith("s") and w not in BASE \
                and prev not in DET | PREP:
            out.append(i)  # singular subject + s-verb: shortcut offers
            continue
        if w in NOUN_HOM:
            window = ws[max(0, i - 10):i]
            plural_subj = any(
                x in PLURAL_SUBJ or (x.endswith("s") and x not in
                                     ("this", "its", "his", "less",
                                      "news", "business", "access",
                                      "process", "analysis", "series"))
                for x in window)
            if prev in PRON or prev in ADV or prev.endswith("ly") \
                    or plural_subj:
                pass
            else:
                continue
        if w.endswith("s") and w not in BASE:
            out.append(i)
        elif w.endswith("ed") or w in IRREG_PAST:
            nxt = ws[i + 1] if i + 1 < len(ws) else ""
            if (prev in ADV or prev.endswith("ly")) and nxt \
                    and nxt not in PREP | DET | PRON | ADV:
                continue  # participle modifier: widely shared language
            out.append(i)
        elif w in BASE:
            window = ws[max(0, i - 10):i]
            plural_subj = any(
                x in PLURAL_SUBJ or (x.endswith("s") and x not in
                                     ("this", "its", "his", "less",
                                      "news", "business", "access",
                                      "process", "analysis", "series",
                                      "species"))
                for x in window)
            if prev in PRON or prev in ADV or prev.endswith("ly") \
                    or prev in ("and", "or", "but") or plural_subj \
                    or "and" in window:
                out.append(i)
    return out


def has_finite(text):
    return bool(finite_candidates(text.split()))


def clause_subject_verb(raw, start, end):
    seg = raw[start:end]
    for c in finite_candidates(seg):
        if c == 0 or c > 7:
            continue
        subj = seg[:c]
        sws = [clean(t) for t in subj]
        if any(t.endswith((",", ";", ":")) for t in subj):
            continue
        if any(w in ("which", "who", "when", "where", "how",
                     "whether") for w in sws) or "that" in sws[1:]:
            continue
        if any(w in ADV and w not in ("same", "other") for w in sws) \
                and not (sws[0] in PRON and len(sws) <= 3):
            continue
        if sws[-1] in PREP | {"and", "or", "but", "a", "an", "the"}:
            continue
        # pronoun after a noun = next clause glued on ("health; I ...")
        if any(w in ("i", "we", "they", "he", "she") for w in sws[1:]):
            continue
        return c
    return None

# ---------------------------------------------------------------- chunker
LINKERS = ["on the other hand", "as a result", "as a consequence",
           "for this reason", "in other words", "more importantly",
           "above all", "in particular", "in contrast", "by contrast",
           "in addition", "for example", "for instance",
           "in conclusion", "to conclude", "in summary", "to sum up",
           "at the same time", "in the long term", "in the short term",
           "in general", "in practice", "in reality", "in fact",
           "on balance", "overall", "however", "nevertheless",
           "nonetheless", "therefore", "thus", "consequently",
           "moreover", "furthermore", "admittedly", "similarly",
           "likewise", "instead", "meanwhile", "finally", "firstly",
           "secondly", "first", "second", "indeed", "clearly",
           "undoubtedly", "arguably", "naturally", "unfortunately",
           "fortunately", "importantly", "significantly", "generally",
           "particularly", "especially", "specifically", "notably",
           "conversely", "alternatively", "otherwise", "hence",
           "accordingly", "subsequently", "previously", "recently",
           "currently", "today", "nowadays"]
NON_FINAL_LINKERS = {"more importantly", "above all", "in conclusion",
                     "to conclude", "in summary", "to sum up",
                     "as a result", "moreover", "furthermore",
                     "in addition", "by contrast", "in contrast",
                     "for this reason", "on balance", "overall",
                     "firstly", "secondly", "first", "second"}
SUB_ROLE = {"although": "concession_clause",
            "even though": "concession_clause",
            "whereas": "concession_clause",
            "while": "concession_clause",
            "if": "condition_clause", "unless": "condition_clause",
            "once": "condition_clause",
            "because": "subordinate_clause",
            "since": "subordinate_clause",
            "when": "subordinate_clause",
            "whenever": "subordinate_clause",
            "where": "subordinate_clause",
            "as": "subordinate_clause",
            "so that": "subordinate_clause",
            "provided": "condition_clause",
            "provided that": "condition_clause",
            "as long as": "condition_clause",
            "even if": "condition_clause",
            "as soon as": "subordinate_clause"}


def starter_at(ws, i):
    for n in (3, 2, 1):
        ph = " ".join(ws[i:i + n])
        if ph in SUB_ROLE:
            return ph, SUB_ROLE[ph]
    return None, None


def fronted_segment(raw):
    ws = [clean(w) for w in raw]
    text = " ".join(raw).lower()
    for link in sorted(LINKERS, key=len, reverse=True):
        if text.startswith(link + ","):
            return (len(link.split()), "linker",
                    None if link in NON_FINAL_LINKERS else "linker")
    starter, role = starter_at(ws, 0)
    if ws[0] == "whether" and len(ws) > 1 and ws[1] in PREP:
        starter, role = "whether", "concession_clause"
    pp_starter = ws[0] in PREP and ws[0] != "as"
    gerund_starter = ws[0].endswith("ing") and ws[0] in VERBS
    infinitive_starter = ws[0] == "to" and len(ws) > 1 and ws[1] in BASE
    if not (starter or pp_starter or gerund_starter
            or infinitive_starter):
        return None
    for i, tok in enumerate(raw):
        if not tok.endswith(","):
            continue
        head, rest = raw[:i + 1], raw[i + 1:]
        if len(head) < 2 or len(rest) < 4:
            continue
        if clean(rest[0]) in ("and", "or", "but"):
            continue
        c = clause_subject_verb(raw, i + 1, len(raw))
        if c is None:
            if pp_starter and len(head) <= 6 and (
                    clean(rest[0]).endswith("ing")
                    or clean(rest[0]) in PRON | DET) \
                    and finite_candidates(rest):
                pass
            else:
                continue
        if starter:
            if not has_finite(" ".join(head)):
                if ws[0] in ("while", "when") and len(ws) > 1 \
                        and ws[1].endswith("ing"):
                    return (i + 1, "adverbial", None)
                continue
            movable = "fronted" if starter in (
                "although", "even though", "because", "since", "if",
                "whereas", "even if") else None
            return (i + 1, role, movable)
        if pp_starter:
            if has_finite(" ".join(head)) and not any(
                    w in ("that", "which", "who") for w in ws[:i]):
                continue
            if ws[0] == "by" and clean(rest[0]).endswith("ing") \
                    and any(t.endswith(",") for t in rest[:8]):
                continue  # gerund list continues
            role = "adverbial" if (len(ws) > 1
                                   and ws[1].endswith("ing")) \
                or ws[0] in ("without", "despite", "instead") \
                else "prepositional_phrase"
            movable = None
            if ws[0] == "by" and len(ws) > 1 and ws[1].endswith("ing"):
                movable = "fronted"
            if ws[0] in ("in", "on", "at") and len(head) <= 5 \
                    and role == "prepositional_phrase":
                movable = "fronted"
            return (i + 1, role, movable)
        if gerund_starter or infinitive_starter:
            if has_finite(" ".join(head)):
                continue
            return (i + 1, "adverbial", None)
    return None


def segment_sentence(raw):
    ws = [clean(w) for w in raw]
    n = len(raw)
    segs, start = [], 0
    pending_role = pending_mov = None
    fr = fronted_segment(raw)
    if fr:
        end, role, mov = fr
        segs.append([0, end, role, mov])
        start = end
        if role == "linker":
            fr2 = fronted_segment(raw[start:])
            if fr2:
                end2, role2, mov2 = fr2
                segs.append([start, start + end2, role2, mov2])
                start = start + end2
    i = start + 2
    while i < n - 1:
        seg_raw = raw[start:i]
        seg_finite = has_finite(" ".join(seg_raw))
        w, prev_raw = ws[i], raw[i - 1]
        boundary = None
        if prev_raw.endswith(";"):
            boundary = ("main_clause", None)
        elif prev_raw.endswith(":") \
                and clause_subject_verb(raw, i, n) is not None:
            boundary = ("main_clause", None)
        elif prev_raw.endswith(",") and (
                w in ("including", "especially", "particularly")
                or (w == "such" and i + 1 < n and ws[i + 1] == "as")):
            close = None
            for j in range(i + 2, n - 1):
                if raw[j].endswith(",") and (
                        ws[j + 1] in MODALS | AUX
                        or ws[j + 1] in ("and", "but")
                        or starter_at(ws, j + 1)[0]
                        or (finite_candidates(raw[j + 1:j + 4])
                            and finite_candidates(raw[j + 1:j + 4])[0] == 0)):
                    close = j + 1
                    break
            segs.append([start, i, pending_role, pending_mov])
            endp = close if close else n
            segs.append([i, endp, "adverbial", None])
            start, pending_role, pending_mov = endp, None, None
            i = start + 1
            continue
        elif w in ("and", "but", "or", "yet", "so") and seg_finite:
            if i + 1 < n and ws[i + 1] in VERBS \
                    and not ws[i + 1].endswith("ing") \
                    and ws[i + 1] not in NOUN_HOM:
                # coordinated VP conjunct (and adapt / and helps / or replaced)
                if i + 2 >= n or ws[i + 2] in DET | PRON | PREP \
                        or ws[i + 2].endswith("ly") or ws[i + 2] in ADV \
                        or ws[i + 1].endswith("ed"):
                    boundary = ("verb_phrase", None)
            if boundary is None:
                c = clause_subject_verb(raw, i + 1, n)
                if c is not None and c <= 3:
                    boundary = ("main_clause", None)
            if boundary is None and i + 1 < n \
                    and ws[i + 1] in MODALS | AUX:
                boundary = ("verb_phrase", None)
        if boundary is None:
            starter, role = starter_at(ws, i)
            if starter and seg_finite and i > start:
                if starter == "as" and not (i + 2 < n
                                            and ws[i + 1] == "soon"):
                    starter = None
                elif starter == "once" \
                        and not prev_raw.endswith((",", ";")):
                    starter = None
                elif starter == "since" \
                        and clause_subject_verb(raw, i + 1, n) is None:
                    starter = None
                elif w in ("while", "when") and i + 1 < n and (
                        ws[i + 1].endswith("ing")
                        or (ws[i + 1] in ADV and i + 2 < n
                            and ws[i + 2].endswith("ing"))):
                    boundary = ("adverbial", None)
                    starter = None
                elif starter == "because" and i + 1 < n \
                        and ws[i + 1] == "of":
                    boundary = ("adverbial", None)
                    starter = None
                if starter:
                    c = clause_subject_verb(
                        raw, i + len(starter.split()), n)
                    if c is not None and c <= 9:
                        boundary = (role, None)
        if boundary is None and w == "where" and seg_finite \
                and clause_subject_verb(raw, i + 1, n) is not None:
            boundary = ("relative_clause", None)
        if boundary is None and prev_raw.endswith(",") \
                and w in ("which", "who", "whom", "whose", "where") \
                and seg_finite:
            if clause_subject_verb(raw, i, n) is not None \
                    or (i + 1 < n and ws[i + 1] in VERBS):
                boundary = ("relative_clause", None)
        if boundary is None and w == "that" and seg_finite and i > start:
            prev = ws[i - 1]
            seg_cands = finite_candidates(seg_raw)
            prev_is_verb = bool(seg_cands) and seg_cands[-1] == len(seg_raw) - 1
            if prev_is_verb or prev.endswith("ly") or prev in (
                    "true", "clear", "likely", "possible", "important",
                    "essential", "necessary", "aware", "sure",
                    "certain"):
                if clause_subject_verb(raw, i + 1, n) is not None:
                    boundary = ("that_clause", None)
        if boundary is None and w in ("how", "whether", "what", "why") \
                and seg_finite and ws[i - 1] in VERBS:
            if clause_subject_verb(raw, i + 1, n) is not None:
                boundary = ("complement", None)
        if boundary is None and prev_raw.endswith(",") and seg_finite \
                and w.endswith("ing") and w in VERBS:
            if not re.search(r"\b(be|been|being)\b[^,]*\w+ed,$",
                             " ".join(seg_raw).lower()):
                boundary = ("adverbial", None)
        if boundary is None and prev_raw.endswith(",") and seg_finite \
                and w.endswith("ed") and w in VERBS \
                and i + 1 < n and ws[i + 1] in PREP:
            boundary = ("adverbial", None)
        if boundary is None and seg_finite:
            if (w == "rather" and i + 1 < n and ws[i + 1] == "than") \
                    or (w == "instead" and i + 1 < n
                        and ws[i + 1] == "of"):
                boundary = ("adverbial", None)
            elif w in ("without", "by", "before", "after") \
                    and i + 1 < n and ws[i + 1].endswith("ing") \
                    and ws[i + 1] in VERBS:
                if prev_raw.endswith(",") or w == "without":
                    boundary = ("adverbial", None)
        if boundary:
            segs.append([start, i, pending_role, pending_mov])
            start = i
            pending_role, pending_mov = boundary
            i = start + 2
            continue
        i += 1
    if start < n:
        segs.append([start, n, pending_role, pending_mov])
    return [s for s in segs if s[1] > s[0]]


PHRASAL_PREP = {"rely": "on", "depend": "on", "focus": "on",
                "consist": "of", "lead": "to", "result": "in",
                "contribute": "to", "adapt": "to", "respond": "to",
                "react": "to", "refer": "to", "apply": "to",
                "belong": "to", "listen": "to", "look": "at",
                "wait": "for", "search": "for", "prepare": "for",
                "qualify": "for", "compete": "with",
                "cooperate": "with", "participate": "in",
                "succeed": "in", "specialise": "in",
                "specialize": "in", "invest": "in", "engage": "in",
                "amount": "to", "correspond": "to", "relate": "to",
                "connect": "to", "link": "to", "compare": "with",
                "deal": "with", "cope": "with", "interfere": "with",
                "agree": "with", "disagree": "with", "argue": "with",
                "comply": "with", "differ": "from", "suffer": "from",
                "benefit": "from", "recover": "from", "escape": "from",
                "protect": "from", "prevent": "from", "stop": "from",
                "keep": "from", "discourage": "from", "ban": "from",
                "point": "to", "aim": "to", "tend": "to"}


def verb_group_end(raw, start):
    ws = [clean(w) for w in raw]
    n = len(ws)
    i, w = start, ws[start]

    def skip_adv(j):
        while j < n and (ws[j] in ADV or ws[j].endswith("ly")) \
                and ws[j] != "only":
            j += 1
        return j

    if w in MODALS:
        j = skip_adv(i + 1)
        if j < n and ws[j] == "not":
            j = skip_adv(j + 1)
        if j < n and ws[j] in BE | {"have"}:
            k = skip_adv(j + 1)
            end = k + 1 if k < n and (ws[k].endswith(("ed", "ing"))
                                      or ws[k] in IRREG_PAST
                                      or ws[k] in VERBS) else j + 1
        elif j < n and ws[j] not in DET | PREP | PRON:
            end = j + 1  # modal + content word is the main verb
            if ws[j] in BE | {"have"} and end < n \
                    and ws[end] not in DET | PREP:
                end += 1
        else:
            end = i + 1
    elif w in BE:
        j = skip_adv(i + 1)
        end = j + 1 if j < n and (ws[j].endswith(("ed", "ing"))
                                  or ws[j] in IRREG_PAST) \
            and ws[j] in VERBS else i + 1
    elif w in ("has", "have", "had"):
        j = skip_adv(i + 1)
        if j < n and (ws[j].endswith(("ed", "ing"))
                      or ws[j] in IRREG_PAST or ws[j] in BE) \
                and ws[j] in VERBS | BE:
            end = j + 1
            if ws[j] in BE:
                k = skip_adv(end)
                if k < n and (ws[k].endswith(("ed", "ing"))
                              or ws[k] in IRREG_PAST):
                    end = k + 1
        else:
            end = i + 1
    elif w in ("do", "does", "did"):
        j = skip_adv(i + 1)
        if j < n and ws[j] == "not":
            j = skip_adv(j + 1)
        end = j + 1 if j < n and ws[j] in BASE else i + 1
    else:
        end = i + 1
        stem = w if w in PHRASAL_PREP else None
        if stem is None:
            for suf in ("ies", "es", "s", "ed", "d"):
                if w.endswith(suf):
                    cand = w[:-len(suf)] + ("y" if suf == "ies" else "")
                    if cand in PHRASAL_PREP:
                        stem = cand
                        break
                    if cand + "e" in PHRASAL_PREP:
                        stem = cand + "e"
                        break
        if stem and end < n and ws[end] == PHRASAL_PREP[stem] \
                and stem not in ("tend", "aim"):
            end += 1
        elif end < n and ws[end] in ("up", "out", "off", "away",
                                     "back", "down", "over",
                                     "through") and w in (
                "set", "carry", "bring", "take", "put", "make",
                "give", "break", "build", "cut", "point", "sum",
                "follow", "keep", "hold", "turn", "work", "figure",
                "find", "come", "go", "get", "look", "move", "pass",
                "pick", "pull", "push", "run", "send", "show",
                "stand", "throw", "write"):
            end += 1
    # coordinated participle list: typed, edited, copied and shared
    while True:
        j = end
        if j < n and raw[j - 1].endswith(",") \
                and (ws[j].endswith(("ed", "ing"))
                     or ws[j] in IRREG_PAST) and ws[j] in VERBS \
                and (ws[end - 1].endswith(("ed", "ing"))
                     or ws[end - 1] in IRREG_PAST):
            end = j + 1
            continue
        if j + 1 < n and ws[j] in ("and", "or") \
                and (ws[j + 1].endswith(("ed", "ing"))
                     or ws[j + 1] in IRREG_PAST) \
                and ws[j + 1] in VERBS \
                and (ws[end - 1].endswith(("ed", "ing"))
                     or ws[end - 1] in IRREG_PAST):
            end = j + 2
            continue
        break
    if end < n and (ws[end] in ADV or ws[end].endswith("ly")) \
            and ws[end] not in ("less", "more", "most", "least"):
        nxt = ws[end + 1] if end + 1 < n else ""
        if end + 1 >= n or nxt in ("because", "although", "while",
                                   "if", "when", "and", "but", "or") \
                or raw[end].endswith(","):
            end += 1
    return end


def split_subject_vp(raw):
    ws = [clean(w) for w in raw]
    n = len(raw)
    if n == 2:
        return [(raw[0], "subject_np"), (raw[1], "verb_phrase")]
    if n < 3:
        return None
    cands = finite_candidates(raw)
    if not cands:
        return None
    if ws[0] in ("whether", "how", "what", "why"):
        # noun-clause subject: main verb is the last finite candidate
        # that follows a complete embedded predicate
        if len(cands) >= 2:
            main = cands[-1]
            if main >= 2 and ws[main] in AUX | MODALS \
                    or (main >= 4 and ws[main].endswith("s")):
                pass
            else:
                return None
        else:
            return None
    else:
        rel = None
        for i, w in enumerate(ws):
            if w in ("that", "who", "which", "whose", "where") \
                    and i > 0 and i < cands[-1]:
                if cands[0] < i:
                    break
                rel = i
                break
        if rel is not None:
            after = [c for c in cands if c > rel]
            if len(after) >= 3 and ws[after[0]] in AUX \
                    and ws[after[1]].endswith(("ed", "ing")):
                after = after[1:]  # relative predicate = aux+participle
            if len(after) >= 2:
                nxt = [c for c in after[1:] if c >= after[0] + 2]
                if not nxt:
                    return None
                main = nxt[0]
            else:
                return None
        else:
            main = cands[0]
            # modal/aux main verb after gerund/participle/relative subject:
            # "allowing pupils a break can give", "athlete required ... would face"
            modals = [c for c in cands if ws[c] in MODALS | AUX]
            if modals and modals[0] > main and (
                    ws[0].endswith("ing")
                    or any(ws[k].endswith("ed") for k in range(main))
                    or any(ws[k] in PRON for k in range(1, main))):
                main = modals[0]
            # participle modifier in subject: crimes committed by X demand
            if ws[main].endswith("ed") and len(cands) > 1:
                later = [c for c in cands[1:]
                         if ws[c] in AUX | MODALS or ws[c] in BASE
                         or ws[c].endswith("s")]
                if later and any(ws[k] in PREP
                                 for k in range(main + 1, later[0])):
                    main = later[0]
    if main == 0 or main > (24 if ws[0] in ("whether", "how", "what") else 16):
        return None
    subj_end = main
    while subj_end > 1 and (ws[subj_end - 1] in ADV
                            or ws[subj_end - 1].endswith("ly")):
        subj_end -= 1
    subj = raw[:subj_end]
    if not subj:
        return None
    if len(subj) > 1 and clean(subj[-1]) in DET | PREP | ADJ_MOD \
            | {"and", "or", "but"}:
        return None
    if any(t.endswith(";") for t in subj):
        return None
    vend = verb_group_end(raw, main)
    out = [(" ".join(subj), "subject_np"),
           (" ".join(raw[subj_end:vend]), "verb_phrase")]
    rest = raw[vend:]
    if rest:
        rws = [clean(w) for w in rest]
        if rws[0] == "that" \
                and clause_subject_verb(rest, 1, len(rest)) is not None:
            role = "that_clause"
        elif rws[0] in PREP and not (
                rws[0] == "to" and len(rws) > 1 and rws[1] in BASE):
            role = "prepositional_phrase"
        elif rws[0] == "to" and len(rws) > 1 and rws[1] in BASE:
            role = "adverbial"
        else:
            role = "complement"
        out.append((" ".join(rest), role))
    return out


def split_rest_coord_vp(text, role):
    if role not in ("complement", "prepositional_phrase"):
        return [(text, role)]
    raw = text.split()
    ws = [clean(w) for w in raw]
    for i, w in enumerate(ws):
        if w in ("and", "or") and i >= 1 and i + 2 < len(ws):
            v = ws[i + 1]
            adv = v in ADV or v.endswith("ly")
            if adv and i + 3 < len(ws):
                v = ws[i + 2]
                if v in VERBS and not v.endswith(("ing", "ed")) \
                        and v not in NOUN_HOM:
                    return [(" ".join(raw[:i]), role),
                            (" ".join(raw[i:]), "verb_phrase")]
                continue
            if v in VERBS and not v.endswith(("ing", "ed")) \
                    and v not in NOUN_HOM and v not in IRREG_PAST \
                    and (ws[i + 2] in DET | PRON | PREP
                         or ws[i + 2].endswith("ly")):
                return [(" ".join(raw[:i]), role),
                        (" ".join(raw[i:]), "verb_phrase")]
    return [(text, role)]


def split_trailing_pp(text, role):
    raw = text.split()
    ws = [clean(w) for w in raw]
    cands = []
    for i, w in enumerate(ws):
        if i >= 3 and w in ("in", "on", "at", "for", "with",
                            "through", "during", "from", "across",
                            "among", "between", "under", "over",
                            "into", "against", "within", "without"):
            if ws[i - 1] in ("and", "or"):
                continue
            if i + 1 < len(ws) and ws[i + 1] not in ("and", "or") \
                    and not has_finite(" ".join(raw[i:])):
                cands.append(i)
    if not cands:
        return [(text, role)]
    i = cands[-1]
    if len(raw) - i < 2:
        return [(text, role)]
    return [(" ".join(raw[:i]), role),
            (" ".join(raw[i:]), "prepositional_phrase")]


def expand_main(raw):
    parts = split_subject_vp(raw)
    if not parts:
        txt = " ".join(raw)
        return [(txt, "main_clause" if has_finite(txt) else "complement")]
    out = []
    for txt, role in parts:
        if role in ("complement", "prepositional_phrase"):
            out.extend(split_rest_coord_vp(txt, role))
        else:
            out.append((txt, role))
    return out


def chunk_sentence(sentence):
    text = sentence.strip()
    period = "." if text.endswith(".") else ""
    core = text[:-1] if period else text
    raw = core.split()
    segs = segment_sentence(raw)
    chunks = []
    for idx, (s, e, role, mov) in enumerate(segs):
        seg_raw = raw[s:e]
        txt = " ".join(seg_raw)
        if chunks and clean(seg_raw[0]) in ("and", "or") \
                and len(seg_raw) > 1 \
                and clean(seg_raw[1]) not in VERBS \
                and clean(seg_raw[1]) not in MODALS | AUX | PRON \
                and clause_subject_verb(seg_raw, 1, len(seg_raw)) is None:
            chunks[-1][0] = chunks[-1][0] + " " + txt
            continue
        if role is None:
            # subordinate clause segment after linker/parenthetical
            fr_seg = fronted_segment(seg_raw)
            if fr_seg and fr_seg[1] != "linker":
                end2, role2, mov2 = fr_seg
                chunks.append([" ".join(seg_raw[:end2]), role2, mov2])
                for t, r in expand_main(seg_raw[end2:]):
                    chunks.append([t, r, None])
                continue
            starter_seg, role_seg = starter_at(
                [clean(w) for w in seg_raw], 0)
            if starter_seg and has_finite(txt):
                chunks.append([txt, role_seg, None])
                continue
            if clean(seg_raw[0]) in ("and", "or", "but") and len(seg_raw) > 1:
                if clean(seg_raw[1]) in VERBS or clean(seg_raw[1]) in MODALS | AUX:
                    chunks.append([txt, "verb_phrase", None])
                elif chunks:
                    # coordinated NP/AdjP conjunct: rejoin previous chunk
                    chunks[-1][0] = chunks[-1][0] + " " + txt
                else:
                    chunks.append([txt, "complement", None])
                continue
            if clean(seg_raw[0]) in MODALS | AUX and chunks \
                    and chunks[-1][1] == "adverbial":
                vend = verb_group_end(seg_raw, 0)
                chunks.append([" ".join(seg_raw[:vend]),
                               "verb_phrase", None])
                if vend < len(seg_raw):
                    rest = " ".join(seg_raw[vend:])
                    chunks.extend([list(x) + [None] for x in
                                   split_rest_coord_vp(rest,
                                                       "complement")])
                continue
            if idx + 1 < len(segs) and segs[idx + 1][2] == "adverbial" \
                    and not has_finite(txt):
                chunks.append([txt, "subject_np", None])
                continue
            for t, r in expand_main(seg_raw):
                chunks.append([t, r, None])
        else:
            chunks.append([txt, role, mov])
    attempts = 0
    while len(chunks) < 3 and attempts < 5:
        attempts += 1
        progressed = False
        order = sorted(range(len(chunks)),
                       key=lambda i: -len(chunks[i][0].split()))
        for i in order:
            txt, role, mov = chunks[i]
            parts = None
            if role == "complement":
                parts = split_trailing_pp(txt, role)
                if len(parts) < 2:
                    parts = split_rest_coord_vp(txt, role)
            elif role in ("main_clause", "subordinate_clause",
                          "concession_clause", "condition_clause",
                          "that_clause", "relative_clause"):
                raw2 = txt.split()
                ws2 = [clean(w) for w in raw2]
                for j, w in enumerate(ws2):
                    if w in ("and", "or") and j >= 4 \
                            and j + 2 < len(ws2) \
                            and ws2[j + 1] in VERBS \
                            and not ws2[j + 1].endswith(("ing", "ed")) \
                            and ws2[j + 1] not in NOUN_HOM \
                            and not any(x in MODALS | AUX
                                        for x in ws2[j + 2:]):
                        parts = [(" ".join(raw2[:j]), role),
                                 (" ".join(raw2[j:]), "verb_phrase")]
                        break
                if not parts:
                    pp = split_trailing_pp(txt, "complement")
                    if len(pp) == 2:
                        parts = [(pp[0][0], role), pp[1]]
                if not parts and role == "main_clause":
                    sp = split_subject_vp(raw2)
                    if sp and len(sp) >= 2:
                        parts = sp
            elif role == "adverbial" and len(txt.split()) > 8:
                pp = split_trailing_pp(txt, "complement")
                if len(pp) == 2:
                    parts = [(pp[0][0], role), pp[1]]
            if parts and len(parts) >= 2:
                chunks[i:i + 1] = [[t, r, None] for t, r in parts]
                progressed = True
                break
        if not progressed:
            break
    # fallback: force a constituent-boundary split of the longest chunk
    while len(chunks) < 3:
        idx = max(range(len(chunks)),
                  key=lambda i: len(chunks[i][0].split()))
        txt, role, mov = chunks[idx]
        raw2 = txt.rstrip(".").split()
        ws2 = [clean(w) for w in raw2]
        best = None
        for j in range(2, len(raw2) - 1):
            w = ws2[j]
            score = None
            role2 = "complement"
            if raw2[j - 1].endswith(";"):
                score, role2 = 0, "main_clause"
            elif w in ("which", "who", "where", "when") \
                    and raw2[j - 1].endswith(","):
                score, role2 = 1, "relative_clause"
            elif w in ("because", "although", "while", "if", "since",
                       "whereas", "unless"):
                score, role2 = 1, SUB_ROLE.get(w, "subordinate_clause")
            elif w == "that" and clause_subject_verb(
                    raw2, j + 1, len(raw2)) is not None:
                score, role2 = 2, "that_clause"
            elif w in ("in", "on", "at", "for", "with", "through",
                       "during", "from", "across", "among",
                       "between", "under", "over", "into", "against",
                       "within", "without", "by") \
                    and ws2[j - 1] not in ("and", "or"):
                score, role2 = 3, "prepositional_phrase"
            elif w == "to" and ws2[j + 1] in BASE:
                score, role2 = 3, "adverbial"
            elif w in ("and", "or") and ws2[j + 1] in VERBS \
                    and ws2[j + 1] not in NOUN_HOM:
                score, role2 = 4, "verb_phrase"
            elif raw2[j - 1].endswith(",") and w.endswith("ing"):
                score, role2 = 4, "adverbial"
            if score is None:
                continue
            balance = abs(len(raw2) - 2 * j)
            cand = (score, balance, j, role2)
            if best is None or cand < best:
                best = cand
        if best is None:
            break
        _, _, j, role2 = best
        left = " ".join(raw2[:j])
        right = " ".join(raw2[j:])
        if txt.endswith("."):
            right += "."
        chunks[idx:idx + 1] = [[left, role, None], [right, role2, None]]
    while len(chunks) > 6:
        best = None
        for i in range(len(chunks) - 1):
            a, b = chunks[i], chunks[i + 1]
            if a[2] or b[2]:
                continue
            score = len(a[0].split()) + len(b[0].split())
            if b[1] in ("adverbial", "prepositional_phrase",
                        "relative_clause"):
                score -= 20
            if a[1] == "verb_phrase" and b[1] in (
                    "complement", "prepositional_phrase", "adverbial"):
                score -= 15
            if a[1] == "subject_np" and b[1] == "verb_phrase":
                score += 30
            if best is None or score < best[0]:
                best = (score, i)
        if best is None:
            break
        i = best[1]
        a, b = chunks[i], chunks[i + 1]
        if a[1] == "subject_np" and b[1] == "verb_phrase":
            if i + 2 < len(chunks) and chunks[i + 2][1] in (
                    "complement", "prepositional_phrase", "that_clause"):
                c = chunks[i + 2]
                chunks[i:i + 3] = [[a[0] + " " + b[0] + " " + c[0],
                                    "main_clause", None]]
                continue
            role = "main_clause"
        elif b[1] in ("adverbial", "prepositional_phrase",
                      "relative_clause"):
            role = a[1]
        elif a[1] == "verb_phrase":
            role = "verb_phrase"
        elif a[1] in ("main_clause", "subordinate_clause",
                      "concession_clause", "condition_clause",
                      "that_clause", "complement", "subject_np"):
            role = a[1]
        else:
            role = b[1]
        chunks[i:i + 2] = [[a[0] + " " + b[0], role, None]]
    if len(chunks) >= 3:
        last = chunks[-1]
        if not last[2] and last[1] in ("subordinate_clause",
                                       "concession_clause",
                                       "condition_clause"):
            low = last[0].lower()
            if low.startswith(("because ", "although ", "even though ",
                               "if ", "since ", "even if ")):
                preceding = " ".join(c[0] for c in chunks[:-1])
                if ";" not in preceding and not re.search(
                        r",\s+(but|and|yet|so)\s+", preceding) \
                        and not any(c[1] == "that_clause"
                                    for c in chunks[:-1]) \
                        and not re.search(
                            r"\b(especially|particularly|even|only|"
                            r"mainly|partly)$",
                            preceding.rstrip(" ,")):
                    last[2] = "final_sub"
    for idx_c, c in enumerate(chunks):
        if c[2] and idx_c not in (0, len(chunks) - 1):
            c[2] = None
    if period and chunks:
        chunks[-1][0] = chunks[-1][0].rstrip() + period
    return chunks


def make_assembly_sentence(sentence):
    chunks = chunk_sentence(sentence)
    if not (3 <= len(chunks) <= 6):
        return None, chunks
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    fixed = [ids[i] for i, c in enumerate(chunks) if not c[2]]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    movable = []
    for i, c in enumerate(chunks):
        if not c[2]:
            continue
        txt = c[0]
        if c[2] in ("linker", "fronted"):
            initial = txt
            body = txt.rstrip(",.")
            final = ", " + (body if body[:2] == "I "
                            else body[0].lower() + body[1:])
        else:
            final = txt.rstrip(".")
            initial = txt[0].upper() + txt[1:].rstrip(",.") + ","
        movable.append({"ids": [ids[i]],
                        "variants": {ids[i]: {"initial": initial,
                                              "final": final}}})
    equivalent, by = [], {}
    for i, c in enumerate(chunks):
        by.setdefault(c[0].lower().rstrip(".,"), []).append(ids[i])
    for g in by.values():
        if len(g) > 1:
            equivalent.append(g)
    return {"chunks": [{"id": ids[i], "role": c[1], "text": c[0]}
                       for i, c in enumerate(chunks)],
            "precedence": precedence, "movable": movable,
            "equivalent": equivalent}, chunks


def split_sentences(en):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z])", en.strip())

# ------------------------------------------------------------- detectors
CLAUSE_ROLES = {"main_clause", "subordinate_clause", "concession_clause",
                "condition_clause", "relative_clause", "that_clause"}


def assembly_defects(part, sentence):
    """Defect classes for one assembly part (one sentence)."""
    defects = set()
    chunks = part.get("chunks", [])
    if not (3 <= len(chunks) <= 6):
        defects.add("chunk_count")
    join = " ".join(c["text"] for c in chunks)
    if join != sentence:
        # period-only difference is normalised separately; anything
        # else (dropped sentence, double space, trailing space) counts
        if join.rstrip(".") != sentence.rstrip("."):
            defects.add("join_mismatch")
    for i, ch in enumerate(chunks):
        txt, role = ch["text"].strip(), ch["role"]
        ws = words_of(txt)
        if not ws:
            defects.add("empty_chunk")
            continue
        if role == "part":
            defects.add("part_role")
        if role in CLAUSE_ROLES and not has_finite(txt):
            defects.add("clause_no_finite_verb")
        if role == "main_clause" and re.match(
                r"(and|or|but)\s+\w+(s|ed)\b", txt, re.I) \
                and clause_subject_verb(txt.split(), 1,
                                        len(txt.split())) is None:
            defects.add("main_clause_is_vp_fragment")
        if role == "subject_np":
            if re.match(r"(and|or|but)\b", txt, re.I):
                defects.add("subject_coordinator_start")
            if re.search(r",\s+(it|they|he|she|we|this)\b", txt):
                defects.add("subject_contains_clause")
            if re.match(r"(once|although|because|if|when|while)\b",
                        txt, re.I):
                defects.add("subject_is_subordinate_clause")
            if ws[-1] in ADJ_MOD and len(ws) > 1:
                defects.add("subject_modifier_only")
        if role == "verb_phrase" and not any(
                w in VERBS for w in ws):
            defects.add("verb_phrase_no_verb")
        if role == "that_clause" and not re.match(r"that[ ,]", txt, re.I):
            defects.add("that_clause_no_that")
        if role == "relative_clause" and not re.match(
                r"(which|who|whom|whose|where|when|none|some|many|all)\b",
                txt, re.I):
            defects.add("relative_clause_no_marker")
        if ws[-1] in ("and", "or", "but", "the", "a", "an", "of",
                      "to", "for", "with", "in", "on", "as", "than",
                      "who", "which", "whose", "whom", "where",
                      "such") \
                and role != "verb_phrase":
            defects.add("chunk_ends_function_word")
        if re.match(r"(and|or)\s+", txt, re.I) and len(ws) > 1:
            nxt = ws[1]
            if nxt not in VERBS and not nxt.endswith("ing") \
                    and nxt not in PRON and nxt not in (
                        "who", "which", "where", "when", "how",
                        "why", "what", "whose", "whom"):
                # and + NP/AdjP conjunct severed from previous chunk,
                # unless it is a coordinate clause (subject+verb)
                if clause_subject_verb(txt.split(), 1,
                                        len(txt.split())) is None:
                    defects.add("coordinated_np_adj_severed")
            if nxt.endswith("ed") and role == "verb_phrase" \
                    and i > 0 and chunks[i - 1]["role"] in (
                        "verb_phrase", "complement"):
                defects.add("participle_list_severed")
        if txt.endswith(",") and i + 1 < len(chunks) \
                and re.match(r"(and|or)\b", chunks[i + 1]["text"],
                             re.I) \
                and role in ("complement", "part", "subject_np",
                             "verb_phrase"):
            # comma-list severed, unless next is coordinate clause/VP
            nxt_txt = chunks[i + 1]["text"]
            if clause_subject_verb(nxt_txt.split(), 1,
                                    len(nxt_txt.split())) is None \
                    and not re.match(r"(and|or)\s+\w+\s+"
                                     r"(the|a|an|their|its|his|her|"
                                     r"our|your|my)\b", nxt_txt, re.I):
                defects.add("comma_list_severed")
        if role == "prepositional_phrase" and has_finite(txt) \
                and not re.search(r"\b(that|which|who|when|where|how|"
                                  r"whether)\b", txt) \
                and not txt.lower().startswith("to ") \
                and any(words_of(txt)[c] not in NOUN_HOM
                        for c in finite_candidates(txt.split())):
            # PP chunk containing a finite clause (cross-clause glue);
            # infinitive/gerund inside PP is fine (not finite here)
            defects.add("pp_contains_finite_clause")
        if role in ("complement", "adverbial") and re.search(
                r",\s+(it|they|he|she|we|this|these|those)\s+"
                r"(can|could|may|might|must|should|would|will|is|are|"
                r"was|were|has|have)\b", txt):
            defects.add("cross_clause_glue")
    for group in part.get("movable", []):
        for cid in group.get("ids", []):
            ch = next((c for c in chunks if c["id"] == cid), None)
            if not ch:
                defects.add("movable_unknown_id")
                continue
            if re.match(r"(but|and|or|yet|so|when|whenever)\b",
                        ch["text"], re.I):
                defects.add("movable_coordinate_or_when")
            if chunks and chunks[-1]["id"] == cid \
                    and re.match(r"while\b", ch["text"], re.I):
                defects.add("movable_final_while")
            pos = [c["id"] for c in chunks].index(cid)
            if pos not in (0, len(chunks) - 1):
                defects.add("movable_not_at_end")
    return defects


def formula_align(formula, en):
    """Align formula anchors verbatim in order; return (ok, spans).
    spans: list of [label, span_text, prev_anchor]."""
    parts = re.split(r"(\[[^\]]+\])", formula)
    pos, spans, anchors = 0, [], []
    for part in parts:
        if part.startswith("["):
            spans.append([part, None, anchors[-1] if anchors else ""])
            continue
        if not part.strip():
            continue
        # Anchors are token sequences: match at word boundaries so
        # "at"/"in"/"a" inside a masked content word (attendance,
        # interest, away) is not mistaken for the anchor, which
        # would report a false empty slot span for token-aligned
        # [nội dung] formulas.
        anchor = part.strip()
        lb = r"(?<![A-Za-z’'])" if anchor[:1].isalnum() else ""
        la = r"(?![A-Za-z’'])" if anchor[-1:].isalnum() else ""
        m = re.search(lb + re.escape(anchor) + la, en[pos:], re.I)
        idx = pos + m.start() if m else -1
        if idx < 0:
            return False, spans
        if spans and spans[-1][1] is None:
            spans[-1][1] = en[pos:idx].strip()
        elif en[pos:idx].strip():
            return False, spans
        pos = idx + len(part.strip())
        anchors.append(part.strip())
    if spans and spans[-1][1] is None:
        spans[-1][1] = en[pos:].strip().rstrip(".")
    elif en[pos:].strip() not in ("", "."):
        return False, spans
    return True, spans


def formula_defects(formula, en):
    defects = set()
    if formula.strip() == en.strip():
        defects.add("verbatim_formula")
    if "[" not in formula:
        defects.add("no_slots")
    ok, spans = formula_align(formula, en)
    if not ok:
        defects.add("anchor_misalign")
        return defects
    for label, span, prev in spans:
        ws = words_of(span or "")
        prevw = words_of(prev)
        if not ws:
            defects.add("empty_slot_span")
            continue
        lab = label.lower()
        if ("chủ ngữ" in lab or "chủ thể" in lab):
            if prevw and prevw[-1] in PREP:
                defects.add("subject_label_after_prep")
            if len(ws) > 1 and ws[-1] in ADJ_MOD:
                defects.add("subject_label_modifier_only")
            if ws[0] in ("and", "or", "but"):
                defects.add("subject_label_coordinator_start")
        if "mệnh đề" in lab and "rút gọn" not in lab:
            if not has_finite(span or ""):
                defects.add("clause_label_no_finite_verb")
        if ws[-1] in ("and", "or", "the", "a", "an", "of", "to",
                      "for", "with"):
            defects.add("slot_span_ends_function_word")
    return defects


def formula_from_assembly(parts):
    """Regenerate formula from assembly parts (list per sentence).
    Whole-constituent slots, true labels, function words retained
    (prepositions/starters stay as anchors between slots)."""
    sentences = []
    for part in parts:
        pieces = []
        for ch in part["chunks"]:
            txt, role = ch["text"].rstrip("."), ch["role"]
            low = txt.lower()
            punct = ""
            if txt.endswith((",", ";", ":")):
                punct = txt[-1]
            if role == "linker":
                pieces.append(txt)
            elif role == "subject_np":
                pieces.append("[chủ ngữ]" + punct)
            elif role == "verb_phrase":
                pieces.append(txt)
            elif role == "main_clause":
                m = re.match(r"(and|but|or|yet|so)\s+", low)
                if m:
                    pieces.append(m.group(1) + " [mệnh đề chính]" + punct)
                else:
                    pieces.append("[mệnh đề chính]" + punct)
            elif role in ("subordinate_clause", "concession_clause",
                          "condition_clause"):
                starter = None
                for cand in ("even though", "as soon as", "so that",
                             "provided that", "as long as", "even if",
                             "although", "because", "whereas", "while",
                             "since", "unless", "when", "where", "once",
                             "if", "as"):
                    if low.startswith(cand + " "):
                        starter = cand
                        break
                if starter:
                    cap = starter[0].upper() + starter[1:] \
                        if txt[0].isupper() else starter
                    label = {"because": "[mệnh đề lý do]",
                             "although": "[mệnh đề nhượng bộ]",
                             "even though": "[mệnh đề nhượng bộ]",
                             "while": "[mệnh đề đối chiếu]",
                             "whereas": "[mệnh đề đối chiếu]",
                             "if": "[mệnh đề điều kiện]",
                             "even if": "[mệnh đề điều kiện]",
                             "unless": "[mệnh đề điều kiện]",
                             "once": "[mệnh đề điều kiện]",
                             "when": "[mệnh đề thời gian]",
                             "since": "[mệnh đề lý do]"}.get(
                                 starter, "[mệnh đề]")
                    pieces.append(cap + " " + label + punct)
                else:
                    pieces.append("[mệnh đề]" + punct)
            elif role == "relative_clause":
                m = re.match(r"(which|who|whom|whose|where|when)\b", low)
                if m:
                    pieces.append(m.group(1) + " [mệnh đề quan hệ]" + punct)
                else:
                    pieces.append("[mệnh đề quan hệ]" + punct)
            elif role == "that_clause":
                pieces.append("that [mệnh đề]" + punct)
            elif role == "prepositional_phrase":
                first = txt.split()[0].rstrip(",;:") if txt.split() else ""
                pieces.append(first + " [nội dung]" + punct)
            elif role == "adverbial":
                m = re.match(r"(by|without|before|after|instead of|"
                             r"rather than|such as|including|"
                             r"especially|particularly|while|when|to)\b",
                             low)
                if m:
                    cap = m.group(1)[0].upper() + m.group(1)[1:] \
                        if txt[0].isupper() else m.group(1)
                    rest_words = low.split()[len(m.group(1).split()):]
                    if rest_words and rest_words[0].endswith("ing"):
                        label = "[cụm V-ing]"
                    elif m.group(1) == "to":
                        label = "[cụm động từ nguyên mẫu]"
                    else:
                        label = "[nội dung]"
                    pieces.append(cap + " " + label + punct)
                else:
                    first = txt.split()[0].rstrip(",;:") if txt.split() else ""
                    pieces.append(first + " [nội dung]" + punct)
            else:  # complement and any residual role
                pieces.append("[nội dung]" + punct)
        sentences.append(" ".join(pieces).rstrip(",") + ".")
    return " ".join(sentences)

# ------------------------------------------------------------- Tab1 edits
# (year, id, paraphrase_index) -> (en, vi, note or None)
TAB1_EDITS = {
    (2025, "de49", 1): (
        "Views differ on whether schools should select students by "
        "academic ability or educate students of different abilities "
        "together.",
        "Quan điểm khác nhau về việc trường học nên tuyển chọn học "
        "sinh theo năng lực học tập hay dạy học sinh có năng lực khác "
        "nhau cùng nhau.",
        "Giữ cả should select ở vế A và phương án học cùng nhau ở vế B."),
    (2025, "de54", 1): (
        "Views differ on whether growing international business and "
        "cultural contact brings many benefits or risks a loss of "
        "national identity.",
        "Quan điểm khác nhau về việc giao lưu kinh doanh và văn hoá "
        "quốc tế ngày càng tăng mang lại nhiều lợi ích hay gây nguy cơ "
        "mất bản sắc dân tộc.",
        None),
    (2025, "de55", 1): (
        "Views differ on whether the world would benefit from a single "
        "global legal system or each country should have its own laws.",
        "Quan điểm khác nhau về việc thế giới sẽ có lợi hơn với một hệ "
        "thống pháp lý toàn cầu duy nhất hay mỗi quốc gia nên có luật "
        "riêng.",
        None),
    (2025, "de114", 1): (
        "For many students, studying at university or college is more "
        "demanding than studying at school.",
        "Với nhiều sinh viên, học ở đại học hay cao đẳng đòi hỏi nhiều "
        "hơn học ở trường phổ thông.",
        None),
    (2026, "de146", 0): (
        "People have different views about whether governments should "
        "spend money searching for life on other planets or whether "
        "this is a waste while Earth has many problems.",
        "Mọi người khác quan điểm về việc chính phủ nên chi tiền tìm "
        "sự sống trên hành tinh khác hay việc này là lãng phí khi Trái "
        "Đất còn nhiều vấn đề.",
        "Giữ spend money, life on other planets, waste và many "
        "problems của cả hai phía."),
    (2026, "de155", 0): (
        "Whether governments should spend money on large pieces of "
        "public art such as sculptures is debated.",
        "Việc chính phủ có nên chi tiền cho các tác phẩm nghệ thuật "
        "công cộng lớn, như tượng điêu khắc, hay không vẫn gây tranh "
        "luận.",
        None),
}

# ------------------------------------------------------------- Tab2 edits
# Example replacements: (year, id, term) -> (example_en, example_vi|None)
# Every replacement contains the exact term form (word boundary).
TAB2_EXAMPLES = {
 (2025,"de1","embed within existing subjects"):("Schools can embed within existing subjects, rather than teach separately, major international events.","Nhà trường có thể lồng ghép các sự kiện quốc tế quan trọng vào các môn hiện có thay vì dạy riêng."),
 (2025,"de33","honour a commitment"):("Employees should honour a commitment they have made.","Nhân viên nên giữ cam kết mình đã đưa ra."),
 (2025,"de34","offender"):("A dangerous offender poses a serious risk.",None),
 (2025,"de37","punished in the same way as adults"):("Young offenders should not be punished in the same way as adults.",None),
 (2025,"de43","carbon footprint"):("Vertical development can lower a city's carbon footprint.","Phát triển theo chiều cao có thể giảm dấu chân carbon của một thành phố."),
 (2025,"de45","government responsibility"):("Transporting children is a government responsibility.",None),
 (2025,"de45","manageable journey"):("A manageable journey can remain a family responsibility.",None),
 (2025,"de46","safeguard"):("An effective safeguard limits how surveillance data are used.",None),
 (2025,"de47","host"):("A city can host an international sporting event and benefit from it.","Một thành phố có thể đăng cai một sự kiện thể thao quốc tế và hưởng lợi từ sự kiện đó."),
 (2025,"de47","venue"):("Reusing an existing venue reduces building costs.",None),
 (2025,"de48","subsidise"):("Governments can subsidise fresh produce to improve diets.","Chính phủ có thể trợ cấp nông sản tươi để cải thiện chế độ ăn."),
 (2025,"de48","take ownership of"):("Patients should take ownership of manageable habits.","Bệnh nhân nên chủ động với những thói quen vừa sức của mình."),
 (2025,"de48","barrier"):("A barrier to healthy choices should be reduced.","Một rào cản đối với lựa chọn lành mạnh cần được giảm bớt."),
 (2025,"de49","hold back"):("A rigid pace can hold back able pupils.","Nhịp học cứng nhắc có thể kìm hãm học sinh giỏi."),
 (2025,"de49","peer"):("Each pupil can cooperate with a peer of different strengths.","Mỗi học sinh có thể hợp tác với một bạn có thế mạnh khác."),
 (2025,"de50","printed book"):("A printed book remains valuable for sustained reading.",None),
 (2025,"de50","physical book"):("A physical book needs no powered device.",None),
 (2025,"de50","distribution cost"):("Electronic distribution lowers the distribution cost.",None),
 (2025,"de50","distraction"):("A printed page keeps digital distraction out of reach.",None),
 (2025,"de51","advertisement"):("A single advertisement can reach people in everyday life.","Một quảng cáo có thể tiếp cận mọi người trong đời sống hằng ngày."),
 (2025,"de51","publisher"):("A publisher may keep articles freely available.",None),
 (2025,"de51","consumer"):("Advertising can pressure a consumer into unnecessary purchases.",None),
 (2025,"de52","mobile device"):("A mobile device enables instant global communication.",None),
 (2025,"de52","disadvantage"):("Its disadvantage may outweigh its advantage.","Bất lợi của nó có thể vượt lợi ích của nó."),
 (2025,"de52","notification"):("A frequent notification undermines sustained concentration.",None),
 (2025,"de52","scroll"):("People can scroll through feeds for hours.","Mọi người có thể lướt bảng tin hàng giờ."),
 (2025,"de53","livelihood"):("A poor community may depend on a river for its livelihood.","Một cộng đồng nghèo có thể phụ thuộc vào một dòng sông cho sinh kế của mình."),
 (2025,"de54","enrich"):("Contact can enrich a society and create opportunities.","Tiếp xúc có thể làm phong phú một xã hội và tạo cơ hội."),
 (2025,"de55","harmonise"):("Governments could harmonise trade laws to reduce disputes.","Chính phủ có thể hài hoà hoá luật thương mại để giảm tranh chấp."),
 (2025,"de55","jurisdiction"):("A company may operate across more than one jurisdiction.","Một công ty có thể hoạt động ở nhiều hơn một khu vực pháp lý."),
 (2025,"de55","human rights"):("Consistent standards protect human rights and minorities.","Tiêu chuẩn nhất quán bảo vệ nhân quyền và các nhóm thiểu số."),
 (2025,"de55","multinational company"):("A multinational company faces a complex legal environment.",None),
 (2025,"de55","legal tradition"):("A national legal tradition deserves consideration.",None),
 (2025,"de56","measurable benefit"):("Scientific research produces a measurable benefit.",None),
 (2025,"de56","allocate"):("Governments should allocate money to one field only after weighing other needs.","Chính phủ chỉ nên phân bổ tiền cho một lĩnh vực sau khi cân nhắc các nhu cầu khác."),
 (2025,"de56","discipline"):("Another discipline can also produce useful knowledge.","Một ngành khác cũng có thể tạo tri thức hữu ích."),
 (2025,"de57","environmental problem"):("An environmental problem can cross national borders.",None),
 (2025,"de57","national government"):("A national government can pass laws and allocate budgets.",None),
 (2025,"de57","emissions target"):("Countries can jointly establish an emissions target.","Các nước có thể cùng đặt một mục tiêu phát thải."),
 (2025,"de58","news outlet"):("A news outlet selects stories for public importance.",None),
 (2025,"de58","hold accountable"):("Reporting can hold accountable a government that misleads the public.","Đưa tin có thể buộc một chính phủ gây hiểu lầm cho công chúng phải chịu trách nhiệm giải trình."),
 (2025,"de59","written document"):("A written document can preserve detailed evidence.",None),
 (2025,"de59","video recording"):("A video recording shows routines directly.",None),
 (2025,"de59","historical record"):("A historical record requires checks of origin and context.",None),
 (2025,"de59","primary source"):("A letter or diary can be a primary source.","Một lá thư hoặc nhật ký có thể là nguồn sơ cấp."),
 (2025,"de59","ration queue"):("A ration queue shows wartime shortages.",None),
 (2025,"de59","perspective"):("A document can preserve a different perspective.","Tài liệu có thể lưu giữ một góc nhìn khác."),
 (2025,"de62","curriculum"):("Schools would need room in a crowded curriculum.",None),
 (2025,"de62","established language"):("An established language already serves many needs.",None),
 (2025,"de62","misunderstanding"):("A cultural misunderstanding could still occur.",None),
 (2025,"de64","recipient"):("A contributor can contact a recipient directly.",None),
 (2025,"de67","ecosystem"):("Species are interconnected within an ecosystem.","Các loài liên kết với nhau trong một hệ sinh thái."),
 (2025,"de67","food chain"):("An insignificant species can contribute to a food chain.",None),
 (2025,"de69","neglect"):("Parents should not neglect these duties.","Cha mẹ không nên bỏ mặc những nghĩa vụ này."),
 (2025,"de69","penalty"):("Parents should face a penalty in defined cases.",None),
 (2025,"de69","seek help"):("Families should seek help early.","Gia đình nên tìm trợ giúp sớm."),
 (2025,"de70","waiting list"):("A promise can create a long waiting list.",None),
 (2025,"de72","role model"):("A famous role model may set a poor example.",None),
 (2025,"de73","fundamental trait"):("Imitation is a fundamental trait of human beings.",None),
 (2025,"de73","algorithm"):("An algorithm rewards growing trends with exposure.",None),
 (2025,"de83","impulse purchase"):("A clear budget makes an impulse purchase less likely.","Ngân sách rõ ràng khiến việc mua hàng bốc đồng ít xảy ra hơn."),
 (2025,"de86","taxpayer"):("A taxpayer funds places for students who could pay.",None),
 (2025,"de89","journey time"):("A bypass can cut journey time for freight.",None),
 (2025,"de90","waiting time"):("A shorter waiting time attracts patients who can pay.",None),
 (2025,"de100","outpace"):("Growth can outpace housing supply.","Tăng trưởng có thể vượt tốc độ nguồn cung nhà ở."),
 (2025,"de106","pension system"):("Contributions keep a pension system sustainable.",None),
 (2025,"de107","rental"):("Competition for a limited rental is fierce.","Cạnh tranh giành một căn nhà cho thuê hạn chế rất gay gắt."),
 (2026,"de21","shortage"):("Imports can offset a temporary local shortage.",None),
 (2026,"de24","financial risk"):("A financial risk is often greater for a poorer host.","Rủi ro tài chính thường lớn hơn với một nước chủ nhà nghèo hơn."),
 (2026,"de27","burden"):("The state should not burden companies with its duties.","Nhà nước không nên bắt doanh nghiệp gánh nhiệm vụ của mình."),
 (2026,"de29","announce Earth’s presence"):("It may be risky to announce Earth’s presence.","Thông báo sự hiện diện của Trái Đất có thể rủi ro."),
 (2026,"de34","grid"):("Investment in a grid is required.","Cần đầu tư vào một lưới điện."),
 (2026,"de40","accumulate savings"):("Not everyone can accumulate savings.","Không phải ai cũng tích lũy được tiền tiết kiệm."),
 (2026,"de41","supply chain"):("A modern supply chain connects consumers with distant producers.",None),
 (2026,"de42","archive"):("Researchers once travelled to a distant archive.",None),
 (2026,"de42","settle"):("Families may settle where work is available.","Gia đình có thể định cư ở nơi có việc làm."),
 (2026,"de42","generation"):("The search can connect one generation with another.","Việc tìm kiếm có thể kết nối thế hệ này với thế hệ khác."),
 (2026,"de43","literacy programme"):("Governments can fund a free literacy programme.",None),
 (2026,"de43","fall behind"):("Learners should not fall behind the class.","Người học không nên tụt lại so với lớp."),
 (2026,"de44","advertisement"):("An advertisement can shape brand awareness.",None),
 (2026,"de44","purchasing decision"):("Price affects a purchasing decision.",None),
 (2026,"de44","planned purchase"):("A planned purchase depends on a clear need.",None),
 (2026,"de44","association"):("Advertising creates an association with reliability.",None),
 (2026,"de45","public library"):("A free public library remains necessary in each town.","Một thư viện công cộng miễn phí vẫn cần thiết ở mỗi thị trấn."),
 (2026,"de45","e-book"):("Users can search an e-book from home.",None),
 (2026,"de45","academic database"):("An academic database is available online.",None),
 (2026,"de46","unfulfilling job"):("An unfulfilling job can cause sustained frustration.",None),
 (2026,"de47","active learning"):("Teachers can use active learning in shorter phases.","Giáo viên có thể dùng học chủ động trong các giai đoạn ngắn hơn."),
 (2026,"de47","sleep routine"):("Parents can protect a child's sleep routine.","Phụ huynh có thể bảo vệ thói quen ngủ của trẻ."),
 (2026,"de48","follow advice"):("Many patients do not follow advice from doctors.","Nhiều bệnh nhân không làm theo lời khuyên của bác sĩ."),
 (2026,"de48","physiotherapist"):("Doctors can refer patients to a physiotherapist.",None),
 (2026,"de48","supervised session"):("A supervised session can build confidence.",None),
 (2026,"de49","rescuer"):("An accident can endanger a rescuer.",None),
 (2026,"de50","severe accident"):("A severe accident imposes costs beyond the participant.",None),
 (2026,"de50","rescue operation"):("A rescue operation may require substantial public resources.",None),
 (2026,"de50","informed adult"):("An informed adult can judge sporting risks.",None),
 (2026,"de50","safeguard"):("A safeguard must be enforced by organisers.","Một biện pháp bảo đảm an toàn phải được đơn vị tổ chức thực thi."),
 (2026,"de50","managed risk"):("Adults may take a managed risk.","Người trưởng thành có thể chấp nhận một rủi ro đã được quản lý."),
 (2026,"de51","qualification"):("Students need time to complete a qualification.",None),
 (2026,"de51","vocational programme"):("A vocational programme can combine work and study.",None),
 (2026,"de52","drawback"):("Later parenthood has a drawback that should not be ignored.","Làm cha mẹ muộn có một bất lợi không nên bỏ qua."),
 (2026,"de53","duplicate work"):("Projects should not duplicate work that already exists.","Dự án không nên trùng lặp công việc đã có."),
 (2026,"de53","negative result"):("A well-supported negative result can contribute to knowledge.",None),
 (2026,"de54","community garden"):("A community garden can offer shared produce.",None),
 (2026,"de54","public park"):("A public park provides flexible recreational space.",None),
 (2026,"de54","convert into"):("Owners can convert into flats a disused office.","Chủ sở hữu có thể chuyển một văn phòng bỏ không thành căn hộ."),
 (2026,"de55","setback"):("An ambitious person learns from a setback.","Người có tham vọng học từ một trở ngại."),
 (2026,"de55","demanding goal"):("A demanding goal gives effort direction.",None),
 (2026,"de56","laboratory"):("Practical lessons require a laboratory.",None),
 (2026,"de56","skills shortage"):("A skills shortage may justify extra science funding.",None),
 (2026,"de57","role model"):("A star may not set a good example as a role model.","Một ngôi sao có thể không làm gương tốt với vai trò hình mẫu."),
 (2026,"de57","media figure"):("A media figure can inspire ambition.",None),
 (2026,"de58","printed book"):("A printed book remains important for sustained reading.",None),
 (2026,"de58","store electronically"):("It is easy to store electronically a large collection of writing.","Dễ dàng lưu điện tử một bộ sưu tập văn bản lớn."),
 (2026,"de58","electronic book"):("An electronic book offers portability and search.",None),
 (2026,"de58","screen notification"):("Print avoids a screen notification.",None),
 (2026,"de59","robot"):("A robot can perform dangerous and repetitive tasks.",None),
 (2026,"de59","repetitive task"):("A robot suits a repetitive task.",None),
 (2026,"de59","precise task"):("A robot can perform a highly precise task.",None),
 (2026,"de59","autonomous system"):("An autonomous system can reproduce design errors.",None),
 (2026,"de59","productivity gain"):("A productivity gain should not transfer risk to society.",None),
 (2026,"de60","ecosystem"):("An ecosystem may not adapt fast enough.",None),
 (2026,"de60","breeding site"):("A road may separate a breeding site from feeding areas.","Một con đường có thể tách một nơi sinh sản khỏi khu kiếm ăn."),
 (2026,"de61","gain independence"):("Advice may need revision as children gain independence.","Lời khuyên có thể cần điều chỉnh khi trẻ tự lập hơn."),
 (2026,"de63","deter offences"):("Credible penalties can deter offences.","Mức phạt đáng tin cậy có thể răn đe hành vi phạm tội."),
 (2026,"de65","shared commitment"):("A shared commitment can limit delay.","Một cam kết chung có thể hạn chế trì hoãn."),
 (2026,"de67","digitised archive"):("A digitised archive can be searched from home.","Một kho lưu trữ đã số hóa có thể được tìm kiếm tại nhà."),
 (2026,"de67","verify a fact"):("Readers can verify a fact online.","Người đọc có thể xác minh một thông tin trực tuyến."),
 (2026,"de69","pay gap"):("An excessive pay gap can damage trust.",None),
 (2026,"de71","repay debt"):("Some people cannot repay debt without help.","Một số người không thể trả nợ nếu không có trợ giúp."),
 (2026,"de75","diagnose errors"):("Learners often cannot diagnose errors in their own work.","Người học thường không chẩn đoán được lỗi trong bài của mình."),
 (2026,"de86","owe wages"):("An employer should not owe wages to its staff.","Người sử dụng lao động không nên nợ lương nhân viên."),
 (2026,"de101","public subsidy"):("A public subsidy supports the timetable.",None),
 (2026,"de101","priority lane"):("A priority lane shortens journeys.",None),
 (2026,"de102","constructive response"):("Children learn a constructive response to defeat.","Trẻ học một phản ứng mang tính xây dựng trước thất bại."),
 (2026,"de102","setback"):("A player responds to a setback.",None),
 (2026,"de102","take part in"):("They take part in sports competitions at school.","Họ tham gia các cuộc thi thể thao ở trường."),
 (2026,"de106","voluntary transfer"):("A documented voluntary transfer differs from a forced one.","Một chuyển giao tự nguyện có hồ sơ khác với chuyển giao cưỡng bức."),
 (2026,"de106","ownership history"):("An ownership history can differ from the official record.","Lịch sử sở hữu có thể khác với hồ sơ chính thức."),
 (2026,"de108","take into custody"):("Police may take into custody a person who poses a danger.","Cảnh sát có thể đưa vào giam giữ một người gây nguy hiểm."),
 (2026,"de108","marketable skill"):("Schools should teach a marketable skill alongside academic subjects.","Trường học nên dạy một kỹ năng được nhà tuyển dụng cần đến bên cạnh các môn học thuật."),
 (2026,"de109","negative results"):("Negative results may remain unavailable.",None),
 (2026,"de113","labour pool"):("Firms depend on an urban labour pool.",None),
 (2026,"de113","viable employment"):("Selected moves can create viable employment in a region.","Di dời chọn lọc có thể tạo việc làm khả thi trong một vùng."),
 (2026,"de119","overwhelm systems"):("Growth can overwhelm systems for housing and transport.","Tăng trưởng có thể làm quá tải hệ thống nhà ở và giao thông."),
 (2026,"de120","graduate"):("A graduate receives substantial private benefits.",None),
 (2026,"de120","taxpayer"):("The cost should not fall entirely on a taxpayer.","Chi phí không nên dồn toàn bộ lên một người nộp thuế."),
}

# Field-level sampled minors: (year, id, term) -> {field: value}
TAB2_MINORS = {
 (2025,"de111","caring duties"):{"example_vi":"Trách nhiệm chăm sóc khó sắp xếp cùng giờ làm việc dài."},
 (2025,"de110","urban populations"):{"vi":"dân cư các đô thị"},
 (2025,"de110","environmental footprints"):{"vi":"các dấu chân môi trường"},
 (2025,"de110","shared courtyards"):{"vi":"các sân chung"},
 (2026,"de110","social media algorithms"):{"vi":"các thuật toán mạng xã hội"},
 (2026,"de110","original sources"):{"vi":"các nguồn gốc ban đầu"},
 (2026,"de110","corrections"):{"vi":"các bản đính chính"},
 (2026,"de110","timely updates"):{"vi":"các cập nhật kịp thời"},
 (2026,"de68","recyclable materials"):{"example_vi":"Vật liệu có thể tái chế vẫn bị bỏ vào thùng rác thường."},
 (2026,"de63","approach speed"):{
   "vi":"tốc độ khi tiến đến một điểm (ví dụ giao lộ)",
   "example_vi":"Tốc độ khi tiến đến giao lộ thấp hơn cho người lái thêm thời gian phản ứng."},
 (2025,"de8","classroom concentration"):{
   "vi":"sự tập trung trong lớp học",
   "example_vi":"Vận động có thể hỗ trợ sự tập trung trong lớp học."},
 (2025,"de103","financial cost"):{
   "example_en":"Travel involves a financial cost.",
   "example_vi":"Du lịch kéo theo một khoản chi phí tài chính."},
 (2026,"de65","international community"):{
   "near_synonym_conditions":"Dạng sai — cần tránh, không phải từ đồng nghĩa: không dùng world community thay international community; cụm chuẩn trong văn chính sách là international community (cộng đồng quốc tế)."},
 (2026,"de59","displace workers"):{
   "example_en":"Rapid adoption of robots can displace workers.",
   "example_vi":"Việc áp dụng robot nhanh chóng có thể làm người lao động mất vị trí việc làm."},
 (2026,"de155","commissioning a large sculpture"):{
   "vi":"đặt làm một tác phẩm điêu khắc lớn"},
 (2026,"de105","strain a budget"):{
   "example_en":"Repeated purchases can strain a budget that is already tight.",
   "example_vi":"Mua sắm lặp lại có thể gây áp lực lên một ngân sách vốn đã eo hẹp."},
 (2026,"de26","public services"):{
   "near_synonym_conditions":"State services nhấn nhà nước trực tiếp cung cấp; public services rộng hơn, gồm cả dịch vụ do nhà thầu cung cấp theo hợp đồng công."},
 (2026,"de119","inhabitants"):{
   "near_synonym_conditions":"Inhabitants nhấn tổng dân số của một nơi; residents là người cư sống tại nơi đó và không tự hàm ý cư trú hợp pháp."},
 (2026,"de106","ceremonial object"):{
   "example_en":"A ceremonial object may not be suitable for exhibition.",
   "example_vi":"Hiện vật nghi lễ có thể không phù hợp để trưng bày."},
 (2026,"de3","abstract nutrition advice"):{
   "example_vi":"Doanh nghiệp có thể bảo đảm giờ nghỉ ăn và hạn chế làm thêm quá mức, trong khi trường học và chiến dịch y tế công cộng có thể dạy cách lên kế hoạch bữa ăn thực tế thay vì đưa ra lời khuyên dinh dưỡng trừu tượng."},
 (2026,"de50","defensible level"):{
   "example_en":"Bans suit risks that cannot be reduced to a defensible level."},
 (2026,"de29","intelligent life"):{
   "vi":"sự sống có trí tuệ",
   "example_vi":"Thông điệp tới sự sống có trí tuệ có thể rủi ro."},
 (2026,"de148","call-out fee"):{
   "vi":"phí gọi thợ đến tận nơi (chưa gồm chi phí sửa chữa)",
   "example_vi":"Quảng cáo nêu phí gọi thợ đến tận nơi."},
}

# 'Khong dung' records: label wrong-form / not-direct-substitute clearly.
TAB2_KHONG_DUNG = {
 (2025,"de2","building confidence"):"Dạng sai — cần tránh, không phải từ đồng nghĩa: không dùng practising confidence; confidence được building/gaining, không luyện như kỹ thuật.",
 (2025,"de47","underused"):"Không thay thế trực tiếp: unused = không dùng chút nào; underused = dùng dưới công suất.",
 (2025,"de78","non-verbal"):"Không thay thế trực tiếp: unspoken là điều không nói ra; non-verbal là kênh không dùng lời.",
 (2025,"de112","comprehensive education system"):"Không thay thế trực tiếp: broad nhấn phạm vi; comprehensive nhấn đầy đủ mọi mặt. VI không dùng 'rộng rãi' (rộng không gian).",
 (2026,"de15","freight demand"):"Không thay thế trực tiếp: freight không thuộc car use; không dùng làm bằng chứng so sánh ô tô.",
 (2026,"de17","spread of production"):"Dạng sai — cần tránh, không phải từ đồng nghĩa: không dùng production spread; cụm đúng là the spread of production (sự lan rộng của sản xuất).",
 (2026,"de63","traffic-calming measures"):"Không thay thế trực tiếp: speed-reducing chỉ giảm tốc; traffic-calming gồm thiết kế làm chậm dòng xe. Dạng sai — cần tránh: speed-calming.",
 (2026,"de64","physical activity"):"Không thay thế trực tiếp: exercise hẹp hơn (tập luyện có chủ đích); physical activity gồm đi bộ, chơi, lao động. Dạng sai — cần tránh: bodily exercise.",
 (2026,"de66","limited practical value"):"Không thay thế trực tiếp: little practical use mạnh hơn (gần như không dùng được).",
 (2026,"de82","long commute"):"Không thay thế trực tiếp: commute chỉ chuyến đi làm/đi học thường xuyên, không dùng cho chuyến du lịch dài.",
 (2026,"de96","irreversible loss"):"Không thay thế trực tiếp: permanent loss nhấn mất vĩnh viễn; irreversible loss nhấn không thể khôi phục lại trạng thái trước, như tuyệt chủng. Dạng sai — cần tránh: dùng irreversible cho mất mát chỉ khó đảo ngược.",
 (2026,"de103","demonstrate compliance"):"Không thay thế trực tiếp: compliance là tuân thủ quy định; obedience là vâng lời người/cơ quan, không dùng cho tiêu chuẩn.",
 (2026,"de124","cycling"):"Dạng sai — cần tránh: không dùng cycling use; cụm gần nghĩa đúng là bicycle use.",
 (2026,"de124","destination"):"Không thay thế trực tiếp: endpoint là thuật ngữ kỹ thuật, không dùng cho điểm đến đi lại.",
 (2026,"de138","global current affairs"):"Không thay thế trực tiếp: không dùng international news làm tên môn học nếu đề nói subject.",
}

# ------------------------------------------------------------- guided
GUIDED_ALIGN = {
    # Empty after integrator sync: guided slots take the token-aligned
    # structure / full-VI idea from handwriting.json via
    # round23_sync.py.  The former curated guided structures
    # ("[chủ ngữ] increasingly type because ...", "[Nơi] that
    # replaces ...") and the fuller positive-conclusion idea (which
    # added a reservation absent from the EN/VI) are superseded.
}


def word_boundary_contains(term, text):
    return re.search(r"(?<![A-Za-z’'])"+re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None


def normalize_kept_assembly(part, sentence):
    """Exact-join normalization for kept (non-rechunked) parts: collapse
    double spaces, ensure final period, no duplicate period."""
    for ch in part["chunks"]:
        ch["text"] = re.sub(r"\s+", " ", ch["text"]).strip()
    if part["chunks"]:
        last = part["chunks"][-1]
        last["text"] = last["text"].rstrip()
        if sentence.endswith("."):
            if last["text"].endswith(".."):
                last["text"] = last["text"][:-1]
            elif not last["text"].endswith("."):
                last["text"] += "."
    return part


def collect_stats(d):
    asm_c, form_c = Counter(), Counter()
    asm_records = asm_parts = asm_def_rec = form_def_rec = 0
    join_mismatch = chunk_bad = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                en = t["example_en"]
                sents = split_sentences(en)
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                if parts:
                    asm_records += 1
                    asm_parts += len(parts)
                    joined = " ".join(c["text"] for part in parts
                                       for c in part["chunks"])
                    if joined != en:
                        join_mismatch += 1
                    bad = False
                    for part, sent in zip(parts, sents):
                        if not (3 <= len(part["chunks"]) <= 6):
                            chunk_bad += 1
                        defs = assembly_defects(part, sent)
                        for x in defs:
                            asm_c[x] += 1
                        if defs:
                            bad = True
                    if bad:
                        asm_def_rec += 1
                fdefs = formula_defects(t["formula"], en)
                for x in fdefs:
                    form_c[x] += 1
                if fdefs:
                    form_def_rec += 1
    tab2 = Counter()
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            if "pjʊ" in v["ipa_br"]:
                tab2["ipa_pjʊ"] += 1
            if word_boundary_contains(v["term"], v["example_en"]):
                tab2["example_exact"] += 1
            elif v["term"].lower() in v["example_en"].lower():
                tab2["example_substring_only"] += 1
            else:
                tab2["example_absent"] += 1
            tab2["usage_"+v["usage_kind"]] += 1
            if "không dùng" in v["near_synonym_conditions"].lower():
                tab2["khong_dung"] += 1
    return {"assembly_defects": dict(asm_c),
            "assembly_defective_records": asm_def_rec,
            "assembly_records": asm_records, "assembly_parts": asm_parts,
            "join_mismatch": join_mismatch, "chunk_count_bad": chunk_bad,
            "formula_defects": dict(form_c),
            "formula_defective_records": form_def_rec,
            "tab2": dict(tab2)}


def main():
    path = Path(__file__).resolve().parent.parent / "academic-v2.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    before = collect_stats(d)
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {"before": before}

    # A. Tab1
    for (y, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        rec = prompts[(y, pid)]["tab1_paraphrase"]["paraphrases"][idx]
        rec["en"], rec["vi"] = en, vi
        if note:
            rec["note"] = note
    report["tab1_edits"] = len(TAB1_EDITS)

    # B. Tab2
    ipa_fixed = attestation_relabelled = examples_fixed = 0
    minors_applied = khong_dung_applied = 0
    for p in d["prompts"]:
        slot_texts = [s["en"] for st in p["stances"].values()
                      for s in st["slots"]]
        for v in p["tab2_vocabulary"]:
            key = (p["year"], p["id"], v["term"])
            if "pjʊ" in v["ipa_br"]:
                v["ipa_br"] = v["ipa_br"].replace("pjʊ", "pjə")
                ipa_fixed += 1
            # harmonise remaining population family spellings
            if "popul" in v["term"].lower():
                new = v["ipa_br"].replace("pju", "pjə") \
                    .replace("ʃn/", "ʃən/").replace("ʃnz/", "ʃənz/")
                v["ipa_br"] = new
            if v["usage_kind"] == "in_sentence" and not any(
                    word_boundary_contains(v["term"], s)
                    for s in slot_texts):
                v["usage_kind"] = "expansion"
                attestation_relabelled += 1
            if key in TAB2_EXAMPLES:
                en, vi = TAB2_EXAMPLES[key]
                assert word_boundary_contains(v["term"], en), key
                if v["example_en"] != en:
                    examples_fixed += 1
                v["example_en"] = en
                if vi:
                    v["example_vi"] = vi
            if key in TAB2_MINORS:
                for f, val in TAB2_MINORS[key].items():
                    v[f] = val
                minors_applied += 1
            if key in TAB2_KHONG_DUNG:
                v["near_synonym_conditions"] = TAB2_KHONG_DUNG[key]
                khong_dung_applied += 1
    # assert every defective example covered (post-fix check below)
    report.update({"ipa_pjʊ_fixed": ipa_fixed,
                   "attestation_relabelled": attestation_relabelled,
                   "examples_fixed": examples_fixed,
                   "minors_applied": minors_applied,
                   "khong_dung_applied": khong_dung_applied})

    # E. Guided alignment (before formula regeneration)
    guided = prompts[(2026, "de1")]["stances"]
    for (stance, slot_id, field), text in GUIDED_ALIGN.items():
        for s in guided[stance]["slots"]:
            if s["slot"] == slot_id:
                s[field] = text
    report["guided_fields_aligned"] = len(GUIDED_ALIGN)

    # C0. Movable nested condition: an if-clause that is the condition
    # inside a because-clause ("... because commerce is not
    # sustainable if it shifts costs") must not front: fronting
    # rescopes the condition onto the main clause and leaves the
    # because-clause unconditional.  A comma-closed because-clause
    # followed by an even-if concessive adjunct is a main-clause
    # adjunct and stays movable.  Strip only the movable group.
    movable_nested_if_stripped = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                for part in parts:
                    chunks = part.get("chunks", [])
                    by_id = {c["id"]: c for c in chunks}
                    kept = []
                    for group in part.get("movable", []):
                        ids = group.get("ids", [])
                        text = " ".join(by_id[i]["text"] for i in ids
                                        if i in by_id).strip()
                        idxs = [chunks.index(by_id[i]) for i in ids
                                if i in by_id]
                        before = chunks[:min(idxs)] if idxs else []
                        nested = (
                            re.match(r"if\b", text, re.I)
                            and before
                            and re.search(r"\bbecause\b",
                                          " ".join(c["text"]
                                                   for c in before), re.I)
                            and not before[-1]["text"].rstrip()
                            .endswith((",", ";")))
                        if nested:
                            movable_nested_if_stripped += 1
                        else:
                            kept.append(group)
                    if kept != part.get("movable", []):
                        part["movable"] = kept
    report["movable_nested_if_stripped"] = movable_nested_if_stripped

    # C. Assembly re-chunk defective; normalize kept for exact join
    rechunked = kept_residual = null_created = 0
    for p in d["prompts"]:
        for stance_name, st in p["stances"].items():
            for t in st["tab3_sentence_structure"]:
                en = t["example_en"]
                sents = split_sentences(en)
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                defective = (not parts or len(parts) != len(sents) or
                             any(assembly_defects(part, sent)
                                 for part, sent in zip(parts, sents)))
                if defective:
                    new_parts, ok = [], True
                    for sent in sents:
                        na, _ch = make_assembly_sentence(sent)
                        if na is None:
                            ok = False
                            break
                        new_parts.append(na)
                    # improvement gate: replace only if strictly fewer
                    # detector defects than existing (idempotence +
                    # no regression when chunker cannot do better)
                    if ok and parts and len(parts) == len(sents):
                        old_n = sum(len(assembly_defects(part, sent))
                                    for part, sent in zip(parts, sents))
                        new_n = sum(len(assembly_defects(part, sent))
                                    for part, sent in zip(new_parts, sents))
                        if new_n >= old_n:
                            ok = False
                    if ok:
                        t["assembly"] = new_parts if len(new_parts) > 1 \
                            else new_parts[0]
                        t.pop("assemblyReasonVi", None)
                        rechunked += 1
                        if not parts:
                            null_created += 1
                        parts = new_parts
                    else:
                        kept_residual += 1
                        for part, sent in zip(parts, sents):
                            normalize_kept_assembly(part, sent)
                else:
                    for part, sent in zip(parts, sents):
                        normalize_kept_assembly(part, sent)
    # C1. Bad-end chunk repair: a chunk ending in a coordinator,
    # determiner or relative word ("... citizens who" / "can
    # respond", a lone "or"/"The" chunk, "... pressure or" / "when
    # ...") severs a constituent.  Transfer the trailing function
    # word(s) to the next chunk (or merge a lone function-word chunk
    # into it), preserving the exact join; split the longest chunk
    # if merging would drop below three chunks.
    BAD_END = {"who", "which", "whose", "whom", "where", "such",
               "a", "an", "the", "and", "or"}
    bad_end_repaired = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                for part in parts:
                    chunks = [dict(c) for c in part.get("chunks", [])]
                    changed = False
                    guard = 0
                    while guard < 10:
                        guard += 1
                        bad_i = None
                        for i, c in enumerate(chunks[:-1]):
                            toks = re.findall(r"[A-Za-z][A-Za-z'-]*",
                                              c["text"])
                            if toks and toks[-1].lower() in BAD_END:
                                bad_i = i
                                break
                        if bad_i is None:
                            break
                        c, nxt = chunks[bad_i], chunks[bad_i + 1]
                        toks = c["text"].split()
                        if len(toks) == 1:
                            role = nxt["role"]
                            if nxt["role"] == "verb_phrase" and \
                                    toks[0].lower() == "the":
                                role = "main_clause"
                            chunks[bad_i:bad_i + 2] = [{
                                "id": c["id"], "role": role,
                                "text": c["text"] + " " + nxt["text"],
                                "_old": [c["id"], nxt["id"]]}]
                        else:
                            move = 1
                            low = [x.strip(",;:").lower()
                                   for x in toks]
                            if low[-3:] == ["all", "of", "which"]:
                                move = 3
                            elif low[-2:] == ["when", "and"]:
                                move = 2
                            head = " ".join(toks[:-move])
                            tail = " ".join(toks[-move:])
                            role = nxt["role"]
                            if tail.lower() in ("who", "which"):
                                role = "relative_clause"
                            chunks[bad_i] = {**c, "text": head}
                            chunks[bad_i + 1] = {
                                **nxt, "role": role,
                                "text": tail + " " + nxt["text"]}
                        changed = True
                    if changed and len(chunks) < 3:
                        # Split the longest chunk at a coordinator.
                        li = max(range(len(chunks)),
                                 key=lambda i: len(chunks[i]["text"]))
                        text = chunks[li]["text"]
                        m = re.search(r"\s+(and|or)\s+", text)
                        if m:
                            chunks[li:li + 1] = [
                                {**chunks[li],
                                 "text": text[:m.start()]},
                                {"id": chunks[li]["id"] + "b",
                                 "role": "complement",
                                 "text": text[m.start() + 1:]}]
                    if changed:
                        old_to_new = {}
                        for i, c in enumerate(chunks):
                            for old in c.pop("_old", [c["id"]]):
                                old_to_new[old] = f"c{i + 1}"
                            c["id"] = f"c{i + 1}"
                        part["chunks"] = chunks
                        prec = []
                        for x, y in part.get("precedence", []):
                            pair = [old_to_new.get(x, x),
                                    old_to_new.get(y, y)]
                            if pair[0] != pair[1] and pair not in prec:
                                prec.append(pair)
                        part["precedence"] = prec
                        for key in ("movable", "equivalent"):
                            groups = []
                            for g in part.get(key, []):
                                ids = []
                                for x in g.get("ids", []):
                                    nid = old_to_new.get(x, x)
                                    if nid not in ids:
                                        ids.append(nid)
                                ng = {**g, "ids": ids}
                                if g.get("variants"):
                                    ng["variants"] = {
                                        old_to_new.get(k, k): v
                                        for k, v in
                                        g["variants"].items()}
                                groups.append(ng)
                            if groups or key in part:
                                part[key] = groups
                        bad_end_repaired += 1
    report["assembly_bad_end_repaired"] = bad_end_repaired

    # C2. Fixed-order precedence completion: with no movable or
    # equivalent group, every adjacent pair is constrained (a
    # stripped movable or a split chunk must not leave a free swap).
    precedence_completed = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                for part in parts:
                    if part.get("movable") or part.get("equivalent"):
                        continue
                    ids = [c["id"] for c in part.get("chunks", [])]
                    prec = [list(x) for x in part.get("precedence", [])]
                    for i in range(len(ids) - 1):
                        if [ids[i], ids[i + 1]] not in prec:
                            prec.append([ids[i], ids[i + 1]])
                            precedence_completed += 1
                    part["precedence"] = prec
    report["precedence_completed"] = precedence_completed

    report.update({"assembly_records_rechunked": rechunked,
                   "assembly_kept_residual": kept_residual,
                   "assembly_null_created": null_created})

    # D. Formula regeneration for defective formulas; sync structure
    formula_regen = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            slots_by_en = {s["en"]: s for s in st["slots"]}
            for t in st["tab3_sentence_structure"]:
                if formula_defects(t["formula"], t["example_en"]):
                    a = t["assembly"]
                    parts = a if isinstance(a, list) else [a] if a else []
                    if parts:
                        cand = formula_from_assembly(parts)
                        if len(formula_defects(cand, t["example_en"])) < \
                                len(formula_defects(t["formula"],
                                                    t["example_en"])):
                            t["formula"] = cand
                            formula_regen += 1
                slot = slots_by_en.get(t["example_en"])
                if slot is not None and slot.get("structure") != t["formula"]:
                    # only sync when formula was regenerated or guided
                    # structure intentionally aligned (keep guided text)
                    if formula_defects(t["formula"], t["example_en"]) == set() \
                            and t["formula"] != slot.get("structure"):
                        pass  # preserve curated/guided structure text
    # sync regenerated formulas into slot structure (exact EN match)
    for p in d["prompts"]:
        for stance_name, st in p["stances"].items():
            for t in st["tab3_sentence_structure"]:
                for s in st["slots"]:
                    if s["en"] == t["example_en"]:
                        # guided aligned structures win over regen
                        if not (p["year"] == 2026 and p["id"] == "de1"
                                and (stance_name, s["slot"], "structure")
                                in GUIDED_ALIGN):
                            s["structure"] = t["formula"]
                        else:
                            t["formula"] = s["structure"]
    report["formula_regenerated"] = formula_regen

    # counts
    after = collect_stats(d)
    d["counts"]["assembly_records"] = after["assembly_records"]
    d["counts"]["assembly_parts"] = after["assembly_parts"]
    report["after"] = after

    # verification: original-order reconstruction 100%
    recon_ok = recon_total = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                a = t["assembly"]
                parts = a if isinstance(a, list) else [a] if a else []
                if not parts:
                    continue
                recon_total += 1
                joined = " ".join(c["text"] for part in parts
                                   for c in part["chunks"])
                if joined == t["example_en"]:
                    recon_ok += 1
    report["original_order_reconstruction"] = f"{recon_ok}/{recon_total}"

    path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
