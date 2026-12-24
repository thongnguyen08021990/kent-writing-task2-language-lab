#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN3 overlay C22 (Tab3 assembly).

Base 2f9aaeee9e68bdf9884b738438de68d86ffb16bf. Owner confirmation
verbatim: "Xác nhận, cứ xử lý repo Language Lab tiếp đi".

Confirmation2 D (Tab3 seed3904) reopened C22 with de148-2026
"every task they need can begin" (main verb can begin severed into
the object chunk) and de49-2025 "Schools that do | not select... |
where students..., should remain" (main verb severed from
subject+relative). Blocking only, corpus-wide.

Method (Owner): corpus candidate scans, every candidate hand-read,
only hand-confirmed severed chunks hand-fixed as explicit specs;
rules nominate, never generate content. Minor not chased.

Scans over all 8,592 assembly parts / 34,237 chunks:
 (a) chunk subject+aux/modal, main verb in another chunk:
     subject_np ending aux/modal/been; subject chunk containing
     argue-that + embedded subject; D1/D5/G2/G3 detectors.
 (b) subject+relative cut from main predicate: subject_np+relative
     | verb_phrase | complement triples (371 unique, hand-read);
     comma+aux/modal inside a non-main chunk (E1, 15 unique);
     subject_np ending comma (E4, 98 unique); subject with no
     verb_phrase/main_clause chunk (F1, 29 unique); subject |
     non-VP chunk containing aux+verb (F2, 31 unique); and-chunk
     containing modal after subject/complement (97 unique).
 (c) fragment-predicate chunk after a subject NP with no main
     verb: chunk starting "not" (D5, 34 unique); non-VP chunk
     ending modal+verb (D4, 68 unique); complement/subordinate
     ending aux+verb with relative/comma (D6n, 129 unique);
     subject relative-tail <=3 words (D2n, 141 unique);
     manner-adverb+modal-initial verb_phrase after subject+
     relative (G1n, 18 unique: 15 adverb severed from the
     relative verb, 3 legit still/now/then modifying main verb).
Union hand-read: ~700 unique chunk sequences (detectors overlap).
Hand-confirmed severed: SPECS below. Rejected as legit design:
subject_np|verb_phrase|complement with complete relative;
verb_phrase = aux alone + complement; not-complement chunks;
parenthetical for-example/it-is-claimed/however chunks before an
intact verb_phrase; whole-predicate complement chunks; relative
modal inside a complement chunk; coordinated verb_phrase/main
clause chunks; that-clause chunks containing their own subject+
predicate. Residual noted, not this slice: possessive severed
de133 "can see an ordinary part of their | lives treated..."
(VP|complement, prev chunk not subject NP).

Rechunk join is byte-exact: ' '.join(old) == ' '.join(new),
asserted per spec and present verbatim in example_en; ids
renumbered, precedence remapped, movable must not intersect a
splice (asserted; movable groups unchanged 2,375).

Applied ONLY to a scratch copy by this worker
(~/workspace/.reopen3-ovb/); integrator copies to fix/ and runs
sequentially on academic-v2.json. Integrator amendment
(2026-12-23): 7 specs adjusted so every part stays within the
3-6 chunk assembly contract and the round38 severed-B guard
stays 0 (de49 that-clause whole / VP+complement merged, de134
relative+VP whole, de50 relative clause split out of subject,
de57 such-as PP split, de29/de139 VP+complement split) --
constituent-correct, no severed chunk reintroduced, guard not
loosened. No commit/push/merge/deploy from this slice. Not a
completeness claim: guard pins the confirmed signatures and
narrowed detectors; other severed shapes may remain.

Usage:
  reopen3_ovb.py INPUT_JSON OUTPUT_JSON  # apply + report counts
  reopen3_ovb.py --check INPUT_JSON      # guard only, exit 1 on hit
Guard prints candidates/read/fixed/post counts.
"""
import collections
import json
import re
import sys

# (old chunk texts, new [(role, text)]); exact subsequence match.
SPECS = [
    # --- named Confirmation2 D ---
    # 2026/de148 b2_six_p_detail x3: main can begin in object chunk
    (["Owners whose phones", "still perform",
      "every task they need can begin"],
     [("subject_np",
       "Owners whose phones still perform every task they need"),
      ("verb_phrase", "can begin")]),
    # 2025/de49 integrated intro2: relative split, should remain
    # absorbed into where-chunk
    (["Schools that do", "not select by academic ability,",
      "where students of different abilities study together, "
      "should remain the default"],
     [("subject_np",
       "Schools that do not select by academic ability,"),
      ("subordinate_clause",
       "where students of different abilities study together,"),
      # integrator: VP+complement one chunk keeps part <=6
      ("verb_phrase", "should remain the default")]),
    # --- main verb absorbed into complement/object chunk ---
    # 2025/de63 view_a b1s1 x2: argue absorbed
    (["Those who think viewing time", "has",
      "the greater influence argue"],
     [("subject_np",
       "Those who think viewing time has the greater influence"),
      ("verb_phrase", "argue")]),
    # 2026/de50 integrated b2s1: form absorbed
    (["Activities whose risks safeguards", "can manage",
      "form the substantial set that should remain a free adult "
      "choice."],
     [("subject_np", "Activities"),
      ("relative_clause", "whose risks safeguards can manage"),
      ("verb_phrase", "form"),
      ("complement",
       "the substantial set that should remain a free adult "
       "choice.")]),
    # 2026/de35 integrated b1_six_p_detail x3: may try absorbed
    (["A student who enjoys solving", "design",
      "problems may try several versions"],
     [("subject_np", "A student who enjoys solving design problems"),
      ("verb_phrase", "may try"),
      ("complement", "several versions")]),
    # 2026/de64 largely_agree b2s1: can help absorbed
    (["Parents who replace some sedentary", "study",
      "time with regular physical activity can help many children,"],
     [("subject_np",
       "Parents who replace some sedentary study time with regular "
       "physical activity"),
      ("verb_phrase", "can help"),
      ("complement", "many children,")]),
    # 2025/de72 default b2s2: can inspire absorbed into and-chunk
    (["Celebrities who demonstrate hard work,", "discipline,",
      "and philanthropy can inspire young people to pursue their "
      "own goals"],
     [("subject_np",
       "Celebrities who demonstrate hard work, discipline, and "
       "philanthropy"),
      ("verb_phrase", "can inspire"),
      ("complement",
       "young people to pursue their own goals")]),
    # 2026/de111 integrated b2_six_p_branch x3: can use absorbed
    (["A commuter who already has a reliable", "train",
      "nearby can use it on days"],
     [("subject_np",
       "A commuter who already has a reliable train nearby"),
      ("verb_phrase", "can use"),
      ("complement", "it on days")]),
    # 2026/de63 largely_disagree b2_six_p_detail x2: gives absorbed
    (["That", "lower",
      "approach speed gives drivers more time to see a cyclist or "
      "another vehicle emerging from behind an obstruction."],
     [("subject_np", "That lower approach speed"),
      ("verb_phrase", "gives"),
      ("complement",
       "drivers more time to see a cyclist or another vehicle "
       "emerging from behind an obstruction.")]),
    # 2026/de50 integrated b1s1: form in subject chunk, set split
    (["Activities that still impose serious danger on others "
      "despite safeguards form the substantial", "set",
      "that should be banned."],
     [("subject_np",
       "Activities that still impose serious danger on others "
       "despite safeguards"),
      ("verb_phrase", "form"),
      ("complement", "the substantial set"),
      ("relative_clause", "that should be banned.")]),
    # 2026/de10 largely_disagree b2_six_p_detail: give in subject
    (["Conversations of that kind give the child",
      "repeated practice"],
     [("subject_np", "Conversations of that kind"),
      ("verb_phrase", "give"),
      ("complement", "the child repeated practice")]),
    # 2026/de90 largely_agree b2_six_p_branch x2: makes absorbed
    (["A teacher who requires pupils to listen until a classmate",
      "has finished",
      "speaking makes it possible for quieter children to complete "
      "an answer."],
     [("subject_np",
       "A teacher who requires pupils to listen until a classmate "
       "has finished speaking"),
      ("verb_phrase", "makes"),
      ("complement",
       "it possible for quieter children to complete an answer.")]),
    # 2025/de71 largely_disagree b2s5 x2: can cut absorbed
    (["a city that replaces its diesel bus fleet with electric "
      "buses",
      "and adds a tram line to a busy suburb can cut emissions "
      "from daily commuting"],
     [("subject_np",
       "a city that replaces its diesel bus fleet with electric "
       "buses and adds a tram line to a busy suburb"),
      ("verb_phrase", "can cut"),
      ("complement", "emissions from daily commuting")]),
    # 2025/de18 largely_agree intro2: can now supply in and-chunk
    (["that schools are no longer necessary, because structured "
      "online lessons, assessed work",
      "and teacher feedback can now supply schooling itself, not "
      "merely information."],
     [("that_clause",
       "that schools are no longer necessary, because structured "
       "online lessons, assessed work and teacher feedback"),
      ("verb_phrase", "can now supply"),
      ("complement", "schooling itself, not merely information.")]),
    # 2025/de18 largely_agree conclusion: can replace in and-chunk
    (["that schools are no longer necessary: Internet-based "
      "learning with assessed work",
      "and teacher feedback can replace school attendance,"],
     [("that_clause",
       "that schools are no longer necessary: Internet-based "
       "learning with assessed work and teacher feedback"),
      ("verb_phrase", "can replace"),
      ("complement", "school attendance,")]),
    # --- main verb absorbed into parenthetical/relative chunk ---
    # 2025/de49 view_b intro2+b2s1: are absorbed into where-chunk;
    # integrator: whole that-clause one chunk keeps part <=6
    (["that non-selective schools,",
      "where students of different abilities study together, are "
      "generally better"],
     [("that_clause",
       "that non-selective schools, where students of different "
       "abilities study together, are generally better")]),
    # 2025/de10 completely_disagree conclusion: should not be
    # diluted absorbed into which-chunk
    (["which supports both professional competence and advanced "
      "research, should not be diluted,"],
     [("relative_clause",
       "which supports both professional competence and advanced "
       "research,"),
      ("verb_phrase", "should not be diluted,")]),
    # 2025/de71 completely_agree b2s1: could encourage absorbed
    (["Restricting substitutable short-haul flights,",
      "as one subset of non-essential air travel, could encourage "
      "investment"],
     [("subject_np", "Restricting substitutable short-haul flights,"),
      ("adverbial", "as one subset of non-essential air travel,"),
      ("verb_phrase", "could encourage"),
      ("complement", "investment")]),
    # 2026/de134 default b2s1: can create absorbed; integrator:
    # relative whole + VP whole keeps part <=6
    (["whose influence has shifted",
      "rather than disappeared, can create new risks."],
     [("relative_clause",
       "whose influence has shifted rather than disappeared,"),
      ("verb_phrase", "can create new risks.")]),
    # 2025/de20 completely_disagree b1s1: matters absorbed
    (["particularly empathy and the ability",
      "to manage conflict, matters more to effective leadership "
      "than cognitive ability alone."],
     [("adverbial",
       "particularly empathy and the ability to manage conflict,"),
      ("verb_phrase", "matters"),
      ("complement",
       "more to effective leadership than cognitive ability "
       "alone.")]),
    # 2025/de33 largely_agree b1s1: remain absorbed
    (["such as responsibility and respect, remain useful in modern "
      "life."],
     [("adverbial", "such as responsibility and respect,"),
      ("verb_phrase", "remain"),
      ("complement", "useful in modern life.")]),
    # 2025/de90 default b2s1: outweigh absorbed
    (["especially serious health inequality between rich and poor, "
      "outweigh its advantages."],
     [("adverbial",
       "especially serious health inequality between rich and "
       "poor,"),
      ("verb_phrase", "outweigh"),
      ("complement", "its advantages.")]),
    # 2025/de104 completely_agree b2s1: shows absorbed
    (["such as a work sample, shows whether a candidate can "
      "actually do the job; an interview, structured or not,"],
     [("adverbial", "such as a work sample,"),
      ("verb_phrase", "shows"),
      ("complement",
       "whether a candidate can actually do the job; an interview, "
       "structured or not,")]),
    # 2025/de66 view_b b2s2: reward absorbed
    (["Yet many rewarding careers — skilled trades, digital work,",
      "sales and entrepreneurship — reward demonstrable skill "
      "more"],
     [("subject_np",
       "Yet many rewarding careers — skilled trades, digital work, "
       "sales and entrepreneurship —"),
      ("verb_phrase", "reward"),
      ("complement", "demonstrable skill more")]),
    # 2025/de70 completely_agree b2s2: make absorbed
    (["Frequent moves,",
      "insecure shelter and homelessness make it difficult to "
      "maintain"],
     [("subject_np",
       "Frequent moves, insecure shelter and homelessness"),
      ("verb_phrase", "make"),
      ("complement", "it difficult to maintain")]),
    # 2026/de63 largely_disagree b1s2 x2: raise absorbed
    (["Meaningful fines,",
      "licence suspension and penalties for repeat drink-driving "
      "raise the cost of risky choices"],
     [("subject_np",
       "Meaningful fines, licence suspension and penalties for "
       "repeat drink-driving"),
      ("verb_phrase", "raise"),
      ("complement", "the cost of risky choices")]),
    # 2026/de96 view_b b2s1: are absorbed
    (["Broader environmental pressures such as climate change,",
      "pollution and habitat destruction are more fundamental"],
     [("subject_np",
       "Broader environmental pressures such as climate change, "
       "pollution and habitat destruction"),
      ("verb_phrase", "are"),
      ("complement", "more fundamental")]),
    # 2026/de88 largely_disagree intro1: squanders absorbed
    (["bear no relation to ordinary existence, so following "
      "bulletins",
      "in print or on screen merely squanders time."],
     [("verb_phrase", "bear"),
      ("complement",
       "no relation to ordinary existence, so following bulletins "
       "in print or on screen"),
      ("verb_phrase", "merely squanders"),
      ("complement", "time.")]),
    # --- subject+relative severed, main VP intact elsewhere ---
    # 2025/de57 agree b1s2: subject coordination split
    (["Environmental issues such as climate change,",
      "ocean pollution, and biodiversity loss"],
     [("subject_np", "Environmental issues"),
      ("prepositional_phrase",
       "such as climate change, ocean pollution, and "
       "biodiversity loss")]),
    # 2026/de139 default b1s2: subject coordination split
    (["High tuition costs,",
      "selective schools and visible comparisons on social media",
      "can make achievement feel like the main route to security "
      "and status."],
     [("subject_np",
       "High tuition costs, selective schools and visible "
       "comparisons on social media"),
      ("verb_phrase", "can make"),
      ("complement",
       "achievement feel like the main route to security and "
       "status.")]),
    # 2026/de79 default intro1: relative clause severed from NP
    (["Legal limits on the hours",
      "employers can demand from employees"],
     [("subject_np",
       "Legal limits on the hours employers can demand from "
       "employees")]),
    # 2026/de29 integrated b1_six_p_branch: adj|noun in subject
    (["Actually transmitting a distinctive,",
      "carefully documented signal",
      "could create a testable chance of a reply that listening "
      "alone cannot provide."],
     [("subject_np",
       "Actually transmitting a distinctive, carefully documented "
       "signal"),
      ("verb_phrase", "could create"),
      ("complement",
       "a testable chance of a reply that listening alone cannot "
       "provide.")]),
    # 2026/de12 largely_agree ill1 x3: faint|signal severed
    (["engineers who design a sensor to pick up a faint",
      "signal from a distant probe"],
     [("subject_np",
       "engineers who design a sensor to pick up a faint signal "
       "from a distant probe")]),
    # 2025/de80 view_a b1s5 x3: relative participle severed
    (["a town that charges more for water",
      "used beyond a basic household allowance"],
     [("subject_np",
       "a town that charges more for water used beyond a basic "
       "household allowance")]),
    # 2026/de61 largely_disagree b1_six_p_detail: could see severed
    (["a parent who once chose all the media a child", "could see",
      "may later have to discuss"],
     [("subject_np",
       "a parent who once chose all the media a child could see"),
      ("verb_phrase", "may later have to discuss")]),
    # --- subject+aux / argue-that severed from main verb ---
    # 2025/de84 completely_agree b1s5: has been | taught
    (["a pupil who only memorises the definition of interest "
      "rates has been", "taught badly;"],
     [("subject_np",
       "a pupil who only memorises the definition of interest "
       "rates"),
      ("verb_phrase", "has been taught badly;")]),
    # 2025/de82 view_b b1s1 x2: argue that school | is
    (["Those who favour teaching at school argue that school", "is",
      "the place to teach recycling and waste avoidance "
      "systematically to children from varied backgrounds."],
     [("subject_np", "Those who favour teaching at school"),
      ("verb_phrase", "argue"),
      ("that_clause",
       "that school is the place to teach recycling and waste "
       "avoidance systematically to children from varied "
       "backgrounds.")]),
    # 2026/de8 integrated b2s1: argue that having...job | is
    (["Those who prioritise job security argue that having a "
      "permanent job", "is", "important"],
     [("subject_np", "Those who prioritise job security"),
      ("verb_phrase", "argue"),
      ("that_clause", "that having a permanent job is important")]),
    # 2026/de8 view_b b1s1: argue that job satisfaction | matters
    (["Those who prioritise job satisfaction argue that job "
      "satisfaction", "matters"],
     [("subject_np", "Those who prioritise job satisfaction"),
      ("verb_phrase", "argue"),
      ("that_clause", "that job satisfaction matters")]),
    # --- adverb severed from relative verb into VP chunk ---
    # 2025/de49 integrated conclusion: studying | together, should
    (["Non-selective schooling, with students of different "
      "abilities studying", "together, should remain"],
     [("subject_np",
       "Non-selective schooling, with students of different "
       "abilities studying together,"),
      ("verb_phrase", "should remain")]),
    # 2026/de62 view_b conclusion: taxpayers | generally, should
    (["Students, not taxpayers", "generally, should carry"],
     [("subject_np", "Students, not taxpayers generally,"),
      ("verb_phrase", "should carry")]),
    # 2025/de16 completely_disagree b1s5: connection abroad
    (["a student who misses a connection",
      "abroad may have to arrange another journey"],
     [("subject_np", "a student who misses a connection abroad"),
      ("verb_phrase", "may have to arrange another journey")]),
    # 2025/de20 completely_agree cons1: read evidence correctly
    (["Leaders who read the evidence", "correctly can therefore act"],
     [("subject_np", "Leaders who read the evidence correctly"),
      ("verb_phrase", "can therefore act")]),
    # 2025/de28 default b2s5: works overseas
    (["A child whose parent works", "overseas may receive"],
     [("subject_np", "A child whose parent works overseas"),
      ("verb_phrase", "may receive")]),
    # 2025/de49 view_b conclusion: study together
    (["non-selective schools where students of different abilities "
      "study", "together are"],
     [("subject_np",
       "non-selective schools where students of different abilities "
       "study together"),
      ("verb_phrase", "are")]),
    # 2025/de87 default b1s2: spend the week alone
    (["Employees who spend most of the week", "alone may feel"],
     [("subject_np", "Employees who spend most of the week alone"),
      ("verb_phrase", "may feel")]),
    # 2025/de88 largely_agree cons1: practise skills together
    (["Students who practise those skills",
      "together can therefore learn"],
     [("subject_np", "Students who practise those skills together"),
      ("verb_phrase", "can therefore learn")]),
    # 2025/de88 completely_disagree b1s5: sees a pupil regularly
    (["a teacher who sees a pupil", "regularly may notice"],
     [("subject_np", "a teacher who sees a pupil regularly"),
      ("verb_phrase", "may notice")]),
    # 2026/de4 largely_agree b2s2 x2: communicates poorly
    (["A technically qualified worker who communicates",
      "poorly can create"],
     [("subject_np",
       "A technically qualified worker who communicates poorly"),
      ("verb_phrase", "can create")]),
    # 2026/de6 completely_agree b2_six_p_branch: moves repeatedly
    (["A child who moves", "repeatedly may have to change schools"],
     [("subject_np", "A child who moves repeatedly"),
      ("verb_phrase", "may have to change schools")]),
    # 2026/de41 default b2s2: grown locally
    (["Importing products that cannot be grown",
      "locally can improve"],
     [("subject_np", "Importing products that cannot be grown "
      "locally"),
      ("verb_phrase", "can improve")]),
    # 2026/de57 default b2s1: behave badly
    (["Admiring stars even when they behave", "badly can weaken"],
     [("subject_np", "Admiring stars even when they behave badly"),
      ("verb_phrase", "can weaken")]),
    # 2026/de74 largely_disagree b1_six_p_branch x2: deteriorated
    # gradually
    (["A driver whose eyesight has deteriorated",
      "gradually may compensate"],
     [("subject_np",
       "A driver whose eyesight has deteriorated gradually"),
      ("verb_phrase", "may compensate")]),
    # 2026/de74 largely_disagree b2_six_p_branch x2: tests annually
    (["A licensing centre that tests all drivers",
      "annually must devote"],
     [("subject_np",
       "A licensing centre that tests all drivers annually"),
      ("verb_phrase", "must devote")]),
    # 2026/de98 largely_agree b1_six_p_branch: change unexpectedly
    (["A family whose evening plans change",
      "unexpectedly may buy"],
     [("subject_np",
       "A family whose evening plans change unexpectedly"),
      ("verb_phrase", "may buy")]),
    # 2026/de124 default b1_six_p_result: cross comfortably
    (["Someone who feels unable to cross", "comfortably may avoid"],
     [("subject_np", "Someone who feels unable to cross comfortably"),
      ("verb_phrase", "may avoid")]),
]

# Hand-read candidate pool (unique chunk sequences, detectors
# overlap; see docstring). Fixed = record instances rechunked.
READ_CANDIDATES = 700
PIN_PARTS = 8588  # HT-08 layer1 recount: 4 conclusion gop 2 cau thanh 1 (8592->8588)
PIN_MOVABLE_GROUPS = 2495  # HT-06 fullread recount exact (B rechunk stored movable 2375->2495)


def iter_records(data):
    for prompt in data["prompts"]:
        for stance_id, stance in prompt["stances"].items():
            for t in stance.get("tab3_sentence_structure", []):
                yield prompt, stance_id, stance, t


def assemblies(t):
    a = t["assembly"]
    return a if isinstance(a, list) else [a]


def counts(data):
    parts = chunks = movable = 0
    for _, _, _, t in iter_records(data):
        for part in assemblies(t):
            parts += 1
            chunks += len(part["chunks"])
            movable += len(part.get("movable", []))
    return parts, chunks, movable


def splice(part, start, old_len, new_chunks):
    """Replace chunks[start:start+old_len] with new_chunks,
    renumber ids, remap precedence. Movable must not intersect."""
    chunks = part["chunks"]
    old_ids = [c["id"] for c in chunks]
    splice_ids = set(old_ids[start:start + old_len])
    for group in part.get("movable", []):
        assert not (set(group["ids"]) & splice_ids), \
            f"movable intersects splice: {group}"
    merged = (chunks[:start]
              + [{"id": "", "role": r, "text": x}
                 for r, x in new_chunks]
              + chunks[start + old_len:])
    new_index = {}
    for i in range(len(chunks)):
        if i < start:
            new_index[old_ids[i]] = i
        elif i >= start + old_len:
            new_index[old_ids[i]] = i - old_len + len(new_chunks)
    for i, c in enumerate(merged):
        c["id"] = f"c{i + 1}"
    first = start
    last = start + len(new_chunks) - 1
    edges = []
    for a, b in part.get("precedence", []):
        a_in, b_in = a in splice_ids, b in splice_ids
        if a_in and b_in:
            continue
        na = last if a_in else new_index[a]
        nb = first if b_in else new_index[b]
        edges.append([f"c{na + 1}", f"c{nb + 1}"])
    for i in range(first, last):
        edges.append([f"c{i + 1}", f"c{i + 2}"])
    seen, out = set(), []
    for e in edges:
        if tuple(e) not in seen:
            seen.add(tuple(e))
            out.append(e)
    part["chunks"] = merged
    part["precedence"] = out
    for group in part.get("movable", []):
        group["ids"] = [f"c{new_index[i] + 1}" for i in group["ids"]]
        if "variants" in group:
            group["variants"] = {
                f"c{new_index[k] + 1}": v
                for k, v in group["variants"].items()}


def apply_specs(data, stats):
    for old, new in SPECS:
        assert " ".join(old) == " ".join(x for _, x in new), old
    by_first = collections.defaultdict(list)
    for si, (old, new) in enumerate(SPECS):
        by_first[old[0]].append(si)
    matched = set()
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            changed = True
            while changed:
                changed = False
                texts = [c["text"] for c in part["chunks"]]
                for i, txt in enumerate(texts):
                    for si in by_first.get(txt, []):
                        old, new = SPECS[si]
                        if texts[i:i + len(old)] == old:
                            assert " ".join(old) in t["example_en"]
                            splice(part, i, len(old), new)
                            stats["C22 rechunk"] += 1
                            matched.add(si)
                            changed = True
                            break
                    if changed:
                        break
    by_new_first = collections.defaultdict(list)
    for si, (old, new) in enumerate(SPECS):
        by_new_first[new[0][1]].append(si)
    present = set()
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            texts = [c["text"] for c in part["chunks"]]
            for i, txt in enumerate(texts):
                for si in by_new_first.get(txt, []):
                    new_texts = [x for _, x in SPECS[si][1]]
                    if texts[i:i + len(new_texts)] == new_texts:
                        present.add(si)
    missing = [SPECS[i][0][0][:60] for i in range(len(SPECS))
               if i not in matched and i not in present]
    assert not missing, f"C22 specs unmatched: {missing}"
    stats["C22 specs total"] = len(SPECS)
    stats["C22 specs matched this run"] = len(matched)


AUX = (r"(?:do|does|did|can|could|will|would|should|must|may|"
       r"might|shall|is|are|was|were|has|have|had)")
MOD = r"(?:can|could|will|would|should|must|may|might|shall)"
MANNER_ADV = {
    "together", "alone", "poorly", "repeatedly", "regularly",
    "overseas", "abroad", "badly", "locally", "gradually",
    "annually", "unexpectedly", "comfortably", "correctly",
    "generally",
}


def check(data):
    """Guard: confirmed old signatures absent; narrowed severed
    detectors 0; chunk join byte-exact; count pins."""
    hits = collections.Counter()
    candidates = 0
    for prompt, stance_id, stance, t in iter_records(data):
        for part in assemblies(t):
            texts = [c["text"] for c in part["chunks"]]
            if " ".join(texts) not in t["example_en"] and \
                    " ".join(texts).replace(
                        "Intelligence it is claimed,",
                        "Intelligence, it is claimed,") \
                    not in t["example_en"]:
                # HT-06 B6 parenthetical comma renderer-inserted
                hits["chunk join not byte-exact in EN"] += 1
            for old, new in SPECS:
                for i in range(len(texts) - len(old) + 1):
                    if texts[i:i + len(old)] == old:
                        hits["C22 confirmed severed signature"] += 1
            ch = part["chunks"]
            for i, c in enumerate(ch):
                tx = c["text"].strip()
                # (a) subject chunk ending aux/modal/been
                if c["role"] == "subject_np" and re.search(
                        rf"\b(?:{AUX}|been|being)[,;]?$", tx, re.I):
                    candidates += 1
                    hits["subject_np ends aux/modal"] += 1
                # (a) subject chunk containing argue-that
                if c["role"] == "subject_np" and re.search(
                        r"\b(argue|maintain|believe|claim|contend) "
                        r"that\b", tx, re.I):
                    candidates += 1
                    hits["subject_np contains V-that"] += 1
                # (b) parenthetical/relative chunk absorbing
                # comma+modal/aux main verb
                # REOPEN4: "which is why X, however helpful, are
                # not essential" (de95-2025) is a whole relative
                # chunk; comma+aux inside it is not absorption.
                if not re.match(r"^which is why\b", tx, re.I) \
                        and re.match(
                        r"^(where|which|as one|such as|especially|"
                        r"particularly|rather than)\b", tx, re.I) \
                        and re.search(rf",\s+(?:\w+ly\s+)?{AUX}\s+"
                                      r"\w+", tx, re.I):
                    candidates += 1
                    hits["parenthetical chunk comma+aux"] += 1
                # (b) object chunk ending pronoun+verb+modal+verb
                if c["role"] == "complement" and re.search(
                        rf"\b(they|we|you|he|she|it) \w+ {MOD} "
                        r"\w+$", tx, re.I):
                    candidates += 1
                    hits["complement ends pron+V+modal+V"] += 1
                # (c) manner adverb severed into VP chunk
                if c["role"] == "verb_phrase" and i > 0 \
                        and ch[i - 1]["role"] == "subject_np" \
                        and re.search(
                            r"\b(who|whose|which|that|where|when)\b",
                            ch[i - 1]["text"], re.I):
                    w = re.findall(r"[A-Za-z][A-Za-z'-]*",
                                   tx.lower())
                    if len(w) >= 2 and w[0] in MANNER_ADV \
                            and re.fullmatch(MOD, w[1], re.I):
                        candidates += 1
                        hits["manner adverb severed into VP"] += 1
    parts, chunks, movable = counts(data)
    if parts != PIN_PARTS:
        hits[f"assembly parts pin {parts}!={PIN_PARTS}"] += 1
    if movable != PIN_MOVABLE_GROUPS:
        hits[f"movable groups pin {movable}!="
             f"{PIN_MOVABLE_GROUPS}"] += 1
    return hits, candidates, (parts, chunks, movable)


def report_guard(hits, candidates, pin_counts):
    parts, chunks, movable = pin_counts
    print(f"candidates: {candidates} narrowed-detector hits "
          f"in current data")
    print(f"read: ~{READ_CANDIDATES} unique chunk sequences "
          f"hand-read at base (detectors overlap)")
    print(f"fixed: {len(SPECS)} hand rechunk specs")
    print(f"counts: assembly parts={parts} chunks={chunks} "
          f"movable groups={movable} "
          f"(altOrdersChecked pin lives in check.js; integrator "
          f"recounts after sync)")
    for k in sorted(hits):
        print(f"GUARD HIT {k}: {hits[k]}")
    print(f"post: {sum(hits.values())} guard hits")


def main(argv):
    if argv[1] == "--check":
        data = json.load(open(argv[2], encoding="utf-8"))
        hits, candidates, pin_counts = check(data)
        report_guard(hits, candidates, pin_counts)
        return 1 if hits else 0
    data = json.load(open(argv[1], encoding="utf-8"))
    stats = collections.Counter()
    apply_specs(data, stats)
    hits, candidates, pin_counts = check(data)
    assert not hits, f"post-fix guard hits: {dict(hits)}"
    with open(argv[2], "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    for k in sorted(stats):
        print(f"{k}: {stats[k]}")
    report_guard(hits, candidates, pin_counts)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
