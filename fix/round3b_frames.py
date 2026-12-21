#!/usr/bin/env python3
"""Round-3b systemic fix: formula frames + assembly chunk roles.

Problem (corpus-wide, from the two generators):
- fix/structure_frames.py parse frames split subject/verb by guessing
  the first verb-like token, so nouns became the "main verb" and the
  subject NP was cut mid-phrase ("[chu the: E-books, databases and
  online] + reference", "[chu the: Large international] + supply",
  "[chu the: Its] + benefits", modal-only "+ can + [house ...]").
  Editorial template frames added discourse linkers the sentence does
  not contain ("For example, ..." on 192 Minh hoa sentences with no
  "for example", "Overall, ..." on 144 conclusions, concession
  "Although ..." where absent).
- fix/cloze_assembly.py assembly roles likewise labelled noun /
  adjective / modal-only / NP-coordination chunks "verb_phrase"
  ("supply", "reference", "costs,", "and supply chains", "can") and
  incomplete fragments "subject_np" ("A manufacturer that",
  "Limited public", "Global").

Safe corpus-wide solution implemented here:
1. Formulas: sentence-specific editorial frames are kept. Every
   parse-style frame (bracket-colon content such as "[chu the: X] +
   verb"), generic skeleton frame (no sentence-specific English
   outside the brackets), verbatim formula, and frame containing a
   discourse/concession/reason marker absent from the sentence is
   replaced by a FUNCTION frame built only from attested surface
   facts: the sentence's actual initial linker/subordinator, its
   actual internal clause markers (because/if/although/while/when/
   which/but/such as/...), the slot's function, and an attested cue
   phrase. No subject/verb split is claimed.
2. Assembly roles: a role is kept only when verifiable from the chunk
   text itself (exact linker phrase; subject NP only next to a
   verified verb phrase and with a complete NP shape; verb_phrase
   only for an unambiguous verb head -- never a noun homograph,
   adjective, or modal alone). Everything else is relabelled to the
   neutral "part" (or a verified clause/PP/adverbial role), so
   feedback can never claim a noun is the main verb.

Idempotent: generated frames are recognised by their skeleton and
regenerated deterministically from en/title/words (a no-op when
unchanged); relabelled roles satisfy the same verification the guard
uses. Run LAST, after merge/cloze/round3 content scripts, then:
    python3 fix/round3b_frames.py && python3 fix/check_frames.py
Touches only structure/formula fields and assembly chunk roles in
academic-v2.json, 2025.json, 2026.json, handwriting.json. No commit.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloze_assembly import AUX, MODALS, VERB_FORMS, words_of  # noqa: E402

# ------------------------------------------------------------------ markers
# Discourse / clause markers a formula may only name when the sentence
# actually contains them (strict: "For example/For instance" needs
# "for example" itself; the generated frame uses the attested one).
MARKERS = [
    "for example", "for instance", "overall", "on the whole", "however",
    "nevertheless", "nonetheless", "admittedly", "in conclusion",
    "to conclude", "in summary", "to sum up", "on balance",
    "all things considered", "more importantly", "above all", "moreover",
    "furthermore", "in addition", "in contrast", "by contrast",
    "on the other hand", "as a result", "therefore", "consequently",
    "for this reason", "in practice", "meanwhile", "indeed", "in fact",
    "at the same time", "although", "even though", "even if", "while",
    "whereas", "despite", "in spite of", "because", "such as",
    "rather than", "instead of", "so that", "in order to",
]
MARKER_RES = [(m, re.compile(r"\b" + re.escape(m) + r"\b", re.I))
              for m in MARKERS]
# Single-word clause markers checked the same way (word-boundary).
for _m in ("than", "unless"):
    MARKER_RES.append((_m, re.compile(r"\b" + _m + r"\b", re.I)))

LINKER_PHRASES = {
    "for example", "for instance", "however", "nevertheless",
    "nonetheless", "moreover", "furthermore", "in addition", "therefore",
    "consequently", "as a result", "thus", "hence", "for this reason",
    "in contrast", "by contrast", "on the other hand", "indeed",
    "in fact", "in conclusion", "to conclude", "in summary", "to sum up",
    "on balance", "all things considered", "overall", "on the whole",
    "admittedly", "to be fair", "more importantly", "above all",
    "in practice", "meanwhile", "in other words", "at the same time",
}

GENERIC_WORDS = set(
    """for example instance overall however admittedly conclusion balance
    more importantly nevertheless moreover furthermore addition contrast
    result therefore consequently practice meanwhile indeed fact same time
    other hand above all because although while whereas even though if
    unless when whenever since as where which who whom whose but so that
    rather than instead of without by such can may should could would
    must will shall is are was were be been being has have had do does
    did not no view views body a b s v ing to in on at with from into
    through during against between among under over about then there it
    this these those i we they he she provided despite spite order""".split()
)

FUNCTION_SLOTS = {
    "Diễn đạt lại đề": "phạm vi và lượng từ của đề giữ nguyên",
    "Lập trường của bài": "lập trường + mức độ",
    "Nêu lập trường / báo trước": "lập trường + mức độ",
    "Báo trước hai phần": "lập trường + báo trước hai phần của thân bài",
    "Báo trước ba phần": "lập trường + báo trước các phần của thân bài",
    "Báo trước nguyên nhân–giải pháp": "báo trước nguyên nhân và giải pháp",
    "Báo trước nguyên nhân và giải pháp": "báo trước nguyên nhân và giải pháp",
    "Báo trước nguyên nhân và đánh giá": "báo trước nguyên nhân và đánh giá",
    "Báo trước nguyên nhân và vấn đề": "báo trước nguyên nhân và vấn đề",
    "Diễn đạt lại đề + báo trước hai câu hỏi":
        "phạm vi của đề + báo trước hai câu hỏi",
    "Luận điểm chính": "luận điểm chính của đoạn",
    "Quan điểm đối lập": "quan điểm đối lập được nêu tên",
    "Lý do trực tiếp": "lý do trực tiếp của luận điểm",
    "Lý do bổ sung": "lý do bổ sung độc lập",
    "Cơ chế": "cơ chế vận hành của luận điểm",
    "Cơ chế / lý do bổ sung": "cơ chế hoặc lý do bổ sung",
    "Minh họa": "trường hợp cụ thể minh họa luận điểm",
    "Cụ thể hóa": "chi tiết cụ thể hóa ý chung",
    "Hệ quả": "hệ quả trực tiếp của cơ chế đã nêu",
    "Bằng chứng": "bằng chứng cho luận điểm",
    "So sánh": "so sánh trên cùng một tiêu chí",
    "So sánh có kiểm soát": "so sánh có kiểm soát trên cùng một tiêu chí",
    "Nhượng bộ": "nhượng bộ có giới hạn",
    "Nhượng bộ và giới hạn": "nhượng bộ và giới hạn của luận điểm",
    "Cân trọng lượng": "cân trọng lượng hai phía trên một tiêu chí",
    "Tổng hợp hai phía": "tổng hợp hai phía",
    "Giới hạn/điều kiện": "giới hạn hoặc điều kiện của luận điểm",
    "Khép lập luận": "tổng hợp hai thân bài + lập trường giữ nguyên mức độ",
    "Kết luận": "tổng hợp hai thân bài + lập trường giữ nguyên mức độ",
    "Ý nghĩa rộng hơn": "ý nghĩa rộng hơn của hệ quả",
    "Nối về đề bài": "nối luận điểm về yêu cầu đề",
}
SLOT_VALUES = set(FUNCTION_SLOTS.values())

INITIAL_LINKERS = sorted(LINKER_PHRASES, key=len, reverse=True)
INITIAL_SUBORDINATORS = [
    ("even though", "mệnh đề nhượng bộ"), ("even if", "mệnh đề nhượng bộ"),
    ("although", "mệnh đề nhượng bộ"),
    ("whereas", "mệnh đề đối chiếu"),
    ("while", "mệnh đề nhượng bộ/đối chiếu"),
    ("because", "lý do"), ("since", "lý do"),
    ("unless", "điều kiện"), ("if", "điều kiện"),
    ("whenever", "mệnh đề thời gian"), ("when", "mệnh đề thời gian/điều kiện"),
    ("once", "điều kiện/thời gian"), ("as", "bối cảnh/lý do"),
    ("where", "bối cảnh"),
    ("in spite of", "cụm nhượng bộ"), ("despite", "cụm nhượng bộ"),
    ("without", "điều kiện thiếu vắng"), ("with", "điều kiện kèm theo"),
    ("through", "phương tiện/cách thức"),
    ("in", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("on", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("at", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("for", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("from", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("during", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("under", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("over", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("among", "cụm giới từ chỉ bối cảnh/phạm vi"),
    ("between", "cụm giới từ chỉ bối cảnh/phạm vi"),
]

# Internal markers, in sentence order, attested only.
INTERNAL_MARKERS = [
    ("for example", "ví dụ minh họa"), ("for instance", "ví dụ minh họa"),
    ("such as", "ví dụ cụ thể"),
    ("because", "lý do"), ("since", "mệnh đề đi kèm"),
    ("even though", "mệnh đề nhượng bộ"), ("although", "mệnh đề nhượng bộ"),
    ("whereas", "mệnh đề đối chiếu"),
    ("while", "mệnh đề đối chiếu/đồng thời"),
    ("unless", "điều kiện"), ("if", "điều kiện"),
    ("whenever", "mệnh đề thời gian"), ("when", "mệnh đề thời gian/điều kiện"),
    ("which", "mệnh đề quan hệ bổ nghĩa"), ("who", "mệnh đề quan hệ bổ nghĩa"),
    ("whom", "mệnh đề quan hệ bổ nghĩa"), ("whose", "mệnh đề quan hệ bổ nghĩa"),
    ("where", "mệnh đề bối cảnh"),
    ("so that", "mục đích/hệ quả"), ("in order to", "mục đích"),
    ("rather than", "lựa chọn bị thay thế"),
    ("instead of", "lựa chọn bị thay thế"),
    ("but", "vế đối lập hoặc bổ sung"),
    ("than", "đối tượng so sánh"),
    ("however", "vế đối lập"), ("nevertheless", "vế đối lập"),
    ("therefore", "hệ quả"), ("consequently", "hệ quả"),
    ("as a result", "hệ quả"), ("moreover", "ý bổ sung"),
    ("furthermore", "ý bổ sung"), ("in addition", "ý bổ sung"),
    ("in contrast", "vế đối chiếu"), ("by contrast", "vế đối chiếu"),
    ("overall", "tổng kết"), ("on balance", "cân trọng lượng"),
    ("admittedly", "nhượng bộ"), ("in conclusion", "kết luận"),
]


def _title_clean(title):
    t = re.sub(r"\s*\([^)]*\)\s*", " ", str(title or "")).strip()
    return t.replace(":", " ").strip() or "mệnh đề chính"


def function_slot(title, en):
    t = str(title or "").strip()
    if t in FUNCTION_SLOTS:
        return FUNCTION_SLOTS[t]
    low = t.lower()
    if low.startswith("luận điểm chính (nhượng bộ"):
        if re.search(r"\b(admittedly|although|even though|while|despite)\b",
                     en or "", re.I):
            return "luận điểm chính sau nhượng bộ có giới hạn"
        return "luận điểm chính của đoạn"
    if low.startswith("luận điểm chính"):
        return "luận điểm chính của đoạn"
    if low.startswith("cơ chế"):
        return "cơ chế vận hành của luận điểm"
    if low.startswith("hệ quả"):
        return "hệ quả trực tiếp của cơ chế đã nêu"
    if low.startswith("minh họa"):
        return "trường hợp cụ thể minh họa luận điểm"
    if low.startswith("so sánh"):
        return "so sánh trên cùng một tiêu chí"
    if low.startswith("nhượng bộ"):
        return "nhượng bộ có giới hạn"
    if low.startswith("báo trước"):
        return "lập trường + báo trước thân bài"
    return _title_clean(t).lower()


def function_frame(en, title, words):
    """Function frame from attested markers only; no subject/verb split."""
    en = str(en or "").strip()
    low = en.lower()
    prefix = ""
    consumed = 0  # chars of en already named by the prefix
    for linker in INITIAL_LINKERS:
        if low.startswith(linker + ","):
            prefix = en[:len(linker)] + ", "
            consumed = len(linker)
            break
    if not prefix:
        for starter, label in INITIAL_SUBORDINATORS:
            if low.startswith(starter + " ") and "," in en[:120]:
                if starter in ("in", "on", "at", "for", "from", "during",
                               "under", "over", "among", "between") \
                        and len(words_of(en.split(",", 1)[0])) > 8:
                    continue  # PP is part of the main clause, not fronted
                if starter == "since" and re.match(
                        r"since\s+\d", low):
                    label = "mốc thời gian"
                shown = en[:len(starter)]
                prefix = f"{shown} [{label}], "
                consumed = len(starter)
                break
        if not prefix and re.match(r"by\s+[A-Za-z]+ing\b", low) \
                and "," in en[:120]:
            prefix = "By + V-ing [cách thức], "
            consumed = 2
    slot = function_slot(title, en)
    frame = f"{prefix}[{slot}]"
    # Internal attested markers in order of appearance (max 3, deduped).
    found = []
    for marker, label in INTERNAL_MARKERS:
        pattern = r"\boverall\s*," if marker == "overall" \
            else r"\b" + re.escape(marker) + r"\b"
        for m in re.finditer(pattern, low):
            if m.start() < consumed:
                continue
            if marker == "if" and low[max(0, m.start() - 5):m.start()] \
                    .endswith("even "):
                continue  # already an even-if concession
            if marker == "than" and low[max(0, m.start() - 7):m.start()] \
                    .endswith("rather "):
                continue  # rather than already named
            found.append((m.start(), marker, label))
            break
    # ", so <clause>" result marker
    m = re.search(r",\s+so\s+", low)
    if m and m.start() >= consumed:
        found.append((m.start(), "so", "hệ quả"))
    # internal by/without + V-ing
    for pat, shown, label in ((r"\bby\s+[A-Za-z]+ing\b", "by + V-ing",
                               "cách thức"),
                              (r"\bwithout\s+[A-Za-z]+ing\b", "without",
                               "điều kiện thiếu vắng")):
        m = re.search(pat, low)
        if m and m.start() >= consumed:
            found.append((m.start(), shown, label))
    found.sort()
    seen = set()
    added = 0
    for _, marker, label in found:
        if marker in seen or added >= 3:
            continue
        seen.add(marker)
        frame += f" + {marker} [{label}]"
        added += 1
    cue = ""
    for w in words or []:
        w = str(w).strip().strip("“”\"'")
        if w and w.lower() in low and "[" not in w and "]" not in w:
            cue = w
            break
    if cue:
        frame += f" — cụm then chốt: {cue}."
    else:
        frame += f" — đúng chức năng {_title_clean(title).lower()}."
    return frame


_GENERATED_RE = re.compile(
    r"^(?:[A-Za-z][A-Za-z ]*, )?"
    r"(?:[A-Za-z][A-Za-z ]* \[[^\]:]+\], )?"
    r"\[(?P<slot>[^\]:]+)\]"
    r"(?: \+ [a-z][a-z +]*\[[^\]:]+\])*"
    r" — (?:cụm then chốt: .+|đúng chức năng .+)\.$")


def _is_generated(formula):
    m = _GENERATED_RE.match(formula or "")
    return bool(m) and (m.group("slot") in SLOT_VALUES
                        or m.group("slot") in
                        {"luận điểm chính sau nhượng bộ có giới hạn"})


def formula_bad_reasons(formula, en, title="", words=None):
    """Reasons a formula must be replaced ([] = keep / already ours)."""
    formula = str(formula or "").strip()
    en = str(en or "")
    if not formula:
        return ["empty"]
    if formula == function_frame(en, title, words):
        return []
    reasons = []
    if _is_generated(formula):
        reasons.append("stale_generated")
    if re.search(r"\[[^\]]*:[^\]]*\]", formula):
        reasons.append("bracket_colon_parse")
    if "[chủ thể:" in formula.lower():
        reasons.append("chu_the_parse")
    for marker, rx in MARKER_RES:
        if rx.search(formula) and not rx.search(en):
            reasons.append(f"invented_marker:{marker}")
    # verbatim / near-verbatim English sentence as its own formula
    norm = lambda t: re.sub(r"\s+", " ", t.strip().lower()).rstrip(".")
    if norm(formula) == norm(en):
        reasons.append("verbatim")
    elif "[" not in formula:
        fwords = [w.lower() for w in words_of(formula)]
        ewords = {w.lower() for w in words_of(en)}
        english = [w for w in fwords if w in ewords]
        if len(fwords) >= 8 and len(english) >= 0.6 * len(fwords):
            reasons.append("near_verbatim")
    # generic skeleton: brackets but no sentence-specific English outside
    if "[" in formula:
        outside = re.sub(r"\[[^\]]*\]", " ", formula).split(" — ")[0]
        # ASCII tokens only: Vietnamese words must not count as
        # sentence-specific English (words_of splits diacritics).
        ascii_outside = " ".join(
            tok for tok in outside.split() if tok.isascii())
        specific = [w.lower() for w in words_of(ascii_outside)
                    if w.lower() not in GENERIC_WORDS]
        if not specific and not _is_generated(formula):
            reasons.append("generic_skeleton")
    return reasons


# ------------------------------------------------------------- assembly roles
ADVERBS = {
    "often", "usually", "always", "largely", "firmly", "clearly", "also",
    "still", "then", "therefore", "thus", "hence", "consequently",
    "nevertheless", "however", "moreover", "furthermore", "indeed",
    "naturally", "directly", "mainly", "primarily", "particularly",
    "especially", "frequently", "rarely", "seldom", "sometimes",
    "occasionally", "regularly", "gradually", "rapidly", "quickly",
    "slowly", "easily", "effectively", "successfully", "properly",
    "fully", "partly", "completely", "entirely", "strongly", "deeply",
    "widely", "reasonably", "generally", "typically", "increasingly",
    "undoubtedly", "not", "never", "jointly", "more", "most", "very",
    "quite", "rather", "already", "now", "today", "currently", "simply",
    "merely", "just", "even", "only", "well", "better", "best",
}
# Noun/verb homographs: as a chunk head they cannot be verified as the
# main verb from surface form alone ("supply chains", "reference
# tools", "social costs,", "urgent needs", "extreme limits").
NOUN_HOMOGRAPHS = {
    "supply", "supplies", "reference", "references", "benefit", "benefits",
    "cost", "costs", "need", "needs", "limit", "limits", "result",
    "results", "effect", "effects", "change", "changes", "increase",
    "increases", "decrease", "decreases", "support", "supports", "use",
    "uses", "demand", "demands", "account", "accounts", "influence",
    "influences", "study", "studies", "practice", "practices", "work",
    "works", "form", "forms", "means", "leave", "leaves", "rate",
    "rates", "level", "levels", "amount", "amounts", "number", "numbers",
    "point", "points", "case", "cases", "type", "types", "kind", "kinds",
    "way", "ways", "end", "ends", "start", "starts", "part", "parts",
    "right", "rights", "value", "values", "measure", "measures",
    "control", "controls", "check", "checks", "plan", "plans", "rule",
    "rules", "group", "groups", "chain", "chains", "tool", "tools",
    "fund", "funds", "tax", "taxes", "price", "prices", "place",
    "places", "state", "states", "show", "shows", "play", "plays",
    "exercise", "exercises", "experience", "experiences", "access",
    "research", "process", "processes", "approach", "approaches",
    "attempt", "attempts", "effort", "efforts", "impact", "impacts",
    "focus", "focuses", "aim", "aims", "claim", "claims", "report",
    "reports", "record", "records", "design", "designs", "service",
    "services", "address", "addresses", "answer", "answers", "question",
    "questions", "order", "orders", "offer", "offers", "cover",
    "covers", "match", "matches", "watch", "watches", "label", "labels",
    "practice", "waste", "view", "views", "rise", "fall", "falls",
    "growth", "progress", "pressure", "practice", "subject", "subjects",
}
BE_HAVE_DO = {"is", "are", "was", "were", "am", "be", "been", "being",
              "has", "have", "had", "do", "does", "did"}
PREPOSITIONS = {"in", "on", "at", "for", "with", "from", "into",
                "through", "during", "against", "between", "among",
                "under", "over", "of", "to", "by", "without", "within",
                "about", "as", "than", "towards", "toward", "upon",
                "despite", "across", "after", "before", "behind",
                "beyond", "near", "off", "onto", "throughout", "via",
                "per", "along", "around", "below", "beside", "outside",
                "inside", "until", "since"}


def _core_words(text):
    """Chunk words minus leading coordinator and adverbs."""
    words = [w.lower() for w in words_of(text)]
    while words and words[0] in ("and", "but", "or"):
        words = words[1:]
    while words and words[0] in ADVERBS:
        words = words[1:]
    return words


def is_certain_verb_phrase(text, next_text=None, prev_text=None):
    """True only when the chunk head is verifiably a verb phrase."""
    raw = [w.lower() for w in words_of(text)]
    if not raw or raw[0] == "so":
        return False  # "so <clause>" is a clause, not a verb phrase
    core = _core_words(text)
    if not core:
        return False
    head = core[0]
    if head in MODALS:
        rest = [w for w in core[1:]
                if w not in ADVERBS and w != "first"]
        if not rest:
            return False  # modal alone: main verb is in the next chunk
        # modal + verb-form position guarantees a verb, homograph or not
        return rest[0] in VERB_FORMS or rest[0] == "be"
    if head in BE_HAVE_DO:
        rest = [w for w in core[1:] if w not in ADVERBS]
        if not rest:
            nxt = [w.lower() for w in words_of(next_text or "")]
            if nxt and (nxt[0].endswith("ed") or nxt[0].endswith("ing")) \
                    and head in ("has", "have", "had", "is", "are", "was",
                                 "were", "am"):
                return False  # aux split from its participle
            return True  # copula / main have
        return rest[0] in VERB_FORMS or rest[0].endswith(("ed", "ing")) \
            or head in ("is", "are", "was", "were", "am", "be")
    if head.endswith("ing"):
        return False  # gerund/participle fragment, not a finite VP
    if head in NOUN_HOMOGRAPHS:
        return False
    if head not in VERB_FORMS:
        return False  # noun / adjective head
    if head.endswith("ed") and len(core) == 1:
        return False  # participle/adjective alone
    prev = [w.lower() for w in words_of(prev_text or "")]
    if prev and prev[-1] in ("they", "we", "you") and head.endswith("s") \
            and not head.endswith("ss"):
        return False  # plural subject + s-form = noun, not verb
    return True


BAD_SUBJECT_END = {
    "the", "a", "an", "this", "that", "these", "those", "their", "its",
    "his", "her", "our", "your", "my", "each", "every", "any", "some",
    "no", "other", "another", "more", "most", "less", "fewer", "much",
    "many", "little", "main", "key", "major", "minor", "single",
    "whole", "full", "certain", "different", "important", "essential",
    "effective", "available", "new", "young", "old", "modern",
    "traditional", "social", "economic", "public", "private", "local",
    "global", "national", "general", "specific", "online",
    "international", "broader", "narrow", "separate", "trained",
    "supervised", "guided", "advanced", "limited", "shared", "repeated",
    "standardised", "standardized", "guaranteed", "flexible", "spare",
    "scarce", "postgraduate", "everyday", "low", "high", "first",
    "second", "third", "fourth", "one", "two", "and", "or", "but", "of",
    "in", "on", "at", "for", "with", "to", "from", "by", "as", "than",
    "that", "who", "which", "whom", "whose", "where", "when", "while",
    "although", "because", "if", "such", "very", "quite", "rather",
    "increasing", "growing", "rising", "demanding",
} | ADVERBS | MODALS | AUX
SUBJECT_BAD_START = PREPOSITIONS | {
    "although", "while", "whereas", "because", "since", "if", "unless",
    "when", "whenever", "despite", "together", "beyond", "however",
    "admittedly", "overall", "meanwhile", "therefore", "consequently",
    "moreover", "furthermore", "nevertheless", "indeed", "whether",
    "and", "but", "or", "so", "yet",
}


def _next_is_verb_head(next_text, next2_text, subject_text):
    """Verified VP next, or an aux/modal split from its main verb in
    the chunk after ("centre + can + house ...", "has + replaced"):
    the subject is still verifiable even though the modal chunk
    itself is relabelled neutrally."""
    if is_certain_verb_phrase(next_text, next_text=next2_text,
                              prev_text=subject_text):
        return True
    core = _core_words(next_text or "")
    if core and all(w in MODALS or w in BE_HAVE_DO for w in core):
        following = [w.lower() for w in words_of(next2_text or "")]
        return bool(following) and (following[0] in VERB_FORMS
                                    or following[0].endswith(
                                        ("ed", "ing")))
    return False


def is_certain_subject_np(text, next_text=None, prev_text=None,
                          next2_text=None):
    """True only for a complete NP immediately before a verified VP."""
    if not next_text or not _next_is_verb_head(next_text, next2_text,
                                               text):
        return False
    words = [w.lower() for w in words_of(text)]
    if not words or len(words) > 14:
        return False
    if words[0] in SUBJECT_BAD_START:
        return False
    if words[0].endswith("ing") and words[0] not in ("thing", "king"):
        return False  # gerund clause, not an NP
    if words[-1] in BAD_SUBJECT_END or words[-1].endswith("ly"):
        return False
    if text.rstrip().endswith(","):
        return False
    low = text.lower()
    if re.search(r",\s*(for instance|for example|however|admittedly|"
                 r"overall|in fact|indeed)\b", low):
        return False  # linker parenthetical inside the chunk
    if "," in text:
        first = text.split(",", 1)[0]
        fw = [w.lower() for w in words_of(first)]
        if fw and fw[0] in SUBJECT_BAD_START:
            return False  # fronted PP/adverbial + subject in one chunk
    # finite aux/modal inside = chunk already contains (part of) a clause
    if any(w in AUX or w in MODALS for w in words):
        return False
    # lexical finite verb before any relative pronoun = main verb inside
    for w in words:
        if w in ("who", "which", "that", "where", "whose"):
            break
        if w in VERB_FORMS and w not in NOUN_HOMOGRAPHS \
                and not w.endswith(("ing", "ed")) and w not in (
                    "supporters", "critics", "people", "students",
                    "children", "teachers", "parents", "governments",
                    "schools", "companies", "countries", "residents",
                    "individuals", "households", "cities", "programmes",
                    "museums", "games", "others", "workers", "users",
                    "consumers", "employers", "researchers", "visitors",
                    "customers", "patients", "drivers", "farmers",
                    "leaders", "members", "citizens", "families"):
            # plural noun subjects are verb-form lookalikes only via
            # the generated lexicon; a bare s-form mid-NP after a
            # determiner/adjective is a noun, after a noun it may be
            # the verb ("culture dominate local") -- be conservative
            # only when it is not the final head noun.
            if w != words[-1]:
                return False
    return True


def _has_finite_verb(text):
    words = [w.lower() for w in words_of(text)]
    if any(w in AUX or w in MODALS for w in words):
        return True
    return any(w in VERB_FORMS and w not in NOUN_HOMOGRAPHS
               and not w.endswith("ing") for w in words[1:])


def verified_role(chunk, chunks, i):
    """The role this chunk may carry, verified from its own text."""
    text = chunk["text"]
    role = chunk["role"]
    words = [w.lower() for w in words_of(text)]
    if not words:
        return "part"
    nxt = chunks[i + 1]["text"] if i + 1 < len(chunks) else None
    nxt2 = chunks[i + 2]["text"] if i + 2 < len(chunks) else None
    prev = chunks[i - 1]["text"] if i > 0 else None
    first = words[0]
    pair = " ".join(words[:2])

    if role == "linker":
        return "linker" if text.strip().rstrip(",").lower() \
            in LINKER_PHRASES else "part"
    if role == "verb_phrase":
        if is_certain_verb_phrase(text, nxt, prev):
            return "verb_phrase"
        if first == "so" and _has_finite_verb(text) and len(words) >= 4:
            return "main_clause"
        return "part"
    if role == "subject_np":
        return "subject_np" if is_certain_subject_np(
            text, nxt, prev, nxt2) else "part"
    if role == "concession_clause":
        return role if first in ("although", "while", "whereas") \
            or pair in ("even though", "even if") else "part"
    if role == "condition_clause":
        return role if first in ("if", "unless", "provided") else "part"
    if role == "relative_clause":
        return role if first in ("which", "who", "whom", "whose",
                                 "where") else "part"
    if role == "that_clause":
        return role if first == "that" else "part"
    if role == "subordinate_clause":
        if first in ("because", "since", "when", "whenever", "where",
                     "as", "once", "after", "before", "until",
                     "although", "while", "if", "unless") \
                or pair in ("so that", "even though", "even if"):
            return role
        if first == "so" and _has_finite_verb(text):
            return "main_clause"
        return "part"
    if role == "prepositional_phrase":
        if first == "to" and len(words) > 1 \
                and words[1] in VERB_FORMS \
                and not words[1].endswith(("ing", "ed", "s")):
            return "adverbial"  # to-infinitive, not a PP
        if first in PREPOSITIONS and not any(
                w in AUX or w in MODALS for w in words):
            return role
        return "part"
    if role == "adverbial":
        if first in PREPOSITIONS or pair in ("rather than", "instead of") \
                or first.endswith(("ing", "ed")) or first in ADVERBS:
            return role
        return "part"
    if role == "main_clause":
        if pair in ("rather than", "instead of"):
            return "adverbial"
        return role if _has_finite_verb(text) else "part"
    if role == "complement":
        if first == "that":
            return "that_clause"
        if first in MODALS or first in BE_HAVE_DO:
            return "verb_phrase" if is_certain_verb_phrase(
                text, nxt, prev) else "part"
        return role
    if role == "object_np":
        return role if not _has_finite_verb(text) else "part"
    if role in ("part", "example_phrase"):
        return role
    return "part"


# -------------------------------------------------------------------- apply
def fix_record_formula(rec, counts, where):
    reasons = formula_bad_reasons(rec.get("structure"), rec.get("en"),
                                  rec.get("title"), rec.get("words"))
    if reasons:
        new = function_frame(rec.get("en"), rec.get("title"),
                             rec.get("words"))
        if new != rec.get("structure"):
            rec["structure"] = new
            counts["formulas_replaced"] += 1
            for r in reasons:
                counts[f"formula_reason:{r.split(':')[0]}"] += 1
    else:
        counts["formulas_kept"] += 1


def fix_assembly(entry, counts):
    assembly = entry.get("assembly")
    parts = assembly if isinstance(assembly, list) \
        else [assembly] if assembly else []
    for part in parts:
        chunks = part["chunks"]
        for i, chunk in enumerate(chunks):
            new_role = verified_role(chunk, chunks, i)
            if new_role != chunk["role"]:
                counts[f"role:{chunk['role']}->{new_role}"] += 1
                chunk["role"] = new_role
            else:
                counts[f"role_kept:{new_role}"] += 1


def source_records(data):
    for topic in data.values():
        for stance in topic["stances"].values():
            for section in ("intro", "conclusion"):
                yield from stance.get(section, {}).values()
            for section in ("body1", "body2"):
                for rows in stance.get(section, {}).values():
                    yield from rows.values()


def main():
    counts = Counter()
    academic_path = ROOT / "academic-v2.json"
    academic = json.loads(academic_path.read_text(encoding="utf-8"))
    for prompt in academic["prompts"]:
        for stance in prompt["stances"].values():
            slots = {s["slot"]: s for s in stance["slots"]}
            for slot in stance["slots"]:
                fix_record_formula(slot, counts, "academic")
            for entry in stance.get("tab3_sentence_structure", []):
                slot = slots[entry["slot"]]
                if entry.get("formula") != slot["structure"]:
                    entry["formula"] = slot["structure"]
                    counts["tab3_formula_synced"] += 1
                if entry.get("example_en") != slot["en"]:
                    entry["example_en"] = slot["en"]
                    counts["tab3_example_synced"] += 1
                fix_assembly(entry, counts)
    academic_path.write_text(
        json.dumps(academic, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    for name in ("2025.json", "2026.json"):
        path = ROOT / name
        data = json.loads(path.read_text(encoding="utf-8"))
        for rec in source_records(data):
            fix_record_formula(rec, counts, name)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2)
                        + "\n", encoding="utf-8")
    hand_path = ROOT / "handwriting.json"
    hand = json.loads(hand_path.read_text(encoding="utf-8"))
    for rows in hand.values():
        for rec in rows.values():
            fix_record_formula(rec, counts, "handwriting")
    hand_path.write_text(json.dumps(hand, ensure_ascii=False, indent=2)
                         + "\n", encoding="utf-8")
    print(json.dumps(dict(sorted(counts.items())), ensure_ascii=False,
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
