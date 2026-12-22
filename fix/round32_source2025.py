#!/usr/bin/env python3
"""Round 32 fixer — SOURCE 2025 only (2025.json). Owner confirmed 2026-12-21.

Scope (no commit/push/overlay/JS; integrator syncs overlay/academic):
A blocking clusters de47,48,12,20,37,63,78,80,89,104,105,108,
  de10/47/56 general (unmarked generic) examples, de25,26,56,81,90,
  111, de19 senior (overlay-only in learner text; source checked),
  plus corpus intro1 scan: attribution lost (some people believe ->
  fact/is said/it is argued/sometimes/common), modal weakening
  (should -> may/can/would/prefer/favoured), degree weakening
  (often/much/can/usually weakening main/most/best/will/only),
  added all/unrestricted/personal/everyone scope. Intro1 is fixed
  against the question, using Tab1 paraphrases/pitfalls in the
  overlay (academic-v2.json, read-only evidence) where they preserve
  attribution/degree/scope. Body heads (b1s1/b2s1, all routes) are
  made to sustain the stance degree/comparative/most/best/will and
  the question scope; VI, idea, words and structure are synced.
E alt/primary cues, STRICT: a cue must be a complete collocation
  (NP/PP/VP/gerund-VP), preferably <=6 tokens, with no finite-clause
  fragment, no subject+verb missing its complement, no dangling
  participle/adjective, no wrong-subject attachment and no single
  verb (single-token cues are expanded too). Every 2025 cue failing
  the strict detector is regenerated as a verbatim complete
  collocation from its EN sentence. Named: de47 corridor built,
  de54 allow businesses, de95 guarantee any one (+ wrong-sentence
  ideas), de52 limitation titles + cut-short structures,
  de59 help learners / shelves determined.
Detectors are printed before/after. Idempotent exact-value edits;
a second run reports zero changes. No commit/push.
"""
import argparse, copy, json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"
PH = "[nội dung]"

def records(data):
    out = []
    def walk(o, p, topic, stance):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, topic, stance, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}", topic,
                         k if p.count("/") == 1 else stance)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]", topic, stance)
    for tid, t in data.items():
        walk(t, tid, t, None)
    return out

# ---------------------------------------------------------------- lexicon
TOK = re.compile(r"[A-Za-zÀ-ÿ]+(?:['’\-][A-Za-zÀ-ÿ]+)*|\d+(?:\.\d+)?")
def toks(s):
    return [m.group() for m in TOK.finditer(s)]
def low(s):
    return [t.lower() for t in toks(s)]
DET = set("a an the this that these those their its his her our your my each every any some no another other one two three more less most least all both either neither such same own first second third last next certain several many much few little enough".split())
PREP = set("of to for with without in on at by from into over under about against between through during before after as than towards toward among within across beyond near around despite until since per via upon onto off out up down behind beside beneath alongside throughout".split())
CONJ = set("and or but nor yet so".split())
CLAUSE = set("whether which who whom whose where when while because although though if unless whereas wherever whenever".split())
MODAL = set("can could may might must should would will cannot shall ought".split())
AUX = set("is are was were be been being has have had does did do am".split())
PRON = set("i you he she it we they me him her us them one ones someone anyone everyone nobody somebody anybody everybody this that these those who what".split())
ADV = set("very so rather instead also even just still already now then often usually generally sometimes rarely never always frequently regularly increasingly gradually eventually ultimately finally however nevertheless moreover furthermore meanwhile otherwise consequently therefore thus hence instead particularly especially mainly largely mostly fully entirely completely clearly certainly undoubtedly admittedly more importantly first secondly finally overall today nowadays currently recently".split())
FUNC = DET | PREP | CONJ | CLAUSE | MODAL | AUX | PRON | ADV | {"not","no","yes","there","here","how","why","what","when","where","which","who","whom","whose","whether","that","as","than","then","so","such","same","own","very","too","quite","rather","instead","also","even","just","still","already","now","often","usually","generally","sometimes","rarely","never","always"}
VERBS = set("""accept access achieve act add address adopt affect afford agree allow announce answer appear apply argue arise arrange ask assess assume attract avoid base become begin believe belong benefit block boost borrow break bring build buy call carry catch cause challenge change check choose claim close collect combine come commit communicate compare compete complain complete concentrate conclude conduct consider consist consult consume contain continue contribute control convert cook copy correct cost count cover create cut decide decline decrease define delay deliver demand depend describe design destroy develop die differ discover discuss displace display distinguish distribute divide do document dominate draw drive drop earn eat educate elect employ enable encourage end engage enhance enjoy ensure enter entertain equip establish estimate examine exceed exchange exclude exercise exist expand expect explain explore expose express extend face facilitate fail fall favour favor feel fight fill find finish fit focus follow force forget form fund gain gather generate get give go govern grant grow guarantee guard guide happen harm have head help hide hold hope identify ignore imagine improve include increase indicate influence inform insist inspire install intend interact interpret interrupt introduce invent invest invite involve issue join judge keep kill know lack last laugh launch lead learn leave lend let lie limit link listen live look lose love lower maintain make manage manufacture matter mean measure meet mention miss mix monitor move need neglect negotiate note notice obtain occur offer omit open operate oppose organise organize overcome owe own participate pass pay perform permit persuade picture place plan play please pose possess practise practice predict prefer prepare present preserve prevent produce promote protect prove provide publish pull punish purchase pursue push put qualify question raise reach read realise realize receive recognise recognize recommend record recover reduce refer reflect refuse regard register regulate reject rely remain remember remove rent repair repeat replace reply report represent require research resemble resist resolve respond rest restrict result retain retire return reveal review reward ride rise risk run satisfy save say see seek seem select sell send serve set settle share shift show sign simplify sit solve sort spend stand start state stay stop store strengthen stress strip structure struggle study submit succeed suffer suggest suit supply support suppose survive switch take talk teach tell tend test think threaten throw tie touch train transfer transform translate treat try turn understand undertake undo unite update use utilise utilize value vary view visit voice wait walk want warn waste watch wear welcome widen win wish withdraw wonder work worry write yield disagree master allocate portray deter attend interpret preserve prolong reinforce deepen widen broaden narrow strengthen weaken shorten lengthen heighten lessen worsen improve enhance enrich impoverish empower enable disable facilitate hinder obstruct undermine sustain maintain retain obtain acquire possess own belong consist comprise constitute represent signify indicate demonstrate illustrate reveal conceal expose display exhibit portray depict describe narrate recount summarise summarize analyse analyze evaluate assess appraise critique review examine inspect investigate explore probe scrutinise scrutinize redesign rethink rebuild reopen rewrite reread recheck retest reuse recycle redistribute reallocate reintroduce
""".split())
IRREG_PAST = set("became began bought brought built came chose did drew drove fell felt found gave went grew had heard held kept knew led left lent lost made meant met paid put ran read said saw sold sent set sat spent spoke stood taught thought told took understood went wore won wrote arose bore beat bent bound bred brought caught dealt dug fed fought fled forgot froze got hid hit hung hurt laid led lit rang rose shook shot shut slept slid spoke stole stuck struck swore swept swam swung tore threw woke wore withdrew".split())
NOUN_ING = set("thinking training funding spending learning teaching shopping marketing advertising packaging housing building meeting setting living working ageing aging reading writing speaking listening viewing studying travelling traveling cooking cleaning washing dressing swimming running cycling driving parking smoking drinking eating sleeping testing planning pricing staffing funding recycling handling processing manufacturing engineering nursing caring counselling counseling tutoring coaching mentoring volunteering sightseeing breastfeeding homeschooling understanding scheduling trading computing".split())
ADJ = set("able absent absolute academic accessible accurate active actual additional adequate advanced affordable afraid alive alone alternative ambitious anxious appropriate artificial available average aware basic beneficial better big biological broad capable careful central certain cheap chemical civil clear clinical close commercial common comparable complete complex compulsory concerned conscious considerable consistent constant contemporary content convenient conventional correct costly creative critical cultural current daily dangerous dear deep definite deliberate democratic dependent desirable detailed different difficult direct disadvantaged distant distinct diverse domestic dominant due early easy economic educational effective efficient elderly electronic eligible emotional employed empty entire environmental equal essential ethical eventual evident exact excessive existing expensive experienced external extreme fair familiar famous far fashionable feasible federal female fertile few financial fine firm first fiscal fit fixed flexible foreign formal former free frequent fresh friendly full fundamental further general genuine global good gradual great green happy hard harmful healthy heavy high historical honest huge human ideal illegal immediate immense important impossible impressive independent individual industrial inevitable informal inherent initial inner innocent innovative instant insufficient intact intellectual intelligent intense internal international intimate involved joint just keen key known large last late latter lawful leading legal legitimate leisure likely limited liquid literary little live local lonely long loose loud low loyal main major male manual many marked married massive maximum medical mental mere mild minimum minor mobile modern modest moral more most multiple mutual narrow national native natural near necessary negative nervous net new next nice noble normal notable nuclear numerous obvious occasional odd official old online only open opposite ordinary organic other overall own painful pale parallel parental partial particular past patient peaceful peculiar perfect permanent personal physical plain pleasant plenty political poor popular positive possible potential powerful practical precise pregnant present previous primary principal private probable professional profitable profound prominent proper proposed protective proud psychological public pure qualified quick quiet rapid rare rather raw ready real reasonable recent reciprocal reduced regular relative relevant reliable religious reluctant remarkable remote renewable repeated representative required resident resistant responsible restricted rich right rigid ripe risky robust rough round routine royal rude rural sad safe same scarce scientific secondary secure seeming senior sensitive separate serious severe sexual shallow sharp sheer short significant silent similar simple single skilled slight slim slow small smart smooth social soft solar sole solid sorry sound spare special specific stable standard steady steep sterile still strange strict strong structural stubborn stupid subject subsequent substantial successful sudden sufficient suitable super sure surprising sweet symbolic systematic talented tall technical temporary tender tense terrible thick thin thorough thoughtful tight tiny tired tolerant total tough traditional tragic transparent tremendous typical ugly ultimate unable unaware uncertain uncomfortable unconscious underground unemployed unfair uniform unique universal unknown unlikely unnecessary unusual upper urban urgent useful usual vacant vague valid valuable varied various vast verbal vertical very viable vicious violent virtual visible vital vivid vocal voluntary vulnerable warm weak wealthy weird welcome wet whole wide wild willing wise wonderful wooden working worried worse worst worth worthy young".split())
ADJ_SUF = ("ous","ive","able","ible","ful","less","ical","ic","al","ary","ory","ent","ant","ese","ish")
NOUN_SUF = ("tion","sion","ness","ment","ity","ance","ence","ship","hood","dom","ism","age","ure","ist","ers","or","er","ee","cy","ry","ty","my","gy","phy","sis","xis")
SUBCAT = set("allow help enable encourage require force let make ask teach train prepare lead cause permit persuade invite expect want need get have keep leave find consider regard view see hear watch feel notice".split())
GENERIC = {"for example","for instance","in conclusion","to conclude","in summary","to sum up","more importantly","above all","overall","critics","supporters","structured","originals","essential","lifespan","intelligence","homeschooling","apprenticeship","accessibility","consequences","advertising","education","technology","communication","government","governments","people","students","children","society","development","information","experience","knowledge","research","training","funding","spending","learning","teaching","health","work","life","time","money","water","food","sport","sports","art","music","news","travel","tourism","crime","prison","school","schools","university","universities","business","businesses","companies","workers","parents","teachers","leaders","countries","cities","families","individuals","citizens","consumers","patients","residents","visitors","customers","employees","employers","scientists","artists","farmers","drivers","cyclists","teenagers","adults","women","men","girls","boys","animals","plants","species","books","films","games","cars","roads","homes","houses","jobs","skills","subjects","courses","services","products","goods","prices","costs","benefits","advantages","disadvantages","effects","results","problems","issues","reasons","ways","methods","measures","policies","laws","rules","rights","needs","choices","decisions","opinions","views","ideas","values","traditions","cultures","languages","history","future","world","country","city","town","home","family","person","people"}

def is_verb_base(w):
    return w in VERBS
def finite_form(w):
    if w in MODAL or w in AUX:
        return True
    if w in IRREG_PAST:
        return True
    if w.endswith("ies") and w[:-3]+"y" in VERBS:
        return True
    if w.endswith("es") and w[:-2] in VERBS:
        return True
    if w.endswith("s") and not w.endswith("ss") and w[:-1] in VERBS:
        return True
    return False
NOUN_NOT_ADJ = set("subject event object project product market assistant consultant applicant participant".split())
def is_adj(w):
    if w in NOUN_NOT_ADJ:
        return False
    return w in ADJ or (len(w)>5 and w.endswith(("ous","ive","able","ible","ful","less","ical","ary","ory")) and w not in VERBS)
def is_nounish(w):
    if w in FUNC or w in MODAL or w in AUX:
        return False
    if w in ADJ and not w.endswith(NOUN_SUF):
        return False
    return True
def stem(w):
    w=w.lower().strip("'’-")
    for suf in ("ing","edly","ed","es","s","ly","er","est"):
        if len(w)>len(suf)+3 and w.endswith(suf):
            return w[:-len(suf)]
    return w

def next_tok(cue, en):
    i=en.lower().find(cue.lower())
    if i<0: return ""
    rest=toks(en[i+len(cue):])
    return rest[0].lower() if rest else ""
def prev_tok(cue, en):
    i=en.lower().find(cue.lower())
    if i<0: return ""
    before=toks(en[:i])
    return before[-1].lower() if before else ""

INTRANS = set("continue continues remain remains depend depends matter matters exist exists occur occurs fail fails change changes rise rises fall falls grow grows decline declines increase increases decrease decreases improve improves worsen worsens happen happens seem seems appear appears become becomes stay stays live lives work works study learn teach play travel arrive arrives leave leaves come comes go goes die dies survive survives compete competes participate participates succeed succeeds qualify qualifies graduate graduates apply applies resign resigns retire retires spend spends save saves invest invests borrow borrows lend lends owe owes pay pays trade trades".split())
PERSON = set("donors voters campaigns people person students student children child learners learner businesses business artists artist researchers researcher workers worker parents parent teachers teacher leaders leader citizens citizen consumers consumer patients patient residents resident visitors visitor customers customer employees employee employers employer schools school universities university companies company governments government authorities authority families family individuals individual men women girls boys adults adult teenagers teenager users user readers reader viewers viewer listeners listener speakers speaker writers writer drivers driver cyclists cyclist farmers farmer scientists scientist patients patients clients client members member owners owner managers manager officials official residents residents communities community societies society organisations organizations organisation organization firms firm households household applicants applicant candidates candidate graduates graduate pupils pupil".split())
TRANS = set("target mishandle allow help enable encourage require force let make ask teach train prepare lead cause permit persuade invite expect guarantee offset replace substitute remove reduce increase improve support affect influence determine reflect represent involve include contain offer produce generate cause prevent promote protect provide create develop build buy sell use utilise utilize spend save invest borrow lend pay trade exchange divide combine separate connect link attach switch change convert transform adapt modify alter revise edit correct check inspect review investigate experience direct improve upgrade allow enable require encourage achieve access address adopt afford announce answer apply arrange assess assume attract avoid base believe benefit block boost break bring carry catch challenge choose claim close collect communicate compare complete concentrate conclude conduct consider consult consume control cook copy count cover cut decide define delay deliver demand describe design destroy discover discuss displace display distinguish distribute document dominate draw drive drop earn educate elect employ enjoy ensure enter entertain equip establish estimate examine exceed exchange exclude exercise expand explain explore expose express extend face facilitate favour favor fight fill find finish fit focus follow forget form fund gain gather get give govern grant guard guide harm have head hide hold identify ignore imagine indicate inform insist inspire install intend interpret interrupt introduce invent involve issue judge keep kill know lack launch leave lend let limit link listen lose love lower maintain manage manufacture mean measure meet mention miss mix monitor move need neglect negotiate note notice obtain occur offer omit open operate oppose organise organize overcome owe own pass perform permit persuade picture place plan play please pose possess practise practice predict prefer prepare present preserve prevent produce promote protect prove provide publish pull punish purchase pursue push put qualify question raise reach read realise realize receive recognise recognize recommend record recover refer reflect refuse regard register regulate reject rely remember remove rent repair repeat replace reply report represent require research resemble resist resolve respond restrict retain return reveal review reward ride risk run satisfy say see seek select sell send serve set settle share shift show sign simplify solve sort stand start state stop store strengthen stress strip structure struggle study submit suffer suggest suit supply suppose switch take talk teach tell test think threaten throw tie touch train transfer transform translate treat try turn understand undertake undo unite update use value view visit voice wait walk want warn waste watch wear welcome widen win wish withdraw wonder work worry write yield".split())

def classify(cue, en):
    """Strict detector. Return category or None (complete collocation)."""
    t=low(cue)
    if not t:
        return "empty"
    if cue.lower() not in en.lower():
        return "not_verbatim"
    if len(t)>6:
        return "too_long_gt6"
    if len(t)==1:
        return "single_token"
    if cue.strip().lower() in GENERIC:
        return "generic_cue"
    nxt=next_tok(cue,en); prv=prev_tok(cue,en)
    for i,w in enumerate(t):
        if w in CLAUSE:
            return "clause_marker"
        if w=="that" and i>0:
            # relative that: noun + that + subject/modal/verb
            if i+1<len(t) and (t[i+1] in PRON|MODAL|AUX or is_verb_base(t[i+1])):
                return "relative_that"
            if i+2<len(t) and t[i+1] not in DET and not is_adj(t[i+1]) and (t[i+2] in MODAL|AUX or is_verb_base(t[i+2]) or finite_form(t[i+2])):
                return "relative_that"
    if t[0] in ("whether","which","who","whom","where","when","how","why","what"):
        return "wh_clause"
    if t[-1] in (PREP-{"down","off","out","up"})|CONJ|MODAL|AUX|{"to","that","than","as","one","any","some","very","too","so","such","own","same","other","each","every"} and not (t[-1]=="on" and any(w in ("switch","move","pass","carry","go","come","keep","put","turn","take","bring","hold","get","set","work","live","play","focus") for w in t)):
        return "ends_function"
    if t[-1] in DET and t[-1] not in ("more","less","most","least","all","both"):
        return "ends_function"
    # finite verb with subject before it
    for i,w in enumerate(t):
        if i==0:
            continue
        prev=t[i-1]
        if prev in DET|PREP|CONJ|{"to","this","that","these","those"}:
            continue
        if w in AMBIG_NOUN|NOUN_PLURAL and i==len(t)-1 and (is_adj(prev) or "-" in prev or is_head_noun(prev)):
            continue
        finite=False
        if w in MODAL or w in AUX:
            finite=True
        elif w in IRREG_PAST:
            # noun + past participle (decisions made abroad) is a
            # reduced relative, not a finite clause
            if i<len(t)-1 and t[i+1] in DET|PRON:
                finite=True
            elif prev in PRON:
                finite=True
        elif finite_form(w) and (i<len(t)-1 or w in INTRANS) and not (i<len(t)-1 and t[i+1] in PREP):
            # verb+s before object/prep/adverb, or intransitive at end;
            # noun-plural heads at end (core studies) pass
            if not ((is_adj(prev) or prev in ("and","or")) and i==len(t)-1 and w in AMBIG_NOUN|NOUN_PLURAL):
                finite=True
        elif w.endswith("ed") and w not in ("need","indeed") and stem(w) in VERBS or (w.endswith("ed") and w[:-2] in VERBS):
            if i<len(t)-1 and t[i+1] not in PREP|CONJ and not (is_nounish(t[i+1]) and i+1==len(t)-1):
                finite=True
            elif i==len(t)-1 and w in ("failed","changed","rose","fell","grew","declined","increased","decreased","improved","worsened","happened","remained","continued","depended","mattered","existed","occurred","succeeded","competed","participated","graduated","retired","resigned","died","survived","arrived","left","came","went"):
                finite=True
        elif is_verb_base(w) and prev not in MODAL|AUX and not is_adj(prev) and prev not in ("larger","greater","smaller","higher","lower","better","worse","more","less","further","closer","stronger","weaker","longer","shorter","wider","narrower","deeper","richer","poorer","older","younger","newer","earlier","later") and w not in ("use","work","change","study","play","travel","increase","decrease","support","control","access","research","practice","exercise","experience","influence","impact","cost","demand","supply","trade","waste","lack","need","help","care","love","hate","hope","wish","fear","trust","respect","value","interest","concern","benefit","profit","loss","gain","risk","harm","damage","pressure","stress","focus","emphasis"):
            if i<len(t)-1:
                # base verb after subject, before object/complement;
                # noun-modifier + noun head compounds pass when the
                # following word is a noun head and w is a noun too
                if t[i+1] in DET|PREP|PRON|ADV or is_adj(t[i+1]) or t[i+1] in PERSON:
                    finite=True
                elif w in SUBCAT|INTRANS:
                    finite=True
            elif w in INTRANS or prev in PRON:
                finite=True
        if finite:
            if t[0] in MODAL|AUX:
                continue
            if is_verb_base(t[0]) or t[0].endswith("ing"):
                continue
            if prv in ("and","or"):
                return "wrong_subject_attachment"
            return "finite_clause_fragment"
    if len(t)>=2 and finite_form(t[-1]) and stem(t[-1]) in TRANS and t[0] not in MODAL|AUX|PREP and not is_verb_base(t[0]) and not (t[-1] in AMBIG_NOUN|NOUN_PLURAL and (is_adj(t[-2]) or "-" in t[-2] or t[-2] in DET|{"and","or","of"})):
        return "finite_clause_fragment"
    if len(t)>=3 and t[-1] in INTRANS and is_verb_base(t[-1]) and t[-2].endswith("s") and t[-2] not in DET and t[0] not in MODAL|AUX|PREP and not is_verb_base(t[0]):
        return "finite_clause_fragment"
    if t[0] in AUX and not (len(t)>2 and t[1]=="not" and (is_verb_base(t[2]) or (t[2] in ADV and len(t)>3 and is_verb_base(t[3])))) and not (t[0] in ("have","has","do","does") and len(t)>1 and t[1] not in AUX) and not (t[0]=="be" and len(t)>1 and t[1] in PREP):
        return "starts_aux_fragment"
    if finite_form(t[0]) and t[0] not in MODAL|AUX and not (t[0] in AMBIG_NOUN|NOUN_PLURAL and len(t)>1 and t[1] in PREP):
        return "finite_verb_start"
    if t[0] in IRREG_PAST:
        return "finite_verb_start"
    # ends with transitive verb missing object (modal/adverb + verb,
    # subject + verb handled above; to-infinitives are complete)
    last=t[-1]
    if (is_verb_base(last) or finite_form(last)) and last in TRANS:
        if t[-2] in MODAL|AUX|ADV or (len(t)>=2 and t[-2]=="not"):
            return "ends_verb_missing_complement"
        if len(t)>=3 and t[-3] in MODAL|AUX and t[-2] in ADV:
            return "ends_verb_missing_complement"
    # subcategorised verb + person object, complement omitted
    for i,w in enumerate(t):
        if w in SUBCAT and (i==0 or t[i-1] in MODAL|AUX|ADV or w in ("allow","help","enable","force","let")):
            rest=t[i+1:]
            if rest and rest[-1] in PERSON|PRON and \
               all(x not in PREP|{"to"} and not is_verb_base(x)
                   and not x.endswith("ing") and not is_adj(x) for x in rest) and \
               (nxt in ("to","and","or","for") or is_verb_base(nxt)):
                return "verb_object_missing_complement"
    # dangling participle / adjective predicate
    if last.endswith("ed") and last not in ("need","indeed"):
        if t[-2] in ADV:
            return "dangling_participle_adjective"
        if is_verb_base(t[-2]) and t[-2] in ("feel","become","remain","stay","seem","appear","get","grow","look","sound"):
            pass  # VP + adjective complement is complete
        elif not is_adj(t[-2]) and t[-2] not in DET:
            # noun + participle with its complement cut off
            if nxt in PREP|{"to","that","where","when"} or len(t)>=3:
                return "dangling_participle"
    if last in ("built","made","given","taken","chosen","written","shown","known","seen","done","held","kept","left","sent","brought","taught","bought","sold","paid","met","set","put","cut","hit","won","lost","found","told","thought","brought") and not is_adj(t[-2]) and t[-2] not in DET and nxt in PREP|{"to","that","where","when","by","for"}:
        return "dangling_participle"
    if last.endswith("ing") and last not in NOUN_ING:
        if t[-2] not in DET and not is_adj(t[-2]):
            return "dangling_participle"
    if is_adj(last):
        if not any(w in ("make","find","keep","leave","render","become","remain","stay","feel","seem","appear","grow","get") for w in t):
            if t[-2] in ADV|{"more","less","most","least","very","too","so","rather","quite"} or t[0] in ADV:
                return "dangling_adjective"
            if len(t)==2 and t[0] in ADV:
                return "dangling_adjective"
    if t[0].endswith("ed") and t[0] not in ("need","indeed","seed","speed","breed") and len(t)>1 and t[1] in PREP|{"by"}:
        return "dangling_participle_start"
    if t[0].endswith("ing") and t[0] not in NOUN_ING and "and" not in t and "or" not in t and nxt in ("and","or"):
        # object coordination cut: comparing a X and a Y
        after=toks(en[en.lower().find(cue.lower())+len(cue):])
        if len(after)>1 and after[1].lower() in DET|{"a","an","the"}:
            return "incomplete_coordination"
    # subject (person/plural noun) + base verb, no earlier verb: finite clause
    if not is_verb_base(t[0]) and not t[0].endswith("ing") and t[0] not in MODAL|AUX:
        for i,w in enumerate(t):
            if i>=1 and is_verb_base(w) and w in TRANS|INTRANS|{"lack","need","promise","change"} \
               and (t[i-1] in NOUN_PLURAL or (t[i-1].endswith("s") and t[i-1] not in DET)) \
               and t[i-1] not in DET|PREP|CONJ and not is_adj(t[i-1]) \
               and not any(is_verb_base(x) or x in MODAL|AUX for x in t[:i]):
                return "finite_clause_fragment"
    if not is_verb_base(t[0]) and not t[0].endswith("ing") and t[0] not in MODAL|AUX|PREP:
        for i,w in enumerate(t):
            if i>=1 and is_verb_base(w) and w in TRANS|INTRANS and w not in AMBIG_NOUN \
               and is_head_noun(t[i-1]) and t[i-1] not in DET|PREP \
               and not any(is_verb_base(x) or x in MODAL|AUX for x in t[:i]):
                return "finite_clause_fragment"
    if is_adj(t[0]) and len(t)>=3 and t[1] in PERSON and is_verb_base(t[2]) and t[2] not in AMBIG_NOUN:
        return "finite_clause_fragment"
    if is_adj(t[-1]) and t[-2] in DET:
        return "dangling_adjective"
    if finite_form(t[0]) and t[0] not in NOUN_PLURAL|AMBIG_NOUN and prv in ("who","that","which") :
        return "finite_verb_start"
    if all(w in ADV|{"more","most","in","for","example","instance","conclusion","summary"} for w in t):
        return "generic_cue"
    if t[0] in PRON and len(t)<=3 and any(is_verb_base(w) or finite_form(w) for w in t[1:]):
        return "finite_clause_fragment"
    return None

def cue_detectors(data):
    cats={}
    for p,topic,stance,r in records(data):
        for cue in r["words"]:
            cat=classify(cue,r["en"])
            if cat:
                cats.setdefault(cat,[]).append((p,cue))
    return cats

# ------------------------------------------------------------- regeneration
MANUAL_CUE = {
 # named E
 "improved bus corridor built": "improved bus corridor",
 "Cross-border partnerships allow local businesses": "local businesses and artists",
 "guarantee any one": "cannot guarantee",
 "cannot guarantee any one": "cannot guarantee",
 "video recordings help learners": "help learners picture",
 "shelves determined where workers stood": "placement of looms and shelves",
 "guarantee lifespan": "guarantee lifespan",
 "sourced at lower cost": "lower cost",
}
# cannot guarantee is modal+transitive verb missing object -> override below
MANUAL_CUE["guarantee any one"] = "any one person's lifespan"
MANUAL_CUE["cannot guarantee any one"] = "any one person's lifespan"

AMBIG_NOUN = set("lives past record records amount access process project subject object market design plan form state rate level degree number part point case fact way time life group change use work study play travel increase decrease support control access research practice exercise experience influence impact cost demand supply trade waste lack need help care value interest concern benefit risk harm damage pressure stress focus claim report result effect process project subject object market design plan form state rate level degree amount number part point case fact way time life group game games school subject subjects course courses class classes lesson lessons question questions answer answers problem problems issue issues reason reasons method methods measure measures policy policies law laws rule rules right rights choice choices decision decisions opinion opinions view views idea ideas value values tradition traditions culture cultures language languages history future world country city town home family person people student students child children parent parents teacher teachers leader leaders worker workers business businesses company companies government governments authority authorities community communities society societies organisation organisations organization organizations firm firms household households applicant applicants candidate candidates graduate graduates pupil pupils user users reader readers viewer viewers listener listeners speaker speakers writer writers driver drivers cyclist cyclists farmer farmers scientist scientists patient patients client clients member members owner owners manager managers official officials resident residents visitor visitors customer customers employee employees employer employers artist artists consumer consumers citizen citizens individual individuals adult adults teenager teenagers girl girls boy boys woman women man men animal animals plant plants species book books film films car cars road roads house houses job jobs skill skills service services product products good goods price prices cost costs benefit benefits advantage advantages disadvantage disadvantages effect effects result results problem problems issue issues reason reasons way ways method methods measure measures policy policies law laws rule rules right rights need needs choice choices decision decisions opinion opinions view views idea ideas tradition traditions culture cultures language languages".split())
NOUN_PLURAL = set("links risks causes studies decisions pressures claims changes increases decreases effects results benefits advantages disadvantages costs prices goods services products subjects courses lessons questions answers problems issues reasons methods measures policies laws rules rights needs choices opinions views ideas values traditions cultures languages skills jobs homes houses roads cars films books games species plants animals boys girls men women adults teenagers children students parents teachers leaders workers businesses companies governments authorities families individuals citizens consumers patients residents visitors customers employees employers artists farmers scientists drivers cyclists writers speakers listeners viewers readers users pupils graduates candidates applicants households firms organisations organizations societies communities members owners managers officials clients".split())
def is_head_noun(w):
    if w in FUNC or w in ADV or w in MODAL or w in AUX:
        return False
    if w.endswith("ly"):
        return False
    if w in AMBIG_NOUN or w in NOUN_PLURAL:
        return True
    if is_adj(w) or w in ("younger","older","larger","greater","smaller","higher","lower","better","worse","further","closer","stronger","weaker","longer","shorter","wider","narrower","deeper","richer","poorer","newer","earlier","later","fewer","more","less","most","least"):
        return False
    if w.endswith("ing") and w not in NOUN_ING:
        return False
    if w.endswith("ed"):
        return False
    if finite_form(w):
        return False
    if is_verb_base(w):
        return False
    return True
def is_modifier(w):
    if is_adj(w):
        return True
    if w.endswith(("ing","ed")):
        return True
    if is_head_noun(w):
        return True
    if "-" in w:
        return True
    return False
def parse_np(t, i=0):
    """Return end index of NP starting at i, or None."""
    n=len(t); j=i
    if j<n and t[j] in DET|{"a","an","the"}:
        j+=1
    start=j
    # modifiers + head: consume modifier run, last must be head noun
    k=j
    while k<n and (is_modifier(t[k]) or t[k].endswith(("'s","’s")) or t[k] in ("one","two","three","four","five","six","seven","eight","nine","ten")) and t[k] not in PREP|CONJ|MODAL|AUX|CLAUSE:
        k+=1
        if k-start>5:
            break
    # adjective coordination sharing a head: valuable social and physical skills
    if k<n and t[k] in ("and","or") and k+2<n and is_adj(t[k+1]) and is_head_noun(t[k+2]) and k>start:
        return k+3
    # try longest head position
    for end in range(k, start, -1):
        if is_head_noun(t[end-1]):
            # optional PP
            if end<n and t[end] in PREP-{"as","than"}:
                pp=parse_np(t,end+1)
                if pp:
                    return pp
            # adjective coordination sharing a head noun
            if end<n and t[end] in ("and","or") and end+2<n and is_adj(t[end+1]) and is_head_noun(t[end+2]):
                return end+3
            # optional coordination
            if end<n and t[end] in ("and","or"):
                np2=parse_np(t,end+1)
                if np2:
                    return np2
            return end
    return None
def parse_vp(t, i=0):
    n=len(t); j=i
    if j<n and t[j] in MODAL:
        j+=1
    if j<n and t[j]=="not":
        j+=1
    while j<n and t[j] in ADV:
        j+=1
    if j>=n:
        return None
    v=t[j]
    if v.endswith("ing") and v not in NOUN_ING:
        j+=1
    elif is_verb_base(v) and v not in AMBIG_NOUN or (is_verb_base(v) and j>i):
        j+=1
    elif v=="be" and j+1<n and t[j+1] in PREP:
        j+=1
    else:
        return None
    # object NP / pronoun / adjective complement / PP / adverb / particle
    if j<n and t[j] in PRON:
        j+=1
    elif j<n and t[j] not in PREP|ADV|CONJ:
        np_end=parse_np(t,j)
        if np_end:
            j=np_end
        elif is_adj(t[j]) and v in ("make","find","keep","leave","render","become","remain","stay","feel","seem","appear","grow","get"):
            j+=1
    # bare-infinitive complement: help learners picture, let students choose
    if v in ("help","let","make","see","hear","watch","feel","notice") and j<n and is_verb_base(t[j]):
        j+=1
        if j<n and t[j] not in PREP|ADV|CONJ:
            np_end=parse_np(t,j)
            if np_end:
                j=np_end
    # to-infinitive complement
    if j+1<n and t[j]=="to" and is_verb_base(t[j+1]):
        j+=2
        if j<n and t[j] not in PREP|ADV|CONJ:
            np_end=parse_np(t,j)
            if np_end:
                j=np_end
    # PP / adverb / particle tail
    while j<n:
        if t[j] in PREP:
            if t[j] in ("down","off","out","up","on","away","back") and j==n-1:
                j+=1; break
            np_end=parse_np(t,j+1)
            if np_end:
                j=np_end; continue
            if j+1<n and t[j+1].endswith("ing"):
                j+=2
                if j<n and t[j] not in PREP|ADV|CONJ:
                    np_end=parse_np(t,j)
                    if np_end:
                        j=np_end
                continue
            break
        if t[j] in ADV or t[j] in ("down","off","out","up","on","away","back","together","apart","home","abroad","overseas","online","offline","instead","alone","first","well","early"):
            j+=1; continue
        if t[j] in ("and","or") and j+1<n and is_verb_base(t[j+1]):
            j+=2; continue
        break
    return j if j>i else None
def span_valid(span, en):
    t=low(span)
    if not (2<=len(t)<=6):
        return False
    if classify(span,en) is not None:
        return False
    if any(w in CLAUSE|{"that","whether","which","who","whom","whose","where","when","how","why","what"} for w in t):
        return False
    if t[0] in CONJ|DET|PRON and t[0] not in ("a","an","the","this","that","these","those","their","its","his","her","our","your","my","each","every","any","some","no","another","other","one","two","three","more","less","most","least","all","both","such","same","certain","several","many","much","few","little"):
        return False
    if any(ch in span for ch in ".!?"):
        return False
    if t[0] in ("since","than"):
        return False
    if t[-1] in ("seem","seems","appear","appears","become","becomes","remain","remains","ever","already","just","still","also","then","now","often","usually","generally","mainly","largely","fully","really","actually"):
        return False
    if t[-1].endswith("ier") and len(t[-1])>4:
        return False
    if t[-1].endswith("ed") and len(t)>=3 and not is_adj(t[-2]) and t[-2] not in DET:
        return False
    if is_adj(t[-1]) and t[-1] not in AMBIG_NOUN:
        return False
    if t[-1] in ("easier","harder","better","worse","greater","larger","smaller","higher","lower","stronger","weaker","longer","shorter","wider","narrower","deeper","richer","poorer","older","younger","newer","earlier","later","fewer","closer","further"):
        return False
    if t[0] in ("easier","harder","better","worse","greater","larger","smaller","higher","lower","stronger","weaker","longer","shorter","wider","narrower","deeper","richer","poorer","older","younger","newer","earlier","later","fewer","closer","further") and not (len(t)>1 and is_head_noun(t[1])):
        return False
    if is_adj(t[0]) and len(t)>1 and t[1] in PREP:
        return False
    if t[-1] in ADV and t[-1] not in ("down","off","out","up","on","away","back","together","apart","home","abroad","overseas","online","offline","instead","alone","first","well","early"):
        return False
    nxt=next_tok(span,en)
    if nxt and is_head_noun(nxt):
        # compound/NP cut short before its head noun (no punctuation break)
        i=en.lower().find(span.lower())
        after=en[i+len(span):] if i>=0 else ""
        if after[:1] in (" ","\t") and (is_modifier(t[-1]) or "-" in t[-1]):
            return False
    if nxt and is_head_noun(nxt) and (is_adj(t[-1]) or t[-1].endswith(("ing","ed")) or t[-1] in ("sports","pregnancy","institutional","academic","economic","political","social","cultural","natural","general","special","local","global","national","international","regional","urban","rural","central","modern","traditional","professional","commercial","industrial","environmental","educational","medical","legal","financial","physical","mental","emotional","psychological","personal","individual","collective","public","private","voluntary","compulsory","mandatory","optional","essential","necessary","sufficient","adequate","appropriate","relevant","significant","substantial","considerable","moderate","modest","severe","serious","minor","major")):
        return False
    if t[-1] in ("contribute","depend","rely","focus","concentrate","insist","persist","specialise","specialize","result","lead","refer","relate","respond","react","adapt","adjust","belong","consist","apply","appeal","object","subscribe","adhere","conform","comply","interfere","participate","collaborate","compete","cooperate","engage","invest","succeed","fail","qualify","graduate","arrive","depart","escape","recover","suffer","benefit","profit","differ","vary","range","stem","derive","originate","emerge","arise") and nxt in PREP:
        return False
    if t[0] in ("help","let","make","see","hear","watch","feel","notice") and len(t)>=3 and t[1] in PERSON and is_verb_base(t[2]):
        return True
    if t[0] in AMBIG_NOUN and is_verb_base(t[0]):
        prv=prev_tok(span,en)
        if prv in DET or is_adj(prv):
            return False
    # complete NP / PP / VP parse consuming every token
    if parse_np(t)==len(t):
        return True
    if t[0] in PREP and parse_np(t,1)==len(t) and len(t)>=3:
        return True
    if t[-1] in ("outside","inside","within","beyond","around","near","throughout","among","between","against","towards","toward"):
        return False
    if t[0]=="to" and parse_vp(t,1)==len(t):
        verbs=[w for w in t if is_verb_base(w)]
        if verbs and verbs[-1] in TRANS and not any(is_head_noun(w) for w in t[t.index(verbs[-1])+1:]):
            return False
        return True
    if parse_vp(t)==len(t):
        # transitive verb alone with adverb/modal is incomplete
        verbs=[w for w in t if is_verb_base(w)]
        if verbs and verbs[-1] in TRANS and not any(is_head_noun(w) for w in t[t.index(verbs[-1])+1:]):
            return False
        return True
    return False

def regenerate(cue, en, other_cues):
    if cue in MANUAL_CUE:
        rep=MANUAL_CUE[cue]
        if rep.lower() in en.lower() and span_valid(rep,en):
            return rep
    # token spans with offsets, not crossing clause punctuation
    ms=list(TOK.finditer(en))
    words=[m.group() for m in ms]
    wl=[w.lower() for w in words]
    cue_stems={stem(w) for w in low(cue) if w not in FUNC}
    cue_words={w for w in low(cue) if w not in FUNC}
    other_spans=[]
    for oc in other_cues:
        i=en.lower().find(oc.lower())
        if i>=0:
            other_spans.append((i,i+len(oc)))
    best=None
    for i in range(len(words)):
        for j in range(i+2, min(len(words),i+6)+1):
            span=en[ms[i].start():ms[j-1].end()]
            if any(ch in span for ch in ",;:()—–"):
                continue
            if span.lower()==cue.lower():
                continue
            if not span_valid(span,en):
                continue
            st=wl[i:j]
            # overlap with other cues in record: penalise heavily
            s0,s1=ms[i].start(),ms[j-1].end()
            overlap_other=any(s0<e and b<s1 for b,e in other_spans)
            overlap=sum(1 for w in st if stem(w) in cue_stems)
            exact=sum(1 for w in st if w in cue_words)
            content=sum(1 for w in st if w not in FUNC)
            score=0
            score+=overlap*16+exact*3+content*2
            if len(st) in (3,4):
                score+=4
            elif len(st)==2:
                score+=2
            elif len(st)==5:
                score+=1
            else:
                score-=2
            if st[0] in DET|PRON:
                score-=5
            if st[0] in PREP:
                score-=6
            if is_verb_base(st[0]) or st[0] in MODAL:
                score+=3
            if st[-1] in PRON|ADV:
                score-=3
            if any(w in GENERIC for w in st) and content<=2:
                score-=4
            if any(w in ("agree","disagree") for w in st) and not any(w in ("agree","disagree") for w in low(cue)):
                score-=20
            if overlap==0:
                score-=14
            if len(st)==2 and st[0] in DET|{"each","every","another","other","a","an","the","this","that","these","those","their","its","his","her","our","your","my"}:
                score-=16
            if len(st)==2 and content<=1:
                score-=6
            if st[0] in MODAL and len(st)==2:
                score-=6
            if overlap_other:
                score-=25
            # prefer spans inside / near the original cue
            ci=en.lower().find(cue.lower())
            if ci>=0:
                dist=abs(s0-ci)
                score-=min(dist//40,6)
                if s0>=ci and s1<=ci+len(cue):
                    score+=5
            cand=(score,-i,span)
            if best is None or cand>best:
                best=cand
    return best[2] if best else None

def sort_cues(cues, en):
    seen,out=set(),[]
    for c in cues:
        if c and c.lower() not in seen:
            seen.add(c.lower()); out.append(c)
    out=[c for c in out if not any(c!=d and c.lower() in d.lower() for d in out)]
    out=sorted(out,key=lambda c: en.lower().find(c.lower()))
    kept,spans=[],[]
    for c in out:
        i=en.lower().find(c.lower()); span=(i,i+len(c))
        if i<0 or any(span[0]<s[1] and s[0]<span[1] for s in spans):
            continue
        kept.append(c); spans.append(span)
    return kept

# ---------------------------------------------------------------- A fixes
# (topic, stances or None, old EN, new EN, new VI, words)
A_REPL = [
# de47
("de47",None,"Staging an international sporting event can benefit the host nation, although harmful consequences are also possible.",
 "Playing host to an international sporting event benefits the country concerned, some believe, while others point to possible harmful consequences.",
 "Đăng cai một sự kiện thể thao quốc tế mang lại lợi ích cho nước liên quan, một số người tin, trong khi những người khác chỉ ra những hậu quả có hại có thể xảy ra.",
 ["international sporting event","possible harmful consequences"]),
("de47",None,"Critics of hosting an international sporting event argue that its negative effects can be more significant than its benefits.",
 "Critics of hosting an international sporting event argue that it can have negative effects for the host country.",
 "Người phê phán việc đăng cai một sự kiện thể thao quốc tế cho rằng việc này có thể gây tác động tiêu cực cho nước chủ nhà.",
 ["international sporting event","negative effects"]),
("de47",None,"Supporters of hosting an international sporting event argue that it brings significant economic and cultural advantages to the host country.",
 "Supporters of hosting an international sporting event argue that it benefits the host country.",
 "Người ủng hộ đăng cai một sự kiện thể thao quốc tế cho rằng việc này mang lại lợi ích cho nước chủ nhà.",
 ["international sporting event","host country"]),
("de47",{"view_b_stronger"},"I believe that the negative effects of hosting an international sporting event often outweigh its benefits, especially for developing countries.",
 "I believe that the negative effects of hosting an international sporting event are more significant than its benefits.",
 "Tôi tin tác động tiêu cực của việc đăng cai một sự kiện thể thao quốc tế đáng kể hơn lợi ích của nó.",
 ["negative effects","international sporting event"]),
# de48
("de48",None,"Responsibility for diet and health may lie with individuals, or governments may be expected to make healthy food and ways of living accessible to all citizens.",
 "Health and diet are seen by some as individual responsibilities, whereas others expect governments to ensure access to healthy food and lifestyles.",
 "Một số người xem sức khỏe và chế độ ăn là trách nhiệm cá nhân, trong khi những người khác kỳ vọng chính phủ bảo đảm khả năng tiếp cận thực phẩm và lối sống lành mạnh.",
 ["individual responsibilities","access to healthy food"]),
("de48",None,"Supporters of individual responsibility for health argue that individuals should take primary responsibility for diet and lifestyle choices because these habits affect long-term health.",
 "Supporters of individual responsibility for health argue that individuals are responsible for their own health and diet because everyday habits affect long-term health.",
 "Người ủng hộ trách nhiệm cá nhân về sức khỏe cho rằng cá nhân chịu trách nhiệm về sức khỏe và chế độ ăn của chính mình vì thói quen hằng ngày ảnh hưởng đến sức khỏe lâu dài.",
 ["individual responsibility for health","long-term health"]),
# de12
("de12",None,"It is sometimes claimed that the primary function of advertising is to persuade consumers to purchase unnecessary products.",
 "Some people argue that the main purpose of advertising is to increase sales of products that people do not really need.",
 "Một số người cho rằng mục đích chính của quảng cáo là tăng doanh số của những sản phẩm mà người ta không thực sự cần.",
 ["main purpose of advertising","increase sales"]),
("de12",{"largely_agree"},"More importantly, the main commercial purpose of much advertising is to create artificial desires and promote products of questionable value, rather than simply to inform buyers.",
 "More importantly, the main purpose of advertising is to increase sales of products people do not genuinely need, rather than simply to inform buyers.",
 "Quan trọng hơn, mục đích chính của quảng cáo là tăng doanh số của những sản phẩm người ta không thực sự cần, chứ không đơn thuần là cung cấp thông tin cho người mua.",
 ["main purpose of advertising","increase sales"]),
# de20
("de20",None,"A leader's most valuable asset, it is claimed, is intelligence.",
 "Intelligence, it is claimed, is the most important quality a leader needs to have.",
 "Trí tuệ, theo một quan điểm, là phẩm chất quan trọng nhất mà một nhà lãnh đạo cần có.",
 ["most important quality","most important quality"]),
("de20",{"largely_agree"},"More importantly, intelligence certainly plays a crucial role in leadership, particularly in strategic thinking and complex problem-solving.",
 "More importantly, intelligence is the most important leadership quality because it supports strategic judgement and complex problem-solving.",
 "Quan trọng hơn, trí tuệ là phẩm chất lãnh đạo quan trọng nhất vì nó hỗ trợ phán đoán chiến lược và giải quyết vấn đề phức tạp.",
 ["most important leadership quality","strategic judgement"]),
("de20",{"completely_agree"},"Intelligence certainly plays a crucial role in leadership, particularly in strategic thinking and complex problem-solving.",
 "Intelligence is the most important quality a leader needs because it underpins strategic judgement and complex problem-solving.",
 "Trí tuệ là phẩm chất quan trọng nhất mà một nhà lãnh đạo cần vì nó làm nền tảng cho phán đoán chiến lược và giải quyết vấn đề phức tạp.",
 ["most important quality","strategic judgement"]),
("de20",{"completely_disagree"},"Emotional intelligence, particularly empathy and the ability to manage conflict, can matter more to effective leadership than cognitive ability alone.",
 "Emotional intelligence, particularly empathy and the ability to manage conflict, matters more to effective leadership than cognitive ability alone.",
 "Trí tuệ cảm xúc, đặc biệt là đồng cảm và khả năng xử lý xung đột, quan trọng hơn năng lực nhận thức đơn thuần đối với lãnh đạo hiệu quả.",
 ["Emotional intelligence","cognitive ability alone"]),
("de20",{"completely_disagree"},"Integrity and ethical decision-making also build long-term credibility and stakeholder trust in leaders.",
 "Integrity and ethical decision-making matter more than cognitive ability alone because they build long-term credibility and stakeholder trust.",
 "Chính trực và việc ra quyết định có đạo đức quan trọng hơn năng lực nhận thức đơn thuần vì chúng xây dựng uy tín lâu dài và lòng tin của các bên liên quan.",
 ["ethical decision-making","long-term credibility"]),
# de37
("de37",None,"Serious offending by teenagers, it is argued, should attract exactly the penalties imposed on adults.",
 "Some people believe that young people who commit serious crimes should be punished in the same way as adults.",
 "Một số người tin rằng người trẻ phạm tội nghiêm trọng nên bị phạt giống như người trưởng thành.",
 ["serious crimes","same way as adults"]),
("de37",{"agree"},"Serious crimes committed by young people demand equally serious consequences.",
 "Young people who commit serious crimes should be punished in the same way as adults who commit serious crimes.",
 "Người trẻ phạm tội nghiêm trọng nên bị phạt giống như người trưởng thành phạm tội nghiêm trọng.",
 ["serious crimes","same way as adults"]),
("de37",{"agree"},"Society also has a legitimate interest in applying the same punishment to every young person who commits a serious crime, whether or not that person remains dangerous or has offended before.",
 "Society also has a legitimate interest in applying the same punishment to young people who commit serious crimes as to adults who commit them.",
 "Xã hội cũng có lợi ích chính đáng trong việc áp dụng cùng mức phạt cho người trẻ phạm tội nghiêm trọng như cho người trưởng thành phạm tội đó.",
 ["the same punishment","serious crimes"]),
("de37",{"disagree"},"Supporters of adult-level penalties for serious youth crime argue that serious crimes committed by young people demand equally serious consequences.",
 "Supporters of punishing young people in the same way as adults argue that serious crimes committed by young people should attract exactly the same punishment.",
 "Người ủng hộ phạt người trẻ giống người trưởng thành cho rằng tội nghiêm trọng do người trẻ thực hiện nên chịu đúng cùng mức phạt.",
 ["punishing young people","exactly the same punishment"]),
# de63
("de63",None,"Children's behaviour may be shaped more by television content than by viewing time, or the reverse may be true.",
 "Some believe that what children watch on television influences their behaviour most, while others argue that how long they spend watching television matters more.",
 "Một số người tin rằng nội dung trẻ xem trên truyền hình ảnh hưởng đến hành vi của chúng nhiều nhất, trong khi những người khác cho rằng thời lượng trẻ xem truyền hình quan trọng hơn.",
 ["watch on television","spend watching television"]),
("de63",None,"Those who stress the harm of excessive television viewing argue that excessive television viewing damages children's cognitive, physical, and social development.",
 "Those who think viewing time has the greater influence argue that the amount of time children spend watching television matters more because excessive viewing damages their cognitive, physical, and social development.",
 "Người cho rằng thời lượng xem có ảnh hưởng lớn hơn lập luận rằng lượng thời gian trẻ xem truyền hình quan trọng hơn vì xem quá nhiều gây hại cho phát triển nhận thức, thể chất và xã hội của chúng.",
 ["greater influence","excessive viewing"]),
("de63",{"view_b_stronger"},"I believe excessive viewing can affect behaviour and development when it reduces time for sleep, exercise and social contact.",
 "I believe the amount of time children spend watching television has the stronger influence because excessive viewing reduces time for sleep, exercise and social contact.",
 "Tôi tin lượng thời gian trẻ xem truyền hình có ảnh hưởng mạnh hơn vì xem quá nhiều làm giảm thời gian ngủ, vận động và giao tiếp xã hội.",
 ["stronger influence","excessive viewing"]),
("de63",{"view_a_stronger"},"I believe that the content children watch has a more direct and powerful influence on their behaviour, values, and worldview.",
 "I believe that children's behaviour is mainly influenced by what they watch on television, which shapes their behaviour, values, and worldview.",
 "Tôi tin hành vi của trẻ chủ yếu bị ảnh hưởng bởi nội dung chúng xem trên truyền hình, yếu tố định hình hành vi, giá trị và thế giới quan của chúng.",
 ["children's behaviour","watch on television"]),
("de63",{"view_b_stronger","integrated"},"Those who stress television content over viewing time argue that the content children watch has a more direct and powerful influence on their behaviour, values, and worldview.",
 "Those who stress television content over viewing time argue that children's behaviour is mainly influenced by what they watch on television.",
 "Người nhấn mạnh nội dung truyền hình hơn thời lượng xem cho rằng hành vi của trẻ chủ yếu bị ảnh hưởng bởi nội dung chúng xem trên truyền hình.",
 ["television content","viewing time"]),
# de78
("de78",None,"Widespread use of computers and mobile phones is said to be eroding people's capacity for face-to-face communication.",
 "As more and more people use mobile phones and computers, people are therefore losing the ability to communicate face to face.",
 "Khi ngày càng nhiều người sử dụng điện thoại di động và máy tính, con người vì vậy đang mất khả năng giao tiếp trực tiếp.",
 ["mobile phones and computers","losing the ability"]),
("de78",{"largely_agree"},"More importantly, routinely replacing direct conversations with text exchanges is weakening people's ability to read tone, facial expressions and body language.",
 "More importantly, routinely replacing direct conversations with text exchanges is weakening people's ability to communicate face to face, including reading tone, facial expressions and body language.",
 "Quan trọng hơn, việc thường xuyên thay cuộc trò chuyện trực tiếp bằng trao đổi văn bản đang làm suy giảm khả năng giao tiếp trực tiếp của con người, bao gồm đọc giọng điệu, nét mặt và ngôn ngữ cơ thể.",
 ["communicate face to face","body language"]),
("de78",{"largely_disagree"},"Critics argue that the rise of smartphones has significantly reduced the amount of face-to-face communication in daily life.",
 "Critics argue that increasing use of mobile phones and computers is causing people to lose the ability to communicate face to face.",
 "Các nhà phê bình cho rằng việc sử dụng điện thoại di động và máy tính ngày càng nhiều đang khiến con người mất khả năng giao tiếp trực tiếp.",
 ["mobile phones and computers","communicate face to face"]),
("de78",{"completely_disagree"},"Mobile phones and computers can support face-to-face communication by making in-person meetings easier to organise.",
 "Mobile phones and computers support face-to-face communication by making in-person meetings easier to organise.",
 "Điện thoại di động và máy tính hỗ trợ giao tiếp trực tiếp bằng cách giúp tổ chức các cuộc gặp mặt dễ dàng hơn.",
 ["face-to-face communication","in-person meetings"]),
# de80
("de80",None,"Fresh water should be available for unrestricted personal use, some argue, whereas others favour strict government control over how it is used.",
 "Some argue that people should be free to use fresh water as they wish, while others believe governments should control its use strictly.",
 "Một số người cho rằng người dân nên được tự do dùng nước ngọt theo ý mình, trong khi những người khác tin chính phủ nên kiểm soát việc sử dụng nước một cách nghiêm ngặt.",
 ["use fresh water as they wish","control its use strictly"]),
("de80",None,"Supporters of strict government control of water use argue that governments must strictly control fresh water use, as unlimited consumption threatens long-term sustainability.",
 "Supporters of strict government control of water use argue that governments should strictly control the use of fresh water, as consumption without limits threatens long-term sustainability.",
 "Người ủng hộ chính phủ kiểm soát nghiêm việc dùng nước cho rằng chính phủ nên kiểm soát nghiêm việc sử dụng nước ngọt, vì tiêu thụ không giới hạn đe dọa tính bền vững lâu dài.",
 ["strict government control","long-term sustainability"]),
("de80",{"view_b_stronger"},"I believe that governments must strictly control fresh water use, as unlimited consumption threatens long-term sustainability.",
 "I believe that governments should strictly control the use of fresh water, as consumption without limits threatens long-term sustainability.",
 "Tôi tin chính phủ nên kiểm soát nghiêm việc sử dụng nước ngọt, vì tiêu thụ không giới hạn đe dọa tính bền vững lâu dài.",
 ["strictly control the use","long-term sustainability"]),
# de89
("de89",None,"Extra spending on public transport is favoured by some, while others regard road building as the best response to congestion.",
 "Views differ over whether governments should put more money into public transport or treat building additional roads as the best means of easing congestion.",
 "Quan điểm khác nhau về việc chính phủ nên chi nhiều tiền hơn cho giao thông công cộng hay xem xây thêm đường là cách tốt nhất để giảm ùn tắc.",
 ["more money into public transport","best means of easing congestion"]),
("de89",None,"Supporters of expanding road capacity argue that expanding road capacity can relieve congestion in areas where existing routes are overloaded.",
 "Supporters of building more roads argue that building more roads is the best way to reduce traffic congestion because expanding road capacity can relieve congestion where existing routes are overloaded.",
 "Người ủng hộ xây thêm đường cho rằng xây thêm đường là cách tốt nhất để giảm ùn tắc giao thông vì mở rộng khả năng thông hành có thể giảm ùn tắc ở nơi các tuyến hiện tại bị quá tải.",
 ["building more roads","best way to reduce traffic congestion"]),
("de89",{"view_a_stronger"},"I believe that greater investment in public transport is a more effective long-term strategy for heavily populated cities.",
 "I believe governments should spend more money on public transport because greater investment in it is a more effective long-term strategy for heavily populated cities.",
 "Tôi tin chính phủ nên chi nhiều tiền hơn cho giao thông công cộng vì đầu tư nhiều hơn vào lĩnh vực này là chiến lược dài hạn hiệu quả hơn cho các thành phố đông dân.",
 ["spend more money on public transport","effective long-term strategy"]),
("de89",{"view_b_stronger","integrated"},"Supporters of greater public-transport investment argue that greater investment in public transport is a more effective long-term strategy for heavily populated cities.",
 "Supporters of spending more money on public transport argue that governments should spend more on it because greater investment is a more effective long-term strategy for heavily populated cities.",
 "Người ủng hộ chi nhiều tiền hơn cho giao thông công cộng cho rằng chính phủ nên chi nhiều hơn cho lĩnh vực này vì đầu tư nhiều hơn là chiến lược dài hạn hiệu quả hơn cho các thành phố đông dân.",
 ["spending more money on public transport","effective long-term strategy"]),
# de104
("de104",None,"Large employers commonly rely on interviews when selecting staff, although their reliability as a basis for hiring decisions is questioned by some.",
 "Many large firms rely on interviews as a basic way of selecting staff, yet some doubt that interviews can reliably identify whom to hire.",
 "Nhiều công ty lớn dựa vào phỏng vấn như một cách cơ bản để tuyển chọn nhân viên, nhưng một số người nghi ngờ phỏng vấn có thể xác định một cách đáng tin cậy nên thuê ai.",
 ["many large firms","basic way of selecting staff"]),
("de104",{"largely_disagree"},"More importantly, structured interviews allow employers to present the same job-related situations and compare how candidates explain their decisions.",
 "More importantly, structured interviews are a reliable way to decide whom to employ because they allow employers to present the same job-related situations and compare how candidates explain their decisions.",
 "Quan trọng hơn, phỏng vấn có cấu trúc là cách đáng tin cậy để quyết định thuê ai vì chúng cho phép nhà tuyển dụng đặt cùng tình huống gắn với công việc và so sánh cách ứng viên giải thích quyết định của mình.",
 ["structured interviews","reliable way to decide"]),
("de104",{"completely_disagree"},"Interviews in general, not only structured ones, can reveal how a candidate communicates and reasons about the work.",
 "Interviews in general, not only structured ones, reveal how a candidate communicates and reasons about the work, so they are a reliable way to decide whom to employ.",
 "Phỏng vấn nói chung, không chỉ phỏng vấn có cấu trúc, cho thấy cách ứng viên giao tiếp và lập luận về công việc, vì vậy chúng là cách đáng tin cậy để quyết định thuê ai.",
 ["Interviews in general","reliable way to decide"]),
# de105
("de105",None,"Online access to artworks and historical objects makes public galleries and museums unnecessary, some claim.",
 "Some claim that, because historical objects and works of art can be viewed online, there will be no further need for public museums or art galleries.",
 "Một số người khẳng định rằng, vì hiện vật lịch sử và tác phẩm nghệ thuật có thể được xem trực tuyến, sẽ không còn cần bảo tàng hay phòng trưng bày nghệ thuật công cộng nữa.",
 ["historical objects and works of art","no further need"]),
("de105",{"agree"},"Digital technology can widen access to cultural heritage for people with suitable devices and connectivity.",
 "Online viewing will make public museums and art galleries no longer needed because digital technology widens access to historical objects and works of art.",
 "Việc xem trực tuyến sẽ khiến bảo tàng và phòng trưng bày nghệ thuật công cộng không còn cần thiết vì công nghệ số mở rộng khả năng tiếp cận hiện vật lịch sử và tác phẩm nghệ thuật.",
 ["public museums and art galleries","historical objects and works of art"]),
("de105",{"agree"},"Digital records allow large audiences to study the appearance and detail of artefacts while originals remain in specialist conservation facilities.",
 "Digital records will remove the need for public museums and art galleries because large audiences can study the appearance and detail of artefacts while originals remain in specialist conservation facilities.",
 "Bản lưu số sẽ loại bỏ nhu cầu về bảo tàng và phòng trưng bày nghệ thuật công cộng vì đông đảo khán giả có thể nghiên cứu hình thức và chi tiết hiện vật trong khi bản gốc vẫn ở cơ sở bảo quản chuyên môn.",
 ["public museums and art galleries","specialist conservation facilities"]),
("de105",{"disagree"},"Those who stress digital access to cultural heritage argue that digital technology now provides easy and convenient access to cultural heritage from anywhere in the world.",
 "Those who stress digital access argue that public museums and art galleries will no longer be needed because historical objects and works of art can be viewed online.",
 "Người nhấn mạnh khả năng tiếp cận số cho rằng bảo tàng và phòng trưng bày nghệ thuật công cộng sẽ không còn cần thiết vì hiện vật lịch sử và tác phẩm nghệ thuật có thể được xem trực tuyến.",
 ["public museums and art galleries","viewed online"]),
("de105",{"disagree"},"However, I disagree that museums will become unnecessary, because they offer cultural experiences and public benefits that online viewing alone cannot provide.",
 "However, I disagree that public museums and art galleries will become unnecessary, because they offer cultural experiences and public benefits that online viewing alone cannot provide.",
 "Tuy nhiên, tôi không đồng ý rằng bảo tàng và phòng trưng bày nghệ thuật công cộng sẽ trở nên không cần thiết, vì chúng mang lại trải nghiệm văn hóa và lợi ích cộng đồng mà việc xem trực tuyến đơn thuần không thể cung cấp.",
 ["public museums and art galleries","online viewing alone"]),
# de108
("de108",None,"Good relations between countries matter more than ever as problems with planet-wide effects multiply.",
 "Good relationships between countries are becoming more important than ever as the world faces more problems that affect the entire planet.",
 "Quan hệ tốt giữa các quốc gia đang trở nên quan trọng hơn bao giờ hết khi thế giới đối mặt với nhiều vấn đề hơn ảnh hưởng đến toàn bộ hành tinh.",
 ["more important than ever","entire planet"]),
("de108",{"largely_agree"},"Good international relations matter more today because cross-border risks now spread faster and affect more countries at once.",
 "Good international relations are becoming more important than ever because cross-border risks now spread faster and affect more countries at once.",
 "Quan hệ quốc tế tốt đang trở nên quan trọng hơn bao giờ hết vì rủi ro xuyên biên giới nay lan nhanh hơn và ảnh hưởng nhiều nước cùng lúc hơn.",
 ["more important than ever","cross-border risks"]),
("de108",{"largely_agree"},"Formal institutions help, but they still depend on mutual trust between member states.",
 "Good relations between countries are more important than ever because formal institutions still depend on mutual trust between member states.",
 "Quan hệ tốt giữa các quốc gia quan trọng hơn bao giờ hết vì các thể chế chính thức vẫn phụ thuộc vào sự tin cậy lẫn nhau giữa các nước thành viên.",
 ["more important than ever","mutual trust"]),
("de108",{"largely_agree"},"Good international relationships have nevertheless become increasingly important because today's global problems demand collective action.",
 "Good international relationships have nevertheless become more important than ever because today's global problems demand collective action.",
 "Dù vậy, quan hệ quốc tế tốt đã trở nên quan trọng hơn bao giờ hết vì các vấn đề toàn cầu ngày nay đòi hỏi hành động chung.",
 ["more important than ever","collective action"]),
("de108",{"completely_agree"},"No country can now protect itself alone from climate change, pandemics or financial shocks.",
 "Good relationships between countries are more important than ever because no country can now protect itself alone from climate change, pandemics or financial shocks.",
 "Quan hệ tốt giữa các quốc gia quan trọng hơn bao giờ hết vì nay không quốc gia nào có thể tự bảo vệ mình khỏi biến đổi khí hậu, đại dịch hay cú sốc tài chính.",
 ["more important than ever","climate change"]),
("de108",{"completely_agree"},"Good international relations also make diplomatic treaties and institutions effective in practice.",
 "Good international relations are more important than ever because they also make diplomatic treaties and institutions effective in practice.",
 "Quan hệ quốc tế tốt quan trọng hơn bao giờ hết vì chúng cũng khiến hiệp ước ngoại giao và thể chế hiệu quả trong thực tế.",
 ["more important than ever","diplomatic treaties"]),
("de108",{"completely_agree"},"Stable international cooperation is also essential for trade and supply chains that cross national borders.",
 "Good relationships between countries are more important than ever because stable international cooperation is essential for trade and supply chains that cross national borders.",
 "Quan hệ tốt giữa các quốc gia quan trọng hơn bao giờ hết vì hợp tác quốc tế ổn định thiết yếu cho thương mại và chuỗi cung ứng vượt biên giới quốc gia.",
 ["more important than ever","supply chains"]),
# de25,26,56,81,90,111,19,10 examples
("de25",None,"Competition for university places is intensifying in many countries.",
 "In many countries, competition for university places is intensifying, raising the questions of why this is happening and whether it is a positive or negative development.",
 "Ở nhiều quốc gia, cạnh tranh giành suất vào đại học đang gay gắt hơn, đặt ra câu hỏi vì sao điều này xảy ra và liệu đó là xu hướng tích cực hay tiêu cực.",
 ["competition for university places","positive or negative development"]),
("de26",None,"Animal and plant numbers are falling in many countries around the world.",
 "Animal and plant numbers are falling in many countries, raising questions about the causes of this decline and the measures that could address it.",
 "Số lượng động vật và thực vật đang giảm ở nhiều quốc gia, đặt ra câu hỏi về nguyên nhân của sự suy giảm này và các biện pháp có thể giải quyết nó.",
 ["Animal and plant numbers","causes of this decline"]),
("de26",None,"Biodiversity loss is driven by both habitat destruction and wider environmental pressures such as climate change.",
 "Animal and plant populations are declining mainly because of habitat destruction and climate pressures.",
 "Quần thể động vật và thực vật đang suy giảm chủ yếu vì phá hủy môi trường sống và áp lực khí hậu.",
 ["habitat destruction","climate pressures"]),
("de56",{"largely_agree"},"More importantly, scientific research can produce direct and measurable benefits in urgent areas such as disease treatment and energy.",
 "More importantly, limited government support should be reserved mainly for scientific research because it can produce direct and measurable benefits in urgent areas such as disease treatment and energy.",
 "Quan trọng hơn, hỗ trợ hạn chế của chính phủ nên chủ yếu dành cho nghiên cứu khoa học vì nó có thể tạo lợi ích trực tiếp và đo lường được trong những lĩnh vực cấp bách như điều trị bệnh và năng lượng.",
 ["limited government support","direct and measurable benefits"]),
("de56",{"completely_agree"},"Scientific research can produce direct and measurable benefits in urgent areas such as disease treatment and energy.",
 "When government research funding is genuinely scarce, support should be provided only for scientific research because it produces direct and measurable benefits in urgent areas such as disease treatment and energy.",
 "Khi ngân sách nghiên cứu của chính phủ thực sự khan hiếm, hỗ trợ chỉ nên dành cho nghiên cứu khoa học vì nó tạo lợi ích trực tiếp và đo lường được trong những lĩnh vực cấp bách như điều trị bệnh và năng lượng.",
 ["only for scientific research","direct and measurable benefits"]),
("de81",None,"Subsidies for fruit and vegetables would make healthy eating cheaper, some argue, while others prefer taxing unhealthy food instead.",
 "Some people think governments should subsidise fruit and vegetables to make healthy food more affordable, while others argue that unhealthy food should be taxed instead.",
 "Một số người cho rằng chính phủ nên trợ giá trái cây và rau quả để thực phẩm lành mạnh có giá phải chăng hơn, trong khi những người khác cho rằng thay vào đó nên đánh thuế thực phẩm không lành mạnh.",
 ["subsidise fruit and vegetables","taxed instead"]),
("de81",{"view_a_stronger"},"I believe that making fruits and vegetables cheaper is the most direct way to encourage healthier eating.",
 "I believe governments should subsidise fruit and vegetables to make healthy food more affordable because lower prices encourage healthier eating.",
 "Tôi tin chính phủ nên trợ giá trái cây và rau quả để thực phẩm lành mạnh có giá phải chăng hơn vì giá thấp hơn khuyến khích ăn uống lành mạnh hơn.",
 ["subsidise fruit and vegetables","healthy food"]),
("de81",{"view_b_stronger","integrated"},"Supporters of cheaper fruit and vegetables argue that making fruits and vegetables cheaper is the most direct way to encourage healthier eating.",
 "Supporters of subsidising fruit and vegetables argue that governments should subsidise them to make healthy food more affordable and encourage healthier eating.",
 "Người ủng hộ trợ giá trái cây và rau quả cho rằng chính phủ nên trợ giá chúng để thực phẩm lành mạnh có giá phải chăng hơn và khuyến khích ăn uống lành mạnh hơn.",
 ["subsidising fruit and vegetables","healthy food"]),
("de81",{"view_b_stronger"},"I believe that taxing unhealthy food is a more effective and financially sustainable approach to improving public health.",
 "I believe unhealthy food should be taxed instead because taxing it is a more effective and financially sustainable approach to improving public health.",
 "Tôi tin thay vào đó nên đánh thuế thực phẩm không lành mạnh vì đánh thuế nó là cách tiếp cận hiệu quả hơn và bền vững về tài chính để cải thiện sức khỏe cộng đồng.",
 ["taxed instead","public health"]),
("de81",{"view_a_stronger","integrated"},"Supporters of taxing unhealthy food argue that taxing unhealthy food is a more effective and financially sustainable approach to improving public health.",
 "Supporters of taxing unhealthy food argue that it should be taxed instead because taxing it is a more effective and financially sustainable approach to improving public health.",
 "Người ủng hộ đánh thuế thực phẩm không lành mạnh cho rằng thay vào đó nên đánh thuế nó vì đánh thuế nó là cách tiếp cận hiệu quả hơn và bền vững về tài chính để cải thiện sức khỏe cộng đồng.",
 ["taxing unhealthy food","public health"]),
("de90",None,"Because health matters greatly to everyone, some oppose profit-driven provision of medical care; whether private healthcare's benefits exceed its drawbacks is the issue.",
 "Because health matters greatly to everyone, some argue medical services should not be run by profit-making companies; whether private healthcare's benefits exceed its drawbacks is the issue.",
 "Vì sức khỏe rất quan trọng với mọi người, một số người cho rằng dịch vụ y tế không nên do các công ty vì lợi nhuận vận hành; vấn đề là lợi ích của y tế tư nhân có vượt quá bất lợi của nó hay không.",
 ["medical services","profit-making companies"]),
("de90",None,"Advocates argue that private healthcare run by profit-making companies can offer innovation, choice and shorter waiting times for patients who can pay.",
 "Advocates argue that private healthcare run by profit-making companies offers innovation, choice and shorter waiting times for patients who can pay.",
 "Người ủng hộ cho rằng y tế tư nhân do công ty vì lợi nhuận vận hành mang lại đổi mới, lựa chọn và thời gian chờ ngắn hơn cho bệnh nhân có thể trả.",
 ["profit-making companies","shorter waiting times"]),
("de90",None,"However, profit-driven healthcare creates serious health inequality between rich and poor.",
 "However, the disadvantages of private healthcare, especially serious health inequality between rich and poor, outweigh its advantages.",
 "Tuy nhiên, những bất lợi của y tế tư nhân, đặc biệt là bất bình đẳng y tế nghiêm trọng giữa người giàu và người nghèo, vượt quá những lợi thế của nó.",
 ["disadvantages of private healthcare","outweigh its advantages"]),
("de111",None,"A balance between work and the rest of life is widely valued but rarely achieved, and the obstacles to achieving it, together with possible remedies, need to be examined.",
 "Many people believe in a balance between work and other parts of their lives, but few achieve it, raising questions about the problems involved and how they can be overcome.",
 "Nhiều người tin vào sự cân bằng giữa công việc và các phần khác của đời sống, nhưng ít người đạt được nó, đặt ra câu hỏi về những vấn đề liên quan và cách khắc phục chúng.",
 ["balance between work","few achieve it"]),
("de111",None,"Achieving a work-life balance is difficult because problems come from both the workplace and life outside it.",
 "The main problems are excessive workloads at work and financial, caring and commuting pressures outside it.",
 "Các vấn đề chính là khối lượng công việc quá mức ở nơi làm việc và áp lực tài chính, chăm sóc và đi lại bên ngoài công việc.",
 ["excessive workloads","commuting pressures"]),
("de111",None,"To overcome these obstacles, governments and employers should introduce flexible working policies and stronger labour protections.",
 "To overcome these obstacles, governments and employers should introduce flexible working policies and stronger labour protections, while individuals and families protect time outside work.",
 "Để khắc phục những trở ngại này, chính phủ và người sử dụng lao động nên đưa ra chính sách làm việc linh hoạt và bảo vệ lao động mạnh hơn, đồng thời cá nhân và gia đình bảo vệ thời gian ngoài công việc.",
 ["flexible working policies","labour protections"]),
("de19",{"agree"},"However, I believe younger leaders are generally better because they bring fresh perspectives and adaptability to any organisation.",
 "However, I believe younger leaders would generally be better because they bring fresh perspectives and adaptability to an organisation.",
 "Tuy nhiên, tôi tin lãnh đạo trẻ nhìn chung sẽ tốt hơn vì họ mang lại góc nhìn mới và khả năng thích nghi cho một tổ chức.",
 ["younger leaders","fresh perspectives"]),
("de19",{"disagree"},"Older leaders also tend to be more cautious and measured, avoiding impulsive decisions that can harm organisations.",
 "I disagree that younger leaders would generally be better because older leaders tend to be more cautious and measured, avoiding impulsive decisions that can harm organisations.",
 "Tôi không đồng ý rằng lãnh đạo trẻ nhìn chung sẽ tốt hơn vì lãnh đạo lớn tuổi thường thận trọng và chín chắn hơn, tránh các quyết định bốc đồng có thể gây hại cho tổ chức.",
 ["younger leaders","impulsive decisions"]),
("de10",{"completely_agree"},"Broader study also prepares students to adapt to rapidly changing job markets and emerging industries.",
 "Universities should encourage broader study in addition to a main field because it also prepares students to adapt to rapidly changing job markets and emerging industries.",
 "Đại học nên khuyến khích học rộng hơn bên cạnh lĩnh vực chính vì nó cũng chuẩn bị cho sinh viên thích nghi với thị trường việc làm thay đổi nhanh chóng và các ngành công nghiệp mới nổi.",
 ["broader study","rapidly changing job markets"]),
("de10",{"completely_disagree"},"Deep specialisation can also enable students to contribute to advanced research in their chosen field.",
 "Universities should not actively encourage broader study because deep specialisation enables students to contribute to advanced research in their chosen field.",
 "Đại học không nên chủ động khuyến khích học rộng hơn vì chuyên môn hóa sâu giúp sinh viên đóng góp vào nghiên cứu chuyên sâu trong lĩnh vực đã chọn.",
 ["deep specialisation","advanced research"]),
# general examples de10/47/56: mark as specific illustration, hedge general claim
("de10",None,"Hospitals recruit fully trained specialists precisely because complex clinical roles require deep expertise, so additional subjects must not displace the clinical training that produces it.",
 "For example, a hospital recruiting a fully trained specialist for a complex clinical role needs deep expertise, so additional subjects must not displace the clinical training that produces it.",
 "Ví dụ, một bệnh viện tuyển bác sĩ chuyên khoa được đào tạo đầy đủ cho một vị trí lâm sàng phức tạp cần chuyên môn sâu, vì vậy các môn bổ sung không được chiếm chỗ của đào tạo lâm sàng tạo ra chuyên môn đó.",
 ["fully trained specialist","clinical training"]),
("de47",None,"A host city that reuses existing venues and links event spending to long-term urban projects can gain tourism and regeneration benefits without relying on prestige alone.",
 "For example, a host city that reuses existing venues and links event spending to long-term urban projects may gain tourism and regeneration benefits without relying on prestige alone.",
 "Ví dụ, một thành phố chủ nhà tái sử dụng địa điểm sẵn có và gắn chi tiêu sự kiện với các dự án đô thị dài hạn có thể thu được lợi ích về du lịch và tái phát triển mà không chỉ dựa vào uy tín.",
 ["existing venues","long-term urban projects"]),
("de56",None,"A school may receive new learning devices, yet interviews could reveal that teachers lack training to incorporate them into ordinary lessons.",
 "For example, a school may receive new learning devices, yet interviews could reveal that teachers lack training to incorporate them into ordinary lessons.",
 "Ví dụ, một trường học có thể được trang bị thiết bị học tập mới, nhưng phỏng vấn có thể cho thấy giáo viên thiếu đào tạo để đưa chúng vào bài học hằng ngày.",
 ["new learning devices","ordinary lessons"]),
("de56",None,"Rapid vaccine development during a health emergency shows how scientific research can produce practical public benefits when knowledge and funding are coordinated effectively.",
 "For example, rapid vaccine development during a health emergency can show how scientific research may produce practical public benefits when knowledge and funding are coordinated effectively.",
 "Ví dụ, việc phát triển vaccine nhanh trong một tình huống khẩn cấp về y tế có thể cho thấy nghiên cứu khoa học có thể tạo ra lợi ích công thiết thực khi tri thức và nguồn vốn được phối hợp hiệu quả.",
 ["scientific research","practical public benefits"]),
# corpus intro1 scan
("de3",None,"It is argued that practical, job-focused training deserves a larger share of public funding than university study does.",
 "It is argued that public spending should favour skills and vocational training for practical work over university education.",
 "Có ý kiến cho rằng chi tiêu công nên ưu tiên kỹ năng và đào tạo nghề cho công việc thực tiễn hơn giáo dục đại học.",
 ["vocational training for practical work","university education"]),
("de8",None,"It is sometimes argued that parents ought to prioritise children's study time over physical activity.",
 "Some hold that parents ought to steer children towards spending a larger proportion of their time on schoolwork rather than on exercise and sport.",
 "Một số người cho rằng cha mẹ nên hướng trẻ dành tỷ lệ thời gian lớn hơn cho việc học ở trường thay vì tập thể dục và thể thao.",
 ["larger proportion of their time","exercise and sport"]),
("de9",None,"It is suggested that nations should aim to grow all their own food and rely as little as possible on imports.",
 "Some people suggest that a country should aim to grow all its own food and rely as little as possible on imports.",
 "Một số người đề xuất rằng một quốc gia nên cố gắng tự trồng toàn bộ lương thực của mình và dựa vào nhập khẩu càng ít càng tốt.",
 ["grow all its own food","as little as possible"]),
("de13",None,"Public money, it is suggested, should be used for artworks in shared spaces, such as paintings and statues, so that urban areas become pleasanter places to live.",
 "Some people suggest that governments ought to fund artworks in shared spaces, such as paintings and statues, so that towns and cities become pleasanter places to live.",
 "Một số người đề xuất chính phủ nên tài trợ tác phẩm nghệ thuật ở không gian chung, chẳng hạn tranh và tượng, để thị trấn và thành phố trở thành nơi sống dễ chịu hơn.",
 ["artworks in shared spaces","towns and cities"]),
("de16",None,"Between finishing school and beginning a degree, some young people take a job while others travel; the former option is said to prepare them better for adult life.",
 "Between finishing school and beginning a degree, some young people take a job while others travel; some people believe work experience is more useful for adult life than travel.",
 "Giữa lúc học xong phổ thông và bắt đầu học đại học, một số người trẻ đi làm trong khi số khác đi du lịch; một số người tin kinh nghiệm làm việc hữu ích hơn cho đời sống trưởng thành so với du lịch.",
 ["work experience","more useful for adult life"]),
("de18",None,"Schools are claimed to be unnecessary now that children can find information online and learn equally well at home.",
 "Some people argue that schools are no longer necessary because children can find information online and learn equally well at home.",
 "Một số người cho rằng trường học không còn cần thiết vì trẻ em có thể tìm thông tin trực tuyến và học tại nhà hiệu quả không kém.",
 ["no longer necessary","learn equally well"]),
("de27",None,"Most people rely heavily on news, yet negative stories dominate coverage, which raises questions about its importance, the reasons for that emphasis, and whether more positive reporting is needed.",
 "News plays an important role in most people's lives, yet much media coverage focuses on negative events, raising questions about why news is important, why coverage focuses on negative events, and whether news organisations should report more positive stories instead.",
 "Tin tức đóng vai trò quan trọng trong đời sống của hầu hết mọi người, nhưng nhiều nội dung truyền thông tập trung vào sự kiện tiêu cực, đặt ra câu hỏi vì sao tin tức quan trọng, vì sao nội dung đưa tin tập trung vào sự kiện tiêu cực, và liệu tổ chức tin tức có nên thay vào đó đưa tin tích cực hơn hay không.",
 ["important role","negative events"]),
("de32",None,"A common argument is that using sports events to promote products has a negative impact on sport.",
 "Large companies use sports events to promote their products, a practice some people think has a negative impact on sport.",
 "Các công ty lớn dùng sự kiện thể thao để quảng bá sản phẩm, một thực tiễn mà một số người cho rằng tác động tiêu cực đến thể thao.",
 ["sports events","negative impact on sport"]),
("de34",None,"Prison is the usual response to offending in many countries, although better schooling is presented by some as a more effective route to lower crime.",
 "Imprisonment is the response to crime used most often in many countries, although some argue that better education would cut crime more effectively.",
 "Bỏ tù là cách ứng phó với tội phạm được dùng thường xuyên nhất ở nhiều quốc gia, dù một số người cho rằng giáo dục tốt hơn sẽ giảm tội phạm hiệu quả hơn.",
 ["used most often","cut crime more effectively"]),
("de38",None,"Raising the age at which people may legally drive cars or motorbikes is presented as the single most effective road-safety measure.",
 "Some people think the best way to improve road safety is to increase the minimum legal age for driving a car or motorbike.",
 "Một số người cho rằng cách tốt nhất để cải thiện an toàn đường bộ là nâng độ tuổi hợp pháp tối thiểu để lái ô tô hoặc xe máy.",
 ["best way to improve road safety","minimum legal age"]),
("de39",None,"For safety on public roads, some specialists would require cyclists to pass a test first.",
 "For road safety, some experts argue that cyclists should have to pass a test before using public roads.",
 "Vì an toàn đường bộ, một số chuyên gia cho rằng người đi xe đạp nên phải vượt qua bài kiểm tra trước khi sử dụng đường công cộng.",
 ["road safety","pass a test"]),
("de40",None,"Free town libraries are defended by some and dismissed by others as an unnecessary expense in the internet age, when information is available online.",
 "Some people think the government should establish free libraries in each town, while others believe this is a waste of money since people can access the Internet to obtain information.",
 "Một số người cho rằng chính phủ nên lập thư viện miễn phí ở mỗi thị trấn, trong khi những người khác tin đây là lãng phí tiền vì người dân có thể truy cập Internet để lấy thông tin.",
 ["free libraries in each town","waste of money"]),
("de42",None,"Artistic creation is open to everyone, some maintain, whereas others regard ability in art as an inborn gift possessed by only a minority.",
 "Anyone can create art, some maintain, whereas others regard artistic ability as an innate talent that only some people possess.",
 "Bất kỳ ai cũng có thể sáng tạo nghệ thuật, một số người khẳng định, trong khi những người khác xem khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có.",
 ["create art","innate talent"]),
("de44",None,"Sport is either an important social institution or merely a pastime for some, depending on the viewpoint taken.",
 "Some people believe sport has an important role in society, while others feel it is nothing more than a leisure activity for some people.",
 "Một số người tin thể thao có vai trò quan trọng trong xã hội, trong khi những người khác cảm thấy nó không hơn một hoạt động giải trí đối với một số người.",
 ["important role in society","leisure activity"]),
("de50",None,"Electronic storage has made printed books redundant, some argue, while others still attach importance to them in the digital age.",
 "Some think printed books are not necessary in the digital era because all writing can be stored electronically, while others think printed books still play an important role.",
 "Một số người cho rằng sách in không cần thiết trong kỷ nguyên số vì mọi văn bản có thể được lưu trữ điện tử, trong khi những người khác cho rằng sách in vẫn đóng vai trò quan trọng.",
 ["printed books","stored electronically"]),
("de53",None,"Ending global poverty is possible only through economic growth, it is claimed, whereas critics would halt growth because of the environmental harm it causes.",
 "It is claimed that economic growth is the only way to end world poverty, although some people say it leads to environmental damage and should be stopped.",
 "Có khẳng định rằng tăng trưởng kinh tế là cách duy nhất để chấm dứt nghèo đói thế giới, dù một số người nói nó dẫn đến tổn hại môi trường và nên bị dừng lại.",
 ["only way to end world poverty","environmental damage"]),
("de60",None,"Compulsory foreign-language study is opposed by some on the grounds that aptitude for languages is unevenly distributed among pupils.",
 "Children should not be forced to learn a foreign language at school, it is argued, since not every pupil has a natural aptitude for languages.",
 "Trẻ em không nên bị ép học ngoại ngữ ở trường, theo một quan điểm, vì không phải học sinh nào cũng có năng khiếu ngôn ngữ tự nhiên.",
 ["learn a foreign language","natural aptitude"]),
("de64",None,"Whether charitable organisations should focus exclusively on domestic aid or extend their support globally remains a subject of debate.",
 "Some people think charitable organisations should only help people in their own country, while others believe they should provide aid to anyone in great need, regardless of where they live.",
 "Một số người cho rằng tổ chức từ thiện chỉ nên giúp người trong nước mình, trong khi những người khác tin chúng nên viện trợ cho bất kỳ ai thực sự cần, bất kể họ sống ở đâu.",
 ["only help people","anyone in great need"]),
("de69",None,"Parents, it is argued, should face penalties for offences committed by their children because responsibility for the children's conduct lies with them.",
 "Parents, some argue, should face punishment for their children's offences because children's behaviour is their responsibility.",
 "Cha mẹ, theo một số người, nên chịu hình phạt vì hành vi phạm tội của con cái vì hành vi của trẻ là trách nhiệm của họ.",
 ["face punishment","children's offences"]),
("de71",None,"The fuel consumption and pollution associated with long-haul flights lead some to favour discouraging discretionary air travel over restricting car use.",
 "Long-distance flights consume large amounts of fuel and contribute significantly to pollution, so some people argue that non-essential air travel should be discouraged rather than restricting car use.",
 "Các chuyến bay đường dài tiêu thụ lượng nhiên liệu lớn và góp phần đáng kể vào ô nhiễm, vì vậy một số người cho rằng đi lại hàng không không thiết yếu nên bị làm cho kém hấp dẫn thay vì hạn chế sử dụng ô tô.",
 ["large amounts of fuel","non-essential air travel"]),
("de74",None,"Being ambitious is often praised as a good quality, yet its importance and its effects are far from clear.",
 "Ambition is regarded by some as a desirable quality, raising questions about its importance and whether it should be viewed positively or negatively.",
 "Tham vọng được một số người xem là phẩm chất đáng mong muốn, đặt ra câu hỏi về tầm quan trọng của nó và liệu nó nên được nhìn nhận tích cực hay tiêu cực.",
 ["desirable quality","viewed positively or negatively"]),
("de76",None,"Businesses use a variety of methods to increase their sales, from discounts and loyalty programmes to wider distribution and advertising.",
 "Businesses use different methods to increase their sales, raising the questions of what those methods are and which one is the most effective.",
 "Doanh nghiệp dùng các phương pháp khác nhau để tăng doanh số, đặt ra câu hỏi những phương pháp đó là gì và phương pháp nào hiệu quả nhất.",
 ["different methods","increase their sales"]),
("de86",None,"It is argued that university tuition should be paid entirely by the state.",
 "Governments, some believe, ought to meet university students' tuition charges in full.",
 "Chính phủ, theo một số người, nên chi trả toàn bộ học phí của sinh viên đại học.",
 ["tuition charges in full","university students"]),
("de91",None,"Removing most cars from city centres would cut pollution and raise quality of life, it is argued.",
 "City centres should be made largely car-free in order to reduce pollution and improve quality of life, it is argued.",
 "Trung tâm thành phố nên được làm cho phần lớn không có ô tô để giảm ô nhiễm và cải thiện chất lượng sống, theo một quan điểm.",
 ["largely car-free","reduce pollution"]),
("de93",None,"Spending on space-exploration technology is hard to justify, some argue, when the same funds could be used more beneficially elsewhere.",
 "Some people think the money spent on developing technology for space exploration is not justified because there are more beneficial ways to spend this money.",
 "Một số người cho rằng tiền chi cho phát triển công nghệ khám phá không gian là không chính đáng vì có những cách chi tiền có lợi hơn.",
 ["space exploration","more beneficial ways"]),
("de100",None,"In many countries, quality of life in large cities is getting worse, with housing, services and daily journeys all under growing pressure.",
 "In many countries, the quality of life in large cities is becoming worse, raising questions about the causes of this problem and the measures that could solve it.",
 "Ở nhiều quốc gia, chất lượng sống ở các thành phố lớn đang trở nên tệ hơn, đặt ra câu hỏi về nguyên nhân của vấn đề này và các biện pháp có thể giải quyết nó.",
 ["quality of life","large cities"]),
("de102",None,"Advertising can benefit the economy, some argue, but others emphasise social harm arising when people feel dissatisfied with themselves and their possessions.",
 "Some people think advertisements may have positive economic effects, whereas others think there are negative social effects because individuals are not satisfied with who they are and what they have.",
 "Một số người cho rằng quảng cáo có thể có tác động kinh tế tích cực, trong khi những người khác cho rằng có tác động xã hội tiêu cực vì cá nhân không hài lòng với bản thân và những gì họ có.",
 ["positive economic effects","negative social effects"]),
]

# de52: S5/S6 records titled limitation/condition whose content is a
# consequence/benefit, not a limitation. Retitle by function.
DE52_TITLE = {
 "Over time, these small interruptions may reduce the sense that family members are listening to and supporting one another.": "Hệ quả",
 "As a result, being constantly connected online does not necessarily translate into deeper trust or more satisfying relationships offline.": "Hệ quả",
 "These modest efficiencies can help small operators reach a wider market without investing heavily in premises or administration.": "Hệ quả",
 "Accessible training can make career development more realistic for adults who cannot leave work to attend full-time courses.": "Hệ quả",
 "Saving that travel time can make participation in local markets more practical, especially for people with limited transport.": "Hệ quả",
 "This convenience is especially valuable when travel would take hours or an unexpected change requires a quick response.": "Hệ quả",
}
# de52 cut-short structures: placeholder swallowed a function word /
# particle / second half of a collocation, leaving an ungrammatical frame.
DE52_STRUCT = [
 ("supporting [nội dung] another", "supporting one another"),
 ("enjoy [nội dung] another's company", "enjoy one another's company"),
 ("as costs substantial [nội dung] to outweigh", "as costs substantial enough to outweigh"),
 ("may cut the [nội dung] if a parent", "may cut the [nội dung] short if a parent"),
 ("may begin the [nội dung] without [nội dung].", "may begin the [nội dung] without adequate [nội dung]."),
 ("compare with other [nội dung].", "compare with other [nội dung] online."),
 ("even during shared [nội dung].", "even during shared leisure [nội dung]."),
 ("instead of making a [nội dung] for a [nội dung].", "instead of making a long [nội dung] for a brief [nội dung]."),
 ("without a [nội dung] for every [tính từ bổ nghĩa] question", "without a long [nội dung] for every [tính từ bổ nghĩa] question"),
 ("If workers never fully [nội dung] off", "If workers never [nội dung] switch off"),
 ("can pull a [nội dung] from work", "can pull a [nội dung] away from work"),
 ("does not fully [nội dung].", "does not fully offset [nội dung]."),
]
# de95 wrong-sentence ideas: idea describes a different sentence.
DE95_IDEA_EN = {
 "Healthy eating and regular exercise act on risks that people can influence every day, whereas genes and medical care cannot substitute for those daily choices.",
 "Even for someone with an inherited risk, a balanced diet and regular activity can improve blood pressure, blood-sugar control and physical fitness, so the habits remain essential rather than optional.",
 "Genetics may set different limits for each person, but that bounded concession does not remove the need for the habits that protect health within those limits.",
 "Medical treatment likewise works best alongside, not instead of, a healthy diet and regular exercise, because treatment cannot by itself supply daily nutrition or physical activity.",
 "Even people who follow similar diets and exercise routines can face different inherited risks, but each person still needs healthy habits to control the part of risk that daily choices can influence.",
 "For example, an active person with an inherited heart disorder may need specialist treatment, yet regular activity and a balanced diet remain essential parts of protecting that person's health.",
 "This variation shows only that healthy behaviour is not a complete explanation of longevity; it does not make diet and exercise optional or a substitute for medical care.",
}

def make_structure(en, words):
    """Blank 2-3 content-noun heads; keep a grammatical frame."""
    ms=list(TOK.finditer(en))
    cand=[]
    for cue in words:
        ct=toks(cue)
        if ct and is_head_noun(ct[-1].lower()):
            cand.append(ct[-1].lower())
    chosen=[]
    out=en
    for w in cand:
        if len(chosen)>=3:
            break
        # blank last occurrence of the cue head noun
        pat=re.compile(r"\b"+re.escape(w)+r"\b",re.I)
        hits=list(pat.finditer(out))
        if hits:
            m=hits[-1]
            out=out[:m.start()]+PH+out[m.end():]
            chosen.append(w)
    if PH not in out:
        for m in reversed(ms):
            w=m.group().lower()
            if len(w)>=5 and is_head_noun(w):
                out=en[:m.start()]+PH+en[m.end():]
                break
    return out

def idea_for(title, vi, old_idea):
    core=vi.strip().rstrip(".")
    core=re.sub(r"^(Ví dụ|Chẳng hạn),\s*","",core)
    if core:
        core=core[0].upper()+core[1:]
    suffix=" (ý chính)" if old_idea.strip().endswith("(ý chính)") else ""
    return f"{title}: {core}{suffix}"

# ------------------------------------------------------------- A detectors
def a_detectors(data):
    cats={"attr_vague_some":[],"should_weakened_may_can":[],
          "degree_hedged":[],"added_all_unrestricted_personal":[]}
    for tid,t in data.items():
        q=t["question"]; seen=set()
        for sname,s in t["stances"].items():
            r=s.get("intro",{}).get("intro1")
            if not r or r["en"] in seen:
                continue
            seen.add(r["en"]); en=r["en"]
            if re.search(r"\bsome (people|believe|think|argue|say|suggest|claim|experts)\b|\bothers\b",q,re.I):
                if re.search(r"\b(is said|it is (argued|claimed|suggested)|sometimes (argued|claimed)|common argument|are claimed|is claimed|presented as)\b",en,re.I) \
                   and not re.search(r"\bsome\b|\bothers\b",en,re.I):
                    cats["attr_vague_some"].append((tid,en))
                if not re.search(r"\b(some|others|different views|whether|debate|viewpoint|critics|supporters|oppose|defended|dismissed|favoured|prefer|maintain|argue|believe|think|claim|suggest|regard|hold)\b",en,re.I):
                    cats["attr_vague_some"].append((tid,en))
            if re.search(r"\bshould\b",q,re.I) and not re.search(r"\b(should|ought|must)\b",en,re.I) \
               and re.search(r"\b(may|can|could|would)\b",en,re.I):
                cats["should_weakened_may_can"].append((tid,en))
            if re.search(r"\b(main|most|best|will|only|mainly|greater)\b",q,re.I):
                deg=re.search(r"\b(main|primary|chiefly|mainly|most|greatest|best|will|only|sole|greater|more important than ever|no further need|no longer|alone)\b",en,re.I)
                if not deg and re.search(r"\b(often|much|can|may|usually|commonly|generally)\b",en,re.I):
                    cats["degree_hedged"].append((tid,en))
            for w in ("all","unrestricted","personal","everyone","anywhere"):
                if re.search(rf"\b{w}\b",en,re.I) and not re.search(rf"\b{w}\b",q,re.I) \
                   and not (w in ("all","everyone") and re.search(r"\b(all|any|every|anyone|everyone)\b",q,re.I)) \
                   and not (w=="personal" and re.search(r"\bpersonal\b",q,re.I)):
                    cats["added_all_unrestricted_personal"].append((tid,en))
                    break
    return cats

# Integrator fold-back: four A intro1 rewrites copied the
# question verbatim (verbatimIntro1 x11: de12/de37/de64/de81).
# Paraphrased intro1s, attribution/degree/scope kept, distinct
# from both Tab1 paraphrases.  Keyed by the verbatim EN.
INTRO_FIX32 = {
    "Some people argue that the main purpose of advertising "
    "is to increase sales of products that people do not "
    "really need.":
    ("Advertising's main purpose, some people argue, is to "
     "boost sales of products people do not really need.",
     "Mục đích chính của quảng cáo, một số người cho rằng, "
     "là thúc đẩy doanh số của những sản phẩm người ta không "
     "thực sự cần.",
     ["main purpose", "boost sales of products"],
     "Advertising's main [nội dung], some people argue, is "
     "to boost [nội dung] of products people do not really "
     "need."),
    "Some people believe that young people who commit "
    "serious crimes should be punished in the same way as "
    "adults.":
    ("Young offenders who commit serious crimes should "
     "receive the same punishment as adults, some people "
     "believe.",
     "Người trẻ phạm tội nghiêm trọng nên nhận hình phạt "
     "giống người trưởng thành, một số người tin như vậy.",
     ["serious crimes", "same punishment as adults"],
     "Young offenders who commit serious [nội dung] should "
     "receive the same [nội dung] as adults, some people "
     "believe."),
    "Some people think charitable organisations should only "
    "help people in their own country, while others believe "
    "they should provide aid to anyone in great need, "
    "regardless of where they live.":
    ("Charities should help only people in their own "
     "country, some think, whereas others believe aid should "
     "go to anyone in great need, wherever they live.",
     "Tổ chức từ thiện chỉ nên giúp người trong nước mình, "
     "một số người nghĩ vậy, trong khi những người khác tin "
     "viện trợ nên đến với bất kỳ ai thực sự cần, bất kể họ "
     "sống ở đâu.",
     ["only people in their own country",
      "anyone in great need"],
     "Charities should help only people in their own "
     "[nội dung], some think, whereas others believe "
     "[nội dung] should go to anyone in great need, wherever "
     "they live."),
    "Some people think governments should subsidise fruit "
    "and vegetables to make healthy food more affordable, "
    "while others argue that unhealthy food should be taxed "
    "instead.":
    ("Governments should subsidise fruit and vegetables so "
     "healthy food becomes more affordable, some think, "
     "while others argue for taxing unhealthy food instead.",
     "Chính phủ nên trợ giá trái cây và rau quả để thực phẩm "
     "lành mạnh có giá phải chăng hơn, một số người nghĩ vậy, "
     "trong khi những người khác ủng hộ đánh thuế thực phẩm "
     "không lành mạnh thay vào đó.",
     ["subsidise fruit and vegetables",
      "taxing unhealthy food instead"],
     "Governments should subsidise fruit and [nội dung] so "
     "healthy food becomes more affordable, some think, "
     "while others argue for taxing unhealthy food instead."),
}

def transform(data):
    changes=[]; errors=[]
    # --- A replacements (exact EN, stance-aware)
    found=set()
    for p,topic,stance,r in records(data):
        tid=p.split("/")[0]
        for idx,(t_tid,staces,old,new_en,new_vi,new_words) in enumerate(A_REPL):
            if tid!=t_tid or (staces is not None and stance not in staces):
                continue
            if r["en"]==new_en or r["en"] in {
                    v[0] for v in INTRO_FIX32.values()}:
                found.add(idx); continue
            if r["en"]!=old:
                continue
            found.add(idx)
            old_r=copy.deepcopy(r)
            r["en"]=new_en; r["vi"]=new_vi; r["words"]=sort_cues(list(new_words),new_en)
            r["idea"]=idea_for(r["title"],new_vi,old_r["idea"])
            r["structure"]=make_structure(new_en,new_words)
            for f in ("en","vi","idea","words","structure"):
                if old_r[f]!=r[f]:
                    changes.append((p,f,old_r[f],r[f],"A"))
            for cue in new_words:
                if cue.lower() not in new_en.lower() or classify(cue,new_en):
                    errors.append((p,"A cue invalid",cue,new_en))
    for idx,(t_tid,staces,old,new_en,new_vi,new_words) in enumerate(A_REPL):
        if idx not in found:
            errors.append((t_tid,"A replacement not found (old or new)",old,new_en))
    # --- de52 titles / structures, de95 ideas
    for p,topic,stance,r in records(data):
        tid=p.split("/")[0]
        if tid=="de52" and r["en"] in DE52_TITLE and r["title"]=="Giới hạn/điều kiện":
            old_t,old_i=r["title"],r["idea"]
            r["title"]=DE52_TITLE[r["en"]]
            r["idea"]=idea_for(r["title"],r["vi"],old_i)
            changes.append((p,"title",old_t,r["title"],"E_de52_title"))
            if old_i!=r["idea"]:
                changes.append((p,"idea",old_i,r["idea"],"E_de52_title"))
        if tid=="de52":
            for old_s,new_s in DE52_STRUCT:
                if old_s in r["structure"]:
                    nv=r["structure"].replace(old_s,new_s)
                    changes.append((p,"structure",r["structure"],nv,"E_de52_structure"))
                    r["structure"]=nv
        if tid=="de95" and r["en"] in DE95_IDEA_EN:
            nv=idea_for(r["title"],r["vi"],r["idea"])
            if nv!=r["idea"]:
                changes.append((p,"idea",r["idea"],nv,"E_de95_idea"))
                r["idea"]=nv
    # --- E strict cues, all records
    for p,topic,stance,r in records(data):
        new_words=[]; touched=False
        others=[c for c in r["words"] if classify(c,r["en"]) is None]
        for cue in r["words"]:
            cat=classify(cue,r["en"])
            if cat is None:
                new_words.append(cue); continue
            rep=regenerate(cue,r["en"],others+new_words)
            if not rep or classify(rep,r["en"]) or not span_valid(rep,r["en"]):
                errors.append((p,"cue regen failed",cue,rep))
                new_words.append(cue); continue
            touched=True
            changes.append((p,"words",cue,rep,f"E_cue_{cat}"))
            new_words.append(rep)
        if touched:
            ordered=sort_cues(new_words,r["en"])
            if not ordered:
                errors.append((p,"words empty after regen",r["words"],new_words))
            else:
                if ordered!=new_words:
                    # dropped duplicate/overlap cues are part of the fix
                    pass
                r["words"]=ordered
    # --- Integrator fold-back (round32 sync pre-check): primary
    # cues the strict detector passed but check.js guards caught.
    # Possessive-boundary cues (de86 intro1 x4, de71 alt) expanded
    # to the full NP/VP incl. possessive head; de68 "go on" severed
    # from its to-infinitive (truncated/severed guards) completed;
    # de97 "complete qualifications and broaden" dangling verb
    # replaced by the complete VP.  ("schooling/school until 18"
    # cues are complete -- 18 is the complement; the check.js
    # severed detector now tokenises numerals instead of flagging
    # them.)  Structure frames regenerated for EN-changed records
    # masked a gerund-noun / "need" / subject head "people"
    # (structureCollapse x25 in 2025): unmask that head and mask a
    # different content noun, frame otherwise unchanged.
    CUE_FIX32 = {
        "Governments, some believe, ought to meet university "
        "students' tuition charges in full.":
        ["university students' tuition charges in full"],
        "Cancelling that discretionary trip is a cleaner saving "
        "than penalising the same employees' daily drive to the "
        "office.":
        ["penalising the same employees' daily drive"],
        "Most offenders released from prison go on to commit "
        "further crimes, according to recent research.":
        ["go on to commit further crimes"],
    }
    STRUCT_FIX32 = {
        "For example, a hospital recruiting a fully trained "
        "specialist for a complex clinical role needs deep "
        "expertise, so additional subjects must not displace the "
        "clinical training that produces it.":
        "For example, a hospital recruiting a fully trained "
        "[nội dung] for a complex clinical role needs deep "
        "[nội dung], so additional subjects must not displace "
        "the clinical training that produces it.",
        "Some people argue that the main purpose of advertising "
        "is to increase sales of products that people do not "
        "really need.":
        "Some people argue that the main [nội dung] of "
        "advertising is to increase [nội dung] of products that "
        "people do not really need.",
        "More importantly, the main purpose of advertising is to "
        "increase sales of products people do not genuinely "
        "need, rather than simply to inform buyers.":
        "More importantly, the main [nội dung] of advertising "
        "is to increase [nội dung] of products people do not "
        "genuinely need, rather than simply to inform buyers.",
        "Supporters of punishing young people in the same way "
        "as adults argue that serious crimes committed by young "
        "people should attract exactly the same punishment.":
        "Supporters of punishing young people in the same way "
        "as adults argue that serious crimes committed by young "
        "people should attract exactly the same [nội dung].",
        "Those who think viewing time has the greater influence "
        "argue that the amount of time children spend watching "
        "television matters more because excessive viewing "
        "damages their cognitive, physical, and social "
        "development.":
        "Those who think viewing time has the greater "
        "[nội dung] argue that the amount of time children "
        "spend watching television matters more because "
        "excessive viewing damages their cognitive, physical, "
        "and social [nội dung].",
        "I believe the amount of time children spend watching "
        "television has the stronger influence because excessive "
        "viewing reduces time for sleep, exercise and social "
        "contact.":
        "I believe the amount of time children spend watching "
        "television has the stronger [nội dung] because "
        "excessive viewing reduces time for sleep, exercise and "
        "social [nội dung].",
        "Some people think charitable organisations should only "
        "help people in their own country, while others believe "
        "they should provide aid to anyone in great need, "
        "regardless of where they live.":
        "Some people think charitable organisations should only "
        "help people in their own [nội dung], while others "
        "believe they should provide [nội dung] to anyone in "
        "great need, regardless of where they live.",
        "Some claim that, because historical objects and works "
        "of art can be viewed online, there will be no further "
        "need for public museums or art galleries.":
        "Some claim that, because historical objects and works "
        "of art can be viewed online, there will be no further "
        "need for public [nội dung] or [nội dung] galleries.",
        # Possessive head masked leaving a stranded apostrophe:
        "Governments, some believe, ought to meet university "
        "students' tuition charges in full.":
        "Governments, some believe, ought to meet university "
        "students' tuition [nội dung] in full.",
        "Cancelling that discretionary trip is a cleaner saving "
        "than penalising the same employees' daily drive to the "
        "office.":
        "Cancelling that discretionary [nội dung] is a cleaner "
        "saving than penalising the same employees' daily "
        "[nội dung] to the [nội dung].",
    }
    for p,topic,stance,r in records(data):
        if r["en"] in INTRO_FIX32:
            en,vi,words,structure=INTRO_FIX32[r["en"]]
            old_r=copy.deepcopy(r)
            r["en"]=en; r["vi"]=vi; r["words"]=list(words)
            r["structure"]=structure
            r["idea"]=idea_for(r["title"],vi,old_r["idea"])
            for f in ("en","vi","idea","words","structure"):
                if old_r[f]!=r[f]:
                    changes.append((p,f,old_r[f],r[f],
                                    "integrator_intro"))
        if r["en"] in CUE_FIX32 and r["words"]!=CUE_FIX32[r["en"]]:
            changes.append((p,"words",r["words"],
                            CUE_FIX32[r["en"]],"integrator_cue"))
            r["words"]=list(CUE_FIX32[r["en"]])
        if "complete qualifications and broaden" in r["words"]:
            nv=["broaden opportunities" if c==
                "complete qualifications and broaden" else c
                for c in r["words"]]
            changes.append((p,"words",r["words"],nv,
                            "integrator_cue"))
            r["words"]=nv
        if r["en"] in STRUCT_FIX32 \
                and r["structure"]!=STRUCT_FIX32[r["en"]]:
            changes.append((p,"structure",r["structure"],
                            STRUCT_FIX32[r["en"]],
                            "integrator_structure"))
            r["structure"]=STRUCT_FIX32[r["en"]]
    return changes,errors

def touched_cue_check(data, touched):
    bad=[]
    for p,topic,stance,r in records(data):
        if p not in touched:
            continue
        idx=[r["en"].lower().find(c.lower()) for c in r["words"]]
        if any(i<0 for i in idx):
            bad.append((p,"cue not verbatim",r["words"]))
        if idx!=sorted(idx):
            bad.append((p,"cue order",r["words"]))
        spans=sorted((i,i+len(c)) for i,c in zip(idx,r["words"]))
        if any(spans[i][1]>spans[i+1][0] for i in range(len(spans)-1)):
            bad.append((p,"cue overlap",r["words"]))
        if not r["words"]:
            bad.append((p,"empty words",[]))
        for c in r["words"]:
            if classify(c,r["en"]):
                bad.append((p,"cue still strict-failing",c,classify(c,r["en"])))
    return bad

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--dry-run",action="store_true")
    ap.add_argument("--verbose",action="store_true")
    args=ap.parse_args()
    data=json.loads(SRC.read_text(encoding="utf-8"))
    before_a=a_detectors(data); before_cue=cue_detectors(data)
    work=copy.deepcopy(data)
    changes,errors=transform(work)
    after_a=a_detectors(work); after_cue=cue_detectors(work)
    touched={c[0] for c in changes if c[1]=="words"}
    bad=touched_cue_check(work,touched)
    print("=== changes by category ===")
    for k,v in sorted(Counter(c[4] for c in changes).items()):
        print(f"  {k}: {v}")
    print("=== changes by field ===")
    for k,v in sorted(Counter(c[1] for c in changes).items()):
        print(f"  {k}: {v}")
    sync=sum(1 for c in changes if c[1] in {"en","vi","title","label"})
    aux=sum(1 for c in changes if c[1] in {"idea","words","structure"})
    print(f"sync slots (en/vi/title/label): {sync}; aux slots (idea/words/structure): {aux}; total changes: {len(changes)}; touched records: {len({c[0] for c in changes})}")
    print("=== A intro1 detectors before -> after ===")
    for k in before_a:
        print(f"  {k}: {len(before_a[k])} -> {len(after_a[k])} {after_a[k][:5]}")
    print("=== strict cue detectors before -> after ===")
    for k in sorted(set(before_cue)|set(after_cue)):
        print(f"  {k}: {len(before_cue.get(k,[]))} -> {len(after_cue.get(k,[]))}")
        for p,cue in after_cue.get(k,[])[:10]:
            print(f"    residual {p} | {cue}")
    print(f"touched-cue verbatim/order/overlap/strict bad: {len(bad)} {bad[:10]}")
    print(f"errors: {len(errors)}")
    for e in errors[:30]:
        print("  ERR",e)
    if args.verbose:
        print("=== all changes ===")
        for p,f,old,new,cat in changes:
            print(f"{cat} {p} {f}: {old!r} -> {new!r}")
    if errors or bad:
        print("REFUSING to write: errors present",file=sys.stderr)
        return 1
    if args.dry_run:
        print("dry-run: no write")
        return 0
    if changes:
        SRC.write_text(json.dumps(work,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(f"wrote {SRC}")
    else:
        print("no changes (idempotent no-op)")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
