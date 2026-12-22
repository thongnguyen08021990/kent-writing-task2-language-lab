#!/usr/bin/env python3
"""Round-39 HAND-EDIT overlay fixer (academic-v2.json only).

Base bcbe3e34dba234e750c33c09088d483d3244a81c, branch
fix/language-lab-academic-v2. Owns ONLY academic-v2.json plus
this script. No source/JS/check edits, no commit/push.
Owner rule: scans only nominate candidates; every final change
below is hand-written per record (duplicate sentences across
stances share one hand spec with every record key listed).
Idempotent set-to-value edits.

Scope (fresh sample strata C .r33c2/findings.md + D
.r33d/compact.txt at this base):
(1) Tab2 C: blocking IPA 2026/de7 purchasing power
    /ˈpɜːtʃɪsɪŋ/ -> /ˈpɜːtʃəsɪŋ/. Corpus scan of the same
    class (term in -asing/-ising/-izing or purchas*, 19
    records hand-read; IPA substring ɪsɪŋ/ɪzɪŋ, 14 records):
    advertising/socialising/raising/pricing carry stressed
    aɪ and are left; the only other real case is
    2026/de7 purchasing patterns, fixed the same way.
    All 62 minor C records hand-read; clear gloss /
    condition / example / meta faults hand-fixed below
    (incl. mega-cities learner-facing meta example).
    Left as-is after hand-read: precise task (462),
    quality of life (693) -- wording already accurate.
(2) Tab1 minor A/B overlay-owned: no named Tab1 blocking;
    corpus scan for garbled note patterns (word.word
    ellipsis collapse, mixed-language fragments) nominated
    11 notes, all hand-read and rewritten below. The
    pervasive "Câu Tab 1 này được viết khác câu intro1"
    meta sentence is a deliberate design note, left.
(3) Tab3 overlay-owned D: named severed assemblies
    rechunked by hand (de40-2025 judged-by-whether,
    de32-2025 conclusion list/overall); formula merges so
    no chip mislabels the span (de8-2026 whether + NP
    coordination merged into one slot x3 stances,
    de110-2025 little or no garden object merged,
    de11-2025 zero tax determiner merged into the NP,
    de60-2025 a single optional term subject merged --
    source structure must mirror these merges at sync);
    cloze hint POS fixes (de21-2026 produce noun x2,
    de77-2025 tax noun-modifier). Corpus cloze scan of
    the same class (hint claims verb, span is a noun /
    noun-modifier homograph in noun position; and the
    reverse hint-noun/modal scan): real extra cases
    plans / budgets / attempts hand-fixed; V-ing and
    subject-verb candidates hand-read and left.
(4) Corpus assembly severed scan (8,597 parts): modal-only
    verb_phrase severed from lexical verb (0 real),
    particle-initial complement (20 unique EN hand-read;
    bring|forward x4 records and put|forward real, PP
    through/over splits constituent-clean and left),
    complement containing a main clause (6 unique EN;
    de40 real, appositive/that-clause cases left),
    participle/whether subject_np (7 unique EN; whether
    subject clauses legitimate, left), comma + lowercase
    adverbial continuation (69 unique EN hand-read;
    participial/while adverbials legitimate and left).
    Real severed cases rechunked below: list splits
    (de66, de23 x4, de106 x2, de128, de88 x2), subject
    severed from its verb (de102, de97, de39 part1),
    subject/verb role swap (de85 part1), main clause
    labelled adverbial (de58 x2), adjective split
    (de144). Coordinated VP inside complement remains
    the pervasive coarse-complement design flagged in
    round 38 for integrator/JS, not claimed clean here.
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
 (2025, 'de103', 1, {
  'note': 'Giữ in some countries, encouraged, work or travel và mốc '
          'between…and (between school and university).'}),
 (2026, 'de7', 2, {
  'note': 'More…than any other factor = the strongest influence, '
          'giữ so sánh tuyệt đối.'}),
 (2026, 'de8', 2, {
  'note': 'Whether…or… giữ hai phía; permanent job giữ nguyên văn '
          'khái niệm đề. Câu Tab 1 này được viết khác câu intro1 '
          'trong bài mẫu.'}),
 (2026, 'de10', 2, {
  'note': 'The greater influence giữ so sánh hơn; intellectual and '
          'social đủ hai mặt. Câu Tab 1 này được viết khác câu '
          'intro1 trong bài mẫu.'}),
 (2026, 'de19', 2, {
  'note': 'Whether…or… giữ hai phía; erodes = làm xói mòn dần.'}),
 (2026, 'de46', 1, {
  'note': 'Giữ many people và would rather…than; không đổi thành '
          'mọi người.'}),
 (2026, 'de46', 2, {
  'note': 'Prefer…to thay would rather; satisfaction giữ do not '
          'enjoy.'}),
 (2026, 'de50', 2, {
  'note': 'Whether…or giữ đối lập ban/choice.'}),
 (2026, 'de58', 2, {
  'note': 'Whether…or giữ hai phía; physical books thay printed '
          'books.'}),
 (2026, 'de59', 2, {
  'note': 'Whether…or giữ hai phía; progress thay future '
          'development.'}),
]

# ---------------------------------------------------------- Tab2
# (year, id, term, {field: value}); matched by term.
TAB2_EDITS = [
 # --- blocking C + IPA scan extra
 (2026, 'de7', 'purchasing power',
  {'ipa_br': '/ˈpɜːtʃəsɪŋ ˈpaʊə/'}),
 (2026, 'de7', 'purchasing patterns',
  {'ipa_br': '/ˈpɜːtʃəsɪŋ ˈpætnz/'}),
 # --- minor C hand fixes (sample record numbers in comments)
 (2025, 'de12', 'artificial desires',  # 26
  {'vi': 'mong muốn bị tạo ra (không phải nhu cầu có sẵn)',
   'example_vi': 'Quảng cáo có thể tạo ra những mong muốn bị tạo '
                 'ra.'}),
 (2025, 'de14', 'grow their own fruit and vegetables',  # 34
  {'vi': 'tự trồng trái cây và rau củ của mình',
   'example_vi': 'Cư dân tự trồng trái cây và rau củ của mình.'}),
 (2025, 'de19', 'directors',  # 49
  {'vi': 'thành viên hội đồng quản trị (giám đốc)',
   'example_vi': 'Các thành viên hội đồng quản trị thường lớn '
                 'tuổi hơn phần lớn nhân viên.'}),
 (2025, 'de32', 'endorse',  # 81
  {'vi': 'công khai ủng hộ/giới thiệu (sản phẩm)',
   'near_synonym_conditions':
   'Promote rộng hơn; endorse là công khai giới thiệu/ủng hộ một '
   'sản phẩm, thường nhờ uy tín cá nhân của người giới thiệu.'}),
 (2025, 'de41', 'informed citizens',  # 104
  {'vi': 'công dân có hiểu biết/có thông tin',
   'example_vi': 'Bảo tàng có thể giúp hình thành những công dân '
                 'có hiểu biết.'}),
 (2025, 'de41', 'sustainable',  # 106
  {'example_vi': 'Bảo tàng có thể duy trì sức hấp dẫn và tính bền '
                 'vững.'}),
 (2025, 'de43', 'mixed urban form',  # 112
  {'near_synonym_conditions':
   'Mixed development thường trộn chức năng sử dụng đất; mixed '
   'urban form chỉ hình thái vật lý trộn mật độ, chiều cao và '
   'chức năng.',
   'example_en': 'A mixed urban form combines homes, shops and '
                 'workplaces at varied densities.',
   'example_vi': 'Hình thái đô thị hỗn hợp kết hợp nhà ở, cửa hàng '
                 'và nơi làm việc ở nhiều mức mật độ khác nhau.'}),
 (2025, 'de61', 'sustainable hours',  # 162
  {'vi': 'giờ làm vừa sức, duy trì được lâu dài'}),
 (2025, 'de62', 'established language',  # 164
  {'vi': 'ngôn ngữ đã có vị thế ổn định',
   'example_vi': 'Một ngôn ngữ đã có vị thế ổn định đáp ứng được '
                 'nhiều nhu cầu.'}),
 (2025, 'de65', 'a satisfying career',  # 170
  {'example_vi': 'Không có một sự nghiệp mang lại sự hài lòng, '
                 'cuộc sống được cho là vô nghĩa.'}),
 (2025, 'de66', 'skilled trades',  # 175
  {'example_en': 'Skilled trades offer credible alternatives to '
                 'university.',
   'example_vi': 'Các nghề đòi hỏi tay nghề là lựa chọn thay thế '
                 'khả thi cho đại học.'}),
 (2025, 'de71', 'emissions',  # 187
  {'vi': 'lượng khí/chất thải phát ra',
   'example_vi': 'Ô tô vẫn là nguồn phát thải lớn.'}),
 (2025, 'de81', 'processed food',  # 214
  {'vi': 'thực phẩm đã qua chế biến',
   'example_vi': 'Thực phẩm đã qua chế biến thường chứa muối và '
                 'đường được thêm vào.'}),
 (2025, 'de86', 'social mobility',  # 227
  {'vi': 'sự dịch chuyển vị thế xã hội',
   'example_vi': 'Giáo dục có thể hỗ trợ sự dịch chuyển vị thế xã '
                 'hội theo thời gian.'}),
 (2025, 'de89', 'bypass',  # 236
  {'example_vi': 'Đường tránh giúp xe đi xuyên qua tránh các phố '
                 'địa phương.'}),
 (2025, 'de91', 'air pollution',  # 242
  {'example_vi': 'Giảm giao thông có thể giảm ô nhiễm không khí ở '
                 'khu vực đông đúc.'}),
 (2025, 'de95', 'life expectancy',  # 251
  {'vi': 'tuổi thọ trung bình dự kiến',
   'example_vi': 'Tuổi thọ trung bình dự kiến khác nhau giữa các '
                 'nước.'}),
 (2025, 'de96', 'lower-paid work',  # 255
  {'near_synonym_conditions':
   'Worse-paid jobs gần nghĩa nhưng sắc thái tiêu cực hơn; '
   'lower-paid work trung tính, chỉ mức lương thấp hơn so với '
   'mốc so sánh.'}),
 (2025, 'de99', 'independent living',  # 262
  {'near_synonym_conditions':
   'Living away from parents chỉ nói sống xa cha mẹ và vẫn có thể '
   'phụ thuộc; independent living còn gồm người khuyết tật/người '
   'già sống tự lập không cần chăm sóc thể chế.',
   'example_vi': 'Sống tự lập phát triển tính tự lập.'}),
 (2025, 'de111', 'burnout',  # 296
  {'example_vi': 'Việc phải luôn sẵn sàng liên lạc có thể dẫn tới '
                 'kiệt sức nghề nghiệp.'}),
 (2026, 'de2', 'mandatory',  # 310
  {'near_synonym_conditions':
   'Compulsory và mandatory gần nghĩa; compulsory thường dùng cho '
   'môn học/giáo dục ở Anh, mandatory trang trọng và thiên về '
   'yêu cầu pháp lý/quy định.'}),
 (2026, 'de2', 'painting and drawing',  # 312
  {'vi': 'vẽ tranh và ký họa',
   'example_vi': 'Vẽ tranh và ký họa giúp trẻ thể hiện ý tưởng mà '
                 'các em chưa diễn đạt được bằng lời.'}),
 (2026, 'de8', 'permanent job',  # 326
  {'vi': 'công việc lâu dài (không thời hạn)',
   'near_synonym_conditions':
   'Secure job nhấn cảm giác an toàn việc làm; permanent job là '
   'việc làm lâu dài/không thời hạn, vẫn có thể mất việc khi '
   'doanh nghiệp cắt giảm.'}),
 (2026, 'de9', 'basic services',  # 329
  {'near_synonym_conditions':
   'Public services là dịch vụ công do nhà nước tổ chức/cung cấp; '
   'basic services nhấn tính thiết yếu đối với đời sống.',
   'example_vi': 'Dịch vụ cơ bản như nước sạch và điện nay là '
                 'điều người dân mong đợi ở hầu hết các thành phố.'}),
 (2026, 'de9', 'diminish well-being',  # 331
  {'vi': 'làm suy giảm chất lượng sống',
   'example_vi': 'Tiếng ồn và chật chội liên tục có thể làm suy '
                 'giảm chất lượng sống ngay cả khi thu nhập tăng.'}),
 (2026, 'de10', 'peer interaction',  # 333
  {'example_vi': 'Giáo viên có ảnh hưởng lớn hơn gia đình sau khi '
                 'trẻ bắt đầu đi học vì họ tổ chức nhiều giờ học '
                 'tập và tương tác với bạn đồng trang lứa mỗi '
                 'tuần.'}),
 (2026, 'de23', 'digital access',  # 367
  {'vi': 'khả năng tiếp cận kỹ thuật số',
   'example_vi': 'Kinh phí nên tập trung vào khả năng tiếp cận kỹ '
                 'thuật số hữu ích.'}),
 (2026, 'de23', 'reliable',  # 369
  {'near_synonym_conditions':
   'Trustworthy nhấn đáng tin về tính trung thực, thường cho '
   'người/tổ chức; reliable nhấn hoạt động ổn định, cho kết quả '
   'đáng tin, dùng cho thông tin, thiết bị và cả người.'}),
 (2026, 'de27', 'public amenities',  # 380
  {'example_en': 'Governments should provide public amenities '
                 'such as parks and libraries.',
   'example_vi': 'Chính phủ nên cung cấp tiện ích công cộng như '
                 'công viên và thư viện.'}),
 (2026, 'de28', 'retrain',  # 383
  {'example_vi': 'Kỹ năng tư duy có thể chuyển đổi giúp sinh viên '
                 'tốt nghiệp đào tạo lại khi nghề nghiệp thay đổi.'}),
 (2026, 'de31', 'equal access',  # 389
  {'vi': 'quyền tiếp cận bình đẳng',
   'near_synonym_conditions':
   'Equal opportunity là cơ hội bình đẳng nói chung; equal '
   'access nhấn quyền được tiếp cận và tham gia trên cùng điều '
   'kiện.',
   'example_vi': 'Quyền tiếp cận bình đẳng đòi hỏi cùng một tiêu '
                 'chuẩn.'}),
 (2026, 'de32', 'skill gaps',  # 393
  {'example_en': 'Employers say skill gaps persist in digital '
                 'roles.',
   'example_vi': 'Nhà tuyển dụng cho biết thiếu hụt kỹ năng vẫn '
                 'tồn tại ở các vị trí số.'}),
 (2026, 'de42', 'shared past',  # 420
  {'near_synonym_conditions':
   'Common history thường là lịch sử chung của một cộng '
   'đồng/quốc gia; shared past là quá khứ/trải nghiệm cùng chia '
   'sẻ của một nhóm, kể cả gia đình.'}),
 (2026, 'de46', 'unfulfilling job',  # 429
  {'example_vi': 'Công việc không mang lại cảm giác thỏa mãn có '
                 'thể gây bực bội kéo dài.'}),
 (2026, 'de51', 'credible route',  # 443
  {'vi': 'lộ trình khả thi, có uy tín',
   'example_vi': 'Vừa làm vừa học có thể là một lộ trình khả thi, '
                 'có uy tín.'}),
 (2026, 'de59', 'traceable error',  # 464
  {'vi': 'lỗi truy được nguồn gốc',
   'example_vi': 'Một lỗi truy được nguồn gốc trong quyết định tự '
                 'động có thể được xác định và sửa chữa.'}),
 (2026, 'de63', 'harsher punishments',  # 474
  {'near_synonym_conditions':
   'Stricter penalties là hình phạt nghiêm khắc hơn nói chung, '
   'gồm cả phạt tiền/phạt hành chính; harsher punishments nặng '
   'sắc thái trừng phạt và đạo đức hơn.',
   'example_en': 'Harsher punishments alone cannot fix poor road '
                 'design.',
   'example_vi': 'Riêng hình phạt nặng hơn không thể khắc phục '
                 'thiết kế đường kém.'}),
 (2026, 'de66', 'limited practical value',  # 482
  {'example_vi': 'Lịch sử có thể trông như chỉ có giá trị thực '
                 'tiễn hạn chế.'}),
 (2026, 'de68', 'financial incentive',  # 488
  {'vi': 'khuyến khích tài chính',
   'near_synonym_conditions':
   'Money reward là phần thưởng tiền sau hành vi; financial '
   'incentive là khuyến khích tài chính đặt ra trước để thúc đẩy '
   'hành vi.',
   'example_en': 'A direct financial incentive encourages people '
                 'to return bottles.',
   'example_vi': 'Khuyến khích tài chính trực tiếp thúc đẩy mọi '
                 'người trả lại chai lọ.'}),
 (2026, 'de73', 'environmental values',  # 499
  {'vi': 'giá trị coi trọng môi trường',
   'near_synonym_conditions':
   'Green attitudes là thái độ thân thiện với môi trường; '
   'environmental values là hệ giá trị coi trọng môi trường, '
   'trang trọng hơn.',
   'example_vi': 'Cha mẹ sớm dạy con coi trọng môi trường.'}),
 (2026, 'de75', 'self-directed learning',  # 504
  {'vi': 'học tập tự định hướng',
   'example_vi': 'Học tập tự định hướng phù hợp với nhiệm vụ đơn '
                 'giản, rủi ro thấp.'}),
 (2026, 'de84', 'modelled',  # 527
  {'vi': 'được làm mẫu (để học theo)'}),
 (2026, 'de91', 'specialised services',  # 546
  {'vi': 'dịch vụ chuyên môn sâu',
   'near_synonym_conditions':
   'Expert services nhấn trình độ của người cung cấp; '
   'specialised services nhấn dịch vụ thuộc lĩnh vực chuyên môn '
   'hẹp/sâu.',
   'example_vi': 'Dịch vụ chuyên môn sâu tập trung ở thành phố '
                 'lớn.'}),
 (2026, 'de92', 'sustained arguments',  # 548
  {'example_vi': 'Viết lập luận mạch lạc, phát triển qua nhiều '
                 'đoạn văn cần luyện tập.'}),
 (2026, 'de92', 'sustained work',  # 550
  {'vi': 'công việc tập trung bền bỉ, kéo dài',
   'example_vi': 'Trả lời nhanh có thể thay thế công việc đòi hỏi '
                 'tập trung bền bỉ hơn.'}),
 (2026, 'de99', 'first-hand reassurance',  # 570
  {'vi': 'sự yên tâm từ trải nghiệm trực tiếp',
   'near_synonym_conditions':
   'Confidence to buy nhấn quyết tâm mua; first-hand reassurance '
   'là sự yên tâm nhờ chính mình đã trải nghiệm trực tiếp, '
   'không phải nghe người khác kể lại.',
   'example_en': 'Trying the product gave her first-hand '
                 'reassurance about its quality.',
   'example_vi': 'Việc tự dùng thử sản phẩm mang lại cho cô ấy sự '
                 'yên tâm từ trải nghiệm trực tiếp về chất lượng.'}),
 (2026, 'de104', 'public funds',  # 581
  {'vi': 'quỹ/tiền công',
   'example_vi': 'Phần lớn hơn của quỹ công nên dành cho cơ sở '
                 'vật chất phục vụ người dân bình thường.'}),
 (2026, 'de106', 'colonial coercion',  # 587
  {'vi': 'sự cưỡng ép thời thuộc địa',
   'example_vi': 'Hiện vật bị lấy đi dưới sự cưỡng ép thời thuộc '
                 'địa.'}),
 (2026, 'de111', 'enforceable standards',  # 600
  {'vi': 'tiêu chuẩn có thể cưỡng chế thực thi',
   'example_vi': 'Tiêu chuẩn có thể cưỡng chế thực thi được áp '
                 'dụng toàn ngành.'}),
 (2026, 'de117', 'graduated licensing',  # 618
  {'near_synonym_conditions':
   'Graduated licensing cấp quyền lái theo giai đoạn, hạn chế '
   'được nới dần theo kinh nghiệm; staged driving test chỉ là '
   'thi lái nhiều giai đoạn.',
   'example_vi': 'Cấp bằng lái theo giai đoạn nhằm xử lý tình '
                 'trạng thiếu kinh nghiệm của lái xe mới.'}),
 (2026, 'de118', 'vertical city',  # 619
  {'vi': 'thành phố phát triển theo chiều cao',
   'example_vi': 'Một số cư dân thích thành phố phát triển theo '
                 'chiều cao, với nhà ở phía trên cửa hàng.'}),
 (2026, 'de119', 'mega-cities',  # 622 meta removed
  {'near_synonym_conditions':
   'Very large cities không nêu ngưỡng quy mô; mega-cities ở '
   'ngữ cảnh này là thành phố có hơn 20 triệu dân.',
   'example_en': 'Mega-cities concentrate housing, jobs and '
                 'transport demand.',
   'example_vi': 'Siêu đô thị tập trung nhu cầu nhà ở, việc làm '
                 'và giao thông.'}),
 (2026, 'de124', 'cycling',  # 636
  {'example_vi': 'Đạp xe đã trở thành hình thức đi lại ít phổ '
                 'biến hơn.'}),
 (2026, 'de127', 'pay upfront',  # 645
  {'near_synonym_conditions':
   'Pay in advance là trả trước nói chung; pay upfront nhấn trả '
   'ngay từ đầu, thường toàn bộ khoản tiền.',
   'example_vi': 'Miễn học phí giảm rào cản nhập học cho sinh '
                 'viên không thể trả trước toàn bộ hoặc ngại vay, '
                 'miễn là vẫn còn kinh phí hỗ trợ sinh hoạt.'}),
 (2026, 'de133', 'locally produced films and programmes',  # 662
  {'near_synonym_conditions':
   'Domestic films and TV programmes nhấn phim/chương trình của '
   'một quốc gia so với nước ngoài; locally produced nhấn chúng '
   'được sản xuất tại địa phương/trong nước chứ không nhập '
   'khẩu.'}),
 (2026, 'de138', 'core learning',  # 675
  {'vi': 'nội dung học cốt lõi',
   'example_vi': 'Nội dung học cốt lõi gồm đọc, viết và toán.'}),
 (2026, 'de141', 'through traffic',  # 684
  {'vi': 'lưu lượng xe chạy xuyên qua khu vực',
   'example_vi': 'Con phố khó sử dụng vào một ngày bình thường '
                 'với lượng xe chạy xuyên qua.'}),
 (2026, 'de144', 'progressive taxation',  # 692
  {'near_synonym_conditions':
   'Higher taxes on higher incomes mô tả cơ chế; progressive '
   'taxation là thuật ngữ chỉ thuế suất tăng theo thu nhập.',
   'example_vi': 'Thuế lũy tiến có thể giải quyết tình trạng '
                 'chênh lệch cực đoan thiếu căn cứ.'}),
 (2026, 'de147', 'informed citizenship',  # 699
  {'vi': 'năng lực công dân có hiểu biết',
   'example_vi': 'Tin tức vẫn thiết yếu để công dân có hiểu '
                 'biết.'}),
 (2026, 'de152', 'community support',  # 711
  {'near_synonym_conditions':
   'Help in the community là sự giúp đỡ trong cộng đồng nói '
   'chung; community support là dịch vụ hỗ trợ có tổ chức trong '
   'cộng đồng.',
   'example_en': 'Dependable community support helps people after '
                 'release.',
   'example_vi': 'Hỗ trợ cộng đồng đáng tin cậy giúp người mãn '
                 'hạn tù tái hòa nhập.'}),
]

# ------------------------------------------- Tab3 formula merges
# Merged spans are full NPs so no chip mislabels a determiner,
# object head or subject head; source structure mirror still
# required at sync (de60 note in report).
FORMULA_EDITS = [
 # whether + NP coordination, not an indirect question (x3)
 (2026, 'de8', 'view_b_stronger', 'intro1',
  'People have different views about whether [nội dung] matters '
  'more.'),
 (2026, 'de8', 'view_a_stronger', 'intro1',
  'People have different views about whether [nội dung] matters '
  'more.'),
 (2026, 'de8', 'integrated', 'intro1',
  'People have different views about whether [nội dung] matters '
  'more.'),
 # garden is object of having, merged with little or no
 (2025, 'de110', 'default', 'intro2',
  'Although having [nội dung] can save [nội dung] and [nội dung], '
  'I believe this is mainly a negative development.'),
 # zero is a determiner, merged into the NP zero tax
 (2025, 'de11', 'disagree', 'b1s2',
  'Supporters of [nội dung] point out that [nội dung] can '
  'discourage [nội dung]. In my view, however, that is an '
  'argument for fair tax rates, not for abolishing tax '
  'altogether.'),
 # term is subject of could achieve, merged into its NP
 (2025, 'de60', 'disagree', 'b2s5',
  'For example, a [nội dung] who studies a [nội dung] from '
  'primary [nội dung] onwards may reach the point where she can '
  'hold a [nội dung] with a [nội dung], something [nội dung] '
  'could rarely achieve.'),
]

# ------------------------------------------------------ Cloze hints
# (year, id, stance, slot, hintVi); span/target unchanged.
# Final values carry the integrator leak fix: the hint must
# not quote the blanked answer word (validate), so the
# source-produce / tax-breaks / plans-change phrasings were
# rewritten without the answer literal in the same commit.
CLOZE_HINT_EDITS = [
 (2026, 'de21', 'negative', 'b1_six_p_detail',
  'Danh từ (nông sản) làm tân ngữ của source, đi với from '
  'trong câu mẫu.'),
 (2026, 'de21', 'positive', 'b2_six_p_detail',
  'Danh từ (nông sản) làm tân ngữ của source, đi với from '
  'trong câu mẫu.'),
 (2025, 'de77', 'largely_agree', 'b1s3',
  'Danh từ bổ nghĩa đứng trước breaks: ưu đãi thuế trong '
  'cụm danh từ của câu mẫu.'),
 # scan: noun subjects mislabelled as verbs
 (2025, 'de16', 'completely_disagree', 'b1s3',
  'Danh từ chủ ngữ của change trong câu mẫu.'),
 (2025, 'de112', 'completely_disagree', 'b1s3',
  'Danh từ chủ ngữ của tighten trong câu mẫu.'),
 (2026, 'de46', 'largely_agree', 'b2_six_p_result',
  'Danh từ chủ ngữ của have failed, đi với to improve '
  'trong câu mẫu.'),
]

# ------------------------------------------------------ Assembly
# Full hand rechunks: (records, chunk_specs); records are
# [year, id, stance, slot, part_idx], chunk_specs [role, text].
# Joins asserted byte-exact against the original sentence part.
# Movable groups whose chunk text survives are remapped by text.
ASSEMBLY_SPECS = [
 # --- named D
 # de40 judged-by-whether severed across subject/vp/complement
 [[[2025, 'de40', 'integrated', 'b1s1', 0]],
  [['subordinate_clause',
    'Judged by whether residents can reliably obtain what they '
    'need online,'],
   ['subject_np', 'free public libraries'],
   ['verb_phrase', 'remain'],
   ['complement', 'essential'],
   ['subordinate_clause', 'where access is unequal.']]],
 # de32 conclusion list split, although clause reattached
 [[[2025, 'de32', 'largely_disagree', 'conclusion', 0]],
  [['linker', 'Overall,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'largely disagree'],
   ['complement',
    'that the use of sports events by large companies to promote '
    'their products has a negative impact on sport:'],
   ['main_clause',
    'the promotional fees provide important resources for '
    'competitions, training facilities and young athletes,'],
   ['subordinate_clause',
    'although the risks to integrity need safeguards.']]],
 # --- scan: phrasal particle severed (bring/put forward)
 [[[2025, 'de77', 'largely_agree', 'b1s3', 0]],
  [['subordinate_clause',
    'When tax breaks and streamlined regulations lower '
    'development costs,'],
   ['subject_np', 'private developers'],
   ['verb_phrase', 'can bring forward'],
   ['complement',
    'projects that public budgets alone would not finance.']]],
 [[[2026, 'de24', 'view_a_stronger', 'b2_six_p_branch', 0],
   [2026, 'de24', 'view_b_stronger', 'b1_six_p_branch', 0],
   [2026, 'de24', 'integrated', 'b1_six_p_branch', 0]],
  [['subject_np', 'A sporting event'],
   ['verb_phrase', 'can bring forward'],
   ['complement',
    'investment in infrastructure that residents already '
    'need.']]],
 [[[2026, 'de121', 'largely_disagree', 'b2_six_p_branch', 0]],
  [['subject_np', 'A history chapter'],
   ['verb_phrase', 'may put forward'],
   ['complement', 'an explanation early on'],
   ['verb_phrase',
    'and then qualify it after discussing several pieces of '
    'evidence.']]],
 # --- scan: list splits labelled adverbial
 [[[2025, 'de66', 'view_a_stronger', 'b2s3', 0]],
  [['subject_np', 'University'],
   ['verb_phrase', 'also develops'],
   ['complement',
    'transferable abilities — research, writing and critical '
    'analysis — that remain valuable'],
   ['subordinate_clause',
    'when a particular technology or trade declines.']]],
 [[[2026, 'de23', 'integrated', 'b1s1', 0],
   [2026, 'de23', 'view_b_stronger', 'b1s1', 0]],
  [['subject_np', 'Supporters of public libraries'],
   ['verb_phrase', 'argue'],
   ['that_clause', 'that libraries remain valuable'],
   ['subordinate_clause',
    'when they provide guidance, shared equipment or study space '
    'that a personal computer alone cannot guarantee.']]],
 [[[2026, 'de23', 'view_a_stronger', 'intro2', 0]],
  [['concession_clause',
    'Although advanced computers reduce the need for traditional '
    'library collections,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'believe'],
   ['complement', 'libraries remain valuable'],
   ['subordinate_clause',
    'because they offer trusted guidance, shared facilities and '
    'study space that many people cannot obtain on their own.']]],
 [[[2026, 'de23', 'view_a_stronger', 'b2s1', 0]],
  [['subject_np', 'Libraries'],
   ['verb_phrase', 'remain'],
   ['complement', 'valuable'],
   ['subordinate_clause',
    'because they can offer trusted guidance, shared facilities '
    'or study space that individuals may not be able to obtain '
    'on their own.']]],
 [[[2026, 'de106', 'largely_agree', 'b2s1', 0]],
  [['subject_np', 'Repatriation'],
   ['verb_phrase', 'is'],
   ['complement', 'justified'],
   ['subordinate_clause',
    'when objects were removed through colonial coercion, '
    'looting or other conditions that denied the source '
    'community meaningful consent.']]],
 [[[2026, 'de106', 'largely_disagree', 'b1s1', 0]],
  [['linker', 'Admittedly,'],
   ['subject_np', 'repatriation'],
   ['verb_phrase', 'is'],
   ['complement', 'justified'],
   ['subordinate_clause',
    'when objects were removed through colonial coercion, '
    'looting or other conditions that denied the source '
    'community meaningful consent.']]],
 [[[2026, 'de128', 'largely_agree', 'intro2', 0]],
  [['concession_clause',
    'Although new technology also creates opportunities for '
    'offenders and can displace offending to other targets,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'largely agree'],
   ['that_clause', 'that crime rates are likely to fall overall,'],
   ['subordinate_clause',
    'because prevention and detection are increasingly built '
    'into everyday payment, vehicle, building and communication '
    'systems,'],
   ['concession_clause',
    'although how far rates fall depends on how much '
    'displacement offsets those gains.']]],
 [[[2025, 'de88', 'largely_agree', 'b1s3', 0],
   [2025, 'de88', 'largely_disagree', 'b2s3', 0]],
  [['subject_np', 'In-person group work'],
   ['verb_phrase', 'gives'],
   ['complement',
    'students practice coordinating actions, reading social cues '
    'and handling shared materials in ways that differ from '
    'online interaction.']]],
 # --- scan: subject severed from its verb
 [[[2025, 'de102', 'view_b_stronger', 'conclusion', 0]],
  [['linker', 'On balance,'],
   ['subject_np',
    'advertising’s social costs, especially consumerism, '
    'unhealthy comparisons and pressure to buy beyond one’s '
    'needs,'],
   ['verb_phrase', 'outweigh'],
   ['complement', 'its economic benefits'],
   ['subordinate_clause',
    'because commercial growth offers little justification for '
    'persistent dissatisfaction.']]],
 [[[2026, 'de97', 'completely_agree', 'intro2', 0]],
  [['subject_np', 'I'],
   ['verb_phrase', 'completely agree'],
   ['complement',
    'that the disadvantages of communication technology, '
    'including smartphones, tablets and other mobile devices, '
    'outweigh its advantages'],
   ['subordinate_clause',
    'because interrupted attention can damage conversations and '
    'make it harder to concentrate at work or switch off '
    'afterwards.']]],
 [[[2026, 'de39', 'default', 'b2s1', 1]],
  [['subject_np', 'The cost'],
   ['verb_phrase', 'is'],
   ['complement',
    'that traditional dress, while still keeping a place at '
    'cultural occasions, is increasingly displaced from '
    'ordinary daily wear.']]],
 # --- scan: subject/verb role swap, main clause as adverbial,
 # adjective split
 [[[2026, 'de85', 'largely_disagree', 'conclusion', 1]],
  [['subject_np', 'Communities'],
   ['verb_phrase', 'need to manage'],
   ['complement', 'risks that already affect them,'],
   ['subordinate_clause',
    'while reducing emissions limits the scale of future '
    'adjustment'],
   ['verb_phrase',
    'and reduces the chance of losses that local measures '
    'cannot reverse.']]],
 [[[2025, 'de58', 'largely_agree', 'b1s2', 0],
   [2025, 'de58', 'largely_disagree', 'b2s2', 0]],
  [['subordinate_clause',
    'Where space, airtime and staffing are limited,'],
   ['subject_np', 'prioritising stories because they are '
    'positive'],
   ['verb_phrase', 'can divert'],
   ['complement', 'resources'],
   ['prepositional_phrase',
    'from serious but uncomfortable problems requiring '
    'investigation.']]],
 [[[2026, 'de144', 'integrated', 'conclusion', 0]],
  [['subject_np', 'High pay for exceptional contribution'],
   ['verb_phrase', 'can stand,'],
   ['subordinate_clause',
    'while binding review and progressive taxation give '
    'government a real, continuing check on extremes without a '
    'salary ceiling.']]],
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
    changed = 0
    for year, pid, stance, slot, formula in FORMULA_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        if rec["formula"] != formula:
            changed += 1
        rec["formula"] = formula
    report["formula_edits"] = len(FORMULA_EDITS)
    report["formula_fields_changed"] = changed

    # Cloze hint POS fixes
    changed = 0
    for year, pid, stance, slot, hint in CLOZE_HINT_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        assert rec.get("cloze"), (year, pid, stance, slot)
        if rec["cloze"]["hintVi"] != hint:
            changed += 1
        rec["cloze"]["hintVi"] = hint
    report["cloze_hint_edits"] = len(CLOZE_HINT_EDITS)
    report["cloze_hint_fields_changed"] = changed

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
