#!/usr/bin/env python3
"""Round-42 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round42_hand2025 -> round42_hand2026 ->
round42_handoverlay -> round42_sync -> (node check.js ->
node qa/ui-qa.mjs).  Base 01bf6a0 (round 41 pushed), Owner
confirmed verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi".  This round also lands as the class-closure base:
the Owner method change freezes the 39 error classes
(C01-C39, inventory kept with the integrator), then closes
each class by corpus-wide candidate scan, hand-edit of every
candidate, a guard per class, and one final independent
sample.  Round 42 itself fixes the named round-36 reader
findings plus each slice's own corpus scans; it is partial
coverage of the classes, closure of none, and is NOT a
complete/merge-ready claim.  Rules scan candidates only;
final content is hand-written per record in the three hand
scripts plus the literal mirrors in phase B2 below.  This
sync is MECHANICAL ONLY apart from those mirrors.

Fixer inputs integrated here: hand2025 (139 field changes /
34 paths: de12 main-purpose proposition, de49 view_a verdict,
de65 categorical most-important, de82 broad-not-universal
reach, de97 unconditional support, de18 categorical
no-longer-necessary, de47 categorical outweigh, de65 cue
completed, route labels de49/de65/de82), hand2026 (46 field
changes / 13 paths: de22 large-cities scope restored, de132
view_b stop-growth verdict distinct from integrated, de40/
de29 garbled cues completed on alt routes), handoverlay
(Tab1 8 quantifier/scope restorations, Tab2 6 substantive
minors incl. topic/pitfall, cloze accepted variants on
1,667 records across 13 hand-verified class frames + named
single-verb spans, assembly rechunk specs 76 / 94 parts
join byte-exact), JS (slot-label post-pass 174 changed of
68,921, movable medial for-example/for-instance/admittedly
+701 accepted alt orders, contract pins initial forms
4,274 / medial 1,792 / substitutionTest 108 /
guidedStanceTotal 2, guided-negative sibling lookup fixed;
contract thresholds recounted on the synced data).

Phases:
M. No formula merges this round: handoverlay rechunks are
   assembly-only, formula unchanged, source structure already
   equals overlay formula byte-exact (phase D).
A. Verified divergence recount: profiles/branches, slot-
   source mismatches by field before sync (24 slots, all
   EN-changed primaries; alt-route cue fixes de40/de29/de65
   are source-only and have no overlay slot), cue total.
B. Shared sync (round23_sync): prompt title/question and
   slot en/vi/idea/words/structure/title/mark from source,
   tab3 example_en/formula/function := en/structure/title,
   cloze span re-anchored or nulled honestly, tab4 chains
   rebuilt from slot VI, stance position verbatim quotes
   updated, Tab2 usage_kind attestation recomputed.
   Overlay-owned Tab1/Tab2/topic/pitfall hand edits, cloze
   variant additions and hand assembly rechunks on
   EN-unchanged records are preserved (phase D; plus each
   hand script re-run on the synced tree is zero-hash, so a
   stripped variant or rechunk would reappear as a change).
B2. Overlay-owned 2026 de51 prompt title restored.  Hand
   stance label/position literals mirror the round-42 source
   propositions (2025 de12/de49/de65/de82/de97/de18/de47;
   2026 de132 stop-growth).  Hand Tab1 analysis/pitfall
   literals remove old-proposition restatements (de12
   often-unneeded, de65 can/many-adults, de47 often-outweigh
   conditional, de132 destructive-only/selective growth).
C. Assembly exact for EN-changed overlay slots re-chunked
   with the round-24 constrained chunker, movable texts
   preserved where they survive, join byte-exact; cloze
   spans inside a word re-anchored or nulled honestly;
   corpus join scan + counts block refresh.
D. Post-sync verification, all asserted zero: prompt
   question diffs (title diffs == 1: overlay-owned de51),
   slot-source mismatches, tab3 sync mismatches, tab4
   chains, cloze spans not exact, cloze answer
   multi-occurrence, attestation mismatches, assembly join
   mismatches, handoverlay tab1/tab2/topic/pitfall hand
   edits and named cloze variants not preserved, assembly
   specs not preserved (specs on EN-changed records are
   sync-owned, counted separately).

Idempotent per script: every write is set-to-value; a second
run reports zero divergence in A, zero net change in B/B2
and zero re-chunks in C, and each hand script alone re-run
on the synced tree is likewise zero-hash-change.
"""
import collections
import json
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent
sys.path.insert(0, str(FIX))

import round24_overlay as _r24  # regen_part/movable machinery; no writes
import round23_overlay as _r23  # split_sentences


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


MIRROR_FIELDS_PIN = 0  # no formula merges round 42

# ---------------------------------------------------------- phase M
# No hand-written source mirrors round 42 (see header phase
# M): handoverlay rechunks are assembly-only, formula
# unchanged, source structure already byte-equal.
SRC_EDITS = []

def _records(data, pid):
    out = []

    def walk(o, p):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}")
    walk(data[pid], pid)
    return out


EN_ALIASES = {}

m_counts = collections.Counter()
_src = {2025: load("2025.json"), 2026: load("2026.json")}
_dirty = set()
for _year, _de, _en, _fields in SRC_EDITS:
    _matched = 0
    for _path, _r in _records(_src[_year], _de):
        if _r["en"] == _en or _r["en"] in EN_ALIASES.get(_en, []):
            _matched += 1
            for _f, _v in _fields.items():
                if _r.get(_f) != _v:
                    _r[_f] = _v
                    m_counts["mirror_source_fields_changed"] += 1
                    _dirty.add(_year)
    if not _matched and "en" in _fields:
        # Synced-tree rerun: the hand EN rewrite is already in
        # place; count it matched, change nothing.
        _matched = sum(1 for _path, _r in _records(_src[_year], _de)
                       if _r["en"] == _fields["en"])
    assert _matched >= 1, (_year, _de, _en)
    m_counts["mirror_source_records_matched"] += _matched
for _year in sorted(_dirty):
    save(f"{_year}.json", _src[_year], indent=2)
# From-base run changes exactly MIRROR_FIELDS_PIN fields and
# a synced-tree rerun changes 0; a resumable intermediate
# (some mirrors already applied) changes fewer.
assert m_counts["mirror_source_fields_changed"] \
    <= MIRROR_FIELDS_PIN, dict(m_counts)
print("round42_sync phase M:",
      json.dumps(dict(sorted(m_counts.items())),
                 ensure_ascii=False))

# Frozen recount pins (first sync run from the 024cf88 base +
# hand scripts + phase-M mirrors; rerun on the synced tree
# is the 0 entry).
SLOT_PIN = 24
SLOT_MISMATCH_OK = (0, 1, SLOT_PIN)  # 1 = structure-mask fold intermediate
FIELD_MISMATCH_OK = {"en": 24, "idea": 24, "structure": 23,
                     "vi": 24, "words": 23}
CUES_OK = (12085, 13855, 25940)  # +12 cues round42
ATTESTATION_OK = (2534, 706)  # net -1 in_sentence on EN rewrites
EXACT_MATCHED_OK = 1
ASSEMBLY_RECORDS_OK = 8294

# ---------------------------------------------------------- phase A
counts = collections.Counter()
source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}


def source_record(year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return source["handwriting.json"][side][slot["slot"]]
    sv = source[f"{year}.json"][de]["stances"][stance_id]
    if slot["section"] in ("intro", "conclusion"):
        return sv[slot["section"]][slot["slot"]]
    return sv[slot["section"]][slot["route"]][slot["slot"]]


for year in (2025, 2026):
    bank = source[f"{year}.json"]
    profiles = branches = 0
    for topic in bank.values():
        for stance in topic["stances"].values():
            profiles += 1
            for section in ("body1", "body2"):
                branches += len(stance[section])
    counts[f"profiles_{year}"] = profiles
    counts[f"branches_{year}"] = branches
    counts[f"prompt_title_diffs_before_sync_{year}"] = sum(
        1 for de, topic in bank.items()
        if prompts[(year, de)]["title"] != topic["title"])
assert counts["profiles_2025"] == 289, dict(counts)
assert counts["branches_2025"] == 1442, dict(counts)
assert counts["profiles_2026"] == 339, dict(counts)
assert counts["branches_2026"] == 1380, dict(counts)
# 2026 de51 is the overlay-owned title (1, or 0 only in the
# resumable intermediate where a previous sync run stopped
# after the shared sync reverted it; B2 restores it).
assert counts["prompt_title_diffs_before_sync_2025"] == 0, \
    dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] in (0, 1), \
    dict(counts)

slot_mismatch_before = 0
field_mismatch_before = collections.Counter()
en_changed_records = []
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for slot in stance["slots"]:
            rec = source_record(p["year"], p["id"], stance_id, slot)
            diffs = [f for f in
                     ("en", "vi", "idea", "structure", "title", "mark")
                     if slot.get(f) != rec.get(f)]
            if slot.get("words") != list(rec["words"]):
                diffs.append("words")
            if diffs:
                slot_mismatch_before += 1
                field_mismatch_before.update(diffs)
                if "en" in diffs:
                    en_changed_records.append(
                        (p["year"], p["id"], stance_id, slot["slot"]))
counts["slot_source_mismatch_before_sync"] = slot_mismatch_before
for field, n in sorted(field_mismatch_before.items()):
    counts[f"slot_{field}_mismatch_before_sync"] = n
counts["en_changed_records"] = len(en_changed_records)
assert slot_mismatch_before in SLOT_MISMATCH_OK, dict(counts)
if slot_mismatch_before == SLOT_PIN:
    assert field_mismatch_before == FIELD_MISMATCH_OK, \
        dict(field_mismatch_before)

# Cue total over canonical records (source routes + handwriting),
# matching check.js cueStats (handwriting counted under 2026).
cue_total = 0
for year in (2025, 2026):
    year_cues = 0
    for topic in source[f"{year}.json"].values():
        for sv in topic["stances"].values():
            for sec in ("intro", "conclusion"):
                for rec in sv[sec].values():
                    year_cues += len(rec["words"])
            for sec in ("body1", "body2"):
                for slots in sv[sec].values():
                    for rec in slots.values():
                        year_cues += len(rec["words"])
    if year == 2026:
        for side in source["handwriting.json"].values():
            for rec in side.values():
                year_cues += len(rec["words"])
    counts[f"cues_{year}"] = year_cues
    cue_total += year_cues
counts["cues_total"] = cue_total
assert (counts["cues_2025"], counts["cues_2026"],
        cue_total) == CUES_OK, dict(counts)

counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_stances_total"] = sum(
    len(p["stances"]) for p in acad["prompts"])
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)
print("round42_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))
print(f"  en-changed records: {en_changed_records}")

# ---------------------------------------------------------- phase B
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# --------------------------------------------------------- phase B2
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
b2 = collections.Counter()
# Overlay-owned title the shared sync reverts to source.
if prompts[(2026, "de51")]["title"] != \
        "Full-Time Education Until 18":
    prompts[(2026, "de51")]["title"] = \
        "Full-Time Education Until 18"
    b2["overlay_title_restored_de51"] += 1
# Overlay hand edits must survive the sync untouched (spot
# pins: Tab1 de154 everyone / de97 stay-at-school / de68
# da-so; cloze argue+claim and rather-than+instead-of class
# variants present corpus-wide).
assert "everyone has a car" in prompts[(2026, "de154")][
    "tab1_paraphrase"]["paraphrases"][1]["en"]
assert "stay at school" in prompts[(2025, "de97")][
    "tab1_paraphrase"]["paraphrases"][0]["en"]
assert "đa số" in prompts[(2025, "de68")][
    "tab1_paraphrase"]["paraphrases"][0]["vi"]
_claim = _instead = 0
for _p in acad["prompts"]:
    for _st in _p["stances"].values():
        for _t in _st["tab3_sentence_structure"]:
            _c = _t.get("cloze")
            if not _c:
                continue
            if _c["span"]["text"] == "argue" and \
                    "claim" in _c["answers"]:
                _claim += 1
            if _c["span"]["text"] == "rather than" and \
                    "instead of" in _c["answers"]:
                _instead += 1
b2["cloze_argue_claim_records"] = _claim
b2["cloze_rather_instead_records"] = _instead
assert (_claim, _instead) == (350, 154), (_claim, _instead)
b2["overlay_hand_pins_ok"] = 3

# Hand literals (integrator, set-to-value): stance label/
# position mirrored by hand to the round-41 source scope.
STANCE_LITERALS = [
 (2025, "de12", "largely_agree", {
  "position": "Dù thừa nhận quảng cáo cũng cung cấp thông "
   "tin cho người tiêu dùng, hỗ trợ cạnh tranh và góp phần "
   "tài trợ truyền thông miễn phí, tôi phần lớn đồng ý rằng "
   "mục đích chính của nó là tăng doanh số của những sản "
   "phẩm người ta không thực sự cần."}),
 (2025, "de49", "view_a_stronger", {
  "label": "Quan điểm A mạnh hơn: tuyển chọn theo năng lực "
           "vượt lợi ích của lớp nhiều trình độ",
  "position": "Dù học chung nhiều trình độ hỗ trợ bình đẳng "
   "và chuẩn bị cho học sinh môi trường xã hội đa dạng, tôi "
   "tin lập luận ủng hộ tuyển chọn đầu vào theo năng lực "
   "học tập mạnh hơn xét tổng thể, vì khớp mức thử thách "
   "với nhu cầu của người học quan trọng hơn cho tiến bộ "
   "của các em so với lợi ích xã hội của lớp nhiều trình "
   "độ."}),
 (2025, "de65", "largely_agree", {
  "label": "Phần lớn đồng ý: công việc quan trọng nhất, "
           "thiếu sự nghiệp thỏa mãn không làm đời vô nghĩa",
  "position": "Dù thừa nhận sức khỏe, các mối quan hệ và "
   "giá trị cá nhân cũng tạo ý nghĩa, tôi phần lớn đồng ý "
   "rằng công việc là yếu tố quan trọng nhất trong cuộc "
   "sống của một người vì nó kết hợp thu nhập, mục tiêu và "
   "đóng góp xã hội theo cách không yếu tố nào khác làm "
   "được; tuy nhiên, không có sự nghiệp thỏa mãn không "
   "khiến cuộc sống vô nghĩa."}),
 (2025, "de82", "view_a_stronger", {
  "position": "Dù gia đình làm mẫu thói quen rác thải hằng "
   "ngày, tôi tin trẻ em nên được dạy tái chế và tránh "
   "lãng phí ở trường, vì bài học có tổ chức có thể đến "
   "với nhiều học sinh từ nhiều hoàn cảnh khác nhau, dù "
   "phạm vi đó tùy thuộc vào việc triển khai và khả năng "
   "tiếp cận trường học, không phải mọi trẻ em trên cơ sở "
   "bình đẳng."}),
 (2025, "de97", "largely_agree", {
  "position": "Dù thừa nhận một số thanh thiếu niên cần "
   "chương trình nghề thực tiễn hơn, tôi phần lớn đồng ý "
   "rằng mọi người nên ở lại trường tới 18 tuổi; chương "
   "trình linh hoạt là lợi ích giúp những năm đó hiệu quả, "
   "không phải điều kiện để ủng hộ chúng."}),
 (2025, "de18", "largely_agree", {
  "position": "Dù thừa nhận một số trẻ vẫn cần hướng dẫn "
   "trực tiếp ở trường, tôi phần lớn đồng ý rằng trường "
   "học không còn cần thiết, vì bài học trực tuyến có tổ "
   "chức, bài tập được đánh giá và phản hồi của giáo viên "
   "nay có thể cung cấp chính việc học, không chỉ thông "
   "tin."}),
 (2025, "de47", "view_b_stronger", {
  "label": "Quan điểm B mạnh hơn: chi phí và gánh nặng dài "
           "hạn vượt lợi ích đăng cai",
  "position": "Chi phí khổng lồ và gánh nặng dài hạn vượt "
   "lợi ích kinh tế và văn hóa của việc đăng cai sự kiện "
   "thể thao quốc tế xét tổng thể."}),
 (2026, "de132", "view_b_stronger", {
  "label": "Quan điểm B mạnh hơn: dừng tăng trưởng kinh tế, "
           "không chỉ tăng trưởng phá hoại",
  "position": "Dù tăng trưởng kinh tế có thể tạo việc làm "
   "và nguồn thu, tôi cho rằng nó nên bị dừng lại, vì mở "
   "rộng sản xuất phá hoại môi trường và làm suy yếu sức "
   "khỏe, nông nghiệp và sinh kế mà chính sách xóa đói "
   "giảm nghèo cần bảo vệ; đói nghèo nên được xử lý trực "
   "tiếp thay vào đó, không phải bằng tăng trưởng sạch "
   "hơn."}),
]
for year, pid, stance_id, fields in STANCE_LITERALS:
    stance = prompts[(year, pid)]["stances"][stance_id]
    for field, value in fields.items():
        if stance.get(field) != value:
            stance[field] = value
            b2["stance_literal_fields"] += 1
TAB1_LITERALS = []
# Hand Tab1 analysis/pitfall literals (integrator): lines that
# restated the old conditional/narrowed propositions, rewritten
# per record.  (year, pid, kind, index_1based, value)
TAB1_LINE_LITERALS = [
 (2025, "de12", "analysis", 2,
  "Largely agree thừa nhận thông tin/cạnh tranh nhưng đặt "
  "tăng doanh số sản phẩm người ta không thực sự cần là mục "
  "đích chính; often làm mờ mệnh đề thành thường xuyên, "
  "không phải main purpose."),
 (2025, "de65", "analysis", 3,
  "Largely agree khẳng định dứt khoát work là yếu tố quan "
  "trọng nhất (xếp trên sức khỏe, quan hệ, giá trị) nhưng "
  "bác meaningless; can be/many adults là thu hẹp mệnh đề."),
 (2025, "de47", "pitfalls", 3,
  "Liệt kê lợi ích đăng cai rời rạc mà không cân với chi "
  "phí: quan điểm A/B phải phán quyết outweigh dứt khoát, "
  "điều kiện kiểm soát chi phí chỉ thuộc ý kiến tích hợp."),
 (2026, "de132", "analysis", 3,
  "Ý kiến tích hợp mới là tăng trưởng chọn lọc/sạch; quan "
  "điểm B mạnh hơn phải dừng tăng trưởng kinh tế nói "
  "chung, không chỉ dừng tăng trưởng phá hoại môi trường."),
]
for year, pid, kind, idx, value in TAB1_LINE_LITERALS:
    lines = prompts[(year, pid)]["tab1_paraphrase"][kind]
    assert idx - 1 < len(lines), (year, pid, kind, idx)
    if lines[idx - 1] != value:
        lines[idx - 1] = value
        b2["tab1_line_literal_fields"] += 1
for year, pid, idx, fields in TAB1_LITERALS:
    para = prompts[(year, pid)]["tab1_paraphrase"][
        "paraphrases"][idx - 1]
    for field, value in fields.items():
        if para.get(field) != value:
            para[field] = value
            b2["tab1_literal_fields"] += 1

# No cloze hint/expansion literals this round unless the
# post-sync validate shows a hint quoting its blanked answer;
# any such literal must also be folded into the owning hand
# script spec in the same commit.
CLOZE_EXPANSIONS = {
 # de49 intro2 EN rewrite removed the argue span (honest
 # null by phase B); hand re-anchor on believe/think.
 (2025, "de49", "view_a_stronger", "intro2"):
  ("believe",
   "Động từ nêu quan điểm của người viết, đi với mệnh đề "
   "phía sau chỗ trống."),
}
CLOZE_HINT_EDITS = {}
TAB2_LITERALS = []
for (year, pid, stance_id, slot), (term, hint) in \
        CLOZE_EXPANSIONS.items():
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    hits = [m.start() for m in re.finditer(
        r"(?<![A-Za-z'’-])" + re.escape(term)
        + r"(?![A-Za-z'’-])", rec["example_en"], re.I)]
    assert len(hits) == 1, (year, pid, slot, term, hits)
    new_cloze = {
        "span": {"start": hits[0], "end": hits[0] + len(term),
                 "text": rec["example_en"][hits[0]:
                                           hits[0] + len(term)]},
        "target": "verb_pattern",
        "answers": [term, "think"] if term == "believe"
        else [term],
        "hintVi": hint}
    if rec.get("cloze") != new_cloze:
        rec["cloze"] = new_cloze
        b2["cloze_expanded_to_term"] += 1
for (year, pid, stance_id, slot), hint in \
        CLOZE_HINT_EDITS.items():
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    assert rec.get("cloze"), (year, pid, slot)
    if rec["cloze"]["hintVi"] != hint:
        rec["cloze"]["hintVi"] = hint
        b2["cloze_hint_rewritten"] += 1
# Cloze answer literals: none round 42 unless the
# post-sync check shows a variant ungrammatical on a
# rewritten EN; any such literal must also be folded into
# the owning hand script spec in the same commit.
CLOZE_ANSWER_EDITS = {}
for (year, pid, stance_id, slot), answers in \
        CLOZE_ANSWER_EDITS.items():
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    assert rec.get("cloze"), (year, pid, slot)
    if rec["cloze"]["answers"] != answers:
        rec["cloze"]["answers"] = answers
        b2["cloze_answers_rewritten"] += 1
for year, pid, term, fields in TAB2_LITERALS:
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] == term]
    assert len(vs) == 1, (year, pid, term)
    for field, value in fields.items():
        if vs[0].get(field) != value:
            vs[0][field] = value
            b2["tab2_literal_fields"] += 1
save("academic-v2.json", acad, indent=1)
print("round42_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Round 41: none yet; filled only if check
# goes red on a severed generic re-chunk (hand-written).
EXACT_RECHUNK = {
 "More importantly, structured online courses with assessed "
 "work and teacher feedback let children study just as "
 "effectively at home, which is why schools are no longer "
 "necessary as the place where learning must happen.": [[
  ("More importantly,", "linker"),
  ("structured online courses with assessed work and "
   "teacher feedback", "subject_np"),
  ("let children study just as effectively at home,",
   "verb_phrase"),
  ("which is why schools are no longer necessary as the "
   "place where learning must happen.", "relative_clause"),
 ]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of
    the old part are preserved when the movable chunk survives
    at an end (round29-33_sync rebuild_part logic)."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    old_by_id = {c["id"]: c for c in old_part.get("chunks", [])}
    movable, movable_ids = [], set()
    for group in old_part.get("movable", []):
        old_texts = [old_by_id[i]["text"]
                     for i in group.get("ids", [])
                     if i in old_by_id]
        if len(old_texts) != 1:
            continue
        if old_texts[0] not in [t for t, _ in chunks]:
            continue
        idx = [t for t, _ in chunks].index(old_texts[0])
        if idx not in (0, len(chunks) - 1):
            continue
        new_id = ids[idx]
        movable_ids.add(new_id)
        variants = {new_id: var
                    for var in group.get("variants", {}).values()}
        movable.append({"ids": [new_id], "variants": variants})
    fixed = [x for x in ids if x not in movable_ids]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    by_text = collections.defaultdict(list)
    for i, (text, _role) in enumerate(chunks):
        by_text[text.lower().rstrip(".,")].append(ids[i])
    equivalent = [g for g in by_text.values() if len(g) > 1]
    return {
        "chunks": [{"id": ids[i], "role": role, "text": text}
                   for i, (text, role) in enumerate(chunks)],
        "precedence": precedence,
        "movable": movable,
        "equivalent": equivalent,
    }


acad = load("academic-v2.json")
d_counts = collections.Counter()
rechunked = []
exact_matched = set()
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for t in stance["tab3_sentence_structure"]:
            # Cloze span exact at its offsets but inside a word:
            # re-anchor at a word boundary or null honestly
            # (round30_sync phase C logic).
            if t.get("cloze"):
                span = t["cloze"].get("span") or {}
                text = span.get("text", "")
                en0 = t["example_en"]
                if text and en0[span.get("start", 0):
                                span.get("end", 0)] == text:
                    before = en0[span["start"] - 1] \
                        if span.get("start", 0) > 0 else ""
                    after = en0[span["end"]] \
                        if span.get("end", 0) < len(en0) else ""
                    if (before.isalpha() and text[:1].isalpha()) \
                            or (after.isalpha()
                                and text[-1:].isalpha()):
                        m = re.search(
                            r"(?<![A-Za-z’'])" + re.escape(text)
                            + r"(?![A-Za-z’'])", en0)
                        if m:
                            span["start"], span["end"] = \
                                m.start(), m.end()
                            d_counts["cloze_span_boundary_"
                                     "reanchored"] += 1
                        else:
                            t["cloze"] = None
                            t["clozeReasonVi"] = (
                                "Câu đã được biên tập lại nên "
                                "không còn yếu tố cấu trúc an "
                                "toàn để che mà không cắt "
                                "giữa cụm cố định.")
                            d_counts["cloze_nulled_span_in_word"] \
                                += 1
            en = t["example_en"]
            sents = _r23.split_sentences(en)
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            d_counts["assembly_records_scanned"] += 1
            d_counts["assembly_parts_scanned"] += len(parts)
            if en in EXACT_RECHUNK:
                exact_matched.add(en)
                spec = EXACT_RECHUNK[en]
                if len(parts) > len(spec) == 1:
                    # EN rewrite merged sentences: one spec part;
                    # movable groups from every old part are
                    # carried over (ids namespaced per part) so
                    # rebuild_part can preserve surviving ones.
                    merged = {"chunks": [], "movable": []}
                    for pi, part in enumerate(parts):
                        for c in part["chunks"]:
                            merged["chunks"].append(
                                {**c, "id": f"p{pi}{c['id']}"})
                        for g in part.get("movable", []):
                            merged["movable"].append({
                                "ids": [f"p{pi}{i}"
                                        for i in g["ids"]],
                                "variants": {
                                    f"p{pi}{k}": v for k, v in
                                    g.get("variants", {}).items()}})
                    old_parts = [merged]
                else:
                    old_parts = list(parts) + [{}] * (
                        len(spec) - len(parts))
                assert len(old_parts) == len(spec), \
                    (p["year"], p["id"], stance_id, t["slot"])
                new_parts = [rebuild_part(old, chunks)
                             for old, chunks
                             in zip(old_parts, spec)]
                assert " ".join(c["text"] for part in new_parts
                                for c in part["chunks"]) == en
                assert all(3 <= len(part["chunks"]) <= 6
                           for part in new_parts)
                d_counts["exact_rechunk_records_matched"] += 1
                if new_parts != parts:
                    d_counts["exact_rechunk_records_changed"] += 1
                    t["assembly"] = new_parts if isinstance(
                        a, list) else new_parts[0]
                    rechunked.append(
                        (p["year"], p["id"], stance_id, t["slot"]))
                continue
            join_ok = len(parts) == len(sents) and all(
                " ".join(c["text"] for c in part["chunks"]) == sent
                for part, sent in zip(parts, sents))
            if join_ok:
                continue
            d_counts["assembly_en_changed_records"] += 1
            mov = [x for part in parts
                   if not _r24.embedded_movable(part)
                   for x in _r24.movable_texts_of(part)]
            new_parts = []
            for sent in sents:
                part = _r24.regen_part(sent, mov)
                assert part is not None, (
                    p["year"], p["id"], stance_id, t["slot"], sent)
                assert " ".join(c["text"] for c in part["chunks"]) \
                    == sent, (p["year"], p["id"], stance_id,
                              t["slot"], sent)
                assert 3 <= len(part["chunks"]) <= 6
                d_counts["assembly_parts_rechunked"] += 1
                if _r24.score(part, sent) > 0:
                    d_counts["assembly_rechunked_residual_parts"] \
                        += 1
                new_parts.append(part)
            for part in new_parts:
                d_counts["movable_embedded_stripped"] += \
                    _r24.strip_embedded_movable(part)
                d_counts["assembly_movable_groups_rechunked"] += \
                    len(part.get("movable") or [])
            t["assembly"] = new_parts if len(new_parts) > 1 \
                else new_parts[0]
            d_counts["assembly_records_rechunked"] += 1
            rechunked.append(
                (p["year"], p["id"], stance_id, t["slot"]))

assembly_records = assembly_parts = 0
cloze_total = cloze_null = movable_groups = 0
multi_records = multi_parts = 0
for p in acad["prompts"]:
    for stance in p["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            if t.get("cloze"):
                cloze_total += 1
            else:
                cloze_null += 1
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            if parts:
                assembly_records += 1
                assembly_parts += len(parts)
            if len(parts) > 1:
                multi_records += 1
                multi_parts += len(parts)
            movable_groups += sum(
                len(part.get("movable") or []) for part in parts)
            joined = " ".join(c["text"] for part in parts
                              for c in part["chunks"])
            if joined != t["example_en"]:
                d_counts["assembly_join_mismatch"] += 1
            for part in parts:
                for c in part["chunks"][:-1]:
                    toks = re.findall(r"[A-Za-z][A-Za-z'-]*",
                                      c["text"])
                    if toks and toks[-1].lower() in (
                            "who", "which", "whose", "whom",
                            "where", "such", "a", "an", "the",
                            "and", "or"):
                        d_counts["assembly_bad_end_after_sync"] += 1
assert d_counts["assembly_join_mismatch"] == 0, dict(d_counts)
assert exact_matched == set(EXACT_RECHUNK), \
    set(EXACT_RECHUNK) - exact_matched
assert d_counts["exact_rechunk_records_matched"] \
    == EXACT_MATCHED_OK, dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
d_counts["multi_records_total"] = multi_records
d_counts["multi_parts_total"] = multi_parts
d_counts["cloze_total"] = cloze_total
d_counts["cloze_null"] = cloze_null
d_counts["movable_groups_total"] = movable_groups
assert assembly_records == ASSEMBLY_RECORDS_OK, \
    dict(d_counts)
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts),
                   ("cloze", cloze_total)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("exact_rechunk_records_changed") \
        or d_counts.get("cloze_span_boundary_reanchored") \
        or d_counts.get("cloze_nulled_span_in_word") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated") \
        or d_counts.get("counts_cloze_updated"):
    save("academic-v2.json", acad, indent=1)
print("round42_sync phase C:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
print(f"  rechunked records: {len(rechunked)} {rechunked}")

# ---------------------------------------------------------- phase D
source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
e = collections.Counter()


def word_boundary_contains(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) \
        is not None


for year in (2025, 2026):
    for de, topic in source[f"{year}.json"].items():
        if prompts[(year, de)]["title"] != topic["title"]:
            e["prompt_title_diffs"] += 1
        if prompts[(year, de)]["question"] != topic["question"]:
            e["prompt_question_diffs"] += 1
# Only the overlay-owned de51 title may differ from source.
assert e.pop("prompt_title_diffs", 0) == 1, dict(e)
assert prompts[(2026, "de51")]["title"] == \
    "Full-Time Education Until 18"

att_in = att_exp = 0
for p in acad["prompts"]:
    slot_texts = [s["en"] for st in p["stances"].values()
                  for s in st["slots"]]
    for v in p["tab2_vocabulary"]:
        want = "in_sentence" if any(
            word_boundary_contains(v["term"], t) for t in slot_texts) \
            else "expansion"
        if v["usage_kind"] != want:
            e["attestation_mismatch"] += 1
        if want == "in_sentence":
            att_in += 1
        else:
            att_exp += 1
    for stance_id, stance in p["stances"].items():
        tab3 = {t["slot"]: t
                for t in stance["tab3_sentence_structure"]}
        for slot in stance["slots"]:
            rec = source_record(p["year"], p["id"], stance_id, slot)
            if any(slot.get(f) != rec.get(f) for f in
                   ("en", "vi", "idea", "structure", "title", "mark")) \
                    or slot.get("words") != list(rec["words"]):
                e["slot_source_mismatch"] += 1
            entry = tab3[slot["slot"]]
            if entry["example_en"] != slot["en"] \
                    or entry["formula"] != slot["structure"] \
                    or entry["function"] != slot["title"]:
                e["tab3_sync_mismatch"] += 1
            cloze = entry.get("cloze")
            if cloze:
                span = cloze.get("span") or {}
                if slot["en"][span.get("start", 0):
                              span.get("end", 0)] != span.get("text"):
                    e["cloze_span_not_exact"] += 1
            a = entry["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            joined = " ".join(c["text"] for part in parts
                              for c in part["chunks"])
            if joined != entry["example_en"]:
                e["assembly_join_mismatch"] += 1
        by_section = collections.defaultdict(list)
        for s in stance["slots"]:
            by_section[s["section"]].append(s)
        chains = []
        if by_section.get("intro"):
            chains.append("Mở bài: " + " → ".join(
                s["vi"].rstrip(".") for s in by_section["intro"]) + ".")
        for i, section in enumerate(("body1", "body2"), 1):
            if by_section.get(section):
                chains.append(f"Thân bài {i}: " + " → ".join(
                    s["vi"].rstrip(".")
                    for s in by_section[section]) + ".")
        if by_section.get("conclusion"):
            chains.append("Kết bài: " + " → ".join(
                s["vi"].rstrip(".")
                for s in by_section["conclusion"]) + ".")
        if stance["tab4_argument_chain"] != chains:
            e["tab4_chain_mismatch"] += 1

# Handoverlay hand edits preserved byte-exact: tab1/tab2 field
# values, labels, cloze variants and assembly
# rechunk parts.  Specs on records whose EN the source hand
# edits changed are sync-owned (phase B/C re-anchored, nulled
# or re-chunked them); those are counted, not asserted.
import round42_handoverlay as _hov
for year, pid, idx, fields in _hov.TAB1_EDITS:
    para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
    for field, value in fields.items():
        if para.get(field) != value:
            e["handoverlay_tab1_not_preserved"] += 1
for year, pid, term, fields in _hov.TAB2_EDITS:
    names = {term, fields.get("term", term)}
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] in names]
    if len(vs) != 1:
        e["handoverlay_tab2_not_preserved"] += 1
        continue
    for field, value in fields.items():
        if vs[0].get(field) != value:
            e["handoverlay_tab2_not_preserved"] += 1


def _tab3(year, pid, stance_id, slot):
    return next(t for t in prompts[(year, pid)]["stances"]
                [stance_id]["tab3_sentence_structure"]
                if t["slot"] == slot)


for year, pid, term, value in _hov.TOPIC_EDITS:
    topic = prompts[(year, pid)]["topic_pair_correction"]
    if topic["term"] != term or \
            topic["near_synonym_conditions"] != value:
        e["handoverlay_topic_not_preserved"] += 1
for year, pid, _old, value in _hov.PITFALL_EDITS:
    if value not in prompts[(year, pid)][
            "tab1_paraphrase"]["pitfalls"]:
        e["handoverlay_pitfall_not_preserved"] += 1
# Named cloze variants preserved (records whose EN changed
# and cloze was honestly nulled are sync-owned, counted).
for year, pid, stance_id, slot in _hov.RATHER_KEYS_PLACEHOLDER:
    rec = _tab3(year, pid, stance_id, slot)
    if not rec.get("cloze"):
        e["handoverlay_cloze_sync_owned"] += 1
    elif "instead of" not in rec["cloze"]["answers"]:
        e["handoverlay_cloze_not_preserved"] += 1
    else:
        e["handoverlay_cloze_preserved"] += 1
for (year, pid, stance_id, slot), added in \
        _hov.SINGLE_VERB_EDITS:
    rec = _tab3(year, pid, stance_id, slot)
    if not rec.get("cloze"):
        e["handoverlay_cloze_sync_owned"] += 1
    elif not set(added) <= set(rec["cloze"]["answers"]):
        e["handoverlay_cloze_not_preserved"] += 1
    else:
        e["handoverlay_cloze_preserved"] += 1
for _tag, _specs in (("handoverlay",
                      _hov.ASSEMBLY_SPECS
                      + _hov.SPECS_BC_PLACEHOLDER),):
    for records, chunk_specs in _specs:
        spec_join = " ".join(t for _r, t in chunk_specs)
        want = [(r, t) for r, t in chunk_specs]
        for year, pid, stance_id, slot, part_idx in records:
            rec = _tab3(year, pid, stance_id, slot)
            assembly = rec["assembly"]
            parts = assembly if isinstance(assembly, list) \
                else [assembly]
            if part_idx >= len(parts) or " ".join(
                    c["text"] for c in parts[part_idx]["chunks"]) \
                    != spec_join:
                e[f"{_tag}_assembly_sync_owned"] += 1
                continue
            got = [(c["role"], c["text"])
                   for c in parts[part_idx]["chunks"]]
            if got != want:
                e[f"{_tag}_assembly_not_preserved"] += 1
            else:
                e[f"{_tag}_assembly_preserved"] += 1
# Cloze answer multi-occurrence corpus scan (masked render
# must show exactly one blank; repeat would leak the answer).
for p in acad["prompts"]:
    for stance in p["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            cloze = t.get("cloze")
            if not cloze:
                continue
            hits = set()
            for a in cloze["answers"]:
                for mm in re.finditer(
                        r"(?<![A-Za-z'’-])" + re.escape(a)
                        + r"(?![A-Za-z'’-])",
                        t["example_en"], re.I):
                    hits.add((mm.start(), mm.end()))
            if len(hits) > 1:
                e["cloze_multi_occurrence"] += 1

assert (att_in, att_exp) == ATTESTATION_OK, \
    (att_in, att_exp)
print("round42_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}",
      f"handoverlay_assembly_specs="
      f"{len(_hov.ASSEMBLY_SPECS) + len(_hov.SPECS_BC_PLACEHOLDER)}")
_info = {k: e.pop(k, 0) for k in (
    "handoverlay_assembly_preserved",
    "handoverlay_assembly_sync_owned",
    "handoverlay_cloze_preserved",
    "handoverlay_cloze_sync_owned")}
assert not e, dict(e)
