#!/usr/bin/env python3
"""Generate tab-3 cloze + assembly overlay data for academic-v2.json.

Deterministic, offline, stdlib-only. Exercises are generated from each
record's own example sentence (never at render time):

- Cloze blanks a structural element only (linker / verb pattern /
  collocation head / dependent preposition). Accepted answers are a
  conservative, hand-checked variant group: every listed variant was
  chosen because it substitutes grammatically in the same slot; when no
  safe variant exists the answer list contains the original alone.
- Assembly chunks follow syntactic/semantic boundaries (linker,
  subordinate/relative/coordinate clause, subject NP, verb phrase,
  that-clause, PP/adverbial), 3-6 chunks per sentence. Grading data is a
  partial order: non-movable chunks keep their relative order, while a
  sentence-initial linker/subordinate/adverbial chunk and a final
  subordinate clause are declared movable with capitalisation/punctuation
  variants, so acceptable alternative orders are accepted.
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
    (["however", "nevertheless"], "linker"),
    (["moreover", "furthermore", "in addition"], "linker"),
    (["therefore", "consequently", "as a result", "thus"], "linker"),
    (["in contrast", "by contrast"], "linker"),
    (["indeed", "in fact"], "linker"),
    (["in conclusion", "to conclude"], "linker"),
    (["on balance"], "linker"),
    (["overall"], "linker"),
    (["admittedly"], "linker"),
    (["more importantly"], "linker"),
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
    "moreover": "Từ nối bổ sung thêm một ý cùng hướng.",
    "furthermore": "Từ nối bổ sung thêm một ý cùng hướng.",
    "in addition": "Từ nối bổ sung thêm một ý cùng hướng.",
    "therefore": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "consequently": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "as a result": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "thus": "Từ nối chỉ hệ quả rút ra từ ý trước.",
    "in contrast": "Từ nối đối chiếu hai phía trái ngược nhau.",
    "by contrast": "Từ nối đối chiếu hai phía trái ngược nhau.",
    "indeed": "Từ nối nhấn mạnh, khẳng định mạnh hơn ý trước.",
    "in fact": "Từ nối nhấn mạnh, khẳng định mạnh hơn ý trước.",
    "in conclusion": "Từ nối mở đầu câu kết luận của bài.",
    "to conclude": "Từ nối mở đầu câu kết luận của bài.",
    "on balance": "Cụm cân trọng lượng hai phía trước khi chốt lập trường.",
    "overall": "Từ nối tổng kết toàn bộ lập luận.",
    "admittedly": "Trạng từ nhượng bộ: thừa nhận điểm đúng của phía đối lập.",
    "more importantly": "Cụm nhấn mạnh ý quan trọng hơn ý vừa nêu.",
    "in practice": "Cụm chuyển từ lý thuyết sang thực tế áp dụng.",
    "meanwhile": "Từ nối chỉ diễn biến song song hoặc phía còn lại.",
    "in other words": "Cụm diễn đạt lại ý trước bằng cách nói khác.",
    "at the same time": "Cụm vừa bổ sung vừa giới hạn ý trước.",
}

# verb + that: only variants that keep grammar and stance strength
VERB_THAT_GROUPS = [
    ["argue", "contend"],
    ["argues", "contends"],
    ["argued", "contended"],
    ["suggest", "indicate"],
    ["suggests", "indicates"],
    ["show", "demonstrate"],
    ["shows", "demonstrates"],
    ["acknowledge", "recognise"],
    ["acknowledges", "recognises"],
    ["believe"],
    ["believes"],
    ["agree"],
    ["disagree"],
    ["claim"],
    ["claims"],
    ["accept"],
    ["maintain"],
    ["assert"],
    ["note"],
    ["find"],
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
FINAL_SUB = [
    ("even though", "concession_clause"), ("even if", "concession_clause"),
    ("although", "concession_clause"), ("whereas", "concession_clause"),
    ("because", "subordinate_clause"), ("since", "subordinate_clause"),
    ("unless", "condition_clause"), ("if", "condition_clause"),
    ("when", "subordinate_clause"), ("while", "concession_clause"),
    ("so that", "subordinate_clause"),
]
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


# ------------------------------------------------------------------- cloze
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
                yield (2, {"span": span, "target": "verb_pattern",
                           "answers": answers,
                           "hintVi": "Động từ tường thuật/lập trường đi với mệnh đề that ngay sau chỗ trống."})
    # C. fixed multiword patterns with variants
    for phrase, group, target, hint in [
        ("because of", ["because of", "due to", "owing to"], "preposition",
         "Cụm giới từ chỉ nguyên nhân, đứng trước cụm danh từ."),
        ("due to", ["due to", "owing to", "because of"], "preposition",
         "Cụm giới từ chỉ nguyên nhân, đứng trước cụm danh từ."),
        ("owing to", ["owing to", "due to", "because of"], "preposition",
         "Cụm giới từ chỉ nguyên nhân, đứng trước cụm danh từ."),
        ("instead of", ["instead of"], "preposition",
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
        if first in VERB_FORMS and first not in AUX and rest:
            head = {"start": span["start"],
                    "end": span["start"] + len(head_word),
                    "text": en[span["start"]:span["start"] + len(head_word)]}
            yield (5, {"span": head, "target": "collocation_head",
                       "answers": [head["text"]],
                       "hintVi": f"Động từ kết hợp cố định với “{rest}” trong câu này."})
        for group in ADJ_GROUPS:
            if first in group and rest:
                head = {"start": span["start"],
                        "end": span["start"] + len(head_word),
                        "text": en[span["start"]:span["start"] + len(head_word)]}
                answers = [head["text"]] + [g for g in group if g != first]
                yield (6, {"span": head, "target": "collocation_head",
                           "answers": answers,
                           "hintVi": f"Tính từ kết hợp với “{rest}” để chỉ mức độ/tầm quan trọng."})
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
def initial_segment(sentence):
    """Return (chunk_text, role, movable_kind) for a fronted segment."""
    low = sentence.lower()
    # linker + comma
    for group, _ in LINKER_GROUPS:
        for phrase in group:
            if low.startswith(phrase + ","):
                return sentence[:len(phrase) + 1], "linker", "linker"
    # subordinate / adverbial / PP up to a comma: choose the comma whose
    # remainder starts with a plausible main clause (subject + finite verb
    # early), so list commas inside the fronted segment do not cut it short.
    starter_role = None
    for starter, role in SUB_STARTERS:
        if low.startswith(starter + " "):
            starter_role = role
            break
    if starter_role and "," in sentence:
        best = None
        for m in re.finditer(r",", sentence):
            head, rest = sentence[:m.start()], sentence[m.start() + 1:].strip()
            hw, rw = words_of(head), words_of(rest)
            if not (2 <= len(hw) <= 16 and len(rw) >= 4):
                continue
            if rw[0].lower() in ("and", "or", "but"):
                continue
            # position of first finite verb in the remainder
            verb_pos = next((i for i, w in enumerate(rw[:8])
                             if w.lower() in AUX or
                             (w.lower() in VERB_FORMS and not w.lower().endswith("ing"))),
                            99)
            score = (verb_pos, len(hw))
            if best is None or score < best[0]:
                best = (score, head + ",")
        if best and best[0][0] <= 6:
            return best[1], starter_role, "fronted"
    return None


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
        if prev in ("the", "a", "an", "this", "that", "these", "those",
                    "of", "in", "on", "at", "for", "with", "to", "from",
                    "by", "as", "than", "more", "most", "very", "their",
                    "its", "his", "her", "our", "your", "my", "each",
                    "every", "any", "some", "no", "other", "another",
                    "first", "second", "third", "fourth", "main", "key",
                    "major", "minor", "single", "whole", "full", "certain",
                    "less", "fewer", "much", "many", "more", "most"):
            continue
        nxt = tokens[i + 1].lower().strip(",;:") if i + 1 < len(tokens) else ""
        if w not in AUX and (nxt in AUX or (nxt in VERB_FORMS and w in (
                "view", "limit", "limits", "practice", "work", "study",
                "research", "change", "increase", "decrease", "rise",
                "fall", "support", "use", "need", "demand", "access",
                "benefit", "result", "effect", "impact", "process",
                "approach", "attempt", "effort", "cost", "price", "rate",
                "level", "amount", "number", "part", "point", "case",
                "form", "type", "kind", "way", "means", "end", "start"))):
            continue  # noun homograph before the real verb: 'opposing view argue'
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
                    r = "concession_clause" if word.lower() == "but" else "main_clause"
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
    # final subordinate clause is movable to the front
    last_text, last_role, last_mv = chunks[-1]
    if not last_mv and last_role in ("subordinate_clause",
                                     "concession_clause",
                                     "condition_clause"):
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
        fixed = [ids[i] for i, c in enumerate(chunks) if not c["movable"]]
        for a, b in zip(fixed, fixed[1:]):
            precedence.append([a, b])
        movable = []
        for i, c in enumerate(chunks):
            if not c["movable"]:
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
