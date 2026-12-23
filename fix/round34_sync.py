#!/usr/bin/env python3
"""Round-34 integrator-prep sync: overlay (academic-v2.json) from source.

Pipeline: round34_hand2025 -> round34_hand2026 ->
round34_handoverlay -> round34_sync -> (final integrator:
node check.js -> node qa/ui-qa.mjs).  Base 475352d (round 33
pushed), Owner confirmed, hand-edit order: rules scan
candidates only, final content hand-written per record in the
three hand scripts plus the literal mirrors in phase M below.
This sync is MECHANICAL ONLY apart from those mirrors: it
generates no learner content.  It copies source hand edits
into the overlay, re-anchors or honestly nulls cloze spans the
EN edits removed, re-chunks assemblies whose EN changed with
the round-24 constrained chunker (join byte-exact), and
verifies.  No commit/push/merge/deploy here; round 34 stays
uncommitted until the final integrator.

Fixer inputs integrated here: hand2025 (544 changes / 326
records), hand2026+handwriting (309 fields / 187 paths),
handoverlay (tab2 97 edits, tab1 8, tab4 de59 x2, de112
formula, de151 cloze retarget, 121 assembly rechunks).
Parallel JS worker owns language-lab.js/check.js; count pins
there (attestation, movable alt orders, cloze variants) are
for the final integrator to refresh from the counts printed
here -- attestation honestly moves 2568/672 -> 2561/679
(8 terms lose in_sentence: 2026 de40 safety net / occupational
pension saving / basic needs / sustainable system, de42
unverified records and de129 standardised designs renamed by
handoverlay itself, de87 undue prominence, de99 first-hand
reassurance; 1 gains it: 2025 de83 amusing).  Final
integrator: check.js pins the post-sync 2561/679, and
round34_handoverlay.py accepts both legitimate pipeline
positions (pre-sync 2568/672 from the 475352d base, post-sync
2561/679 on a synced-tree rerun), so the full pipeline is
reproducible from the base and idempotent on the synced tree.

Phases:
M. Hand-written mirrors (literal set-to-value, no generation):
   de59 largely_disagree b1s3 + completely_disagree conclusion
   source VI/idea mirror the handoverlay Tab4 edits (drop the
   "van ban viet kho khan" sense; conclusion no longer
   duplicates the stance sentence) so the Tab4 rebuild does
   not revert them; de112 largely_agree b1s3 source structure
   mirrors the overlay merged-slot formula so "innovation" is
   not truncated by slot alignment; de71 whole-prompt scan:
   every record whose EN has discourag* but whose VI/idea
   rendered it "han che" (restrict sense) is hand-fixed to the
   kem-hap-dan sense in source VI/idea (14 unique EN, 19
   records incl. alt routes; restrict/restriction records
   keep "han che"), plus overlay tab1 P2 VI + analysis, tab2
   example_vi x2, stance labels/positions and the source
   route label carrying the same fault.
A. Verified divergence recount after mirrors: profiles/
   branches (2025 289/1442, 2026 339/1380), slot-source
   mismatches by field before sync (214 first run, 0 rerun;
   en 46, vi 77, idea 72, structure 49, title 1, words 178),
   cue total over source + handwriting (25,842 = 12,083 +
   13,759).
B. Shared sync (round23_sync, as round24-33 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored (6) or
   nulled honestly (9: span removed by the hand rewrite, no
   replacement exercise generated), tab4 chains rebuilt from
   slot VI (38), stance position verbatim quotes updated (9),
   Tab2 usage_kind attestation recomputed word-boundary
   against synced ENs (2561/679).  Overlay-owned Tab1/Tab2
   hand edits, the de151 cloze retarget, the de112 formula
   and the 121 hand assembly rechunks are preserved (their
   ENs did not change; verified in phase D).
B2. The overlay-owned 2026 de51 prompt title (round31_overlay
   TITLE_EDITS) is restored after the shared sync reverts it
   to the source title, and the de71 overlay mirrors are
   re-asserted, so the output is stable across reruns.
C. Assembly exact for EN-changed overlay slots (46 records):
   any tab3 assembly whose per-sentence join no longer equals
   the synced example_en is re-chunked with the round24
   constrained chunker, movable texts preserved where they
   survive, join byte-exact.  Eleven sentences the generic
   chunker severs (de32 and-can-expand coordination, de42
   believe-it-is complement + maintain-that subject, de50
   in-an-age-when subject, de70 some-argue parenthetical,
   de83 influence-what complement, de99 living-away-from-home
   subject, de40 x2 because-coordination, de87 even-when
   split + how-a-crime-was-committed subject) carry exact
   hand re-chunk specs below (16 records), as in rounds
   27-33; no learner content is generated either way.  The
   final integrator added six more exact hand re-chunks (11
   records) for the JS finisher's FE-incomplete class, where
   the generic chunker had severed the subject NP head into
   the verb_phrase chunk (2025 de20 listens-to-staff|concerns
   x3, de33 learned-to-repeat|approved opinions, de38
   enforces-its-speed|limits x3, de70 for-a-secure|home may,
   de86 low-income|family can + family removes x2); the hand
   chunks close the subject NP before the main verb phrase so
   medial for example/for instance is natural.  A
   corpus scan then asserts every assembly join matches its
   example_en exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt
   question diffs (prompt title diffs == 1: overlay-owned
   de51), slot-source mismatches, tab3 sync mismatches, tab4
   chains vs rebuilt chains, cloze spans not exact at their
   offsets, attestation mismatches (2561/679), assembly join
   mismatches, handoverlay tab1/tab2/assembly hand edits not
   preserved byte-exact.

Idempotent: every write is set-to-value; a second run reports
zero mirror changes, zero divergence in A, zero net change in
B/B2 and zero re-chunks in C.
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


# ---------------------------------------------------------- phase M
# Hand-written mirrors, keyed by exact EN (source 2025).  Every
# string below was written per record; nothing is generated.
SRC_EDITS=[
 ("de59","By combining images, sound, and narrative, films can spark greater public interest in history than dry written texts.",
  {"vi":"Bằng cách kết hợp hình ảnh, âm thanh và tự sự, phim có thể khơi dậy sự quan tâm của công chúng đối với lịch sử nhiều hơn so với việc chỉ đọc tài liệu viết.",
   "idea":"Cơ chế: Bằng cách kết hợp hình ảnh, âm thanh và tự sự, phim có thể khơi dậy sự quan tâm của công chúng đối với lịch sử nhiều hơn so với việc chỉ đọc tài liệu viết"}),
 ("de59","I completely disagree that films and recordings are generally better than written documents for learning about how people lived in the past, because historical understanding depends on source criticism and multiple perspectives rather than audiovisual appeal alone.",
  {"vi":"Tôi phản đối việc coi phim và bản ghi hình nhìn chung tốt hơn tư liệu viết, vì hiểu biết lịch sử phụ thuộc vào kiểm chứng nguồn và so sánh nhiều góc nhìn chứ không chỉ sức hấp dẫn nghe nhìn.",
   "idea":"Khép lập luận: Tôi phản đối việc coi phim và bản ghi hình nhìn chung tốt hơn tư liệu viết, vì hiểu biết lịch sử phụ thuộc vào kiểm chứng nguồn và so sánh nhiều góc nhìn chứ không chỉ sức hấp dẫn nghe nhìn"}),
 ("de112","Strong research skills also support innovation in medicine, energy and technology, which drives national development.",
  {"structure":"[nội dung] research skills also support [nội dung], which drives national development."}),
 ("de71","That asymmetry is why substituting flight discouragement for car restrictions is the fairer order of policy.",
  {"vi":"Sự bất đối xứng đó là lý do thay hạn chế ô tô bằng việc làm cho chuyến bay kém hấp dẫn là thứ tự chính sách công bằng hơn."}),
 ("de71","Sparing such journeys while discouraging discretionary flights targets the emissions people can actually avoid.",
  {"vi":"Tha những hành trình như vậy trong khi làm cho chuyến bay tùy ý kém hấp dẫn nhắm đúng lượng phát thải người ta thực sự tránh được.",
   "idea":"Tha những hành trình như vậy trong khi làm cho chuyến bay tùy ý kém hấp dẫn nhắm đúng lượng phát thải người ta thực sự tránh được (ý chính)"}),
 ("de71","Until alternatives exist, discouraging optional flights is a more workable substitute than restricting the car journeys people are locked into.",
  {"vi":"Cho tới khi có lựa chọn thay thế, làm cho chuyến bay tùy chọn kém hấp dẫn là phép thay thế khả thi hơn hạn chế những hành trình ô tô người ta bị khóa vào."}),
 ("de71","More importantly, discouraging a non-essential flight instead of restricting cars removes some of the largest emissions an individual can produce in a single decision.",
  {"vi":"Quan trọng hơn, làm cho một chuyến bay không thiết yếu kém hấp dẫn thay vì hạn chế ô tô loại bỏ một phần lượng phát thải lớn nhất một cá nhân có thể tạo ra trong một quyết định duy nhất."}),
 ("de71","For example, discouraging a short leisure break reached by long-haul flight, while leaving a nurse's drive to a night shift alone, cuts emissions where choice genuinely exists.",
  {"vi":"Ví dụ, làm cho một kỳ nghỉ ngắn tới bằng chuyến bay đường dài kém hấp dẫn, trong khi để yên việc một y tá lái xe tới ca đêm, cắt phát thải ở nơi thực sự có lựa chọn."}),
 ("de71","On routes served by fast trains, discouraging the flight shifts travellers to a far lower-emission service, something no equivalent policy can do for most car journeys.",
  {"vi":"Trên các tuyến có tàu nhanh, làm cho chuyến bay kém hấp dẫn chuyển người đi sang dịch vụ phát thải thấp hơn nhiều, điều không chính sách tương đương nào làm được cho hầu hết hành trình ô tô."}),
 ("de71","For example, a government could discourage a non-essential long-distance leisure flight where a remote alternative or a less frequent, longer stay is realistic, while recognising that short domestic routes with convenient rail are only the easiest subset to substitute.",
  {"vi":"Ví dụ, chính phủ có thể làm cho một chuyến bay giải trí đường dài không thiết yếu kém hấp dẫn khi lựa chọn từ xa hoặc ở lại lâu hơn, ít chuyến hơn là thực tế, đồng thời thừa nhận tuyến nội địa ngắn có tàu thuận tiện chỉ là tập con dễ thay thế nhất."}),
 ("de71","On routes served by fast and frequent trains, discouraging a short flight can shift travellers to a service that uses less energy per passenger.",
  {"vi":"Trên những tuyến có tàu nhanh và chạy thường xuyên, làm cho chuyến bay ngắn kém hấp dẫn có thể chuyển hành khách sang phương tiện dùng ít năng lượng hơn trên mỗi người.",
   "idea":"Cơ chế: Trên những tuyến có tàu nhanh và chạy thường xuyên, làm cho chuyến bay ngắn kém hấp dẫn có thể chuyển hành khách sang phương tiện dùng ít năng lượng hơn trên mỗi người"}),
 ("de71","However, I largely disagree with discouraging non-essential flights instead of restricting car use, as cars remain a major source of emissions and must also be regulated directly.",
  {"vi":"Tuy nhiên, tôi phần lớn không đồng ý với việc làm cho các chuyến bay không thiết yếu kém hấp dẫn thay vì hạn chế sử dụng ô tô, vì ô tô vẫn là nguồn phát thải lớn và cũng phải được điều tiết trực tiếp.",
   "idea":"Luận điểm chính: Tuy nhiên, tôi phần lớn không đồng ý với việc làm cho các chuyến bay không thiết yếu kém hấp dẫn thay vì hạn chế sử dụng ô tô, vì ô tô vẫn là nguồn phát thải lớn và cũng phải được điều tiết trực tiếp"}),
 ("de71","Because everyday car journeys happen far more often than flights, cutting their emissions reduces the total that discouraging flights instead of restricting cars would leave untouched.",
  {"vi":"Vì chuyến đi ô tô hằng ngày diễn ra thường xuyên hơn nhiều so với chuyến bay, cắt giảm phát thải của chúng giảm tổng lượng mà việc làm cho chuyến bay kém hấp dẫn thay vì hạn chế ô tô sẽ bỏ sót.",
   "idea":"Hệ quả: Vì chuyến đi ô tô hằng ngày diễn ra thường xuyên hơn nhiều so với chuyến bay, cắt giảm phát thải của chúng giảm tổng lượng mà việc làm cho chuyến bay kém hấp dẫn thay vì hạn chế ô tô sẽ bỏ sót"}),
 ("de71","Improved alternatives can reduce emissions from substitutable routes, while discouraging unnecessary long-distance trips addresses the fuel-intensive flights named in the question without eliminating essential long-distance travel.",
  {"vi":"Lựa chọn thay thế tốt hơn có thể giảm khí thải từ tuyến thay thế được, trong khi làm cho chuyến đi đường dài không cần thiết kém hấp dẫn xử lý các chuyến bay tốn nhiên liệu nêu trong đề mà không loại bỏ đi lại đường dài thiết yếu.",
   "idea":"Hệ quả: Lựa chọn thay thế tốt hơn có thể giảm khí thải từ tuyến thay thế được, trong khi làm cho chuyến đi đường dài không cần thiết kém hấp dẫn xử lý các chuyến bay tốn nhiên liệu nêu trong đề mà không loại bỏ đi lại đường dài thiết yếu"}),
 ("de71","A further problem with discouraging flights in place of car regulation is that some air routes have no realistic lower-emission substitute.",
  {"vi":"Một vấn đề nữa của việc làm cho chuyến bay kém hấp dẫn thay cho quản lý ô tô là một số tuyến hàng không không có phương án thay thế phát thải thấp thực sự khả thi.",
   "idea":"Luận điểm chính: Một vấn đề nữa của việc làm cho chuyến bay kém hấp dẫn thay cho quản lý ô tô là một số tuyến hàng không không có phương án thay thế phát thải thấp thực sự khả thi (ý chính)"}),
 ("de71","Even where a flight is discretionary, discouraging it does little to shift demand if the train alternative is too slow or infrequent to be usable.",
  {"vi":"Ngay cả khi chuyến bay chỉ là tùy chọn, việc làm cho chuyến bay ấy kém hấp dẫn khó chuyển được nhu cầu nếu tàu quá chậm hoặc chạy quá ít để sử dụng thuận tiện.",
   "idea":"Cơ chế: Ngay cả khi chuyến bay chỉ là tùy chọn, việc làm cho chuyến bay ấy kém hấp dẫn khó chuyển được nhu cầu nếu tàu quá chậm hoặc chạy quá ít để sử dụng thuận tiện"}),
 ("de71","For instance, a city could discourage holiday flights while allowing an ageing, high-emission car fleet to remain on its streets.",
  {"vi":"Ví dụ, thành phố có thể làm cho chuyến bay du lịch kém hấp dẫn mà vẫn cho đội xe cũ phát thải cao hoạt động trên đường.",
   "idea":"Minh họa: Thành phố có thể làm cho chuyến bay du lịch kém hấp dẫn mà vẫn cho đội xe cũ phát thải cao hoạt động trên đường"}),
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


m_counts = collections.Counter()
_src25 = load("2025.json")
for _de, _en, _fields in SRC_EDITS:
    _matched = 0
    for _path, _r in _records(_src25, _de):
        if _r["en"] == _en:
            _matched += 1
            for _f, _v in _fields.items():
                if _r.get(_f) != _v:
                    _r[_f] = _v
                    m_counts["mirror_source_fields_changed"] += 1
    assert _matched >= 1, (_de, _en)
    m_counts["mirror_source_records_matched"] += _matched
_lab = _src25["de71"]["stances"]["completely_disagree"] \
    ["route_labels"]["body2"]
_route_label = ("Hướng 1 — ngay cả khi chuyến bay chỉ là tùy "
                "chọn, việc làm cho chuyến bay ấy kém hấp dẫn khó "
                "chuyển được nhu cầu nếu tàu quá chậm hoặc chạy "
                "quá ít để sử dụng thuận tiện")
if _lab.get("g7_n11_rail_coverage") != _route_label:
    _lab["g7_n11_rail_coverage"] = _route_label
    m_counts["mirror_source_fields_changed"] += 1
if m_counts["mirror_source_fields_changed"]:
    save("2025.json", _src25, indent=2)


def apply_overlay_mirrors(acad):
    """de71 overlay-owned mirrors; returns fields changed."""
    changed = 0
    p = next(x for x in acad["prompts"]
             if x["year"] == 2025 and x["id"] == "de71")

    def setv(obj, key, val):
        nonlocal changed
        if obj.get(key) != val:
            obj[key] = val
            changed += 1

    setv(p["tab1_paraphrase"]["paraphrases"][1], "vi",
         "Vì bay đường dài tốn nhiên liệu và gây ô nhiễm, có ý "
         "kiến cho rằng làm cho các chuyến bay không cần thiết "
         "kém hấp dẫn tốt hơn hạn chế ô tô.")
    _analysis = ("Mệnh đề là ưu tiên làm cho chuyến bay không "
                 "thiết yếu kém hấp dẫn thay vì hạn chế ô tô; "
                 "lập trường phải nói rõ đồng ý/phản đối phép "
                 "thay thế này.")
    if p["tab1_paraphrase"]["analysis"][0] != _analysis:
        p["tab1_paraphrase"]["analysis"][0] = _analysis
        changed += 1
    for v in p["tab2_vocabulary"]:
        if v["term"] == "non-essential flights":
            setv(v, "example_vi",
                 "Nên làm cho các chuyến bay không thiết yếu "
                 "kém hấp dẫn.")
        if v["term"] == "air travel":
            setv(v, "example_vi",
                 "Nên làm cho việc đi lại bằng đường hàng không "
                 "không thiết yếu kém hấp dẫn.")
    setv(p["stances"]["largely_disagree"], "label",
         "Phần lớn không đồng ý thay hạn chế ô tô bằng việc "
         "làm bay kém hấp dẫn")
    setv(p["stances"]["completely_disagree"], "label",
         "Hoàn toàn không đồng ý làm bay kém hấp dẫn thay ô tô")
    setv(p["stances"]["largely_agree"], "position",
         "Tôi phần lớn đồng ý rằng nên làm cho các chuyến bay "
         "không thiết yếu kém hấp dẫn thay vì hạn chế việc dùng "
         "ô tô, vì một chuyến bay tùy ý dễ từ bỏ hoặc thay thế "
         "hơn những hành trình hằng ngày mà người ta phụ thuộc "
         "vào.")
    setv(p["stances"]["largely_disagree"], "position",
         "Dù thừa nhận đi lại hàng không tác động môi trường "
         "đáng kể, tôi phần lớn không đồng ý làm cho chuyến bay "
         "không thiết yếu kém hấp dẫn thay vì hạn chế dùng ô tô, "
         "vì ô tô vẫn là nguồn khí thải lớn và phải được điều "
         "tiết trực tiếp.")
    return changed


_acad = load("academic-v2.json")
m_counts["mirror_overlay_fields_changed"] = \
    apply_overlay_mirrors(_acad)
if m_counts["mirror_overlay_fields_changed"]:
    save("academic-v2.json", _acad, indent=1)
assert m_counts["mirror_source_fields_changed"] in (0, 39), \
    dict(m_counts)
assert m_counts["mirror_overlay_fields_changed"] in (0, 8), \
    dict(m_counts)
print("round34_sync phase M:",
      json.dumps(dict(sorted(m_counts.items())),
                 ensure_ascii=False))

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
# 4 = final-integrator iteration on the synced tree after the
# hand2026 structure masks for de40/de87/de99 (formula was the EN
# verbatim); from the 475352d base those slots are already inside
# the 214.  Anything else is a real divergence.
assert slot_mismatch_before in (0, 4, 214), dict(counts)
if slot_mismatch_before == 4:
    assert field_mismatch_before == {"structure": 4}, \
        dict(field_mismatch_before)
    assert not en_changed_records, en_changed_records
if slot_mismatch_before == 214:
    assert field_mismatch_before == {
        "en": 46, "vi": 77, "idea": 72, "structure": 49,
        "title": 1, "words": 178}, dict(field_mismatch_before)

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
assert counts["cues_2025"] == 12083, dict(counts)
assert counts["cues_2026"] == 13759, dict(counts)
assert cue_total == 25842, dict(counts)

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
print("round34_sync phase A:",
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
b2["mirror_overlay_reasserted"] = apply_overlay_mirrors(acad)
# Overlay hand edits must survive the sync untouched (spot
# pins: tab2 term changes, de151 cloze retarget, de112
# merged-slot formula, de59 tab4 mirror outcome).
tab2 = {(p["year"], p["id"]): p["tab2_vocabulary"]
        for p in acad["prompts"]}
assert any(v["term"] == "converted into"
           for v in tab2[(2026, "de54")])
assert any(v["term"] == "unverified records"
           for v in tab2[(2026, "de42")])
_de151 = next(t for t in prompts[(2026, "de151")]["stances"]
              ["integrated"]["tab3_sentence_structure"]
              if t["slot"] == "intro2")
assert _de151["cloze"]["span"]["text"] == "accountable"
assert _de151["example_en"][_de151["cloze"]["span"]["start"]:
                            _de151["cloze"]["span"]["end"]] \
    == "accountable"
_de112 = next(t for t in prompts[(2025, "de112")]["stances"]
              ["largely_agree"]["tab3_sentence_structure"]
              if t["slot"] == "b1s3")
assert _de112["formula"] == ("[nội dung] research skills also "
                             "support [nội dung], which drives "
                             "national development.")
_de59 = prompts[(2025, "de59")]["stances"]
assert "khô khan" not in " ".join(
    c for st in _de59.values()
    for c in st["tab4_argument_chain"])
assert _de59["completely_disagree"]["tab4_argument_chain"][-1] \
    .count("Tôi hoàn toàn không đồng ý") == 0
b2["overlay_hand_pins_ok"] = 6
save("academic-v2.json", acad, indent=1)
print("round34_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    # and-can-expand coordination severed into a verb_phrase.
    "I completely disagree that the use by large companies of "
    "sports events to promote their products has a negative "
    "impact on sport, because promotional fees finance sport "
    "and can expand the audience that competitions reach.":
    [[("I", "subject_np"),
      ("completely disagree", "verb_phrase"),
      ("that the use by large companies of sports events to "
       "promote their products has a negative impact on sport,",
       "complement"),
      ("because promotional fees finance sport and can expand "
       "the audience that competitions reach.",
       "subordinate_clause")]],
    # believe + it-is complement swallowed into verb_phrase.
    "While some argue that anyone can develop artistic ability "
    "through dedication and practice, I believe it is an "
    "innate talent that only some people possess: training "
    "can refine that talent, but it cannot create it where it "
    "does not exist.":
    [[("While some argue that anyone can develop artistic "
       "ability through dedication and practice,",
       "concession_clause"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("it is an innate talent that only some people possess:",
       "complement"),
      ("training can refine that talent,", "main_clause"),
      ("but it cannot create it where it does not exist.",
       "main_clause")]],
    # maintain-that swallowed into subject_np.
    "Those who hold the second view maintain that artistic "
    "ability is an innate talent that only some people "
    "possess.":
    [[("Those who hold the second view", "subject_np"),
      ("maintain", "verb_phrase"),
      ("that artistic ability is an innate talent that only "
       "some people possess.", "that_clause")]],
    # In-an-age-when subject severed from its verb.
    "In an age when texts can be kept in electronic form, "
    "some argue that printed books are no longer needed, "
    "whereas others maintain that they still have an "
    "important part to play.":
    [[("In an age when texts can be kept in electronic form,",
       "prepositional_phrase"),
      ("some argue that printed books are no longer needed,",
       "main_clause"),
      ("whereas others maintain that they still have an "
       "important part to play.", "concession_clause")]],
    # some-argue parenthetical swallowed into complement.
    "Because a home is a basic human need, the state should "
    "provide free housing to everyone who cannot afford it, "
    "some argue.":
    [[("Because a home is a basic human need,",
       "subordinate_clause"),
      ("the state", "subject_np"),
      ("should provide", "verb_phrase"),
      ("free housing to everyone who cannot afford it,",
       "complement"),
      ("some argue.", "main_clause")]],
    # influence + what-clause complement severed.
    "While I acknowledge that advertising can make brands "
    "more memorable, I largely agree that finding an "
    "advertisement amusing or annoying does not in itself "
    "influence what people buy.":
    [[("While I acknowledge that advertising can make brands "
       "more memorable,", "concession_clause"),
      ("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that finding an advertisement amusing or annoying "
       "does not in itself influence what people buy.",
       "that_clause")]],
    # living-away-from-home subject severed before outweigh.
    "On balance, the independence and practical skills "
    "gained by living away from home outweigh the extra "
    "financial and emotional pressure.":
    [[("On balance,", "linker"),
      ("the independence and practical skills gained by "
       "living away from home", "subject_np"),
      ("outweigh", "verb_phrase"),
      ("the extra financial and emotional pressure.",
       "complement")]],
    # because-coordination severed into a verb_phrase.
    "Although private saving can add a top-up for extras, I "
    "believe public provision should carry the main "
    "responsibility for retirement income, because many "
    "people cannot accumulate enough during working life and "
    "should not depend on their own savings for essentials.":
    [[("Although private saving can add a top-up for extras,",
       "concession_clause"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("public provision should carry the main responsibility "
       "for retirement income,", "complement"),
      ("because many people cannot accumulate enough during "
       "working life and should not depend on their own "
       "savings for essentials.", "subordinate_clause")]],
    "Although the state should keep a minimal floor against "
    "poverty in old age, I believe individuals should carry "
    "the main responsibility by saving for their own "
    "retirement, because they know the standard of living "
    "they want and can plan for it during working life.":
    [[("Although the state should keep a minimal floor "
       "against poverty in old age,", "concession_clause"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("individuals should carry the main responsibility by "
       "saving for their own retirement,", "complement"),
      ("because they know the standard of living they want "
       "and can plan for it during working life.",
       "subordinate_clause")]],
    # even-when split across chunks.
    "I largely agree that detailed reporting of crimes "
    "should be limited by a binding general rule: newspapers "
    "and television must withhold victim-identifying details "
    "and unverified allegations by default, even when an "
    "editor believes publication would attract readers, and "
    "may report only non-identifying facts that serve a "
    "clear public interest.":
    [[("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that detailed reporting of crimes should be limited "
       "by a binding general rule:", "that_clause"),
      ("newspapers and television must withhold "
       "victim-identifying details and unverified "
       "allegations by default,", "main_clause"),
      ("even when an editor believes publication would "
       "attract readers,", "subordinate_clause"),
      ("and may report only non-identifying facts that serve "
       "a clear public interest.", "main_clause")]],
    # how-a-crime-was-committed subject severed.
    "Admittedly, graphic details about how a crime was "
    "committed can harm victims or prejudice trials, but "
    "safeguards can govern disclosure without withholding "
    "the detail itself: victims can be anonymised, "
    "unverified claims labelled, and those accused given a "
    "chance to respond.":
    [[("Admittedly,", "linker"),
      ("graphic details about how a crime was committed",
       "subject_np"),
      ("can harm", "verb_phrase"),
      ("victims or prejudice trials,", "complement"),
      ("but safeguards can govern disclosure without "
       "withholding the detail itself:", "main_clause"),
      ("victims can be anonymised, unverified claims "
       "labelled, and those accused given a chance to "
       "respond.", "main_clause")]],
    # Final-integrator hand re-chunks (JS finisher FE-incomplete
    # class): the generic chunker severed the subject NP head
    # into the verb_phrase chunk ("enforces its speed|limits",
    # "learned to repeat|approved opinions", "for a secure|home
    # may", "low-income|family can/removes", "listens to
    # staff|concerns"), so a medial for example/for instance
    # after the subject chunk landed inside the NP.  Hand chunks
    # below close the subject NP before the main verb phrase;
    # medial order is then natural ("a town that ... speed
    # limits consistently, for example, can reduce ...").
    "For example, a manager who listens to staff concerns "
    "before redistributing work may identify difficulties that "
    "numerical analysis alone misses.":
    [[("For example,", "linker"),
      ("a manager who listens to staff concerns before "
       "redistributing work", "subject_np"),
      ("may identify", "verb_phrase"),
      ("difficulties that numerical analysis alone misses.",
       "complement")]],
    "For instance, a student who has only learned to repeat "
    "approved opinions may be unable to judge whether an "
    "automated writing tool has produced reliable work.":
    [[("For instance,", "linker"),
      ("a student who has only learned to repeat approved "
       "opinions", "subject_np"),
      ("may be unable to judge", "verb_phrase"),
      ("whether an automated writing tool has produced "
       "reliable work.", "complement")]],
    "For example, a town that redesigns a dangerous junction "
    "and enforces its speed limits consistently can reduce "
    "serious crashes at that junction without changing the "
    "legal driving age.":
    [[("For example,", "linker"),
      ("a town that redesigns a dangerous junction and "
       "enforces its speed limits consistently", "subject_np"),
      ("can reduce", "verb_phrase"),
      ("serious crashes at that junction", "complement"),
      ("without changing the legal driving age.",
       "adverbial")]],
    "For example, a family leaving emergency accommodation "
    "for a secure home may no longer need to change schools "
    "halfway through a term.":
    [[("For example,", "linker"),
      ("a family leaving emergency accommodation for a "
       "secure home", "subject_np"),
      ("may no longer need", "verb_phrase"),
      ("to change schools halfway through a term.",
       "complement")]],
    "For example, covering the full tuition of a qualified "
    "student from a low-income family can remove a major "
    "obstacle to enrolment without requiring a large loan.":
    [[("For example,", "linker"),
      ("covering the full tuition of a qualified student "
       "from a low-income family", "subject_np"),
      ("can remove", "verb_phrase"),
      ("a major obstacle to enrolment", "complement"),
      ("without requiring a large loan.", "adverbial")]],
    "For example, covering the full tuition of a qualified "
    "student from a low-income family removes the fee "
    "barrier to enrolment, although help with living costs "
    "may still be needed.":
    [[("For example,", "linker"),
      ("covering the full tuition of a qualified student "
       "from a low-income family", "subject_np"),
      ("removes", "verb_phrase"),
      ("the fee barrier to enrolment,", "complement"),
      ("although help with living costs may still be needed.",
       "concession_clause")]],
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
assert d_counts["exact_rechunk_records_matched"] == 27, \
    dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
d_counts["multi_records_total"] = multi_records
d_counts["multi_parts_total"] = multi_parts
d_counts["cloze_total"] = cloze_total
d_counts["cloze_null"] = cloze_null
d_counts["movable_groups_total"] = movable_groups
assert assembly_records == 8294, dict(d_counts)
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
print("round34_sync phase C:",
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
# values and all 121 assembly rechunk parts.
import round34_handoverlay as _hov  # data tables only; no writes
for year, pid, idx, fields in _hov.TAB1_EDITS:
    para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
    for field, value in fields.items():
        if para.get(field) != value:
            e["handoverlay_tab1_not_preserved"] += 1
for year, pid, old_term, fields in _hov.TAB2_EDITS:
    new_term = fields.get("term", old_term)
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] == new_term]
    if len(vs) != 1:
        e["handoverlay_tab2_not_preserved"] += 1
        continue
    for field, value in fields.items():
        if vs[0].get(field) != value:
            e["handoverlay_tab2_not_preserved"] += 1
for (year, pid, stance_id, slot, part_idx, movable,
     chunk_specs) in _hov.ASSEMBLY_SPECS:
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    assembly = rec["assembly"]
    parts = assembly if isinstance(assembly, list) else [assembly]
    chunks = [{"id": f"c{i + 1}", "role": role, "text": text}
              for i, (role, text) in enumerate(chunk_specs)]
    movable_groups = []
    if movable:
        midx, initial, final = movable
        cid = f"c{midx}"
        movable_groups = [{"ids": [cid], "variants": {cid: {
            "initial": initial, "final": final}}}]
    fixed = [c["id"] for c in chunks
             if not movable_groups
             or c["id"] != movable_groups[0]["ids"][0]]
    expected = {
        "chunks": chunks,
        "precedence": [[fixed[i], fixed[i + 1]]
                       for i in range(len(fixed) - 1)],
        "movable": movable_groups,
        "equivalent": [],
    }
    if parts[part_idx] != expected:
        e["handoverlay_assembly_not_preserved"] += 1
    if " ".join(c["text"] for c in chunks) != " ".join(
            c["text"] for c in parts[part_idx]["chunks"]):
        e["handoverlay_assembly_join_not_exact"] += 1

assert (att_in, att_exp) == (2561, 679), (att_in, att_exp)
print("round34_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}",
      f"handoverlay_specs={len(_hov.ASSEMBLY_SPECS)}")
assert not e, dict(e)
