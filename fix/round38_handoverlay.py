#!/usr/bin/env python3
"""Round-38 HAND-EDIT overlay fixer (academic-v2.json only).

Base 80354c4dc8527e727fe9cda4a7dced70aa2da319, branch
fix/language-lab-academic-v2. Owns ONLY academic-v2.json plus
this script. No source/JS/check edits, no commit/push.
Owner rule: scans only nominate candidates; every final change
below is hand-written per record (duplicate sentences across
stances share one hand spec with every record key listed).
Idempotent set-to-value edits.

Scope (fresh sample strata A/B/C/D, reports .r32a/.r32c and
.r32d/rendered.txt at this base):
(1) Tab1: 2026/de61 both paraphrases dropped "ensure" ->
    guarantee restored. Corpus scan: question with
    ensure/guarantee/must/only/all/always/entirely whose
    paraphrase lacked the strong word and carried a weak
    modal/quantifier: 25 candidates hand-read; equivalents
    (entirely/whole/every/sole/confined/guarantee/secure/
    ensuring/worldwide) left. Real extra cases fixed:
    2026/de26 x2 ensure->make, 2025/de115 P2 and 2025/de101
    P1 dropped the second question (ensure/always),
    2026/de65 P2 must+ensure -> required so that, and the
    2026/de21 P2 note claiming "mainly" that is not in the EN.
(2) Tab2: 8 blocking C hand-fixed (media coverage gloss,
    predictable road behaviour condition reversed,
    vocational training suit subject reversed, exploring
    outer space literal gloss, operational performance =
    effectiveness gloss, device-independent = device-free
    condition/example, interactive exhibits = exhibition
    gloss, inhabit a perspective VI losing "different
    from"); all 35 minor C hand-fixed. Corpus scan of all
    3,240 records in the same classes: coverage 6, outer
    space 1, performance+hieu-qua 4/5, device-independent
    2, exhibit 4, perspective 5, suit in example 21,
    condition rong/hep 365 -- all hand-read. Extra real
    cases fixed: 2026/de94 museum exhibits gloss,
    2025/de97 academic route suit reversal, 2026/de50
    defensible level example, 2025/de26 pollination vs
    fertilisation condition, 2026/de138 critical thinking
    condition. Broadband coverage "phu song", device-free,
    digital exhibitions, and sustained/long-term
    performance "hieu qua" in rewards context hand-read
    and left (not the blocking sense).
(3) Tab3 overlay-owned D: named severed assemblies
    rechunked by hand (de55-2026 b1_six_p_detail, de6-2026
    b1s2 x3 records, de91-2025 b1s1 x2, de85-2026
    b1_six_p_result, de95-2025 cons1 x2, de112-2025 labs
    s5, de79-2025 conclusion, de87-2026 conclusion part1,
    de86-2025 intro1 x4); formula merges holding person
    (de31-2026), one (de96-2026) and programme (de131-2026)
    as fixed text so no chip mislabels subject/one-NP/head
    noun -- overlay-owned, JS derives chips from formula,
    source structure mirror still required at sync.
    Corpus assembly scan (8,600 parts): modal/aux-final
    chunk severed from lexical verb, particle-initial
    complement, subject_np containing a finite clause:
    205 candidates hand-read (incl. verb+preposition
    VP|PP splits, which are constituent-clean and left,
    and adverb-final only/mainly/largely before clauses,
    left). Real severed cases rechunked below. Complement
    chunks containing a coordinated second verb: 177
    candidates -- pervasive coarse-complement design
    (first verb in verb_phrase, object + coordinated VP in
    complement); only the named de55/de87 cases rechunked
    here, the class is flagged for integrator/JS in the
    report, not silently claimed clean.
(4) Stance label/position A/B named (2025 de64/de83; 2026
    de146/de131/de8/de46/de7): overlay label/position
    mirror intro2/conclusion in every case (verified), so
    no overlay text is independently wrong and nothing is
    edited here -- integrator must sync label/position
    from the source stance fix. Exact notes in report.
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
 # BLOCKING de61 P1+P2: ensure dropped -> guarantee restored
 (2026, 'de61', 1, {
  'en': 'Parents should attend a parenting course every year to '
        'guarantee their children a happy family life.',
  'vi': 'Cha mẹ nên tham gia một khóa học làm cha mẹ mỗi năm để bảo '
        'đảm cho con một đời sống gia đình hạnh phúc.',
  'note': 'Guarantee giữ ensure (bảo đảm kết quả), không hạ thành '
          'so that children can enjoy; every year giữ nguyên, attend '
          'thay take, không thêm compulsory.'}),
 (2026, 'de61', 2, {
  'en': 'Whether parents should attend a parenting course each year '
        'to guarantee children a happy family life is disputed.',
  'vi': 'Liệu cha mẹ có nên tham dự khóa học làm cha mẹ mỗi năm để '
        'bảo đảm cho trẻ một đời sống gia đình hạnh phúc hay không '
        'vẫn gây tranh luận.',
  'note': 'Guarantee giữ ensure a happy family life, không hạ thành '
          'so that children enjoy; each year thay every year, should '
          'của đề giữ trong mệnh đề whether.'}),
 # Scan: de26 ensure -> make (both paraphrases)
 (2026, 'de26', 1, {
  'en': 'Reducing the income gap between rich and poor is claimed to '
        'be the best way to guarantee a happier society.',
  'vi': 'Thu hẹp khoảng cách thu nhập giữa giàu và nghèo được cho '
        'là cách tốt nhất để bảo đảm một xã hội hạnh phúc hơn.',
  'note': 'Guarantee giữ ensure a happier society, không hạ thành '
          'make society happier; the best way giữ nguyên.'}),
 (2026, 'de26', 2, {
  'en': 'Reducing the gap between rich and poor is claimed to be '
        'the best way to guarantee a happier society.',
  'vi': 'Giảm khoảng cách giữa người giàu và người nghèo được cho '
        'là cách tốt nhất để bảo đảm một xã hội hạnh phúc hơn.',
  'note': 'Guarantee giữ ensure, không hạ thành make; best way giữ '
          'nguyên, không yếu thành best starting point.'}),
 # Scan: de115 P2 dropped the ensure question entirely
 (2025, 'de115', 2, {
  'en': 'Worldwide demand for food is increasing, and its causes '
        'and the measures the international community can take to '
        'secure an adequate supply need examination.',
  'vi': 'Nhu cầu lương thực trên toàn thế giới đang tăng, và cần '
        'xem xét nguyên nhân cùng các biện pháp cộng đồng quốc tế '
        'có thể thực hiện để bảo đảm nguồn cung đầy đủ.',
  'note': 'Secure an adequate supply giữ ensure an adequate food '
          'supply; giữ cả hai câu hỏi causes và measures, không chỉ '
          'câu đầu của đề.'}),
 # Scan: de101 P1 dropped the always question
 (2025, 'de101', 1, {
  'en': 'Some people put more effort into their studies and jobs '
        'than others do, raising the questions of why this happens '
        'and whether working hard is always beneficial.',
  'vi': 'Một số người bỏ nhiều công sức vào học tập và công việc '
        'hơn những người khác, đặt ra câu hỏi vì sao điều này xảy '
        'ra và liệu chăm chỉ có luôn có lợi hay không.',
  'note': 'Put more effort into thay work harder; always beneficial '
          'giữ Is it always a good thing, không bỏ câu hỏi thứ hai.'}),
 # Scan: de65 P2 must+ensure -> required so that
 (2026, 'de65', 2, {
  'en': 'It is argued that immediate international action is '
        'required to ensure that all countries reduce their use of '
        'fossil fuels, including gas and oil.',
  'vi': 'Có ý kiến cho rằng cần hành động quốc tế ngay lập tức để '
        'bảo đảm mọi quốc gia giảm sử dụng nhiên liệu hóa thạch, '
        'gồm khí đốt và dầu.',
  'note': 'Is required giữ sức nặng của must và ensure that giữ bảo '
          'đảm kết quả, không hạ thành so that; including = such as.'}),
 # Scan: de21 P2 note claimed "mainly" absent from EN
 (2026, 'de21', 2, {
  'note': 'Shipped worldwide giữ all over the world, wider range '
          'giữ wider variety of choices; không thêm cheaper/fresher. '
          'Chỉ diễn đạt lại đề, không kèm hướng bài.'}),
]

# ---------------------------------------------------------- Tab2
# (year, id, term, {field: value}); matched by term.
TAB2_EDITS = [
 # --- 8 blocking C
 (2025, 'de27', 'media coverage',
  {'vi': 'lượng tin bài/cách truyền thông đưa tin',
   'example_vi': 'Lượng tin bài truyền thông thường tập trung vào '
                 'xung đột và nguy hiểm.'}),
 (2025, 'de39', 'predictable road behaviour',
  {'near_synonym_conditions':
   'Safe cycling hẹp hơn (chỉ người đi xe đạp); predictable road '
   'behaviour gồm cả người lái xe và người đi xe đạp, nhấn mạnh '
   'người khác đoán được ý định.'}),
 (2025, 'de97', 'vocational training',
  {'example_en': 'Vocational training suits some teenagers better '
                 'than a purely academic route.',
   'example_vi': 'Đào tạo nghề hợp với một số thanh thiếu niên hơn '
                 'lộ trình thuần học thuật.'}),
 (2026, 'de12', 'exploring outer space',
  {'vi': 'khám phá không gian vũ trụ',
   'near_synonym_conditions':
   'Outer space là không gian vũ trụ ngoài Trái Đất; space '
   'exploration là danh từ, đổi từ loại khi thay.',
   'example_vi': 'Khám phá không gian vũ trụ có thể tạo công nghệ '
                 'dùng trên Trái Đất.'}),
 (2026, 'de31', 'operational performance',
  {'vi': 'mức thực hiện trong vận hành/tác chiến',
   'near_synonym_conditions':
   'Effectiveness là mức hiệu quả; operational performance là '
   'mức/kết quả thực hiện thực tế khi vận hành, không tự nó nói '
   'hiệu quả.',
   'example_vi': 'Khác biệt có thể ảnh hưởng mức thực hiện trong '
                 'vận hành.'}),
 (2026, 'de58', 'device-independent access',
  {'near_synonym_conditions':
   'Free access là miễn phí; device-independent là không phụ '
   'thuộc một thiết bị cụ thể — vẫn có thể cần một thiết bị nào '
   'đó — không phải không cần thiết bị (device-free), và không '
   'nói về tài khoản hay chi phí.',
   'example_en': 'Device-independent access lets readers use the '
                 'same text on a phone, tablet or computer.',
   'example_vi': 'Truy cập không phụ thuộc thiết bị cho phép người '
                 'đọc dùng cùng một văn bản trên điện thoại, máy '
                 'tính bảng hoặc máy tính.'}),
 (2026, 'de94', 'interactive exhibits',
  {'vi': 'hiện vật/khu trưng bày tương tác',
   'example_vi': 'Hiện vật trưng bày tương tác khiến việc học '
                 'đáng nhớ.'}),
 (2026, 'de130', 'inhabit a perspective',
  {'vi': 'đặt mình vào góc nhìn (của người khác)',
   'near_synonym_conditions':
   'See another viewpoint là nhận thức góc nhìn khác; inhabit a '
   'perspective là trải nghiệm từ bên trong góc nhìn đó, thường '
   'khác góc nhìn của chính mình.',
   'example_vi': 'Diễn viên đặt mình vào một góc nhìn khác với '
                 'góc nhìn của chính họ khi đóng một vai.'}),
 # --- 35 minor C
 (2025, 'de3', 'practical work',
  {'vi': 'công việc thực hành',
   'example_vi': 'Đào tạo cho công việc thực hành nên nhận nhiều '
                 'ngân sách hơn.'}),
 (2025, 'de38', 'eligibility',
  {'vi': 'sự đủ điều kiện (đủ tư cách)',
   'example_vi': 'Tư cách đủ điều kiện theo tuổi có thể được kiểm '
                 'tra khi cấp bằng.'}),
 (2026, 'de117', 'eligibility',
  {'vi': 'sự đủ điều kiện (đủ tư cách)',
   'example_vi': 'Cán bộ kiểm tra sự đủ điều kiện trước khi cấp '
                 'bằng lái.'}),
 (2025, 'de59', 'corroborating evidence',
  {'vi': 'bằng chứng củng cố/xác thực',
   'example_vi': 'Khẳng định cần đối chiếu với bằng chứng củng cố.'}),
 (2026, 'de1', 'routine paperwork',
  {'vi': 'công việc giấy tờ thường quy',
   'example_vi': 'Viết tay suy giảm chủ yếu vì thiết bị số nhanh '
                 'hơn cho giao tiếp, học tập và công việc giấy tờ '
                 'thường quy.'}),
 (2026, 'de28', 'recognised evidence',
  {'vi': 'bằng chứng được công nhận',
   'example_vi': 'Bằng chứng được công nhận về năng lực giúp người '
                 'học được nhận vào.'}),
 (2026, 'de31', 'job-specific standards',
  {'vi': 'tiêu chuẩn riêng của công việc/vị trí',
   'example_vi': 'Mọi ứng viên phải đáp ứng cùng tiêu chuẩn riêng '
                 'của công việc.'}),
 (2026, 'de53', 'funding incentives',
  {'vi': 'cơ chế khuyến khích bằng tài trợ',
   'example_vi': 'Cơ chế khuyến khích từ tài trợ có thể thưởng số '
                 'lượng bài báo.'}),
 (2026, 'de53', 'negative result',
  {'vi': 'kết quả không thấy hiệu ứng (kết quả âm)',
   'example_vi': 'Kết quả không thấy hiệu ứng nhưng có căn cứ tốt '
                 'vẫn có thể đóng góp tri thức.'}),
 (2026, 'de99', 'social approval',
  {'vi': 'sự tán thành của xã hội/nhóm',
   'example_vi': 'Bài đăng trên mạng xã hội có thể giành được sự '
                 'tán thành của nhóm cho những món đồ tương tự.'}),
 (2026, 'de102', 'parental approval',
  {'vi': 'sự chấp thuận của cha mẹ',
   'near_synonym_conditions':
   'Approval là sự chấp thuận/tán thành; praise chỉ lời khen cụ thể.',
   'example_vi': 'Sự chấp thuận của cha mẹ không nên phụ thuộc '
                 'chiến thắng.'}),
 (2026, 'de110', 'original sources',
  {'vi': 'các nguồn gốc (nguồn ban đầu)',
   'example_vi': 'Nhà báo đối chiếu bài đưa tin với các nguồn gốc '
                 'trước khi xuất bản.'}),
 (2025, 'de11', 'individual initiative',
  {'near_synonym_conditions':
   'Enterprise ở đây là tinh thần chủ động, dám làm (không chỉ '
   'kinh doanh); personal enterprise gần nghĩa, individual '
   'initiative nhấn chủ động hành động của cá nhân.'}),
 (2025, 'de56', 'scientific research',
  {'near_synonym_conditions':
   'STEM research gồm khoa học, công nghệ, kỹ thuật và toán — '
   'phạm vi khác, không thay scientific research của đề (nghiên '
   'cứu khoa học nói chung).'}),
 (2025, 'de91', 'public transport',
  {'near_synonym_conditions':
   'Mass transit là thuật ngữ Anh-Mỹ cho hệ thống vận tải công '
   'cộng quy mô lớn; public transport là thuật ngữ Anh-Anh '
   'chuẩn, rộng hơn.'}),
 (2025, 'de92', 'online shopping',
  {'near_synonym_conditions':
   'Buying goods online chỉ mua hàng hóa; online shopping còn '
   'gồm dịch vụ, đặt chỗ và xem hàng mà không mua.'}),
 (2026, 'de44', 'brand awareness',
  {'example_en': 'Brand awareness grows when shoppers remember a '
                 'brand and think of it when buying.',
   'example_vi': 'Mức độ nhận biết thương hiệu tăng khi người mua '
                 'nhớ tới một thương hiệu và nghĩ đến nó khi mua sắm.'}),
 (2026, 'de51', 'compulsory schooling',
  {'example_en': 'Compulsory schooling covers the years in which '
                 'education is legally required.',
   'example_vi': 'Giáo dục bắt buộc ở trường bao gồm những năm '
                 'việc học là yêu cầu pháp lý.'}),
 (2026, 'de61', 'first-time parents',
  {'near_synonym_conditions':
   'New parents là cha mẹ mới có con (thường con đầu, nhưng có '
   'thể mới sinh thêm); first-time parents rõ lần đầu làm cha mẹ.'}),
 (2026, 'de131', 'preventive healthcare',
  {'near_synonym_conditions':
   'Disease prevention là phòng bệnh nói chung; preventive '
   'healthcare là dịch vụ y tế dự phòng gồm sàng lọc, tiêm '
   'chủng và thúc đẩy lối sống.'}),
 (2025, 'de16', 'budget a regular income',
  {'example_en': 'Young workers who budget a regular income can '
                 'plan for rent and transport.',
   'example_vi': 'Người lao động trẻ biết lập ngân sách cho thu '
                 'nhập đều đặn có thể lên kế hoạch cho tiền thuê '
                 'nhà và đi lại.'}),
 (2025, 'de45', 'government responsibility',
  {'example_vi': 'Đưa đón trẻ em là trách nhiệm của chính phủ.'}),
 (2025, 'de73', 'algorithm',
  {'example_en': 'The algorithm gives growing trends greater '
                 'exposure.',
   'example_vi': 'Thuật toán cho các xu hướng đang lớn độ hiển '
                 'thị cao hơn.'}),
 (2025, 'de105', 'reproductions',
  {'example_vi': 'Bản sao trực tuyến không truyền được kích thước '
                 'thật của tác phẩm.'}),
 (2025, 'de113', 'largely disagree',
  {'example_en': 'Many people largely disagree with the claim '
                 'that prevention should replace treatment.',
   'example_vi': 'Nhiều người phần lớn không đồng ý với khẳng '
                 'định rằng phòng ngừa nên thay thế điều trị.'}),
 (2026, 'de25', 'medical needs',
  {'example_vi': 'Nhu cầu y tế khiến việc lập kế hoạch phức tạp.'}),
 (2026, 'de67', 'digital collections',
  {'example_vi': 'Kho tài liệu số có thể thay thế một số lượt đến '
                 'trực tiếp.'}),
 (2026, 'de75', 'low-risk tasks',
  {'example_en': 'Low-risk tasks are suitable for self-study.',
   'example_vi': 'Nhiệm vụ rủi ro thấp phù hợp để tự học.'}),
 (2026, 'de92', 'fragmented attention',
  {'example_en': 'Constant short messages can produce fragmented '
                 'attention.',
   'example_vi': 'Tin nhắn ngắn liên tục có thể gây ra sự chú ý '
                 'phân mảnh.'}),
 (2026, 'de93', 'verified record',
  {'example_vi': 'Một hồ sơ đã xác minh được nhân viên hỗ trợ sử '
                 'dụng.'}),
 (2026, 'de125', 'easy-to-use phone calls',
  {'near_synonym_conditions':
   'Accessible calls là cách nói gọn; easy-to-use phone calls '
   'nhấn cuộc gọi dễ thực hiện đối với người dùng, không tự nó '
   'khẳng định thiết kế dành riêng cho người khuyết tật.',
   'example_en': 'Easy-to-use phone calls help older people '
                 'maintain family relationships despite distance.',
   'example_vi': 'Cuộc gọi điện thoại dễ thực hiện giúp người cao '
                 'tuổi duy trì quan hệ gia đình bất chấp khoảng cách.'}),
 (2025, 'de22', 'alternatives to prison',
  {'pos': 'noun phrase [pl.]'}),
 (2026, 'de90', 'standards of behaviour',
  {'pos': 'noun phrase [pl.]'}),
 (2026, 'de108', 'root causes of offending',
  {'pos': 'noun phrase [pl.]',
   'vi': 'các nguyên nhân gốc rễ của phạm tội'}),
 (2026, 'de21', 'in season',
  {'pos': 'prepositional phrase (predicative)'}),
 # --- corpus scan extra real cases
 (2026, 'de94', 'museum exhibits',
  {'vi': 'hiện vật/khu trưng bày bảo tàng'}),
 (2025, 'de97', 'academic route',
  {'example_en': 'A single academic route does not suit everyone.',
   'example_vi': 'Một lộ trình học thuật duy nhất không hợp với '
                 'mọi người.'}),
 (2026, 'de50', 'defensible level',
  {'example_en': 'Bans are suitable where risks cannot be reduced '
                 'to a defensible level.',
   'example_vi': 'Lệnh cấm phù hợp khi rủi ro không thể giảm '
                 'xuống mức có thể biện minh được.'}),
 (2025, 'de26', 'pollination',
  {'near_synonym_conditions':
   'Pollination là chuyển phấn hoa; fertilisation là thụ tinh '
   'xảy ra sau đó, không thay thế được.'}),
 (2026, 'de138', 'critical thinking',
  {'near_synonym_conditions':
   'Analytical skills là kỹ năng phân tích cấu trúc/lập luận; '
   'critical thinking rộng hơn, gồm đánh giá bằng chứng và giả '
   'định đằng sau nguồn tin.'}),
]

# ------------------------------------------- Tab3 formula merges
# person/one/programme held as fixed text so no chip mislabels
# them; source structure mirror still required at sync.
FORMULA_EDITS = [
 (2026, 'de31', 'view_a_stronger', 'b1_six_p_branch',
  'A physical [nội dung] is justified when it represents '
  'something a person must be able to do in the [nội dung].'),
 (2026, 'de96', 'view_a_stronger', 'b2_six_p_branch',
  'If a plant depends on one locally abundant [nội dung] for '
  '[nội dung], a decline in that [nội dung] can reduce the '
  '[nội dung] of seeds the plant produces.'),
 (2026, 'de131', 'completely_agree', 'b2_six_p_result',
  '[nội dung] can therefore benefit [nội dung] who never took '
  '[nội dung] in the programme themselves.'),
]

# ------------------------------------------------------ Assembly
# Full hand rechunks: (records, chunk_specs); records are
# [year, id, stance, slot, part_idx], chunk_specs [role, text].
# Joins asserted byte-exact against the original sentence part.
# Movable groups whose chunk text survives are remapped by text.
ASSEMBLY_SPECS = [
 # --- named D
 # de55 coordination severed inside complement
 [[[2026, 'de55', 'default', 'b1_six_p_detail', 0]],
  [['subject_np', 'A student hoping to qualify for a course'],
   ['verb_phrase', 'may break'],
   ['complement', 'the required standard into smaller targets'],
   ['verb_phrase', 'and check which skills still need work.']]],
 # de6 subject NP split, main verb inside PP chunk (x3)
 [[[2026, 'de6', 'largely_agree', 'b1s2', 0],
   [2026, 'de6', 'largely_disagree', 'b2s2', 0],
   [2026, 'de6', 'completely_disagree', 'b1s2', 0]],
  [['subject_np',
    'Constructing, maintaining and allocating enough homes for '
    'every eligible household'],
   ['verb_phrase', 'requires'],
   ['complement', 'substantial recurring spending'],
   ['relative_clause',
    'that must be weighed against other public needs.']]],
 # de91 main clause inside subject_np (x2)
 [[[2025, 'de91', 'largely_agree', 'b2s1', 0],
   [2025, 'de91', 'completely_agree', 'b1s1', 0]],
  [['subject_np', 'I'],
   ['verb_phrase', 'support'],
   ['complement', 'largely car-free city centres'],
   ['subordinate_clause',
    'because the environmental and social benefits are '
    'substantial.']]],
 # de85 modal+adverb severed from lexical verb
 [[[2026, 'de85', 'largely_disagree', 'b1_six_p_result', 0]],
  [['subject_np', 'The city'],
   ['verb_phrase', 'can thereby reduce'],
   ['complement', 'exposure during the current heatwave'],
   ['concession_clause',
    'while longer-term measures are still being developed.']]],
 # de95 phrasal end|up severed (x2)
 [[[2025, 'de95', 'largely_agree',
    'b2s6_de95_largely_agree_body2_primary_cons1', 0],
   [2025, 'de95', 'completely_agree', 'b1s4', 0]],
  [['subject_np', 'Two people who eat and exercise in the same way'],
   ['verb_phrase', 'can therefore still end up with'],
   ['complement', 'very different lifespans,'],
   ['adverbial',
    'depending on the genes they inherited and the care they can '
    'reach.']]],
 # de112 labs s5 relative coordination split
 [[[2025, 'de112', 'completely_agree',
    'b2g7_n15_de112_completely_agree_body2_labs_1_s5', 0]],
  [['subject_np', 'Pupils who measure, record and explain results,'],
   ['linker', 'for instance,'],
   ['verb_phrase', 'practise'],
   ['complement', 'exactly those skills every week.']]],
 # de79 conclusion second main clause labelled adverbial
 [[[2025, 'de79', 'default', 'conclusion', 0]],
  [['subject_np', 'Differences in transport choices'],
   ['verb_phrase', 'reflect'],
   ['complement', 'urban layout and cycling infrastructure,'],
   ['main_clause',
    'but where conditions allow, shifting from cars to bicycles '
    'is the more beneficial direction for health, congestion and '
    'the environment.']]],
 # de87 conclusion part1 coordination severed in complement
 [[[2026, 'de87', 'largely_disagree', 'conclusion', 1]],
  [['subject_np', 'Standards-based disclosure with safeguards'],
   ['verb_phrase', 'can protect'],
   ['complement', 'victims'],
   ['verb_phrase', 'and restrain unverified allegations'],
   ['adverbial',
    'while still publishing the detail that holds institutions '
    'to account and alerts people to a risk.']]],
 # de86 intro1 ought severed from to-infinitive (x4)
 [[[2025, 'de86', 'largely_agree', 'intro1', 0],
   [2025, 'de86', 'largely_disagree', 'intro1', 0],
   [2025, 'de86', 'completely_agree', 'intro1', 0],
   [2025, 'de86', 'completely_disagree', 'intro1', 0]],
  [['subject_np', 'Governments,'],
   ['main_clause', 'some believe,'],
   ['verb_phrase', 'ought to meet'],
   ['complement', "university students' tuition charges in full."]]],
 # --- scan: modal/aux severed from lexical verb
 [[[2025, 'de22', 'view_b_stronger', 'b1s2', 0],
   [2025, 'de22', 'integrated', 'b1s2', 0]],
  [['prepositional_phrase', 'On this view,'],
   ['subject_np', 'custody'],
   ['verb_phrase', 'should apply'],
   ['complement',
    'to every lawbreaker, not only to serious violent offenders:'],
   ['main_clause',
    'keeping offenders in prison protects others during their '
    'sentences'],
   ['adverbial', 'while acknowledging the harm suffered by victims.']]],
 [[[2025, 'de35', 'largely_agree', 'b2s2', 0]],
  [['main_clause',
    'Providers rarely disclose the full costs behind a trip, so '
    'travellers'],
   ['verb_phrase', 'must rely on'],
   ['complement', 'marketing claims they cannot check'],
   ['verb_phrase', 'and cannot control'],
   ['complement', 'how their money is actually used.']]],
 [[[2025, 'de35', 'completely_disagree', 'b1s4', 0]],
  [['subject_np', 'Considerate conduct and locally directed spending'],
   ['verb_phrase', 'can both support'],
   ['complement', 'residents'],
   ['adverbial',
    'while protecting the distinctive character of a destination.']]],
 [[[2025, 'de65', 'largely_agree', 'b2s4', 0],
   [2025, 'de65', 'largely_disagree', 'b1s4', 0]],
  [['subject_np',
    'Whether through professional achievements or creative '
    'contributions to others, meaningful work'],
   ['verb_phrase', 'can reinforce'],
   ['complement', "a person's sense of usefulness and purpose."]]],
 # Integrator: rechunk final chunking folded in (coordinated
 # VP split out of complement) so reruns stay zero-change.
 [[[2025, 'de81', 'integrated', 'b2s3', 0]],
  [['adverbial', 'By taxing clearly unhealthy products,'],
   ['subject_np', 'governments'],
   ['verb_phrase', 'can both reduce'],
   ['complement', 'consumption'],
   ['verb_phrase',
    'and use the revenue to subsidise fruit and vegetables.']]],
 [[[2025, 'de84', 'largely_agree', 'intro1', 0],
   [2025, 'de84', 'largely_disagree', 'intro1', 0],
   [2025, 'de84', 'completely_agree', 'intro1', 0]],
  [['subject_np', 'Personal-finance skills such as saving and budgeting'],
   ['verb_phrase', 'should,'],
   ['main_clause', 'it is argued,'],
   ['verb_phrase', 'be taught'],
   ['complement', 'to every school pupil.']]],
 [[[2025, 'de109', 'default', 'b1s5', 0]],
  [['subject_np', 'An adult child working in another city, for example,'],
   ['verb_phrase', 'may only visit'],
   ['complement', 'at weekends,'],
   ['condition_clause', 'even if a parent needs daily help.']]],
 [[[2025, 'de112', 'largely_agree', 'b1s2', 0]],
  [['adverbial', 'Without extra investment,'],
   ['subject_np', 'pupils in poorer schools'],
   ['verb_phrase', 'may only read'],
   ['complement', 'about experiments'],
   ['adverbial', 'instead of doing them.']]],
 [[[2025, 'de114', 'default', 'b2s1', 0]],
  [['subject_np', 'Schools and universities'],
   ['verb_phrase', 'can both make'],
   ['complement', 'this transition easier.']]],
 # Integrator: rechunk final chunking folded in.
 [[[2026, 'de6', 'largely_agree', 'b2_six_p_result', 0],
   [2026, 'de6', 'largely_disagree', 'b1_six_p_result', 0]],
  [['prepositional_phrase', 'With those basics in place,'],
   ['subject_np', 'they'],
   ['verb_phrase', 'can more easily keep'],
   ['complement', 'appointments,'],
   ['verb_phrase', 'receive correspondence'],
   ['verb_phrase',
    'and make regular contact with support services.']]],
 [[[2026, 'de7', 'largely_disagree', 'b2_six_p_branch', 0],
   [2026, 'de7', 'largely_agree', 'b1_six_p_branch', 0]],
  [['subject_np', 'Two people in their thirties'],
   ['verb_phrase', 'may both want'],
   ['complement', 'a reliable washing machine,'],
   ['main_clause',
    'but only one may be able to pay more for a model that will '
    'last longer.']]],
 [[[2026, 'de15', 'largely_agree', 'b1_six_p_detail', 0],
   [2026, 'de15', 'largely_disagree', 'b2_six_p_detail', 0],
   [2026, 'de15', 'completely_disagree', 'b1_six_p_detail', 0]],
  [['prepositional_phrase', 'On a busy route,'],
   ['subject_np', 'many commuters'],
   ['verb_phrase', 'may each drive'],
   ['complement',
    'a short distance that a sufficiently reliable bus service '
    'could cover.']]],
 [[[2026, 'de15', 'completely_agree', 'b2s2', 0]],
  [['subject_np', 'Outside well-served urban centres, people'],
   ['verb_phrase', 'may rely on'],
   ['complement',
    'a car to reach work, school or healthcare at the hours they '
    'actually need to travel.']]],
 [[[2026, 'de20', 'default', 'b2_six_p_detail', 0]],
  [['subject_np', 'Individually, several small farms'],
   ['verb_phrase', 'might each be'],
   ['complement',
    'unable to supply the volume or frequency that a supermarket '
    'requires.']]],
 [[[2026, 'de27', 'largely_agree', 'b1_six_p_result', 0],
   [2026, 'de27', 'largely_disagree', 'b2_six_p_result', 0],
   [2026, 'de27', 'completely_disagree', 'b1_six_p_result', 0]],
  [['condition_clause',
    'If the company can change those arrangements whenever its '
    'priorities change,'],
   ['subject_np', 'residents'],
   ['verb_phrase', 'cannot count on'],
   ['complement', 'the facility'],
   ['subordinate_clause',
    'as they would on a public service.']]],
 [[[2026, 'de60', 'largely_disagree', 'b1_six_p_result', 0]],
  [['subject_np', 'Keeping a few individuals elsewhere'],
   ['verb_phrase', 'would not by itself restore'],
   ['complement',
    'the conditions needed for a self-sustaining population.']]],
 [[[2026, 'de63', 'largely_disagree', 'b1_six_p_result', 0],
   [2026, 'de63', 'largely_agree', 'b2_six_p_result', 0]],
  [['subject_np', 'Drivers who can readily change their speed'],
   ['verb_phrase', 'may respond'],
   ['complement', 'before they receive another penalty.']]],
 [[[2026, 'de70', 'largely_agree', 'intro1', 0],
   [2026, 'de70', 'largely_disagree', 'intro1', 0]],
  [['subject_np', 'Every new father,'],
   ['main_clause', 'it is argued,'],
   ['verb_phrase', 'ought to have'],
   ['complement',
    'a legal right to leave from his job around the birth of his '
    'baby.']]],
 [[[2026, 'de78', 'agree', 'intro1', 0],
   [2026, 'de78', 'disagree', 'intro1', 0]],
  [['subject_np', 'Pupils who show little natural flair for languages,'],
   ['main_clause', 'it is argued,'],
   ['verb_phrase', 'ought not to be compelled'],
   ['complement', 'to learn one from another country.']]],
 [[[2026, 'de83', 'largely_disagree', 'intro1', 0],
   [2026, 'de83', 'largely_agree', 'intro1', 0]],
  [['subject_np', 'Whether galleries and museums'],
   ['verb_phrase', 'ought to favour'],
   ['complement',
    "exhibits about their own nation's past and traditions over "
    'material from abroad'],
   ['verb_phrase', 'is'],
   ['complement', 'disputed.']]],
 [[[2026, 'de97', 'largely_agree', 'b1_six_p_branch', 0],
   [2026, 'de97', 'largely_disagree', 'b2_six_p_branch', 0],
   [2026, 'de97', 'completely_disagree', 'b1_six_p_branch', 0]],
  [['condition_clause', 'If a train is cancelled,'],
   ['subject_np', 'a parent travelling home'],
   ['verb_phrase', 'can alert'],
   ['complement', 'the person waiting to hand over childcare.']]],
 [[[2026, 'de107', 'negative', 'intro1', 0],
   [2026, 'de107', 'positive', 'intro1', 0]],
  [['subject_np', 'Shopping, employment and conversation'],
   ['verb_phrase', 'can all happen'],
   ['complement', 'through a screen nowadays,'],
   ['main_clause',
    'so a person could get by with no in-person encounters at all.']]],
 [[[2026, 'de120', 'largely_disagree', 'intro1', 0],
   [2026, 'de120', 'largely_agree', 'intro1', 0]],
  [['subordinate_clause',
    'Because a degree chiefly rewards the graduate personally '
    'rather than the wider community,'],
   ['subject_np', 'undergraduates'],
   ['verb_phrase', 'ought to meet'],
   ['complement', 'the entire expense themselves.']]],
 # Integrator: rechunk final chunking folded in.
 [[[2026, 'de140', 'integrated', 'b2s2', 0]],
  [['subject_np', 'Choice within that room'],
   ['verb_phrase', 'can increase'],
   ['complement', 'motivation'],
   ['verb_phrase',
    'and let people develop specialised talents that central '
    'planners could not predict,'],
   ['adverbial', 'without removing the shared core.']]],
 [[[2026, 'de142', 'view_b_stronger', 'intro1', 0],
   [2026, 'de142', 'integrated', 'intro1', 0],
   [2026, 'de142', 'view_a_stronger', 'intro1', 0]],
  [['subject_np', 'Whether giving'],
   ['verb_phrase', 'should stay'],
   ['complement', "within a donor's own borders"],
   ['verb_phrase',
    'or follow the greatest need wherever it arises'],
   ['verb_phrase', 'divides opinion.']]],
 [[[2026, 'de143', 'largely_disagree', 'b1_six_p_detail', 0],
   [2026, 'de143', 'largely_agree', 'b2_six_p_detail', 0]],
  [['subject_np', 'Trees planted along that route'],
   ['verb_phrase', 'can shade'],
   ['complement', 'the pavement as they mature.']]],
 # --- scan: phrasal particle severed
 [[[2025, 'de75', 'integrated', 'b2_synthesis_c', 0]],
  [['subject_np', 'Reducing class size'],
   ['verb_phrase', 'pays off'],
   ['complement', 'most'],
   ['subordinate_clause',
    'when teachers use the extra attention for speaking practice '
    'and targeted feedback;'],
   ['main_clause',
    'simply placing fewer pupils in an unchanged lecture format '
    'may offer little advantage.']]],
 [[[2025, 'de97', 'completely_disagree', 'b2s1', 0]],
  [['subject_np', 'A universal school-leaving age'],
   ['verb_phrase', 'can also hold back'],
   ['complement', 'teenagers'],
   ['relative_clause',
    'who are ready for recognised training outside school.']]],
 [[[2026, 'de26', 'largely_disagree', 'b1_six_p_detail', 0],
   [2026, 'de26', 'largely_agree', 'b2_six_p_detail', 0]],
  [['condition_clause', 'If ordinary wages cover the rent,'],
   ['subject_np', 'the worker'],
   ['verb_phrase', 'can turn down'],
   ['complement',
    'some overtime without immediately risking an essential '
    'payment.']]],
 [[[2026, 'de44', 'largely_agree', 'b2s2', 0],
   [2026, 'de44', 'largely_disagree', 'b1s2', 0]],
  [['subject_np', 'Consumers'],
   ['verb_phrase', 'can draw up'],
   ['complement', 'criteria in advance'],
   ['verb_phrase',
    'or rely on prior experience, limiting what an advert can '
    'change.']]],
 [[[2026, 'de62', 'integrated', 'b1_six_p_detail', 0],
   [2026, 'de62', 'view_a_stronger', 'b2_six_p_detail', 0],
   [2026, 'de62', 'view_b_stronger', 'b1_six_p_detail', 0]],
  [['subject_np', 'An applicant from a household with little spare income'],
   ['verb_phrase', 'may turn down'],
   ['complement', 'a place'],
   ['subordinate_clause', 'because its immediate cost is clear'],
   ['main_clause', 'and the future return is uncertain.']]],
 [[[2026, 'de104', 'integrated', 'b2_six_p_branch', 0],
   [2026, 'de104', 'view_a_stronger', 'b1_six_p_branch', 0],
   [2026, 'de104', 'view_b_stronger', 'b2_six_p_branch', 0]],
  [['subject_np', 'Someone who wants to swim regularly'],
   ['verb_phrase', 'may give up'],
   ['condition_clause', 'if the nearest pool is expensive'],
   ['verb_phrase', 'and requires a long bus journey.']]],
 [[[2026, 'de106', 'largely_agree', 'intro1', 0],
   [2026, 'de106', 'largely_disagree', 'intro1', 0]],
  [['subject_np', 'Historical objects,'],
   ['main_clause', 'it is argued,'],
   ['verb_phrase', 'should be sent back'],
   ['complement', 'to their country of origin.']]],
 [[[2026, 'de149', 'default', 'b1_six_p_detail', 0]],
  [['subject_np', 'The new cars'],
   ['verb_phrase', 'take up'],
   ['complement',
    'space that would otherwise allow buses and other vehicles '
    'to move through the same junctions.']]],
 # --- scan: main clause inside subject_np
 [[[2025, 'de70', 'completely_agree', 'conclusion', 0]],
  [['subject_np', 'I'],
   ['verb_phrase', 'support'],
   ['complement', 'free basic housing for those unable to afford it'],
   ['subordinate_clause',
    'because it meets an essential need and creates a more '
    'stable foundation for education and employment.']]],
 [[[2025, 'de97', 'completely_agree', 'conclusion', 0]],
  [['subject_np', 'I'],
   ['verb_phrase', 'support'],
   ['complement', 'schooling until 18 for everyone'],
   ['subordinate_clause',
    'because the additional time helps students complete '
    'qualifications and can reduce some disadvantages of leaving '
    'early.']]],
 [[[2026, 'de51', 'completely_agree', 'conclusion', 0]],
  [['subject_np', 'I'],
   ['verb_phrase', 'support'],
   ['complement',
    'compulsory full-time schooling until at least 18, including '
    'full-time vocational programmes,'],
   ['subordinate_clause',
    'because it gives young people time to qualify and can reduce '
    'disadvantages linked to leaving early.']]],
 [[[2026, 'de112', 'default', 'b2_six_p_branch', 0]],
  [['subject_np', 'Throwing away a fan because one control has failed'],
   ['verb_phrase', 'also discards'],
   ['complement',
    'the working motor, metal frame and other usable components.']]],
 [[[2026, 'de127', 'completely_agree', 'conclusion', 0]],
  [['subject_np', 'I'],
   ['verb_phrase', 'support'],
   ['complement', 'full public funding of university tuition'],
   ['subordinate_clause',
    'because reducing financial barriers can make access fairer '
    'and expand the skilled workforce.']]],
 [[[2026, 'de144', 'integrated', 'b2s1', 0]],
  [['subject_np', 'Unjustified extremes'],
   ['verb_phrase', 'need'],
   ['complement', 'a government check'],
   ['subordinate_clause',
    'because very large income gaps can weaken perceptions of '
    'fairness and social cohesion.']]],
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
        para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
        for field, value in fields.items():
            if para[field] != value:
                changed += 1
            para[field] = value
    report["tab1_edits"] = len(TAB1_EDITS)
    report["tab1_fields_changed"] = changed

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
        recs = [t for t in prompts[(year, pid)]["stances"][stance]
                ["tab3_sentence_structure"] if t["slot"] == slot]
        assert len(recs) == 1, (year, pid, stance, slot, len(recs))
        return recs[0]

    # Tab3 formula merges
    for year, pid, stance, slot, formula in FORMULA_EDITS:
        tab3_rec(year, pid, stance, slot)["formula"] = formula
    report["formula_edits"] = len(FORMULA_EDITS)

    # Assembly full hand rechunks (exact records/parts).
    # Movable groups whose chunk text survives the rechunk are
    # remapped to the new chunk id; dropped groups are counted.
    n_asm = 0
    movable_kept = 0
    movable_dropped = 0
    for records, chunk_specs in ASSEMBLY_SPECS:
        for year, pid, stance, slot, part_idx in records:
            rec = tab3_rec(year, pid, stance, slot)
            assembly = rec["assembly"]
            parts = assembly if isinstance(assembly, list) else [assembly]
            assert part_idx < len(parts), (year, pid, stance, slot)
            old = parts[part_idx]
            old_join = " ".join(c["text"] for c in old["chunks"])
            chunks = [{"id": f"c{i + 1}", "role": role, "text": text}
                      for i, (role, text) in enumerate(chunk_specs)]
            assert 3 <= len(chunks) <= 6, (year, pid, slot, len(chunks))
            joined = " ".join(c["text"] for c in chunks)
            if joined != old_join:
                # Synced-tree rerun: EN hand rewrite changed the
                # sentence; sync phase owns the chunking.
                continue
            text_to_id = {c["text"]: c["id"] for c in chunks}
            old_id_to_text = {c["id"]: c["text"] for c in old["chunks"]}
            movable_groups = []
            movable_ids = []
            for group in old.get("movable", []):
                if all(old_id_to_text[i] in text_to_id
                       for i in group["ids"]):
                    new_ids = [text_to_id[old_id_to_text[i]]
                               for i in group["ids"]]
                    variants = {}
                    for old_id, new_id in zip(group["ids"], new_ids):
                        if old_id in group.get("variants", {}):
                            variants[new_id] = group["variants"][old_id]
                    movable_groups.append(
                        {"ids": new_ids, "variants": variants})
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
                               "equivalent": old.get("equivalent", [])}
            rec["assembly"] = parts if isinstance(assembly, list) \
                else parts[0]
            n_asm += 1
    report["assembly_specs"] = len(ASSEMBLY_SPECS)
    report["assembly_parts_rechunked"] = n_asm
    report["assembly_movable_groups_kept"] = movable_kept
    report["assembly_movable_groups_dropped"] = movable_dropped

    # Every assembly join in the corpus must reproduce its
    # sentence byte-exactly when chunks are space-joined in order.
    join_bad = []
    n_records = 0
    n_parts = 0
    for p in d["prompts"]:
        for stance, s in p["stances"].items():
            for t in s["tab3_sentence_structure"]:
                n_records += 1
                parts = t["assembly"] if isinstance(t["assembly"], list) \
                    else [t["assembly"]]
                n_parts += len(parts)
                joined = " ".join(
                    " ".join(c["text"] for c in part["chunks"])
                    for part in parts)
                if joined != t["example_en"]:
                    join_bad.append((p["year"], p["id"], stance, t["slot"]))
    report["assembly_join_mismatch_corpus"] = len(join_bad)
    assert not join_bad, join_bad[:10]

    # Overlay counts recount (honest): paraphrases/vocab/cloze/
    # assembly records+parts must match the stored counts; this
    # round changes none of them.
    recount = {
        "prompts": len(d["prompts"]),
        "vocab_items": sum(len(p["tab2_vocabulary"])
                           for p in d["prompts"]),
        "paraphrases": sum(len(p["tab1_paraphrase"]["paraphrases"])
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
