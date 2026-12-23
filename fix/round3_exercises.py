#!/usr/bin/env python3
"""Round-3 exercise fixes for academic-v2.json (area A).

Transforms ONLY exercise fields of tab3 entries:
  - cloze.span      (relocate a span left unsafe by a later sentence
    edit; expand a span that cuts a tab-2 fixed phrase to that phrase)
  - cloze.answers   (drop wrong exact-recall variants, incl.
    instead of/rather than where the following context forbids it)
  - cloze.hintVi    (recompute part-of-speech hint from context)
  - assembly / assemblyReasonVi (generate a fixed-order assembly for
    null records where a safe chunking exists; otherwise an honest,
    structure-specific reason -- never a false "too short")

Idempotent: every field is recomputed deterministically from the
slot sentence + cloze span, so re-running produces no further change.
Other workers are editing content fields of academic-v2.json in
parallel: this script touches no content field, but a textual merge
conflict in academic-v2.json is possible -- resolve by taking the
content side, then re-running this script.

    python3 fix/round3_exercises.py && node check.js
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- lexicon
DETERMINERS = {"the", "a", "an", "this", "that", "these", "those", "their",
               "its", "his", "her", "our", "your", "my", "each", "every",
               "any", "some", "no", "other", "another", "more", "most",
               "many", "much", "few", "several", "all", "both", "such",
               "one", "two", "little", "less", "enough", "either",
               "neither", "certain"}
PREPOSITIONS = {"in", "on", "at", "for", "with", "from", "by", "of", "to",
                "into", "through", "during", "against", "between", "among",
                "under", "over", "without", "within", "about", "as", "than",
                "towards", "toward", "upon", "despite", "across", "after",
                "before", "behind", "beyond", "near", "off", "onto",
                "throughout", "via", "per", "along", "around", "below",
                "beside", "outside", "inside", "until", "since"}
BE = {"is", "are", "was", "were", "am", "be", "been", "being",
      "get", "gets", "got", "getting"}
HAVE = {"has", "have", "had", "having"}
MODALS = {"can", "cannot", "could", "may", "might", "must", "should",
          "would", "will", "shall"}
PRONOUNS = {"i", "we", "they", "he", "she", "it", "you", "who", "which",
            "what", "this", "that", "these", "those", "them", "him",
            "her", "us", "me", "one", "ones"}
CONJUNCTIONS = {"and", "or", "but", "yet", "so", "nor", "because",
                "although", "while", "when", "if", "unless", "whereas",
                "since", "as", "than", "whether", "that", "which", "who",
                "whom", "whose", "how", "what", "where", "when"}
ADVERBS = {"also", "often", "usually", "always", "largely", "firmly",
           "clearly", "still", "then", "therefore", "thus", "hence",
           "consequently", "nevertheless", "however", "moreover",
           "furthermore", "indeed", "naturally", "directly", "mainly",
           "primarily", "particularly", "especially", "frequently",
           "rarely", "sometimes", "gradually", "rapidly", "quickly",
           "slowly", "easily", "effectively", "fully", "partly",
           "completely", "strongly", "deeply", "widely", "very", "quite",
           "rather", "increasingly", "generally", "typically", "actually",
           "simply", "merely", "together", "alone", "hard", "well",
           "better", "more", "most", "less", "least", "far", "much",
           "entirely", "instantly", "fairly", "afterwards", "afterward",
           "now", "already", "just", "even", "only", "not", "never",
           "ever", "instead", "otherwise", "meanwhile", "finally",
           "first", "second", "third", "longer", "further", "away",
           "back", "out", "up", "down", "off", "over", "again",
           "barely", "scarcely", "hardly", "nearly", "almost", "highly",
           "deeply", "widely", "strongly", "fully", "partly", "mainly",
           "largely", "primarily", "particularly", "especially",
           "generally", "typically", "actually", "simply", "merely",
           "increasingly", "gradually", "rapidly", "quickly", "slowly",
           "easily", "effectively", "clearly", "firmly", "naturally",
           "directly", "frequently", "rarely", "sometimes", "usually",
           "often", "always", "still", "then", "already", "now",
           "together", "alone", "instead", "otherwise", "meanwhile",
           "finally", "first", "second", "third", "longer", "further",
           "away", "back", "out", "up", "down", "off", "over", "again"}
# -ing/-ed heads that are attributive adjectives before a noun
ATTRIBUTIVE_ING = {"growing", "increasing", "rising", "changing",
                   "demanding", "engaging", "continuing", "remaining",
                   "differing", "striking", "developing", "existing",
                   "challenging", "living", "working", "lasting",
                   "leading", "surrounding", "competing",
                   "declining", "expanding", "emerging", "underlying",
                   "overwhelming", "rewarding", "promising", "rising", "falling"}
ATTRIBUTIVE_ED = {"protected", "limited", "repeated", "shared",
                  "supervised", "guided", "trained", "based", "focused",
                  "combined", "detailed", "fixed", "mixed", "advanced",
                  "experienced", "qualified", "skilled", "educated",
                  "employed", "married", "related", "restricted",
                  "stated", "regarded", "applied", "corrected", "finished",
                  "connected", "affected", "divided", "selected",
                  "provided", "delivered", "treated", "designed",
                  "replaced", "excluded", "justified", "shaped",
                  "released", "added", "caused", "agreed", "entitled",
                  "recognised", "recognized", "enforced", "assessed",
                  "demonstrated", "delayed", "distracted", "developed",
                  "offered", "promised", "organised", "organized",
                  "reduced", "continued", "isolated", "needed",
                  "sustained", "linked", "associated", "exposed",
                  "committed", "opposed", "disadvantaged", "well-funded",
                  "well-educated", "long-term", "short-term"}
ADJ_ONLY = {"essential", "vital", "crucial", "significant", "substantial",
            "considerable", "effective", "valuable", "useful", "harmful",
            "beneficial", "responsible", "capable", "aware", "similar",
            "different", "available", "possible", "necessary", "important",
            "direct", "separate", "narrow", "free", "public", "private",
            "general", "specific", "serious", "common", "current",
            "recent", "future", "whole", "full", "main", "key", "major",
            "minor", "natural", "social", "local", "national",
            "international", "traditional", "modern", "strong", "weak",
            "high", "low", "large", "small", "long", "short", "open",
            "close", "clear", "safe", "healthy", "active", "independent",
            "competitive", "relevant", "sustainable", "affordable",
            "accessible", "own", "lower", "higher", "greater", "better",
            "worse", "complete", "single", "certain", "ready", "likely",
            "willing", "able", "unable", "sure", "true", "real", "new",
            "cool", "warm", "hot", "cold", "young", "old", "adult",
            "human", "physical", "mental", "emotional", "personal",
            "professional", "technical", "practical", "theoretical",
            "academic", "financial", "economic", "political", "cultural",
            "historical", "environmental", "educational", "medical",
            "legal", "moral", "ethical", "formal", "informal", "official",
            "commercial", "industrial", "agricultural", "urban", "rural",
            "global", "domestic", "foreign", "native", "original",
            "previous", "accurate", "scarce", "proven", "extra", "safe",
            "general", "specific", "particular", "certain", "single",
            "whole", "full", "complete", "separate", "direct", "free",
            "open", "close", "clear", "own", "ready", "likely"}
NOUN_MODIFIERS = {"learning", "teaching", "training", "working", "living",
                  "reading", "writing", "speaking", "listening", "housing",
                  "funding", "study", "support", "pay", "work", "waste",
                  "transport", "research", "education", "health",
                  "language", "family", "school", "student", "teacher",
                  "parent", "child", "job", "life", "reference", "train",
                  "repair", "recycling", "care", "home", "business",
                  "government", "community", "market", "price", "tax",
                  "energy", "water", "food", "book", "class", "group",
                  "climbing", "recycling", "spending", "saving"}
NOUN_HOMOGRAPHS = NOUN_MODIFIERS | {
    "claim", "disadvantages", "advantages", "use", "change", "increase",
    "decrease", "rise", "fall", "demand", "need", "needs", "lack",
    "access", "impact", "effect", "influence", "influences", "benefit",
    "benefits", "result", "results", "cost", "costs", "price", "rate",
    "rates", "level", "amount", "number", "part", "point", "case",
    "form", "type", "kind", "way", "means", "practice", "process",
    "approach", "attempt", "effort", "view", "limit", "limits", "cycle",
    "accounts", "sense", "state", "aim", "campaign", "place", "report",
    "labels", "leave", "suffering", "separate", "complete", "direct",
    "funding", "support", "study", "pay", "work", "waste", "control",
    "visit", "exercise", "funds", "resources", "technique", "behaviour",
    "behavior", "reports", "report", "set", "budget", "market", "news",
    "information", "education", "training", "learning", "teaching",
    "reading", "writing", "speaking", "listening", "housing",
    "recycling", "climbing", "spending", "saving", "savings", "income",
    "money", "performance", "amount", "sum", "growth", "change",
    "result", "point", "view", "claim", "need", "needs", "demand",
    "supply", "access", "support", "study", "practice", "experience",
    "knowledge", "skill", "skills", "ability", "abilities", "quality",
    "standard", "standards", "level", "levels", "rate", "rates",
    "cost", "costs", "price", "prices", "value", "benefit", "benefits",
    "advantage", "advantages", "disadvantage", "disadvantages",
    "opportunity", "opportunities", "challenge", "challenges",
    "problem", "problems", "issue", "issues", "risk", "risks",
    "effect", "effects", "impact", "influence", "influences",
    "result", "results", "reason", "reasons", "cause", "causes",
    "factor", "factors", "feature", "features", "aspect", "aspects",
    "area", "areas", "field", "fields", "subject", "subjects",
    "topic", "topics", "theme", "themes", "idea", "ideas",
    "concept", "concepts", "notion", "notions", "belief", "beliefs",
    "opinion", "opinions", "attitude", "attitudes", "view", "views"}
GERUND_VERBS = {"stop", "stops", "start", "starts", "begin", "begins",
                "keep", "keeps", "avoid", "avoids", "enjoy", "enjoys",
                "support", "supports", "favour", "favours", "favor",
                "favors", "justify", "justifies", "fear", "fears",
                "consider", "considers", "involve", "involves", "include",
                "includes", "mean", "means", "finish", "finishes",
                "practise", "practises", "risk", "risks", "suggest",
                "suggests", "recommend", "recommends", "propose",
                "proposes", "admit", "admits", "deny", "denies", "imagine",
                "imagines", "miss", "misses", "resist", "resists",
                "spend", "spends", "spent", "difficulty", "busy", "worth",
                "believe", "believes", "think", "thinks", "argue",
                "argues", "claim", "claims", "priority", "time"}
INTRANSITIVE_ED = {"appeared", "remained", "existed", "occurred",
                   "happened", "arose", "emerged", "differed", "mattered",
                   "belonged", "consisted", "depended", "resulted",
                   "seemed", "became", "grew", "fell", "rose", "led",
                   "went", "came", "stood", "sat", "lay", "died", "lived"}
# Finite verbs that must not be quoted as the noun phrase after a blank.
FINITE_STOP = {"outweigh", "outweighs", "remains", "remain", "fails",
               "fail", "clashes", "become", "becomes", "helps", "help",
               "makes", "make", "gives", "give", "forces", "force",
               "creates", "create", "offers", "offer", "provides",
               "provide", "allows", "allow", "shows", "show", "means",
               "mean", "leads", "lead", "brings", "bring", "takes",
               "take", "keeps", "keep", "needs", "need", "requires",
               "require", "depends", "depend", "exists", "exist",
               "seems", "seem", "appears", "appear", "continues",
               "continue", "grows", "grow", "rises", "rise", "falls",
               "fall", "works", "work", "lives", "live", "comes",
               "come", "goes", "go", "stands", "stand", "sits",
               "matters", "matter", "belongs", "belong", "consists",
               "consist", "results", "result", "occurs", "occur",
               "happens", "happen", "differs", "differ", "suffers",
               "suffer", "benefits", "benefit", "costs", "cost",
               "increases", "increase", "decreases", "decrease",
               "reduces", "reduce", "improves", "improve", "supports",
               "support", "develops", "develop", "changes", "change",
               "affects", "affect", "influences", "influence",
               "encourages", "encourage", "promotes", "promote",
               "protects", "protect", "threatens", "threaten",
               "undermines", "undermine", "strengthens", "strengthen",
               "weakens", "weaken", "broadens", "broaden", "widens",
               "widen", "deepens", "deepen", "limits", "limit",
               "restricts", "restrict", "expands", "expand", "extends",
               "extend", "justifies", "justify", "signals", "signal",
               "represents", "represent", "reflects", "reflect",
               "illustrates", "illustrate", "serves", "serve",
               "functions", "function", "operates", "operate",
               "performs", "perform", "behaves", "behave", "responds",
               "respond", "reacts", "react", "attracts", "attract",
               "deteriorates", "deteriorate", "sustains", "sustain",
               "overlooks", "overlook", "replaces", "replace", "asks",
               "ask", "borrows", "borrow", "lends", "lend", "rents",
               "rent", "hires", "hire", "fires", "fire", "corrects",
               "correct", "slows", "slow", "speeds", "speed",
               "sharpens", "sharpen", "softens", "soften", "hardens",
               "harden", "cuts", "cut", "sets", "set", "puts", "put",
               "hits", "hit", "lets", "let", "reads", "read", "runs",
               "run", "sees", "see", "knows", "know", "says", "say",
               "gets", "get", "finds", "find", "loses", "lose", "wins",
               "win", "pays", "pay", "sells", "sell", "buys", "buy",
               "uses", "use", "plays", "play", "poses", "pose",
               "faces", "face", "meets", "meet", "achieves", "achieve",
               "gains", "gain", "builds", "build", "maintains",
               "maintain", "prevents", "prevent", "avoids", "avoid",
               "causes", "cause", "generates", "generate", "produces",
               "produce", "delivers", "deliver", "receives", "receive",
               "obtains", "obtain", "acquires", "acquire", "learns",
               "learn", "teaches", "teach", "studies", "study",
               "travels", "travel", "moves", "move", "settles",
               "settle", "migrates", "migrate", "returns", "return",
               "visits", "visit", "stays", "stay", "leaves", "leave",
               "arrives", "arrive", "enters", "enter", "joins", "join",
               "attends", "attend", "graduates", "graduate",
               "qualifies", "qualify", "trains", "train", "practises",
               "practise", "exercises", "exercise", "competes",
               "compete", "cooperates", "cooperate", "communicates",
               "communicate", "interacts", "interact", "socialises",
               "socialise", "acts", "act", "adapts", "adapt",
               "adjusts", "adjust", "survives", "survive", "thrives",
               "thrive", "declines", "decline", "drops", "drop",
               "climbs", "climb", "recovers", "recover", "heals",
               "heal", "cures", "cure", "treats", "treat",
               "diagnoses", "diagnose", "detects", "detect", "monitors",
               "monitor", "measures", "measure", "assesses", "assess",
               "evaluates", "evaluate", "compares", "compare",
               "contrasts", "contrast", "distinguishes", "distinguish",
               "identifies", "identify", "recognises", "recognise",
               "classifies", "classify", "describes", "describe",
               "explains", "explain", "analyses", "analyse", "examines",
               "examine", "investigates", "investigate", "explores",
               "explore", "discovers", "discover", "invents", "invent",
               "innovates", "innovate", "designs", "design", "builds",
               "constructs", "construct", "repairs", "repair",
               "operates", "drives", "drive", "rides", "ride", "flies",
               "fly", "sails", "sail", "walks", "walk", "cycles",
               "cycle", "swims", "swim", "watches", "watch", "writes",
               "write", "speaks", "speak", "listens", "listen",
               "talks", "talk", "discusses", "discuss", "debates",
               "debate", "presents", "present", "reports", "report",
               "publishes", "publish", "broadcasts", "broadcast",
               "advertises", "advertise", "markets", "market",
               "governs", "govern", "rules", "rule", "regulates",
               "regulate", "controls", "control", "manages", "manage",
               "administers", "administer", "enforces", "enforce",
               "punishes", "punish", "rewards", "reward", "defends",
               "defend", "attacks", "attack", "invades", "invade",
               "occupies", "occupy", "liberates", "liberate", "elects",
               "elect", "appoints", "appoint", "dismisses", "dismiss",
               "resigns", "resign", "votes", "vote", "campaigns",
               "campaign", "protests", "protest", "demonstrates",
               "demonstrate", "marches", "march", "strikes", "strike",
               "pollutes", "pollute", "contaminates", "contaminate",
               "recycles", "recycle", "conserves", "conserve",
               "wastes", "waste", "emits", "emit", "absorbs", "absorb",
               "releases", "release", "traps", "trap", "reflects",
               "radiates", "radiate", "heats", "heat", "cools", "cool",
               "melts", "melt", "freezes", "freeze", "evaporates",
               "evaporate", "condenses", "condense", "dissolves",
               "dissolve", "mixes", "mix", "combines", "combine",
               "separates", "separate", "divides", "divide",
               "multiplies", "multiply", "adds", "add", "subtracts",
               "subtract", "calculates", "calculate", "estimates",
               "estimate", "predicts", "predict", "forecasts",
               "forecast", "expects", "expect", "anticipates",
               "anticipate", "prepares", "prepare", "plans", "plan",
               "budgets", "budget", "invests", "invest", "owes", "owe",
               "affords", "afford", "charges", "charge", "fines",
               "fine", "taxes", "tax", "subsidises", "subsidise",
               "funds", "fund", "finances", "finance", "insures",
               "insure", "guarantees", "guarantee", "compensates",
               "compensate", "refunds", "refund", "accounts", "account",
               "apologises", "apologise", "blames", "blame",
               "criticises", "criticise", "praises", "praise",
               "condemns", "condemn", "approves", "approve", "opposes",
               "oppose", "resists", "resist", "challenges", "challenge",
               "questions", "question", "doubts", "doubt", "trusts",
               "trust", "suspects", "suspect", "assumes", "assume",
               "supposes", "suppose", "imagines", "imagine", "realises",
               "realise", "understands", "understand", "remembers",
               "remember", "forgets", "forget", "recalls", "recall",
               "notices", "notice", "observes", "observe", "perceives",
               "perceive", "senses", "sense", "detects", "outweighs", "save", "fuel", "explain", "decide"}


def words_of(text):
    return re.findall(r"[A-Za-z][A-Za-z'’-]*", text)


def context(en, span):
    before = [w.lower() for w in words_of(en[:span["start"]])]
    after = [w.lower() for w in words_of(en[span["end"]:])]
    after_raw = words_of(en[span["end"]:])
    prev = before[-1] if before else ""
    prev2 = before[-2] if len(before) >= 2 else ""
    nxt = after[0] if after else ""
    nxt2 = after[1] if len(after) > 1 else ""
    clause_start = (not before or prev in ("so", "and", "but", "yet")
                    or en[:span["start"]].rstrip().endswith((";", ":", ".")))
    return before, after, after_raw, prev, prev2, nxt, nxt2, clause_start


LY_NOUNS = {"family", "supply", "assembly", "reply", "apply", "july",
            "italy", "monopoly", "anomaly"}


def noun_like(word):
    """A word that can be the noun (or noun modifier) after an
    attributive adjective: not a function word, adverb or finite verb.
    Noun/verb homographs (study, support, market, needs) count as
    nouns here -- in this slot they are the head noun."""
    if word in NOUN_HOMOGRAPHS or word in NOUN_MODIFIERS \
            or word in HEAD_NOUNS \
            or (word.endswith("s") and word[:-1] in NOUN_HOMOGRAPHS):
        return True  # budgets, rules, habits, networks
    return bool(word) and word not in DETERMINERS \
        and word not in PREPOSITIONS and word not in BE \
        and word not in HAVE and word not in MODALS \
        and word not in PRONOUNS and word not in CONJUNCTIONS \
        and word not in ADVERBS \
        and not (word.endswith("ly") and word not in LY_NOUNS) \
        and word not in FINITE_STOP


HEAD_NOUNS = {"facilities", "difficulties", "culture", "expenses",
              "preference", "practice", "education", "technique",
              "habits", "session", "networks", "packet", "experience",
              "budgets", "rules", "funds", "resources", "facilities",
              "conditions", "practices", "support", "access", "quality",
              "standards", "level", "levels", "rate", "rates", "people",
              "students", "children", "workers", "jobs", "job", "task",
              "passage", "requirements", "seasons", "suburbs", "time",
              "skills", "control", "promotion", "products", "story",
              "material", "materials", "reduction", "reason", "reasons",
              "journey", "meal", "visit", "medium", "environment",
              "fluency", "provider", "system", "point", "range",
              "service", "services", "alternative", "alternatives",
              "purpose", "spending", "base", "reliance", "populations",
              "population", "agency", "trend", "contact", "use",
              "number", "cost", "costs", "situations", "threat",
              "choices", "needs", "sculpture", "collections", "roads",
              "tuition", "behaviour", "behavior", "help",
              "circumstances", "advice", "work"}
NOT_ED = {"need", "seed", "feed", "speed", "indeed", "succeed", "exceed",
          "proceed", "breed", "deed", "greed", "weed", "bleed"}
STRONG_ADJ_ED = {"limited", "disadvantaged", "shared", "protected",
                 "repeated", "stated", "supervised", "guided", "trained",
                 "qualified", "skilled", "educated", "employed",
                 "married", "restricted", "focused", "combined",
                 "detailed", "fixed", "mixed", "advanced", "experienced",
                 "related", "based", "recognised", "recognized",
                 "organised", "organized", "sustained", "continued",
                 "isolated", "needed", "delayed", "distracted"}


def blank_type(en, span):
    """Actual grammatical type of the blanked head in this sentence."""
    head = span["text"].lower()
    before, after, _, prev, prev2, nxt, nxt2, clause_start = context(en, span)
    later_finite = any(w in BE or w in MODALS or w in FINITE_STOP
                       for w in after[:8])
    if head in CONJUNCTIONS:
        return "conjunction"  # while/although/because head, not a verb

    # ---- -ing heads -------------------------------------------------
    if head.endswith("ing") and head not in ("bring", "string"):
        if head == "suffering" and nxt in ("that", "which", "from", ""):
            return "noun"
        # noun-compound modifier: working culture, living expenses,
        # funding preference, learning difficulties, training
        # facilities (even after a preposition: invest in training
        # facilities, usable by recycling facilities)
        if head in NOUN_MODIFIERS and nxt in HEAD_NOUNS \
                and prev not in GERUND_VERBS and prev not in MODALS \
                and prev != "to" and head not in ATTRIBUTIVE_ING:
            return "noun_modifier"
        if head in NOUN_MODIFIERS and noun_like(nxt) \
                and prev not in PREPOSITIONS and prev not in GERUND_VERBS \
                and prev not in MODALS and prev != "to" \
                and head not in ATTRIBUTIVE_ING \
                and nxt not in ("how", "what", "whether"):
            return "noun_modifier"
        # noun subject/head: University funding remains, public funding
        # creates, If funding fails, practical training before...,
        # postgraduate training together, remote working offers
        if head in NOUN_MODIFIERS and head not in ATTRIBUTIVE_ING \
                and head not in ("spending", "saving", "learning",
                                 "working", "living") \
                and (nxt in FINITE_STOP or nxt in BE or nxt in MODALS
                     or nxt in ADVERBS or nxt in PREPOSITIONS) \
                and nxt != "to" \
                and prev not in PREPOSITIONS \
                and prev not in GERUND_VERBS and prev != "to":
            return "noun"  # incl. knowledge and funding beyond...
        if head in ("working", "living") \
                and (nxt in FINITE_STOP or nxt in BE or nxt in MODALS) \
                and prev in ADJ_ONLY:
            return "noun"  # remote working offers substantial flexibility
        # gerund after by/without/aimed at: by demanding extra
        # practice, without changing housing, aimed at changing
        # behaviour
        if prev in ("by", "without") or (prev == "at"
                                         and prev2 in ("aimed", "aim",
                                                       "aims")):
            return "gerund"
        if head in ("working", "living") and noun_like(nxt) \
                and prev not in PREPOSITIONS and prev not in GERUND_VERBS \
                and prev not in MODALS and prev != "to" \
                and not clause_start:
            return "adjective"  # working conditions, living expenses
        # attributive adjective: demanding jobs/professions, engaging
        # presentation, existing venues, increasing numbers, developing
        # regions -- including after a preposition/determiner, where a
        # gerund would take a determiner/pronoun/adjective object
        # instead of a bare noun ("for demanding professions" vs
        # "by demanding extra practice").
        if head in ATTRIBUTIVE_ING and noun_like(nxt) \
                and prev not in GERUND_VERBS and prev != "to" \
                and prev not in BE and prev not in MODALS \
                and not (nxt in ADJ_ONLY and not noun_like(nxt2)) \
                and not (prev in PREPOSITIONS
                         and not nxt.endswith("s")
                         and nxt not in HEAD_NOUNS
                         and head not in ("existing", "developing",
                                          "increasing", "growing",
                                          "demanding", "engaging")):
            return "adjective"
        if prev in ("while", "when") or (prev in ADVERBS
                                         and prev2 in ("while", "when")):
            # "while asking a question helps them…": the V-ing phrase
            # is the subject of the while-clause (finite verb follows
            # its object, no other subject), so it is a gerund, not a
            # participle adjunct ("while funding many media").
            segment = [w.lower() for w in words_of(
                re.split(r"[,;:]", en[span["end"]:], maxsplit=1)[0])]
            finite_at = next((i for i, w in enumerate(segment)
                              if w in BE or w in MODALS
                              or w in FINITE_STOP), None)
            if finite_at and not any(w in PRONOUNS
                                     for w in segment[:finite_at]):
                return "gerund"
            return "participle_present"  # while funding many media
        if prev in PREPOSITIONS or (prev in ADVERBS
                                    and prev2 in PREPOSITIONS):
            return "gerund"  # before funding facilities, from seeking help
        if prev in GERUND_VERBS or prev in ("whether", "that", "time"):
            return "gerund"
        if clause_start and later_finite:
            return "gerund"  # Living in unfamiliar environments forces...
        if prev in BE:
            return "gerund"
        if en[:span["start"]].rstrip().endswith(","):
            return "participle_present"
        if prev and prev not in DETERMINERS and prev not in ADVERBS \
                and prev not in PRONOUNS and later_finite:
            return "participle_present"  # employee working from home
        return "gerund"

    # ---- -ed heads --------------------------------------------------
    if (head.endswith("ed") and head not in NOT_ED) \
            or head in INTRANSITIVE_ED:
        # attributive adjective before a noun (or adjective + noun:
        # protected, limited funding) -- checked before the passive
        # coordination rule so "meals and shared responsibilities"
        # is not misread as a passive. Not after an adverb + have/be
        # (has previously caused, have recently demonstrated: perfect),
        # and not when a subject noun + past verb + object is the
        # reading (that change improved performance).
        adverb_aux = prev in ADVERBS and (prev2 in HAVE or prev2 in BE)
        if noun_like(nxt) and not adverb_aux \
                and prev not in BE and prev not in MODALS \
                and prev not in ("simply", "merely") \
                and (prev not in HAVE or head in STRONG_ADJ_ED) \
                and (clause_start or prev in DETERMINERS
                     or prev in ADJ_ONLY or prev in ADVERBS
                     or prev in PREPOSITIONS or prev in CONJUNCTIONS
                     or prev in FINITE_STOP or prev in MODALS
                     or prev.endswith("’s") or prev.endswith("'s")
                     or later_finite or head in STRONG_ADJ_ED
                     or head in ATTRIBUTIVE_ED):
            return "adjective"
        if nxt in ADJ_ONLY and noun_like(nxt2) and prev not in BE \
                and prev not in HAVE and not adverb_aux:
            return "adjective"
        if prev in HAVE or (prev in ADVERBS and prev2 in HAVE):
            return "participle_perfect"  # has corrected, have finished
        if prev in BE or (prev in ADVERBS and prev2 in BE):
            return "participle_passive"  # is regarded, are applied
        if prev in ("and", "or") and any(w in BE for w in before[-8:]):
            return "participle_passive"  # typed, edited and shared instantly
        if prev in ("and", "or") and any(w in HAVE for w in before[-8:]):
            return "participle_perfect"
        if prev in ("simply", "merely"):
            return "verb"
        if head in INTRANSITIVE_ED:
            return "verb"  # qualification that appeared in the original
        if nxt in PREPOSITIONS and prev:
            return "participle_modifier"  # people limited by distance
        if head in ATTRIBUTIVE_ED and nxt in PREPOSITIONS:
            return "participle_modifier"
        return "verb"

    # ---- adjective-only heads: attributive vs predicative ----------
    if head in ADJ_ONLY and head not in ("complete", "separate", "direct"):
        if noun_like(nxt) and (prev in DETERMINERS or prev in ADVERBS
                               or prev2 in DETERMINERS):
            return "adjective"  # the most effective way, an essential
                                  # source, their own proven neglect
        if prev in BE or prev in ("also", "very", "more", "most", "remain",
                                  "remains", "become", "becomes", "seem",
                                  "seems", "quite", "rather", "so", "too") \
                or prev2 in BE or prev2 in ("remain", "remains", "become",
                                            "becomes"):
            return "adjective_predicative"
        if nxt in PREPOSITIONS or not nxt:
            return "adjective_predicative"
        return "adjective"

    # ---- noun/verb/adjective homographs -----------------------------
    if head in ("direct", "separate") and noun_like(nxt) \
            and prev not in MODALS and prev != "to":
        return "adjective"  # direct interaction, a separate reason
    if head in NOUN_HOMOGRAPHS or head.endswith(
            ("tion", "sion", "ness", "ment", "ity", "ance", "ence")):
        # verb contexts first
        if prev in MODALS or (prev in ADVERBS and prev2 in MODALS):
            return "verb"  # can complete/support, may separate
        if prev == "to" and not (head in ("needs", "disadvantages",
                                          "advantages", "results",
                                          "accounts", "benefits",
                                          "costs") and nxt == "that"):
            return "verb"  # to study, to complete, to pay
                                  # (but respond to needs that...)
        if head == "complete" and prev == "enough":
            return "verb"  # easy enough to complete (prev is enough)
        if prev in ("who", "which", "i", "we", "they", "he", "she",
                    "you") or (prev == "that" and head not in (
                        "needs", "disadvantages", "results", "accounts",
                        "claim")):
            return "verb"
        if head == "work" and nxt in ("hard", "at", "comfortably",
                                      "long", "together"):
            return "verb"
        if head == "need" and prev not in DETERMINERS \
                and prev not in PREPOSITIONS and noun_like(nxt):
            return "verb"  # citizens need accurate information, ill need help
        if head == "needs" and prev not in PREPOSITIONS \
                and prev not in DETERMINERS and nxt != "that":
            return "verb"
        if head == "separate" and prev not in DETERMINERS \
                and not noun_like(nxt):
            return "verb"
        if head == "support" and prev == "and" and nxt == "affected":
            return "verb"  # mobilising citizens to demand... and support...
        if head == "claim" and prev not in DETERMINERS \
                and prev not in ADJ_ONLY:
            return "verb"  # people claim that...
        # noun contexts
        if head in NOUN_MODIFIERS and noun_like(nxt) \
                and prev not in MODALS and prev != "to":
            # study habits, support session, pay packet, work experience;
            # but a subject + verb + object keeps the verb reading when
            # the previous word is a subject pronoun (handled above).
            if nxt in HEAD_NOUNS:
                return "noun_modifier"
            if prev in DETERMINERS or prev in ADJ_ONLY or prev in (
                    "weak", "only", "available", "general", "everyday",
                    "little", "such", "common", "broader", "low",
                    "guaranteed", "flexible", "postgraduate", "scarce",
                    "public", "university") or clause_start \
                    or prev in PREPOSITIONS or prev in ADVERBS:
                return "noun_modifier"
        if prev in DETERMINERS or prev in ADJ_ONLY:
            if head in ("separate", "complete", "direct") and noun_like(nxt):
                return "adjective"  # a separate reason, the complete set
            return "noun"  # the claim that..., its disadvantages
        if prev in PREPOSITIONS:
            return "noun"  # respond to needs that...
        if head in ("support", "funding", "study", "pay") \
                and prev in ("and", "or") and nxt in ADVERBS:
            return "noun"  # preparation and support afterwards
        if nxt in FINITE_STOP or nxt in BE or nxt in MODALS \
                or (nxt in ADVERBS and nxt2 in FINITE_STOP):
            return "noun"  # disadvantages outweigh, funding remains
        if nxt in PREPOSITIONS and (clause_start or prev in (
                "and", "or") or prev in ADJ_ONLY
                or prev in FINITE_STOP or prev in BE):
            return "noun"  # funding for quality..., creates benefits beyond...
        if head in ("practice", "suffering", "disadvantages",
                    "advantages") and prev:
            return "noun"
        if head == "complete":
            return "verb"
        if head in ("separate", "direct") and noun_like(nxt):
            return "adjective"

    if prev in MODALS or prev == "to" or prev2 in MODALS:
        return "verb"
    if prev in PRONOUNS or prev in ("do", "does", "did"):
        return "verb"
    if head.endswith("s") and prev in DETERMINERS:
        return "noun"
    return "verb"


def hint_phrase(en, span, kind):
    """Short context phrase after the blank; never quotes the next
    clause's finite verb as if it were the complement."""
    # Quoted phrase must be verbatim in the sentence: stop at the
    # first comma/semicolon/colon/period after the blank instead of
    # splicing words across the boundary ("engaging displays,
    # storytelling" -> "engaging displays storytelling").
    segment = re.split(r"[,;:.]", en[span["end"]:], maxsplit=1)[0]
    after_raw = words_of(segment)
    after = [w.lower() for w in after_raw]
    nxt = after[0] if after else ""
    if kind in ("adjective", "noun_modifier"):
        out = []
        for word in after_raw[:2]:
            w = word.lower()
            if out and (w in PREPOSITIONS or w in BE or w in MODALS
                        or w in CONJUNCTIONS
                        or (w in FINITE_STOP and w not in NOUN_HOMOGRAPHS)
                        or w in ADVERBS):
                break
            out.append(word)
            if len(out) == 1 and (len(after) < 2 or after[1] in
                                  PREPOSITIONS or after[1] in BE
                                  or after[1] in MODALS
                                  or after[1] in CONJUNCTIONS
                                  or (after[1] in FINITE_STOP
                                      and after[1] not in NOUN_HOMOGRAPHS)
                                  or after[1] in ADVERBS):
                break
        return " ".join(out)
    if kind == "noun":
        if nxt in PREPOSITIONS:
            out = []
            for word in after_raw[:3]:
                w = word.lower()
                if out and (w in CONJUNCTIONS or w in BE or w in MODALS
                            or (w in FINITE_STOP
                                and w not in NOUN_HOMOGRAPHS)):
                    break
                out.append(word)
            while out and out[-1].lower() in (
                    CONJUNCTIONS | DETERMINERS | PREPOSITIONS):
                out.pop()
            return " ".join(out)
        return ""
    # verb / gerund / participle: object or complement phrase. A
    # finite verb stops the phrase, except right after a determiner
    # or adjective, where a homograph is the noun ("a visit", "their
    # needs", "the labour market", "broader study").
    out = []
    for i, word in enumerate(after_raw[:4]):
        w = word.lower()
        if i and (w in CONJUNCTIONS or w in BE or w in MODALS):
            break
        if i and w in FINITE_STOP and w not in NOUN_HOMOGRAPHS \
                and out[-1].lower() not in DETERMINERS \
                and out[-1].lower() not in ADJ_ONLY \
                and not out[-1].lower().endswith(("ing", "ed", "’s", "'s")) \
                and out[0].lower() not in PREPOSITIONS:
            break
        if i >= 2 and w in PREPOSITIONS:
            break
        if i and w in ADVERBS and kind == "verb" \
                and not (out and out[0].lower() in PREPOSITIONS):
            break
        out.append(word)
        if len(out) >= 3:
            break
    while len(out) > 1 and out[-1].lower() in (
            CONJUNCTIONS | DETERMINERS | PREPOSITIONS):
        out.pop()
    if len(out) == 1 and out[0].lower() in (
            "and", "or", "but", "to", "the", "a", "an"):
        return ""
    return " ".join(out)


def _span_safe(en, span):
    """Offset matches verbatim with word boundaries on both sides
    (mirrors spanIsSafe in language-lab.js). A span can match the
    slice yet be unsafe: "on" at the tail of "discussion" after a
    later sentence edit shifted the offsets (2026 de135 intro2)."""
    if not span or not span.get("text"):
        return False
    start, end = span.get("start"), span.get("end")
    if not isinstance(start, int) or not isinstance(end, int):
        return False
    if start < 0 or end > len(en) or end <= start:
        return False
    if en[start:end] != span["text"]:
        return False
    word = r"[A-Za-z0-9'’-]"
    return not (start and re.match(word, en[start - 1])) \
        and not (end < len(en) and re.match(word, en[end]))


def _occurrences(en, text):
    if not text:
        return []
    return [{"start": m.start(), "end": m.end(),
             "text": en[m.start():m.end()]}
            for m in re.finditer(
                r"(?<![A-Za-z0-9'’-])" + re.escape(text)
                + r"(?![A-Za-z0-9'’-])", en, re.I)]


def repair_cloze_span(en, cloze, vocab=()):
    """Repair a cloze span invalidated by a later content edit.

    - Unsafe span (offsets drifted / cuts a word): relocate to the
      word-boundary occurrence of the same text, preferring the one
      immediately after the phrase quoted in the hint ("depends"
      -> "on"), else the nearest occurrence.
    - Span cutting a tab-2 fixed phrase (blanking "disagree" inside
      the vocab term "largely disagree", 2025 de113 intro2): expand
      the blank to the whole phrase; variants for the old head no
      longer substitute, so answers reset to the phrase alone.
    Returns True when the cloze changed. Idempotent: a safe,
    non-overlapping span is left untouched."""
    span = cloze.get("span")
    if not span or not span.get("text"):
        return False
    changed = False
    if not _span_safe(en, span):
        candidates = _occurrences(en, span["text"])
        if candidates:
            chosen = None
            quoted = re.search(r"“([^”]+)”", cloze.get("hintVi") or "")
            if quoted:
                for q in _occurrences(en, quoted.group(1)):
                    for cand in candidates:
                        if cand["start"] > q["end"] and not \
                                en[q["end"]:cand["start"]].strip():
                            chosen = cand
                            break
                    if chosen:
                        break
            if chosen is None:
                chosen = min(candidates,
                             key=lambda c: abs(c["start"] - span["start"]))
            answers = [chosen["text"] if a.lower() == span["text"].lower()
                       else a for a in cloze.get("answers") or []]
            if chosen["text"] not in answers:
                answers.insert(0, chosen["text"])
            cloze["answers"] = answers
            cloze["span"] = span = chosen
            changed = True
    overlaps = []
    for item in vocab or ():
        term = item.get("term") if isinstance(item, dict) else item
        if not term or term.lower() == span["text"].lower():
            continue
        for occ in _occurrences(en, term):
            if occ["start"] < span["end"] and span["start"] < occ["end"] \
                    and (occ["start"], occ["end"]) != \
                    (span["start"], span["end"]):
                overlaps.append((occ, item))
    if overlaps:
        occ, item = max(overlaps,
                        key=lambda pair: pair[0]["end"] - pair[0]["start"])
        cloze["span"] = occ
        cloze["answers"] = [occ["text"]]
        pos = item.get("pos", "") if isinstance(item, dict) else ""
        after = [w.lower() for w in words_of(en[occ["end"]:])]
        if "verb" in pos and after[:1] == ["that"]:
            cloze["hintVi"] = ("Cụm động từ nêu lập trường, đi với "
                               "mệnh đề that ngay sau chỗ trống.")
        elif "noun" in pos:
            cloze["hintVi"] = ("Cụm danh từ cố định trong câu mẫu, "
                               "điền nguyên cụm.")
        else:
            cloze["hintVi"] = ("Cụm cố định trong câu mẫu, "
                               "điền nguyên cụm.")
        changed = True
    return changed


def make_hint(en, cloze):
    span = cloze["span"]
    head = span["text"].lower()
    _, _, _, prev, prev2, nxt, nxt2, _ = context(en, span)
    old_hint = cloze.get("hintVi") or ""
    # "rather than on developing…" (2026 de12 b1s1): the blank stands
    # before a preposition phrase parallel to "spend money on…", not
    # before a bare -ing verb; a hint claiming the latter is false.
    if head in ("rather than", "instead of") \
            and "đứng trước động từ dạng -ing" in old_hint \
            and not nxt.endswith("ing"):
        return ("Cụm chỉ lựa chọn được ưu tiên hơn lựa chọn còn lại."
                if head == "rather than" else
                "Cụm chỉ sự thay thế, theo sau là danh từ hoặc V-ing.")
    # A quoted phrase must be verbatim in the sentence (collocation
    # hints regenerate their phrase below; other targets fall back
    # to a generic hint instead of quoting a stale phrase).
    quoted = re.search(r"“([^”]+)”", old_hint)
    quoted_bad = bool(quoted) \
        and quoted.group(1).lower() not in en.lower()
    if quoted_bad and cloze.get("target") == "preposition":
        return "Giới từ cố định trong cụm của câu mẫu."
    if quoted_bad and cloze.get("target") == "linker":
        return "Từ/cụm nối trong câu mẫu, điền theo ngữ cảnh hai vế."
    if cloze.get("target") == "verb_pattern":
        # the claim that... is a noun, not the main verb
        if head == "claim" and prev in DETERMINERS:
            return ("Danh từ then chốt trong cụm danh từ của câu mẫu, "
                    "đi với mệnh đề that phía sau.")
        # find/show that amount/performance: that is a determiner
        # (not that money is...: money is the that-clause subject)
        # "It is (often/widely) argued that…": argued is a past
        # participle in a passive reporting structure, not the main
        # finite verb (that is "is").
        if head.endswith("ed") and (prev in BE
                or (prev in ADVERBS and prev2 in BE)):
            return ("Phân từ quá khứ trong cấu trúc bị động báo cáo "
                    "quan điểm, đi với mệnh đề that ngay sau chỗ trống.")
        after_words = [w.lower() for w in words_of(en[span["end"]:])]
        if nxt == "that" and nxt2 in ("amount", "performance") \
                and (len(after_words) < 3
                     or after_words[2] in PREPOSITIONS):
            return f"Động từ kết hợp với “that {nxt2}” trong câu mẫu."
        if quoted_bad:
            return ("Động từ chính đi với mệnh đề that ngay sau "
                    "chỗ trống." if nxt == "that" else
                    "Động từ chính trong câu mẫu.")
        return cloze.get("hintVi") or (
            "Động từ chính đi với mệnh đề that ngay sau chỗ trống.")
    if cloze.get("target") != "collocation_head":
        return cloze.get("hintVi")
    kind = blank_type(en, span)
    # Keep the existing hint when its part-of-speech label already
    # matches the context type (only wrong labels are rewritten, which
    # also minimises merge surface). Exceptions: a false "subject"
    # claim, and a quoted phrase that contains the next clause's
    # finite verb ("disadvantages outweigh its funding").
    old = cloze.get("hintVi") or ""
    old_kind = None
    if old.startswith("Tính từ vị ngữ"):
        old_kind = "adjective_predicative"
    elif old.startswith("Tính từ"):
        old_kind = "adjective"
    elif old.startswith("Danh từ bổ nghĩa"):
        old_kind = "noun_modifier"
    elif old.startswith("Danh từ"):
        old_kind = "noun"
    elif old.startswith("Động từ dạng V-ing"):
        old_kind = "gerund"
    elif old.startswith("Phân từ"):
        old_kind = "participle"
    elif old.startswith("Liên từ"):
        old_kind = "conjunction"
    elif old.startswith("Động từ"):
        old_kind = "verb"
    quoted = re.search(r"“([^”]*)”", old)
    qwords = [w.lower() for w in words_of(quoted.group(1))] if quoted else []
    quoted_finite = bool(qwords) \
        and qwords[0] not in ("how", "who", "what", "whether", "which",
                              "where", "when") and (
        # outweigh its funding / remains necessary: finite verb first
        (qwords[0] in FINITE_STOP and qwords[0] not in NOUN_HOMOGRAPHS
         and len(qwords) > 1 and qwords[1] in DETERMINERS | PRONOUNS)
        # earnings protects / students stay / therefore produce
        or any(w in FINITE_STOP and w not in NOUN_HOMOGRAPHS
               and qwords[i - 1] not in DETERMINERS
               and qwords[i - 1] not in ADJ_ONLY
               and qwords[i - 1] not in PREPOSITIONS
               and not qwords[i - 1].endswith(("ing", "ed", "’s", "'s"))
               for i, w in enumerate(qwords) if i))
    quoted_not_verbatim = bool(quoted) \
        and quoted.group(1).lower() not in en.lower()
    if old and old_kind == kind and "làm chủ thể" not in old \
            and not quoted_finite and not quoted_not_verbatim:
        return old
    if old and kind in ("participle_present", "participle_modifier") \
            and old_kind == "participle" and not quoted_finite \
            and not quoted_not_verbatim:
        return old
    if old and kind == "adjective" and old_kind == "noun_modifier" \
            and head in ("working", "living", "funding", "learning",
                         "training", "teaching", "reading", "writing",
                         "speaking", "listening", "housing", "recycling",
                         "climbing") and not quoted_finite \
            and not quoted_not_verbatim:
        return old  # working culture: noun-modifier label is fine
    phrase = hint_phrase(en, span, kind)
    # never leak an accepted answer in the hint
    for answer in cloze.get("answers") or [span["text"]]:
        if answer.lower() in phrase.lower().split():
            phrase = ""
    ctx = f"“{phrase}”" if phrase else "phần còn lại của cụm"
    if kind == "adjective":
        return f"Tính từ đứng trước {ctx} trong cụm danh từ của câu mẫu."
    if kind == "adjective_predicative":
        return (f"Tính từ vị ngữ sau động từ nối, đi với {ctx} "
                f"trong câu mẫu.")
    if kind == "noun_modifier":
        return f"Danh từ bổ nghĩa đứng trước {ctx} trong cụm danh từ của câu mẫu."
    if kind == "noun":
        if phrase:
            return f"Danh từ then chốt trong cụm danh từ của câu mẫu, đi với {ctx}."
        return "Danh từ then chốt trong cụm danh từ của câu mẫu."
    if kind == "conjunction":
        if head == "while":
            return ("Liên từ đối chiếu/đồng thời, mở đầu mệnh đề rút "
                    "gọn phía sau trong câu mẫu.")
        return "Liên từ mở đầu mệnh đề phụ phía sau trong câu mẫu."
    if kind == "gerund":
        return f"Động từ dạng V-ing đi với {ctx} trong câu mẫu."
    if kind == "participle_present":
        return f"Phân từ hiện tại bổ nghĩa đi với {ctx} trong câu mẫu."
    if kind == "participle_modifier":
        return f"Phân từ quá khứ bổ nghĩa đi với {ctx} trong câu mẫu."
    if kind == "participle_passive":
        return (f"Phân từ quá khứ trong cấu trúc bị động, đi với {ctx} "
                f"trong câu mẫu.")
    if kind == "participle_perfect":
        return (f"Phân từ quá khứ trong cấu trúc hoàn thành, đi với {ctx} "
                f"trong câu mẫu.")
    # to + infinitive: nói rõ nguyên mẫu để không điền dạng -s/-ed;
    # to giới từ + V-ing đi nhánh gerund ở trên, không vào đây.
    if re.search(r"\bto\s+$", en[:span["start"]], re.I):
        return (f"Động từ nguyên mẫu sau “to”, kết hợp với {ctx} "
                f"trong câu mẫu.")
    return f"Động từ kết hợp với {ctx} trong câu mẫu."


# ------------------------------------------------------------- variants
SIGNIFICANT_GROUP = {"significant", "substantial", "considerable"}
SUGGEST_GROUP = {"suggest", "suggests", "indicate", "indicates"}


def instead_of_ok(en, span):
    """instead of substitutes for rather than ONLY before a noun
    phrase or V-ing (incl. simply/merely + V-ing). Before a
    preposition phrase ("rather than on developing technology",
    parallel to "spend money on…"), a bare verb or a clause it is
    ungrammatical, so the variant must be dropped. Mirrors
    _instead_of_ok in cloze_assembly.py / check.js."""
    after = [w.lower() for w in words_of(en[span["end"]:])]
    if not after:
        return False
    if after[0].endswith("ing"):
        return True
    if after[0] in ("simply", "merely"):
        return len(after) > 1 and after[1].endswith("ing")
    return after[0] in DETERMINERS or after[0] in (
        "it", "them", "this", "that", "these", "those", "one")


def fix_answers(en, cloze):
    """Drop wrong exact-recall variants; keep the original + safe ones.

    Removed (round-3 scan of every variant group in the corpus):
    suggest<->indicate (propose/tentative vs evidence shows),
    significant/substantial/considerable (important vs large in
    amount -- "significant artefacts/opportunity" is not
    "substantial/considerable artefacts/opportunity"),
    find<->discover before determiner-that ("find that amount"),
    and instead of<->rather than where the following context
    forbids the substitution (see instead_of_ok).
    The remaining groups were checked in context and substitute
    grammatically without changing stance strength.
    """
    answers = list(cloze.get("answers") or [cloze["span"]["text"]])
    original = cloze["span"]["text"].lower()
    after = en[cloze["span"]["end"]:]
    kept = []
    for answer in answers:
        low = answer.lower()
        if low == original:
            kept.append(answer)
            continue
        if original in SUGGEST_GROUP and low in SUGGEST_GROUP:
            continue
        if original in SIGNIFICANT_GROUP and low in SIGNIFICANT_GROUP:
            continue
        if original in ("find", "discover") and low in ("find", "discover") \
                and re.match(r"\s+that\s+(amount|sum|money)\b", after, re.I):
            continue
        if {original, low} == {"instead of", "rather than"} \
                and not instead_of_ok(en, cloze["span"]):
            continue
        kept.append(answer)
    return kept


# ------------------------------------------------------------- assembly
def split_sentences(en):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z“\"])", en.strip())
    return [p.strip() for p in parts if p.strip()]


CLAUSE_STARTERS = {"although", "though", "because", "since", "unless",
                   "if", "when", "whenever", "while", "whereas", "where",
                   "which", "who", "whom", "whose", "that", "but", "and",
                   "or", "yet", "so", "despite", "without", "before",
                   "after", "once", "until", "provided", "whereas"}
ROLE_BY_STARTER = {
    "although": "concession_clause", "though": "concession_clause",
    "while": "concession_clause", "whereas": "concession_clause",
    "because": "subordinate_clause", "since": "subordinate_clause",
    "when": "subordinate_clause", "whenever": "subordinate_clause",
    "where": "subordinate_clause", "before": "subordinate_clause",
    "after": "subordinate_clause", "once": "subordinate_clause",
    "until": "subordinate_clause", "unless": "condition_clause",
    "if": "condition_clause", "provided": "condition_clause",
    "which": "relative_clause", "who": "relative_clause",
    "whom": "relative_clause", "whose": "relative_clause",
    "that": "that_clause", "despite": "adverbial",
    "without": "adverbial",
}
# Words a chunk must not end with / start with (would cut a fixed phrase).
BAD_END = DETERMINERS | PREPOSITIONS | MODALS | BE | HAVE | {
    "and", "or", "but", "yet", "so", "that", "which", "who", "to",
    "very", "more", "most", "less", "least", "such", "own", "other",
    "another", "each", "every", "any", "some", "no", "not", "also",
    "just", "even", "only", "rather", "quite", "too", "as", "than",
    "both", "either", "neither", "therefore", "however", "moreover",
    "furthermore", "consequently", "nevertheless", "nonetheless",
    "instead", "otherwise", "meanwhile", "finally", "first", "second",
    "third", "mainly", "largely", "primarily", "particularly",
    "especially", "generally", "typically", "actually", "simply",
    "merely", "increasingly", "gradually", "rapidly", "quickly",
    "slowly", "easily", "effectively", "fully", "partly", "strongly",
    "deeply", "widely", "clearly", "firmly", "naturally", "directly",
    "frequently", "rarely", "sometimes", "usually", "often", "always",
    "still", "then", "already", "now", "together", "alone"}
BAD_START = {"of", "than", "as"}


def fallback_chunks(sentence):
    """Conservative fixed-order chunking for a sentence the main
    generator could not split. Boundaries are scored: clause
    punctuation and clause starters first, then prepositional /
    infinitive boundaries; splits that cut a determiner/preposition/
    auxiliary from its complement are forbidden. No chunk is movable,
    so grading is exact relative order. Returns list of (text, role)
    or None when no 3-6 chunk split with every chunk >= 2 words
    (subject pronoun excepted) exists."""
    text = sentence.strip().rstrip(".!?").strip()
    tokens = text.split()
    n = len(tokens)
    if n < 7:
        return None
    clean = [re.sub(r"[^A-Za-z'’-]", "", t).lower() for t in tokens]

    def boundary_score(i):
        """Score for a split before token i (1..n-1); -inf if unsafe."""
        prev_tok, prev, nxt = tokens[i - 1], clean[i - 1], clean[i]
        if prev in BAD_END and not prev_tok.endswith((",", ";", ":")):
            return None
        if nxt in BAD_START:
            return None
        # Never split an adjective from its noun.
        if not prev_tok.endswith((",", ";", ":")) and (
                prev in ADJ_ONLY or prev in ATTRIBUTIVE_ED
                or prev in ATTRIBUTIVE_ING
                or re.search(r"(ic|ical|ous|ive|ful|less|able|ible)$",
                             prev)) and noun_like(nxt):
            return None
        if prev_tok.endswith((";", ":")):
            return 100
        if prev_tok.endswith(","):
            return 95 if i <= 3 else 90 if nxt in CLAUSE_STARTERS else 70
        if nxt in ("and", "or"):
            return 40  # NP coordination: keep together if possible
        if nxt in CLAUSE_STARTERS and prev not in DETERMINERS:
            return 80
        if nxt in PREPOSITIONS and nxt not in ("of", "to"):
            return 50
        if nxt == "to" and i + 1 < n and clean[i + 1] not in DETERMINERS:
            return 45  # to-infinitive
        if prev in FINITE_STOP or prev in BE or prev in MODALS:
            return 30  # after the verb phrase
        if nxt in DETERMINERS:
            return 25  # before an object NP
        return 10

    # Choose 3-6 chunks minimising length imbalance, preferring high
    # boundary scores; every chunk 2-11 words. DP per chunk count.
    scores = {i: boundary_score(i) for i in range(1, n)}
    best = None
    for chunk_count in range(3, 7):
        target = n / chunk_count
        # dp[pos] = (cost, splits) covering tokens[:pos] in k chunks
        dp = {0: (0.0, [])}
        for k in range(chunk_count):
            nxt_dp = {}
            for pos, (cost, splits) in dp.items():
                for end in range(pos + 2, min(n, pos + 11) + 1):
                    if k == chunk_count - 1 and end != n:
                        continue
                    if k < chunk_count - 1 and end >= n:
                        continue
                    if end < n and scores.get(end) is None:
                        continue
                    new_cost = cost + abs((end - pos) - target) \
                        - (scores.get(end) or 0) / 10.0
                    new_splits = splits + ([end] if end < n else [])
                    if end not in nxt_dp or new_cost < nxt_dp[end][0]:
                        nxt_dp[end] = (new_cost, new_splits)
            dp = nxt_dp
            if not dp:
                break
        if n in dp:
            ideal = max(3, min(6, round(n / 6)))
            cost = dp[n][0] + abs(chunk_count - ideal) * 3
            if best is None or cost < best[0]:
                best = (cost, dp[n][1])
    if best is None:
        return None
    bounds = [0] + best[1] + [n]
    chunks = []
    for k in range(len(bounds) - 1):
        part = " ".join(tokens[bounds[k]:bounds[k + 1]])
        first = clean[bounds[k]]
        if k == 0 and part.rstrip(",").lower() in (
                "however", "moreover", "furthermore", "therefore",
                "consequently", "nevertheless", "nonetheless",
                "admittedly", "overall", "for example", "for instance",
                "in addition", "in contrast", "by contrast",
                "as a result", "in conclusion", "on balance"):
            role = "linker"
        elif first in ROLE_BY_STARTER:
            role = ROLE_BY_STARTER[first]
        elif first in PREPOSITIONS:
            role = "prepositional_phrase"
        elif k == 0:
            role = "main_clause"
        else:
            role = "main_clause"
        chunks.append((part, role))
    if not 3 <= len(chunks) <= 6:
        return None
    return chunks


def make_fallback_assembly(en):
    sentences = split_sentences(en)
    assemblies = []
    for sentence in sentences:
        chunks = fallback_chunks(sentence)
        if not chunks:
            return None
        ids = [f"c{i + 1}" for i in range(len(chunks))]
        assemblies.append({
            "chunks": [{"id": ids[i], "role": role, "text": text}
                       for i, (text, role) in enumerate(chunks)],
            "precedence": [[ids[i], ids[i + 1]]
                           for i in range(len(ids) - 1)],
            "movable": [],
            "equivalent": [],
        })
    return assemblies[0] if len(assemblies) == 1 else assemblies


def honest_assembly_reason(en):
    """Structure-specific reason; never claims a long sentence is
    too short."""
    words = len(words_of(en))
    features = []
    if ";" in en:
        features.append("nhiều mệnh đề ngăn bằng dấu chấm phẩy")
    if ":" in en:
        features.append("cấu trúc hai chấm lồng mệnh đề")
    if len(split_sentences(en)) > 1:
        features.append("hai câu với quan hệ bổ nghĩa chặt")
    if re.search(r"\b(which|who|whose|that)\b", en, re.I):
        features.append("mệnh đề quan hệ/that lồng nhau")
    if words >= 28:
        features.append(f"câu dài {words} từ")
    detail = ", ".join(features) if features else \
        "cấu trúc mệnh đề lồng nhau"
    return (f"Câu có {detail} nên chưa tách được thành 3–6 mảnh mà "
            f"không cắt giữa cụm cố định hoặc làm sai quan hệ bổ nghĩa.")


# ------------------------------------------------------------------ main
def apply(data):
    stats = Counter()
    for prompt in data["prompts"]:
        for stance in prompt["stances"].values():
            slots = {s["slot"]: s for s in stance.get("slots", [])}
            for entry in stance.get("tab3_sentence_structure", []):
                slot = slots.get(entry["slot"])
                if not slot:
                    continue
                en = slot["en"]
                stats["records"] += 1
                cloze = entry.get("cloze")
                if cloze:
                    if repair_cloze_span(
                            en, cloze,
                            prompt.get("tab2_vocabulary") or ()):
                        stats["cloze_spans_repaired"] += 1
                    answers = fix_answers(en, cloze)
                    if answers != cloze.get("answers"):
                        stats["variant_records_fixed"] += 1
                        stats["variants_removed"] += \
                            len(cloze.get("answers") or []) - len(answers)
                        cloze["answers"] = answers
                    hint = make_hint(en, cloze)
                    if hint and hint != cloze.get("hintVi"):
                        stats["hints_fixed"] += 1
                        cloze["hintVi"] = hint
                if entry.get("assembly") is None:
                    stats["assembly_null_before"] += 1
                    assembly = make_fallback_assembly(en)
                    if assembly:
                        entry["assembly"] = assembly
                        entry.pop("assemblyReasonVi", None)
                        stats["assembly_generated"] += 1
                    else:
                        reason = honest_assembly_reason(en)
                        if reason != entry.get("assemblyReasonVi"):
                            stats["assembly_reason_fixed"] += 1
                        entry["assemblyReasonVi"] = reason
                        stats["assembly_null_after"] += 1
    # Recompute exercise counts from the data itself.
    cloze_count = assembly_records = assembly_parts = 0
    for prompt in data["prompts"]:
        for stance in prompt["stances"].values():
            for entry in stance.get("tab3_sentence_structure", []):
                if entry.get("cloze"):
                    cloze_count += 1
                assembly = entry.get("assembly")
                if assembly:
                    assembly_records += 1
                    assembly_parts += len(assembly) \
                        if isinstance(assembly, list) else 1
    counts = data.setdefault("counts", {})
    counts["cloze"] = cloze_count
    counts["assembly_records"] = assembly_records
    counts["assembly_parts"] = assembly_parts
    stats["cloze_count"] = cloze_count
    stats["assembly_records"] = assembly_records
    stats["assembly_parts"] = assembly_parts
    return stats


def main():
    path = ROOT / "academic-v2.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    stats = apply(data)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8")
    print(json.dumps(dict(stats), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
