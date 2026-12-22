#!/usr/bin/env python3
"""Round-41 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round41_hand2025 -> round41_hand2026 ->
round41_handoverlay -> round41_sync -> (node check.js ->
node qa/ui-qa.mjs).  Base 024cf88 (round 40 pushed), Owner
confirmed verbatim: "Xac nhan, cu xu ly repo Language Lab
tiep di"; hand-edit order: rules scan candidates only, final
content hand-written per record in the three hand scripts plus
the literal mirrors in phase B2 below.  This sync is
MECHANICAL ONLY apart from those mirrors: it generates no
learner content.  It copies source hand edits into the overlay,
re-anchors or honestly nulls cloze spans the EN edits removed,
re-chunks assemblies whose EN changed with the round-24
constrained chunker (join byte-exact), and verifies.

Fixer inputs integrated here: hand2025 (354 field changes /
78 paths: de34 completely topic full proposition, de41
integrated co-equal purposes, de64 view_b anyone-in-great-need
scope restored, de77 largely_agree commissioned-delivery-only,
de83 largely_agree quantifier restored to those people, de89
view_a unconditional best way, de56 completely_agree
unconditional only-for-science, de95 largely_agree diet/
exercise not essential, de54/de81 VI firmly, de20 cue
completed, route labels de77/de89/de56), hand2026 (55 field
changes / 15 records: de3 everyday life, de5 most-quantifier
intro1, de26/de44 conclusion de-narrowed, de46 many people,
de37 general duty, de75 in general, de148 scope removed,
de119 cue completed; labels de58/de129 overlay-owned),
handoverlay (Tab1 7 records quantifier restorations, labels
de58/de129 full verdict, Tab2 6 minors, cloze de31 instead-of
variant, assembly rechunk specs 22 / 33 parts, formula
unchanged), JS (slot-label post-pass 415 changed, assembly
while/once/rather-than/if movable + without-dangling guard,
F contract final-forms pin + guided Tab1/Tab2 render +
contract, hollow41/severed/chip guards; contract thresholds
recounted on the synced data).

Phases:
M. No formula merges this round: the handoverlay rechunks
   changed assembly chunks only, formula unchanged, and the
   source structure already equals the overlay formula
   byte-exact on every rechunked record (asserted in phase D
   via tab3 formula == slot structure), so there is no source
   structure mirror to write and phase B cannot revert them.
A. Verified divergence recount: profiles/branches, slot-
   source mismatches by field before sync, cue total over
   source + handwriting.
B. Shared sync (round23_sync, as round24-40 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly, tab4 chains rebuilt from slot VI, stance
   position verbatim quotes updated, Tab2 usage_kind
   attestation recomputed word-boundary against synced ENs.
   Overlay-owned Tab1/Tab2/label/cloze-variant hand edits and
   hand assembly rechunks on EN-unchanged records are
   preserved (phase D); labels de58/de129 are NOT overwritten.
B2. The overlay-owned 2026 de51 prompt title is restored
   after the shared sync reverts it to the source title.
   Hand stance label/position literals mirror the round-41
   source scope (2025 de41/de64/de77/de83/de89/de56/de95;
   2026 de3/de46/de37/de75/de148).  Hand Tab1 analysis/
   pitfall literals remove old-proposition restatements for
   de41/de64/de77/de83/de89/de56/de95 (2025) and de3 (2026).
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
   handoverlay tab1/tab2/label/cloze/assembly hand edits not
   preserved byte-exact (assembly specs on records whose EN
   the source hand edits changed are sync-owned and counted
   separately, not asserted against the spec).

Idempotent per script: every write is set-to-value; a second
run of this script alone reports zero divergence in A, zero
net change in B/B2 and zero re-chunks in C, and each hand
script alone re-run on the synced tree is likewise
zero-hash-change (handoverlay specs carry the final checked
values; no flip-flop with this sync).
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


MIRROR_FIELDS_PIN = 0  # no formula merges round 41

# ---------------------------------------------------------- phase M
# No hand-written source mirrors round 41 (see header phase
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
print("round41_sync phase M:",
      json.dumps(dict(sorted(m_counts.items())),
                 ensure_ascii=False))

# Frozen recount pins (first sync run from the 024cf88 base +
# hand scripts + phase-M mirrors; rerun on the synced tree
# is the 0 entry).
SLOT_PIN = 59
# 45 = resumable intermediate after integrator structure
# masking folded into hand specs post-first-sync.
SLOT_MISMATCH_OK = (0, 7, 45, SLOT_PIN)
FIELD_MISMATCH_OK = {"en": 56, "idea": 51, "structure": 56,
                     "vi": 58, "words": 50}
CUES_OK = (12073, 13855, 25928)  # hand cue completions
ATTESTATION_OK = (2535, 705)  # 5 terms lost in_sentence on EN rewrite
EXACT_MATCHED_OK = 0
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
print("round41_sync phase A:",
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
# pins: de58/de129 full-verdict labels, de31 cloze variant).
assert prompts[(2026, "de58")]["stances"]["view_a_stronger"][
    "label"].startswith(
    "Quan điểm A mạnh hơn: sách in không còn cần thiết")
assert prompts[(2026, "de129")]["stances"]["default"][
    "label"].startswith(
    "Nguyên nhân các nơi ngày càng giống nhau; bất lợi")
_de31 = next(t for t in prompts[(2026, "de31")]["stances"]
             ["view_b_stronger"]["tab3_sentence_structure"]
             if t["slot"] == "b1s2")
assert _de31["cloze"]["answers"] == ["rather than",
                                     "instead of"]
b2["overlay_hand_pins_ok"] = 3

# Hand literals (integrator, set-to-value): stance label/
# position mirrored by hand to the round-41 source scope.
STANCE_LITERALS = [
 (2025, "de41", "integrated", {
  "label": "Tích hợp hai phía: giải trí và giáo dục ngang hàng",
  "position": "Bảo tàng nên coi giải trí và giáo dục là hai "
   "mục đích ngang hàng: không gian thiên về giải trí và "
   "không gian thiên về giáo dục đứng cạnh nhau, và bảo tàng "
   "được đánh giá theo cả mức thích thú lẫn mức học hỏi, "
   "không mục đích nào chỉ là công cụ của mục đích còn lại."}),
 (2025, "de64", "view_a_stronger", {
  "position": "Dù một số người cho rằng tổ chức từ thiện nên "
   "giúp bất kỳ ai thực sự cần bất kể họ sống ở đâu, tôi tin "
   "tổ chức từ thiện chỉ nên giúp người trong nước mình, vì "
   "hiểu biết địa phương và trách nhiệm giải trình làm trách "
   "nhiệm đó rõ hơn và hỗ trợ hiệu quả hơn."}),
 (2025, "de64", "view_b_stronger", {
  "position": "Tổ chức từ thiện nên giúp bất kỳ ai thực sự "
   "cần, bất kể người đó sống ở đâu, vì mức độ nhu cầu, chứ "
   "không phải địa chỉ hay biên giới, mới tạo quyền được giúp "
   "đỡ."}),
 (2025, "de77", "largely_agree", {
  "label": "Đồng ý phần lớn: chỉ chính phủ giải quyết được, "
           "doanh nghiệp chỉ thực hiện theo đặt hàng",
  "position": "Dù doanh nghiệp tư nhân có thể trực tiếp xây "
   "dựng, tôi phần lớn đồng ý rằng chỉ hành động của chính "
   "phủ mới giải quyết được thiếu nhà: chính phủ quyết định "
   "số lượng, vị trí, giá và đối tượng phân bổ rồi đặt hàng "
   "doanh nghiệp chỉ để thực hiện chương trình đó; xây dựng "
   "thị trường không được đặt hàng không giải quyết được "
   "thiếu nhà."}),
 (2025, "de83", "largely_agree", {
  "label": "Đồng ý phần lớn: những người nói không bị ảnh "
           "hưởng phần lớn đúng về quyết định của chính họ",
  "position": "Dù quảng cáo có thể khiến thương hiệu dễ được "
   "chú ý hơn, tôi phần lớn đồng ý với những người nói quảng "
   "cáo không ảnh hưởng quyết định mua sắm của họ: với hầu "
   "hết lần mua của họ, nhu cầu, giá cả và kinh nghiệm trước "
   "đó thường quyết định món đồ cuối cùng được mua."}),
 (2025, "de89", "view_a_stronger", {
  "label": "Quan điểm A mạnh hơn: chi thêm cho giao thông "
           "công cộng là cách tốt nhất nói chung",
  "position": "Dù một số người cho rằng xây thêm đường là "
   "cách tốt nhất để giảm ùn tắc, tôi tin chắc chính phủ nên "
   "chi nhiều tiền hơn cho giao thông công cộng, vì đó là "
   "cách tốt nhất để giảm ùn tắc giao thông nói chung; xây "
   "đường chỉ là lựa chọn thứ yếu."}),
 (2025, "de56", "completely_agree", {
  "label": "Hoàn toàn đồng ý: mọi tài trợ chính phủ chỉ cho "
           "khoa học, không ngoại lệ",
  "position": "Tôi hoàn toàn đồng ý rằng hỗ trợ tài chính "
   "của chính phủ cho nghiên cứu sau đại học chỉ nên dành "
   "cho nghiên cứu khoa học, không ngoại lệ, vì khoa học tạo "
   "lợi ích công lớn và giải quyết những vấn đề cấp bách mà "
   "thị trường tư nhân có thể không đầu tư đủ; các ngành "
   "khác phải tìm nguồn tài trợ ở nơi khác."}),
 (2025, "de95", "largely_agree", {
  "label": "Phần lớn đồng ý: ăn uống và vận động không thiết "
           "yếu, di truyền và chăm sóc y tế chi phối",
  "position": "Dù thừa nhận ăn uống lành mạnh và vận động "
   "cải thiện cơ hội có sức khỏe tốt, tôi phần lớn đồng ý "
   "rằng chúng không thiết yếu cho một cuộc sống dài và khỏe "
   "mạnh, vì di truyền, hoàn cảnh và chăm sóc y tế mới là "
   "yếu tố chính quyết định một người sống bao lâu và khỏe "
   "đến mức nào."}),
 (2026, "de3", "default", {
  "position": "Chế độ ăn kém lành mạnh thường gắn với áp lực "
   "thời gian, vì vậy giải pháp nên giúp mọi người dễ chọn "
   "thực phẩm lành mạnh hơn trong đời sống hằng ngày."}),
 (2026, "de46", "largely_agree", {
  "label": "Phần lớn đồng ý: nhiều người thà thất nghiệp còn "
           "hơn việc gây hại kéo dài",
  "position": "Tôi phần lớn đồng ý rằng nhiều người thà thất "
   "nghiệp còn hơn làm một công việc họ không thích, vì bất "
   "mãn kéo dài có thể gây hại sức khỏe, động lực và đời "
   "sống ngoài công việc."}),
 (2026, "de37", "view_a_stronger", {
  "position": "Dù mỗi người tự quyết định mình ăn gì, tôi cho "
   "rằng nhà nước có trách nhiệm bảo đảm chế độ ăn lành mạnh "
   "nói chung, vì chỉ nhà nước mới có thể giúp mọi người dễ "
   "tiếp cận và nhận biết thực phẩm lành mạnh hơn."}),
 (2026, "de75", "view_a_stronger", {
  "label": "Quan điểm A mạnh hơn: người lớn tự học kỹ năng "
           "thực hành tốt hơn nói chung",
  "position": "Tôi ủng hộ tự học nói chung vì người lớn "
   "luyện điều cần vào thời gian thuận tiện và thấy nhiều "
   "lỗi của mình; nhiệm vụ lỗi ẩn hoặc hậu quả nghiêm trọng "
   "vẫn biện minh hướng dẫn có giám sát."}),
 (2026, "de148", "largely_agree", {
  "position": "Dù quảng cáo có thể cung cấp thông tin, tôi "
   "phần lớn đồng ý mục đích chính của chúng là tạo thêm "
   "giao dịch ngoài nhu cầu ban đầu và tăng doanh số sản "
   "phẩm người ta không thực sự cần."}),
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
 (2025, "de41", "analysis", 3,
  "Ý kiến tích hợp: giải trí và giáo dục ngang hàng, phân "
  "chia không gian và tiêu chuẩn đánh giá; không mục đích nào "
  "chỉ là phương tiện của mục đích kia."),
 (2025, "de64", "analysis", 2,
  "Quan điểm B: giúp bất kỳ ai thực sự cần bất kể sống ở "
  "đâu, không chỉ khủng hoảng cấp bách nhất; ý kiến tích hợp "
  "mới được phân bổ ưu tiên theo loại nhu cầu."),
 (2025, "de77", "analysis", 3,
  "Ở đồng ý phần lớn, doanh nghiệp chỉ là bên thực hiện theo "
  "đặt hàng ràng buộc của chương trình chính phủ; cung ứng tư "
  "nhân độc lập của hầu hết số nhà là lập trường không đồng ý "
  "phần lớn."),
 (2025, "de83", "pitfalls", 3,
  "Mở rộng 'một số người nói không bị ảnh hưởng' thành 'mọi "
  "người không bị ảnh hưởng': mất lượng từ của đề; bằng chứng "
  "phải là so sánh thông thường về nhu cầu, giá và chất lượng "
  "của chính những người đó."),
 (2025, "de89", "analysis", 1,
  "Cả hai phía đều là best way nói chung: quan điểm A chi "
  "thêm cho giao thông công cộng không điều kiện dài hạn/đô "
  "thị đông dân, quan điểm B xây thêm đường; điều kiện theo "
  "bối cảnh là ý kiến tích hợp."),
 (2025, "de56", "analysis", 1,
  "Mệnh đề là only for scientific research không kèm điều "
  "kiện khan hiếm: đồng ý hoàn toàn giữ only không ngoại lệ, "
  "phần lớn đồng ý mới giữ ngoại lệ rõ."),
 (2025, "de56", "analysis", 3,
  "Đồng ý hoàn toàn không được thêm điều kiện khi kinh phí "
  "thật sự khan hiếm; đó là thu hẹp mệnh đề về phía phần lớn "
  "đồng ý."),
 (2025, "de56", "pitfalls", 3,
  "Thêm điều kiện khan hiếm thật sự vào đồng ý hoàn toàn: "
  "biến lập trường không ngoại lệ thành lập trường có điều "
  "kiện."),
 (2025, "de95", "analysis", 2,
  "Phần lớn đồng ý phải khẳng định ăn uống/vận động không "
  "thiết yếu vì di truyền, hoàn cảnh và chăm sóc y tế chi "
  "phối, không chỉ nói chúng không bảo đảm tuổi thọ theo "
  "nghĩa hẹp."),
 (2026, "de3", "analysis", 3,
  "Giải pháp phải khả thi trong đời sống hằng ngày của mọi "
  "người, không thu hẹp thành ngày làm việc bình thường."),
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
CLOZE_EXPANSIONS = {}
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
# Cloze answer literals: de41 b2_synthesis_c span re-anchored
# to the rewritten 'rather than rank' — 'instead of' + base
# verb is ungrammatical there, so the stale variant is removed
# by hand (de31 instead-of + NP variant stays, guard widened).
CLOZE_ANSWER_EDITS = {
 (2025, "de41", "integrated", "b2_synthesis_c"): ["rather than"],
}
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
print("round41_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Round 41: none yet; filled only if check
# goes red on a severed generic re-chunk (hand-written).
EXACT_RECHUNK = {}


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
print("round41_sync phase C:",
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
import round41_handoverlay as _hov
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


for year, pid, stance_id, label in _hov.LABEL_EDITS:
    if prompts[(year, pid)]["stances"][stance_id].get(
            "label") != label:
        e["handoverlay_label_not_preserved"] += 1
for year, pid, stance_id, slot, answers in _hov.CLOZE_EDITS:
    rec = _tab3(year, pid, stance_id, slot)
    if not rec.get("cloze") or \
            rec["cloze"].get("answers") != answers:
        e["handoverlay_cloze_not_preserved"] += 1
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
print("round41_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}",
      f"handoverlay_assembly_specs={len(_hov.ASSEMBLY_SPECS)}")
_info = {k: e.pop(k, 0) for k in (
    "handoverlay_assembly_preserved",
    "handoverlay_assembly_sync_owned")}
assert not e, dict(e)
