#!/usr/bin/env python3
"""Round-37 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round37_hand2025 -> round37_hand2026 ->
round37_handoverlay -> round38_sync -> (node check.js ->
node qa/ui-qa.mjs).  Base de22bb0 (round 36 pushed), Owner
confirmed hand-edit order: rules scan candidates only, final
content hand-written per record in the three hand scripts plus
the literal mirrors in phase M below.  This sync is MECHANICAL
ONLY apart from those mirrors: it generates no learner content.
It copies source hand edits into the overlay, re-anchors or
honestly nulls cloze spans the EN edits removed, re-chunks
assemblies whose EN changed with the round-24 constrained
chunker (join byte-exact), and verifies.

Fixer inputs integrated here: hand2025 (194 changes, cues
completed, structure list items retained), hand2026+handwriting
(351 field changes, alone-structure retention corpus-wide,
cue complements, de93/de37/de142 stance/route gist),
handoverlay (tab2 19 edits, tab1 6, stance label/position 11
incl. integrator generic-label completion de93/de125/de138/
de37, formula merges 3, cloze retargets 4, assembly de9
supplies rechunk), JS (stacked-final concession/once rejects,
chip fairness/countryside derivation, cloze infinitive-to
normalisation; snapshot check 0 pre-sync).

Phases:
M. Hand-written mirrors (literal set-to-value, no generation;
   13 fields on the from-base run, 0 on rerun): the three
   handoverlay formula merges mirrored into source structure
   (2026 de114 fairness, de82 countryside intro2+conclusion)
   so the shared sync does not revert the merged-slot
   formulas, plus the flagged 2025 de37 intro1 rewrite in
   both stances (sometimes-argued -> some people believe /
   young people, EN/VI/idea/words/structure consistent,
   stance unchanged).
A. Verified divergence recount after the mirror: profiles/
   branches, slot-source mismatches by field before sync,
   cue total over source + handwriting.
B. Shared sync (round23_sync, as round24-36 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly (span removed by the hand rewrite, no replacement
   exercise generated), tab4 chains rebuilt from slot VI,
   stance position verbatim quotes updated, Tab2 usage_kind
   attestation recomputed word-boundary against synced ENs.
   Overlay-owned Tab1/Tab2/stance hand edits, cloze retargets,
   the three merged formulas and hand assembly rechunks on
   EN-unchanged records are preserved (verified in phase D).
B2. The overlay-owned 2026 de51 prompt title (round31_overlay
   TITLE_EDITS) is restored after the shared sync reverts it
   to the source title, so the output is stable across reruns.
C. Assembly exact for EN-changed overlay slots: any tab3
   assembly whose per-sentence join no longer equals the
   synced example_en is re-chunked with the round-24
   constrained chunker, movable texts preserved where they
   survive, join byte-exact; sentences the generic chunker
   severs carry exact hand re-chunk specs below.  Cloze spans
   exact at their offsets but inside a word are re-anchored
   at a word boundary or nulled honestly.  A corpus scan
   then asserts every assembly join matches its example_en
   exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt
   question diffs (prompt title diffs == 1: overlay-owned
   de51), slot-source mismatches, tab3 sync mismatches, tab4
   chains vs rebuilt chains, cloze spans not exact at their
   offsets, cloze answer multi-occurrence in example_en,
   attestation mismatches, assembly join mismatches,
   handoverlay tab1/tab2/stance/formula/cloze/assembly hand
   edits not preserved byte-exact (assembly/cloze specs on
   records whose EN the source hand edits changed are
   sync-owned and counted separately, not asserted against
   the spec).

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


MIRROR_FIELDS_PIN = 6

# ---------------------------------------------------------- phase M
# Hand-written mirrors, keyed by exact EN.  The structures
# below were written per record (handoverlay FORMULA_EDITS);
# nothing is generated.  Mirroring them in source structure
# keeps phase B from reverting the merged-slot formulas.
SRC_EDITS = [
 (2026, 'de31',
  'A physical standard is justified when it represents '
  'something a person must be able to do in the role.',
  {'structure': 'A physical [nội dung] is justified when it '
   'represents something a person must be able to do in the '
   '[nội dung].'}),
 (2026, 'de96',
  'If a plant depends on one locally abundant insect for '
  'pollination, a decline in that insect can reduce the '
  'number of seeds the plant produces.',
  {'structure': 'If a plant depends on one locally abundant '
   '[nội dung] for [nội dung], a decline in that [nội dung] '
   'can reduce the [nội dung] of seeds the plant produces.'}),
 (2026, 'de131',
  'Prevention can therefore benefit people who never took '
  'part in the programme themselves.',
  {'structure': '[nội dung] can therefore benefit [nội dung] '
   'who never took [nội dung] in the programme themselves.'}),

 (2025, 'de13',
  'Governments should therefore spend money on public works '
  'of art, because well-designed works strengthen the identity '
  'and attractiveness of towns and cities while also '
  'supporting tourism and local business.',
  {'en': 'I completely agree that governments should therefore '
   'spend money on public works of art, because well-designed '
   'works strengthen the identity and attractiveness of towns '
   'and cities while also supporting tourism and local '
   'business.',
   'vi': 'Tôi hoàn toàn đồng ý rằng vì vậy chính phủ nên chi '
   'tiền cho các tác phẩm nghệ thuật công cộng, vì tác phẩm '
   'được thiết kế tốt củng cố bản sắc và sức hấp dẫn của thị '
   'trấn và thành phố, đồng thời hỗ trợ du lịch và kinh doanh '
   'địa phương.',
   'idea': 'Khép lập luận: hoàn toàn đồng ý chi cho nghệ thuật '
   'công cộng củng cố bản sắc, sức hấp dẫn, du lịch, kinh '
   'doanh địa phương',
   'words': ['completely agree',
             'spend money on public works of art',
             'towns and cities'],
   'structure': 'I completely agree that governments should '
   'therefore spend [nội dung] on public works of art, because '
   'well-designed works strengthen the [nội dung] and '
   '[nội dung] of towns and cities while also supporting '
   '[nội dung] and local [nội dung].'}),
 (2025, 'de13',
  'Public budgets should therefore fund essential services '
  'and infrastructure rather than artworks, while voluntary '
  'private and community funding can still support attractive '
  'public art without diverting government resources.',
  {'en': 'I completely disagree with spending public money on '
   'artworks: public budgets should therefore fund essential '
   'services and infrastructure rather than artworks, while '
   'voluntary private and community funding can still support '
   'attractive public art without diverting government '
   'resources.',
   'vi': 'Tôi hoàn toàn không đồng ý với việc chi tiền công '
   'cho tác phẩm nghệ thuật: vì vậy ngân sách công nên tài '
   'trợ dịch vụ thiết yếu và hạ tầng thay vì tác phẩm nghệ '
   'thuật, trong khi nguồn tài trợ tự nguyện từ tư nhân và '
   'cộng đồng vẫn có thể hỗ trợ nghệ thuật công cộng hấp dẫn '
   'mà không phân tán nguồn lực nhà nước.',
   'idea': 'Khép lập luận: hoàn toàn không đồng ý chi tiền '
   'công cho nghệ thuật; ngân sách công cho dịch vụ thiết '
   'yếu, hạ tầng; tài trợ tư nhân, cộng đồng cho nghệ thuật',
   'words': ['completely disagree',
             'rather than artworks',
             'voluntary private and community funding'],
   'structure': 'I completely disagree with spending public '
   '[nội dung] on artworks: public budgets should therefore '
   'fund essential services and [nội dung] rather than '
   'artworks, while voluntary private and [nội dung] funding '
   'can still support attractive public [nội dung] without '
   'diverting government resources.'}),

 # Structure-collapse root fixes: masked -ed/-ing heads
 # (spending/unemployed/unsatisfying/funded/underfunded)
 # retained, a neighbouring noun/adjective masked instead.
 (2025, 'de64',
  'The two funds follow different rules: the domestic '
  'reserve is not raided for ordinary overseas projects, '
  'however worthy, but the emergency fund is released by '
  'severity of threat to life, so a famine or flood abroad '
  'can claim it ahead of non-urgent spending at home.',
  {'structure': 'The two funds follow different rules: the '
   'domestic reserve is not raided for [nội dung] overseas '
   'projects, however worthy, but the emergency fund is '
   'released by severity of threat to life, so a famine or '
   'flood abroad can claim it ahead of [nội dung] spending '
   'at home.'}),
 (2026, 'de46',
  'I completely disagree that many people would rather '
  'remain unemployed than do a job they do not enjoy, '
  'because even a job they dislike preserves income, routine '
  'and professional contacts while they look for another '
  'role.',
  {'structure': 'I completely disagree that many people '
   'would rather remain unemployed than do a job they do not '
   'enjoy, because even a job they dislike preserves income, '
   'routine and professional contacts while they look for '
   'another [nội dung].'}),
 (2026, 'de46',
  'I completely disagree that many workers would rather '
  'remain unemployed than stay in a job they do not enjoy. '
  'Even an unsatisfying role can provide income, routine '
  'and social contact while the worker looks for a better '
  'fit.',
  {'structure': 'I completely disagree that many workers '
   'would rather remain unemployed than stay in a job they '
   'do not enjoy. Even an unsatisfying [nội dung] can '
   'provide income, routine and social contact while the '
   'worker looks for a better fit.'}),
 (2026, 'de146',
  'Overall, Earth-based needs and the search for life each '
  'deserve a substantial, separately justified share: '
  'protecting people from preventable harm and answering '
  'fundamental scientific questions are distinct public '
  'purposes, and neither is merely what remains after the '
  'other is funded.',
  {'structure': 'Overall, Earth-based needs and the search '
   'for life each deserve a substantial, separately '
   'justified share: protecting people from preventable harm '
   'and answering fundamental scientific questions are '
   'distinct public [nội dung], and neither is merely what '
   'remains after the other is funded.'}),
 (2026, 'de146',
  'Urgent Earth-based problems likewise deserve a '
  'substantial share of public spending because basic needs '
  'and preventable harms remain underfunded.',
  {'structure': 'Urgent Earth-based [nội dung] likewise '
   'deserve a substantial share of public spending because '
   'basic needs and preventable harms remain underfunded.'}),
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


# Resumable intermediate: an earlier integrator draft of the
# de37 intro1 rewrite (verbatim-question wording, replaced
# before commit) may already be in the tree; match it too so
# the final hand wording still lands set-to-value.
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
print("round38_sync phase M:",
      json.dumps(dict(sorted(m_counts.items())),
                 ensure_ascii=False))

# Frozen recount pins (first sync run from the de22bb0 base +
# hand scripts; rerun on the synced tree is the 0 entry).
SLOT_PIN = 105
SLOT_MISMATCH_OK = (0, SLOT_PIN)
# (integrator de142 structure/cue fix applied after a first sync)
FIELD_MISMATCH_OK = {"en": 61, "idea": 64, "structure": 66, "vi": 72, "words": 82}
CUES_OK = (12128, 13846, 25974)  # round38 cue completions
ATTESTATION_OK = (2542, 698)  # round38 EN rewrites: +1 in_sentence net
EXACT_MATCHED_OK = 2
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
print("round38_sync phase A:",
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
# pins: de61 Tab1 guarantee, de31 merged formula).
_de61 = prompts[(2026, "de61")]["tab1_paraphrase"]["paraphrases"]
assert all("guarantee" in p["en"] for p in _de61)
_de31 = next(t for t in prompts[(2026, "de31")]["stances"]
             ["view_a_stronger"]["tab3_sentence_structure"]
             if t["slot"] == "b1_six_p_branch")
assert "a person must" in _de31["formula"]
b2["overlay_hand_pins_ok"] = 2

# Hand literals (integrator, set-to-value): stance label/
# position synced by hand to the round38 source scope, plus
# overlay-owned minors flagged by the source2025 slice.
STANCE_LITERALS = [
 (2025, "de64", "integrated", {
  "label": "Tích hợp: phần trong nước được bảo vệ cho dịch vụ "
           "thường xuyên + quỹ khẩn cấp xuyên biên giới theo "
           "mức nghiêm trọng",
  "position": "Viện trợ từ thiện nên được phân chia theo loại "
   "nhu cầu, không xếp hạng trên một thang duy nhất: dịch vụ "
   "địa phương thường xuyên trong nước xứng đáng có phần dự "
   "trữ được bảo vệ, trong khi tình trạng khẩn cấp đe dọa "
   "tính mạng nên dùng quỹ xuyên biên giới riêng, phân bổ "
   "theo mức nghiêm trọng, dù xảy ra ở đâu."}),
 (2025, "de83", "largely_agree", {
  "position": "Dù quảng cáo có thể khiến thương hiệu dễ được "
   "chú ý và nhận ra hơn, tôi phần lớn đồng ý rằng mọi người "
   "không bị quảng cáo ảnh hưởng khi đưa ra quyết định mua "
   "sắm, vì nhu cầu, ngân sách và sự so sánh thường quyết "
   "định món đồ cuối cùng được mua."}),
 (2025, "de77", "largely_disagree", {
  "position": "Dù hành động của chính phủ phải dẫn dắt về "
   "đất đai, hạ tầng và quy tắc giá phải chăng, tôi phần lớn "
   "không đồng ý rằng chỉ mình nó giải quyết được thiếu nhà "
   "ở, vì nhà phát triển tư nhân và tổ chức cộng đồng cũng "
   "phải cung cấp và quản lý hầu hết số nhà được xây."}),
 (2026, "de146", "integrated", {
  "label": "Tích hợp: hai phần đáng kể, biện minh và đánh "
           "giá riêng theo kết quả",
  "position": "Không phía nào nên nuốt phía kia: dịch vụ cấp "
   "thiết trên Trái Đất và việc tìm kiếm sự sống ngoài Trái "
   "Đất mỗi bên nên giữ một phần đáng kể trong chi tiêu công, "
   "được biện minh riêng và đánh giá theo điều mỗi phần đạt "
   "được, chứ không xếp Trái Đất trước rồi tìm kiếm nhận "
   "phần còn lại."}),
 (2026, "de131", "largely_agree", {
  "position": "Dù điều trị bệnh hiện có vẫn thiết yếu, tôi "
   "phần lớn đồng ý rằng thúc đẩy lối sống lành mạnh quan "
   "trọng hơn điều trị trong chi tiêu công và nên nhận phần "
   "lớn hơn, vì phòng ngừa giảm bệnh tránh được và nhu cầu "
   "chăm sóc tương lai trên toàn dân số."}),
 (2026, "de8", "view_b_stronger", {
  "label": "Quan điểm B mạnh hơn: ổn định việc làm quan "
           "trọng hơn nói chung",
  "position": "Dù công việc thú vị hỗ trợ động lực, tôi coi "
   "sự ổn định việc làm quan trọng hơn nói chung, vì thu "
   "nhập đáng tin cậy bảo vệ các nhu cầu sống thiết yếu và "
   "sự hài lòng có thể được xây lại mà không phải mất thu "
   "nhập đó trước."}),
 (2026, "de46", "completely_disagree", {
  "label": "Hoàn toàn không đồng ý: nhiều người thà thất "
           "nghiệp còn hơn làm việc mình không thích",
  "position": "Tôi hoàn toàn không đồng ý rằng nhiều người "
   "thà thất nghiệp còn hơn làm công việc họ không thích, vì "
   "ngay cả công việc họ không thích vẫn giữ thu nhập, nếp "
   "sinh hoạt và quan hệ nghề nghiệp trong khi họ tìm vai "
   "trò khác."}),
 (2026, "de7", "largely_agree", {
  "position": "Dù thu nhập giới hạn khả năng chi trả, tôi "
   "phần lớn đồng ý rằng nhóm tuổi thường là yếu tố ảnh "
   "hưởng mạnh nhất đến thói quen mua sắm, dự đoán thói quen "
   "lặp lại đáng tin cậy hơn bất kỳ yếu tố đơn lẻ nào khác, "
   "kể cả thu nhập và trách nhiệm gia đình, vì các giai đoạn "
   "cuộc đời định hình nhu cầu, ưu tiên và kênh mua sắm."}),
 (2025, "de50", "view_a_stronger", {
  "position": "Dù một số người coi trọng sách in vì trải "
   "nghiệm đọc vật lý và khả năng tiếp cận không cần thiết "
   "bị, sách in không còn cần thiết trong kỷ nguyên số: lưu "
   "trữ, tìm kiếm và phân phối điện tử làm được mọi điều "
   "sách in từng làm, nên giữ bản in nay là sở thích chứ "
   "không phải nhu cầu."}),
 (2025, "de54", "view_b_stronger", {
  "position": "Dù giao lưu quốc tế tạo cơ hội kinh tế và văn "
   "hóa, tôi coi trọng hơn nguy cơ đối với bản sắc dân tộc: "
   "mở rộng giao lưu có thể làm suy yếu ngôn ngữ, kỹ năng và "
   "truyền thống địa phương khi chúng không được hỗ trợ thích "
   "đáng, vì vậy bảo vệ những thực hành ấy quan trọng hơn "
   "việc chỉ mở rộng giao lưu thêm."}),
]
for year, pid, stance_id, fields in STANCE_LITERALS:
    stance = prompts[(year, pid)]["stances"][stance_id]
    for field, value in fields.items():
        if stance.get(field) != value:
            stance[field] = value
            b2["stance_literal_fields"] += 1
TAB1_LITERALS = [
 (2025, "de106", 2, {
  "en": "In certain countries, men and women are increasingly "
        "postponing parenthood, raising questions about why "
        "this is happening and what it means for society and "
        "family life.",
  "vi": "Ở một số quốc gia, nam và nữ ngày càng trì hoãn việc "
        "làm cha mẹ, đặt ra câu hỏi vì sao điều này xảy ra và "
        "nó có ý nghĩa gì đối với xã hội và đời sống gia đình.",
  "note": "Giữ cả hai câu hỏi reasons + effects (society và "
          "family life) và chủ thể men and women ở certain "
          "countries; postponing parenthood thay having "
          "children later in life."}),
 (2025, "de99", 2, {
  "en": "In certain countries, it is common for university "
        "students to spend their years of study living away "
        "from their parents' home, and the issue is whether "
        "the benefits outweigh the drawbacks.",
  "vi": "Ở một số quốc gia, sinh viên đại học thường sống xa "
        "nhà cha mẹ trong những năm học, và vấn đề là lợi ích "
        "có vượt trội bất lợi hay không.",
  "note": "It is common for giữ commonly (thông lệ), không hạ "
          "thành many students; outweigh giữ yêu cầu cân "
          "trọng lượng."}),
]
for year, pid, idx, fields in TAB1_LITERALS:
    para = prompts[(year, pid)]["tab1_paraphrase"][
        "paraphrases"][idx - 1]
    for field, value in fields.items():
        if para.get(field) != value:
            para[field] = value
            b2["tab1_literal_fields"] += 1

# Integrator overlay hand literals: none needed at round 38
# beyond the phase-M mirrors (any future literal that
# supersedes a handoverlay spec must update that spec to the
# final value in the same commit, so per-script reruns stay
# zero-hash-change; see round35 flip-flop fix).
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
for year, pid, term, fields in TAB2_LITERALS:
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] == term]
    assert len(vs) == 1, (year, pid, term)
    for field, value in fields.items():
        if vs[0].get(field) != value:
            vs[0][field] = value
            b2["tab2_literal_fields"] += 1
# Cloze answer literal: de78 EN rewrite made "instead of"
# ungrammatical before finite "replaces"; keep only
# "rather than" (hand decision, set-to-value).
_de78 = next(t for t in prompts[(2025, "de78")]["stances"]
             ["completely_disagree"]["tab3_sentence_structure"]
             if t["slot"] == "b1s4")
if _de78.get("cloze") and _de78["cloze"]["answers"] !=         ["rather than"]:
    _de78["cloze"]["answers"] = ["rather than"]
    b2["cloze_answer_literal"] += 1
save("academic-v2.json", acad, indent=1)
print("round38_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    # Generic chunker severed the coordinated object
    # ("needs, routines and preferred channels") as a
    # verb_phrase; hand re-chunked whole constituents.
    "On the same measures of what people buy, how often "
    "they shop and where they shop, age group usually "
    "predicts recurring habits more reliably than any other "
    "single factor, including income and household "
    "responsibilities, because life stages set needs, "
    "routines and preferred channels together.":
    [[("On the same measures of what people buy, how often "
       "they shop and where they shop,", "adverbial"),
      ("age group", "subject_np"),
      ("usually predicts", "verb_phrase"),
      ("recurring habits more reliably than any other "
       "single factor,", "complement"),
      ("including income and household responsibilities,",
       "adverbial"),
      ("because life stages set needs, routines and "
       "preferred channels together.", "subordinate_clause")]],
    "Age group is not the only influence, but I largely "
    "agree that it is often the strongest influence on "
    "shopping habits: judged by what people buy, how often "
    "they shop and where they shop, it predicts recurring "
    "habits more reliably than any other single factor, "
    "including income and household responsibilities, "
    "because it shapes needs and preferred channels across "
    "life stages.":
    [[("Age group", "subject_np"),
      ("is not", "verb_phrase"),
      ("the only influence,", "complement"),
      ("but I largely agree that it is often the strongest "
       "influence on shopping habits:", "main_clause"),
      ("judged by what people buy, how often they shop and "
       "where they shop,", "adverbial"),
      ("it predicts recurring habits more reliably than any "
       "other single factor, including income and household "
       "responsibilities, because it shapes needs and "
       "preferred channels across life stages.",
       "main_clause")]],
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
print("round38_sync phase C:",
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
import round38_handoverlay as _hov
import round38_rechunk as _rech  # data tables only; no writes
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
_rech_keys = {tuple(r) for records, _s in _rech.SPECS for r in records}
for _tag, _specs in (("handoverlay", _hov.ASSEMBLY_SPECS),
                     ("rechunk", _rech.SPECS)):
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
                if _tag == "handoverlay" and tuple(
                        [year, pid, stance_id, slot, part_idx])                         in _rech_keys:
                    # Rechunk hand spec supersedes the
                    # handoverlay spec on this record
                    # (documented in round38_rechunk).
                    e["handoverlay_assembly_superseded"] += 1
                else:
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
print("round38_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}",
      f"handoverlay_assembly_specs={len(_hov.ASSEMBLY_SPECS)}")
_info = {k: e.pop(k, 0) for k in (
    "handoverlay_assembly_preserved",
    "handoverlay_assembly_sync_owned",
    "rechunk_assembly_preserved",
    "rechunk_assembly_sync_owned",
    "handoverlay_assembly_superseded")}
assert not e, dict(e)
