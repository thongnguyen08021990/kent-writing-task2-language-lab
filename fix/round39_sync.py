#!/usr/bin/env python3
"""Round-39 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round39_hand2025 -> round39_hand2026 ->
round39_handoverlay -> round39_sync -> (node check.js ->
node qa/ui-qa.mjs).  Base bcbe3e3 (round 38 pushed), Owner
confirmed hand-edit order: rules scan candidates only, final
content hand-written per record in the three hand scripts plus
the literal mirrors in phases M/B2 below.  This sync is
MECHANICAL ONLY apart from those mirrors: it generates no
learner content.  It copies source hand edits into the overlay,
re-anchors or honestly nulls cloze spans the EN edits removed,
re-chunks assemblies whose EN changed with the round-24
constrained chunker (join byte-exact), and verifies.

Fixer inputs integrated here: hand2025 (317 changes: cue
complements/coordinated lists hand-completed, 83 contained
subset cues dropped, de59 completely_disagree degree + scope
restored, de13/de106 route labels), hand2026+handwriting
(295 field changes / 95 records: de23/de31/de49/de94/de151
stance scope, stronger general ranking de81/de146/de19/de150,
de5 heatwave label/idea, cue completions), handoverlay
(tab1 10 fields, tab2 62 records/115 fields incl. purchasing
IPA, formula merges 6, cloze hint POS 6, assembly specs 19 /
24 parts rechunked de40/de32 + scan), JS (by contrast movable,
for example before rather/where, overall list/colon, chip
classes whether/having/zero-det/term, cloze homograph,
isUsableOverlay taskNoteVi/noteVi contract; check on the
frozen base exit 0, on pre-sync dirty data validate errors
only from the unsynced slots/formulas/hints integrated here).

Phases:
M. Hand-written mirrors (literal set-to-value, no generation):
   the six handoverlay formula merges mirrored into source
   structure (2026 de8 whether-NP x3 stances, 2025 de110
   little-or-no-garden, de11 zero-tax, de60 single-optional-
   term) so the shared sync does not revert the merged-slot
   formulas.
A. Verified divergence recount after the mirror: profiles/
   branches, slot-source mismatches by field before sync,
   cue total over source + handwriting.
B. Shared sync (round23_sync, as round24-38 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly (span removed by the hand rewrite, no replacement
   exercise generated), tab4 chains rebuilt from slot VI,
   stance position verbatim quotes updated, Tab2 usage_kind
   attestation recomputed word-boundary against synced ENs
   (de31 individual capability in_sentence->expansion,
   de151 reoffending expansion->in_sentence; net 2542/698).
   Overlay-owned Tab1/Tab2/stance hand edits, cloze hint
   retargets, the six merged formulas and hand assembly
   rechunks on EN-unchanged records are preserved (phase D).
B2. The overlay-owned 2026 de51 prompt title is restored
   after the shared sync reverts it to the source title.
   Hand stance label/position literals mirror the round-39
   source scope (de59 degree, de23/de31/de49/de94/de151,
   stronger de81/de146/de19/de150; de94 integrated label no
   longer ranks education over enjoyment, de5 heatwave gist
   is local adaptation in the source route labels/ideas the
   sync carries, de13/de106 route labels likewise source-
   carried).  Cloze hint literals remove the answer word the
   handoverlay hints quoted (hint must not leak the blank);
   the same final values are written back into
   round39_handoverlay CLOZE_HINT_EDITS so per-script reruns
   stay zero-hash-change.
C. Assembly exact for EN-changed overlay slots: any tab3
   assembly whose per-sentence join no longer equals the
   synced example_en is re-chunked with the round-24
   constrained chunker, movable texts preserved where they
   survive, join byte-exact.  Cloze spans exact at their
   offsets but inside a word are re-anchored at a word
   boundary or nulled honestly.  A corpus scan then asserts
   every assembly join matches its example_en exactly and
   refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt
   question diffs (prompt title diffs == 1: overlay-owned
   de51), slot-source mismatches, tab3 sync mismatches, tab4
   chains vs rebuilt chains, cloze spans not exact at their
   offsets, cloze answer multi-occurrence in example_en,
   attestation mismatches, assembly join mismatches,
   handoverlay tab1/tab2/formula/cloze-hint/assembly hand
   edits not preserved byte-exact (assembly specs on records
   whose EN the source hand edits changed are sync-owned
   and counted separately, not asserted against the spec).

Idempotent per script: every write is set-to-value; a second
run of this script alone reports zero mirror changes, zero
divergence in A, zero net change in B/B2 and zero re-chunks
in C, and each hand script alone re-run on the synced tree
is likewise zero-hash-change (handoverlay specs carry the
final checked values; no flip-flop with this sync).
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


MIRROR_FIELDS_PIN = 8

# ---------------------------------------------------------- phase M
# Hand-written mirrors, keyed by exact EN.  The structures
# below were written per record (handoverlay FORMULA_EDITS);
# nothing is generated.  Mirroring them in source structure
# keeps phase B from reverting the merged-slot formulas.
SRC_EDITS = [
 (2026, 'de8',
  'People have different views about whether job satisfaction '
  'or having a permanent job matters more.',
  {'structure': 'People have different views about whether '
   '[nội dung] matters more.'}),
 (2025, 'de110',
  'Although having little or no garden can save time and '
  'water, I believe this is mainly a negative development.',
  {'structure': 'Although having [nội dung] can save '
   '[nội dung] and [nội dung], I believe this is mainly a '
   'negative development.'}),
 (2025, 'de11',
  'Supporters of zero tax point out that high taxation can '
  'discourage productivity. In my view, however, that is an '
  'argument for fair tax rates, not for abolishing tax '
  'altogether.',
  {'structure': 'Supporters of [nội dung] point out that '
   '[nội dung] can discourage [nội dung]. In my view, '
   'however, that is an argument for fair tax rates, not '
   'for abolishing tax altogether.'}),
 (2025, 'de60',
  'For example, a pupil who studies a language from primary '
  'school onwards may reach the point where she can hold a '
  'simple conversation with a visitor, something a single '
  'optional term could rarely achieve.',
  {'structure': 'For example, a [nội dung] who studies a '
   '[nội dung] from primary [nội dung] onwards may reach '
   'the point where she can hold a [nội dung] with a '
   '[nội dung], something [nội dung] could rarely '
   'achieve.'}),
]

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
print("round39_sync phase M:",
      json.dumps(dict(sorted(m_counts.items())),
                 ensure_ascii=False))

# Frozen recount pins (first sync run from the bcbe3e3 base +
# hand scripts + phase-M mirrors; rerun on the synced tree
# is the 0 entry).
SLOT_PIN = 225
SLOT_MISMATCH_OK = (0, SLOT_PIN)
FIELD_MISMATCH_OK = {"en": 30, "idea": 32, "structure": 36,
                     "vi": 31, "words": 217}
CUES_OK = (12042, 13850, 25892)  # subset drops + completions
ATTESTATION_OK = (2542, 698)  # de31 lost, de151 gained: net 0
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
print("round39_sync phase A:",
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
# pins: de7 purchasing-power IPA, de8 merged formula).
_de7 = [v for v in prompts[(2026, "de7")]["tab2_vocabulary"]
        if v["term"] == "purchasing power"]
assert len(_de7) == 1 and "tʃəsɪŋ" in _de7[0]["ipa_br"]
_de8 = next(t for t in prompts[(2026, "de8")]["stances"]
            ["integrated"]["tab3_sentence_structure"]
            if t["slot"] == "intro1")
assert _de8["formula"] == ("People have different views "
                           "about whether [nội dung] "
                           "matters more.")
b2["overlay_hand_pins_ok"] = 2

# Hand literals (integrator, set-to-value): stance label/
# position mirrored by hand to the round39 source scope.
STANCE_LITERALS = [
 (2025, "de59", "completely_disagree", {
  "position": "Tôi hoàn toàn không đồng ý rằng phim và bản "
   "ghi hình nhìn chung tốt hơn tư liệu viết trong việc tìm "
   "hiểu cách con người sống trong quá khứ, vì hiểu biết "
   "lịch sử cần kiểm chứng nguồn và nhiều góc nhìn, còn thư "
   "từ, nhật ký và hồ sơ giữ những góc nhìn phim thương "
   "mại bỏ sót."}),
 (2026, "de23", "view_b_stronger", {
  "label": "Quan điểm B mạnh hơn: ưu tiên dịch vụ số nói "
           "chung",
  "position": "Dù thư viện có thể cung cấp hướng dẫn hoặc "
   "chỗ học hữu ích, tôi coi quan điểm thứ hai mạnh hơn nói "
   "chung: máy tính tiên tiến đã khiến thư viện truyền "
   "thống thành cách dùng ngân sách công kém hiệu quả, vì "
   "dịch vụ số cung cấp thông tin nhanh và rẻ hơn, và hỗ "
   "trợ còn lại nên là dịch vụ có mục tiêu thay vì giữ kho "
   "tài liệu vật lý tốn kém."}),
 (2026, "de31", "integrated", {
  "label": "Tích hợp: ngang bằng ở cảnh sát và vị trí kiểm "
           "tra được, giới hạn chiến đấu cận chiến",
  "position": "Đáp án chia theo bản chất vai trò: phụ nữ "
   "nên đóng vai trò ngang bằng trong cảnh sát và ở các vị "
   "trí quân đội mà yêu cầu xác định và kiểm tra được, "
   "trong khi nhóm nhỏ vai trò chiến đấu cận chiến xoay "
   "quanh cực hạn thể chất không dự đoán được có thể vẫn "
   "bị giới hạn, vì không bài kiểm tra nào bảo đảm trước "
   "được hiệu quả đó."}),
 (2026, "de49", "largely_agree", {
  "label": "Phần lớn đồng ý: cấm thể thao nguy hiểm như "
           "giải trí công cộng",
  "position": "Dù người trưởng thành có đầy đủ thông tin "
   "xứng đáng được tự do chấp nhận rủi ro hợp lý, tôi phần "
   "lớn đồng ý rằng thể thao nguy hiểm và mạo hiểm nên bị "
   "cấm như hoạt động giải trí công cộng: giám sát chuyên "
   "môn và tiêu chuẩn an toàn giảm nguy hiểm nhưng không "
   "loại bỏ nó, nên không biến hoạt động đặc biệt rủi ro "
   "thành hoạt động được phép; chỉ công việc chuyên nghiệp "
   "hoặc khoa học khép kín nằm ngoài lệnh cấm."}),
 (2026, "de94", "integrated", {
  "label": "Tích hợp: giáo dục và thưởng thức chia sẻ mục "
           "đích",
  "position": "Giáo dục và thưởng thức nên chia sẻ mục "
   "đích chuyến thăm: bảo tàng dạy qua bộ sưu tập, và trình "
   "bày hấp dẫn tự nó là một phần khiến khách đến, ở lại "
   "và quay lại; không mục tiêu nào nuốt mục tiêu kia, mỗi "
   "bên một phần đáng kể."}),
 (2026, "de151", "integrated", {
  "label": "Tích hợp: chia theo mức nghiêm trọng và tiền "
           "sử",
  "position": "Kết án nên chia theo mức nghiêm trọng và "
   "tiền sử: tù cho tội nghiêm trọng hoặc nguy hiểm và cho "
   "người phạm tội nhẹ cứ tái phạm, lao động công ích hay "
   "phục hồi có giám sát cho tội nhẹ lần đầu."}),
 (2026, "de81", "view_b_stronger", {
  "position": "Dù chăm chỉ và quyết tâm là động lực lớn "
   "của thành công, tôi coi tiền và ngoại hình quan trọng "
   "hơn nói chung, vì chi phí và ấn tượng đầu quyết định "
   "ai được cân nhắc cho một cơ hội; chăm chỉ chỉ quan "
   "trọng khi cơ hội đầu tiên đã được bảo đảm."}),
 (2026, "de146", "view_b_stronger", {
  "position": "Mặc dù tìm kiếm sự sống ngoài Trái Đất có "
   "thể là đầu tư công hợp lý, tôi ưu tiên nhu cầu cấp "
   "thiết trên Trái Đất nói chung: quy mô tìm kiếm nên "
   "phản ánh điều phải từ bỏ và chứng cứ dùng được kỳ vọng "
   "tạo ra."}),
 (2026, "de19", "view_b_stronger", {
  "position": "Dù tiếp xúc quốc tế tạo cơ hội kinh tế và "
   "hiểu biết lẫn nhau, tôi coi rủi ro mất văn hóa quan "
   "trọng hơn nói chung, vì doanh nghiệp toàn cầu và ngôn "
   "ngữ chi phối có xu hướng thay thế lựa chọn địa phương "
   "và khiến cộng đồng khó giữ thực hành địa phương."}),
 (2026, "de150", "view_b_stronger", {
  "position": "Mặc dù tuân theo truyền thống xã hội có "
   "thể có lợi cho người trẻ, tôi ưu tiên tự do cá nhân "
   "nói chung: tập quán chung vẫn hỗ trợ cảm giác thuộc về "
   "và học hỏi, nhưng kỳ vọng truyền thống không nên định "
   "hình lựa chọn lâu dài của người trẻ thay họ."}),
]
for year, pid, stance_id, fields in STANCE_LITERALS:
    stance = prompts[(year, pid)]["stances"][stance_id]
    for field, value in fields.items():
        if stance.get(field) != value:
            stance[field] = value
            b2["stance_literal_fields"] += 1
TAB1_LITERALS = []
for year, pid, idx, fields in TAB1_LITERALS:
    para = prompts[(year, pid)]["tab1_paraphrase"][
        "paraphrases"][idx - 1]
    for field, value in fields.items():
        if para.get(field) != value:
            para[field] = value
            b2["tab1_literal_fields"] += 1

# Integrator overlay hand literals: cloze hints rewritten so
# the hint does not quote the blanked answer (validate leak);
# identical final values live in round39_handoverlay
# CLOZE_HINT_EDITS, so per-script reruns stay zero-change.
CLOZE_EXPANSIONS = {}
CLOZE_HINT_EDITS = {
 (2026, "de21", "negative", "b1_six_p_detail"):
  "Danh từ (nông sản) làm tân ngữ của source, đi với from "
  "trong câu mẫu.",
 (2026, "de21", "positive", "b2_six_p_detail"):
  "Danh từ (nông sản) làm tân ngữ của source, đi với from "
  "trong câu mẫu.",
 (2025, "de77", "largely_agree", "b1s3"):
  "Danh từ bổ nghĩa đứng trước breaks: ưu đãi thuế trong "
  "cụm danh từ của câu mẫu.",
 (2025, "de16", "completely_disagree", "b1s3"):
  "Danh từ chủ ngữ của change trong câu mẫu.",
 (2025, "de112", "completely_disagree", "b1s3"):
  "Danh từ chủ ngữ của tighten trong câu mẫu.",
 (2026, "de46", "largely_agree", "b2_six_p_result"):
  "Danh từ chủ ngữ của have failed, đi với to improve "
  "trong câu mẫu.",
}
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
        "target": "collocation_head", "answers": [term],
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
for year, pid, term, fields in TAB2_LITERALS:
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] == term]
    assert len(vs) == 1, (year, pid, term)
    for field, value in fields.items():
        if vs[0].get(field) != value:
            vs[0][field] = value
            b2["tab2_literal_fields"] += 1
# Cloze answer literal: de23 intro2 rewrite now contains
# "offer" later in the sentence, so keeping it as an accepted
# variant would leak/multi-match; keep only "provide"
# (hand decision, set-to-value).
_de23 = next(t for t in prompts[(2026, "de23")]["stances"]
             ["view_b_stronger"]["tab3_sentence_structure"]
             if t["slot"] == "intro2")
if _de23.get("cloze") and _de23["cloze"]["answers"] != \
        ["provide"]:
    _de23["cloze"]["answers"] = ["provide"]
    b2["cloze_answer_literal"] += 1
save("academic-v2.json", acad, indent=1)
print("round39_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Round 39: de19 conclusion generic chunker
# merged the coordinated VP "markets and encourage mutual
# understanding" into complement (severed A); hand re-chunked
# whole constituents.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    "International contact can open markets and encourage "
    "mutual understanding, but I give greater weight in "
    "general to the risk of cultural loss, because global "
    "competition makes it harder for communities to keep "
    "local practices alive.":
    [[("International contact", "subject_np"),
      ("can open markets and encourage mutual understanding,",
       "verb_phrase"),
      ("but I give greater weight in general to the risk of "
       "cultural loss,", "main_clause"),
      ("because global competition makes it harder for "
       "communities to keep local practices alive.",
       "subordinate_clause")]],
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
print("round39_sync phase C:",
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
# values, formula, cloze variants/retargets and assembly
# rechunk parts.  Specs on records whose EN the source hand
# edits changed are sync-owned (phase B/C re-anchored, nulled
# or re-chunked them); those are counted, not asserted.
import round39_handoverlay as _hov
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


for year, pid, stance_id, slot, formula in _hov.FORMULA_EDITS:
    if _tab3(year, pid, stance_id, slot)["formula"] != formula:
        e["handoverlay_formula_not_preserved"] += 1
for year, pid, stance_id, slot, hint in _hov.CLOZE_HINT_EDITS:
    _cloze = _tab3(year, pid, stance_id, slot).get("cloze")
    if not _cloze or _cloze.get("hintVi") != hint:
        e["handoverlay_cloze_hint_not_preserved"] += 1
for _tag, _specs in (("handoverlay", _hov.ASSEMBLY_SPECS),):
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
print("round39_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}",
      f"handoverlay_assembly_specs={len(_hov.ASSEMBLY_SPECS)}")
_info = {k: e.pop(k, 0) for k in (
    "handoverlay_assembly_preserved",
    "handoverlay_assembly_sync_owned")}
assert not e, dict(e)
