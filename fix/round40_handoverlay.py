#!/usr/bin/env python3
"""Round-40 HAND-EDIT overlay fixer (academic-v2.json only).

Base 2813cae8f3a7fd8d75d6ab20ba8fa835bf8f44c0, branch
fix/language-lab-academic-v2. Owns ONLY academic-v2.json plus
this script. No source/JS/check edits, no commit/push.
Owner rule: scans only nominate candidates; every final change
below is hand-written per record (duplicate sentences across
stances share one hand spec with every record key listed).
Idempotent set-to-value edits.

Scope (fresh sample strata C .r34c/findings.md + D
.r34d/sample.md at this base):
(1) Tab2 C: 4 blocking hand-fixed (refundable deposit
    invented container/money split; comprehensive education
    system gloss/example vs its own UK comprehensive-school
    warning; heavy use example VI translated as excessive;
    long commute false not-substitutable label). Clear minor
    C records hand-fixed (VI calques, targeted... gloss,
    vague/tautological conditions, misleading head-label
    markers, conform to gloss, emission-intensive example,
    easy-to-use phone calls). Left after hand-read: the
    [U] POS tags on use of fossil fuels / access to
    opportunities / commercially led research / personal
    freedom are accurate mass-noun tags.
    Corpus scans of the same classes (rule nominates, hand
    decides): (a) invented-distinction conditions
    (thuong noi/chi noi/dung cho..., 18 records hand-read;
    only reliable/dependable was a false split, fixed);
    (b) gloss contradicting its own condition (khong phai
    quoted/unquoted scan; comprehensive was the only real
    case); (c) example VI translating the term as the
    warned-against near term (qua muc/qua nhieu scan, 14
    records; only heavy use real, the rest are excessive-
    headed terms themselves); (d) false not-substitutable
    label (40 khong thay records hand-read; real extra
    cases: stable/steady demand, electronic teaching
    resources, and third-term negations mislabelling the
    near pair in planned purchase / sustained frustration /
    mainstream / outdoor space, all rewritten without the
    stray negation). Targeted... gloss scan: all 10 corpus
    records hand-fixed to dung doi tuong/nhom wording.
(2) Tab1: de24-2025 analysis previewed workplace pressure
    the essay body never develops (alt branch only) and
    paraphrase 1 said welcome for positive-or-negative;
    de71-2026 paraphrase 2 weakened cannot repay to fall
    behind on repayments. Minor note faults hand-fixed
    (de17 supply. with garble, de86/de106 notes citing
    wording absent from the paraphrase, de111 value =
    believe in gloss).
(3) Tab3 overlay-owned D: de79-2026 intro1 rechunked
    (employers is the zero-relative subject, severed into
    the main subject NP x2 stances); formula merges so no
    chip mislabels the span (de100-2026 every weekday is a
    time adverbial, not a subject NP; de132-2026 income is
    a noun modifier of measures, merged x2 stances --
    source structure must mirror these merges at sync).
    de148 choices/choice: the overlay record carries NO
    movable/variants (JS derives them), so the singular
    variant is a JS-integrator fix, not overlay data.
    Corpus assembly scans: severed relative/clause subject
    (subject_np + verb_phrase + later non-coordinated
    verb_phrase, 51 unique EN hand-read; coordinated VP
    lists left) -- real cases rechunked below (relative
    subjects de93-2026/de131, reduced-relative participles
    de93-2025/de12-2026/de20/de115/de52, free/whether
    clause subjects de35/de83/de142/de101, that/whether
    clause subjects severed into complement/PP
    de60/de62/de49/de97-2026/de31/de125, parenthetical
    it is argued de84/de97-2025). Movable variant
    singular/plural vs chunk scan over all overlay
    variants: 0 mismatches (de148 is JS-derived, above).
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
 # de24-2025: welcome -> positive or negative trend (de task)
 (2025, 'de24', 1, {
  'en': 'More people are opting for cosmetic operations to '
        'look better; why this is happening and whether it '
        'is a positive or negative trend need consideration.',
  'vi': 'Ngày càng nhiều người chọn phẫu thuật thẩm mỹ để '
        'trông đẹp hơn; cần xem xét vì sao điều này xảy ra '
        'và liệu đó là xu hướng tích cực hay tiêu cực.'}),
 # de71-2026: cannot repay must not weaken to fall behind
 (2026, 'de71', 2, {
  'en': 'Although credit cards are readily available, some '
        'users are unable to repay their debts.',
  'vi': 'Mặc dù thẻ tín dụng dễ dàng có được, một số người '
        'dùng không thể trả các khoản nợ của mình.',
  'note': 'Readily available thay easy to obtain; unable to '
          'repay their debts giữ đúng cannot repay (mất khả '
          'năng trả, không chỉ chậm trả).'}),
 # minor note faults
 (2025, 'de17', 2, {
  'note': 'Ought to = should; supply someone with something '
          'giữ nghĩa provide, không yếu đi thành '
          'contribute/support.'}),
 (2025, 'de86', 2, {
  'note': 'Full giữ toàn bộ học phí; state payment = nhà '
          'nước trả thay governments. Câu Tab 1 này được '
          'viết khác câu intro1 trong bài mẫu.'}),
 (2025, 'de106', 1, {
  'note': 'Giữ phạm vi in certain countries; postponing '
          'parenthood thay having children later in life, '
          'không thêm mức độ. Câu Tab 1 này được viết khác '
          'câu intro1 trong bài mẫu.'}),
 (2025, 'de111', 1, {
  'note': 'Valued = được coi trọng (believe in trong đề là '
          'tin/coi trọng sự cân bằng); giữ few achieve it.'}),
]

# Tab1 analysis lines: (year, id, index_1based, value)
TAB1_ANALYSIS_EDITS = [
 # de24-2025 exact integrator value from source2025 report:
 # primary route previews filtered images/idealised standards
 # + marketing; workplace pressure is alt-branch only.
 (2025, 'de24', 3,
  'Mở bài báo trước hai nguyên nhân của tuyến chính: áp lực '
  'ngoại hình từ hình ảnh đã lọc/tiêu chuẩn sắc đẹp lý tưởng '
  'hóa và tiếp thị phẫu thuật thẩm mỹ; áp lực nơi làm việc '
  'chỉ thuộc tuyến thay thế body1, không đưa vào mở bài '
  'tuyến chính.'),
 # de47-2025 exact integrator value from source2025 report:
 # view A unconditional, conditional criterion is integrated.
 (2025, 'de47', 3,
  'Quan điểm A khẳng định lợi ích lâu dài vượt chi phí không '
  'điều kiện; điều kiện ngân sách thực tế/hạ tầng dùng lâu '
  'dài chỉ là tiêu chí của ý kiến tích hợp.'),
 # de48-2025 analysis considered at integration and kept:
 # view_b body1 still concedes individual daily choices, so
 # the warning against absolutising government responsibility
 # remains accurate after the conclusion rewrite.
]

# ---------------------------------------------------------- Tab2
# (year, id, term, {field: value}); matched by term.
TAB2_EDITS = [
 # --- blocking C (4)
 (2025, 'de6', 'refundable deposit',
  {'near_synonym_conditions':
   'Returnable deposit và refundable deposit đều nói tiền '
   'cọc được hoàn lại, thay được trong câu mẫu; returnable '
   'còn dùng cho vật chứa trả lại, refundable nhấn tiền '
   'được hoàn.',
   'example_vi': 'Tiền đặt cọc được hoàn lại khuyến khích '
                 'trả lại bao bì.'}),
 (2025, 'de112', 'comprehensive education system',
  {'near_synonym_conditions':
   'Broad nhấn phạm vi rộng; comprehensive nhấn bao quát '
   'đầy đủ các môn/lĩnh vực. Lưu ý cụm riêng comprehensive '
   'school ở Anh chỉ trường trung học không chọn lọc theo '
   'năng lực — nghĩa đó gắn với school, không áp cho '
   'comprehensive education system trong câu mẫu.',
   'example_en': 'A comprehensive education system develops '
                 'scientific, artistic and practical '
                 'abilities.',
   'example_vi': 'Hệ thống giáo dục toàn diện phát triển '
                 'năng lực khoa học, nghệ thuật và thực '
                 'hành.'}),
 (2026, 'de38', 'heavy use',
  {'example_vi': 'Mức sử dụng cao có thể làm rối nếp sinh '
                 'hoạt.'}),
 (2026, 'de82', 'long commute',
  {'near_synonym_conditions':
   'Long journey to work thay được trong câu mẫu; commute '
   'gọn hơn và nhấn chuyến đi làm/đi học thường xuyên, '
   'journey to work nói rõ đích đến là nơi làm việc.'}),
 # --- scan extras: false distinction / false label
 (2025, 'de104', 'reliable',
  {'near_synonym_conditions':
   'Reliable và dependable gần nghĩa, đều dùng cho người, '
   'vật hay phương pháp đáng tin; reliable thường nhấn '
   'phương pháp/kết quả nhất quán.'}),
 (2026, 'de126', 'stable demand',
  {'near_synonym_conditions':
   'Steady demand thay được trong câu mẫu nhưng nhấn nhu '
   'cầu đều đặn theo thời gian; stable demand nhấn nhu '
   'cầu ít biến động.'}),
 (2026, 'de121', 'electronic teaching resources',
  {'near_synonym_conditions':
   'Digital learning materials nhấn tài liệu cho người '
   'học; electronic teaching resources nhấn tài nguyên '
   'giáo viên dùng để dạy. Trong câu mẫu hai cụm gần '
   'nhau nhưng khác góc nhìn dạy/học.'}),
 (2026, 'de44', 'planned purchase',
  {'near_synonym_conditions':
   'Considered purchase nhấn món mua được cân nhắc trước; '
   'planned purchase nhấn đã có kế hoạch mua. Mua bốc '
   'đồng (impulse buying) là phía đối lập.'}),
 (2026, 'de46', 'sustained frustration',
  {'near_synonym_conditions':
   'Prolonged frustration gần nghĩa và cùng nhấn sự bực '
   'bội kéo dài; sustained còn gợi mức độ không giảm '
   'trong suốt thời gian đó.'}),
 (2025, 'de73', 'mainstream',
  {'near_synonym_conditions':
   'Mainstream opinion là quan điểm chủ đạo (cụm danh '
   'từ); the mainstream rộng hơn, là dòng chính/xu hướng '
   'chủ đạo nói chung. Conventional là tính từ '
   '(conventional opinion/views).'}),
 (2025, 'de110', 'outdoor space',
  {'near_synonym_conditions':
   'Open-air space gần nghĩa và cùng giữ số ít/không đếm '
   'được sau little or no; outdoor space là cụm thông '
   'dụng hơn cho không gian ngoài trời của nhà ở.'}),
 # --- minor C: VI calques
 (2025, 'de12', 'artificial desires',
  {'vi': 'mong muốn nhân tạo (được tạo ra, không phải nhu '
         'cầu có sẵn)',
   'example_vi': 'Quảng cáo có thể tạo ra những mong muốn '
                 'nhân tạo.'}),
 (2025, 'de25', 'educational inequality',
  {'example_vi': 'Dạy thêm tư nhân có thể làm gia tăng bất '
                 'bình đẳng giáo dục.'}),
 (2025, 'de32', 'endorse',
  {'example_vi': 'Thỏa thuận có thể buộc vận động viên '
                 'công khai giới thiệu sản phẩm.'}),
 (2026, 'de3', 'dietary patterns',
  {'vi': 'mẫu hình ăn uống tổng thể'}),
 (2026, 'de45', 'one-size-fits-all',
  {'example_vi': 'Việc cung cấp không nên theo một mô '
                 'hình chung cho mọi trường hợp.'}),
 (2026, 'de69', 'executive pay',
  {'example_vi': 'Thu nhập của lãnh đạo cấp cao có thể '
                 'làm hại niềm tin nếu gắn kết yếu với hiệu '
                 'quả công việc.'}),
 (2026, 'de71', 'temporary mismatch',
  {'vi': 'sự không khớp tạm thời',
   'example_vi': 'Thẻ có thể bắc cầu qua sự không khớp '
                 'tạm thời giữa thu nhập và chi tiêu.'}),
 (2026, 'de90', 'resolving disagreements',
  {'example_vi': 'Giải quyết bất đồng là một kỹ năng học '
                 'sinh luyện tập.'}),
 (2026, 'de102', 'setback',
  {'vi': 'trở ngại tạm thời',
   'example_vi': 'Cầu thủ phản ứng với một trở ngại tạm '
                 'thời.'}),
 # --- minor C + scan: targeted... gloss (all corpus records)
 (2025, 'de70', 'targeted support',
  {'vi': 'hỗ trợ đúng đối tượng theo nhu cầu/điều kiện',
   'example_vi': 'Hỗ trợ đúng đối tượng có thể khớp nhu '
                 'cầu thực tế.'}),
 (2025, 'de76', 'targeted advertising',
  {'vi': 'quảng cáo nhắm đúng đối tượng',
   'example_vi': 'Quảng cáo nhắm đúng đối tượng tiếp cận '
                 'người có nhu cầu phù hợp.'}),
 (2025, 'de84', 'targeted support',
  {'vi': 'hỗ trợ đúng nhóm đối tượng',
   'example_vi': 'Hỗ trợ đúng nhóm đối tượng có thể phù '
                 'hợp với học sinh có nhu cầu lớn hơn.'}),
 (2025, 'de86', 'targeted assistance',
  {'vi': 'hỗ trợ đúng đối tượng',
   'example_vi': 'Hỗ trợ đúng đối tượng hướng ngân sách '
                 'tới nhu cầu lớn nhất.'}),
 (2026, 'de43', 'targeted support',
  {'vi': 'hỗ trợ đúng nhóm đối tượng'}),
 (2026, 'de49', 'targeted restrictions',
  {'vi': 'hạn chế đúng đối tượng',
   'example_vi': 'Hạn chế đúng đối tượng có thể xử lý rủi '
                 'ro cụ thể.'}),
 (2026, 'de74', 'targeted checks',
  {'vi': 'kiểm tra đúng đối tượng/rủi ro',
   'example_vi': 'Kiểm tra đúng đối tượng xử lý những rủi '
                 'ro mà bài kiểm tra theo lịch có thể bỏ '
                 'sót.'}),
 (2026, 'de87', 'targeted limits',
  {'vi': 'giới hạn đúng đối tượng, chọn lọc',
   'example_vi': 'Giới hạn đúng đối tượng bảo vệ nạn nhân '
                 'mà không cấm đưa tin.'}),
 (2026, 'de95', 'targeted restrictions',
  {'vi': 'hạn chế chọn lọc, đúng đối tượng'}),
 (2026, 'de149', 'targeted parking charges',
  {'vi': 'phí đỗ xe đúng khu vực/đối tượng chọn lọc',
   'example_vi': 'Phí đỗ xe đúng khu vực hạn chế lái xe '
                 'không cần thiết.'}),
 # --- minor C: POS / countability clear cases
 (2025, 'de31', 'endangered species',
  {'pos': 'noun phrase [C; species không đổi dạng số '
          'nhiều]'}),
 (2026, 'de10', 'greater influence than families',
  {'pos': 'noun phrase'}),
 # --- minor C: vague/tautological conditions
 (2025, 'de18', 'online learning',
  {'near_synonym_conditions':
   'Internet-based education nhấn hệ thống/chương trình '
   'giáo dục qua internet; online learning là hoạt động '
   'học trực tuyến của người học.'}),
 (2025, 'de56', 'social sciences',
  {'near_synonym_conditions':
   'Social studies thường là môn ở phổ thông (nhất là ở '
   'Mỹ) gồm lịch sử, địa lý, công dân; social sciences '
   'là các ngành nghiên cứu về xã hội.'}),
 (2026, 'de4', 'interpersonal skills',
  {'near_synonym_conditions':
   'Social skills rộng hơn, gồm ứng xử xã hội nói chung; '
   'interpersonal skills nhấn tương tác giữa người với '
   'người trong quan hệ và công việc.'}),
 (2026, 'de18', 'peer influence',
  {'near_synonym_conditions':
   'Influence of peers cùng nghĩa; peer influence là '
   'collocation gọn cho ảnh hưởng của bạn cùng trang lứa, '
   'có thể tích cực hoặc tiêu cực.'}),
 (2026, 'de73', 'routine recycling practices',
  {'near_synonym_conditions':
   'Recycling habits nhấn thói quen của cá nhân; routine '
   'recycling practices nhấn thực hành thường quy ở nhà, '
   'trường hoặc nơi làm việc.'}),
 (2026, 'de79', 'hours spent at work',
  {'near_synonym_conditions':
   'Working hours là giờ làm theo lịch/quy định; hours '
   'spent at work là số giờ thực tế ở nơi làm việc.'}),
 (2026, 'de123', 'shared societal principles',
  {'near_synonym_conditions':
   'Social values là giá trị xã hội nói chung; shared '
   'societal principles nhấn nguyên tắc chung như chăm '
   'sóc và hỗ trợ lẫn nhau.'}),
 (2026, 'de129', 'chain outlets',
  {'near_synonym_conditions':
   'Branch stores ít tự nhiên hơn trong BrE; chain '
   'outlets nhấn cửa hàng thuộc một chuỗi.'}),
 (2026, 'de131', 'disease prevention',
  {'near_synonym_conditions':
   'Preventive healthcare là dịch vụ chăm sóc dự phòng; '
   'disease prevention là phòng ngừa bệnh nói chung, gồm '
   'cả tiêm chủng, vệ sinh và lối sống.'}),
 (2026, 'de143', 'urban greenery',
  {'near_synonym_conditions':
   'Greenery là cây cỏ/mảng xanh; green spaces là không '
   'gian/diện tích xanh. Hai cụm liên quan nhưng khác '
   'đối tượng nói tới.'}),
 # --- minor C: misleading head-label markers
 (2026, 'de40', 'populations age',
  {'near_synonym_conditions':
   'Không thay thế: ageing populations là cụm danh từ '
   '(dân số đang già đi); populations age là mệnh đề '
   '(chủ ngữ + động từ), dùng sau as/when.'}),
 (2026, 'de138', 'secondary-school students',
  {'near_synonym_conditions':
   'Không thay thế: secondary education là bậc học trung '
   'học, không phải học sinh; secondary-school students '
   'là học sinh trung học.'}),
 (2026, 'de154', 'universal ownership',
  {'near_synonym_conditions':
   'Không thay thế: everyone owning là mệnh đề rút gọn; '
   'universal ownership là cụm danh từ chỉ sở hữu phổ '
   'quát ở quy mô toàn xã hội.'}),
 (2026, 'de96', 'irreversible loss',
  {'near_synonym_conditions':
   'Không thay thế trực tiếp: permanent loss nhấn mất '
   'vĩnh viễn; irreversible loss nhấn không thể khôi '
   'phục lại trạng thái trước, như tuyệt chủng. Không '
   'dùng irreversible cho mất mát chỉ khó đảo ngược '
   'nhưng vẫn khôi phục được.'}),
 # --- minor C: gloss/example nuance
 (2025, 'de24', 'conform to',
  {'vi': 'tuân theo (chuẩn mực/nhóm)'}),
 (2026, 'de15', 'emission-intensive',
  {'example_vi':
   'Phải thừa nhận rằng hàng không là một trong những '
   'phương thức vận tải có mức phát thải trên mỗi đơn '
   'vị cao nhất. Vì vậy, các chuyến bay không thiết yếu '
   'là đối tượng hợp lý để điều tiết.'}),
 (2026, 'de125', 'easy-to-use phone calls',
  {'vi': 'cuộc gọi điện thoại dễ sử dụng',
   'near_synonym_conditions':
   'Accessible calls nhấn dễ tiếp cận cho người cao tuổi '
   'hoặc người khuyết tật; easy-to-use nhấn dễ thao tác '
   'đối với người dùng.',
   'example_vi': 'Cuộc gọi điện thoại dễ sử dụng giúp '
                 'người cao tuổi duy trì quan hệ gia đình '
                 'bất chấp khoảng cách.'}),
]

# ------------------------------------------- Tab3 formula merges
# Merged spans are full adverbial/NP spans so no chip mislabels
# a time adverbial as subject or a noun modifier as head;
# source structure mirror still required at sync.
FORMULA_EDITS = [
 # every weekday is a time adverbial, merged into one slot
 (2026, 'de100', 'largely_agree', 'b2_six_p_branch',
  'A [nội dung] who already has access to a frequent '
  '[nội dung] might still choose the [nội dung] when '
  'paying for tickets [nội dung] makes the [nội dung] '
  'relatively expensive.'),
 # income modifies measures, merged with its head (x2)
 (2026, 'de132', 'integrated', 'b2s2',
  '[nội dung] and [nội dung] can undermine [nội dung], '
  '[nội dung] and livelihoods, imposing costs that '
  'conventional [nội dung] fail to capture.'),
 (2026, 'de132', 'view_b_stronger', 'b2s2',
  '[nội dung] and [nội dung] can undermine [nội dung], '
  '[nội dung] and livelihoods, imposing costs that '
  'conventional [nội dung] fail to capture.'),
]

# ------------------------------------------------------ Assembly
# Full hand rechunks: (records, chunk_specs); records are
# [year, id, stance, slot, part_idx], chunk_specs [role, text].
# Joins asserted byte-exact against the original sentence part.
# Movable groups whose chunk text survives are remapped by text.
ASSEMBLY_SPECS = [
 # --- named D: de79 employers = zero-relative subject (x2)
 [[[2026, 'de79', 'default', 'intro1', 0],
   [2026, 'de79', 'negative', 'intro1', 0]],
  [['subject_np', 'Legal limits on the hours'],
   ['relative_clause',
    'employers can demand from employees'],
   ['verb_phrase', 'have been introduced'],
   ['complement', 'in some countries.']]],
 # --- scan: relative subject severed into previous chunk
 [[[2026, 'de93', 'disadvantages_outweigh', 'conclusion', 1]],
  [['subject_np', 'The convenience of continuity'],
   ['verb_phrase', 'does not compensate'],
   ['prepositional_phrase',
    'for the lasting effects of a copied record or a '
    'decision'],
   ['relative_clause', 'a person cannot challenge,'],
   ['main_clause',
    'and those risks arise from holding large amounts of '
    'personal information on computers in the first '
    'place.']]],
 [[[2026, 'de131', 'completely_agree', 'b2_six_p_detail', 0]],
  [['subject_np', 'The available beds and staff time'],
   ['verb_phrase', 'can then be used'],
   ['prepositional_phrase', 'for patients'],
   ['relative_clause',
    'whose conditions were not preventable through '
    'lifestyle changes.']]],
 # --- scan: reduced-relative participle severed as VP
 [[[2025, 'de52', 'completely_agree', 'b2s3', 0]],
  [['subject_np', 'Each switch'],
   ['verb_phrase', 'interrupts'],
   ['complement',
    'the mental context needed for a demanding task,'],
   ['main_clause',
    'so repeated checking can slow progress and increase '
    'avoidable mistakes.']]],
 [[[2025, 'de93', 'completely_agree', 'b1s1', 0]],
  [['subject_np',
    'The money spent on developing space-exploration '
    'technology'],
   ['verb_phrase', 'would be'],
   ['complement', 'better spent on environmental '
                  'protection,'],
   ['relative_clause',
    'which benefits everyone who breathes the air and '
    'drinks the water.']]],
 [[[2026, 'de12', 'completely_disagree', 'b1s1', 0]],
  [['subject_np',
    'Money spent on developing technology for space '
    'exploration'],
   ['verb_phrase', 'is justified'],
   ['subordinate_clause',
    'because it creates research methods that can be '
    'tested and reused beyond a single mission.']]],
 [[[2026, 'de20', 'default', 'intro1', 0]],
  [['subject_np', 'Food brought in from abroad'],
   ['verb_phrase', 'is'],
   ['complement',
    'increasingly chosen over food produced locally.']]],
 [[[2025, 'de115', 'default', 'b2s2', 0]],
  [['subject_np',
    'Farming methods suited to local conditions, '
    'including efficient irrigation,'],
   ['verb_phrase', 'can improve'],
   ['complement', 'yields'],
   ['adverbial', 'while limiting environmental damage.']]],
 # --- scan: free/whether clause subject severed
 [[[2025, 'de35', 'completely_agree', 'b2s4', 0]],
  [['subject_np', 'What survives'],
   ['verb_phrase',
    'is therefore selected for sale to visitors,'],
   ['relative_clause',
    "which is the opposite of preserving the culture on "
    "the community's own terms."]]],
 [[[2026, 'de83', 'largely_disagree', 'intro1', 0],
   [2026, 'de83', 'largely_agree', 'intro1', 0]],
  [['subject_np',
    "Whether galleries and museums ought to favour "
    "exhibits about their own nation's past and "
    "traditions over material from abroad"],
   ['verb_phrase', 'is'],
   ['complement', 'disputed.']]],
 [[[2026, 'de142', 'view_b_stronger', 'intro1', 0],
   [2026, 'de142', 'integrated', 'intro1', 0],
   [2026, 'de142', 'view_a_stronger', 'intro1', 0]],
  [['subject_np',
    "Whether giving should stay within a donor's own "
    "borders or follow the greatest need wherever it "
    "arises"],
   ['verb_phrase', 'divides'],
   ['complement', 'opinion.']]],
 [[[2025, 'de101', 'default', 'intro1', 0]],
  [['subject_np', 'Effort'],
   ['verb_phrase', 'varies'],
   ['prepositional_phrase',
    'among people in study and work,'],
   ['main_clause',
    'and both the reasons for that variation and whether '
    'hard work is invariably beneficial need to be '
    'considered.']]],
 # --- scan: that/whether clause subject severed into
 # complement/PP, comparative/when clause subject severed
 [[[2025, 'de60', 'disagree', 'b1s5', 0]],
  [['subject_np', 'Critics of compulsion'],
   ['verb_phrase', 'suggest,'],
   ['adverbial', 'for example,'],
   ['that_clause',
    'that a school could let older pupils choose a '
    'vocational elective instead of an additional '
    'language course after completing a common '
    'foundation.']]],
 [[[2026, 'de62', 'integrated', 'intro1', 0],
   [2026, 'de62', 'view_a_stronger', 'intro1', 0],
   [2026, 'de62', 'view_b_stronger', 'intro1', 0]],
  [['subject_np', 'Opinion'],
   ['verb_phrase', 'divides'],
   ['prepositional_phrase',
    'over whether the state should fund schooling and '
    'university alike for everyone, or whether '
    'undergraduates ought to meet their own tuition '
    'costs.']]],
 [[[2026, 'de49', 'largely_disagree', 'intro1', 0],
   [2026, 'de49', 'largely_agree', 'intro1', 0]],
  [['subject_np', 'Some'],
   ['verb_phrase', 'argue'],
   ['that_clause',
    'that dangerous or extreme sports, including '
    'skydiving and rock climbing, should be '
    'prohibited.']]],
 [[[2026, 'de97', 'largely_agree', 'intro1', 0],
   [2026, 'de97', 'largely_disagree', 'intro1', 0],
   [2026, 'de97', 'completely_agree', 'intro1', 0],
   [2026, 'de97', 'completely_disagree', 'intro1', 0]],
  [['subject_np', 'Some people'],
   ['verb_phrase', 'argue'],
   ['that_clause',
    'that the rapid advancement of communication '
    'technology, including smartphones, tablets and '
    'other mobile devices, has brought more harm than '
    'benefit to society.']]],
 [[[2026, 'de31', 'integrated', 'b2_six_p_detail', 0]],
  [['subject_np', 'An evacuation exercise, for example,'],
   ['verb_phrase', 'tests one planned rescue'],
   ['prepositional_phrase',
    'with the equipment normally available, not '
    'repeated exertion'],
   ['subordinate_clause',
    'when conditions have already broken down.']]],
 [[[2026, 'de125', 'integrated', 'b2_six_p_result', 0],
   [2026, 'de125', 'view_b_stronger', 'b2_six_p_result', 0]],
  [['subject_np',
    'In places where such support is now easier to '
    'obtain, older people'],
   ['verb_phrase', 'can remain'],
   ['prepositional_phrase', 'at home longer'],
   ['subordinate_clause',
    'than they could when families had to manage the '
    'same difficulties without it.']]],
 # --- scan: parenthetical it is argued severing modal/main
 [[[2025, 'de84', 'largely_agree', 'intro1', 0],
   [2025, 'de84', 'largely_disagree', 'intro1', 0],
   [2025, 'de84', 'completely_agree', 'intro1', 0]],
  [['subject_np',
    'Personal-finance skills such as saving and '
    'budgeting'],
   ['verb_phrase', 'should, it is argued, be taught'],
   ['complement', 'to every school pupil.']]],
 [[[2025, 'de97', 'largely_agree', 'intro1', 0],
   [2025, 'de97', 'largely_disagree', 'intro1', 0],
   [2025, 'de97', 'completely_agree', 'intro1', 0],
   [2025, 'de97', 'completely_disagree', 'intro1', 0]],
  [['subject_np', 'Schooling'],
   ['verb_phrase', 'should continue'],
   ['complement',
    'for everyone until they turn eighteen,'],
   ['adverbial', 'it is argued.']]],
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

    # Tab1 hand edits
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
    for year, pid, idx, value in TAB1_ANALYSIS_EDITS:
        analysis = prompts[(year, pid)]["tab1_paraphrase"][
            "analysis"]
        if analysis[idx - 1] != value:
            changed += 1
        analysis[idx - 1] = value
    report["tab1_analysis_edits"] = len(TAB1_ANALYSIS_EDITS)
    report["tab1_analysis_fields_changed"] = changed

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

    def tab3_rec(year, pid, stance, slot):
        recs = [t for t in prompts[(year, pid)]["stances"][
            stance]["tab3_sentence_structure"]
            if t["slot"] == slot]
        assert len(recs) == 1, (year, pid, stance, slot,
                                len(recs))
        return recs[0]

    # Tab3 formula merges
    changed = 0
    for year, pid, stance, slot, formula in FORMULA_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        if rec["formula"] != formula:
            changed += 1
        rec["formula"] = formula
    report["formula_edits"] = len(FORMULA_EDITS)
    report["formula_fields_changed"] = changed

    # Assembly full hand rechunks (exact records/parts).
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
            old_join = " ".join(c["text"]
                                for c in old["chunks"])
            chunks = [{"id": f"c{i + 1}", "role": role,
                       "text": text}
                      for i, (role, text)
                      in enumerate(chunk_specs)]
            assert 3 <= len(chunks) <= 6, (year, pid, slot,
                                           len(chunks))
            joined = " ".join(c["text"] for c in chunks)
            if joined != old_join:
                continue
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
    report["assembly_parts_rechunked"] = n_asm
    report["assembly_movable_groups_kept"] = movable_kept
    report["assembly_movable_groups_dropped"] = \
        movable_dropped

    # Corpus assembly join + movable variant plural scan.
    join_bad = []
    variant_plural_bad = []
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
                for part in parts:
                    chunks = {c["id"]: c["text"]
                              for c in part["chunks"]}
                    for group in part.get("movable", []):
                        for cid, variants in group.get(
                                "variants", {}).items():
                            a = re.sub(
                                r"[^a-z ]", "",
                                chunks[cid].lower()).split()
                            for vtext in variants.values():
                                b = re.sub(
                                    r"[^a-z ]", "",
                                    vtext.lower()).split()
                                if len(a) == len(b) and any(
                                        x + "s" == y
                                        or y + "s" == x
                                        or x + "es" == y
                                        or y + "es" == x
                                        for x, y in zip(a, b)):
                                    variant_plural_bad.append(
                                        (p["year"], p["id"],
                                         stance, t["slot"],
                                         cid))
    report["assembly_join_mismatch_corpus"] = len(join_bad)
    assert not join_bad, join_bad[:10]
    report["variant_plural_mismatch_corpus"] = \
        len(variant_plural_bad)
    assert not variant_plural_bad, variant_plural_bad[:10]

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
