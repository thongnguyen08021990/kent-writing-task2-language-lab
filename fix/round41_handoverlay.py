#!/usr/bin/env python3
"""Round-41 HAND-EDIT overlay fixer (academic-v2.json only).

Base 024cf8886ffaa64091d131f63767f86181543bfd, branch
fix/language-lab-academic-v2. Owns ONLY academic-v2.json plus
this script. No source/JS/check edits, no commit/push.
Owner rule: scans only nominate candidates; every final change
below is hand-written per record (duplicate sentences across
stances share one hand spec with every record key listed).
Idempotent set-to-value edits.

Scope:
(1) Tab1 quantifier drift. Named: 2026 de5 paraphrase 1 turned
    quantifier most (= majority of urgent global problems)
    into superlative most pressing; 2026 de44 paraphrase 2
    dropped some, widening the claim to people in general.
    Corpus scan (question quantifier absent from paraphrase /
    added absolute / superlative-most): 122 candidates,
    72 after removing some->sometimes/argued/disagree
    attribution equivalents, all hand-read. Confirmed extra
    drift hand-fixed: 2025 de83#2 some dropped (same shape
    as de44); 2026 de34#2 many dropped and alternative-energy
    users narrowed to fossil-fuel-reliant countries; 2026
    de93#2 many companies/organisations holder dropped;
    2026 de98#2 in many countries dropped (universalised);
    2026 de116#2 most important thing about being rich
    widened to wealth matters above all. Rest hand-read as
    equivalents (confined/restricted=only, whole/entirely=
    all, each=every, bulk=most, best=most effective,
    widely valued=many, much of the world=many parts,
    common=many adults, more common=more employees).
(2) Label mirrors carrying the full verdict independently:
    2026 de58 view_a_stronger label said only "more practical
    for most daily needs" while position verdict is printed
    books no longer needed; 2026 de129 default label named
    only causes while position verdict is disadvantages
    outweigh. Source slice fixes source side; integrator
    syncs mirrors after.
(3) Tab3 D overlay-owned (~/workspace/.r35d/findings.md):
    severed rechunks #44 2026/de31 intro1 (police | or
    military forces coordination cut, x3 stances, plus the
    same cut in view_b conclusion) and #57 2026/de87
    b2_six_p_branch (object + coordinated VP merged as
    complement, x2 stances); cloze #43 2026/de31 b1s2 span
    rather than gains accepted variant instead of (overlay
    owns cloze answers; span/anchor unchanged).
    Corpus scans, hand-read: (A) chunk starting or/and +
    short NP segment, role != verb_phrase: 62 unique
    sentences hand-read; severed coordination cuts confirmed
    and rechunked below (de22/de35/de37-2025, de84-2025 x3,
    de111-2025 intro+conclusion, de1/de42/de44/de82/de124/
    de123-2026); rest are coordinated clause/VP chunks with
    finite verbs. (B) complement = object + and/but + verb:
    39 records / 27 unique sentences hand-read; true
    object+coordinated-VP merges rechunked below (de1/de4/
    de63-2025, de95/de124/de138/de151-2026); rest are NP
    coordination, relative-clause verbs, or help/learn +
    bare-infinitive complements (true constituents).
(4) Tab2 C minors: ~/workspace/.r35c/findings.md does not
    exist at handover (only sample chunks inside repo
    .r35c/); own corpus scan for clear gloss/example calques
    hand-read and hand-fixed 6 records (overall well-being
    phuc loi, targeted support adult learners, adult
    illiteracy gloss narrower than low-literacy sense,
    targeted funding/assessment rendered co muc tieu,
    bridge social divides bac cau). 0 blocking claimed.
(5) E cues de20-2025 "will interpret a decision" / de119-2026
    fragment cue: no cue field exists anywhere in overlay
    (grep '"cue' = 0); alt-route cues are source-owned, not
    fixed here. Integrator/source slice to fix.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------- Tab1
# (year, id, paraphrase_index_1based, {field: value})
TAB1_EDITS = [
 # de5-2026 named: most = quantifier, not superlative
 (2026, 'de5', 1, {
  'en': 'It is argued that most urgent problems of a global '
        'scale can be resolved only if countries cooperate '
        'internationally.',
  'vi': 'Có lập luận cho rằng phần lớn vấn đề cấp bách ở quy '
        'mô toàn cầu chỉ có thể được giải quyết nếu các nước '
        'hợp tác quốc tế.',
  'note': 'Most là lượng từ (phần lớn vấn đề), không phải so '
          'sánh nhất most pressing; only if giữ only be '
          'solved through.'}),
 # de44-2026 named: restore some, do not widen to all people
 (2026, 'de44', 2, {
  'en': 'It is claimed by some people that they are not '
        'influenced by advertising when shopping, even if '
        'they find adverts entertaining or irritating.',
  'vi': 'Một số người cho rằng họ không bị quảng cáo ảnh '
        'hưởng khi mua sắm, ngay cả khi họ thấy quảng cáo '
        'thú vị hoặc gây khó chịu.',
  'note': 'Giữ some people: khẳng định chỉ của một số người, '
          'không mở rộng thành con người nói chung.'}),
 # de83-2025 scan: same some-drop shape as de44
 (2025, 'de83', 2, {
  'en': 'Advertisements may amuse or annoy some people who '
        'nevertheless insist that such messages do not sway '
        'what they buy.',
  'vi': 'Quảng cáo có thể làm một số người thích thú hoặc '
        'khó chịu, nhưng họ vẫn khẳng định những thông điệp '
        'đó không tác động đến việc họ mua gì.',
  'note': 'Giữ some people; sway what they buy thay influence '
          'purchasing decisions, nevertheless giữ tương '
          'phản.'}),
 # de34-2026 scan: restore many/some contrast
 (2026, 'de34', 2, {
  'en': 'Although many countries still rely on fossil fuels, '
        'some are increasingly turning to alternative energy '
        'such as solar and wind power.',
  'vi': 'Mặc dù nhiều quốc gia vẫn phụ thuộc nhiên liệu hóa '
        'thạch, một số nước ngày càng chuyển sang năng lượng '
        'thay thế như điện mặt trời và điện gió.',
  'note': 'Giữ tương phản many/some của đề; không thu hẹp '
          'nhóm dùng năng lượng thay thế thành chỉ các nước '
          'còn phụ thuộc nhiên liệu hóa thạch.'}),
 # de93-2026 scan: restore many companies/organisations
 (2026, 'de93', 2, {
  'en': 'Many companies and organisations now store personal '
        'data digitally, and the question is whether the '
        'benefits of doing so outweigh the risks.',
  'vi': 'Nhiều công ty và tổ chức nay lưu dữ liệu cá nhân '
        'dạng số, và câu hỏi là liệu lợi ích của việc đó có '
        'lớn hơn rủi ro hay không.',
  'note': 'Giữ chủ thể many companies and organisations; '
          'outweigh giữ yêu cầu cân lợi ích với rủi ro.'}),
 # de98-2026 scan: restore in many countries scope
 (2026, 'de98', 2, {
  'en': 'In many countries, the question is whether the '
        'replacement of traditional foods by international '
        'fast foods harms families and society.',
  'vi': 'Ở nhiều quốc gia, vấn đề là liệu việc đồ ăn nhanh '
        'quốc tế thay thế món ăn truyền thống có gây hại gia '
        'đình và xã hội hay không.',
  'note': 'Giữ phạm vi in many countries, không phổ quát hóa; '
          'replacement nhấn quá trình thay thế thường xuyên.'}),
 # de116-2026 scan: superlative is about being rich, not all
 (2026, 'de116', 2, {
  'en': 'The greatest value of being rich, it is argued, '
        'lies in the opportunity it gives a person to help '
        'other people.',
  'vi': 'Giá trị lớn nhất của sự giàu có, theo lập luận này, '
        'nằm ở cơ hội nó đem lại để một người giúp đỡ người '
        'khác.',
  'note': 'Most important thing about being rich là xếp hạng '
          'trong phạm vi sự giàu có, không phải wealth matters '
          'above all nói chung.'}),
]

# ------------------------------------------------- Label mirrors
# (year, id, stance, label) full verdict carried in label
LABEL_EDITS = [
 (2026, 'de58', 'view_a_stronger',
  'Quan điểm A mạnh hơn: sách in không còn cần thiết trong '
  'kỷ nguyên số vì văn bản lưu điện tử, truy cập thuận tiện '
  'và chi phí phân phối thấp hơn'),
 (2026, 'de129', 'default',
  'Nguyên nhân các nơi ngày càng giống nhau; bất lợi lớn '
  'hơn lợi ích nhìn chung'),
]

# ---------------------------------------------------------- Tab2
# (year, id, term, {field: value}); matched by term.
TAB2_EDITS = [
 (2026, 'de9', 'overall well-being',
  {'vi': 'sức khỏe và hạnh phúc tổng thể',
   'example_vi': 'Sức khỏe và hạnh phúc tổng thể phụ thuộc '
                 'sức khỏe thể chất, sự bảo đảm và thời gian '
                 'rảnh.'}),
 (2026, 'de43', 'targeted support',
  {'example_vi': 'Hỗ trợ đúng nhóm đối tượng có thể tới được '
                 'người học là người lớn.'}),
 (2026, 'de43', 'adult illiteracy',
  {'vi': 'tình trạng mù chữ hoặc đọc viết rất kém ở người lớn',
   'example_vi': 'Tình trạng mù chữ hoặc đọc viết rất kém ở '
                 'người lớn hạn chế công việc và sự độc lập '
                 'hằng ngày.'}),
 (2025, 'de67', 'endangered',
  {'example_vi': 'Loài có nguy cơ tuyệt chủng cần tài trợ '
                 'đúng đối tượng.'}),
 (2026, 'de74', 'limited resources',
  {'example_vi': 'Đánh giá đúng đối tượng dùng nguồn lực hạn '
                 'chế hiệu quả hơn.'}),
 (2025, 'de44', 'social divides',
  {'example_vi': 'Thể thao có thể thu hẹp chia rẽ xã hội.'}),
]

# --------------------------------------------------------- Cloze
# (year, id, stance, slot, accepted answers set-to-value)
CLOZE_EDITS = [
 (2026, 'de31', 'view_b_stronger', 'b1s2',
  ['rather than', 'instead of']),
]

# ------------------------------------------------------ Assembly
# Full hand rechunks: (records, chunk_specs); records are
# [year, id, stance, slot, part_idx], chunk_specs [role, text].
# Joins asserted byte-exact against the original sentence part.
# Movable groups whose chunk text survives are remapped by text.
ASSEMBLY_SPECS = [
 # --- named D #44: de31 intro1 coordination cut (x3 stances)
 [[[2026, 'de31', 'integrated', 'intro1', 0],
   [2026, 'de31', 'view_a_stronger', 'intro1', 0],
   [2026, 'de31', 'view_b_stronger', 'intro1', 0]],
  [['subject_np', 'People'],
   ['verb_phrase', 'have'],
   ['complement',
    "different views about whether women should play an "
    "equal role to men in a country's police or military "
    "forces,"],
   ['subordinate_clause',
    'or whether they are unsuitable for such jobs.']]],
 # same cut in de31 view_b conclusion
 [[[2026, 'de31', 'view_b_stronger', 'conclusion', 0]],
  [['subject_np', 'On balance, the second view'],
   ['verb_phrase', 'is stronger:'],
   ['main_clause',
    "women are unsuitable for an equal role in a country's "
    "police or military forces,"],
   ['subordinate_clause',
    'because that role demands unpredictable, sustained '
    'physical performance from every member,'],
   ['concession_clause',
    'even though many individual duties depend on judgement '
    'and technical skill.']]],
 # --- named D #57: de87 object + coordinated VP (x2 stances)
 [[[2026, 'de87', 'largely_agree', 'b2_six_p_branch', 0],
   [2026, 'de87', 'largely_disagree', 'b1_six_p_branch', 0]],
  [['subject_np', 'A report'],
   ['verb_phrase', 'may omit'],
   ['complement', "a victim's name"],
   ['verb_phrase',
    'but still publish their age, occupation and the street '
    'where they live.']]],
 # --- scan A: severed coordination cuts
 [[[2025, 'de22', 'view_a_stronger', 'b2s4', 0]],
  [['subject_np',
    'Treating repeated theft or fraud as a minor matter,'],
   ['adverbial', 'by contrast,'],
   ['verb_phrase',
    'would leave victims to absorb the cumulative loss'],
   ['concession_clause',
    'while the same offender remained free to target them '
    'again.']]],
 [[[2025, 'de35', 'completely_agree', 'b2s5', 0]],
  [['linker', 'For instance,'],
   ['subject_np', 'a ceremony'],
   ['relative_clause',
    'shortened and repeated daily for tour groups'],
   ['verb_phrase', 'no longer follows'],
   ['complement',
    'the calendar or meaning it had for residents.']]],
 [[[2025, 'de37', 'disagree', 'b2s4', 0]],
  [['subject_np', 'Appropriate rehabilitation'],
   ['verb_phrase', 'helps'],
   ['complement',
    'young people practise lawful behaviour and establish '
    'education or employment plans'],
   ['adverbial',
    'rather than only serving a penalty and returning to '
    'the same circumstances.']]],
 [[[2025, 'de84', 'largely_agree', 'b1s4', 0],
   [2025, 'de84', 'largely_disagree', 'b2s4', 0],
   [2025, 'de84', 'completely_agree', 'b1s4', 0]],
  [['subject_np', 'A compulsory school course'],
   ['verb_phrase', 'may conflict'],
   ['prepositional_phrase',
    'with the different financial values and practices '
    'taught at home.']]],
 [[[2025, 'de111', 'default', 'intro2', 0]],
  [['subject_np', 'The main problems'],
   ['verb_phrase', 'are'],
   ['complement',
    'excessive workloads and pressures outside work,'],
   ['main_clause', 'and both need practical solutions.']]],
 [[[2025, 'de111', 'default', 'conclusion', 0]],
  [['linker', 'In conclusion,'],
   ['subject_np', 'work-life balance'],
   ['verb_phrase', 'is'],
   ['complement',
    'blocked by both excessive workloads and pressures '
    'outside work,'],
   ['main_clause',
    'so solutions must limit working time and support '
    'family life.']]],
 [[[2026, 'de1', 'default', 'b2s1', 0]],
  [['subject_np', 'This'],
   ['verb_phrase', 'is'],
   ['complement', 'mainly a negative development'],
   ['subordinate_clause',
    'because handwriting still supports fine motor skills '
    'and some forms of learning.']]],
 [[[2026, 'de42', 'default', 'b1_six_p_result', 0]],
  [['subject_np', 'Comparing several entries'],
   ['verb_phrase', 'can reveal'],
   ['complement', 'which dates and places belong together'],
   ['adverbial',
    'without requiring a trip to every archive.']]],
 [[[2026, 'de44', 'completely_disagree', 'b2s1', 0]],
  [['subject_np', 'Advertising'],
   ['verb_phrase', 'can also influence'],
   ['complement', 'the associations and criteria people use'],
   ['subordinate_clause', 'when they judge a product.']]],
 [[[2026, 'de82', 'largely_agree', 'conclusion', 1]],
  [['subject_np',
    'Shorter journeys and viable alternatives to driving'],
   ['verb_phrase', 'address'],
   ['complement',
    'more of the problem than road building, '
    'route-by-route improvements or services added to '
    'dispersed settlements.']]],
 [[[2026, 'de124', 'default', 'b2s2', 0]],
  [['subject_np',
    'Protected cycle lanes, secure parking and links to '
    'public transport'],
   ['verb_phrase', 'reduce'],
   ['complement',
    'both safety concerns and the practical limits of '
    'cycling.']]],
 [[[2026, 'de123', 'advantages_outweigh',
    'b1_six_p_result', 0],
   [2026, 'de123', 'disadvantages_outweigh',
    'b2_six_p_result', 0]],
  [['subject_np', 'Children'],
   ['verb_phrase', 'may then have'],
   ['complement',
    'fewer chances to see adults caring for older relatives '
    'or helping with a shared task.']]],
 # --- scan B: complement merging object + coordinated VP
 [[[2025, 'de1', 'view_b_stronger', 'conclusion', 0]],
  [['linker', 'On balance,'],
   ['subject_np', 'making it a separate subject'],
   ['verb_phrase', 'may consume'],
   ['complement', 'scarce curriculum time'],
   ['verb_phrase',
    'and distract from core academic priorities,'],
   ['concession_clause',
    "even though international news can broaden students' "
    "awareness."]]],
 [[[2025, 'de4', 'integrated', 'conclusion', 0]],
  [['subject_np', 'Corporate sponsorship'],
   ['verb_phrase', 'can fund'],
   ['complement', 'sport'],
   ['verb_phrase', 'but also distort sporting priorities,'],
   ['main_clause',
    'so it is most acceptable under rules that protect '
    'integrity and limit excessive commercial influence.']]],
 [[[2025, 'de63', 'view_a_stronger', 'b2s2', 0],
   [2025, 'de63', 'view_b_stronger', 'b1s2', 0],
   [2025, 'de63', 'integrated', 'b1s2', 0]],
  [['subject_np',
    'Exposure to violent, aggressive, or inappropriate '
    'content'],
   ['verb_phrase', 'can normalise'],
   ['complement', 'harmful behaviour'],
   ['verb_phrase',
    "and distort children's moral development."]]],
 [[[2026, 'de95', 'largely_agree', 'b2_six_p_detail', 0],
   [2026, 'de95', 'largely_disagree', 'b1_six_p_detail', 0]],
  [['subject_np', 'A customer comparing headline prices'],
   ['verb_phrase', 'may choose'],
   ['complement', 'that provider'],
   ['verb_phrase',
    'and spend time entering details before seeing the '
    'true cost.']]],
 [[[2026, 'de124', 'default', 'b1_six_p_branch', 0]],
  [['subject_np', 'A cyclist'],
   ['verb_phrase', 'may have'],
   ['complement',
    'a protected lane for most of a journey'],
   ['verb_phrase',
    'but still need to cross a busy junction where the '
    'lane ends.']]],
 [[[2026, 'de138', 'integrated', 'intro2', 0]],
  [['subject_np', 'Schools'],
   ['verb_phrase', 'should protect'],
   ['complement', 'core subjects'],
   ['verb_phrase', 'and still build global awareness,'],
   ['main_clause',
    'so I favour a regular international-news strand '
    'embedded within existing lessons'],
   ['adverbial', 'rather than a separate subject.']]],
 [[[2026, 'de151', 'view_b_stronger', 'b2_six_p_detail', 0],
   [2026, 'de151', 'integrated', 'b2_six_p_detail', 0],
   [2026, 'de151', 'view_a_stronger', 'b1_six_p_detail', 0]],
  [['subject_np', 'A supervisor'],
   ['verb_phrase', 'can record'],
   ['complement', 'attendance'],
   ['verb_phrase',
    'and report whether the assigned work has been '
    'completed.']]],
]


def exact_term_in(term, text):
    return re.search(
        r"(?<![A-Za-z’'])" + re.escape(term)
        + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}
    counts_before = dict(d["counts"])

    changed = 0
    for year, pid, idx, fields in TAB1_EDITS:
        para = prompts[(year, pid)]["tab1_paraphrase"][
            "paraphrases"][idx - 1]
        for field, value in fields.items():
            if para[field] != value:
                changed += 1
            para[field] = value
    report["tab1_edits"] = len(TAB1_EDITS)
    report["tab1_fields_changed"] = changed

    changed = 0
    for year, pid, stance, label in LABEL_EDITS:
        st = prompts[(year, pid)]["stances"][stance]
        if st["label"] != label:
            changed += 1
        st["label"] = label
    report["label_edits"] = len(LABEL_EDITS)
    report["label_fields_changed"] = changed

    changed = 0
    for year, pid, term, fields in TAB2_EDITS:
        vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
              if v["term"] == term]
        assert len(vs) == 1, (year, pid, term, len(vs))
        for field, value in fields.items():
            if vs[0][field] != value:
                changed += 1
            vs[0][field] = value
    report["tab2_edits"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = changed
    missing = [(p["year"], p["id"], v["term"])
               for p in d["prompts"]
               for v in p["tab2_vocabulary"]
               if not exact_term_in(v["term"], v["example_en"])]
    assert not missing, missing
    report["tab2_example_exact_term_missing"] = len(missing)
    att = Counter(v["usage_kind"] for p in d["prompts"]
                  for v in p["tab2_vocabulary"])
    report["tab2_attestation_after"] = dict(att)

    def tab3_rec(year, pid, stance, slot):
        recs = [t for t in prompts[(year, pid)]["stances"][
            stance]["tab3_sentence_structure"]
            if t["slot"] == slot]
        assert len(recs) == 1, (year, pid, stance, slot,
                                len(recs))
        return recs[0]

    changed = 0
    for year, pid, stance, slot, answers in CLOZE_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        assert rec["cloze"] is not None
        span = rec["cloze"]["span"]
        assert rec["example_en"][span["start"]:span["end"]] \
            == span["text"] == answers[0]
        if rec["cloze"]["answers"] != answers:
            changed += 1
        rec["cloze"]["answers"] = answers
    report["cloze_edits"] = len(CLOZE_EDITS)
    report["cloze_fields_changed"] = changed

    n_asm = 0
    movable_kept = 0
    movable_dropped = 0
    for records, chunk_specs in ASSEMBLY_SPECS:
        for year, pid, stance, slot, part_idx in records:
            rec = tab3_rec(year, pid, stance, slot)
            assembly = rec["assembly"]
            parts = assembly if isinstance(assembly, list) \
                else [assembly]
            assert part_idx < len(parts), (year, pid, stance,
                                           slot)
            old = parts[part_idx]
            chunks = [{"id": f"c{i + 1}", "role": role,
                       "text": text}
                      for i, (role, text)
                      in enumerate(chunk_specs)]
            assert 3 <= len(chunks) <= 6, (year, pid, slot,
                                           len(chunks))
            if old["chunks"] == chunks:
                continue
            old_join = " ".join(c["text"]
                                for c in old["chunks"])
            joined = " ".join(c["text"] for c in chunks)
            assert joined == old_join, (year, pid, stance,
                                        slot, joined, old_join)
            text_to_id = {c["text"]: c["id"] for c in chunks}
            old_id_to_text = {c["id"]: c["text"]
                              for c in old["chunks"]}
            movable_groups = []
            movable_ids = []
            for group in old.get("movable", []):
                if all(old_id_to_text[i] in text_to_id
                       for i in group["ids"]):
                    new_ids = [text_to_id[old_id_to_text[i]]
                               for i in group["ids"]]
                    variants = {}
                    for old_id, new_id in zip(group["ids"],
                                              new_ids):
                        if old_id in group.get("variants",
                                               {}):
                            variants[new_id] = \
                                group["variants"][old_id]
                    movable_groups.append(
                        {"ids": new_ids,
                         "variants": variants})
                    movable_ids.extend(new_ids)
                    movable_kept += 1
                else:
                    movable_dropped += 1
            fixed = [c["id"] for c in chunks
                     if c["id"] not in movable_ids]
            precedence = [[fixed[i], fixed[i + 1]]
                          for i in range(len(fixed) - 1)]
            parts[part_idx] = {"chunks": chunks,
                               "precedence": precedence,
                               "movable": movable_groups,
                               "equivalent":
                                   old.get("equivalent", [])}
            rec["assembly"] = parts if isinstance(assembly,
                                                  list) \
                else parts[0]
            n_asm += 1
    report["assembly_specs"] = len(ASSEMBLY_SPECS)
    report["assembly_records_total"] = sum(
        len(r) for r, _ in ASSEMBLY_SPECS)
    report["assembly_parts_rechunked"] = n_asm
    report["assembly_movable_groups_kept"] = movable_kept
    report["assembly_movable_groups_dropped"] = \
        movable_dropped

    join_bad = []
    n_records = 0
    n_parts = 0
    for p in d["prompts"]:
        for stance, s in p["stances"].items():
            for t in s["tab3_sentence_structure"]:
                n_records += 1
                parts = t["assembly"] if isinstance(
                    t["assembly"], list) else [t["assembly"]]
                n_parts += len(parts)
                joined = " ".join(
                    " ".join(c["text"] for c in part["chunks"])
                    for part in parts)
                if joined != t["example_en"]:
                    join_bad.append((p["year"], p["id"],
                                     stance, t["slot"]))
    report["assembly_join_mismatch_corpus"] = len(join_bad)
    assert not join_bad, join_bad[:10]

    recount = {
        "prompts": len(d["prompts"]),
        "vocab_items": sum(len(p["tab2_vocabulary"])
                           for p in d["prompts"]),
        "paraphrases": sum(
            len(p["tab1_paraphrase"]["paraphrases"])
            for p in d["prompts"]),
        "cloze": sum(1 for p in d["prompts"]
                     for s in p["stances"].values()
                     for t in s["tab3_sentence_structure"]
                     if t.get("cloze")),
        "assembly_records": n_records,
        "assembly_parts": n_parts,
    }
    report["counts_stored"] = counts_before
    report["counts_recount"] = recount
    assert recount == counts_before, (recount, counts_before)

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
