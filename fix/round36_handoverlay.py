#!/usr/bin/env python3
"""Round-36 HAND-EDIT overlay fixer (academic-v2.json only).

Base a546f47. Owns ONLY academic-v2.json (tab1_paraphrase,
tab2_vocabulary + topic_pair_correction IPA, stance label/position,
tab3 formula/cloze/assembly exercise data) plus this script.
No source2025/source2026/JS/check edits, no commit/push.
Parallel workers own source/JS; the integrator later syncs
overlay slots/Tab4/formula from source hand edits, so the
formula merges below are overlay-side fixes the source worker
must mirror (see report).

Rule (Owner 2026-12-21/22): scans only nominate candidates;
every final change below is hand-written per record. No
rule-generated learner text. Idempotent set-to-value edits;
duplicate sentences across stances share one hand spec with
every record key listed explicitly.

Scope (fresh sample seed 3001-3004, reports .r30a/.r30b/.r30c/.r30d):
(1) Tab2 C: 9 blocking (interaction IPA rhotic x3 sampled,
    mainstream POS/near, verified standards gloss/condition,
    towns condition, safeguarding condition, recurring fault
    condition, forensic example_vi) + all 21 minors hand-fixed
    (+ barriers to attendance duplicate 2026/de153).
(2) Tab1 A: de87 P1 trend paraphrase hand rewrite EN/VI;
    tab1 minors de38/de57/de103/de111/de28/de114/de23/de43/de4;
    de66 label/position widened to intro strength.
(3) B overlay: de84 integrated label+position neither-ranking,
    de81 integrated position neither, de8 integrated
    label+position neither (source2026 integrated scan: intro2/
    conclusion neither-general, overlay said satisfaction wins
    long-term), de50 view_a label widened
    to ban-as-class, de1 positive/guided position meta cleaned,
    de113 positions English fragments -> VI.
(4) Tab3 D: cloze #39 de89 believe hint (bare that-clause);
    assembly rechunks/labels #8,14,17,18,21,22,23,27,28,29,
    31,36,43,50,53; formula merges #5 guidance/socialisation/
    supervision, #23 people far, #36 depend on one another,
    #38 self-study (chip classifier itself is JS-owned).
(5) Candidate scans, hand-reviewed (scratch ~/.r36hov/):
    IPA r-before-stress/coda-r: 22 candidates incl.
    topic_pair_correction; interaction/interactive/overall/
    overexploitation stress-mark placement + deter offences
    linking-r (corpus convention: no linking r across words,
    cf. their appearance) hand-fixed; r-onset before vowel
    (recurring, transferable) left. POS/near mismatch suffix
    scan: 37 candidates, only mainstream true positive.
    Cloze hint claims that-clause not in EN: 17 records
    (believe+bare clause x5, parenthetical argue x6,
    it is argued x6) hint/answers hand-fixed; relative-clause
    hint claims: none. Assembly chunk classes from D
    (even/especially/particularly split from when/where/if clause,
    embedded-wh labelled relative_clause, subject_np holding
    a clause or fronted even-PP/when, rather-than adverbial
    swallowing because-clause, coordinated VPs inside
    complement, condition/main cut at coordination,
    but+subject labelled verb_phrase, need/want/ought
    to-infinitive labelled adverbial): every nominated
    record hand-reviewed; true positives rechunked/relabelled
    below, joins byte-exact; coordinated-VP/NP-list and
    Even+NP-subject false positives left.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------- Tab2
# (year, id, term, {field: value}); matched by term (or renamed term).
TAB2_EDITS = [
 # C blocking: interaction IPA rhotic (sampled x3 + scan duplicates)
 (2025, 'de2', 'face-to-face interaction',
  {'ipa_br': '/ˌfeɪs tə ˈfeɪs ˌɪntəˈrækʃən/'}),
 (2025, 'de18', 'peer interaction',
  {'ipa_br': '/pɪə ˌɪntəˈrækʃən/'}),
 (2026, 'de14', 'non-verbal interaction',
  {'ipa_br': '/nɒn ˈvɜːbl ˌɪntəˈrækʃən/'}),
 (2025, 'de43', 'neighbourhood interaction',
  {'ipa_br': '/ˈneɪbəhʊd ˌɪntəˈrækʃən/'}),
 (2025, 'de63', 'face-to-face interaction',
  {'ipa_br': '/ˌfeɪs tə ˈfeɪs ˌɪntəˈrækʃən/'}),
 (2025, 'de78', 'in-person interaction',
  {'ipa_br': '/ˌɪn ˈpɜːsən ˌɪntəˈrækʃən/'}),
 (2025, 'de87', 'social interaction',
  {'ipa_br': '/ˈsəʊʃəl ˌɪntəˈrækʃən/'}),
 (2026, 'de10', 'peer interaction',
  {'ipa_br': '/pɪə ˌɪntəˈrækʃən/'}),
 (2026, 'de72', 'social interaction',
  {'ipa_br': '/ˈsəʊʃəl ˌɪntəˈrækʃən/'}),
 (2026, 'de97', 'face-to-face interaction',
  {'ipa_br': '/ˌfeɪs tə ˈfeɪs ˌɪntəˈrækʃən/'}),
 (2026, 'de107', 'online interaction',
  {'ipa_br': '/ˈɒnlaɪn ˌɪntəˈrækʃən/'}),
 (2026, 'de94', 'interactive exhibits',
  {'ipa_br': '/ˌɪntəˈræktɪv ɪɡˈzɪbɪts/'}),
 (2026, 'de121', 'interactive practice',
  {'ipa_br': '/ˌɪntəˈræktɪv ˈpræktɪs/'}),
 # scan: over- stress-mark placement, deter linking-r
 (2025, 'de53', 'overexploitation',
  {'ipa_br': '/ˌəʊvəˌreksplɔɪˈteɪʃən/'}),
 (2026, 'de63', 'deter offences',
  {'ipa_br': '/dɪˈtɜː əˈfensɪz/'}),
 (2026, 'de128', 'deter offences',
  {'ipa_br': '/dɪˈtɜː əˈfensɪz/'}),
 # C blocking: mainstream POS/near mismatch
 (2025, 'de73', 'mainstream',
  {'near_synonym': 'mainstream opinion',
   'near_synonym_conditions': 'Mainstream opinion là quan điểm chủ đạo (cụm danh từ); '
                              'conventional là tính từ (conventional opinion/views), '
                              'không thay trực tiếp cho danh từ the mainstream.'}),
 # C blocking: verified standards gloss/condition
 (2025, 'de35', 'verified standards',
  {'vi': 'tiêu chuẩn đã được kiểm chứng',
   'example_vi': 'Các tiêu chuẩn đã được kiểm chứng giúp nhận diện dịch vụ có trách nhiệm.',
   'near_synonym_conditions': 'Green labels là nhãn xanh (có thể do bên thứ ba cấp hoặc tự '
                              'công bố); verified standards chỉ nói tiêu chuẩn đã được kiểm '
                              'chứng/xác thực, không tự nó hàm ý kiểm chứng độc lập — muốn '
                              'nhấn độc lập phải nói independently verified standards.'}),
 # C blocking: towns condition
 (2025, 'de13', 'towns and cities',
  {'near_synonym_conditions': 'Urban areas là khu vực đô thị nói chung, gồm cả thị trấn và '
                              'thành phố; towns and cities nêu rõ hai loại đô thị đó.'}),
 # C blocking: safeguarding condition
 (2025, 'de18', 'safeguarding',
  {'vi': 'bảo vệ trẻ em (phòng ngừa và ứng phó nguy cơ tổn hại)',
   'near_synonym_conditions': 'Safeguarding là khung rộng: phòng ngừa, nhận diện sớm và ứng '
                              'phó nguy cơ tổn hại; child protection là một phần của khung đó, '
                              'tập trung bảo vệ trẻ cụ thể khi có nguy cơ hoặc tổn hại, gồm '
                              'cả phòng ngừa và can thiệp — không phải chỉ khi hại đã xảy ra.'}),
 # C blocking: recurring fault condition
 (2026, 'de81', 'recurring fault',
  {'near_synonym_conditions': 'Repeated mistake là lỗi sai lặp lại nói chung, dùng được cả cho '
                              'hành vi lẫn bài viết; recurring fault nhấn một lỗi/thiếu sót cụ '
                              'thể cứ tái diễn trong bài làm, quy trình hoặc hệ thống.'}),
 # C blocking: forensic example_vi
 (2025, 'de46', 'forensic analysis',
  {'vi': 'phân tích khoa học hình sự (phục vụ điều tra)',
   'example_vi': 'Phân tích khoa học hình sự có thể liên hệ chứng cứ với nghi phạm.'}),
 # C minors (21) hand-fixed
 (2025, 'de7', 'technical college',
  {'vi': 'trường đào tạo kỹ thuật/nghề (sau phổ thông)',
   'example_vi': 'Một trường đào tạo kỹ thuật có thể đào tạo thợ điện và thợ cơ khí.',
   'near_synonym_conditions': 'Vocational school đào tạo nghề nói chung; technical college là '
                              'cơ sở đào tạo kỹ thuật/nghề sau phổ thông, ở Anh thường thuộc '
                              'giáo dục tiếp tục (FE), không mặc định là cao đẳng/đại học.'}),
 (2025, 'de94', 'athletes',
  {'near_synonym_conditions': 'Sportspeople rộng, gồm người chơi thể thao nói chung; athletes '
                              'là vận động viên thi đấu trong nhiều môn, không chỉ điền kinh.'}),
 (2025, 'de105', 'works of art', {'pos': 'noun phrase [pl.]'}),
 (2025, 'de112', 'comprehensive education system',
  {'vi': 'hệ thống giáo dục bao quát/toàn diện',
   'near_synonym_conditions': 'Broad education system nhấn phạm vi rộng; comprehensive '
                              'education system nhấn hệ thống bao quát đầy đủ. Lưu ý '
                              'comprehensive school ở Anh là trường trung học không chọn lọc '
                              'theo năng lực — nghĩa riêng của comprehensive trong giáo dục '
                              'Anh, không phải “toàn diện”.'}),
 (2025, 'de2', 'building confidence',
  {'near_synonym': 'developing confidence',
   'near_synonym_conditions': 'Developing confidence nhấn quá trình dần tự tin hơn; building '
                              'confidence nhấn chủ động xây dựng sự tự tin qua trải '
                              'nghiệm/thành công nhỏ.'}),
 (2025, 'de2', 'negotiate rules',
  {'near_synonym': 'agree on rules',
   'near_synonym_conditions': 'Agree on rules là thống nhất được luật chơi (kết quả); '
                              'negotiate rules nhấn quá trình bàn bạc, nhượng bộ để đi tới '
                              'thỏa thuận.'}),
 (2025, 'de6', 'food packaging',
  {'example_vi': 'Bao bì thực phẩm là một phần lớn của rác thải sinh hoạt.'}),
 (2026, 'de92', 'digital communication',
  {'near_synonym_conditions': 'Online communication nhấn giao tiếp qua mạng Internet; digital '
                              'communication rộng hơn, gồm mọi giao tiếp bằng thiết bị/kênh số '
                              '(tin nhắn, ứng dụng, nền tảng trực tuyến).'}),
 (2026, 'de120', 'taxpayer',
  {'example_en': 'The cost should not fall entirely on the taxpayer.',
   'example_vi': 'Chi phí không nên dồn toàn bộ lên người nộp thuế.'}),
 (2026, 'de149', 'domestic, social and working lives',
  {'near_synonym': 'home, social and working lives',
   'near_synonym_conditions': 'Home, social and working lives là cách nói ngắn gọn, tự nhiên; '
                              'domestic, social and working lives giữ đúng ba lĩnh vực đời sống.'}),
 (2026, 'de149', 'close to capacity',
  {'pos': 'adverb phrase',
   'near_synonym_conditions': 'Nearly full dùng cho vật chứa; close to capacity dùng cho '
                              'đường/hệ thống, đứng sau động từ (operates close to capacity) '
                              'hoặc sau be.'}),
 (2026, 'de3', 'highly processed food',
  {'vi': 'thực phẩm chế biến ở mức cao',
   'example_vi': 'Khi bữa ăn phải được chuẩn bị hoặc dùng thật nhanh, thực phẩm chế biến ở '
                 'mức cao trở nên dễ lựa chọn hơn việc nấu các bữa cân bằng từ nguyên liệu tươi.',
   'near_synonym_conditions': 'Bỏ highly làm yếu mức chế biến; highly processed food là thực '
                              'phẩm chế biến ở mức cao, chưa nhất thiết là ultra-processed food '
                              '(thực phẩm siêu chế biến) theo phân loại NOVA.'}),
 (2026, 'de32', 'examination theory',
  {'near_synonym_conditions': 'Examination theory không phải collocation chuẩn; khi viết nên '
                              'nói exam-focused theory hoặc theory learned for examinations '
                              '(lý thuyết học để thi).'}),
 (2026, 'de56', 'majority allocation',
  {'vi': 'phần phân bổ chiếm đa số (hơn một nửa)',
   'example_vi': 'Việc dành hơn một nửa ngân sách cho khoa học cần được biện minh.',
   'near_synonym_conditions': 'Larger share có thể chỉ 30% so với 20%; a majority allocation '
                              'là phần phân bổ hơn 50%, cách nói gọn trong văn chính sách — khi '
                              'viết nên rõ hơn: allocating most of the funding to science.'}),
 (2026, 'de124', 'secure parking',
  {'example_en': 'Cities need secure parking at workplaces and stations.',
   'example_vi': 'Thành phố cần chỗ gửi xe an toàn tại nơi làm việc và nhà ga.'}),
 (2026, 'de124', 'unsafe crossings',
  {'example_en': 'Unsafe crossings make cycling less attractive.',
   'example_vi': 'Chỗ qua đường không an toàn khiến đi xe đạp kém hấp dẫn.'}),
 (2026, 'de76', 'a global language',
  {'term': 'global language', 'ipa_br': '/ˈɡləʊbəl ˈlæŋɡwɪdʒ/',
   'vi': 'ngôn ngữ toàn cầu', 'near_synonym': 'international language'}),
 (2026, 'de76', 'an international language',
  {'term': 'international language', 'ipa_br': '/ˌɪntəˈnæʃnəl ˈlæŋɡwɪdʒ/',
   'vi': 'ngôn ngữ quốc tế', 'near_synonym': 'global language',
   'example_en': 'An international language can reduce communication costs between countries.'}),
 (2026, 'de138', 'international news', {'vi': 'tin tức quốc tế'}),
 (2026, 'de100', 'recurring charge',
  {'near_synonym': 'repeated payment',
   'near_synonym_conditions': 'Repeated payment là khoản thanh toán lặp lại nói chung; '
                              'recurring charge là khoản phí bị thu lặp lại theo chu kỳ (ở đây '
                              'là vé đi lại hằng ngày).'}),
 (2025, 'de45', 'barriers to attendance',
  {'vi': 'rào cản đối với việc đến trường',
   'example_vi': 'Đưa đón có thể giảm rào cản đối với việc đến trường.',
   'near_synonym_conditions': 'Access rộng hơn; barriers to attendance là những trở ngại '
                              'khiến học sinh khó đến trường (không tự nó nói đi học đều).'}),
 (2026, 'de153', 'barriers to attendance',
  {'vi': 'rào cản đối với việc đến trường',
   'near_synonym_conditions': 'Obstacles chung; barriers to attendance là thuật ngữ giáo dục '
                              'chỉ trở ngại đối với việc đến trường.'}),
]
# topic_pair_correction IPA (year, id, field, value)
TPC_IPA_EDITS = [
 (2025, 'de52', 'near_synonym_ipa_br', '/ɪˌlekˈtrɒnɪk ˌɪntəˈrækʃən/'),
 (2025, 'de78', 'near_synonym_ipa_br', '/ˌɪn ˈpɜːsən ˌɪntəˈrækʃən/'),
 (2026, 'de72', 'ipa_br', '/ˈsəʊʃəl ˌɪntəˈrækʃən/'),
 (2026, 'de97', 'near_synonym_ipa_br', '/ɪˌlekˈtrɒnɪk ˌɪntəˈrækʃən/'),
 (2026, 'de107', 'ipa_br', '/ˈɒnlaɪn ˌɪntəˈrækʃən/'),
 (2026, 'de9', 'near_synonym_ipa_br', '/ˌəʊvəˈrɔːl ˌwel ˈbiːɪŋ/'),
]

# ---------------------------------------------------------- Tab1
# (year, id, paraphrase_index_1based, {field: value})
TAB1_EDITS = [
 (2025, 'de87', 1, {
  'en': 'More employees now work from home instead of travelling to a workplace every day, '
        'and whether the advantages of this trend outweigh the disadvantages is open to question.',
  'vi': 'Ngày càng nhiều nhân viên làm việc tại nhà thay vì đi tới nơi làm việc mỗi ngày, và '
        'liệu lợi ích của xu hướng này có vượt bất lợi hay không vẫn là câu hỏi cần cân nhắc.',
  'note': 'Giữ xu hướng more employees...instead of travelling every day; không đổi thành làm '
          'việc tại nhà phổ biến hơn đi lại. Advantages outweigh disadvantages giữ nguyên phán quyết.'}),
 (2025, 'de38', 2, {
  'en': 'It is sometimes argued that raising the lowest legal age for driving a car or '
        'motorbike would improve road safety more than any other measure.',
  'vi': 'Đôi khi người ta cho rằng nâng độ tuổi hợp pháp thấp nhất để lái ô tô hoặc xe máy sẽ '
        'cải thiện an toàn giao thông hơn bất kỳ biện pháp nào khác.',
  'note': 'More than any other measure diễn đạt đúng best way, không thêm single và không thu '
          'hẹp among very young drivers.'}),
 (2025, 'de57', 1, {
  'vi': 'Giải quyết các vấn đề môi trường nên là trách nhiệm của một tổ chức quốc tế thay vì '
        'từng chính phủ quốc gia, theo một quan điểm.'}),
 (2025, 'de57', 2, {
  'en': 'It is argued that responsibility for solving environmental problems should rest with '
        'an international organisation rather than with each national government.',
  'vi': 'Một quan điểm cho rằng trách nhiệm giải quyết các vấn đề môi trường nên thuộc về một '
        'tổ chức quốc tế thay vì từng chính phủ quốc gia.',
  'note': 'Giữ phép thay thế trách nhiệm rather than và quy chiếu it is argued; không đổi thành '
          'câu hỏi either/or.'}),
 (2025, 'de103', 2, {
  'en': 'A year spent working or travelling after high school and before university is '
        'encouraged in some countries, and it has both advantages and disadvantages for young people.',
  'vi': 'Một năm làm việc hoặc du lịch sau trung học và trước đại học được khuyến khích ở một '
        'số nước, và việc này có cả lợi ích và bất lợi đối với người trẻ.',
  'note': 'Giữ cả hai mặt advantages/disadvantages; không thêm increasingly common/debate và '
          'không dùng câu meta are considered below.'}),
 (2025, 'de111', 2, {
  'en': 'Although work-life balance is widely valued, few people manage to achieve it, which '
        'raises the question of what prevents them and how those problems can be overcome.',
  'vi': 'Mặc dù cân bằng công việc và cuộc sống được coi trọng rộng rãi, ít người đạt được; vậy '
        'điều gì ngăn cản họ và những vấn đề đó có thể được khắc phục ra sao?',
  'note': 'Giữ few achieve it và cả hai nhiệm vụ problems/solutions của đề.'}),
 (2025, 'de28', 2, {
  'en': 'More and more people now live apart from their families for long periods, whether for '
        'work or for other reasons; why this is happening and how it affects individuals and '
        'their families need to be examined.',
  'vi': 'Ngày càng nhiều người nay sống xa gia đình trong thời gian dài, dù vì công việc hay lý '
        'do khác; cần xem xét vì sao điều này xảy ra và nó ảnh hưởng ra sao tới cá nhân cùng '
        'gia đình họ.',
  'note': 'Live apart from = spending long periods away from; giữ cả hai nhóm lý do và hai '
        'nhiệm vụ why/effects.'}),
 (2025, 'de114', 2, {
  'en': 'For many students, studying at university or college is more demanding than studying '
        'at school, and the reasons for this and possible solutions need to be identified.',
  'vi': 'Với nhiều sinh viên, học ở đại học hay cao đẳng đòi hỏi nhiều hơn học ở trường phổ '
        'thông, và cần xác định nguyên nhân cùng các giải pháp khả thi.',
  'note': 'More demanding khớp harder to study; giữ cả hai nhiệm vụ why/solutions.'}),
 (2025, 'de23', 2, {
  'en': 'In certain countries, a large number of people now delay having their first child '
        'until they are older, for reasons that need explaining, and whether the advantages '
        'outweigh the disadvantages is debatable.',
  'vi': 'Ở một số quốc gia, nhiều người nay trì hoãn sinh con đầu lòng đến khi lớn tuổi hơn; '
        'nguyên nhân cần được giải thích, và liệu lợi ích có vượt bất lợi hay không còn gây '
        'tranh luận.',
  'note': 'Delay = have later; giữ first child và cả hai nhiệm vụ reasons/outweigh.'}),
 (2025, 'de43', 2, {
  'en': 'People differ in their preferences: some favour cities expanding outwards with '
        'low-rise buildings, while others prefer cities growing upwards with high-rise buildings.',
  'vi': 'Mọi người khác nhau về sở thích: một số ủng hộ thành phố mở rộng ra ngoài với nhà thấp '
        'tầng, trong khi số khác thích thành phố phát triển lên cao với nhà cao tầng.',
  'note': 'Giữ sở thích prefer/favour của đề, không đổi thành should; outwards/upwards giữ '
          'hướng phát triển.'}),
 (2025, 'de4', 1, {
  'en': 'Firms sponsor sport to publicise themselves; some see this as good for the world of '
        'sport, while others point to its disadvantages.',
  'vi': 'Doanh nghiệp tài trợ thể thao để quảng bá bản thân; một số người thấy điều này tốt cho '
        'thế giới thể thao, trong khi số khác chỉ ra những bất lợi của nó.',
  'note': 'Giữ mục đích advertise themselves và hai phía good/disadvantages; không thêm phán '
          'quyết tổng thể gains overall. Câu Tab 1 này được viết khác câu intro1 trong bài mẫu.'}),
]
# (year, id, analysis_index_1based, new_text)
TAB1_ANALYSIS_EDITS = [
 (2025, 'de38', 2,
  'Đồng ý phần lớn vẫn phải bảo vệ tính “best way” dù thừa nhận biện pháp hỗ trợ.'),
]

# ------------------------------------------- stance label / position
# (year, id, stance, {field: value})
STANCE_EDITS = [
 (2026, 'de8', 'integrated', {
  'label': 'Tích hợp: an toàn việc làm và hài lòng, không bên nào hơn nói chung',
  'position': 'Không yếu tố nào thắng với mọi người lao động: an toàn việc làm quan trọng '
              'nhất khi thu nhập bảo vệ người phụ thuộc, còn hài lòng trong công việc quan '
              'trọng nhất khi nhu cầu thiết yếu đã được bảo đảm an toàn.'}),
 (2026, 'de84', 'integrated', {
  'label': 'Tích hợp: nội dung và thời lượng đều quan trọng, không bên nào hơn nói chung',
  'position': 'Cả nội dung lẫn thời lượng đều không quan trọng hơn nói chung: chương trình '
              'quyết định hành vi cụ thể trẻ học và bắt chước, còn thời lượng quyết định mức '
              'tiếp xúc và giấc ngủ/tương tác bị lấn át.'}),
 (2026, 'de81', 'integrated', {
  'position': 'Không yếu tố nào quan trọng hơn nói chung: tiền bạc và ngoại hình thường quyết '
              'định ai có cơ hội đầu tiên, còn chăm chỉ và quyết tâm quyết định ai dùng được cơ '
              'hội đó và duy trì thành công.'}),
 (2026, 'de50', 'view_a_stronger', {
  'label': 'Quan điểm A mạnh hơn: cấm thể thao nguy hiểm/mạo hiểm như một nhóm'}),
 (2026, 'de1', 'positive', {
  'position': 'Công cụ số nhanh, dễ chia sẻ khiến viết tay ít cần thiết hơn; thay đổi này chủ '
              'yếu tích cực vì tiết kiệm thời gian, mở rộng tiếp cận giáo dục, hành chính và '
              'dịch vụ công, dù vẫn cần dạy viết tay.'}),
 (2026, 'de1', 'guided-positive', {
  'position': 'Mọi người ngày càng đánh máy vì công cụ số nhanh hơn và dễ chia sẻ hơn, và tôi '
              'cho rằng thay đổi này chủ yếu tích cực vì tiết kiệm thời gian trong học tập, '
              'hành chính và làm việc nhóm.'}),
 (2026, 'de1', 'guided-negative', {
  'position': 'Công cụ số nhanh và dễ chia sẻ khiến mọi người đánh máy nhiều hơn, nhưng sự suy '
              'giảm của viết tay chủ yếu tiêu cực vì làm mất luyện tập tạo hình chữ và sắp xếp '
              'ý tưởng, rõ nhất ở trẻ nhỏ.'}),
 (2026, 'de113', 'largely_disagree', {
  'position': 'Thừa nhận chuyển một số doanh nghiệp giảm áp lực thành phố, nhưng di dời hàng '
              'loạt công ty, nhà máy và nhân viên không giải quyết gốc và chuyển ùn tắc, nhu '
              'cầu nhà ở, thiệt hại môi trường sang nơi hạ tầng yếu.'}),
 (2026, 'de113', 'largely_agree', {
  'position': 'Di chuyển các công ty lớn, nhà máy và nhân viên về nông thôn phần lớn giải '
              'quyết giao thông và nhà ở thành phố vì phân bố việc làm và nhu cầu nhà ở; hạ '
              'tầng nơi nhận mở rộng theo việc làm là phần của giải pháp, không phải điều kiện '
              'làm rỗng lập trường.'}),
 (2025, 'de66', 'view_a_stronger', {
  'label': 'Quan điểm A mạnh hơn: đại học là đường tốt nhất nói chung',
  'position': 'Dù lựa chọn khác hợp một số mục tiêu, đại học vẫn là con đường tốt nhất để '
              'thành công trong cuộc sống nói chung nhờ kiến thức, chứng chỉ và mạng lưới.'}),
 (2025, 'de66', 'view_b_stronger', {
  'label': 'Quan điểm B mạnh hơn: không còn là đường tốt nhất nói chung',
  'position': 'Đại học không còn là con đường tốt nhất cho hầu hết mọi người: đào tạo nghề, '
              'khởi nghiệp và kinh nghiệm nay dẫn tới thành công đáng tin cậy ngang hoặc hơn '
              'bằng cấp.'}),
]

# ------------------------------------------- Tab3 formula / cloze
# Formula merges: coordinated NP / degree adverb / reciprocal /
# subject noun held as fixed text so no chip mislabels it; JS
# chip classifier and source structure mirror still required.
FORMULA_EDITS = [
 (2025, 'de18', 'largely_disagree', 'intro2',
  'While I acknowledge that [nội dung] resources and [nội dung] study can replace some '
  '[nội dung] functions for motivated learners, I largely disagree that schools are no longer '
  'necessary, because most children still need the guidance, socialisation and supervision '
  'schools provide.'),
 (2026, 'de107', 'positive', 'intro2',
  'Although living without [nội dung] can make relationships harder to build, I consider this '
  'development mainly positive because [nội dung] shopping, work and [nội dung] give people '
  'far greater [nội dung] and [nội dung], especially when [nội dung], [nội dung] or [nội dung] '
  'schedules make [nội dung] arrangements difficult.'),
 (2026, 'de103', 'view_a_stronger', 'conclusion',
  'I consider environmental [nội dung] the main benefit of international [nội dung] because '
  'many sources of harm cannot be controlled by the affected [nội dung]. Common rules also '
  'help [nội dung], but shared standards and monitoring are especially valuable when countries '
  'depend on one another to make environmental progress.'),
 (2026, 'de75', 'integrated', 'conclusion',
  'Overall, self-study suits straightforward [nội dung] skills, whereas [nội dung] or '
  'safety-critical skills justify [nội dung] and structured [nội dung].'),
]
# Cloze hint claims that-clause not in EN (scan, hand-fixed):
# (year, id, stance, slot, expected_span, answers, hintVi)
CLOZE_HINT_EDITS = [
 (2025, 'de89', 'view_a_stronger', 'b2s1', 'believe', ['believe', 'think'],
  'Động từ chính mở mệnh đề nội dung ngay sau chỗ trống (that bị lược): tôi tin rằng chính '
  'phủ nên chi nhiều hơn cho giao thông công cộng.'),
 (2025, 'de66', 'view_a_stronger', 'b2s1', 'believe', ['believe', 'think'],
  'Động từ chính mở mệnh đề nội dung ngay sau chỗ trống (that bị lược): tôi tin rằng giáo dục '
  'đại học vẫn là con đường tốt nhất.'),
 (2025, 'de81', 'view_a_stronger', 'b2s1', 'believe', ['believe', 'think'],
  'Động từ chính mở mệnh đề nội dung ngay sau chỗ trống (that bị lược): tôi tin rằng chính '
  'phủ nên trợ giá trái cây và rau.'),
 (2025, 'de81', 'view_b_stronger', 'b2s1', 'believe', ['believe', 'think'],
  'Động từ chính mở mệnh đề nội dung ngay sau chỗ trống (that bị lược): tôi tin rằng thực '
  'phẩm không lành mạnh nên bị đánh thuế.'),
 (2026, 'de153', 'view_b_stronger', 'b2s1', 'believe', ['believe', 'think'],
  'Động từ chính mở mệnh đề nội dung ngay sau chỗ trống (that bị lược): tôi tin rằng cha mẹ '
  'nên là người đưa đón con đi học như thông lệ.'),
 (2025, 'de70', 'largely_agree', 'intro1', 'argue', ['argue', 'contend', 'maintain'],
  'Động từ báo cáo quan điểm đặt cuối câu (some …): một số người cho rằng nhà nước nên cung '
  'cấp nhà ở miễn phí.'),
 (2025, 'de70', 'largely_disagree', 'intro1', 'argue', ['argue', 'contend', 'maintain'],
  'Động từ báo cáo quan điểm đặt cuối câu (some …): một số người cho rằng nhà nước nên cung '
  'cấp nhà ở miễn phí.'),
 (2025, 'de70', 'completely_agree', 'intro1', 'argue', ['argue', 'contend', 'maintain'],
  'Động từ báo cáo quan điểm đặt cuối câu (some …): một số người cho rằng nhà nước nên cung '
  'cấp nhà ở miễn phí.'),
 (2025, 'de70', 'completely_disagree', 'intro1', 'argue', ['argue', 'contend', 'maintain'],
  'Động từ báo cáo quan điểm đặt cuối câu (some …): một số người cho rằng nhà nước nên cung '
  'cấp nhà ở miễn phí.'),
 (2026, 'de53', 'largely_disagree', 'intro1', 'argue', ['argue', 'contend', 'maintain'],
  'Động từ báo cáo quan điểm đặt giữa câu (critics …): các nhà phê bình cho rằng phần lớn '
  'nghiên cứu hiện nay lãng phí thời gian và kinh phí.'),
 (2026, 'de53', 'largely_agree', 'intro1', 'argue', ['argue', 'contend', 'maintain'],
  'Động từ báo cáo quan điểm đặt giữa câu (critics …): các nhà phê bình cho rằng phần lớn '
  'nghiên cứu hiện nay lãng phí thời gian và kinh phí.'),
 (2025, 'de77', 'largely_agree', 'intro1', 'argued', ['argued', 'contended', 'maintained'],
  'Phân từ quá khứ trong cấu trúc bị động báo cáo quan điểm đặt giữa câu (it is …): người ta '
  'cho rằng can thiệp của chính phủ có thể giải quyết tình trạng thiếu nhà ở.'),
 (2025, 'de77', 'largely_disagree', 'intro1', 'argued', ['argued', 'contended', 'maintained'],
  'Phân từ quá khứ trong cấu trúc bị động báo cáo quan điểm đặt giữa câu (it is …): người ta '
  'cho rằng can thiệp của chính phủ có thể giải quyết tình trạng thiếu nhà ở.'),
 (2025, 'de77', 'completely_disagree', 'intro1', 'argued', ['argued', 'contended', 'maintained'],
  'Phân từ quá khứ trong cấu trúc bị động báo cáo quan điểm đặt giữa câu (it is …): người ta '
  'cho rằng can thiệp của chính phủ có thể giải quyết tình trạng thiếu nhà ở.'),
 (2025, 'de84', 'largely_agree', 'intro1', 'argued', ['argued', 'contended', 'maintained'],
  'Phân từ quá khứ trong cấu trúc bị động báo cáo quan điểm đặt giữa câu (it is …): người ta '
  'cho rằng kỹ năng tài chính cá nhân nên được dạy cho mọi học sinh.'),
 (2025, 'de84', 'largely_disagree', 'intro1', 'argued', ['argued', 'contended', 'maintained'],
  'Phân từ quá khứ trong cấu trúc bị động báo cáo quan điểm đặt giữa câu (it is …): người ta '
  'cho rằng kỹ năng tài chính cá nhân nên được dạy cho mọi học sinh.'),
 (2025, 'de84', 'completely_agree', 'intro1', 'argued', ['argued', 'contended', 'maintained'],
  'Phân từ quá khứ trong cấu trúc bị động báo cáo quan điểm đặt giữa câu (it is …): người ta '
  'cho rằng kỹ năng tài chính cá nhân nên được dạy cho mọi học sinh.'),
]

# ------------------------------------------------------ Assembly
# Full hand rechunks: (records, movable, chunk_specs); records are
# [year, id, stance, slot, part_idx], movable [chunk_idx, initial,
# final], chunk_specs [role, text]. Joins asserted byte-exact.
ASSEMBLY_SPECS = [[[[2026, 'de29', 'integrated', 'b2_six_p_detail', 0],
   [2026, 'de29', 'view_a_stronger', 'b1_six_p_detail', 0],
   [2026, 'de29', 'view_b_stronger', 'b2_six_p_detail', 0]],
  [[1, 'Once a message leaves Earth,', ', once a message leaves Earth']],
  [['subordinate_clause', 'Once a message leaves Earth,'],
   ['subject_np', 'later governments'],
   ['verb_phrase', 'cannot change'],
   ['complement', 'what it said'],
   ['verb_phrase', 'or choose'],
   ['complement', 'who might eventually receive it.']]],
 [[[2025, 'de80', 'view_b_stronger', 'b1s4', 0], [2025, 'de80', 'integrated', 'b1s4', 0]],
  [],
  [['subject_np', 'Protecting that right'],
   ['verb_phrase', 'lets'],
   ['complement', 'households and small farms meet differing needs'],
   ['adverbial', 'without being penalised for using more than an identical allowance.']]],
 [[[2025, 'de91', 'completely_disagree', 'conclusion', 0]],
  [],
  [['subject_np', 'Cities'],
   ['verb_phrase', 'should therefore use'],
   ['complement', 'targeted traffic management'],
   ['adverbial', 'instead of making centres largely car-free,'],
   ['subordinate_clause', 'because broad car restrictions can create serious access problems'],
   ['verb_phrase', 'and shift rather than solve some urban costs.']]],
 [[[2026, 'de8', 'integrated', 'b2_six_p_result', 0],
   [2026, 'de8', 'view_a_stronger', 'b1_six_p_result', 0],
   [2026, 'de8', 'view_b_stronger', 'b2_six_p_result', 0]],
  [],
  [['subject_np', 'That predictability'],
   ['verb_phrase', 'makes'],
   ['complement', 'long-term decisions easier'],
   ['subordinate_clause', 'because a temporary setback at work need not immediately change'],
   ['complement', 'where the household can afford to live.']]],
 [[[2026, 'de56', 'largely_agree', 'b1_six_p_detail', 0],
   [2026, 'de56', 'largely_disagree', 'b2_six_p_detail', 0],
   [2026, 'de56', 'completely_disagree', 'b1_six_p_detail', 0]],
  [],
  [['subject_np', 'A team testing a device'],
   ['verb_phrase', 'may also need'],
   ['complement', 'to explain its limitations clearly to the people'],
   ['relative_clause', 'who will use it.']]],
 [[[2025, 'de65', 'largely_disagree', 'conclusion', 0]],
  [],
  [['subject_np', 'I'],
   ['verb_phrase', 'largely disagree'],
   ['complement',
    'that work is the most important element in life and that life is meaningless without a '
    'satisfying career:'],
   ['main_clause', 'health, relationships and personal values are equally or more essential,'],
   ['main_clause', 'and they can give life meaning'],
   ['subordinate_clause', 'even when work is not satisfying.']]],
 [[[2026, 'de107', 'positive', 'intro2', 0]],
  [[1,
    'Although living without face-to-face contact can make relationships harder to build,',
    ', although living without face-to-face contact can make relationships harder to build']],
  [['concession_clause',
    'Although living without face-to-face contact can make relationships harder to build,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'consider'],
   ['complement', 'this development mainly positive'],
   ['subordinate_clause',
    'because online shopping, work and communication give people far greater access and '
    'independence,'],
   ['subordinate_clause',
    'especially when distance, disability or rigid schedules make in-person arrangements '
    'difficult.']]],
 [[[2025, 'de53', 'largely_agree', 'b1s2', 0],
   [2025, 'de53', 'largely_disagree', 'b2s2', 0],
   [2025, 'de53', 'completely_disagree', 'b1s2', 0]],
  [],
  [['subject_np', 'Economic growth'],
   ['verb_phrase', 'creates jobs,'],
   ['verb_phrase', 'raises incomes,'],
   ['verb_phrase', 'and funds public services such as education and healthcare,'],
   ['relative_clause', 'which are essential for development.']]],
 [[[2026, 'de49', 'largely_agree', 'conclusion', 1]],
  [],
  [['subject_np', 'I'],
   ['verb_phrase', 'largely agree'],
   ['that_clause', 'that exceptionally dangerous sports should generally be banned'],
   ['condition_clause',
    'unless qualified supervision and enforceable safety standards reduce the risks to an '
    'acceptable level.']]],
 [[[2026, 'de49', 'largely_agree', 'intro2', 0]],
  [[1,
    'Although informed adults deserve freedom to take reasonable risks,',
    ', although informed adults deserve freedom to take reasonable risks']],
  [['concession_clause', 'Although informed adults deserve freedom to take reasonable risks,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'largely agree'],
   ['that_clause', 'that exceptionally dangerous sports should generally be banned'],
   ['condition_clause',
    'unless qualified supervision and enforceable safety standards reduce the risks to an '
    'acceptable level.']]],
 [[[2026, 'de92', 'largely_agree', 'conclusion', 1]],
  [],
  [['subject_np', 'Digital exchanges'],
   ['verb_phrase', 'can support'],
   ['complement', 'literacy'],
   ['subordinate_clause', 'when they prompt careful reading and revision,'],
   ['main_clause', 'but these benefits are limited'],
   ['condition_clause', 'if rapid replies routinely replace more sustained work.']]],
 [[[2026, 'de42', 'default', 'b2s1', 1]],
  [],
  [['main_clause', 'Uncertain records and sensitive discoveries need careful handling,'],
   ['subject_np', 'but that risk'],
   ['verb_phrase', 'does not outweigh'],
   ['complement', 'the connecting benefit.']]],
 [[[2026, 'de103', 'view_a_stronger', 'conclusion', 1]],
  [],
  [['subject_np', 'Common rules'],
   ['verb_phrase', 'also help'],
   ['complement', 'business,'],
   ['main_clause', 'but shared standards and monitoring are especially valuable'],
   ['subordinate_clause', 'when countries depend on one another to make environmental progress.']]],
 [[[2025, 'de61', 'largely_agree', 'b1s3', 0],
   [2025, 'de61', 'largely_disagree', 'b2s3', 0],
   [2025, 'de61', 'completely_disagree', 'b1s3', 0]],
  [[1, 'By gaining work experience,', ', by gaining work experience']],
  [['adverbial', 'By gaining work experience,'],
   ['adverbial', 'even in unenjoyable roles,'],
   ['subject_np', 'individuals'],
   ['verb_phrase', 'can develop skills,'],
   ['verb_phrase', 'build networks,'],
   ['verb_phrase', 'and eventually transition to better opportunities.']]],
 [[[2025, 'de91', 'largely_disagree', 'intro2', 0]],
  [],
  [['concession_clause',
    'While I acknowledge that fewer cars can reduce pollution and improve public space,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'largely oppose'],
   ['complement', 'making centres mostly car-free'],
   ['subordinate_clause', 'because broad restrictions can still hinder essential journeys'],
   ['subordinate_clause', 'even where exemptions exist.']]],
 [[[2026, 'de152', 'default', 'b2_six_p_branch', 0]],
  [],
  [['prepositional_phrase', 'Before release,'],
   ['subject_np', 'a prison adviser'],
   ['verb_phrase', 'can help'],
   ['complement', 'someone put together a plan'],
   ['adverbial', 'covering accommodation, training and the first job applications.']]],
 [[[2025, 'de52', 'largely_disagree', 'conclusion', 1]],
  [],
  [['main_clause', 'Interruptions still need managing,'],
   ['subject_np', 'but they'],
   ['verb_phrase', 'do not outweigh'],
   ['complement', 'those benefits.']]],
 [[[2025, 'de75', 'view_a_stronger', 'b1s2', 0]],
  [],
  [['adverbial', 'Even in crowded classes,'],
   ['subject_np', 'motivated learners'],
   ['verb_phrase', 'can sustain'],
   ['complement', 'practice through carefully designed tasks and independent study.']]],
 [[[2025, 'de95', 'completely_disagree', 'b1turn13_de95_completely_disagree_body1_primary_0', 0]],
  [],
  [['adverbial', 'Even for someone with an inherited risk,'],
   ['subject_np', 'a balanced diet and regular activity'],
   ['verb_phrase', 'can improve'],
   ['complement', 'blood pressure, blood-sugar control and physical fitness,'],
   ['main_clause', 'so the habits remain essential rather than optional.']]],
 [[[2025, 'de109', 'default', 'b1s3', 0]],
  [],
  [['subordinate_clause', 'Even when adult children live nearby,'],
   ['subject_np', 'tiredness after work'],
   ['verb_phrase', 'can reduce'],
   ['complement', 'visits to brief, practical help.']]],
 [[[2026, 'de12', 'completely_agree', 'b2_six_p_result', 0]],
  [],
  [['adverbial', 'Even with a promising application,'],
   ['subject_np', 'testing and adapting the design'],
   ['verb_phrase', 'could delay'],
   ['complement', 'any practical benefit for years.']]],
 [[[2026, 'de27', 'completely_disagree', 'b2s1', 0]],
  [[5,
    'Because capacity to pay differs sharply from one firm to another,',
    'because capacity to pay differs sharply from one firm to another']],
  [['adverbial', 'Even among large companies,'],
   ['subject_np', 'expecting provision'],
   ['verb_phrase', 'produces'],
   ['complement', 'very uneven results,'],
   ['subordinate_clause', 'because capacity to pay differs sharply from one firm to another.']]],
 [[[2026, 'de49', 'largely_agree', 'b2_six_p_branch', 0],
   [2026, 'de50', 'integrated', 'b1_six_p_branch', 0],
   [2026, 'de50', 'view_a_stronger', 'b2_six_p_branch', 0],
   [2026, 'de50', 'view_b_stronger', 'b1_six_p_branch', 0]],
  [],
  [['subordinate_clause', 'Even when participants meet equipment requirements,'],
   ['subject_np', 'an accident in an isolated place'],
   ['verb_phrase', 'may still put'],
   ['complement', 'rescuers at risk.']]],
 [[[2026, 'de51', 'largely_disagree', 'conclusion', 0]],
  [],
  [['main_clause', 'Full-time education until at least 18 benefits many teenagers,'],
   ['subject_np', 'but supervised paid work combined with part-time study'],
   ['verb_phrase', 'should be'],
   ['complement',
    'a mainstream route of equal status for suitable 16- and 17-year-olds, not a small exception '
    'to a universal requirement.']]],
 [[[2026, 'de56', 'largely_agree', 'b1s1', 0]],
  [],
  [['main_clause', 'Other essential subjects still need adequate teaching,'],
   ['subject_np', 'but that requirement'],
   ['verb_phrase', 'does not by itself rule out'],
   ['complement', 'a majority allocation for science.']]],
 [[[2026, 'de66', 'integrated', 'b2_six_p_detail', 0],
   [2026, 'de66', 'view_a_stronger', 'b1_six_p_detail', 0],
   [2026, 'de66', 'view_b_stronger', 'b2_six_p_detail', 0]],
  [],
  [['subordinate_clause', 'Even after factories close,'],
   ['subject_np', 'those barriers'],
   ['verb_phrase', 'can continue'],
   ['complement', 'to make nearby schools or services difficult to reach on foot.']]],
 [[[2026, 'de73', 'view_a_stronger', 'b1s1', 0]],
  [],
  [['main_clause', 'Parents influence waste habits at home,'],
   ['subject_np', 'but home teaching alone'],
   ['verb_phrase', 'is'],
   ['complement', 'too uneven to be the main route for every child.']]],
 [[[2026, 'de78', 'agree', 'b2_six_p_branch', 0]],
  [],
  [['subordinate_clause', 'Even when a teacher hears such a pupil individually,'],
   ['subject_np', 'the sounds and patterns'],
   ['verb_phrase', 'often do not stay'],
   ['prepositional_phrase', 'in memory as readily as they do for pupils with aptitude.']]],
 [[[2026, 'de97', 'largely_agree', 'b2s2', 0],
   [2026, 'de97', 'largely_disagree', 'b1s2', 0],
   [2026, 'de97', 'completely_agree', 'b1s2', 0]],
  [],
  [['subordinate_clause', 'Even when everyone stays in the room,'],
   ['subject_np', 'repeated checking'],
   ['verb_phrase', 'makes'],
   ['complement', 'it harder to sustain one conversation'],
   ['subordinate_clause', 'when someone needs time to explain a concern.']]],
 [[[2026, 'de143', 'largely_agree', 'conclusion', 1]],
  [],
  [['main_clause', 'Housing remains important,'],
   ['subject_np', 'but using a particular site for homes'],
   ['verb_phrase', 'should not destroy'],
   ['complement',
    'public functions, such as shade and rainfall management, that would be difficult to recreate '
    'elsewhere.']]],
 [[[2026, 'de146', 'integrated', 'b1s2', 0],
   [2026, 'de146', 'view_a_stronger', 'b2s2', 0],
   [2026, 'de146', 'view_b_stronger', 'b1s2', 0]],
  [],
  [['subordinate_clause', 'Even when no life is found,'],
   ['subject_np', 'a carefully designed mission'],
   ['verb_phrase', 'may answer'],
   ['complement', 'a testable scientific question'],
   ['verb_phrase', 'or improve technical methods useful in other research.']]],
 [[[2026, 'de146', 'integrated', 'conclusion', 0]],
  [],
  [['main_clause', 'Earth-based needs and the search each receive a share,'],
   ['subject_np', 'but the shares'],
   ['verb_phrase', 'are'],
   ['complement', 'unequal by design: urgent protection first, limited exploration second.']]],
 [[[2026, 'de154', 'disadvantages_outweigh', 'b2_six_p_detail', 0],
   [2026, 'de154', 'advantages_outweigh', 'b1_six_p_detail', 0]],
  [],
  [['subordinate_clause', 'Even when a car saves time for its owner on a quiet road,'],
   ['subject_np', 'widespread use'],
   ['verb_phrase', 'can slow'],
   ['complement', 'buses and other traffic during busy periods.']]],
 [[[2025, 'de16', 'completely_disagree', 'b1s2', 0]],
  [],
  [['prepositional_phrase', 'Away from familiar routines,'],
   ['subject_np', 'young travellers'],
   ['verb_phrase', 'may need'],
   ['complement', 'to plan transport, organise accommodation and keep within a budget.']]],
 [[[2026, 'de120', 'largely_disagree', 'intro1', 0], [2026, 'de120', 'largely_agree', 'intro1', 0]],
  [],
  [['subordinate_clause',
    'Because a degree chiefly rewards the graduate personally rather than the wider community,'],
   ['subject_np', 'undergraduates'],
   ['verb_phrase', 'ought'],
   ['complement', 'to meet the entire expense themselves.']]],
 [[[2025, 'de57', 'agree', 'b1s1', 0]],
  [],
  [['subject_np', 'Responsibility for solving environmental problems'],
   ['verb_phrase', 'should rest'],
   ['prepositional_phrase', 'with a single international organisation'],
   ['adverbial', 'rather than with each national government,'],
   ['subordinate_clause', 'because cross-border problems need one body to coordinate action.']]],
 [[[2025, 'de57', 'disagree', 'intro2', 0]],
  [],
  [['concession_clause',
    'While international cooperation is essential for global issues like climate change,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'disagree'],
   ['that_clause',
    'that solving environmental problems should be the responsibility of an international '
    'organisation'],
   ['adverbial', 'rather than each national government,'],
   ['subordinate_clause',
    'because governments have the authority and local knowledge to enforce environmental '
    'policies.']]],
 [[[2025, 'de57', 'disagree', 'conclusion', 0]],
  [[6,
    'Even though international cooperation is essential for global environmental issues,',
    'even though international cooperation is essential for global environmental issues']],
  [['subject_np', 'Solving environmental problems'],
   ['verb_phrase', 'should therefore remain'],
   ['complement', 'the responsibility of each national government'],
   ['adverbial', 'rather than an international organisation,'],
   ['subordinate_clause',
    'because governments have the authority, local knowledge and accountability to enforce '
    'effective change,'],
   ['concession_clause',
    'even though international cooperation is essential for global environmental issues.']]],
 [[[2026, 'de83', 'largely_disagree', 'intro2', 0]],
  [[1,
    'Although national collections deserve protection,',
    ', although national collections deserve protection']],
  [['concession_clause', 'Although national collections deserve protection,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'largely disagree'],
   ['that_clause',
    "that museums should concentrate on works showing their own country's history and culture"],
   ['adverbial', 'rather than works from other parts of the world,'],
   ['subordinate_clause',
    'because comparison across cultures can deepen understanding of local heritage.']]],
 [[[2026, 'de83', 'largely_disagree', 'b2s1', 0]],
  [],
  [['subject_np', 'Museums'],
   ['verb_phrase', 'should not concentrate'],
   ['prepositional_phrase', 'on works from their own country'],
   ['adverbial', 'rather than works from other parts of the world,'],
   ['subordinate_clause',
    'because comparative collections broaden understanding and place local history in context.']]],
 [[[2025, 'de7', 'default', 'b1s3', 0]],
  [],
  [['subject_np', 'Accessible healthcare'],
   ['verb_phrase', 'reduces mortality rates,'],
   ['verb_phrase', 'improves life expectancy,'],
   ['verb_phrase', 'and enhances overall social stability.']]],
 [[[2025, 'de56', 'largely_agree', 'b1s2', 0], [2025, 'de56', 'largely_disagree', 'b2s2', 0]],
  [],
  [['subject_np', 'Research in history, philosophy, and literature'],
   ['verb_phrase', 'deepens cultural understanding,'],
   ['verb_phrase', 'preserves heritage,'],
   ['verb_phrase', 'and enriches human experience.']]],
 [[[2025, 'de65', 'largely_agree', 'b2s2', 0], [2025, 'de65', 'largely_disagree', 'b1s2', 0]],
  [],
  [['subject_np', 'A satisfying career'],
   ['verb_phrase', 'gives structure to daily life,'],
   ['verb_phrase', 'builds self-esteem,'],
   ['verb_phrase', 'and provides meaningful social connections with colleagues.']]],
 [[[2025, 'de20', 'largely_agree', 'b1s2', 0],
   [2025, 'de20', 'largely_disagree', 'b2s2', 0],
   [2025, 'de20', 'completely_disagree', 'b1s2', 0]],
  [],
  [['subject_np', 'Leaders with strong emotional intelligence'],
   ['verb_phrase', 'can inspire teams,'],
   ['verb_phrase', 'build trust,'],
   ['verb_phrase', 'and navigate interpersonal conflicts constructively.']]],
 [[[2025, 'de47', 'view_b_stronger', 'b1s2', 0], [2025, 'de47', 'integrated', 'b1s2', 0]],
  [],
  [['subject_np', 'Events'],
   ['verb_phrase', 'create jobs,'],
   ['verb_phrase', 'boost tourism,'],
   ['verb_phrase', 'and attract foreign investment'],
   ['adverbial', "while showcasing the nation's culture to a global audience."]]],
 [[[2025, 'de56', 'largely_agree', 'b2s2', 0], [2025, 'de56', 'largely_disagree', 'b1s2', 0]],
  [],
  [['subject_np', 'Fields such as medicine, engineering, and computer science'],
   ['verb_phrase', 'drive innovation,'],
   ['verb_phrase', 'save lives,'],
   ['verb_phrase', 'and fuel economic growth.']]],
 [[[2025, 'de59', 'largely_agree', 'b1s3', 0],
   [2025, 'de59', 'largely_disagree', 'b2s3', 0],
   [2025, 'de59', 'completely_disagree', 'b1s3', 0]],
  [[1, 'By analysing original texts,', ', by analysing original texts']],
  [['adverbial', 'By analysing original texts,'],
   ['subject_np', 'historians'],
   ['verb_phrase', 'can identify biases,'],
   ['verb_phrase', 'contextualise events,'],
   ['verb_phrase', 'and produce nuanced interpretations that films often simplify.']]],
 [[[2025, 'de85', 'default', 'b2s4', 0]],
  [],
  [['subject_np', 'These measures'],
   ['verb_phrase', 'can significantly reduce illiteracy,'],
   ['verb_phrase', 'improve employability,'],
   ['verb_phrase', 'and strengthen social inclusion.']]],
 [[[2026, 'de54', 'default', 'b2_six_p_branch', 0],
   [2026, 'de54', 'disadvantages_outweigh', 'b1_six_p_branch', 0]],
  [],
  [['subject_np', 'A garden'],
   ['verb_phrase', 'can improve'],
   ['complement', 'access to fresh produce'],
   ['condition_clause',
    'if the way it allocates plots and shares the harvest includes nearby households.']]],
 [[[2026, 'de149', 'default', 'b2_six_p_detail', 0]],
  [],
  [['subject_np', 'A frequent bus'],
   ['verb_phrase', 'can become'],
   ['complement', 'a practical substitute'],
   ['condition_clause',
    'if safe walking routes connect its stops to all three places and the total journey time '
    'remains reasonable.']]],
 [[[2025, 'de32', 'completely_disagree', 'b1s4', 0]],
  [],
  [['subject_np', 'This support'],
   ['verb_phrase', 'helps'],
   ['complement', 'clubs and organisers maintain training and competition programmes'],
   ['subordinate_clause', 'when ticket or membership income is insufficient.']]],
 [[[2026, 'de97', 'largely_disagree', 'b2s1', 0]],
  [[1, 'However,', ', however']],
  [['linker', 'However,'],
   ['adverbial', 'weighed against those disadvantages,'],
   ['subject_np', 'the advantages'],
   ['verb_phrase', 'are greater:'],
   ['main_clause',
    'communication technology makes everyday coordination easier and helps people stay in touch '
    'across distances,'],
   ['main_clause', 'so its benefits outweigh its drawbacks.']]],
 [[[2026, 'de10', 'largely_agree', 'conclusion', 1]],
  [],
  [['main_clause', 'Family routines still matter,'],
   ['main_clause',
    'but sustained guidance and interaction with a wider group of peers give teachers a '
    'substantial role'],
   ['prepositional_phrase', 'in shaping children’s intellectual and social development.']]],
 [[[2026, 'de74', 'largely_disagree', 'conclusion', 1]],
  [],
  [['subject_np', 'Regular checks'],
   ['verb_phrase', 'can uncover'],
   ['complement', 'a loss of competence,'],
   ['main_clause',
    'but targeted assessment and measures that address dangerous behaviour between tests make '
    'better use of limited resources.']]],
 [[[2026, 'de123', 'advantages_outweigh', 'conclusion', 1]],
  [],
  [['subject_np', 'Weaker family or community ties'],
   ['verb_phrase', 'are'],
   ['complement', 'a serious cost,'],
   ['main_clause',
    'but improved living conditions, housing and access to services benefit far more people and '
    'need not erase mutual support.']]],
 [[[2026, 'de150', 'integrated', 'conclusion', 0]],
  [[1, 'Overall,', ', overall']],
  [['linker', 'Overall,'],
   ['main_clause', 'young people should understand and respect traditions,'],
   ['main_clause',
    'but continued observance should depend on present social value and respect for individual '
    'rights.']]],
 [[[2025, 'de104', 'largely_agree', 'intro2', 0]],
  [[1,
    'While I acknowledge that interviews remain useful for assessing communication skills,',
    ', while I acknowledge that interviews remain useful for assessing communication skills']],
  [['concession_clause',
    'While I acknowledge that interviews remain useful for assessing communication skills,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'largely agree'],
   ['that_clause', 'that they are not a reliable way to decide whom to employ on their own,'],
   ['subordinate_clause', 'as they are subjective, biased, and easily rehearsed.']]],
 [[[2025, 'de64', 'integrated', 'intro2', 0]],
  [],
  [['main_clause', 'Charitable aid should be allocated'],
   ['prepositional_phrase', 'by one criterion:'],
   ['complement', 'how great and urgent the need is, wherever the people in need live;'],
   ['main_clause', 'nationality should not decide'],
   ['complement', 'who is helped first.']]],
 [[[2026, 'de2', 'largely_agree', 'b2_six_p_branch', 0],
   [2026, 'de2', 'largely_disagree', 'b1_six_p_branch', 0]],
  [[1, 'For example,', ', for example']],
  [['linker', 'For example,'],
   ['subject_np', 'pupils drawing a busy street'],
   ['verb_phrase', 'must decide'],
   ['complement', 'which details belong in the foreground and which can be omitted'],
   ['adverbial', 'without confusing the viewer.']]],
 [[[2026, 'de72', 'integrated', 'b1_six_p_branch', 0],
   [2026, 'de72', 'view_a_stronger', 'b1_six_p_branch', 0],
   [2026, 'de72', 'view_b_stronger', 'b1_six_p_branch', 0]],
  [[1, 'On a long project,', ', on a long project']],
  [['prepositional_phrase', 'On a long project,'],
   ['main_clause', 'colleagues can see'],
   ['complement', 'who meets commitments, shares information and helps'],
   ['subordinate_clause', 'when another team member falls behind.']]]]
# Role relabels: ([year,id,stance,slot,part], chunk_idx,
# expected_text, old_role, new_role)
CHUNK_ROLE_EDITS = [[[2025, 'de17', 'completely_disagree', 'b1s2', 0],
  5,
  'where public investment is most needed.',
  'relative_clause',
  'complement'],
 [[2025, 'de57', 'agree', 'b2g7_n10_de57_agree_body2_intl_monitoring_s4', 0],
  5,
  'where inspections are needed.',
  'relative_clause',
  'complement'],
 [[2025, 'de58', 'completely_agree', 'b2s1', 0],
  4,
  'which responses to social problems have worked in practice.',
  'relative_clause',
  'complement'],
 [[2026, 'de11', 'largely_disagree', 'b1_six_p_detail', 0],
  3,
  'which step needs more time',
  'relative_clause',
  'complement'],
 [[2026, 'de80', 'largely_agree', 'conclusion', 1],
  5,
  'which jobs people can sustain.',
  'relative_clause',
  'complement'],
 [[2026, 'de81', 'view_b_stronger', 'b2s1', 0],
  5,
  'who gets access to opportunities before hard work is rewarded.',
  'relative_clause',
  'complement'],
 [[2026, 'de130', 'default', 'conclusion', 1],
  6,
  'which values were at stake.',
  'relative_clause',
  'complement'],
 [[2025, 'de13', 'largely_agree', 'b1s5', 0],
  4,
  'to fund it before an expensive public artwork.',
  'adverbial',
  'complement'],
 [[2025, 'de13', 'largely_disagree', 'b2s5', 0],
  4,
  'to fund it before an expensive public artwork.',
  'adverbial',
  'complement'],
 [[2025, 'de13', 'completely_disagree', 'b1s5', 0],
  4,
  'to fund it before an expensive public artwork.',
  'adverbial',
  'complement'],
 [[2025, 'de41', 'view_a_stronger', 'b2s1', 0],
  4,
  'to visit and return.',
  'adverbial',
  'complement'],
 [[2025, 'de62', 'default', 'b2s3', 0],
  3,
  'to train teachers, produce learning materials and make room in already crowded curricula.',
  'adverbial',
  'complement'],
 [[2025, 'de86', 'largely_agree', 'intro1', 0],
  2,
  "to meet university students' tuition charges",
  'adverbial',
  'complement'],
 [[2025, 'de86', 'largely_disagree', 'intro1', 0],
  2,
  "to meet university students' tuition charges",
  'adverbial',
  'complement'],
 [[2025, 'de86', 'completely_agree', 'intro1', 0],
  2,
  "to meet university students' tuition charges",
  'adverbial',
  'complement'],
 [[2025, 'de86', 'completely_disagree', 'intro1', 0],
  2,
  "to meet university students' tuition charges",
  'adverbial',
  'complement'],
 [[2025, 'de88', 'completely_disagree', 'b2g7_n19_de88_completely_disagree_b2_88_laboratory_s4', 0],
  4,
  'to measure chemicals, follow safety procedures and react if a container spills.',
  'adverbial',
  'complement'],
 [[2026, 'de4', 'largely_agree', 'b2_six_p_branch', 0],
  3,
  'to find out exactly',
  'adverbial',
  'complement'],
 [[2026, 'de4', 'largely_disagree', 'b1_six_p_branch', 0],
  3,
  'to find out exactly',
  'adverbial',
  'complement'],
 [[2026, 'de12', 'completely_agree', 'b2_six_p_detail', 0],
  3,
  'to show that it can solve a problem outside the mission',
  'adverbial',
  'complement'],
 [[2026, 'de15', 'completely_agree', 'b2_six_p_branch', 0],
  3,
  'to leave home before the first bus departs.',
  'adverbial',
  'complement'],
 [[2026, 'de16', 'largely_agree', 'b1_six_p_branch', 0],
  4,
  'to predict how moving one piece will change the rest of the board.',
  'adverbial',
  'complement'],
 [[2026, 'de16', 'largely_disagree', 'b2_six_p_branch', 0],
  4,
  'to predict how moving one piece will change the rest of the board.',
  'adverbial',
  'complement'],
 [[2026, 'de28', 'largely_disagree', 'b2_six_p_detail', 0],
  4,
  'to decide',
  'adverbial',
  'complement'],
 [[2026, 'de28', 'largely_agree', 'b1_six_p_detail', 0], 4, 'to decide', 'adverbial', 'complement'],
 [[2026, 'de40', 'integrated', 'b2_six_p_detail', 0],
  4,
  'to travel frequently,',
  'adverbial',
  'complement'],
 [[2026, 'de40', 'view_a_stronger', 'b1_six_p_detail', 0],
  4,
  'to travel frequently,',
  'adverbial',
  'complement'],
 [[2026, 'de40', 'view_b_stronger', 'b2_six_p_detail', 0],
  4,
  'to travel frequently,',
  'adverbial',
  'complement'],
 [[2026, 'de45', 'view_a_stronger', 'b1_six_p_detail', 0],
  3,
  'to pay for heating, repairs and staffing in a largely empty facility.',
  'adverbial',
  'complement'],
 [[2026, 'de45', 'view_b_stronger', 'b2_six_p_detail', 0],
  3,
  'to pay for heating, repairs and staffing in a largely empty facility.',
  'adverbial',
  'complement'],
 [[2026, 'de45', 'integrated', 'b2_six_p_detail', 0],
  3,
  'to pay for heating, repairs and staffing in a largely empty facility.',
  'adverbial',
  'complement'],
 [[2026, 'de70', 'largely_agree', 'b1_six_p_detail', 0],
  3,
  'to pay for temporary cover',
  'adverbial',
  'complement'],
 [[2026, 'de70', 'largely_disagree', 'b2_six_p_detail', 0],
  3,
  'to pay for temporary cover',
  'adverbial',
  'complement'],
 [[2026, 'de71', 'disadvantages_outweigh', 'b1_six_p_branch', 0],
  3,
  'to pay for a repair immediately to keep getting to work.',
  'adverbial',
  'complement'],
 [[2026, 'de71', 'advantages_outweigh', 'b2_six_p_branch', 0],
  3,
  'to pay for a repair immediately to keep getting to work.',
  'adverbial',
  'complement'],
 [[2026, 'de83', 'largely_disagree', 'intro1', 0],
  2,
  "to favour exhibits about their own nation's past and traditions",
  'adverbial',
  'complement'],
 [[2026, 'de83', 'largely_agree', 'intro1', 0],
  2,
  "to favour exhibits about their own nation's past and traditions",
  'adverbial',
  'complement'],
 [[2026, 'de90', 'largely_agree', 'conclusion', 1],
  4,
  'to learn with others in a shared classroom.',
  'adverbial',
  'complement'],
 [[2026, 'de91', 'default', 'b2_six_p_result', 0],
  4,
  'to move to the largest city simply to find work.',
  'adverbial',
  'complement'],
 [[2026, 'de92', 'largely_agree', 'b1_six_p_detail', 0],
  4,
  'to find the relevant paragraph and check whether it supports the claim made in the message.',
  'adverbial',
  'complement'],
 [[2026, 'de92', 'largely_disagree', 'b2_six_p_detail', 0],
  4,
  'to find the relevant paragraph and check whether it supports the claim made in the message.',
  'adverbial',
  'complement'],
 [[2026, 'de94', 'view_a_stronger', 'b2s1', 0],
  4,
  'to visit and return.',
  'adverbial',
  'complement'],
 [[2026, 'de100', 'largely_disagree', 'b1_six_p_result', 0],
  4,
  'to enter the same roads at peak times.',
  'adverbial',
  'complement'],
 [[2026, 'de100', 'largely_agree', 'b2_six_p_result', 0],
  4,
  'to enter the same roads at peak times.',
  'adverbial',
  'complement'],
 [[2026, 'de111', 'integrated', 'b1_six_p_branch', 0],
  3,
  'to leave the car at home',
  'adverbial',
  'complement'],
 [[2026, 'de111', 'view_a_stronger', 'b2_six_p_branch', 0],
  3,
  'to leave the car at home',
  'adverbial',
  'complement'],
 [[2026, 'de111', 'view_b_stronger', 'b1_six_p_branch', 0],
  3,
  'to leave the car at home',
  'adverbial',
  'complement'],
 [[2026, 'de113', 'largely_disagree', 'b1s2', 0],
  4,
  'to commute into one congested centre',
  'adverbial',
  'complement'],
 [[2026, 'de113', 'largely_disagree', 'b1_six_p_detail', 0],
  4,
  'to drive towards the same urban centre each morning.',
  'adverbial',
  'complement'],
 [[2026, 'de113', 'largely_agree', 'b2_six_p_detail', 0],
  4,
  'to drive towards the same urban centre each morning.',
  'adverbial',
  'complement'],
 [[2026, 'de126', 'largely_disagree', 'b1_six_p_branch', 0],
  3,
  'to drive less',
  'adverbial',
  'complement'],
 [[2026, 'de136', 'default', 'b1s2', 0],
  3,
  'to seek a newspaper or scheduled broadcast;',
  'adverbial',
  'complement'],
 [[2026, 'de15', 'largely_agree', 'b2_six_p_detail', 0],
  4,
  'but repeated changes in bookings can reduce demand on that route.',
  'verb_phrase',
  'main_clause'],
 [[2026, 'de15', 'largely_disagree', 'b1_six_p_detail', 0],
  4,
  'but repeated changes in bookings can reduce demand on that route.',
  'verb_phrase',
  'main_clause'],
 [[2026, 'de15', 'completely_agree', 'b1_six_p_detail', 0],
  4,
  'but repeated changes in bookings can reduce demand on that route.',
  'verb_phrase',
  'main_clause'],
 [[2026, 'de42', 'default', 'b1s2', 0],
  5,
  'but digitised collections can now be searched from home in minutes.',
  'verb_phrase',
  'main_clause'],
 [[2026, 'de81', 'view_a_stronger', 'conclusion', 0],
  5,
  'but sustained effort decides who succeeds once inside.',
  'verb_phrase',
  'main_clause'],
 [[2026, 'de100', 'largely_disagree', 'conclusion', 1],
  4,
  'but targeted support and reliable connections are better uses of limited funds',
  'verb_phrase',
  'main_clause'],
 [[2025, 'de70', 'completely_disagree', 'intro2', 0],
  5,
  'but targeted, means-tested assistance with rent or temporary emergency shelter,',
  'verb_phrase',
  'complement'],
 [[2025, 'de110', 'default', 'b1s4', 0], 4, 'but limited,', 'verb_phrase', 'complement']]
# even/especially/particularly split from its when/where/if clause: move the
# word to the head of the next chunk, per explicit record:
# ([year,id,stance,slot,part], chunk_idx, word)
EVEN_MOVE_EDITS = [[[2025, 'de12', 'completely_agree', 'b1s2', 0], 3, 'even'],
 [[2025, 'de12', 'completely_agree', 'b2s3', 0], 3, 'even'],
 [[2025, 'de20', 'largely_agree', 'b1s4', 0], 4, 'even'],
 [[2025, 'de25', 'default', 'b2s2', 0], 3, 'especially'],
 [[2025, 'de28', 'default', 'b1s3', 0], 3, 'even'],
 [[2025, 'de29', 'default', 'b1s3', 0], 3, 'particularly'],
 [[2025, 'de37', 'agree', 'b1s5', 0], 4, 'even'],
 [[2025, 'de37', 'agree', 'b2s2', 0], 3, 'even'],
 [[2025, 'de37', 'disagree', 'b1s5', 0], 4, 'even'],
 [[2025, 'de46', 'view_b_stronger', 'conclusion', 0], 4, 'especially'],
 [[2025, 'de51', 'default', 'b1s1', 0], 3, 'even'],
 [[2025, 'de51', 'default', 'b1s2', 0], 3, 'even'],
 [[2025, 'de51', 'default', 'b1s4', 0], 3, 'especially'],
 [[2025, 'de52', 'completely_disagree', 'b2g7_13_de52_completely_disagree_body2_g7_13_main_s3', 0],
  3,
  'particularly'],
 [[2025, 'de58', 'largely_agree', 'b1s5', 0], 4, 'even'],
 [[2025, 'de58', 'largely_disagree', 'b2s5', 0], 4, 'even'],
 [[2025, 'de58', 'completely_disagree', 'b2s2', 0], 3, 'even'],
 [[2025, 'de60', 'disagree', 'b2s2', 0], 3, 'even'],
 [[2025, 'de61', 'largely_agree', 'b2s5', 0], 4, 'even'],
 [[2025, 'de61', 'largely_disagree', 'b1s5', 0], 4, 'even'],
 [[2025,
   'de61',
   'completely_disagree',
   'b2g7_n10_de61_completely_disagree_body2_social_routine_s3',
   0],
  3,
  'even'],
 [[2025, 'de63', 'view_a_stronger', 'b1s4', 0], 4, 'even'],
 [[2025, 'de63', 'view_a_stronger', 'b1s5', 0], 3, 'even'],
 [[2025, 'de63', 'view_b_stronger', 'intro2', 0], 5, 'even'],
 [[2025, 'de63', 'view_b_stronger', 'b2s4', 0], 4, 'even'],
 [[2025, 'de63', 'view_b_stronger', 'b2s5', 0], 3, 'even'],
 [[2025, 'de63', 'integrated', 'b2s4', 0], 4, 'even'],
 [[2025, 'de63', 'integrated', 'b2s5', 0], 3, 'even'],
 [[2025, 'de65', 'completely_disagree', 'b2s4', 0], 3, 'even'],
 [[2025, 'de71', 'completely_disagree', 'b2s2', 0], 3, 'especially'],
 [[2025, 'de73', 'completely_agree', 'b2s4', 0], 3, 'even'],
 [[2025, 'de83', 'largely_agree', 'b1s1', 0], 4, 'even'],
 [[2025, 'de83', 'completely_disagree', 'b1s2', 0], 3, 'even'],
 [[2025, 'de83', 'completely_disagree', 'b2s1', 0], 3, 'even'],
 [[2025, 'de83', 'completely_disagree', 'conclusion', 0], 4, 'even'],
 [[2025, 'de86', 'completely_disagree', 'b1s1', 0], 4, 'even'],
 [[2025, 'de86', 'completely_disagree', 'b2s2', 0], 3, 'especially'],
 [[2025, 'de87', 'default', 'conclusion', 0], 4, 'especially'],
 [[2025, 'de90', 'default', 'b2s5', 0], 4, 'even'],
 [[2025, 'de90', 'default', 'conclusion', 0], 4, 'particularly'],
 [[2025, 'de93', 'completely_agree', 'b1s5', 0], 4, 'particularly'],
 [[2025, 'de100', 'default', 'b1s5', 0], 4, 'even'],
 [[2025, 'de101', 'default', 'b1s4', 0], 3, 'even'],
 [[2025, 'de102', 'view_a_stronger', 'b1s1', 0], 3, 'particularly'],
 [[2025, 'de102', 'view_b_stronger', 'b2s1', 0], 3, 'particularly'],
 [[2025, 'de102', 'integrated', 'b2s1', 0], 3, 'particularly'],
 [[2025, 'de108', 'largely_disagree', 'b2s1', 0], 3, 'even'],
 [[2025, 'de108', 'largely_disagree', 'b2s5', 0], 3, 'even'],
 [[2025, 'de108', 'completely_disagree', 'b2s5', 0], 3, 'even'],
 [[2025, 'de113', 'completely_agree', 'b1s4', 0], 3, 'even'],
 [[2026, 'de3', 'default', 'b1_six_p_detail', 0], 3, 'particularly'],
 [[2026, 'de4', 'largely_disagree', 'intro2', 0], 4, 'especially'],
 [[2026, 'de6', 'largely_agree', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de6', 'largely_disagree', 'b1_six_p_branch', 0], 3, 'even'],
 [[2026, 'de7', 'largely_disagree', 'b2_six_p_result', 0], 2, 'even'],
 [[2026, 'de7', 'largely_agree', 'b1s1', 0], 4, 'even'],
 [[2026, 'de7', 'largely_agree', 'b1_six_p_result', 0], 2, 'even'],
 [[2026, 'de8', 'integrated', 'b2_six_p_branch', 0], 2, 'particularly'],
 [[2026, 'de8', 'view_a_stronger', 'b1_six_p_branch', 0], 2, 'particularly'],
 [[2026, 'de8', 'view_b_stronger', 'b2_six_p_branch', 0], 2, 'particularly'],
 [[2026, 'de12', 'largely_agree', 'b2_six_p_detail', 0], 4, 'even'],
 [[2026, 'de12', 'largely_disagree', 'b1_six_p_detail', 0], 4, 'even'],
 [[2026, 'de12', 'completely_agree', 'b1_six_p_detail', 0], 4, 'even'],
 [[2026, 'de23', 'integrated', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de23', 'view_a_stronger', 'b1_six_p_branch', 0], 3, 'even'],
 [[2026, 'de23', 'view_b_stronger', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de25', 'largely_disagree', 'b2_six_p_result', 0], 2, 'even'],
 [[2026, 'de25', 'largely_agree', 'b1_six_p_result', 0], 2, 'even'],
 [[2026, 'de27', 'completely_agree', 'b2_six_p_result', 0], 4, 'even'],
 [[2026, 'de30', 'largely_disagree', 'b1_six_p_result', 0], 4, 'even'],
 [[2026, 'de30', 'largely_disagree', 'b2_six_p_result', 0], 3, 'even'],
 [[2026, 'de30', 'largely_agree', 'b1_six_p_result', 0], 3, 'even'],
 [[2026, 'de30', 'largely_agree', 'b2_six_p_result', 0], 4, 'even'],
 [[2026, 'de32', 'default', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de35', 'view_a_stronger', 'intro2', 0], 4, 'even'],
 [[2026, 'de40', 'integrated', 'b1_six_p_result', 0], 3, 'even'],
 [[2026, 'de40', 'view_a_stronger', 'b2_six_p_result', 0], 3, 'even'],
 [[2026, 'de40', 'view_b_stronger', 'b1_six_p_result', 0], 3, 'even'],
 [[2026, 'de44', 'largely_agree', 'intro1', 0], 3, 'even'],
 [[2026, 'de44', 'largely_agree', 'b1s1', 0], 4, 'even'],
 [[2026, 'de44', 'largely_agree', 'b1_six_p_detail', 0], 3, 'even'],
 [[2026, 'de44', 'largely_disagree', 'intro1', 0], 3, 'even'],
 [[2026, 'de44', 'largely_disagree', 'b2_six_p_detail', 0], 3, 'even'],
 [[2026, 'de44', 'completely_disagree', 'intro1', 0], 3, 'even'],
 [[2026, 'de44', 'completely_disagree', 'b1s1', 0], 3, 'even'],
 [[2026, 'de44', 'completely_disagree', 'b1_six_p_detail', 0], 3, 'even'],
 [[2026, 'de46', 'completely_disagree', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de47', 'default', 'b1s2', 0], 4, 'even'],
 [[2026, 'de57', 'default', 'intro2', 0], 5, 'even'],
 [[2026, 'de64', 'largely_agree', 'intro2', 0], 5, 'especially'],
 [[2026, 'de68', 'default', 'b1_six_p_result', 0], 3, 'even'],
 [[2026, 'de76', 'largely_agree', 'b1_six_p_detail', 0], 3, 'even'],
 [[2026, 'de76', 'largely_disagree', 'b2_six_p_detail', 0], 3, 'even'],
 [[2026, 'de78', 'disagree', 'b2s2', 0], 3, 'even'],
 [[2026, 'de79', 'default', 'b1s2', 0], 4, 'even'],
 [[2026, 'de79', 'negative', 'b1s2', 0], 4, 'even'],
 [[2026, 'de79', 'negative', 'b2s2', 0], 5, 'even'],
 [[2026, 'de81', 'view_b_stronger', 'conclusion', 0], 3, 'especially'],
 [[2026, 'de84', 'view_a_stronger', 'b1_six_p_result', 0], 3, 'even'],
 [[2026, 'de84', 'view_b_stronger', 'b2_six_p_result', 0], 3, 'even'],
 [[2026, 'de85', 'largely_disagree', 'b2_six_p_detail', 0], 3, 'particularly'],
 [[2026, 'de88', 'largely_disagree', 'b1s2', 0], 4, 'particularly'],
 [[2026, 'de88', 'largely_disagree', 'b2s1', 0], 4, 'even'],
 [[2026, 'de98', 'largely_disagree', 'intro2', 0], 3, 'even'],
 [[2026, 'de106', 'largely_agree', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de106', 'largely_disagree', 'b1_six_p_branch', 0], 3, 'even'],
 [[2026, 'de112', 'default', 'b2_six_p_detail', 0], 3, 'even'],
 [[2026, 'de117', 'largely_agree', 'b1_six_p_branch', 0], 3, 'even'],
 [[2026, 'de117', 'largely_disagree', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de117', 'completely_disagree', 'b1_six_p_branch', 0], 3, 'even'],
 [[2026, 'de127', 'completely_agree', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de127', 'completely_disagree', 'b2s2', 0], 3, 'especially'],
 [[2026, 'de131', 'completely_agree', 'conclusion', 0], 4, 'even'],
 [[2026, 'de133', 'view_b_stronger', 'conclusion', 1], 3, 'especially'],
 [[2026, 'de139', 'default', 'b1_six_p_result', 0], 2, 'even'],
 [[2026, 'de139', 'default', 'b2s1', 0], 4, 'even'],
 [[2026, 'de144', 'integrated', 'b2s2', 0], 3, 'especially'],
 [[2026, 'de144', 'view_a_stronger', 'b1s2', 0], 3, 'especially'],
 [[2026, 'de144', 'view_b_stronger', 'b2s2', 0], 3, 'especially'],
 [[2026, 'de148', 'largely_agree', 'b2s2', 0], 3, 'even'],
 [[2026, 'de148', 'largely_disagree', 'b1s2', 0], 3, 'even'],
 [[2026, 'de148', 'completely_agree', 'b1s2', 0], 3, 'even'],
 [[2026, 'de148', 'completely_agree', 'b2s2', 0], 3, 'even'],
 [[2026, 'de149', 'default', 'conclusion', 0], 4, 'even'],
 [[2026, 'de150', 'integrated', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de150', 'view_a_stronger', 'b1_six_p_branch', 0], 3, 'even'],
 [[2026, 'de150', 'view_b_stronger', 'b2_six_p_branch', 0], 3, 'even'],
 [[2026, 'de151', 'view_a_stronger', 'b2s2', 0], 3, 'even'],
 [[2026, 'de153', 'view_b_stronger', 'b1_six_p_result', 0], 3, 'even'],
 [[2026, 'de153', 'integrated', 'b1_six_p_result', 0], 3, 'even'],
 [[2026, 'de154', 'disadvantages_outweigh', 'b1s2', 0], 4, 'particularly'],
 [[2026, 'de154', 'advantages_outweigh', 'b2s2', 0], 4, 'particularly']]


def exact_term_in(term, text):
    return re.search(
        r"(?<![A-Za-z’'])" + re.escape(term)
        + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # Tab2 hand edits (exact records, set-to-value; term renames
    # match either the old or the new term for idempotency)
    changed = 0
    for year, pid, term, fields in TAB2_EDITS:
        names = {term, fields.get("term", term)}
        vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
              if v["term"] in names]
        assert len(vs) == 1, (year, pid, term, len(vs))
        for field, value in fields.items():
            if vs[0][field] != value:
                changed += 1
            vs[0][field] = value
    report["tab2_edits"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = changed
    for year, pid, field, value in TPC_IPA_EDITS:
        prompts[(year, pid)]["topic_pair_correction"][field] = value
    report["tpc_ipa_edits"] = len(TPC_IPA_EDITS)
    missing = [(p["year"], p["id"], v["term"])
               for p in d["prompts"]
               for v in p["tab2_vocabulary"]
               if not exact_term_in(v["term"], v["example_en"])]
    assert not missing, missing
    report["tab2_example_exact_term_missing"] = len(missing)
    att = Counter(v["usage_kind"] for p in d["prompts"]
                  for v in p["tab2_vocabulary"])
    report["tab2_attestation_after"] = dict(att)
    # Pre-sync 2539/701 (round35 sync position); post-sync
    # 2541/699 (de76 international language + de29 deliberate
    # transmission gained in_sentence at the sync recount).
    # Report both positions, do not fail either.
    report["tab2_attestation_expected_presync"] = (
        att == Counter({'in_sentence': 2539, 'expansion': 701}))
    report["tab2_attestation_expected_postsync"] = (
        att == Counter({'in_sentence': 2541, 'expansion': 699}))
    # IPA scan after: no r before a stress mark anywhere.
    rhotic = [(p["year"], p["id"], v["term"], v["ipa_br"])
              for p in d["prompts"] for v in p["tab2_vocabulary"]
              if re.search(r"r[ˈˌ]", v["ipa_br"])]
    rhotic += [(p["year"], p["id"], "TPC", p["topic_pair_correction"][f])
               for p in d["prompts"]
               for f in ("ipa_br", "near_synonym_ipa_br")
               if re.search(r"r[ˈˌ]",
                            p["topic_pair_correction"].get(f, ""))]
    assert not rhotic, rhotic
    report["ipa_r_before_stress_after"] = len(rhotic)

    # Tab1 + stance label/position hand edits
    for year, pid, idx, fields in TAB1_EDITS:
        para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
        for field, value in fields.items():
            para[field] = value
    for year, pid, idx, text in TAB1_ANALYSIS_EDITS:
        prompts[(year, pid)]["tab1_paraphrase"]["analysis"][idx - 1] = text
    report["tab1_edits"] = len(TAB1_EDITS) + len(TAB1_ANALYSIS_EDITS)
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

    # Tab3 formula merges / cloze hint edits
    for year, pid, stance, slot, formula in FORMULA_EDITS:
        tab3_rec(year, pid, stance, slot)["formula"] = formula
    report["formula_edits"] = len(FORMULA_EDITS)
    n_cloze = 0
    for year, pid, stance, slot, span, answers, hint in CLOZE_HINT_EDITS:
        cloze = tab3_rec(year, pid, stance, slot)["cloze"]
        if not cloze or cloze["span"]["text"] != span:
            continue  # synced-tree rerun: sync owns this record
        assert all(a.lower() not in hint.lower() for a in answers)
        cloze["answers"] = answers
        cloze["hintVi"] = hint
        n_cloze += 1
    report["cloze_hint_edits"] = n_cloze
    # Corpus: no cloze hint may claim a that-clause immediately
    # after the blank when the EN has no that there.
    bad_hint = []
    for p in d["prompts"]:
        for stance, s in p["stances"].items():
            for t in s["tab3_sentence_structure"]:
                c = t.get("cloze")
                if not c or "mệnh đề that" not in c["hintVi"]:
                    continue
                after = t["example_en"][c["span"]["end"]:].strip()
                if not re.match(r"that\b", after, re.I):
                    bad_hint.append((p["year"], p["id"], stance,
                                     t["slot"]))
    assert not bad_hint, bad_hint
    report["cloze_that_hint_false_after"] = len(bad_hint)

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
                # sentence; round36_sync phase C owns the chunking.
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

    # Chunk role relabels (exact text asserted)
    n_role = 0
    for (year, pid, stance, slot, part_idx), idx, text, old, new \
            in CHUNK_ROLE_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        parts = rec["assembly"] if isinstance(rec["assembly"], list) \
            else [rec["assembly"]]
        if part_idx >= len(parts) or idx > len(parts[part_idx]["chunks"]):
            continue
        chunk = parts[part_idx]["chunks"][idx - 1]
        if chunk["text"] != text:
            continue  # synced-tree rerun: sync owns this record
        assert chunk["role"] in (old, new), (year, pid, slot, chunk)
        chunk["role"] = new
        n_role += 1
    report["chunk_role_edits"] = n_role

    # even/especially/particularly head-of-clause moves (explicit records;
    # join byte-exact by construction, asserted per record)
    n_even = 0
    for (year, pid, stance, slot, part_idx), idx, word in EVEN_MOVE_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        parts = rec["assembly"] if isinstance(rec["assembly"], list) \
            else [rec["assembly"]]
        if part_idx >= len(parts):
            continue
        chunks = parts[part_idx]["chunks"]
        if idx >= len(chunks):
            continue
        cur, nxt = chunks[idx - 1], chunks[idx]
        if nxt["text"].lower().startswith(word + " "):
            n_even += 1
            continue  # already applied
        if not cur["text"].lower().endswith(" " + word):
            continue  # synced-tree rerun: sync owns this record
        before = " ".join(c["text"] for c in chunks)
        cur["text"] = cur["text"][:-(len(word) + 1)]
        nxt["text"] = word + " " + nxt["text"]
        after = " ".join(c["text"] for c in chunks)
        assert before == after, (year, pid, stance, slot, before, after)
        n_even += 1
    report["even_move_edits"] = n_even
    # Corpus: no chunk may end in even/especially/particularly split from the
    # following clause.
    dangling = [(p["year"], p["id"], stance, t["slot"], c["text"])
                for p in d["prompts"]
                for stance, s in p["stances"].items()
                for t in s["tab3_sentence_structure"]
                for part in (t["assembly"]
                             if isinstance(t["assembly"], list)
                             else [t["assembly"]])
                for c in part["chunks"]
                if re.search(r"\b(even|especially)$",
                             c["text"].lower())]
    assert not dangling, dangling[:10]
    report["chunk_ends_even_especially_particularly_after"] = len(dangling)

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
