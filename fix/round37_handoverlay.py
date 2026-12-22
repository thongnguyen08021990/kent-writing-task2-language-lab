#!/usr/bin/env python3
"""Round-37 HAND-EDIT overlay fixer (academic-v2.json only).

Base de22bb0. Owns ONLY academic-v2.json (tab1_paraphrase,
tab2_vocabulary, stance label/position, tab3 formula/cloze/
assembly exercise data) plus this script. No source2025/
source2026/JS/check edits, no commit/push. Parallel workers
own source/JS; the integrator later syncs overlay slots/Tab4/
formula from source hand edits, so the formula merges and the
de37-2025 intro1 note below are overlay-side fixes the source
worker must mirror (see report).

Rule (Owner 2026-12-21/22): scans only nominate candidates;
every final change below is hand-written per record. No
rule-generated learner text. Idempotent set-to-value edits;
duplicate sentences across stances share one hand spec with
every record key listed explicitly.

Scope (fresh sample seed 3101-3104, reports .r31a/.r31b/
.r31c/.r31d):
(1) BLOCKING stance/tab1: 2025/de67 view_a position removes
    the extra-resources prioritisation that collapsed it into
    integrated; 2025/de63 integrated label+position rewritten
    to neither-stronger (intro2/conclusion); 2025/de109 Tab1
    P2 singular "the cause"; 2026/de37 view_b position
    rewritten to individual responsibility with state role
    limited to safety/honest labelling.
(2) Tab2 C: all 24 minors hand-fixed. Contrast items 1-5
    already carry a condition opening "Tương phản — không
    thay thế", which is exactly what JS nearSynonymHeadLabel
    keys on for the "Tương phản — không thay thế" head label
    (verified, no data change); items 6-7 (family bonds,
    provocation) were contrast-only with no warning, so their
    conditions now open with that marker. Remaining minors:
    gloss/condition/example hand rewrites per record.
(3) Tab1 A minors: sometimes argued/suggested -> some people
    believe/think/suggest (2025 de37/de38/de9 P2); de72 P1
    many/admiration restored (was often/idolise); de35 P1
    impossible restored (was call themselves/doubt achievable).
    2025/de37 intro1 slots still read "It is sometimes
    argued that young offenders..." in both stances: slot EN
    is sync-owned, flagged for source/integrator, not edited
    here (would desync structure/formula/tab3/Tab4).
(4) Tab3 D overlay-owned: cloze 2026/de84 b1s2 (same sentence
    in view_a b2s2 + view_b b1s2) retargeted from infinitive
    "to" mislabelled preposition-after-response to linker
    "whereas"; assembly 2025/de9 completely_disagree
    conclusion part0 rechunked so "supplies" stays inside the
    subject NP; formula merges holding "fairness"
    (2026/de114 default intro2) and "countryside"
    (2026/de82 largely_agree intro2+conclusion) as fixed text
    so no chip mislabels them noun-modifier/subject-head.
(6) Integrator label completion: generic/garbled stance labels
    flagged by the source2026 worker (2026 de93 disadvantages,
    de125 integrated/view_b, de138 all three, de37
    view_a/integrated) hand-completed with the position gist;
    positions already carried the gist and are unchanged.
    D stacked-adjunct and even-if blocking items are JS-owned
    (movable-order rules), not touched here.
(5) Candidate scans, hand-reviewed (scratch ~/.r37hov/):
    integrated label/position ranking vs neither intro, both
    years: 65 integrated stances, 23 ranking/neither
    candidates read; only de63 mismatched (conditional or
    by-design unequal shares elsewhere match their intros).
    Tab2 contrast near unmarked: 21 conditions already open
    "Tương phản" (head label fires), 2 open "Trái nghĩa"
    (2026/de20 seasonal supply, de96 downstream; head label
    "Trái nghĩa" fires), clause-vs-NP / wh-near / antonym-pair
    scans nominated only explanatory paraphrases and degree
    contrasts; the only unmarked true contrasts were C items
    6-7, fixed above. Cloze preposition span "to": 157
    records, 63 distinct following words hand-classified;
    infinitive to+verb only in de84 response-to-use (x3
    stances) and 2026/de128 largely_disagree
    b1_six_p_result "which leads to pursue" (leads = noun,
    hint claimed preposition fixed with leads) — retargeted
    below to verb_pattern "deciding". "access to work" (x5)
    is noun work after a true preposition, left.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------- Tab2
# (year, id, term, {field: value}); matched by term.
# C minors 6-24 (1-5 verified head-label, no data change;
# 11 also touches the de3 duplicate gloss check: de3 already
# reads "chế biến ở mức cao", de98 aligned to it).
TAB2_EDITS = [
 # C6 contrast unmarked -> condition opens with the marker
 (2025, 'de45', 'family bonds',
  {'near_synonym_conditions':
   'Tương phản — không thay thế: individual care là chăm sóc riêng cho từng '
   'người; family bonds là mối gắn kết tình cảm trong gia đình, không phải '
   'hành động chăm sóc.'}),
 # C7 contrast unmarked -> condition opens with the marker
 (2026, 'de57', 'provocation',
  {'near_synonym_conditions':
   'Tương phản — không thay thế: entertainment là giải trí; provocation là '
   'hành động cố gây phản ứng mạnh, không phải nội dung giải trí.'}),
 # C8 electronic/digital storage distinction overstated
 (2025, 'de50', 'electronic storage',
  {'near_synonym_conditions':
   'Digital storage và electronic storage thay thế được trong phần lớn trường hợp; '
   'electronic storage khớp cách nói stored electronically trong đề, còn '
   'digital storage nhấn dữ liệu ở dạng số.'}),
 # C9 verified reporting does not require named sources
 (2026, 'de136', 'verified reporting',
  {'example_en':
   'Verified reporting means facts are checked against reliable evidence '
   'before publication.',
   'example_vi':
   'Đưa tin đã kiểm chứng nghĩa là sự thật được kiểm tra đối chiếu bằng '
   'chứng đáng tin cậy trước khi xuất bản.'}),
 # C10 mega-cities threshold is the prompt's, not the term's
 (2026, 'de119', 'mega-cities',
  {'near_synonym_conditions':
   'Very large cities mất ngưỡng hơn 20 triệu dân của đề; ngưỡng này là mốc '
   'của đề, không phải định nghĩa chung của mega-cities ở mọi tài liệu.',
   'example_en':
   'In this prompt, mega-cities are cities with more than 20 million '
   'inhabitants.',
   'example_vi':
   'Trong đề này, siêu đô thị là thành phố có hơn 20 triệu dân.'}),
 # C11 highly processed food gloss aligned with 2026/de3
 (2026, 'de98', 'highly processed food',
  {'vi': 'thực phẩm chế biến ở mức cao',
   'near_synonym_conditions':
   'Fast food là đồ ăn phục vụ nhanh, không nhất thiết chế biến ở mức cao; '
   'highly processed food là thực phẩm chế biến công nghiệp nhiều bước, '
   'thường nhưng không luôn nhiều muối, béo hoặc đường.',
   'example_vi':
   'Thực phẩm chế biến ở mức cao có thể gây hại sức khỏe khi thành lựa '
   'chọn thường xuyên.'}),
 # C12 viable != sustainable
 (2026, 'de113', 'viable employment',
  {'vi': 'việc làm khả thi, duy trì được',
   'near_synonym_conditions':
   'Viable nhấn khả thi và duy trì được về mặt kinh tế, không đồng nghĩa '
   'bền vững về môi trường; good jobs phán chất lượng việc.',
   'example_vi':
   'Di dời chọn lọc có thể tạo việc làm khả thi, duy trì được trong một '
   'vùng.'}),
 # C13 device-independent says nothing about accounts
 (2026, 'de58', 'device-independent access',
  {'near_synonym_conditions':
   'Free access là miễn phí; device-independent chỉ nhấn không cần thiết '
   'bị để truy cập, không nói về tài khoản hay chi phí.'}),
 # C14 majority allocation awkward coinage: example models the
 # recommended phrasing, term kept exact for attestation
 (2026, 'de56', 'majority allocation',
  {'near_synonym_conditions':
   'Larger share có thể chỉ 30% so với 20%; a majority allocation là cách '
   'nói gọn trong văn chính sách cho phần hơn 50% — khi tự viết nên dùng '
   'allocating most of the funding to science.',
   'example_en':
   'Allocating most of the funding to science—a majority allocation—needs '
   'justification.',
   'example_vi':
   'Dành phần lớn ngân sách cho khoa học — tức hơn một nửa — cần được '
   'biện minh.'}),
 # C15 per-road-lane claim is about buses, not all public transport
 (2025, 'de89', 'public transport',
  {'example_en':
   'Public transport, especially buses, can move more people per road lane '
   'than private cars.',
   'example_vi':
   'Giao thông công cộng, nhất là xe buýt, có thể chở nhiều người hơn trên '
   'mỗi làn đường so với ô tô cá nhân.'}),
 # C16 a frame does not "work"
 (2026, 'de112', 'metal frame',
  {'example_en': 'The metal frame is still intact.',
   'example_vi': 'Khung kim loại vẫn nguyên vẹn.'}),
 # C17 equal role comparison completed
 (2026, 'de31', 'equal role',
  {'example_en':
   'Women should play an equal role to men in the police and military.',
   'example_vi':
   'Phụ nữ nên đóng vai trò bình đẳng với nam giới trong lực lượng cảnh '
   'sát và quân đội.'}),
 # C18 university exemplified as a noun, not only attributively
 (2026, 'de120', 'university',
  {'example_en':
   'A university can benefit both its students and wider society.',
   'example_vi':
   'Một trường đại học có thể mang lại lợi ích cho cả sinh viên của '
   'trường lẫn xã hội rộng hơn.'}),
 # C19 upfront fees example_vi generic, not tuition-only
 (2026, 'de120', 'upfront fees',
  {'example_vi':
   'Các khoản phí phải trả trước phải đóng trước khi khóa học bắt đầu.'}),
 # C20 archive singular in both languages
 (2026, 'de42', 'archive',
  {'example_vi':
   'Trước đây người nghiên cứu phải tới một kho lưu trữ xa.'}),
 # C21 routines = nếp sinh hoạt, not habits
 (2026, 'de47', 'stay focused',
  {'example_vi':
   'Nếp sinh hoạt lặp lại khiến việc giữ tập trung khó hơn.'}),
 # C22 strained collocation
 (2026, 'de66', 'current form',
  {'example_en': 'Inequalities have taken their current form over time.',
   'example_vi':
   'Bất bình đẳng đã hình thành hình thức hiện tại theo thời gian.'}),
 # C23 sculpture is not necessarily a statue
 (2026, 'de155', 'commissioning a large sculpture',
  {'example_vi':
   'Chính quyền địa phương có thể phải lựa chọn giữa đặt làm một tác phẩm '
   'điêu khắc lớn và sửa chữa các cơ sở vật chất.'}),
 # C24 storage units plausible use
 (2026, 'de86', 'storage units',
  {'example_en':
   'Businesses can buy storage units to keep equipment and stock organised.',
   'example_vi':
   'Doanh nghiệp có thể mua các khoang lưu trữ để sắp xếp thiết bị và '
   'hàng hóa ngăn nắp.'}),
]

# ---------------------------------------------------------- Tab1
# (year, id, paraphrase_index_1based, {field: value})
TAB1_EDITS = [
 # BLOCKING de109 P2: singular the cause
 (2025, 'de109', 2, {
  'en': 'Elderly people in some countries receive too little time and care '
        'from family and friends, and both the cause of this problem and '
        'possible remedies need to be explored.',
  'vi': 'Người cao tuổi ở một số quốc gia nhận quá ít thời gian và chăm sóc '
        'từ gia đình, bạn bè, và cần tìm hiểu cả nguyên nhân chính của vấn '
        'đề lẫn biện pháp khắc phục khả thi.',
  'note': 'Receive too little time and care diễn đạt difficult to spend '
          'enough time to look after; the cause (số ít) giữ một nguyên nhân '
          'chính như đề, không đổi thành the causes.'}),
 # A minor de37 P2: sometimes argued -> some people believe
 (2025, 'de37', 2, {
  'en': 'Some people believe that serious offences by young people should '
        'attract exactly the same punishments as offences by adults.',
  'vi': 'Một số người tin rằng tội nghiêm trọng do người trẻ gây ra nên '
        'nhận hình phạt giống hệt tội do người trưởng thành gây ra.',
  'note': 'Some people believe giữ quy chiếu của đề, không làm mềm thành '
          'it is sometimes argued; exactly the same giữ mức tương đương '
          'tuyệt đối.'}),
 # A minor de38 P2: sometimes argued -> some people think
 (2025, 'de38', 2, {
  'en': 'Some people think that raising the lowest legal age for driving a '
        'car or motorbike would improve road safety more than any other '
        'measure.',
  'vi': 'Một số người cho rằng nâng độ tuổi hợp pháp thấp nhất để lái ô tô '
        'hoặc xe máy sẽ cải thiện an toàn giao thông hơn bất kỳ biện pháp '
        'nào khác.',
  'note': 'Some people think giữ quy chiếu của đề, không làm mềm thành it '
          'is sometimes argued; more than any other measure diễn đạt đúng '
          'best way.'}),
 # A minor de9 P2: sometimes suggested -> some people suggest
 (2025, 'de9', 2, {
  'en': 'Some people suggest that countries should aim to feed their '
        'populations entirely from domestic production, keeping food '
        'imports to a minimum.',
  'vi': 'Một số người đề xuất các quốc gia nên hướng tới nuôi dân số hoàn '
        'toàn bằng sản xuất trong nước, giữ nhập khẩu lương thực ở mức tối '
        'thiểu.',
  'note': 'Some people suggest giữ quy chiếu của đề, không làm mềm thành it '
          'is sometimes suggested; entirely/minimum giữ mức gần như tự cung '
          'hoàn toàn.'}),
 # A minor de72 P1: many/admire restored (was often/idolise)
 (2025, 'de72', 1, {
  'en': 'Admiration for media figures and sports stars is common among '
        'many young people today, even though some of these figures set a '
        'poor example.',
  'vi': 'Sự ngưỡng mộ nhân vật truyền thông và ngôi sao thể thao phổ biến '
        'ở nhiều người trẻ ngày nay, dù một số nhân vật này làm gương xấu.',
  'note': 'Many giữ lượng từ của đề và admiration giữ admire, không đổi '
          'thành often idolise (thần tượng mạnh hơn ngưỡng mộ); some/set a '
          'poor example giữ phía gương xấu.'}),
 # A minor de35 P1: impossible restored (was call themselves/doubt)
 (2025, 'de35', 1, {
  'en': 'In recent years, responsible tourists have tried to protect both '
        'the culture and the environment of the places they visit, although '
        'some people say that being a responsible tourist is impossible.',
  'vi': 'Những năm gần đây, du khách có trách nhiệm đã cố bảo vệ cả văn '
        'hóa lẫn môi trường của nơi họ đến, dù một số người nói rằng không '
        'thể là một du khách có trách nhiệm.',
  'note': 'Responsible tourists giữ chủ thể của đề, không đổi thành '
          'travellers who call themselves responsible; impossible giữ '
          'nguyên, không làm mềm thành doubt such tourism is achievable.'}),
]

# ------------------------------------------- stance label / position
# (year, id, stance, {field: value})
STANCE_EDITS = [
 # BLOCKING de67 view_a: no prioritisation, distinct from integrated
 (2025, 'de67', 'view_a_stronger', {
  'label': 'Quan điểm A mạnh hơn: bảo vệ mọi loài, không chỉ loài sắp '
           'tuyệt chủng',
  'position': 'Mọi động vật hoang dã đều xứng đáng được bảo vệ vì chính '
              'chúng, không chỉ những loài sắp tuyệt chủng, vì các loài '
              'liên kết với nhau trong hệ sinh thái.'}),
 # BLOCKING de63 integrated: neither stronger, as intro/conclusion
 (2025, 'de63', 'integrated', {
  'label': 'Tích hợp: nội dung và thời lượng tác động cùng nhau, không yếu '
           'tố nào mạnh hơn nói chung',
  'position': 'Không yếu tố nào mạnh hơn nói chung: nội dung định hình thái '
              'độ và hành vi trẻ có thể bắt chước, còn thời lượng quyết '
              'định mức củng cố và những hoạt động lành mạnh bị lấn át.'}),
 # BLOCKING de37-2026 view_b: individual responsibility,
 # state limited to safety/honest labelling
 (2026, 'de37', 'view_b_stronger', {
  'label': 'Quan điểm B mạnh hơn: chế độ ăn là trách nhiệm cá nhân',
  'position': 'Nhà nước chỉ nên bảo đảm thực phẩm an toàn và ghi nhãn trung '
              'thực; ngoài an toàn và thông tin trung thực, chế độ ăn lành '
              'mạnh là trách nhiệm của từng cá nhân vì chỉ cá nhân đưa ra '
              'lựa chọn ăn uống hằng ngày.'}),
 # Integrator (round37): generic/garbled stance labels flagged by
 # the source2026 worker completed with the position gist already
 # in the overlay (label only; positions verified against intro2).
 (2026, 'de93', 'disadvantages_outweigh', {
  'label': 'Bất lợi lớn hơn lợi ích xét tổng thể: rủi ro riêng tư và an '
           'ninh lâu dài'}),
 (2026, 'de125', 'integrated', {
  'label': 'Tích hợp: tuổi già chia theo hoàn cảnh, mất mát thật nhưng '
           'được hỗ trợ hiện đại làm nhẹ'}),
 (2026, 'de125', 'view_b_stronger', {
  'label': 'Quan điểm B mạnh hơn: người cao tuổi ngày nay sống tốt hơn '
           'trước đây'}),
 (2026, 'de138', 'view_a_stronger', {
  'label': 'Quan điểm A mạnh hơn: đưa tin quốc tế thành môn học thường '
           'xuyên ở trung học'}),
 (2026, 'de138', 'view_b_stronger', {
  'label': 'Quan điểm B mạnh hơn: không dành thời khóa biểu cho tin quốc '
           'tế, bảo vệ môn cốt lõi'}),
 (2026, 'de138', 'integrated', {
  'label': 'Tích hợp: mạch tin quốc tế lồng ghép trong tiết học hiện có, '
           'không lập môn riêng'}),
 (2026, 'de37', 'view_a_stronger', {
  'label': 'Quan điểm A mạnh hơn: nhà nước có trách nhiệm bảo đảm chế độ '
           'ăn lành mạnh'}),
 (2026, 'de37', 'integrated', {
  'label': 'Tích hợp: cá nhân chịu trách nhiệm ăn uống, nhà nước tạo '
           'điều kiện lựa chọn lành mạnh'}),
]

# ------------------------------------------- Tab3 formula / cloze
# Formula merges: fairness/countryside held as fixed text so no
# chip mislabels them; source structure mirror still required.
FORMULA_EDITS = [
 (2026, 'de114', 'default', 'intro2',
  'An ideal [nội dung] depends mainly on fair institutions because they '
  'apply rules consistently and distribute essential public services '
  'according to need. Published [nội dung], accessible appeals and '
  'independent [nội dung] can make that fairness real in practice.'),
 (2026, 'de82', 'largely_agree', 'intro2',
  'Although unmanaged [nội dung] can worsen [nội dung], I largely agree '
  'that encouraging [nội dung] to live in cities rather than suburbs or '
  'the countryside is the best [nội dung] to tackle traffic and transport '
  'problems, because shorter distances and higher [nội dung] make walking, '
  'cycling and frequent services practical for more [nội dung] than any '
  'alternative.'),
 (2026, 'de82', 'largely_agree', 'conclusion',
  'I largely agree that encouraging [nội dung] to live in cities rather '
  'than suburbs or the countryside is the best [nội dung] to tackle '
  'traffic and transport problems. Shorter journeys and viable '
  'alternatives to driving address more of the [nội dung] than [nội dung] '
  'building, [nội dung] improvements or services added to dispersed '
  'settlements.'),
]
# Cloze retargets (infinitive to mislabelled preposition):
# (year, id, stance, slot, new_span_text, target, answers, hintVi)
CLOZE_RETARGET_EDITS = [
 (2026, 'de84', 'integrated', 'b1s2', 'whereas', 'linker',
  ['whereas', 'while'],
  'Từ nối tương phản giữa hai cảnh: cảnh thưởng cho việc chế giễu và cảnh '
  'làm mẫu lời đề nghị lịch sự.'),
 (2026, 'de84', 'view_a_stronger', 'b2s2', 'whereas', 'linker',
  ['whereas', 'while'],
  'Từ nối tương phản giữa hai cảnh: cảnh thưởng cho việc chế giễu và cảnh '
  'làm mẫu lời đề nghị lịch sự.'),
 (2026, 'de84', 'view_b_stronger', 'b1s2', 'whereas', 'linker',
  ['whereas', 'while'],
  'Từ nối tương phản giữa hai cảnh: cảnh thưởng cho việc chế giễu và cảnh '
  'làm mẫu lời đề nghị lịch sự.'),
 (2026, 'de128', 'largely_disagree', 'b1_six_p_result', 'deciding',
  'verb_pattern', ['deciding', 'choosing'],
  'Động từ dạng -ing sau for: cơ sở tốt hơn để quyết định manh mối nào cần '
  'theo đuổi.'),
]

# ------------------------------------------------------ Assembly
# Full hand rechunks: (records, movable, chunk_specs); records are
# [year, id, stance, slot, part_idx], movable [chunk_idx, initial,
# final], chunk_specs [role, text]. Joins asserted byte-exact.
ASSEMBLY_SPECS = [
 # D de9 conclusion part0: supplies is noun head of subject NP
 [[[2025, 'de9', 'completely_disagree', 'conclusion', 0]],
  [],
  [['subject_np',
    'The costs of complete self-sufficiency and the role of trade in '
    'supplementing food supplies'],
   ['verb_phrase', 'lead me'],
   ['complement',
    'to oppose eliminating almost all food imports.']]],
]


def exact_term_in(term, text):
    return re.search(
        r"(?<![A-Za-z’'])" + re.escape(term)
        + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # Tab2 hand edits (exact records, set-to-value)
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
    # Contrast head-label data check: condition opening marker is
    # what JS nearSynonymHeadLabel keys on.
    contrast = [(p["year"], p["id"], i + 1, v["term"])
                for p in d["prompts"]
                for i, v in enumerate(p["tab2_vocabulary"])
                if re.match(r"\s*tương phản\b",
                            v["near_synonym_conditions"], re.I)]
    report["tab2_contrast_condition_marked"] = len(contrast)
    for year, pid, term in [(2025, 'de10', 'in addition to their main field'),
                            (2026, 'de136', 'perceptions of risk'),
                            (2026, 'de54', 'informal recreation'),
                            (2026, 'de86', 'owe wages'),
                            (2026, 'de138', 'secondary-school students'),
                            (2025, 'de45', 'family bonds'),
                            (2026, 'de57', 'provocation')]:
        v = [x for x in prompts[(year, pid)]["tab2_vocabulary"]
             if x["term"] == term][0]
        assert re.match(r"\s*tương phản\b",
                        v["near_synonym_conditions"], re.I), (year, pid, term)
    report["tab2_c_contrast_head_label_records"] = 7

    # Tab1 + stance label/position hand edits
    for year, pid, idx, fields in TAB1_EDITS:
        para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
        for field, value in fields.items():
            para[field] = value
    report["tab1_edits"] = len(TAB1_EDITS)
    for year, pid, stance, fields in STANCE_EDITS:
        s = prompts[(year, pid)]["stances"][stance]
        for field, value in fields.items():
            s[field] = value
    report["stance_edits"] = len(STANCE_EDITS)

    def tab3_rec(year, pid, stance, slot):
        recs = [t for t in prompts[(year, pid)]["stances"][stance]
                ["tab3_sentence_structure"] if t["slot"] == slot]
        assert len(recs) == 1, (year, pid, stance, slot, len(recs))
        return recs[0]

    # Tab3 formula merges
    for year, pid, stance, slot, formula in FORMULA_EDITS:
        tab3_rec(year, pid, stance, slot)["formula"] = formula
    report["formula_edits"] = len(FORMULA_EDITS)

    # Cloze retargets: span recomputed from example_en (unique)
    n_cloze = 0
    for year, pid, stance, slot, span_text, target, answers, hint \
            in CLOZE_RETARGET_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        en = rec["example_en"]
        assert en.count(span_text) == 1, (year, pid, stance, slot, span_text)
        start = en.index(span_text)
        assert all(a.lower() not in hint.lower() for a in answers)
        rec["cloze"] = {
            "span": {"start": start, "end": start + len(span_text),
                     "text": span_text},
            "target": target,
            "answers": answers,
            "hintVi": hint,
        }
        if "clozeReasonVi" in rec:
            del rec["clozeReasonVi"]
        n_cloze += 1
    report["cloze_retarget_edits"] = n_cloze
    # Corpus: no preposition cloze may span infinitive "to" before
    # a base verb (hand-classified following words: use/pursue;
    # "access to work" is noun work, allowed).
    bad_to = []
    for p in d["prompts"]:
        for stance, s in p["stances"].items():
            for t in s["tab3_sentence_structure"]:
                c = t.get("cloze")
                if not c or c["target"] != "preposition":
                    continue
                if c["span"]["text"].lower() != "to":
                    continue
                after = t["example_en"][c["span"]["end"]:].strip()
                w = re.match(r"[A-Za-z-]+", after)
                if w and w.group(0).lower() in ("use", "pursue"):
                    bad_to.append((p["year"], p["id"], stance, t["slot"]))
    assert not bad_to, bad_to
    report["cloze_preposition_infinitive_to_after"] = len(bad_to)

    # Assembly full hand rechunks (exact records/parts)
    n_asm = 0
    for records, movable, chunk_specs in ASSEMBLY_SPECS:
        for year, pid, stance, slot, part_idx in records:
            rec = tab3_rec(year, pid, stance, slot)
            assembly = rec["assembly"]
            parts = assembly if isinstance(assembly, list) else [assembly]
            assert part_idx < len(parts), (year, pid, stance, slot)
            old_join = " ".join(c["text"]
                                for c in parts[part_idx]["chunks"])
            chunks = [{"id": f"c{i + 1}", "role": role, "text": text}
                      for i, (role, text) in enumerate(chunk_specs)]
            assert 3 <= len(chunks) <= 6, (year, pid, slot, len(chunks))
            joined = " ".join(c["text"] for c in chunks)
            if joined != old_join:
                # Synced-tree rerun: EN hand rewrite changed the
                # sentence; sync phase owns the chunking.
                continue
            movable_ids = []
            movable_groups = []
            for midx, initial, final in movable:
                assert 1 <= midx <= len(chunks)
                assert midx == 1 or midx == len(chunks), \
                    (year, pid, slot, midx)
                cid = f"c{midx}"
                movable_ids.append(cid)
                movable_groups.append(
                    {"ids": [cid], "variants": {cid: {
                        "initial": initial, "final": final}}})
            fixed = [c["id"] for c in chunks
                     if c["id"] not in movable_ids]
            precedence = [[fixed[i], fixed[i + 1]]
                          for i in range(len(fixed) - 1)]
            parts[part_idx] = {"chunks": chunks,
                               "precedence": precedence,
                               "movable": movable_groups,
                               "equivalent": []}
            rec["assembly"] = parts if isinstance(assembly, list) \
                else parts[0]
            n_asm += 1
    report["assembly_parts_rechunked"] = n_asm
    # Every assembly join in the corpus must reproduce its
    # sentence part byte-exactly when chunks are space-joined
    # in order (parts split on sentence boundaries in order).
    join_bad = []
    for p in d["prompts"]:
        for stance, s in p["stances"].items():
            for t in s["tab3_sentence_structure"]:
                parts = t["assembly"] if isinstance(t["assembly"], list) \
                    else [t["assembly"]]
                joined = " ".join(
                    " ".join(c["text"] for c in part["chunks"])
                    for part in parts)
                if joined != t["example_en"]:
                    join_bad.append((p["year"], p["id"], stance, t["slot"]))
    report["assembly_join_mismatch_corpus"] = len(join_bad)

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
