#!/usr/bin/env python3
"""Derive a real Tab-3 structure frame from a sentence + its function.

Replaces the batch-L placeholder frames in which every content word was
blanked as "[NP]" -- including verbs and adverbs ("I [NP] agree",
"can be [NP]") -- with a frame that keeps the sentence's actual
linkers, auxiliaries/modals, main verb and key cue phrase, and labels
the remaining slots by their grammatical/argumentative role in THAT
sentence ("Although [mệnh đề nhượng bộ], I largely disagree with
[cụm V-ing], because [lý do]").

Used by:
- this script's main: regenerates verbatim formula rows (formula ==
  the model sentence, 858 in academic-v2) and derived frames
  (de68/de70 misparse class) from function + sentence pattern, and
  truncated-prefix idea gists as complete phrases, in academic-v2,
  2025.json, 2026.json and handwriting.json; also fixes
  subject+verb cues ("opposing view argue");
- fix/merge.py: a structure containing "[NP]" is treated as invalid
  and re-derived, so re-running the merge cannot reintroduce it.

Deterministic, stdlib-only, idempotent: editorial frames/gists that
are neither verbatim nor truncated prefixes are left untouched.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloze_assembly import (  # noqa: E402
    AUX, LINKER_GROUPS, VERB_FORMS, initial_segment, split_main,
    split_sentences, words_of,
)

FUNCTION_GLOSS = {
    "Diễn đạt lại đề": "giữ nguyên phạm vi và lượng từ của đề",
    "Lập trường của bài": "mức độ lập trường khớp với kết bài",
    "Luận điểm chính": "luận điểm chính của đoạn",
    "Luận điểm chính (nhượng bộ)": "nhượng bộ có giới hạn trước luận điểm chính",
    "Luận điểm chính (phía được nêu tên)": "quan điểm được nêu tên rõ ràng",
    "Lý do trực tiếp": "lý do trực tiếp của luận điểm",
    "Lý do bổ sung": "lý do bổ sung độc lập",
    "Cơ chế": "cơ chế vận hành của luận điểm",
    "Minh họa": "trường hợp minh họa đúng logic của luận điểm",
    "Cụ thể hóa": "chi tiết cụ thể hóa ý chung trước đó",
    "Hệ quả": "hệ quả trực tiếp của cơ chế đã nêu",
    "Bằng chứng": "bằng chứng cho luận điểm",
    "So sánh": "so sánh trên cùng một tiêu chí",
    "Nhượng bộ": "nhượng bộ có giới hạn",
    "Cân trọng lượng": "cân trọng lượng hai phía trên một tiêu chí",
    "Giới hạn/điều kiện": "giới hạn để luận điểm chính xác",
    "Khép lập luận": "chốt lại lập trường, không thêm luận điểm mới",
    "Kết luận": "chốt lại lập trường, không thêm luận điểm mới",
    "Báo trước nguyên nhân–giải pháp": "báo trước hai phần nguyên nhân và giải pháp",
}

STARTER_LABEL = [
    ("even though", "mệnh đề nhượng bộ"), ("even if", "mệnh đề nhượng bộ"),
    ("although", "mệnh đề nhượng bộ"), ("whereas", "mệnh đề đối chiếu"),
    ("while", "mệnh đề nhượng bộ/đối chiếu"),
    ("because", "lý do"), ("since", "lý do"),
    ("unless", "điều kiện"), ("if", "điều kiện"),
    ("when", "mệnh đề thời gian"), ("whenever", "mệnh đề thời gian"),
    ("after", "mốc thời gian"), ("before", "mốc thời gian"),
    ("once", "điều kiện/thời gian"), ("as", "bối cảnh/lý do"),
    ("where", "bối cảnh"), ("despite", "nhượng bộ"),
    ("in spite of", "nhượng bộ"), ("by", "cách thức"),
    ("without", "điều kiện thiếu vắng"), ("with", "điều kiện kèm theo"),
    ("through", "phương tiện/cách thức"),
]

BOUNDARY_LABELS = [
    (r",? (because|since) ", "lý do"),
    (r",? (although|even though|even if) ", "mệnh đề nhượng bộ"),
    (r",? (whereas|while) ", "mệnh đề đối chiếu"),
    (r",? (unless|if) ", "điều kiện"),
    (r",? (when|whenever) ", "mệnh đề thời gian"),
    (r",? (provided that|provided) ", "điều kiện"),
    (r",? (so that) ", "mục đích/hệ quả"),
    (r" (rather than) ", "lựa chọn bị bác bỏ"),
    (r" (instead of) ", "lựa chọn bị thay thế"),
    (r",? (which|who|whom|whose) ", "mệnh đề quan hệ bổ nghĩa"),
    (r", (but) ", "vế đối lập"),
    (r", (so) (?=(?:I|we|they|he|she|it|this|these|those|fewer|more) )", "hệ quả"),
    (r",? (and) (?=(?:I|we|they|he|she|it|this|these|those) )",
     "vế bổ sung"),
]

STOP_TAIL = {"and", "or", "the", "a", "an", "to", "of", "in", "on", "for",
             "with", "that", "than", "as", "by", "from"}


def shorten(text, cues, max_words=5):
    """First words of text, ellipsis if truncated. Start-anchored:
    picking a cue from the middle dropped the subject/auxiliary and
    misparsed the frame ("believe [encourage students...]" for
    "believe universities should also encourage students...")."""
    words = words_of(text)
    head = words[:max_words]
    while head and head[-1].lower() in STOP_TAIL:
        head.pop()
    out = " ".join(head)
    if len(words) > len(head):
        out += "…"
    return out


def subject_label(subject, cues):
    words = words_of(subject)
    low = subject.lower()
    if low.startswith("whether "):
        return f"[mệnh đề Whether làm chủ thể: {' '.join(words[:6])}…]"
    if words and words[0].lower().endswith("ing") and len(words) > 3:
        return f"[cụm V-ing làm chủ thể: {shorten(subject, cues)}]"
    if re.search(r"\b(that|which|who)\b", low) and len(words) > 4:
        head = re.split(r"\b(?:that|which|who)\b", subject)[0].strip()
        return f"[chủ thể: {head} + mệnh đề quan hệ]"
    if len(words) <= 6:
        return f"[chủ thể: {subject.strip(' ,')}]"
    return f"[chủ thể: {' '.join(words[:5])}…]"


def complement_label(rest, cues, title, verb=""):
    rest = rest.strip(" ,")
    if not rest:
        return ""
    low = rest.lower()
    that_verbs = ("agree", "disagree", "believe", "argue", "claim",
                  "suggest", "show", "find", "note", "mean", "accept",
                  "acknowledge", "recognise", "maintain", "assert",
                  "contend", "argued", "suggested", "shows", "means")
    if low.startswith("that ") and any(v in verb.lower()
                                       for v in that_verbs):
        return f"that [mệnh đề nội dung: {shorten(rest[5:], cues)}]"
    if low.startswith("to ") and len(words_of(rest)) > 2:
        nxt = words_of(rest)[1].lower()
        if nxt in VERB_FORMS or nxt in ("be", "have"):
            return (f"to [động từ nguyên mẫu + bổ ngữ: "
                    f"{shorten(rest[3:], cues)}]")
        return f"to [cụm danh từ: {shorten(rest[3:], cues)}]"
    prep = re.match(r"(with|for|in|on|at|from|into|through|during|"
                    r"against|between|among|under|over|of|about) ", low)
    if prep:
        return (f"{prep.group(1)} [cụm danh từ: "
                f"{shorten(rest[len(prep.group(0)):], cues)}]")
    if len(words_of(rest)) <= 3:
        return f"[bổ ngữ: {rest}]"
    label = {"Minh họa": "trường hợp cụ thể",
             "Cụ thể hóa": "chi tiết cụ thể",
             "Hệ quả": "hệ quả"}.get(title, "tân ngữ/bổ ngữ")
    return f"[{label}: {shorten(rest, cues)}]"


def main_clause_frame(text, cues, title):
    """[chủ thể] + động từ thật + [bổ ngữ] for one main-clause segment,
    splitting off trailing subordinate/coordinate boundaries."""
    text = text.strip().rstrip(".!?").strip()
    whether = re.match(
        r"^(Whether .+?) (remains|is|are|was|were) "
        r"(a subject of debate.*)$", text, re.I)
    if whether and len(words_of(whether.group(1))) >= 5:
        subject, verb, rest = whether.groups()
        return (f"[mệnh đề Whether làm chủ thể: "
                f"{shorten(subject, cues, 6)}] + {verb} "
                f"+ [bổ ngữ: {shorten(rest, cues)}]")
    # trailing boundaries (earliest valid cut wins, at most two)
    tail = []
    for _ in range(2):
        cuts = []
        for pattern, label in BOUNDARY_LABELS:
            for m in re.finditer(pattern, text, re.I):
                before, after = text[:m.start()], text[m.start():]
                min_before = 2 if m.group(1).lower() in (
                    "when", "whenever", "because", "since", "if",
                    "unless", "although") else 3
                if len(words_of(before)) < min_before \
                        or len(words_of(after)) < 3:
                    continue
                # "suggest which assumptions..." is an interrogative
                # complement, not a relative clause
                if m.group(1).lower() in ("which", "who") and re.search(
                        r"\b(suggest|know|decide|consider|show|explain|"
                        r"understand|identify|ask|determine)\s*$",
                        before.strip(), re.I):
                    continue
                cuts.append((m.start(), m.group(1), label))
        # ", and <subject> <finite verb>" coordinate clause
        for m in re.finditer(r", (and) ", text, re.I):
            after_words = words_of(text[m.end():])
            if len(words_of(text[:m.start()])) >= 3 and after_words \
                    and any(w.lower() in AUX or w.lower() in VERB_FORMS
                            for w in after_words[1:6]):
                cuts.append((m.start(), "and", "vế bổ sung"))
        if not cuts:
            break
        start, word, label = min(cuts)
        segment = text[start:].strip(" ,")
        tail.append(f"{word.lower()} [{label}: "
                    f"{shorten(segment[len(word):].strip(), cues)}]")
        text = text[:start].rstrip(" ,")
    rel = re.match(r"^(.{3,}?\b(?:who|which|whose)\b.*?) "
                   r"(may|can|could|would|should|must|will) "
                   r"([A-Za-z][A-Za-z'’-]*)(?: (.*))?$", text, re.I)
    if rel and len(words_of(rel.group(1))) <= 14:
        subject, modal, verb, rest = rel.groups()
        frame = (f"{subject_label(subject, cues)} + {modal} {verb}")
        if rest:
            frame += " + " + complement_label(rest, cues, title,
                                              f"{modal} {verb}")
        if tail:
            frame += ", " + ", ".join(tail)
        return frame
    # subject containing a that-clause, main verb after it:
    # "Supporters of the view that history has little to teach us argue that..."
    that_main = re.match(
        r"^(.+?\bthat\b.+?) (argue|argues|believe|believes|claim|"
        r"claims|contend|contends|maintain|maintains) that (.*)$",
        text, re.I)
    if that_main and len(words_of(that_main.group(1))) >= 5:
        subject, verb, rest = that_main.groups()
        frame = (f"[chủ thể: {' '.join(words_of(subject)[:5])}…] + {verb} "
                 f"+ that [mệnh đề nội dung: {shorten(rest, cues)}]")
        if tail:
            frame += ", " + ", ".join(tail)
        return frame
    # passive main verb after a long subject NP with a relative clause
    passive = re.match(r"^(.{20,}?) (have|has|had) been ([A-Za-z]+ed)"
                       r"(?: (.*))?$", text, re.I)
    if passive and len(words_of(passive.group(1))) >= 6:
        subject, aux, participle, rest = passive.groups()
        frame = (f"[chủ thể: {' '.join(words_of(subject)[:5])}…] + "
                 f"{aux} been {participle}")
        if rest:
            frame += " + " + complement_label(rest, cues, title, participle)
        if tail:
            frame += ", " + ", ".join(tail)
        return frame
    whether = re.match(
        r"^(Whether .+?) (remains|is|are|was|were) "
        r"(a subject of debate.*|an? .{0,40})$", text, re.I)
    if whether and len(words_of(whether.group(1))) >= 5:
        subject, verb, rest = whether.groups()
        frame = (f"[mệnh đề Whether làm chủ thể: "
                 f"{shorten(subject, cues, 6)}] + {verb} "
                 f"+ [bổ ngữ: {shorten(rest, cues)}]")
        if tail:
            frame += ", " + ", ".join(tail)
        return frame
    chunks = split_main(text)
    if len(chunks) == 1 and chunks[0][1] == "main_clause":
        words = text.split()
        verb_at = next((i for i, w in enumerate(words)
                        if i > 0 and (w.lower().strip(",") in AUX
                                      or w.lower().strip(",") in VERB_FORMS)),
                       None)
        if verb_at:
            frame = (f"[chủ thể: {' '.join(words[:verb_at])}] + "
                     f"{words[verb_at]}")
            rest = " ".join(words[verb_at + 1:])
            if rest:
                frame += " + " + complement_label(rest, cues, title,
                                                  words[verb_at])
        else:
            frame = f"[mệnh đề chính: {shorten(text, cues, 6)}]"
    else:
        parts = []
        verb_text = next((t for t, r in chunks if r == "verb_phrase"), "")
        for chunk_text, role in chunks:
            if role == "subject_np":
                parts.append(subject_label(chunk_text, cues))
            elif role == "verb_phrase":
                parts.append(chunk_text.strip(" ,"))
            else:
                parts.append(complement_label(chunk_text, cues, title, verb_text))
        frame = " + ".join(p for p in parts if p)
    if tail:
        frame += ", " + ", ".join(tail)
    return frame


def sentence_frame(sentence, cues, title):
    text = sentence.strip().rstrip(".!?").strip()
    seg = initial_segment(text + ".")
    if seg:
        seg_text, role, _kind = seg
        rest = text[len(seg_text):].strip()
        if role == "linker":
            return f"{seg_text} " + main_clause_frame(rest, cues, title)
        starter = seg_text.split(",")[0]
        label = next((lab for st, lab in STARTER_LABEL
                      if starter.lower().startswith(st + " ")
                      or starter.lower() == st), None)
        if label is None:
            label = ("cụm giới từ chỉ phạm vi/bối cảnh"
                     if role == "prepositional_phrase" else "trạng ngữ")
            return (f"[{label}: {shorten(seg_text.rstrip(','), cues)}], "
                    + main_clause_frame(rest, cues, title))
        head_word = next(st for st, _ in STARTER_LABEL
                         if starter.lower().startswith(st + " ")
                         or starter.lower() == st)
        return (f"{head_word.capitalize()} [{label}: "
                f"{shorten(seg_text[len(head_word):].rstrip(','), cues)}], "
                + main_clause_frame(rest, cues, title))
    return main_clause_frame(text, cues, title)


def derive_structure(en, title, cues):
    """Real structure frame for one record; never contains [NP]."""
    parts = []
    for sentence in split_sentences(en):
        # frame both clauses: dropping the clause after ";" / ", so"
        # lost the solution half of de68 intro2/conclusion frames
        pieces = re.split(r";\s+|,\s+(so|but)\s+", sentence)
        rebuilt = [pieces[0]]
        for i in range(1, len(pieces), 2):
            conjunction, rest = pieces[i], pieces[i + 1]
            if len(words_of(rest)) >= 4:
                rebuilt.append(f"{conjunction} {rest}" if conjunction
                               else rest)
            else:
                rebuilt[-1] += (f", {conjunction} {rest}" if conjunction
                                else f"; {rest}")
        parts.extend(rebuilt)
    frames = [sentence_frame(s, cues, title) for s in parts]
    frame = ". ".join(frames) + "."
    gloss = FUNCTION_GLOSS.get((title or "").strip())
    if gloss:
        frame = frame[:-1] + f" — {gloss}."
    assert "[NP]" not in frame
    return frame


def _is_derived(structure):
    return "[NP]" in (structure or "") or any(
        (structure or "").endswith(f" — {gloss}.")
        for gloss in FUNCTION_GLOSS.values())


def _norm_text(text):
    return re.sub(r"\s+", " ", str(text or "").strip().lower()).rstrip(".")


def complete_gist(vi, title):
    """Complete-phrase gist, never a truncated prefix of the
    translation. The full proposition is kept (discourse opener /
    attribution stripped where that does not lose the stance);
    hand-written editorial gists that are not prefixes are preserved
    by patch_record(), only truncated prefixes are regenerated."""
    core = re.sub(r"\s+", " ", str(vi or "")).strip().rstrip(".")
    original = core
    core = re.sub(
        r"^(Ví dụ|Chẳng hạn|Tuy nhiên|Nhìn chung|Xét tổng thể|Do đó|"
        r"Vì vậy|Hơn nữa|Ngược lại|Trên thực tế|Cụ thể|Đặc biệt|"
        r"Trong khi đó|Thật vậy|Tóm lại),\s*", "", core)
    m = re.match(
        r"^Những người ủng hộ quan điểm "
        r"(ngược lại|thứ nhất|thứ hai|đối lập|này) cho rằng\s+(.*)$",
        core)
    if m:
        core = f"Quan điểm {m.group(1)}: {m.group(2)}"
    else:
        m = re.match(r"^(Một số người|Nhiều người) cho rằng\s+(.*)$", core)
        if m:
            core = f"{m.group(1)}: {m.group(2)}"
        else:
            core = re.sub(
                r"^Tôi (cho rằng|tin chắc rằng|tin rằng)\s+", "", core)
    if core and core[0].islower():
        core = core[0].upper() + core[1:]
    if _norm_text(core) == _norm_text(original):
        label = re.split(r"\s*\(", str(title or "Ý chính"))[0].strip()
        core = f"{label}: {core}"
    return core


def fix_cue(cue, en):
    """Cues must not cut across subject+verb ("opposing view argue",
    "free education argue"): keep the noun phrase or the verb
    pattern, both attested in the sentence."""
    low = str(cue).strip().lower()
    if low in ("view argue", "opposing view argue"):
        m = re.search(
            r"\b(opposing|first|second|this|negative|positive|"
            r"social-purpose|personal-ambition) view\b", en, re.I)
        if m:
            return en[m.start():m.end()]
        return "argue that" if "argue that" in en.lower() else cue
    if re.search(r"\bargue$", low) and low not in (
            "supporters argue", "critics argue",
            "supporters further argue") and "argue that" in en.lower():
        return "argue that"
    return cue


def patch_record(rec):
    """Regenerate verbatim/derived frames, truncated-prefix gists
    and subject+verb cues in one record. Returns change counts."""
    from collections import Counter
    counts = Counter()
    en, vi = rec.get("en", ""), rec.get("vi", "")
    words = rec.get("words") or []
    fixed_words = []
    for cue in words:
        fixed = fix_cue(cue, en)
        if fixed != cue:
            counts["cues_fixed"] += 1
            if rec.get("structure"):
                rec["structure"] = rec["structure"].replace(
                    f"cụm then chốt: {cue}", f"cụm then chốt: {fixed}")
        if fixed.lower() not in [w.lower() for w in fixed_words]:
            fixed_words.append(fixed)
    rec["words"] = fixed_words
    idea = str(rec.get("idea") or "").strip()
    idea_tokens = re.findall(r"[\w']+", idea.lower())
    vi_tokens = re.findall(r"[\w']+", vi.lower())
    token_prefix = bool(idea_tokens and len(idea_tokens) < len(vi_tokens)
                        and vi_tokens[:len(idea_tokens)] == idea_tokens)
    if not idea or _norm_text(idea) == _norm_text(vi) or token_prefix or (
            _norm_text(vi).startswith(_norm_text(idea))
            and _norm_text(idea) != _norm_text(vi)):
        new_idea = complete_gist(vi, rec.get("title"))
        if new_idea != idea:
            rec["idea"] = new_idea
            counts["ideas_regenerated"] += 1
    structure = str(rec.get("structure") or "").strip()
    if structure == en.strip() or _is_derived(structure) or not structure:
        new_structure = derive_structure(en, rec.get("title"),
                                         rec.get("words"))
        if new_structure != structure:
            rec["structure"] = new_structure
            counts["frames_regenerated"] += 1
    return counts


def patch_academic(data):
    from collections import Counter
    total = Counter()
    for prompt in data["prompts"]:
        for stance in prompt["stances"].values():
            slots = {s["slot"]: s for s in stance["slots"]}
            for slot in stance["slots"]:
                total.update(patch_record(slot))
            for entry in stance.get("tab3_sentence_structure", []):
                slot = slots[entry["slot"]]
                entry["formula"] = slot["structure"]
                entry["example_en"] = slot["en"]
    return total


def patch_source(data):
    from collections import Counter
    total = Counter()
    for topic in data.values():
        for stance in topic["stances"].values():
            records = []
            for section in ("intro", "conclusion"):
                records += stance.get(section, {}).values()
            for section in ("body1", "body2"):
                for rows in stance.get(section, {}).values():
                    records += rows.values()
            for rec in records:
                total.update(patch_record(rec))
    return total


def main():
    academic_path = ROOT / "academic-v2.json"
    academic = json.loads(academic_path.read_text(encoding="utf-8"))
    counts = {"academic": dict(patch_academic(academic))}
    academic_path.write_text(
        json.dumps(academic, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    for name in ("2025.json", "2026.json"):
        path = ROOT / name
        source = json.loads(path.read_text(encoding="utf-8"))
        counts[name] = dict(patch_source(source))
        path.write_text(
            json.dumps(source, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    hand_path = ROOT / "handwriting.json"
    hand = json.loads(hand_path.read_text(encoding="utf-8"))
    from collections import Counter
    hand_counts = Counter()
    for rows in hand.values():
        for rec in rows.values():
            hand_counts.update(patch_record(rec))
    counts["handwriting.json"] = dict(hand_counts)
    hand_path.write_text(
        json.dumps(hand, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
