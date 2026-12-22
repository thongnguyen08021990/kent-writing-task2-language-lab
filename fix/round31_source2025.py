#!/usr/bin/env python3
"""Round 31 fixer — SOURCE 2025 only (2025.json). Owner confirmed 2026-12-21.

Scope (no commit/push/overlay/JS; integrator syncs overlay/academic from source):
A blocking
  * de79 idea absolutised EN "often ... a more practical choice" into
    "lựa chọn thực tế duy nhất" -> idea rewritten to match EN/VI (all copies).
  * de71 agree stances added "further/extra/adding" (+ VI "thêm") although the
    question says flights should be discouraged "rather than restricting car
    use" with no existing-restriction baseline -> further/extra/adding/thêm
    removed from en/vi/idea/words/structure in agree stances only. The
    disagree-stance discourse marker "A further problem..." is untouched.
  * de103 idea invented a critics attribution absent from EN -> removed.
  Corpus detectors: idea duy nhất/tất cả unjustified by EN absolutes;
  idea critics/supporters/opponents attribution absent from EN equivalents;
  further/extra/additional/adding modifying restrictions where the question
  has no such baseline.
E systemic (ALL 2025 alt+primary records)
  * Word cues that are incomplete clause fragments: subject+transitive verb
    missing object, argue/believe/conclude missing that-complement, modal/
    adverb/conjunction/preposition endings missing verb/complement,
    correlative both.../adjective-needing-noun, head cut before of/to
    subcategorised complement, whole-clause cues (>=10 tokens).
    Regenerated as constrained complete collocations/NP/VP, verbatim in EN;
    every touched record's cues are de-duplicated, containment-dropped and
    EN-ordered. Untouched records keep their cue order (order may encode
    importance; prior rounds sorted only touched records).
  * Structure blanking main verbs / subject heads (placeholder masking
    verb+object, subject+verb, indirect+direct object, modal+adverb+verb,
    help/let+verb) -> verb/subject head restored, only the content noun
    blanked. Ordinary NP masking and adverb masking (alone/away/back/then/
    now) keep a grammatical frame and are justified residuals.
Residuals are printed with justification. Idempotent: exact-value
replacements; a second run reports zero changes.
"""
import argparse, copy, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"
PH = "[nội dung]"

# ---------------------------------------------------------------- records
def records(data):
    out = []
    def walk(o, p, topic):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, topic, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}", topic)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]", topic)
    for tid, t in data.items():
        walk(t, tid, t)
    return out

# ---------------------------------------------------------------- parser
TOK = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*|\d+(?:\.\d+)?|[^\sA-Za-z\d]")
DET = {"a","an","the","this","that","these","those","their","its","his","her",
       "our","your","my","each","every","any","some","no","another","other",
       "one","two","more","less","most","least","all","both","either",
       "neither","such","same","own","first","second","third","last","next",
       "certain","several","many","much","few","little","enough"}
FUNC = set("""of to for with without in on at by from into over under about
against between through during before after as than towards toward among
within across beyond near around despite until since per via and or but that
which who whom whose where when while because although if whether how why
what can could may might must should would will cannot is are was were be
been being has have had does did do not very so rather instead also even
just still already now then often usually generally sometimes rarely never
always frequently regularly increasingly gradually eventually ultimately
finally however nevertheless moreover furthermore meanwhile otherwise
consequently therefore hence thus overall throughout it they he she we you
i them him us me below above behind beside besides except onto upon""".split())
VERB_STOP = set("""allows shows makes gives creates provides leads depends
matters remains becomes seems appears exists occurs works lives needs wants
takes comes goes gets keeps puts sets brings turns starts ends continues
increases reduces improves supports affects influences determines reflects
represents involves includes contains offers produces generates causes
prevents enables encourages argue argues claim claims suggest suggests
believe believes think thinks builds widen widens directs forces teaches
asks helps lets intervene adjust try add contact move live work study learn
train prepare plan organise organize arrange join meet visit attend
participate compete succeed fail pass qualify graduate apply employ fire
resign retire spend save invest borrow lend owe pay trade exchange divide
combine separate connect link attach remove replace substitute switch change
convert transform adapt modify alter revise edit correct check inspect
review investigate experience experiences direct force teach ask help let improve improves upgrade upgrades
allow enable require encourage""".split())
PRED_ADJ = {"difficult","easy","hard","possible","impossible","necessary",
            "important","available","ready","willing","likely","able",
            "unable","essential","useful","helpful","beneficial","harmful",
            "effective","efficient","practical","realistic","feasible",
            "viable","sustainable","affordable","expensive","cheap","free",
            "open","closed"}

def np_core(after, max_content=4):
    """Constrained NP core at start of `after` (det + up to N content words)."""
    toks = list(TOK.finditer(after)); out = []; content = 0; i = 0
    while i < len(toks) and toks[i].group().lower() in DET and len(out) < 2:
        out.append(toks[i].group()); i += 1
        if out[-1].lower() in {"a","an","the","this","that","these","those",
                               "their","its","his","her","our","your","my"}:
            break
    while i < len(toks) and content < max_content:
        t = toks[i].group(); tl = t.lower()
        if tl.endswith(("’s", "'s")) or t in {"’", "'"}:
            out.append(t); i += 1; continue
        if not t[0].isalnum():
            break
        if tl == "otherwise" and content < 3:
            out.append(t); content += 1; i += 1; continue
        if tl == "of" and out and out[-1].lower() in {
                "thousands","hundreds","millions","billions","dozens"}:
            out.append(t); i += 1; continue
        if tl in FUNC or (content >= 1 and tl in VERB_STOP):
            if tl in {"and","but","or"} and content >= 1 and i + 1 < len(toks):
                nt = toks[i+1].group(); ntl = nt.lower()
                if nt[0].isalnum() and ntl not in FUNC and ntl not in VERB_STOP \
                        and ntl not in DET:
                    out.append(t); i += 1; continue
            break
        if content >= 1 and tl.endswith("ly") and tl not in {
                "family","assembly","supply","apply","reply","fly","july"}:
            break
        if content >= 2 and tl in PRED_ADJ:
            break
        if content >= 2 and tl.endswith("ed"):
            break
        if content >= 1 and tl in DET:
            break
        out.append(t); content += 1; i += 1
        end = toks[i-1].end()
        if end < len(after) and after[end] in ",;:":
            break
        if content >= 2 and tl.endswith(("tion","sion","ness","ment","ity",
                "ance","ence","ship","hood","dom","ism","age","ure")) \
                and i < len(toks) and (toks[i].group().lower() in FUNC or
                toks[i].group().lower().endswith(("al","ic","ical","ive",
                "ous","ful","less","able","ible","ent","ant","ary","ory",
                "ed","ing"))):
            break
    while out and out[-1].lower() in {"and", "or", "but"}:
        out.pop()
    return " ".join(out).replace(" ’ ", "’ ").replace(" ' ", "' ")

def after_cue(cue, en):
    i = en.lower().find(cue.lower())
    return en[i+len(cue):] if i >= 0 else ""

def extend_np(cue, en):
    after = after_cue(cue, en).lstrip()
    if after.lower().startswith("of "):
        ext = "of " + np_core(after[3:])
    elif after.lower().startswith("to "):
        ext = "to " + np_core(after[3:])
    else:
        ext = np_core(after)
    return cue + (" " + ext if ext.strip() not in {"", "of", "to"} else "")

def extend_to(cue, en):
    """cue + to + verb/NP core (+ object NP / pronoun / in-for-at PP / adverb)."""
    after = after_cue(cue, en).lstrip()
    assert after.lower().startswith("to "), (cue, en)
    rest = after[3:]
    toks = list(TOK.finditer(rest))
    if not toks:
        return cue
    first = toks[0].group(); fl = first.lower()
    tail = rest[toks[0].end():].lstrip()
    # to + NP (determiner/adjective-noun): plain NP core
    if fl in DET or fl.endswith(("ing",)) and fl in {"owning","wearing",
            "driving","improving","undergoing","achieving","being"}:
        ext = np_core(rest, max_content=5)
        tail_toks = tail.split()
        if tail_toks and tail_toks[0].lower().strip(",.") in {"it","them","him","her","us"} \
                and ext.lower() == fl:
            ext = ext + " " + tail_toks[0].strip(",.")
        return cue + " to " + ext
    parts = [first]
    if tail:
        tt = list(TOK.finditer(tail))
        if tt:
            t0 = tt[0].group().lower()
            if t0 in {"it","them","him","her","us","one","early","easily",
                      "independently","well"}:
                parts.append(tt[0].group())
            elif t0 in {"in","for","at","on","with"} and fl in {
                    "participate","check","stay","keep","contribute"}:
                parts.append(t0); parts.append(np_core(tail[len(tt[0].group()):].lstrip()))
            elif t0 in {"and", "or"}:
                obj = np_core(rest, max_content=5)
                return cue + " to " + obj
            elif t0 in DET or (t0 not in FUNC and t0 not in VERB_STOP):
                obj = np_core(tail)
                if obj:
                    parts.append(obj)
    return cue + " to " + " ".join(p for p in parts if p)

# ------------------------------------------------------------- manual cues
# Exact cue -> replacement (None = drop; another content cue remains).
# Keyed by cue text; verified verbatim in its EN at apply time.
MANUAL = {
 # named E
 "Universities also cultivate": "Universities also cultivate critical thinking",
 "cannot offset": "cannot offset that structural harm",
 "live conversation lets recruiters ask a candidate":
   "ask a candidate to explain how they would manage a disagreement",
 "Independent corroboration reduces the danger":
   "reduces the danger of treating an automated match as conclusive proof",
 # argue/believe/conclude special cases (generic strip handled below)
 "I firmly believe": None,
 "incorrectly believe": "always have priority",
 "wrongly conclude": "learned nothing",
 "Supporters further argue": "Supporters",
 # modal/adverb/conjunction/preposition endings
 "Consumers can therefore": "compare offers",
 "Treatment nevertheless": "Treatment",
 "Nevertheless": None,
 "child whose parent cannot": "parent cannot teach advanced mathematics",
 "Even careful travellers cannot": "careful travellers cannot fully control emissions",
 "successful career cannot": "cannot automatically compensate",
 "message thread alone cannot": "cannot fully develop",
 "healthy-lifestyle campaign cannot": "cannot immediately replace an emergency department",
 "desirable group even though": "desirable group",
 "waiting lists even though": "waiting lists",
 "even though": None,
 "same limited-time offer throughout": "limited-time offer throughout the week",
 "however carefully": None,
 "nevertheless spend": "spend more on vocational training",
 "supplementing food supplies lead me to oppose": "oppose eliminating almost all food imports",
 "local farms cannot supply": "cannot supply it",
 "Postponing unsupervised driving removes a period": "removes a period of exposure to complicated traffic",
 "provide first-person recollections": "first-person recollections of the choices and pressures",
 "train experienced clerks": "check automated responses",
 "reveal whether a candidate understands the practical demands": "practical demands of a role",
 "exaggerates": "exaggerates a real but limited change",
 "higher minimum age delays": "delays the opportunity for these trips",
 "make better decisions without repeating": "without repeating the same costly measurements",
 "new option visible gives": "gives buyers a chance to switch",
 "former employees struggle": "struggle to find comparable work",
 "difficult decision": "difficult decision to check for messages",
 "household objects directly": "household objects",
 "online viewing alone cannot": "online viewing alone cannot provide",
 "reasonably ask why public money was directed": "directed to a ceremonial statue",
 "cannot fully": "cannot fully express love",
 "usually attaches": "attaches first to what a performer or athlete can demonstrably do",
 # away-from fragments: shorten to complete VP/NP
 "Directing scarce funds away": "Directing scarce funds",
 "draw attention away": "draw attention",
 "drawing attention away": "drawing attention",
 "divert through-traffic away": "divert through-traffic",
 "pull a person away": "pull a person",
 "keeps cars away": "keeps cars",
 "living away": "living away from home",
 "funding priority away": "funding priority",
 "repeat offender away": "repeat offender",
 # correlative / comparative / adjective-needing-noun
 "driven both by growing reliance": "growing reliance",
 "both newly qualified drivers": "newly qualified drivers",
 "behaviour protects both experienced": "protects both experienced and inexperienced cyclists",
 "school both practical": "both practical and safe",
 "therefore undermine both learning": "undermine both learning and health",
 "develop stronger": "develop stronger neighbourhood ties",
 "administrative roles requiring stronger": "requiring stronger digital skills",
 "depends not only on the number of people": "number of people",
 "more important than spending": "more important",
 # of-complement exceptions (wh/gerund/homograph/long)
 "governs responsible choices independently": "governs responsible choices",
 "neither control nor verify the wider effects": "verify the wider effects of what they purchase",
 "give investigators a clearer picture": "clearer picture of who was using an account",
 "outweigh the convenience": "outweigh the convenience of being constantly connected",
 "legal scholarship examines which uses": "which uses of powerful technologies",
 "develop a richer sense": "richer sense of how people lived",
 "everyday improvement shows that serious problems do not define every aspect":
   "define every aspect of public life",
 "make consumers aware": "make consumers aware of rival offers",
 "serious risk regardless": "serious risk",
 "older item seem out": "out of fashion",
 # to-complement exceptions
 "expect serious violence": "expect serious violence to be detected",
 "credible evidence shows that an offender continues": "continues to threaten a witness",
 "spends a year travelling may return": "return to find former classmates",
 "interviewer can ask a candidate": "ask a candidate to explain a past disagreement",
 "assigning responsibility exclusively to either": "assigning responsibility",
 # whole-clause cues (>=10 tokens, or 9-token subject+finite-verb clause):
 # shorten to core VP/NP collocation
 "leaving others unable to use space that was formerly open to everyone":
   "formerly open to everyone",
 "cannot automatically tell whether that particular child has understood the reasoning":
   "tell whether that particular child has understood the reasoning",
 "experienced leader recognise warning signs that a newcomer might overlook":
   "recognise warning signs that a newcomer might overlook",
 "hospital director deciding between two services might examine patient demand":
   "examine patient demand",
 "large chain able to spread those costs across many outlets":
   "spread those costs across many outlets",
 "give operators concrete incentives to reduce pressure on sensitive ecosystems":
   "reduce pressure on sensitive ecosystems",
 "should not be punished in the same way as adults":
   "punished in the same way as adults",
 "do not check whether an individual cyclist knows the rules":
   "check whether an individual cyclist knows the rules",
 "identify where its objects came from and how trade routes changed":
   "how trade routes changed",
 "hold back the most able while leaving slower learners behind":
   "leaving slower learners behind",
 "high-rise development allows more people to live within limited land areas":
   "live within limited land areas",
 "can keep pace with the new forms of online offending":
   "keep pace with the new forms of online offending",
 "produce evidence that changes a decision about an immediate threat to health or safety":
   "immediate threat to health or safety",
 "interpret satellite images showing newly cleared land near a protected area":
   "newly cleared land near a protected area",
 "Written archives often contain separate accounts of the same event":
   "separate accounts of the same event",
 "use helps learners understand how the design of a room or workshop shaped routines":
   "design of a room or workshop",
 "instead of continuing with a language that repeatedly undermines confidence":
   "repeatedly undermines confidence",
 "lacks that aptitude may practise as hard as a classmate":
   "practise as hard as a classmate",
 "pupils who need different ways to demonstrate what they can communicate":
   "demonstrate what they can communicate",
 "should therefore not force children to learn a foreign language":
   "force children to learn a foreign language",
 "Some people argue that work is the single most important element":
   "single most important element",
 "free housing for everyone unable to afford it can exceed available supply":
   "exceed available supply",
 "limit how many homes may legally be built in an area":
   "legally be built in an area",
 "does not replace the daily face-to-face practice that messaging has displaced":
   "daily face-to-face practice",
 "strong prior experience with a competing product that meets their needs":
   "competing product that meets their needs",
 "universal tuition promise creates an ongoing budget obligation that rises when more students enrol":
   "ongoing budget obligation",
 "can help shoppers judge whether an offer is genuinely economical":
   "genuinely economical",
 "ask every teaching applicant how they would support a pupil":
   "support a pupil",
 "applicant may deliver a rehearsed account of a successful team":
   "rehearsed account of a successful team project",
 "applicants check whether their expectations of a role are compatible":
   "expectations of a role are compatible",
 "expectation early allows both sides to judge whether the arrangement is sustainable":
   "judge whether the arrangement is sustainable",
 "large sculpture lets visitors judge how its size relates to the surrounding space":
   "relates to the surrounding space",
 "delayed first births lead some households to have fewer children":
   "have fewer children",
 "member states reasons to comply that do not depend on friendship":
   "reasons to comply",
 "family members and friends struggling to spend enough time looking after elderly people":
   "looking after elderly people",
 # 9-token subject+finite-verb clauses / fragments
 "workplace assessments allow learners to develop a recognised skill":
   "develop a recognised skill",
 "until essential infrastructure and public services are adequately funded":
   "essential infrastructure and public services",
 "passenger data repeatedly show demand shifting to different hours":
   "show demand shifting to different hours",
 "financial transfers cannot replace every form of daily care":
   "replace every form of daily care",
 "evidence allows individual purchasing decisions to reward better practices":
   "reward better practices",
 "industrial area expanding without emissions controls can increase output":
   "expanding without emissions controls",
 "social barriers helps policymakers assess whether a technically sound":
   "technically sound programme",
 "Joint negotiation allows both sides to examine environmental damage":
   "examine environmental damage",
 "can help learners tell whether an invitation to speak":
   "tell whether an invitation to speak was taken seriously",
 "charities should help only people in their own country":
   "help only people in their own country",
 "discourage families from seeking help when a teenager begins":
   "discourage families from seeking help",
 # 8-token fragments found in scan
 "usability testing when a role expands from programming": "usability testing",
 "a director who discloses procurement criteria and corrects":
   "discloses procurement criteria",
 "give younger audiences fewer routine opportunities to hear":
   "fewer routine opportunities to hear and use local expressions",
 "observable details helps beginners construct a concrete setting":
   "construct a concrete setting",
 "different periods lets learners compare the physical details":
   "compare the physical details",
 "Clear cross-disciplinary communication helps teams evaluate practical consequences":
   "evaluate practical consequences",
 "encounters make cultural memory part of ordinary journeys":
   "make cultural memory part of ordinary journeys",
 "work experience provides more tangible and lasting advantages":
   "more tangible and lasting advantages",
 "Work experience provides more tangible and lasting advantages":
   "more tangible and lasting advantages",
 "actual cause makes the next adjustment more credible":
   "makes the next adjustment more credible",
 "Participants consequently gain access to properly organised matches":
   "gain access to properly organised matches",
 "custodial order allows authorities to impose enforceable restrictions":
   "impose enforceable restrictions",
 "cyclist cannot control how closely a vehicle overtakes":
   "how closely a vehicle overtakes",
 "observable details helps beginners construct a concrete setting":
   "construct a concrete setting",
 "teaching and adoption costs make it less practical": "make it less practical",
 "Reliable accommodation lets families keep essential belongings secure":
   "keep essential belongings secure",
 "only government action can solve the housing shortage": "solve the housing shortage",
 "only government action can solve city housing shortages": "solve city housing shortages",
 "in-person conversation allows friends to notice facial expressions":
   "notice facial expressions",
 "Regular diagnostic feedback lets teachers identify persistent gaps":
   "identify persistent gaps",
 "Artworks often preserve how communities interpret their past":
   "how communities interpret their past",
 "Accessible material allows more visitors to examine details": "examine details",
 "colleague’s unfilled shift creates urgent extra work": "creates urgent extra work",
 "might help first-year students create a weekly schedule": "create a weekly schedule",
 "No teenager is then exposed to independent traffic": "exposed to independent traffic",
 "guided exercises allow learners to study routine content": "study routine content",
 "different periods lets learners compare the physical details":
   "compare the physical details",
}

MANUAL_VALUES = {v for v in MANUAL.values() if v}

# ---------------------------------------------------------- classification
TRANS_END = set("""misreads outweigh endorse preserves gives testing compare
misinterprets resembles constrain collecting corrects reinforces distrust
finish targets delays outweighs give repeating pursue add challenge leave
spend exaggerates ignores cultivate offset favour oppose yields
attaches admire classify express guarantee worth discipline out-earn
cancelling cancelling workers’""".split())
NOUN_TO = {"willingness","confidence","motivation","requirement","barrier",
  "solution","route","approach","exposure","susceptibility","alternative",
  "distance","start","approval","grounds","questions","options","knowledge",
  "methods","strategies","time","cheque","training","schooling","liability",
  "attention","priority","ability","opportunity","decision","attempt",
  "failure","right","freedom","pressure","chance","access","readiness",
  "capacity","tendency","desire","plan","intention","aim","reason","support",
  "help","advice","guidance","experience","practice","skill","skills",
  "difficulty","problem","challenge","obstacle","advantage","benefit",
  "investment","transition"}
ADJ_TO = {"enough","difficult","hard","easier","easy","essential","accessible",
  "inaccessible","unprepared","available","suited","ready","willing","likely",
  "able","unable","important","necessary","possible","impossible","useful",
  "prepared","eligible","entitled","obliged","required","forced","compelled",
  "intended","designed","meant","supposed","expected","allowed","permitted",
  "responsible","liable","subject","prone","vulnerable","susceptible",
  "bulky","attractive","confined"}
VERB_TO = {"continue","continues","begin","begins","struggle","struggles",
  "afford","compelled","intended","need","needs","want","wants","hope",
  "hopes","wish","expect","expects","plan","plans","aim","aims","seek",
  "seeks","try","tries","attempt","attempts","strive","pursue","pursues"}
FRAME_VERB = {"ask","asks","expose","exposes","encourage","encourages",
  "tempt","tempts","forcing","encouraging","train","trains","lets","allow",
  "allows","help","helps","require","requires","enable","enables","force",
  "forces","teach","teaches","make","makes","persuade","urge","invite",
  "inspire","motivate","prompt","compel","oblige","permit","exposing",
  "tempting","training"}

def cue_tokens(cue):
    return [t.group().lower() for t in TOK.finditer(cue)
            if t.group()[0].isalnum()]

def next_token(cue, en):
    after = after_cue(cue, en).lstrip(" ,;:")
    m = TOK.search(after)
    return m.group().lower() if m else ""

def classify(cue, en):
    """Fragment category or None. Manual map wins."""
    if cue in MANUAL:
        return "manual"
    if cue in MANUAL_VALUES:
        return None
    wt = cue_tokens(cue)
    if not wt:
        return "empty"
    nxt = next_token(cue, en)
    if len(wt) >= 10:
        return "whole_clause"
    if wt[-1] in {"argue","believe","conclude"} and nxt == "that":
        return "missing_that_complement"
    if nxt == "of" and wt[-1] not in FUNC:
        return "cut_before_of"
    if nxt == "to" and (wt[-1] in NOUN_TO | ADJ_TO | VERB_TO
            or any(t in FRAME_VERB for t in wt)
            or "enough" in wt):
        # complete comparative "as little as possible" is not a fragment
        if cue.lower().endswith("as possible"):
            return None
        return "cut_before_to"
    if wt[-1] in TRANS_END and nxt and (nxt in DET or nxt in
            {"it","them","him","her","us","me","one"} or nxt.endswith("ing")
            or wt[-1] in {"gives","give","worth","cancelling"}):
        return "missing_object"
    if wt[-1] in {"cannot","can","could","would","should","must","may",
                  "might","will","therefore","nevertheless","however",
                  "though","throughout","fully"} \
            and nxt:
        return "missing_verb_or_complement"
    return None

def regenerate(cue, en, cat):
    if cat == "manual":
        return MANUAL[cue]
    if cat == "missing_that_complement":
        wt = cue.split()
        stripped = " ".join(wt[:-1]).strip(" ,")
        # drop stance/adverb-only remnants; keep complete subject NP
        if stripped.lower() in {"i","i firmly","supporters further",
                                "incorrectly","wrongly","those"}:
            return None
        return stripped
    if cat == "cut_before_to":
        return extend_to(cue, en)
    if cat in {"cut_before_of", "missing_object"}:
        return extend_np(cue, en)
    return cue  # whole_clause/missing_verb without manual: residual

# ------------------------------------------------------------- A detectors
ABS_IDEA = re.compile(r"duy nhất|tất cả")
ABS_EN = re.compile(r"\b(everything|everyone|everybody|all|every|only|"
                    r"sole|single|one|universal|blanket|entire|whole|always|"
                    r"never|none|no one|same|alone)\b", re.I)
ATTR_IDEA = re.compile(r"nhà phê bình|người ủng hộ|người phản đối|"
                       r"những người ủng hộ|những người phản đối")
ATTR_EN = re.compile(r"\b(critics?|supporters?|opponents?|advocates?|some|"
                     r"others|those who|opposed|favour|favor)\b", re.I)
FURTHER_RE = re.compile(r"\b(further|extra|additional|adding)\b[^.]{0,40}"
                        r"\b(restrictions?|restricting)\b|"
                        r"\brestricting\b[^.]{0,30}\bfurther\b", re.I)

def a_detectors(data):
    absolutise, attribution, further = [], [], []
    for p, topic, r in records(data):
        if ABS_IDEA.search(r["idea"]) and not ABS_EN.search(r["en"]):
            absolutise.append(p)
        if ATTR_IDEA.search(r["idea"]) and not ATTR_EN.search(r["en"]):
            attribution.append(p)
        q = topic.get("question", "")
        if FURTHER_RE.search(r["en"]) and not re.search(
                r"\b(further|extra|additional)\b", q, re.I):
            further.append(p)
    return {"idea_absolutise_unjustified": absolutise,
            "idea_attribution_invented": attribution,
            "further_scope_shift": further}

# ------------------------------------------------------- structure repairs
# (old substring, new substring) — restore main verb / subject head,
# blank only the content noun. Applied once per record; idempotent because
# the old substring no longer exists afterwards.
STRUCT_FIXES = [
 ("on the [nội dung] requires", "on the [nội dung] poverty requires"),
 ("can let a [nội dung] a difficult", "can let a [nội dung] revisit a difficult"),
 ("financial [nội dung] demands", "financial [nội dung] adult life demands"),
 ("risk-taking and [nội dung].", "risk-taking and peer [nội dung] peak."),
 ("giving a slower [nội dung] to plan", "giving a slower [nội dung] enough time to plan"),
 ("can give a [nội dung] to a", "can give a [nội dung] immediate access to a"),
 ("retrain in [nội dung] or [nội dung] more easily", "retrain in [nội dung] or project [nội dung] far more easily"),
 ("expanded in [nội dung] before", "expanded in one [nội dung] long before"),
 ("living in a [nội dung] hours from", "living in a small [nội dung] two hours from"),
 ("identities and [nội dung].", "identities and homogenise world [nội dung]."),
 ("While some [nội dung],", "While some emphasise household [nội dung],"),
 ("safely and [nội dung], so", "safely and irrigate dry [nội dung], so"),
 ("or [nội dung] records", "or consult online [nội dung]"),
 ("will not by [nội dung].", "will not by itself eliminate [nội dung]."),
 ("can let [nội dung] images", "can let someone far away enlarge [nội dung] images"),
 ("help [nội dung] the psychological", "help counter the psychological"),
 ("may eventually [nội dung] into rivers and oceans", "may eventually leak into [nội dung] and oceans"),
 ("written inventory would merely [nội dung].", "written [nội dung] would merely list."),
 ("could eventually [nội dung] to a", "could eventually switch to a"),
 ("might repeatedly [nội dung] a question", "might repeatedly misinterpret a question"),
 ("might repeatedly [nội dung] the residential", "might repeatedly circle the residential"),
 ("Novels like '[nội dung] and [nội dung] or paintings like [nội dung]' [nội dung] convey",
  "Novels like '[nội dung] and [nội dung]' or paintings like [nội dung] convey"),
]

# ------------------------------------------------------------- transforms
DE79_IDEA_OLD = ("Ở các thành phố ngoại ô rộng lớn, khoảng cách đi lại dài "
                 "thường khiến ô tô trở thành lựa chọn thực tế duy nhất cho "
                 "việc đi lại hàng ngày.")
DE79_IDEA_NEW = ("Lý do trực tiếp: Ở các thành phố trải rộng, khoảng cách lớn "
                 "giữa nhà ở và nơi làm việc thường khiến việc lái ô tô trở "
                 "thành lựa chọn thực tế hơn")
DE103_IDEA_OLD = "Các nhà phê bình cho rằng năm nghỉ có nhược điểm đáng kể"
DE103_IDEA_NEW = ("Luận điểm chính: Năm nghỉ cũng có nhược điểm đáng kể, đặc "
                  "biệt là chi phí tài chính và mất đà học tập")
# de71 agree stances only: (field, old, new) substring pairs
DE71_PAIRS = [
 ("en", "Further restrictions on such journeys", "Restrictions on such journeys"),
 ("vi", "hạn chế thêm những hành trình", "hạn chế những hành trình"),
 ("structure", "Further restrictions on such journeys", "Restrictions on such journeys"),
 ("en", "for extra car restrictions", "for car restrictions"),
 ("vi", "thay hạn chế ô tô thêm bằng", "thay hạn chế ô tô bằng"),
 ("words", "for extra car restrictions", "for car restrictions"),
 ("en", "restricting them further", "restricting them"),
 ("vi", "hạn chế thêm chúng", "hạn chế chúng"),
 ("structure", "restricting them further", "restricting them"),
 ("idea", "hạn chế ô tô thêm", "hạn chế ô tô"),
 ("en", "restricting car use further", "restricting car use"),
 ("vi", "hạn chế thêm việc dùng ô tô", "hạn chế việc dùng ô tô"),
 ("words", "restricting car use further", "restricting car use"),
 ("structure", "use further,", "use,"),
 ("en", "imposing further restrictions on car use", "imposing restrictions on car use"),
 ("vi", "áp thêm hạn chế lên việc dùng ô tô", "áp hạn chế lên việc dùng ô tô"),
 ("vi", "thêm hạn chế dùng ô tô", "hạn chế dùng ô tô"),
 ("words", "imposing further restrictions on car use", "imposing restrictions on car use"),
 ("structure", "imposing further restrictions on", "imposing restrictions on"),
 ("en", "rather than adding restrictions on car use", "rather than imposing restrictions on car use"),
 ("vi", "áp thêm hạn chế sử dụng ô tô", "áp hạn chế sử dụng ô tô"),
 ("idea", "áp thêm hạn chế sử dụng ô tô", "áp hạn chế sử dụng ô tô"),
 ("idea", "thêm hạn chế dùng ô tô", "hạn chế dùng ô tô"),
 ("structure", "rather than adding restrictions on", "rather than imposing restrictions on"),
]

def sort_cues(cues, en):
    seen, out = set(), []
    for c in cues:
        if c and c not in seen:
            seen.add(c); out.append(c)
    out = [c for c in out
           if not any(c != d and c.lower() in d.lower() for d in out)]
    out = sorted(out, key=lambda c: en.lower().find(c.lower()))
    kept, spans = [], []
    for c in out:
        i = en.lower().find(c.lower()); span = (i, i + len(c))
        if any(span[0] < s[1] and s[0] < span[1] for s in spans):
            continue
        kept.append(c); spans.append(span)
    return kept

def transform(data):
    changes = []          # (path, field, old, new, category)
    errors = []
    for p, topic, r in records(data):
        tid = p.split("/")[0]
        # --- A: de79 / de103 idea
        if tid == "de79" and r["idea"] == DE79_IDEA_OLD:
            changes.append((p, "idea", r["idea"], DE79_IDEA_NEW, "A_de79"))
            r["idea"] = DE79_IDEA_NEW
        if tid == "de103" and r["idea"] == DE103_IDEA_OLD:
            changes.append((p, "idea", r["idea"], DE103_IDEA_NEW, "A_de103"))
            r["idea"] = DE103_IDEA_NEW
        # --- A: de71 agree stances
        if tid == "de71" and ("/largely_agree/" in p or "/completely_agree/" in p):
            for field, old, new in DE71_PAIRS:
                if field == "words":
                    nw = [w.replace(old, new) for w in r["words"]]
                    if nw != r["words"]:
                        changes.append((p, "words", r["words"], nw, "A_de71"))
                        r["words"] = nw
                elif old in r[field]:
                    nv = r[field].replace(old, new)
                    changes.append((p, field, r[field], nv, "A_de71"))
                    r[field] = nv
        # --- E: structure collapse repairs
        for old, new in STRUCT_FIXES:
            if old in r["structure"]:
                nv = r["structure"].replace(old, new)
                changes.append((p, "structure", r["structure"], nv,
                                "E_structure"))
                r["structure"] = nv
        # --- E: cue fragments
        new_words, touched = [], False
        for cue in r["words"]:
            cat = classify(cue, r["en"])
            if cat is None:
                new_words.append(cue); continue
            rep = regenerate(cue, r["en"], cat)
            for _ in range(3):  # extension may expose next cut (of -> to)
                if not rep:
                    break
                cat2 = classify(rep, r["en"])
                if cat2 is None or cat2 == "manual":
                    break
                rep2 = regenerate(rep, r["en"], cat2)
                if not rep2 or rep2 == rep:
                    break
                rep = rep2
            if rep and len(cue_tokens(rep)) >= 10:
                # cap whole-clause length: keep suffix from last frame verb
                words_rep = rep.split()
                for j in range(len(words_rep) - 1, 0, -1):
                    if words_rep[j].lower().strip(",") in FRAME_VERB | TRANS_END | VERB_TO:
                        cand = " ".join(words_rep[j:])
                        if 3 <= len(cue_tokens(cand)) < 10:
                            rep = cand
                        break
            if rep == cue:
                new_words.append(cue); continue
            if rep is not None and rep.lower() not in r["en"].lower():
                errors.append((p, cue, rep, r["en"]))
                new_words.append(cue); continue
            touched = True
            changes.append((p, "words", cue, rep, f"E_cue_{cat}"))
            if rep:
                new_words.append(rep)
        if touched:
            ordered = sort_cues(new_words, r["en"])
            if not ordered:
                errors.append((p, r["words"], "EMPTY", r["en"]))
            else:
                r["words"] = ordered
    return changes, errors

# -------------------------------------------------------------- detectors
def cue_detectors(data):
    cats = {}
    for p, topic, r in records(data):
        for cue in r["words"]:
            cat = classify(cue, r["en"])
            if cat:
                cats.setdefault(cat, []).append((p, cue))
    return cats

def structure_detectors(data):
    collapse_old = [old for old, _ in STRUCT_FIXES]
    hits, bad = [], []
    for p, topic, r in records(data):
        s = r["structure"]
        if any(old in s for old in collapse_old):
            hits.append(p)
        if PH not in s and "[tính từ bổ nghĩa]" not in s:
            bad.append((p, "no placeholder"))
        if "[nội dung] [nội dung]" in s or s.strip() == r["en"].strip():
            bad.append((p, "adjacent placeholder / verbatim EN"))
    return hits, bad

def touched_cue_check(data, touched_paths):
    bad = []
    for p, topic, r in records(data):
        if p not in touched_paths:
            continue
        idx = [r["en"].lower().find(c.lower()) for c in r["words"]]
        if any(i < 0 for i in idx):
            bad.append((p, "cue not verbatim", r["words"]))
        if idx != sorted(idx):
            bad.append((p, "cue order", r["words"]))
        spans = sorted((i, i + len(c)) for i, c in zip(idx, r["words"]))
        if any(spans[i][1] > spans[i+1][0] for i in range(len(spans)-1)):
            bad.append((p, "cue overlap", r["words"]))
        if not r["words"]:
            bad.append((p, "empty words", []))
    return bad

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    data = json.loads(SRC.read_text(encoding="utf-8"))
    before_a = a_detectors(data)
    before_cue = cue_detectors(data)
    before_struct, before_bad = structure_detectors(data)
    work = copy.deepcopy(data)
    changes, errors = transform(work)
    after_a = a_detectors(work)
    after_cue = cue_detectors(work)
    after_struct, after_bad = structure_detectors(work)
    touched = {c[0] for c in changes if c[1] == "words"}
    bad_cues = touched_cue_check(work, touched)

    from collections import Counter
    print("=== changes by category ===")
    for k, v in sorted(Counter(c[4] for c in changes).items()):
        print(f"  {k}: {v}")
    print("=== changes by field ===")
    for k, v in sorted(Counter(c[1] for c in changes).items()):
        print(f"  {k}: {v}")
    sync = sum(1 for c in changes if c[1] in {"en","vi","title","label"})
    aux = sum(1 for c in changes if c[1] in {"idea","words","structure"})
    print(f"sync slots (en/vi/title/label): {sync}; aux slots "
          f"(idea/words/structure): {aux}; total changes: {len(changes)}; "
          f"touched records: {len({c[0] for c in changes})}")
    print("=== A detectors before -> after ===")
    for k in before_a:
        print(f"  {k}: {len(before_a[k])} -> {len(after_a[k])} "
              f"{after_a[k][:5]}")
    print("=== cue fragment detectors before -> after ===")
    for k in sorted(set(before_cue) | set(after_cue)):
        print(f"  {k}: {len(before_cue.get(k, []))} -> "
              f"{len(after_cue.get(k, []))}")
        for p, cue in after_cue.get(k, [])[:10]:
            print(f"    residual {p} | {cue}")
    print(f"=== structure collapse detector: {len(before_struct)} -> "
          f"{len(after_struct)}; structure sanity bad: "
          f"{len(before_bad)} -> {len(after_bad)} {after_bad[:5]}")
    print(f"touched-cue verbatim/order/overlap bad: {len(bad_cues)} "
          f"{bad_cues[:10]}")
    print(f"errors (replacement not verbatim / empty): {len(errors)}")
    for e in errors[:30]:
        print("  ERR", e)
    if args.verbose:
        print("=== all changes ===")
        for p, f, old, new, cat in changes:
            print(f"{cat} {p} {f}: {old!r} -> {new!r}")
    if errors or bad_cues or after_bad:
        print("REFUSING to write: errors present", file=sys.stderr)
        return 1
    if args.dry_run:
        print("dry-run: no write")
        return 0
    if changes:
        SRC.write_text(json.dumps(work, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        print(f"wrote {SRC}")
    else:
        print("no changes (idempotent no-op)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
