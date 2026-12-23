#!/usr/bin/env python3
"""Generate tab-3 cloze + assembly overlay data for academic-v2.json.

Deterministic, offline, stdlib-only. Exercises are generated from each
record's own example sentence (never at render time):

- Cloze blanks a structural element only (linker / verb pattern /
  collocation head / dependent preposition). It is an exact-recall
  exercise for the model sentence (the UI says so): accepted answers are
  the original plus a conservative, hand-checked variant group where
  every listed variant substitutes grammatically in the same slot
  without changing stance strength; when no safe variant exists the
  answer list contains the original alone. Hints name the actual blank
  type in context (verb / adjective modifier / noun / gerund /
  participle), never a guessed part of speech.
- Assembly chunks follow syntactic/semantic boundaries (linker,
  subordinate/relative/coordinate clause, subject NP, verb phrase,
  that-clause, PP/adverbial), 3-6 chunks per sentence. Grading data is a
  partial order: non-movable chunks keep their relative order. A chunk
  is movable ONLY if it is a frontable subordinate/adverbial element:
  a sentence-initial linker, concession/condition/reason clause or
  adverbial/PP, or a final although/because/if-type clause that
  attaches to the main clause. Coordinate clauses (but/and/or/yet/so),
  when-clauses (fronting/finalising changes time/attachment meaning),
  final while-contrast clauses and whole main clauses are NEVER
  movable.
- Records where no safe cloze/assembly exists get an explicit null plus a
  Vietnamese reason instead of a fabricated exercise.

Idempotent: re-running recomputes from en/words/tab2 terms and overwrites
the cloze/assembly fields. Run after fix/merge.py:
    python3 fix/cloze_assembly.py && node check.js
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- lexicon
LINKER_GROUPS = [
    (["for example", "for instance"], "linker"),
    (["however", "nevertheless", "nonetheless"], "linker"),
    (["moreover", "furthermore", "in addition"], "linker"),
    (["therefore", "consequently", "as a result", "thus", "hence",
      "for this reason"], "linker"),
    (["in contrast", "by contrast"], "linker"),
    (["indeed", "in fact"], "linker"),
    (["in conclusion", "to conclude", "in summary", "to sum up"], "linker"),
    (["on balance", "all things considered"], "linker"),
    (["overall", "on the whole"], "linker"),
    (["admittedly", "to be fair"], "linker"),
    (["more importantly", "above all"], "linker"),
    (["in practice"], "linker"),
    (["meanwhile"], "linker"),
    (["in other words"], "linker"),
    (["at the same time"], "linker"),
]
LINKER_HINT = {
    "for example": "Từ nối mở đầu một ví dụ minh họa cho ý trước đó.",
    "for instance": "Từ nối mở đầu một ví dụ minh họa cho ý trước đó.",
    "however": "Từ nối tương phản với ý vừa nêu ở câu trước.",
    "nevertheless": "Từ nối tương phản với ý vừa nêu ở câu trước.",
    "nonetheless": "Từ nối tương phản với ý vừa nêu ở câu trước.",
    "moreover": "Từ nối bổ sung thêm một ý cùng hướng.",
    "furthermore": "Từ nối bổ sung thêm một ý cùng hướng.",
    "in addition": "Từ nối bổ sung thêm một ý cùng hướng.",
    "therefore": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "consequently": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "as a result": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "thus": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "hence": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "for this reason": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "in contrast": "Từ nối đối chiếu hai phía trái ngược nhau.",
    "by contrast": "Từ nối đối chiếu hai phía trái ngược nhau.",
    "indeed": "Từ nối nhấn mạnh, khẳng định mạnh hơn ý trước.",
    "in fact": "Từ nối nhấn mạnh, khẳng định mạnh hơn ý trước.",
    "in conclusion": "Từ nối mở đầu câu kết luận của bài.",
    "to conclude": "Từ nối mở đầu câu kết luận của bài.",
    "in summary": "Từ nối mở đầu câu kết luận của bài.",
    "to sum up": "Từ nối mở đầu câu kết luận của bài.",
    "on balance": "Cụm cân trọng lượng hai phía trước khi chốt lập trường.",
    "all things considered": "Cụm cân trọng lượng hai phía trước khi chốt lập trường.",
    "overall": "Từ nối tổng kết toàn bộ lập luận.",
    "on the whole": "Từ nối tổng kết toàn bộ lập luận.",
    "admittedly": "Trạng từ nhượng bộ: thừa nhận điểm đúng của phía đối lập.",
    "to be fair": "Cụm nhượng bộ: thừa nhận điểm đúng của phía đối lập.",
    "more importantly": "Cụm nhấn mạnh ý quan trọng hơn ý vừa nêu.",
    "above all": "Cụm nhấn mạnh ý quan trọng hơn ý vừa nêu.",
    "in practice": "Cụm chuyển từ lý thuyết sang thực tế áp dụng.",
    "meanwhile": "Từ nối chỉ diễn biến song song hoặc phía còn lại.",
    "in other words": "Cụm diễn đạt lại ý trước bằng cách nói khác.",
    "at the same time": "Cụm vừa bổ sung vừa giới hạn ý trước.",
}

# verb + that: only variants that keep grammar and stance strength
VERB_THAT_GROUPS = [
    ["argue", "contend", "maintain"],
    ["argues", "contends", "maintains"],
    ["argued", "contended", "maintained"],
    ["suggest", "indicate"],
    ["suggests", "indicates"],
    ["show", "demonstrate"],
    ["shows", "demonstrates"],
    ["acknowledge", "recognise", "accept"],
    ["acknowledges", "recognises", "accepts"],
    ["believe"],
    ["believes"],
    ["agree"],
    ["disagree"],
    ["claim"],
    ["claims"],
    ["assert", "maintain"],
    ["note", "observe"],
    ["find", "discover"],
    ["mean"],
    ["means"],
]

# dependent prepositions: (head pattern, preposition, extra accepted)
PREP_PATTERNS = [
    (r"depend(?:s|ed)?", "on"), (r"rely|relies|relied", "on"),
    (r"focus(?:es|ed)?", "on"), (r"linked", "to"), (r"associated", "with"),
    (r"responsible", "for"), (r"capable", "of"), (r"aware", "of"),
    (r"benefit(?:s|ed)?", "from"), (r"suffer(?:s|ed)?", "from"),
    (r"access", "to"), (r"impact", "on"), (r"effect", "on"),
    (r"influence", "on"), (r"increase", "in"), (r"decrease", "in"),
    (r"rise", "in"), (r"fall", "in"), (r"reason", "for"),
    (r"solution", "to"), (r"interest", "in"), (r"demand", "for"),
    (r"need", "for"), (r"lack", "of"), (r"lead(?:s)?", "to"),
    (r"result(?:s)?", "in"), (r"contribute(?:s|d)?", "to"),
    (r"based", "on"), (r"related", "to"), (r"similar", "to"),
    (r"different", "from"), (r"essential", "for"), (r"important", "for"),
    (r"useful", "for"), (r"necessary", "for"), (r"harmful", "to"),
    (r"beneficial", "to"), (r"approach", "to"), (r"response", "to"),
    (r"alternative", "to"), (r"committed", "to"), (r"opposed", "to"),
    (r"exposed", "to"), (r"vulnerable", "to"), (r"eligible", "for"),
    (r"known", "for"), (r"proud", "of"), (r"afraid", "of"),
    (r"attitude", "towards"), (r"attitude", "toward"),
    (r"consist(?:s)?", "of"), (r"belong(?:s)?", "to"),
    (r"refer(?:s)?", "to"), (r"apply|applies", "to"),
    (r"protect(?:s|ed)? .{0,40}?", "from"),
    (r"prevent(?:s|ed)? .{0,40}?", "from"),
]

# adjective collocation heads with safe in-slot variants (before a noun)
ADJ_GROUPS = [
    ["significant", "substantial", "considerable"],
    ["essential", "vital", "crucial"],
    ["effective"],
    ["valuable"],
    ["limited", "restricted"],
    # growing/increasing are NOT a free adjective group: "increasing
    # old" and "increasing seasons" are invalid. They are handled by a
    # context whitelist in collocation_variants().
    ["demanding", "challenging"],
]

# Collocation-head synonyms that are safe ONLY with the listed objects
# (checked against the words following the blank). Exact-recall variants,
# not free paraphrase: stance verbs (agree/disagree/believe) and
# causatives (make/leave/let) deliberately have no group.
COLLOCATION_SYNONYMS = [
    ("reduce", ["lower", "decrease"],
     r"risk|costs?|pressure|emissions?|pollution|dependence|reliance|"
     r"number|amount|rate|level|burden|stress|waste|consumption|"
     r"inequality|gap|demand|congestion|crime|poverty|unemployment"),
    ("lower", ["reduce", "decrease"],
     r"risk|costs?|pressure|emissions?|pollution|dependence|reliance|"
     r"number|amount|rate|level|burden|stress|waste|consumption|"
     r"inequality|gap|demand|congestion|crime|poverty|unemployment"),
    ("increase", ["raise"],
     r"awareness|standards?|numbers?|costs?|prices?|rates?|levels?|"
     r"income|tax|demand|pressure|risk|chances?|likelihood|access"),
    ("improve", ["enhance"],
     r"quality|standards?|skills?|health|learning|outcomes?|access|"
     r"efficiency|performance|understanding|concentration|well-being"),
    ("develop", ["build"],
     r"skills?|understanding|abilities|relationships?|habits?|"
     r"confidence|knowledge|competence|resilience"),
    ("build", ["develop"],
     r"skills?|understanding|abilities|relationships?|habits?|"
     r"confidence|knowledge|competence|resilience"),
    ("provide", ["offer"],
     r"opportunities|support|access|services|benefits|incentives|"
     r"protection|training|welfare|guidance|information"),
    ("offer", ["provide"],
     r"opportunities|support|access|services|benefits|incentives|"
     r"protection|training|welfare|guidance|information"),
    ("create", ["generate"],
     r"jobs|opportunities|income|revenue|wealth|pressure|stress|demand"),
    ("produce", ["generate"],
     r"pollution|benefits|income|revenue|waste|emissions|results"),
    ("cause", ["lead to"],
     r"congestion|damage|problems?|harm|stress|pollution|delays?|"
     r"inequality|conflict"),
    ("require", ["need"],
     r"knowledge|training|skills?|support|investment|effort|time|"
     r"resources|attention|care"),
    ("identify", ["recognise"],
     r"damage|problems?|needs|risks?|weaknesses|strengths|priorities"),
    ("maintain", ["preserve"],
     r"quality|standards?|relationships?|independence|integrity|"
     r"traditions?|contact"),
    ("strengthen", ["reinforce"],
     r"bonds|relationships?|standards?|protection|security|"
     r"communities|institutions"),
    ("support", ["promote"],
     r"learning|loyalty|engagement|development|growth|well-being|"
     r"participation|inclusion"),
    ("encourage", ["promote"],
     r"participation|study|learning|development|cooperation|"
     r"independence|responsibility"),
    # prevent != avoid with an experiencer object: charities prevent
    # mass suffering (stop others suffering), they do not "avoid" it.
    ("prevent", ["avoid"],
     r"damage|harm|waste|pollution|conflict|delays?|loss"),
    ("achieve", ["reach"],
     r"goals?|standards?|competence|success|balance|independence"),
    ("face", ["encounter"],
     r"shortages|problems?|difficulties|challenges|pressure|"
     r"competition|discrimination"),
    ("gain", ["obtain"],
     r"support|experience|access|knowledge|confidence|independence|"
     r"qualifications?"),
    ("meet", ["satisfy"],
     r"needs|demands|requirements|standards|criteria|expectations"),
    ("remain", ["stay"], r"essential|necessary|important|relevant|"
     r"competitive|independent|healthy|active"),
    ("remains", ["stays"], r"essential|necessary|important|relevant|"
     r"competitive|independent|healthy|active"),
    ("reveal", ["show"], r"little|problems?|weaknesses|patterns?|"
     r"differences|risks?"),
    ("complete", ["finish"], r"tasks?|courses?|training|assignments?|"
     r"programmes?|projects?"),
    ("providing", ["offering"],
     r"support|access|services|opportunities|training|guidance|"
     r"information|protection"),
    ("direct", ["face-to-face"], r"interaction|contact|communication"),
    ("take", ["assume"], r"responsibility"),
    ("keep", ["retain"], r"rewards|income|profits|control|independence"),
]

VERB_BASES = """verify prioritise prioritize get guarantee enjoy exploit concentrate favour favor oppose underpin reveal miss place
permit distort regulate recycle enter matter address suit label link serve connect relate
combine separate divide distinguish differentiate classify categorise categorize rank rate
score grade mark test examine inspect review revise edit draft compose summarise summarize
paraphrase quote cite reference mention state declare announce report claim argue contend
assert maintain insist deny admit concede accept reject approve disapprove endorse condemn
criticise criticize praise blame thank apologise apologize congratulate encourage discourage
motivate inspire persuade convince influence affect impact shape mould mold transform convert
adapt adjust modify alter vary differ resemble match suit fit belong consist comprise contain
include involve entail require demand need lack possess own hold retain keep maintain preserve
conserve protect defend guard shield secure ensure guarantee promise commit pledge undertake
attempt try manage fail succeed achieve accomplish complete finish start begin continue resume
pause delay postpone cancel abandon quit cease stop prevent avoid escape resist withstand
tolerate bear endure suffer experience undergo face encounter meet confront challenge overcome
solve resolve settle decide determine choose select pick prefer favour favor opt elect appoint
dismiss hire employ recruit train educate teach instruct coach mentor guide lead direct manage
supervise monitor observe watch notice perceive sense feel hear see smell taste touch recognise
recognize identify detect discover find locate track trace follow pursue chase seek search
explore investigate research study analyse analyze examine assess evaluate measure calculate
estimate predict forecast anticipate expect imagine suppose assume believe think consider regard
deem view perceive interpret understand realise realize know remember recall forget learn memorise
memorize practise rehearse repeat revise review read write speak listen talk discuss
debate argue negotiate communicate interact socialise socialize cooperate collaborate compete
participate engage involve contribute volunteer donate fund sponsor support assist help aid
serve provide supply deliver offer give grant award allocate distribute share divide split
combine merge unite join connect link attach detach separate isolate exclude include involve
argue contend claim believe agree disagree accept maintain assert suggest indicate
show demonstrate acknowledge recognise recognize note find mean change develop improve reduce
increase raise lower support provide offer give make take create cause lead allow help keep
gain build maintain promote encourage prevent avoid achieve meet face pose play set bring
ensure strengthen weaken damage harm benefit affect influence shape determine require involve
include justify consume distract broaden narrow widen deepen limit restrict expand extend
protect preserve threaten undermine enhance foster cultivate generate produce deliver receive
obtain acquire develop learn teach study work live depend rely focus result contribute consist
belong refer apply relate differ vary remain become seem appear tend continue begin start stop
finish choose decide prefer expect hope wish want need try attempt manage fail succeed refuse
agree prepare plan aim seek struggle cope deal handle treat consider regard view see hear feel
lose win pay spend save earn cost sell buy use utilise utilize employ adopt introduce implement
establish found design organise organize arrange conduct perform carry undertake pursue engage
participate contribute volunteer travel move settle migrate return visit stay leave arrive
enter join attend graduate qualify train practise practice exercise compete cooperate communicate
interact socialise socialize behave act react respond adapt adjust survive thrive grow decline
fall rise drop climb recover suffer recover heal cure treat diagnose prevent detect monitor
measure assess evaluate compare contrast distinguish identify recognise classify describe explain
analyse analyze examine investigate research explore discover invent innovate design build
construct repair maintain operate drive ride fly sail walk run cycle swim play watch read write
speak listen talk discuss debate present report publish broadcast advertise promote market sell
govern rule regulate control manage administer enforce punish reward protect defend attack invade
occupy liberate elect appoint dismiss resign vote campaign protest demonstrate march strike
pollute contaminate recycle conserve waste emit absorb release trap reflect radiate heat cool
melt freeze evaporate condense dissolve mix combine separate divide multiply add subtract
calculate estimate predict forecast expect anticipate prepare plan budget invest borrow lend owe
afford charge fine tax subsidise subsidize fund finance insure guarantee compensate refund
justify explain account apologise apologize blame criticise criticize praise condemn approve
oppose resist challenge question doubt trust suspect assume suppose imagine realise realize
understand know remember forget recall recognise notice observe perceive sense detect
justify outweigh outweigh outweigh serve function operate perform behave respond react
signal indicate represent reflect embody illustrate exemplify symbolise symbolize
distract divert shift transfer transform convert adapt modify alter revise reform reshape
attract turn deteriorate sustain overlook coordinate replace ask borrow lend rent hire fire
force correct slow speed widen narrow deepen broaden strengthen weaken sharpen soften harden
disadvantage cut set put hit let read run come go see know show say get take make give bring teach think buy sell pay spend keep feel leave meet lose win grow become begin choose drive ride write speak break build send find hold stand understand lead mean deal catch seek fight draw wear fall rise
retire marry divorce graduate enrol enroll register vote elect appoint resign protest strike
collect ignore coincide entitle absorb strain outweigh guarantee safeguard overlook underestimate overestimate exist appear remain occur happen arise emerge differ matter belong consist depend seem
"""
IRREGULAR = {
    "make": "made", "take": "took", "give": "gave", "bring": "brought",
    "teach": "taught", "think": "thought", "buy": "bought", "sell": "sold",
    "pay": "paid", "spend": "spent", "keep": "kept", "feel": "felt",
    "leave": "left", "meet": "met", "lose": "lost", "win": "won",
    "grow": "grew", "become": "became", "begin": "began", "choose": "chose",
    "drive": "drove", "ride": "rode", "write": "wrote", "speak": "spoke",
    "break": "broke", "build": "built", "send": "sent", "spend": "spent",
    "find": "found", "hold": "held", "stand": "stood", "understand": "understood",
    "lead": "led", "mean": "meant", "deal": "dealt", "catch": "caught",
    "seek": "sought", "fight": "fought", "draw": "drew", "wear": "wore",
    "fall": "fell", "rise": "rose", "set": "set", "put": "put", "cut": "cut",
    "hit": "hit", "let": "let", "read": "read", "run": "ran", "come": "came",
    "go": "went", "see": "saw", "know": "knew", "show": "showed",
    "have": "had", "do": "did", "say": "said", "get": "got",
}
AUX = {"is", "are", "was", "were", "be", "been", "being", "am",
       "can", "cannot", "could", "may", "might", "must", "should", "would", "will",
       "shall", "has", "have", "had", "do", "does", "did"}
MODALS = {"can", "cannot", "could", "may", "might", "must", "should", "would", "will", "shall"}


def verb_forms(base):
    forms = {base}
    if base.endswith(("s", "x", "z", "ch", "sh")):
        forms.add(base + "es")
    elif base.endswith("y") and base[-2] not in "aeiou":
        forms.add(base[:-1] + "ies")
    else:
        forms.add(base + "s")
    if base in IRREGULAR:
        forms.add(IRREGULAR[base])
    elif base.endswith("e"):
        forms.add(base + "d")
    elif base.endswith("y") and base[-2] not in "aeiou":
        forms.add(base[:-1] + "ied")
    else:
        forms.add(base + "ed")
    if base.endswith("ie"):
        forms.add(base[:-2] + "ying")
    elif base.endswith("e") and not base.endswith("ee"):
        forms.add(base[:-1] + "ing")
    else:
        forms.add(base + "ing")
    return forms


VERB_FORMS = set()
for _b in set(VERB_BASES.split()):
    VERB_FORMS |= verb_forms(_b)
VERB_FORMS |= {"be", "been", "being", "is", "are", "was", "were", "has", "have", "had", "does", "did",
               "says", "said", "gets", "got", "goes", "went", "comes", "came",
               "sees", "saw", "knows", "knew", "takes", "makes", "gives",
               "outweighs", "outweighed", "justifies", "justified",
               "signals", "signalled", "represents", "represented"}

PHRASAL = {"set": "up", "carry": "out", "bring": "about", "lead": "to",
           "result": "in", "depend": "on", "focus": "on", "rely": "on",
           "consist": "of", "belong": "to", "refer": "to", "apply": "to",
           "deal": "with", "cope": "with", "contribute": "to"}

SUB_STARTERS = [
    ("even though", "concession_clause"), ("even if", "concession_clause"),
    ("although", "concession_clause"), ("whereas", "concession_clause"),
    ("while", "concession_clause"), ("because", "subordinate_clause"),
    ("since", "subordinate_clause"), ("unless", "condition_clause"),
    ("if", "condition_clause"), ("when", "subordinate_clause"),
    ("whenever", "subordinate_clause"), ("after", "subordinate_clause"),
    ("before", "subordinate_clause"), ("once", "subordinate_clause"),
    ("as", "subordinate_clause"), ("where", "subordinate_clause"),
    ("despite", "adverbial"), ("in spite of", "adverbial"),
    ("by", "adverbial"), ("without", "adverbial"), ("with", "adverbial"),
    ("for", "prepositional_phrase"), ("in", "prepositional_phrase"),
    ("on", "prepositional_phrase"), ("at", "prepositional_phrase"),
    ("from", "prepositional_phrase"), ("through", "adverbial"),
    ("during", "prepositional_phrase"), ("under", "prepositional_phrase"),
    ("over", "prepositional_phrase"), ("among", "prepositional_phrase"),
    ("between", "prepositional_phrase"),
]
# Final clauses that may move to the front. Deliberately absent:
# when (fronting changes time/attachment: "occupations that did not
# exist when..." / "even when..."), while (final while is contrast or a
# gerund adjunct attached to the preceding verb), so that (purpose vs
# result is ambiguous), and every coordinate starter (but/and/or/yet/so
# clauses are main clauses, not frontable subordinates).
FINAL_SUB = [
    ("even though", "concession_clause"), ("even if", "concession_clause"),
    ("although", "concession_clause"), ("whereas", "concession_clause"),
    ("because", "subordinate_clause"), ("since", "subordinate_clause"),
    ("unless", "condition_clause"), ("if", "condition_clause"),
]
FRONTABLE_FINAL_STARTERS = tuple(starter for starter, _ in FINAL_SUB)
# Sentence-initial discourse linkers that cannot trail at the end:
# "..., more importantly" / "..., in conclusion" / "..., as a
# result" are not natural final positions, so they are never movable.
NON_FINAL_LINKERS = {
    "more importantly", "above all", "in conclusion", "to conclude",
    "in summary", "to sum up", "as a result", "moreover",
    "furthermore", "in addition", "by contrast", "in contrast",
    "for this reason",
}
NEVER_MOVABLE_STARTERS = ("but", "and", "or", "yet", "so", "when",
                          "whenever")
LINKER_WORDS = {p for group, _ in LINKER_GROUPS for p in group}
ROLE_BY_STARTER = dict(SUB_STARTERS + FINAL_SUB)


def words_of(text):
    return re.findall(r"[A-Za-z][A-Za-z'’-]*", text)


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower()).rstrip(".")


def split_sentences(en):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z“\"])", en.strip())
    return [p.strip() for p in parts if p.strip()]


def find_span(en, phrase, start=0):
    m = re.search(r"(?<![A-Za-z0-9'’-])" + re.escape(phrase) +
                  r"(?![A-Za-z0-9'’-])", en[start:], re.I)
    if not m:
        return None
    s = start + m.start()
    return {"start": s, "end": s + len(phrase), "text": en[s:s + len(phrase)]}


def vocab_spans(en, terms):
    spans = []
    for term in terms:
        if not term or norm(term) in LINKER_WORDS:
            continue
        span = find_span(en, term.strip())
        if span:
            spans.append(span)
    return spans


def overlaps(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"]


# --- cloze hint: name the blank's actual type in context, not a guess ---
# Re-sample blockers fixed here: noun homographs hinted as verbs
# (disadvantages/waste/separate/work/practice/needs after a determiner
# or before a finite verb), gerund subjects/objects hinted as
# adjectives (building more roads is..., from seeking help), "work
# hard/long shifts" hinted as a noun modifier, past-tense "appeared"
# hinted as a participle, and predicative "crucial for" hinted as
# attributive. The parser below decides from the actual neighbours:
# determiner/quantifier before, finite verb after, preposition before
# a V-ing, subject NP before a V-ing postmodifier, and so on.
ADJ_SPANS = {
    "limited", "repeated", "shared", "supervised", "guided", "trained",
    "growing", "increasing", "rising", "demanding", "direct", "lower",
    "higher", "greater", "better", "worse", "free", "public", "private",
    "general", "specific", "serious", "common", "current", "recent",
    "future", "available", "possible", "necessary", "essential",
    "important", "significant", "effective", "valuable", "useful",
    "harmful", "beneficial", "responsible", "capable", "aware", "similar",
    "different", "related", "based", "focused", "combined", "detailed",
    "fixed", "mixed", "advanced", "experienced", "qualified", "skilled",
    "educated", "employed", "married", "single", "whole", "full", "main",
    "key", "major", "minor", "certain", "natural", "social", "local",
    "national", "international", "traditional", "modern", "strong",
    "weak", "high", "low", "large", "small", "long", "short", "complete",
    "open", "close", "clear", "safe", "healthy", "active", "independent",
    "competitive", "relevant", "sustainable", "affordable", "accessible",
    "vital", "crucial", "substantial", "considerable", "separate",
    "narrow", "own", "restricted", "challenging", "continuing",
    "remaining", "differing", "striking", "changing", "developing", "existing",
}
NOUN_MODIFIER_SPANS = {
    "learning", "teaching", "training", "working", "reading", "writing",
    "speaking", "listening", "housing", "transport", "research",
    "funding", "education", "health", "language", "family", "school",
    "student", "teacher", "parent", "child", "job", "work", "life",
    "waste", "reference", "train", "repair", "recycling",
}
NOUN_SPANS = NOUN_MODIFIER_SPANS | {
    "support", "use", "change", "increase", "decrease", "rise", "fall",
    "demand", "need", "needs", "lack", "access", "impact", "effect",
    "influence", "influences", "benefit", "benefits", "result",
    "results", "cost", "costs", "price", "rate", "rates", "level",
    "amount", "number", "part", "point", "case", "form", "type",
    "kind", "way", "means", "practice", "study", "process",
    "approach", "attempt", "effort", "view", "limit", "limits",
    "disadvantages", "advantages", "cycle", "accounts", "sense",
    "state", "aim", "campaign", "place", "report", "labels",
    "leave", "suffering", "separate",
}
# Nouns that can head the NP after an attributive adjective / noun
# modifier; used to tell "separate reason" (adjective) and "waste
# habits" (noun modifier) from a verb + object.
HEAD_NOUNS = {
    "habits", "material", "materials", "reduction", "reason", "reasons",
    "journey", "meal", "visit", "experience", "difficulties", "medium",
    "environment", "fluency", "facilities", "provider", "preference",
    "culture", "system", "point", "range", "service", "services",
    "alternative", "alternatives", "neglect", "purpose", "spending",
    "base", "reliance", "populations", "population", "agency", "trend",
    "contact", "use", "number", "cost", "costs", "situations",
    "threat", "choices", "needs", "sculpture", "jobs", "job", "task",
    "passage", "requirements", "seasons", "suburbs", "time", "skills",
    "support", "access", "quality", "standards", "level", "levels",
    "rate", "rates", "people", "students", "children", "workers",
    "technician", "workers", "collections", "roads", "tuition",
    "behaviour", "behavior", "help", "circumstances", "advice",
    "work", "control", "promotion", "products", "story", "products",
}
DETERMINERS = {"the", "a", "an", "this", "that", "these", "those", "their",
               "its", "his", "her", "our", "your", "my", "each", "every",
               "any", "some", "no", "other", "another", "more", "most",
               "many", "much", "few", "several", "all", "both", "such",
               "one", "two", "little", "less", "enough"}
PREPOSITIONS = {"in", "on", "at", "for", "with", "from", "by", "of", "to",
                "into", "through", "during", "against", "between", "among",
                "under", "over", "without", "within", "about", "as", "than",
                "towards", "toward", "upon", "despite", "across", "after",
                "before", "behind", "beyond", "near", "off", "onto",
                "throughout", "via", "per"}
GERUND_VERBS = {
    "stop", "stops", "start", "starts", "begin", "begins", "keep",
    "keeps", "avoid", "avoids", "enjoy", "enjoys", "support", "supports",
    "favour", "favours", "favor", "favors", "justify", "justifies",
    "fear", "fears", "consider", "considers", "involve", "involves",
    "include", "includes", "mean", "means", "finish", "finishes",
    "practise", "practises", "risk", "risks", "suggest", "suggests",
    "recommend", "recommends", "propose", "proposes", "admit", "admits",
    "deny", "denies", "imagine", "imagines", "miss", "misses",
    "resist", "resists", "tolerate", "tolerates", "spend", "spends",
    "spent", "difficulty", "busy", "worth", "believe", "believes",
    "think", "thinks", "argue", "argues", "claim", "claims",
}
ATTRIBUTIVE_ING = {
    "growing", "increasing", "rising", "changing", "demanding",
    "continuing", "remaining", "differing", "striking", "developing",
    "existing",
}
INTRANSITIVE_ED = {
    "appeared", "remained", "existed", "occurred", "happened", "arose",
    "emerged", "differed", "mattered", "belonged", "consisted",
    "depended", "resulted", "seemed", "became", "grew", "fell", "rose",
    "led", "went", "came", "stood", "sat", "lay", "died", "lived",
}
PARTICIPLE_ED = {
    "trained", "based", "linked", "associated", "exposed", "committed",
    "opposed", "related", "focused", "combined", "detailed", "fixed",
    "mixed", "advanced", "qualified", "skilled", "educated", "employed",
    "married", "supervised", "guided", "protected", "connected",
    "affected", "divided", "selected", "provided", "delivered",
    "treated", "designed", "replaced", "excluded", "justified",
    "shaped", "regarded", "applied", "limited", "released", "donated",
    "added", "caused", "agreed", "entitled", "repeated", "shared",
    "recognised", "recognized", "enforced", "assessed", "saved",
    "demonstrated", "moved", "delayed", "distracted", "disadvantaged",
    "developed", "offered", "promised", "organised", "organized",
    "worked", "missed", "failed", "reduced", "continued", "corrected",
    "isolated", "finished", "needed", "sustained", "restricted",
}
ADVERBS = {
    "also", "often", "usually", "always", "largely", "firmly", "clearly",
    "still", "then", "therefore", "thus", "hence", "consequently",
    "nevertheless", "however", "moreover", "furthermore", "indeed",
    "naturally", "directly", "mainly", "primarily", "particularly",
    "especially", "frequently", "rarely", "sometimes", "gradually",
    "rapidly", "quickly", "slowly", "easily", "effectively", "fully",
    "partly", "completely", "strongly", "deeply", "widely", "very",
    "quite", "rather", "increasingly", "generally", "typically",
    "actually", "simply", "merely", "together", "alone", "hard",
    "well", "better", "more", "most", "less", "least", "far", "much",
}


def _context(en, span):
    before = words_of(en[:span["start"]])
    after_text = en[span["end"]:]
    after = words_of(re.split(r"[,;:]", after_text, maxsplit=1)[0])
    prev = before[-1].lower() if before else ""
    nxt = after[0].lower() if after else ""
    phrase_words = after[:4]
    while phrase_words and phrase_words[-1].lower() in (
            "and", "or", "the", "a", "an", "to", "of", "in", "on", "for"):
        phrase_words.pop()
    return prev, nxt, " ".join(phrase_words), after


def _is_finite(word):
    w = word.lower()
    return w in AUX or w in MODALS or (
        w in VERB_FORMS and not w.endswith("ing")
        and w not in NOUN_SPANS and w not in HEAD_NOUNS)


def _is_finite_clause(word, prev_word=""):
    """Finite verb of a clause, not a noun homograph after a
    determiner/preposition ("aim of a visit", "work experience")."""
    w = word.lower()
    if prev_word.lower() in DETERMINERS or prev_word.lower() in PREPOSITIONS:
        return False
    return w in AUX or w in MODALS or (
        w in VERB_FORMS and (w.endswith("s") or w.endswith("ed"))
        and w not in NOUN_SPANS and w not in HEAD_NOUNS)


def blank_type(en, span):
    """Actual grammatical type of the blanked head in this sentence."""
    first = span["text"].lower()
    before = words_of(en[:span["start"]])
    after_all = words_of(en[span["end"]:])
    prev = before[-1].lower() if before else ""
    prev2 = before[-2].lower() if len(before) >= 2 else ""
    nxt = after_all[0].lower() if after_all else ""
    nxt2 = after_all[1].lower() if len(after_all) > 1 else ""
    after_low = [w.lower() for w in after_all]
    later_finite = any(_is_finite(w) for w in after_low[:8])
    clause_start = (not before or prev in ("so", "and", "but", "yet")
                    or en[:span["start"]].rstrip().endswith((";", ":")))
    if first == "needs" and prev in PREPOSITIONS:
        return "noun"  # respond to needs that many communities share
    if first in ("while", "although", "though", "because", "since",
                 "when", "whenever", "if", "unless", "whereas"):
        return "conjunction"

    if first.endswith("ed") and clause_start and nxt in HEAD_NOUNS \
            and later_finite:
        return "adjective"  # Focused study gives learners...
    # ---- V-ing heads -------------------------------------------------
    if first.endswith("ing") and first not in ("bring", "string"):
        if first == "suffering" and nxt in ("that", "which", "from", ""):
            return "noun"  # answers suffering that exists now
        # noun-compound modifier / noun head: learning difficulties,
        # training facilities, postgraduate training together
        if first in NOUN_MODIFIER_SPANS and _is_finite(nxt):
            return "noun"  # University funding remains necessary
        if first in NOUN_MODIFIER_SPANS and nxt in HEAD_NOUNS \
                and prev not in GERUND_VERBS:
            return "noun_modifier"  # invest in training facilities
        if first in NOUN_MODIFIER_SPANS and prev in (
                "postgraduate", "practical", "supervised", "guided",
                "general", "elite", "local", "focused", "immersive",
                "everyday") and nxt in ("together", "before", "after",
                                       "for", "in", "on", "at", ""):
            return "noun"
        # attributive adjective: the growing trend, rapidly growing
        # suburbs, between growing seasons, across changing situations
        if first in ATTRIBUTIVE_ING and nxt in HEAD_NOUNS and (
                prev in DETERMINERS or prev in ADVERBS
                or prev in ("with", "across", "between", "in", "under",
                            "over", "the", "a", "an")
                or prev2 in DETERMINERS):
            # ...but "aimed at changing behaviour" is a gerund object
            if not (prev == "at" and prev2 in ("aimed", "aim", "aims")):
                return "adjective"
        # gerund after a preposition: from seeking help, at changing
        # behaviour, towards completing the work, without reducing
        if prev in PREPOSITIONS or (prev in ADVERBS
                                    and prev2 in PREPOSITIONS):
            return "gerund"
        if prev in ("while", "when") or (prev in ADVERBS
                                         and prev2 in ("while", "when")):
            # "while asking a question helps them…": V-ing phrase is
            # the while-clause subject (finite verb after its
            # object), a gerund, not a participle adjunct.
            segment = [w.lower() for w in words_of(
                re.split(r"[,;:]", en[span["end"]:], maxsplit=1)[0])]
            finite_at = next((i for i, w in enumerate(segment)
                              if _is_finite(w)), None)
            if finite_at and not any(
                    w in ("i", "we", "they", "he", "she", "it", "you")
                    for w in segment[:finite_at]):
                return "gerund"
            return "participle"  # while still holding offenders...
        # gerund subject/object: building more roads is..., whether
        # growing old is..., maintaining collections may..., support
        # paying tuition, favour spending more, justify arranging...
        if prev in GERUND_VERBS or prev in ("whether", "that", "time"):
            return "gerund"
        if clause_start and later_finite:
            return "gerund"
        if prev in ("is", "are", "was", "were", "am", "be", "been",
                    "being", "get", "gets", "got"):
            return "gerund"
        # participle postmodifier/adjunct: firms operating close...,
        # a child watching television, visitors arriving late,
        # comma adjuncts (..., creating stress)
        if en[:span["start"]].rstrip().endswith(","):
            return "participle"
        if prev and prev not in DETERMINERS and prev not in ADVERBS \
                and prev not in AUX and prev not in MODALS \
                and prev not in ("i", "we", "they", "he", "she", "it",
                                 "you") and later_finite:
            return "participle"
        if first in ATTRIBUTIVE_ING and nxt in HEAD_NOUNS:
            return "adjective"
        return "gerund"

    # ---- -ed heads ---------------------------------------------------
    if first.endswith("ed") or first in INTRANSITIVE_ED:
        if prev in ("is", "are", "was", "were", "am", "be", "been",
                    "being", "get", "gets", "got", "has", "have", "had"):
            return "participle"
        if prev in ("simply", "merely"):
            return "verb"  # rather than simply reduced crime
        if first in INTRANSITIVE_ED and prev in (
                "that", "which", "who") or (
                first in INTRANSITIVE_ED and prev
                and prev not in DETERMINERS and prev not in ADVERBS):
            return "verb"  # qualification that appeared in the original
        if (prev in DETERMINERS or prev in ADVERBS
                or prev in ADJ_SPANS) and nxt in HEAD_NOUNS:
            return "adjective"  # one trained technician, limited land
        if first in PARTICIPLE_ED and nxt in PREPOSITIONS:
            return "participle"  # arrangements agreed with employers
        if prev and prev not in DETERMINERS and nxt not in HEAD_NOUNS:
            return "verb"
        if first in ADJ_SPANS and nxt in HEAD_NOUNS:
            return "adjective"
        return "participle" if first in PARTICIPLE_ED else "verb"

    if (prev in MODALS or prev == "to") and first in VERB_FORMS \
            and first not in ("crucial", "essential", "vital",
                              "necessary", "important", "available",
                              "possible", "responsible", "capable",
                              "aware", "similar", "different"):
        return "verb"  # may separate breeding sites, to direct...

    # ---- adjective heads: attributive vs predicative -----------------
    if first in ADJ_SPANS:
        if nxt in HEAD_NOUNS or (nxt and nxt not in PREPOSITIONS
                                 and nxt not in AUX
                                 and not nxt.endswith("ly")
                                 and prev in DETERMINERS):
            return "adjective"  # a separate reason, a narrow range
        if prev in ("is", "are", "was", "were", "am", "be", "been",
                    "being", "also", "very", "more", "most", "remain",
                    "remains", "become", "becomes", "seem", "seems",
                    "quite", "rather", "so", "too") or prev2 in (
                    "is", "are", "was", "were", "be", "remain", "remains",
                    "become", "becomes"):
            return "adjective_predicative"  # is also crucial for...
        if nxt in PREPOSITIONS or not nxt:
            return "adjective_predicative"
        return "adjective"

    # ---- noun/verb homographs ----------------------------------------
    if first in NOUN_SPANS or first.endswith(("tion", "sion", "ness",
                                              "ment", "ity", "ance",
                                              "ence")):
        # verb contexts first: who work long shifts, students work at
        # their own pace, a leader needs to have, household needs
        # extra income, may separate breeding sites, to separate...
        if prev in MODALS or prev2 in MODALS and prev in ADVERBS:
            return "verb"
        if prev == "to" and not first.endswith("s"):
            return "verb"
        if prev in ("who", "which", "i", "we", "they", "he", "she",
                    "you") or (prev == "that" and first not in (
                        "needs", "disadvantages", "results", "accounts")):
            return "verb"
        if first == "work" and nxt in ("hard", "at", "comfortably",
                                       "long", "together", "full-time"):
            return "verb"  # work hard / work long shifts
        if first == "needs" and prev not in PREPOSITIONS \
                and prev not in DETERMINERS and nxt != "that":
            return "verb"  # leader/household/pupil needs...
        if first == "separate" and prev not in DETERMINERS:
            return "verb"
        # noun contexts: determiner/quantifier/adjective before, or a
        # finite verb after (disadvantages outweigh, study also
        # prepares, rates often reflect, labels and schemes can...)
        if prev in DETERMINERS or prev in (
                "everyday", "little", "too", "such", "common", "general",
                "broader", "low", "standardised", "standardized",
                "guaranteed", "flexible", "postgraduate"):
            if first in NOUN_MODIFIER_SPANS and nxt in HEAD_NOUNS:
                return "noun_modifier"  # waste habits, work experience
            return "noun"
        if prev in PREPOSITIONS:
            return "noun"  # respond to needs that..., the practice...
        if _is_finite(nxt) or (nxt in ADVERBS and nxt2
                               and _is_finite(nxt2)) or (
                nxt == "and" and any(_is_finite(w)
                                     for w in after_low[1:7])):
            return "noun"
        if nxt in HEAD_NOUNS and first in NOUN_MODIFIER_SPANS:
            return "noun_modifier"
        if nxt in PREPOSITIONS and prev:
            return "noun"  # gives the class practice in balancing...
        if first in ("practice", "suffering") and prev:
            return "noun"

    if prev in MODALS or prev == "to" or prev2 in MODALS:
        return "verb"
    if prev in ("do", "does", "did", "i", "we", "they", "he", "she",
                "it", "you", "who", "which", "that"):
        return "verb"
    if first in VERB_FORMS and first not in AUX:
        return "verb"
    if first.endswith("s"):
        return "noun"
    return "collocation"


def _hint_phrase(en, span, kind, answers):
    """Short context phrase that stops at the clause boundary, so a
    hint never quotes the next clause as if it were the complement
    ("work long shifts can attend", "material is recycled")."""
    # Verbatim only: stop at the first punctuation boundary after
    # the blank, never splice across a comma/period.
    after = words_of(re.split(r"[,;:.]", en[span["end"]:],
                              maxsplit=1)[0])
    stop = {"because", "while", "when", "which", "that", "although",
            "unless", "if", "but", "so", "yet"}
    out = []
    for i, word in enumerate(after):
        w = word.lower()
        if i and (w in stop or w in AUX or w in MODALS):
            if out == ["to"] and w in VERB_FORMS:
                out.append(word)  # needs to have
            break
        if i and kind in ("adjective", "noun_modifier") and (
                w in PREPOSITIONS or _is_finite(w)):
            break
        if i >= 1 and kind == "noun" and _is_finite_clause(
                w, after[i - 1]):
            break
        if i and w in ("and", "or") and kind != "verb":
            break
        if i and w == "and" and any(_is_finite(x.lower())
                                    for x in after[i + 1:i + 5]):
            break
        out.append(word)
        if len(out) >= (1 if kind in ("adjective", "noun_modifier")
                        and out[0].lower() in HEAD_NOUNS else 3):
            break
    while out and out[-1].lower() in (
            "and", "or", "the", "a", "an", "to", "of", "in", "on",
            "for", "with", "that", "than", "as", "by", "from"):
        out.pop()
    phrase = " ".join(out)
    for a in answers:
        if a.lower() in phrase.lower().split():
            phrase = phrase.lower().split(a.lower())[0].strip(" ,")
    return phrase


def collocation_hint(en, span, answers):
    kind = blank_type(en, span)
    phrase = _hint_phrase(en, span, kind, answers)
    ctx = f"“{phrase}”" if phrase else "phần còn lại của cụm"
    if kind == "adjective":
        return f"Tính từ đứng trước {ctx} trong cụm danh từ của câu mẫu."
    if kind == "adjective_predicative":
        return (f"Tính từ vị ngữ sau động từ nối, đi với {ctx} "
                f"trong câu mẫu.")
    if kind == "noun_modifier":
        return f"Danh từ bổ nghĩa đứng trước {ctx} trong cụm danh từ của câu mẫu."
    if kind == "noun":
        after = words_of(en[span["end"]:])
        if after and after[0].lower() == "together":
            return "Danh từ then chốt trong cụm danh từ của câu mẫu."
        if after and (after[0].lower() in ("and", "or")
                      or _is_finite_clause(after[0])
                      or (after[0].lower() in ADVERBS and len(after) > 1
                          and _is_finite_clause(after[1], after[0]))):
            return ("Danh từ làm chủ thể, đứng trước động từ chính "
                    "phía sau trong câu mẫu.")
        return f"Danh từ then chốt đi với {ctx} trong câu mẫu."
    if kind == "conjunction":
        if span["text"].lower() == "while":
            return ("Liên từ đối chiếu/đồng thời, mở đầu mệnh đề rút "
                    "gọn phía sau trong câu mẫu.")
        return "Liên từ mở đầu mệnh đề phụ phía sau trong câu mẫu."
    if kind == "gerund":
        return f"Động từ dạng V-ing đi với {ctx} trong câu mẫu."
    if kind == "participle":
        return f"Phân từ bổ nghĩa đi với {ctx} trong câu mẫu."
    if kind == "verb":
        return f"Động từ kết hợp với {ctx} trong câu mẫu."
    return f"Từ then chốt trong cụm kết hợp với {ctx} trong câu mẫu."


# growing/increasing substitute for each other only before these
# abstract/quantitative head nouns (growing reliance, increasing
# number/use/contact). Never before old/seasons/suburbs, where the
# other word changes the meaning or is ungrammatical.
GROWING_INCREASING_HEADS = {
    "reliance", "population", "populations", "agency", "trend",
    "contact", "use", "number", "demand", "pressure", "interest",
    "awareness", "concern", "competition", "popularity", "importance",
    "inequality", "emissions", "costs", "prices", "rates", "levels",
    "dependence", "influence", "income", "tax", "risk",
}


def collocation_variants(en, span):
    """Safe exact-recall variants for a collocation head, by object."""
    first = span["text"].lower()
    kind = blank_type(en, span)
    _, nxt, _, after = _context(en, span)
    following = " ".join(after[:8]).lower()
    variants = []
    if first in ("growing", "increasing") and kind == "adjective" \
            and nxt in GROWING_INCREASING_HEADS:
        variants.append("increasing" if first == "growing" else "growing")
    for group in ADJ_GROUPS:
        if first in group and kind in ("adjective",
                                       "adjective_predicative"):
            variants += [g for g in group if g != first]
    for head, group, objects in COLLOCATION_SYNONYMS:
        if first != head:
            continue
        if head == "direct" and kind != "adjective":
            continue
        if head != "direct" and kind not in ("verb", "gerund",
                                             "participle"):
            continue
        if head == "prevent" and (re.search(r"\bfrom\b", following)
                                  or "suffering" in following):
            continue
        if re.search(r"\b(?:" + objects + r")\b", following):
            variants += group
    out = []
    for v in variants:
        if span["text"][:1].isupper():
            v = v[0].upper() + v[1:]
        if v.lower() != first and v not in out:
            out.append(v)
    return out


# ------------------------------------------------------------------- cloze
def _instead_of_ok(en, span):
    """instead of substitutes for rather than ONLY before a noun
    phrase or V-ing (incl. simply/merely + V-ing). Before a bare verb
    ("rather than simply read labels"), a past form ("rather than
    simply reduced crime") or a because-clause ("rather than merely
    because they are old") it is ungrammatical, so no variant."""
    after = [w.lower() for w in words_of(en[span["end"]:])]
    if not after:
        return False
    if after[0].endswith("ing"):
        return True
    if after[0] in ("simply", "merely"):
        return len(after) > 1 and after[1].endswith("ing")
    return after[0] in DETERMINERS or after[0] in (
        "it", "them", "this", "that", "these", "those", "one")


def cloze_candidates(en, cues):
    """Yield (priority, cloze dict). Lower priority number wins."""
    low = en.lower()
    # A. sentence-initial linker (also after a sentence boundary)
    for m in re.finditer(r"(?:^|(?<=[.;] ))([A-Za-z][A-Za-z ]{2,30}?),", en):
        phrase = m.group(1).strip().lower()
        for group, _ in LINKER_GROUPS:
            if phrase in group:
                start = m.start(1)
                span = {"start": start, "end": start + len(m.group(1)),
                        "text": en[start:start + len(m.group(1))]}
                answers = [span["text"]] + [
                    (g[0].upper() + g[1:]) if span["text"][:1].isupper() else g
                    for g in group if g != phrase]
                yield (1, {"span": span, "target": "linker",
                           "answers": answers, "hintVi": LINKER_HINT[phrase]})
    # B. verb + that
    for group in VERB_THAT_GROUPS:
        for verb in group:
            m = re.search(r"(?<![A-Za-z'’-])(" + verb + r") that\b", low)
            if m:
                span = {"start": m.start(1), "end": m.end(1),
                        "text": en[m.start(1):m.end(1)]}
                answers = [span["text"]] + [g for g in group if g != verb]
                # "It is (often/widely) argued that…": past
                # participle in a passive reporting structure, not
                # the main finite verb.
                before = [w.lower() for w in words_of(en[:m.start(1)])]
                passive = verb.endswith("ed") and before and (
                    before[-1] in AUX
                    or (before[-1] in ADVERBS and len(before) > 1
                        and before[-2] in AUX))
                hint = ("Phân từ quá khứ trong cấu trúc bị động báo "
                        "cáo quan điểm, đi với mệnh đề that ngay sau "
                        "chỗ trống." if passive else
                        "Động từ chính đi với mệnh đề that ngay sau "
                        "chỗ trống.")
                yield (2, {"span": span, "target": "verb_pattern",
                           "answers": answers, "hintVi": hint})
    # C. fixed multiword patterns with variants
    for phrase, group, target, hint in [
        ("because of", ["because of", "due to", "owing to"], "preposition",
         "Cụm giới từ chỉ nguyên nhân, đứng trước cụm danh từ."),
        ("due to", ["due to", "owing to", "because of"], "preposition",
         "Cụm giới từ chỉ nguyên nhân, đứng trước cụm danh từ."),
        ("owing to", ["owing to", "due to", "because of"], "preposition",
         "Cụm giới từ chỉ nguyên nhân, đứng trước cụm danh từ."),
        ("instead of", ["instead of", "rather than"], "preposition",
         "Cụm chỉ sự thay thế, theo sau là danh từ hoặc V-ing."),
        ("rather than", ["rather than"], "preposition",
         "Cụm chỉ lựa chọn được ưu tiên hơn lựa chọn còn lại."),
        ("in order to", ["in order to", "so as to"], "verb_pattern",
         "Cụm chỉ mục đích, theo sau là động từ nguyên mẫu."),
        ("as well as", ["as well as"], "verb_pattern",
         "Cụm bổ sung thêm một yếu tố cùng loại với yếu tố trước đó."),
    ]:
        span = find_span(en, phrase)
        if span:
            answers = [span["text"]] + [g for g in group
                                         if g.lower() != phrase]
            prev, nxt, _, _ = _context(en, span)
            if phrase in ("due to", "owing to") and prev in (
                    "is", "are", "was", "were", "be", "been"):
                # "is due to X" does not take "is because of X"
                answers = [a for a in answers if a.lower() != "because of"]
            if phrase == "rather than" and _instead_of_ok(en, span):
                answers.append("instead of")
            if phrase == "instead of" and not _instead_of_ok(en, span):
                answers = [a for a in answers
                           if a.lower() != "rather than"]
            if phrase == "as well as" and (
                    nxt.endswith("ing") or nxt in DETERMINERS):
                answers.append("in addition to")
            yield (3, {"span": span, "target": target, "answers": answers,
                       "hintVi": hint})
    # D. dependent preposition
    for head, prep in PREP_PATTERNS:
        m = re.search(r"\b(" + head + r") (" + prep + r")\b", low)
        if m:
            span = {"start": m.start(2), "end": m.end(2),
                    "text": en[m.start(2):m.end(2)]}
            answers = [span["text"]]
            if prep in ("towards", "toward"):
                answers.append("toward" if prep == "towards" else "towards")
            head_text = en[m.start(1):m.end(1)]
            yield (4, {"span": span, "target": "preposition",
                       "answers": answers,
                       "hintVi": f"Giới từ cố định đi với “{head_text}” trong câu này."})
    # E. collocation head from editorial cues: verb head / adjective head
    for cue in cues or []:
        cue = str(cue).strip()
        span = find_span(en, cue)
        if not span or len(cue.split()) < 2:
            continue
        head_word = re.match(r"[A-Za-z][A-Za-z'’-]*", cue).group(0)
        first = head_word.lower()
        rest = cue[len(head_word):].strip(" ,")
        if (first in VERB_FORMS and first not in AUX and rest) or \
                any(first in g for g in ADJ_GROUPS):
            head = {"start": span["start"],
                    "end": span["start"] + len(head_word),
                    "text": en[span["start"]:span["start"] + len(head_word)]}
            answers = [head["text"]] + collocation_variants(en, head)
            yield (5, {"span": head, "target": "collocation_head",
                       "answers": answers,
                       "hintVi": collocation_hint(en, head, answers)})
    # F. comparative / superlative frame
    m = re.search(r"\b(more|less|better|worse|higher|lower|greater) "
                  r"[A-Za-z'’-]+(?: [A-Za-z'’-]+){0,3}? (than)\b", low)
    if m:
        span = {"start": m.start(2), "end": m.end(2),
                "text": en[m.start(2):m.end(2)]}
        yield (7, {"span": span, "target": "preposition",
                   "answers": [span["text"]],
                   "hintVi": "Từ bắt buộc trong cấu trúc so sánh hơn ở câu này."})


def make_cloze(en, cues, terms):
    vspans = vocab_spans(en, terms)
    best = None
    for prio, cloze in cloze_candidates(en, cues):
        span = cloze["span"]
        if any(overlaps(span, v) and not (span["start"] == v["start"]
                                          and span["end"] == v["end"])
               for v in vspans):
            continue
        if re.search(r"[.!?]$", span["text"]):
            continue
        # hint must not leak an accepted answer
        if any(re.search(r"\b" + re.escape(a) + r"\b", cloze["hintVi"], re.I)
               for a in cloze["answers"] if len(a) > 2):
            continue
        if best is None or prio < best[0]:
            best = (prio, cloze)
    return best[1] if best else None


# ---------------------------------------------------------------- assembly
def _finite_verb_pos(words, limit=8):
    return next((i for i, w in enumerate(words[:limit])
                 if w.lower() in AUX
                 or (w.lower() in VERB_FORMS
                     and not w.lower().endswith("ing"))), 99)


def initial_segment(sentence):
    """Return (chunk_text, role, movable_kind) for a fronted segment.

    The fronted chunk must be ONLY the subordinate/adverbial element:
    choose the EARLIEST comma at which the head is a complete fronted
    clause/phrase and the remainder starts a main clause. Scoring by
    "best verb position" (the old rule) jumped over the main clause to
    a later list verb and made whole main clauses movable
    ("When plans change unexpectedly, they must compare options,").
    A later comma is preferred only when the text between the commas
    is a verbless list/parenthetical continuing the fronted segment
    ("While some emphasise benefits for health, social cohesion and
    young people, I believe...").
    """
    low = sentence.lower()
    # linker + comma
    for group, _ in LINKER_GROUPS:
        for phrase in group:
            if low.startswith(phrase + ","):
                return sentence[:len(phrase) + 1], "linker", "linker"
    starter = starter_role = None
    for cand, role in SUB_STARTERS:
        if low.startswith(cand + " "):
            starter, starter_role = cand, role
            break
    if not starter_role or "," not in sentence:
        return None
    # clause starters need a finite verb (or participle) in the head;
    # PP/adverbial starters (by/without/despite/in/on...) do not.
    clause_starter = starter in (
        "even though", "even if", "although", "whereas", "while",
        "because", "since", "unless", "if", "when", "whenever", "once",
        "as", "where")
    candidates = []  # (comma_index, head, rest)
    for m in re.finditer(r",", sentence):
        head = sentence[:m.start()]
        rest = sentence[m.start() + 1:].strip()
        hw, rw = words_of(head), words_of(rest)
        if not (2 <= len(hw) <= 24 and len(rw) >= 4):
            continue
        if rw[0].lower() in ("and", "or", "but"):
            continue
        if clause_starter and _finite_verb_pos(hw, len(hw)) == 99 \
                and not any(w.lower().endswith(("ing", "ed")) for w in hw[1:]):
            continue  # head is not yet a clause: "When forests, ..."
        if _finite_verb_pos(rw) > 8:
            continue  # remainder does not start a main clause yet
        candidates.append((m.start(), head, rest))
    if not candidates:
        return None
    chosen = candidates[0]
    for nxt in candidates[1:]:
        between = sentence[chosen[0] + 1:nxt[0]].strip()
        bw = words_of(between)
        # verbless list / parenthetical continuing the fronted segment?
        if bw and len(bw) <= 10 and _finite_verb_pos(bw, len(bw)) == 99 \
                and (bw[0].lower() in ("and", "such", "especially",
                                       "particularly", "including")
                     or bw[0].lower().endswith("ing")
                     or "and" in [w.lower() for w in bw]):
            chosen = nxt
        else:
            break
    # when/whenever clauses keep their position: moving them changes
    # time/attachment meaning, so the chunk is fixed, not movable.
    kind = "fixed_fronted" if starter in ("when", "whenever") else "fronted"
    return chosen[1] + ",", starter_role, kind


def verb_phrase_at(tokens, i):
    """Length (tokens) of verb phrase starting at token i, or 0."""
    w = tokens[i].lower().strip(",;:")
    if w in MODALS:
        j = i + 1
        while j < len(tokens) and tokens[j].lower().strip(",") in (
                "not", "never", "also", "often", "always", "usually",
                "largely", "firmly", "clearly", "still", "then", "therefore",
                "thus", "hence", "consequently", "nevertheless", "however",
                "moreover", "furthermore", "indeed", "sometimes", "jointly",
                "gradually", "rapidly", "easily", "effectively", "fully",
                "partly", "mainly", "primarily", "directly", "naturally",
                "in"):
            if tokens[j].lower() == "in":
                break
            j += 1
        if j < len(tokens) and tokens[j].lower().strip(",;:") in VERB_FORMS:
            if tokens[j].lower().strip(",;:") == "be" and j + 1 < len(tokens) \
                    and tokens[j + 1].lower().strip(",;:").endswith("ed"):
                return j - i + 2  # should be entitled/agreed...
            return j - i + 1
        return 1
    if w in ("is", "are", "was", "were", "am", "be", "been", "being",
             "has", "have", "had", "do", "does", "did"):
        j = i + 1
        while j < len(tokens) and tokens[j].lower().strip(",") in (
                "not", "never", "also", "often", "always", "usually",
                "largely", "firmly", "clearly", "still", "then", "therefore",
                "thus", "hence", "more", "most", "very", "quite", "rather",
                "increasingly", "widely", "generally", "typically"):
            j += 1
        if j < len(tokens):
            nxt = tokens[j].lower().strip(",;:")
            if nxt.endswith("ing") or nxt in VERB_FORMS:
                return j - i + 1
        return 1
    if w in VERB_FORMS:
        # phrasal particle
        base = w
        for b, particle in PHRASAL.items():
            if w in verb_forms(b) and i + 1 < len(tokens) and \
                    tokens[i + 1].lower().strip(",;:") == particle:
                return 2
        return 1
    return 0


def split_main(text):
    """Split a main clause into subject / verb phrase / rest chunks."""
    tokens = text.split()
    if len(tokens) < 5:
        return [(text, "main_clause")]
    # find first finite verb: aux/modal anywhere early, or lexical verb
    # after a plausible subject (not after determiner/preposition)
    verb_i, verb_len = None, 0
    for i, tok in enumerate(tokens):
        if i == 0:
            continue
        if i > 12:
            break
        w = tok.lower().strip(",;:")
        prev = tokens[i - 1].lower().strip(",;:")
        if w not in AUX and prev in ("the", "a", "an", "this", "that", "these", "those",
                    "of", "in", "on", "at", "for", "with", "to", "from",
                    "by", "as", "than", "more", "most", "very", "their",
                    "its", "his", "her", "our", "your", "my", "each",
                    "every", "any", "some", "no", "other", "another",
                    "first", "second", "third", "fourth", "main", "key",
                    "major", "minor", "single", "whole", "full", "certain",
                    "less", "fewer", "much", "many", "more", "most", "little",
                    "spare", "scarce", "limited", "repeated", "shared",
                    "growing", "increasing", "rising", "demanding",
                    "one", "two", "broader", "low", "standardised",
                    "standardized", "guaranteed", "flexible",
                    "postgraduate", "everyday", "narrow", "separate",
                    "trained", "supervised", "guided", "advanced"):
            continue
        nxt = tokens[i + 1].lower().strip(",;:") if i + 1 < len(tokens) else ""
        noun_homographs = (
            "view", "limit", "limits", "practice", "work", "study",
            "research", "change", "changes", "increase", "increases",
            "decrease", "rise", "fall", "support", "supports", "use",
            "uses", "need", "needs", "demand", "demands", "access",
            "benefit", "benefits", "result", "results", "effect",
            "effects", "impact", "impacts", "process", "approach",
            "attempt", "effort", "cost", "costs", "price", "rate",
            "rates", "level", "amount", "number", "part", "point",
            "case", "form", "type", "kind", "way", "means", "end",
            "start", "labels", "leave", "accounts", "influences",
            "disadvantages", "advantages", "experience", "studies",
            "practices", "works", "waste")
        noun_homograph = w in noun_homographs
        later_words = [t.lower().strip(",;:") for t in tokens[i + 1:i + 9]]
        if w not in AUX and noun_homograph and (
                nxt in AUX or nxt in MODALS
                or (nxt in VERB_FORMS and nxt not in noun_homographs)
                or ((nxt.endswith("ly") or nxt in (
                        "often", "usually", "always", "also", "still",
                        "then", "therefore", "thus", "hence"))
                    and len(later_words) > 1
                    and later_words[1] in VERB_FORMS)
                or (nxt in ("and", "or") and any(
                    t in AUX or t in MODALS for t in later_words))):
            continue  # noun homograph before the real verb:
            # 'opposing view argue', 'recycling rates often reflect',
            # 'standardised labels and schemes can combine',
            # 'Guaranteed leave makes...', 'Broader study also prepares'
        if w in VERB_FORMS and w not in AUX:
            later = [t.lower().strip(",;:") for t in tokens[i + 1:i + 9]]
            # "Legal limits on the hours ... have been introduced":
            # s-form noun before a PP, real verb is the later aux.
            if w.endswith("s") and nxt in ("on", "in", "for", "of", "to",
                                           "with", "from") and any(
                    t in AUX or t in MODALS for t in later):
                continue
            # "a widely shared international language reduces ...":
            # participle modifier, real verb follows the subject NP.
            if w.endswith("ed") and any(
                    t in AUX or t in MODALS
                    or (t in VERB_FORMS and t.endswith("s"))
                    for t in later) and (
                    prev.endswith("ly") or nxt in (
                        "with", "by", "for", "in", "on", "at", "from")
                    or prev in ("one", "two")):
                continue  # arrangements agreed with employers can help
        if w in AUX or (w in VERB_FORMS and not w.endswith("ing")):
            # gerund subject: 'Teaching X is ...' -> aux is the verb
            verb_i, verb_len = i, verb_phrase_at(tokens, i)
            break
    if verb_i is None or verb_i > 12:
        return [(text, "main_clause")]
    subj_tokens = tokens[:verb_i]
    verb_tokens = tokens[verb_i:verb_i + verb_len]
    # trailing adverb belongs to the verb phrase, not the subject NP
    if len(subj_tokens) > 1 and subj_tokens[-1].lower().strip(",") in (
            "often", "usually", "always", "largely", "firmly", "clearly",
            "undoubtedly", "generally", "typically", "increasingly",
            "also", "still", "then", "therefore", "thus", "hence",
            "consequently", "nevertheless", "however", "moreover",
            "furthermore", "indeed", "naturally", "directly", "mainly",
            "primarily", "particularly", "especially", "frequently",
            "rarely", "seldom", "sometimes", "occasionally", "regularly",
            "gradually", "rapidly", "quickly", "slowly", "easily",
            "effectively", "successfully", "properly", "fully", "partly",
            "completely", "entirely", "strongly", "deeply", "widely"):
        verb_tokens = [subj_tokens.pop()] + verb_tokens
    subject = " ".join(subj_tokens)
    verb = " ".join(verb_tokens)
    rest = " ".join(tokens[verb_i + verb_len:])
    chunks = [(subject, "subject_np"), (verb, "verb_phrase")]
    if rest:
        role = "that_clause" if rest.lower().startswith("that ") else \
            "prepositional_phrase" if rest.split()[0].lower() in (
                "in", "on", "at", "for", "with", "from", "into", "through",
                "during", "against", "between", "among", "under", "over",
                "to", "of") else "complement"
        chunks.append((rest, role))
    return chunks


BOUNDARIES = [
    (r",? (and|but|or) (?=[A-Za-z])", "main_clause"),
    (r", (yet|so) (?=[A-Za-z])", "main_clause"),
    (r"(; )", "main_clause"),
    (r"(: )", "example_phrase"),
    (r",? (even though|even if|although|whereas|because|since|unless|"
     r"so that|while|when|if) ", None),          # role from starter
    (r",? (which|who|whom|whose|where) ", "relative_clause"),
    (r" (rather than|instead of) ", "adverbial"),
    (r",? (without) (?=[A-Za-z]+ing\b)", "adverbial"),
    (r",? (by) (?=[A-Za-z]+ing\b)", "adverbial"),
    (r",? (before|after) (?=[A-Za-z]+ing\b)", "adverbial"),
]


def split_boundaries(text):
    """Split at clause boundaries; boundary word starts the new chunk,
    preceding comma/semicolon stays with the previous chunk."""
    cuts = []  # (index where new chunk starts, role)
    for pattern, role in BOUNDARIES:
        for m in re.finditer(pattern, text, re.I):
            # new chunk starts at the boundary word itself
            word = m.group(1)
            start = text.lower().index(word.lower(), m.start())
            if start <= 0:
                continue
            before = text[:start].rstrip(" ,;:")
            after = text[start:]
            min_before = 2 if role == "relative_clause" else 3
            if len(words_of(before)) < min_before or len(words_of(after)) < 3:
                continue
            r = role or ROLE_BY_STARTER.get(word.lower(), "subordinate_clause")
            if word.lower() in ("and", "but", "or", "yet", "so"):
                # coordinated clause (subject+verb) or coordinated VP
                # (conjunction+verb); NP coordination is not a boundary
                nxt = words_of(after)[1:6]
                if not nxt:
                    continue
                # comma-list coordination: 'health, safety, freedom and work'
                if "," in before and len(words_of(before.rsplit(",", 1)[-1])) <= 3:
                    continue
                if nxt[0].lower().endswith("ing"):
                    continue
                if nxt[0].lower() in VERB_FORMS or nxt[0].lower() in AUX or \
                        (nxt[0].lower() in ("usually", "often", "also", "then",
                                            "therefore", "still", "largely",
                                            "clearly", "firmly", "completely")
                         and len(nxt) > 1 and nxt[1].lower() in VERB_FORMS):
                    r = "verb_phrase"
                elif any(w.lower() in AUX or w.lower() in VERB_FORMS
                         for w in nxt[1:]):
                    # coordinate clause = main clause, never movable
                    r = "main_clause"
                else:
                    continue
            cuts.append((start, r))
    if not cuts:
        return [(text, None)]
    cuts.sort()
    # keep cuts at least 3 words apart
    kept = []
    last = 0
    for start, role in cuts:
        if len(words_of(text[last:start])) >= (2 if role == "relative_clause" else 3):
            kept.append((start, role))
            last = start
    if not kept or len(words_of(text[last:])) < 2:
        if kept and len(words_of(text[kept[-1][0]:])) < 2:
            kept.pop()
        if not kept:
            return [(text, None)]
    chunks = []
    prev = 0
    roles = [None] + [r for _, r in kept]
    for (start, _), role in zip(kept + [(len(text), None)], roles):
        piece = text[prev:start].strip()
        if piece:
            chunks.append((piece, role))
        prev = start
    return chunks


def split_long(chunk, role):
    """Split an over-long chunk at a PP / infinitive / comma boundary."""
    text = chunk
    if len(words_of(text)) <= 13:
        return [(text, role)]
    # comma boundary
    best = None
    for m in re.finditer(r", (?=[A-Za-z])", text):
        before, after = text[:m.start() + 1], text[m.start() + 2:]
        first_after = words_of(after)[0].lower() if words_of(after) else ""
        if not (first_after.endswith(("ing", "ed")) or first_after in (
                "which", "who", "although", "while", "because", "when",
                "if", "with", "without", "by", "for", "in", "on", "at",
                "from", "through", "during", "and", "but", "or", "so",
                "especially", "particularly", "including", "such")):
            continue
        if len(words_of(before)) >= 3 and len(words_of(after)) >= 3:
            score = abs(len(words_of(before)) - len(words_of(after)))
            if best is None or score < best[0]:
                best = (score, [(before, role), (after, "adverbial")])
    if best:
        return best[1]
    # PP / infinitive boundary nearest the middle
    for m in re.finditer(r" (in|on|at|for|with|from|into|through|during|"
                         r"against|between|among|under|over|to) "
                         r"(?=[A-Za-z])", text):
        before, after = text[:m.start()], text[m.start() + 1:]
        if len(words_of(before)) >= 4 and len(words_of(after)) >= 3:
            if m.group(1) == "to" and words_of(after)[1].lower() not in VERB_FORMS \
                    and not words_of(after)[1].lower().endswith("ing"):
                r = "prepositional_phrase"
            elif m.group(1) == "to":
                r = "adverbial"
            else:
                r = "prepositional_phrase"
            score = abs(len(words_of(before)) - len(words_of(after)))
            if best is None or score < best[0]:
                best = (score, [(before, role), (after, r)])
    return best[1] if best else [(text, role)]


def chunk_sentence(sentence):
    """Return list of dicts {text, role, movable} or None."""
    text = sentence.strip().rstrip(".!?").strip()
    if len(words_of(text)) < 6:
        return None
    chunks = []  # (text, role, movable_kind or None)
    rest = text
    seg = initial_segment(text)
    if seg:
        seg_text, role, kind = seg
        chunks.append((seg_text, role, kind))
        rest = text[len(seg_text):].strip()
    # clause-boundary split of the remainder, then subject/verb split of
    # the first (main) piece only
    pieces = split_boundaries(rest)
    expanded = []
    for idx, (piece, role) in enumerate(pieces):
        if idx == 0 and role is None:
            expanded.extend((t, r, None) for t, r in split_main(piece))
        else:
            expanded.append((piece, role or "main_clause", None))
    chunks.extend(expanded)
    # split over-long chunks (not the movable fronted segment)
    out = []
    for t, r, mv in chunks:
        if mv:
            out.append((t, r, mv))
        else:
            out.extend((t2, r2, None) for t2, r2 in split_long(t, r))
    chunks = out
    # cap at 6: merge shortest adjacent non-movable pair
    while len(chunks) > 6:
        best_i, best_len = None, 10 ** 9
        for i in range(len(chunks) - 1):
            if chunks[i][2] or chunks[i + 1][2]:
                continue
            total = len(words_of(chunks[i][0])) + len(words_of(chunks[i + 1][0]))
            if total < best_len:
                best_i, best_len = i, total
        if best_i is None:
            break
        a, b = chunks[best_i], chunks[best_i + 1]
        chunks[best_i:best_i + 2] = [(a[0] + " " + b[0], a[1], None)]
    if len(chunks) < 3:
        # last resort: split the longest chunk at a PP boundary
        idx = max(range(len(chunks)), key=lambda i: len(words_of(chunks[i][0])))
        parts = split_long(chunks[idx][0] + " " + "x " * 0, chunks[idx][1]) \
            if len(words_of(chunks[idx][0])) > 13 else None
        if not parts or len(parts) < 2:
            # force a PP split regardless of length
            t, r, mv = chunks[idx]
            forced = None
            for m in re.finditer(r" (in|on|at|for|with|from|into|through|"
                                 r"during|to) (?=[A-Za-z])", t):
                before, after = t[:m.start()], t[m.start() + 1:]
                if len(words_of(before)) >= 2 and len(words_of(after)) >= 2:
                    forced = [(before, r), (after, "prepositional_phrase")]
                    break
            if not forced:
                return None
            parts = forced
        chunks[idx:idx + 1] = [(t, r, None) for t, r in parts]
        if len(chunks) < 3:
            return None
    # A final clause is movable to the front ONLY if it is a frontable
    # subordinate (although/because/if-type) attaching to the main
    # clause. Coordinate but/and/or clauses, when-clauses, final
    # while-contrast and so-that clauses stay fixed (see FINAL_SUB),
    # as do clauses embedded in a that-complement without a comma
    # boundary ("Supporters argue that X because Y" -- fronting the
    # because-clause reattaches it to "argue") and clauses whose
    # scope word would be left dangling ("..., especially if ...",
    # "... even when ...").
    last_text, last_role, last_mv = chunks[-1]
    if not last_mv and last_role in ("subordinate_clause",
                                     "concession_clause",
                                     "condition_clause"):
        starter = next((st for st in FRONTABLE_FINAL_STARTERS
                        if last_text.lower().startswith(st + " ")), None)
        preceding = text[:len(text) - len(last_text)].rstrip()
        dangling = bool(re.search(
            r"\b(especially|particularly|even|only|mainly|partly)$",
            preceding, re.I))
        embedded = bool(re.search(r"\bthat\b", preceding, re.I)) \
            and not preceding.endswith((",", ";"))
        # Fronting across a semicolon or a coordinate clause
        # reattaches the subordinate to the wrong clause ("Science
        # explains..., but the arts remain important because...").
        across_boundary = ";" in preceding or bool(re.search(
            r",\s+(but|and|yet|so)\s+", preceding)) or bool(re.search(
            r"\b(but|and)\s+(I|we|they|he|she|it|this|these|those)\b",
            preceding))
        # An if/even-if clause nested after a because-clause stays
        # fixed: fronting it alone reattaches the condition to the
        # main claim instead of the reason ("…because preserving
        # heritage matters…, even if engaging presentation helps").
        if_in_because = starter in ("if", "even if") and bool(
            re.search(r"\bbecause\b", preceding, re.I))
        if starter and not dangling and not embedded \
                and not across_boundary and not if_in_because:
            chunks[-1] = (last_text, last_role, "final_sub")
    # reconstruction must match the sentence (normalised)
    joined = norm(" ".join(t for t, _, _ in chunks))
    if joined != norm(text):
        return None
    return [{"text": t, "role": r, "movable": mv} for t, r, mv in chunks]


def lower_first(s):
    if s[:2] == "I " or s.startswith("I'"):
        return s
    return s[0].lower() + s[1:] if s else s


def make_assembly(en):
    sentences = split_sentences(en)
    assemblies = []
    for sentence in sentences:
        chunks = chunk_sentence(sentence)
        if not chunks:
            return None
        ids = [f"c{i + 1}" for i in range(len(chunks))]
        precedence = []

        def effective_movable(c):
            if c["movable"] == "linker" and c["text"].rstrip(",").lower() \
                    in NON_FINAL_LINKERS:
                return None
            return c["movable"]

        fixed = [ids[i] for i, c in enumerate(chunks)
                 if effective_movable(c) not in ("linker", "fronted",
                                                 "final_sub")]
        for a, b in zip(fixed, fixed[1:]):
            precedence.append([a, b])
        movable = []
        for i, c in enumerate(chunks):
            if effective_movable(c) not in ("linker", "fronted",
                                            "final_sub"):
                continue
            # belt and braces: coordinate/when chunks are never movable
            if re.match(r"(but|and|or|yet|so|when|whenever)\b",
                        c["text"], re.I):
                continue
            text = c["text"]
            if c["movable"] == "linker":
                initial = text
                final = ", " + lower_first(text.rstrip(","))
            elif c["movable"] == "fronted":
                initial = text
                final = ", " + lower_first(text.rstrip(","))
            else:  # final_sub -> can move to the front
                final = text
                initial = text[0].upper() + text[1:].rstrip(",") + ","
            movable.append({"ids": [ids[i]],
                            "variants": {ids[i]: {"initial": initial,
                                                  "final": final}}})
        equivalent = []
        by_text = {}
        for i, c in enumerate(chunks):
            by_text.setdefault(norm(c["text"]), []).append(ids[i])
        for group in by_text.values():
            if len(group) > 1:
                equivalent.append(group)
        assemblies.append({
            "chunks": [{"id": ids[i], "role": c["role"], "text": c["text"]}
                       for i, c in enumerate(chunks)],
            "precedence": precedence,
            "movable": movable,
            "equivalent": equivalent,
        })
    if len(assemblies) == 1:
        return assemblies[0]
    return assemblies


# -------------------------------------------------------------------- main
def apply(data):
    stats = Counter()
    for prompt in data["prompts"]:
        terms = [v.get("term", "") for v in prompt.get("tab2_vocabulary", [])]
        for stance in prompt["stances"].values():
            slots = {s["slot"]: s for s in stance.get("slots", [])}
            for entry in stance.get("tab3_sentence_structure", []):
                slot = slots.get(entry["slot"])
                if not slot:
                    continue
                en = slot["en"]
                cloze = make_cloze(en, slot.get("words"), terms)
                if cloze:
                    entry["cloze"] = cloze
                    entry.pop("clozeReasonVi", None)
                    stats["cloze"] += 1
                    stats[f"cloze_{cloze['target']}"] += 1
                    if len(cloze["answers"]) > 1:
                        stats["cloze_with_variants"] += 1
                else:
                    entry["cloze"] = None
                    entry["clozeReasonVi"] = (
                        "Câu này không có yếu tố cấu trúc an toàn để che "
                        "(từ nối/mẫu động từ/cụm kết hợp/giới từ cố định) "
                        "mà không cắt giữa cụm cố định.")
                    stats["cloze_null"] += 1
                assembly = make_assembly(en)
                if assembly:
                    entry["assembly"] = assembly
                    entry.pop("assemblyReasonVi", None)
                    parts = assembly if isinstance(assembly, list) else [assembly]
                    stats["assembly_records"] += 1
                    stats["assembly_parts"] += len(parts)
                    if any(p["movable"] for p in parts):
                        stats["assembly_with_movable"] += 1
                else:
                    entry["assembly"] = None
                    entry["assemblyReasonVi"] = (
                        "Câu quá ngắn hoặc không tách được thành 3–6 thành "
                        "phần ngữ nghĩa/cú pháp mà không cắt giữa cụm.")
                    stats["assembly_null"] += 1
                stats["records"] += 1
    data.setdefault("counts", {})["cloze"] = stats["cloze"]
    data["counts"]["assembly_records"] = stats["assembly_records"]
    data["counts"]["assembly_parts"] = stats["assembly_parts"]
    return stats


def main():
    path = ROOT / "academic-v2.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    stats = apply(data)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8")
    print(json.dumps(dict(stats), ensure_ascii=False, indent=1))
    if stats["cloze"] == 0 or stats["assembly_records"] == 0:
        print("ERROR: cloze/assembly counts must be > 0", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
