#!/usr/bin/env python3
"""Round-35 HAND-EDIT overlay fixer (academic-v2.json only).

Owns ONLY academic-v2.json (tab1_paraphrase, tab2_vocabulary,
tab3 formula/cloze/assembly exercise data) plus this script.
No source2025/source2026/JS/check edits, no commit/push.
Parallel workers own source/JS; the integrator later syncs
overlay slots/Tab4/formula from source hand edits, so the
de26 formula merge below is an overlay-side fix the source
worker must mirror (see report).

Rule (Owner 2026-12-21/22): scans only nominate candidates;
every final change below is hand-written per record.  No
rule-generated learner text.  Idempotent set-to-value edits;
duplicate sentences across stances share one hand spec with
every record key listed explicitly.

Scope:
(1) Tab2 round-29 C (seed 2903): blocking 2025 de56#12
    discipline noun [U]->[C] for the academic sense plus
    condition, all 109 minors hand-fixed item by item, and
    scan extra 2026 de150#7 bereavement [U]->[C/U] (example
    "a bereavement").  [U]-with-a/an scan: safeguarding role
    and ransomware attack are modifier uses (false), left.
(2) Tab1 round-29 A minors: de80 P2 right-to-use-as-they-
    like, de13 P1 some-people-suggest + towns, de100 P1
    large cities, de66 analysis line 3 rewritten so the
    by-field split is integrated-only, not pushed on A/B.
    de54 Tab1 already correct: kept untouched (its intro1
    attribution blocking is source-owned).
(3) Tab3 D: cloze multi-mask #29 de112 creative s3 retarget
    on->depends (+relies), #32 de45 intro2 to->access;
    single-answer variants #13 trust+confidence (hint POS
    fixed), #21 function+operate/work, #22 supervised+
    guided, #26 effective+efficient/successful; #33 de26
    formula merges "the rich and poor" into one slot (chip
    classifier itself is JS-owned); chunk rechunks #17 de95,
    #20 de46 synthesis, #25 de113 b1s3, #28 2026 de24
    branch, #31 2026 de19 conclusion, #37 de9 intro2,
    #39 de93 intro2, #43 2026 de127 result, #52 2026 de99
    b2s1 consumer|and fashion (same sentence 2025 de73).
(4) Candidate scans, hand-reviewed (scratch ~/.r35hov/):
    cloze answer occurring >1x in example_en (masked render
    >1 blank / repeat leaks answer on cloze line): 115
    records / 88 sentences, every one retargeted to a
    hand-chosen single-occurrence collocation head, hint
    covers the new span, no answer in hint.  Assembly
    coordination/NP severing patterns from the D classes
    (ends not/both, coordinated NP/PP/wh-clause split with
    shared predicate, subject_np containing finite verb +
    and, reduced-relative participle chunk, verb+object
    split labelled main_clause, both-that split, embedded
    wh labelled relative_clause, adjective-coordination
    predicate): 182 records / 115 sentences nominated,
    140 records / 87 sentences true-positive rechunks
    (+ de9 intro2 named) hand-chunked at clause/NP
    boundaries, joins byte-exact; 42 records / 28 sentences
    false positives left (complete clause coordination and
    correctly labelled verb coordination).  Tab2 POS [U]
    with another/a/an + term: 4 nominated, discipline +
    bereavement true, 2 modifier false positives.

Round-36 flip-flop fix: this spec carries the final checked
values the round35 sync integrator literals used to impose
after this script ran (12 cloze spans expanded to the full
Tab2 term phrase, de47 outweigh IPA, de106 looting example),
so re-running this script alone on the synced tree is
zero-hash-change, not a 14-field revert the sync must redo.

"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"


# ---------------------------------------------------------- Tab2
# (year, id, term, {field: value}); matched by term.
TAB2_EDITS = [(2025,
  'de56',
  'discipline',
  {'near_synonym_conditions': 'Subject là môn học trong chương trình; discipline là một ngành học '
                              'có phương pháp riêng ở bậc cao và đếm được (a discipline, another '
                              'discipline, disciplines). Nghĩa kỷ luật/sự kiểm soát của discipline '
                              'mới là không đếm được.',
   'pos': 'noun [C]'}),
 (2026,
  'de150',
  'bereavement',
  {'near_synonym_conditions': 'Loss of a loved one dễ hiểu; bereavement là danh từ trang trọng cho '
                              'việc mất người thân và giai đoạn tang chế, đếm được khi nói một lần '
                              'mất mát cụ thể (a bereavement).',
   'pos': 'noun [C/U]'}),
 (2025,
  'de1',
  'core subjects',
  {'near_synonym_conditions': 'Main subjects có thể là các môn chính một học sinh chọn; core '
                              'subjects là những môn nền tảng trong chương trình, thường là môn '
                              'bắt buộc nhưng không phải ở mọi hệ thống.'}),
 (2025,
  'de1',
  'secondary school',
  {'example_en': 'Whether international news should be taught in secondary school is still '
                 'debated.',
   'example_vi': 'Việc có nên dạy tin tức quốc tế ở trường trung học hay không vẫn còn gây tranh '
                 'luận.'}),
 (2025,
  'de2',
  'develop coordination',
  {'example_vi': 'Nhảy dây có thể phát triển khả năng phối hợp.',
   'vi': 'phát triển khả năng phối hợp'}),
 (2025, 'de2', 'inherently better', {'pos': 'adverb + comparative adjective'}),
 (2025,
  'de4',
  'grassroots programmes',
  {'example_vi': 'Nguồn tài trợ hỗ trợ các chương trình cấp cơ sở.',
   'vi': 'chương trình cấp cơ sở'}),
 (2025,
  'de4',
  'broader audiences',
  {'near_synonym_conditions': 'Wider audiences và broader audiences gần như thay thế được cho '
                              'nhau; cả hai đều nói lượng khán giả lớn/phạm vi tiếp cận rộng hơn, '
                              'không tự nó hàm ý khán giả đa dạng hơn.'}),
 (2025,
  'de5',
  'increasingly wide range',
  {'example_vi': 'Các cửa hàng bán ngày càng nhiều loại thiết bị gia dụng.',
   'near_synonym_conditions': 'Variety nhấn mạnh chủng loại; an increasingly wide range of + danh '
                              'từ số nhiều nói số lựa chọn thuộc loại đó ngày càng nhiều.',
   'vi': 'lựa chọn ngày càng đa dạng'}),
 (2025,
  'de5',
  'overconsumption',
  {'near_synonym_conditions': 'Excessive consumption và overconsumption gần nghĩa; overconsumption '
                              'là danh từ gọn, trang trọng hơn cho việc tiêu dùng vượt quá nhu cầu '
                              'hoặc nguồn lực sẵn có.'}),
 (2025,
  'de13',
  'public art',
  {'near_synonym_conditions': 'Art in public spaces nhấn mạnh vị trí trưng bày; public art gồm cả '
                              'tác phẩm/dự án nghệ thuật phục vụ công chúng.'}),
 (2025,
  'de14',
  'allotments',
  {'example_vi': 'Một công viên có thể được chuyển thành các mảnh đất trồng trọt cho thuê.',
   'vi': 'mảnh đất trồng trọt cho thuê'}),
 (2025,
  'de14',
  'general public use',
  {'example_vi': 'Các khu vườn làm giảm không gian xanh mở cho mọi người sử dụng chung.',
   'vi': 'sử dụng chung cho mọi người'}),
 (2025, 'de37', 'punished in the same way as adults', {'pos': 'passive verb phrase'}),
 (2025,
  'de37',
  'accountability',
  {'example_vi': 'Hình phạt có thể củng cố ý thức chịu trách nhiệm về hành vi.',
   'near_synonym_conditions': 'Responsibility là trách nhiệm nói chung; accountability là việc '
                              'phải chịu trách nhiệm về hành vi của mình, gồm cả việc giải trình '
                              'và chịu hậu quả.',
   'vi': 'trách nhiệm phải chịu hậu quả'}),
 (2025,
  'de37',
  'rehabilitation',
  {'example_en': 'Rehabilitation should respond to a young offender’s developmental needs.',
   'example_vi': 'Việc cải tạo nên đáp ứng nhu cầu phát triển của người phạm tội trẻ tuổi.'}),
 (2025,
  'de40',
  'public libraries',
  {'example_vi': 'Thư viện công cộng làm giảm rào cản tiếp cận tri thức.'}),
 (2025,
  'de40',
  'one-size-fits-all',
  {'example_vi': 'Một mô hình áp dụng chung cho mọi nơi không thể phù hợp với mọi thị trấn.',
   'vi': 'áp dụng một mẫu chung cho mọi trường hợp'}),
 (2025,
  'de42',
  'creative exposure',
  {'example_vi': 'Tiếp xúc với hoạt động sáng tạo có thể nuôi dưỡng tiềm năng.',
   'vi': 'sự tiếp xúc với hoạt động sáng tạo'}),
 (2025,
  'de42',
  'perception',
  {'example_vi': 'Khả năng cảm nhận tinh tế hơn giúp người học tự sửa bài.',
   'near_synonym_conditions': 'Awareness là sự nhận biết nói chung; perception là cách cảm '
                              'nhận/hiểu một điều gì (đếm được: a perception, perceptions), còn '
                              'khả năng cảm nhận qua giác quan thì không đếm được.',
   'pos': 'noun [C/U]',
   'vi': 'sự cảm nhận, nhận thức'}),
 (2025,
  'de42',
  'equally capable',
  {'example_vi': 'Luyện tập không khiến mọi người đều có năng lực ngang nhau.'}),
 (2025, 'de47', 'outweigh', {'ipa_br': '/ˌaʊtˈweɪ/'}),
 (2025,
  'de47',
  'prestige',
  {'example_vi': 'Uy thế đơn thuần không biện minh được chi phí.', 'vi': 'uy thế, danh giá'}),
 (2025,
  'de51',
  'intrusive',
  {'example_vi': 'Việc nhắm quảng cáo xâm phạm riêng tư cần được kiềm chế.',
   'vi': 'xâm phạm riêng tư, gây khó chịu'}),
 (2025,
  'de51',
  'campaign',
  {'example_vi': 'Một cửa hàng nhỏ có thể hướng một chiến dịch quảng cáo quy mô nhỏ tới người sống '
                 'gần đó.'}),
 (2025,
  'de54',
  'craft',
  {'example_en': 'Local craft producers may lose selling space.',
   'example_vi': 'Các nhà sản xuất thủ công địa phương có thể mất mặt bằng bán hàng.'}),
 (2025, 'de56', 'scientific research', {'vi': 'nghiên cứu khoa học'}),
 (2025,
  'de66',
  'credentials',
  {'example_en': 'A university degree gives graduates recognised credentials.',
   'example_vi': 'Bằng đại học mang lại cho người tốt nghiệp chứng chỉ được công nhận.'}),
 (2025,
  'de66',
  'skilled trades',
  {'example_vi': 'Các nghề đòi hỏi tay nghề mang lại lựa chọn thay thế đáng tin cậy.',
   'vi': 'các nghề đòi hỏi tay nghề'}),
 (2025,
  'de67',
  'food chain',
  {'example_en': 'Even a species that seems insignificant can be an essential link in a food '
                 'chain.',
   'example_vi': 'Ngay cả một loài tưởng như không quan trọng cũng có thể là mắt xích thiết yếu '
                 'trong chuỗi thức ăn.'}),
 (2025,
  'de76',
  'revenue',
  {'example_en': 'Higher sales volume does not always mean higher revenue if prices have been cut.',
   'example_vi': 'Lượng bán cao hơn không luôn có nghĩa là doanh thu cao hơn nếu giá đã bị giảm.'}),
 (2025,
  'de76',
  'promotional costs',
  {'example_en': 'Firms should compare the extra bookings a promotion generates with its '
                 'promotional costs.',
   'example_vi': 'Doanh nghiệp nên so sánh số lượt đặt thêm mà chương trình khuyến mãi tạo ra với '
                 'chi phí quảng bá của nó.'}),
 (2025,
  'de78',
  'facial expression',
  {'near_synonym_conditions': 'Facial cue là dấu hiệu trên khuôn mặt mà người đối diện đọc được; '
                              'facial expression là biểu cảm khuôn mặt được tạo ra.'}),
 (2025,
  'de78',
  'social cue',
  {'near_synonym_conditions': 'Social signal gần nghĩa; social cue là cách nói thường dùng trong '
                              'tâm lý học cho dấu hiệu xã hội mà người ta cần nhận ra và phản '
                              'hồi.'}),
 (2025,
  'de85',
  'adult illiteracy',
  {'example_vi': 'Tình trạng mù chữ hoặc đọc viết rất kém ở người lớn hạn chế khả năng tiếp cận '
                 'dịch vụ.',
   'vi': 'tình trạng mù chữ hoặc đọc viết rất kém ở người lớn'}),
 (2025, 'de85', 'access to education', {'ipa_br': '/ˈækses tə ˌedʒʊˈkeɪʃən/'}),
 (2025,
  'de85',
  'community centre',
  {'example_vi': 'Các lớp học ở trung tâm cộng đồng có không khí ít trang trọng hơn.'}),
 (2025,
  'de90',
  'patient choice',
  {'example_vi': 'Sự lựa chọn của bệnh nhân có thể quan trọng đối với điều trị theo kế hoạch '
                 '(không cấp cứu).'}),
 (2025,
  'de95',
  'life expectancy',
  {'near_synonym_conditions': 'Expected lifespan gần nghĩa; life expectancy là thuật ngữ chuẩn cho '
                              'tuổi thọ trung bình dự kiến của một nhóm dân số, không phải dự đoán '
                              'tuổi thọ của một cá nhân cụ thể.'}),
 (2025,
  'de95',
  'essential',
  {'near_synonym_conditions': 'Necessary yếu hơn essential (cần thiết so với thiết yếu/không thể '
                              'thiếu); unnecessary chỉ đơn giản là không cần thiết.'}),
 (2025,
  'de95',
  'genetics',
  {'example_en': 'Genetics influences disease risk.',
   'example_vi': 'Yếu tố di truyền ảnh hưởng đến nguy cơ mắc bệnh.'}),
 (2025,
  'de107',
  'young urban residents',
  {'near_synonym_conditions': 'Urban youth là cách gọi tập thể, trang trọng cho giới trẻ thành '
                              'thị; young urban residents chỉ từng cư dân trẻ cụ thể nên dùng khi '
                              'nói về con người và nhà ở.'}),
 (2025,
  'de107',
  'rented property',
  {'near_synonym_conditions': 'Rental cũng dùng được trong tiếng Anh Anh (rental property, the '
                              'rental market); rented property/rented accommodation là cách nói rõ '
                              'ràng, an toàn trong văn viết.'}),
 (2025,
  'de107',
  'starting income',
  {'example_en': 'Starting income may not cover central rents.',
   'example_vi': 'Thu nhập khởi điểm có thể không đủ trả tiền thuê nhà ở trung tâm.'}),
 (2025,
  'de108',
  'international relations',
  {'near_synonym_conditions': 'Ties between nations chỉ mối liên hệ giữa các nước; international '
                              'relations còn là ngành học và bao gồm ngoại giao, thương mại lẫn '
                              'xung đột, nên rộng và trung tính hơn.'}),
 (2025,
  'de108',
  'diplomatic treaties',
  {'example_vi': 'Hiệp ước giữa các quốc gia chỉ hiệu quả khi các chính phủ tin tưởng lẫn nhau.',
   'near_synonym_conditions': 'International agreements rộng hơn, gồm cả thoả thuận không ràng '
                              'buộc pháp lý; treaties là hiệp ước chính thức giữa các quốc gia — '
                              'diplomatic ở đây chỉ nhấn tính chất ngoại giao, không thêm nghĩa '
                              'mới.',
   'vi': 'hiệp ước giữa các quốc gia'}),
 (2025,
  'de110',
  'garden maintenance',
  {'example_en': 'A flat without a garden removes the burden of garden maintenance.',
   'example_vi': 'Một căn hộ không có vườn giúp tránh gánh nặng bảo trì vườn.'}),
 (2026,
  'de4',
  'social skills',
  {'example_en': 'Good social skills can matter as much as qualifications in many jobs.',
   'example_vi': 'Kỹ năng xã hội tốt có thể quan trọng ngang bằng cấp trong nhiều công việc.'}),
 (2026,
  'de4',
  'legal competence',
  {'example_vi': 'Phải thừa nhận rằng bằng cấp vẫn quan trọng hơn trong một số nghề vì chúng chứng '
                 'nhận kiến thức thiết yếu và tư cách pháp lý để hành nghề.',
   'near_synonym_conditions': 'Trong ngữ cảnh này legal competence là tư cách pháp lý được phép '
                              'hành nghề, không phải năng lực hiểu biết pháp luật (legal '
                              'ability/knowledge).',
   'vi': 'tư cách pháp lý để hành nghề'}),
 (2026,
  'de4',
  'outgoing shift',
  {'near_synonym': 'shift that is finishing',
   'near_synonym_conditions': 'Shift that is finishing là cách diễn đạt rõ nghĩa; tránh departing '
                              'shift vì không tự nhiên — dùng outgoing shift cho ca sắp kết '
                              'thúc/bàn giao.'}),
 (2026, 'de13', 'reused beyond its original purpose', {'pos': 'passive verb phrase'}),
 (2026,
  'de25',
  'legumes',
  {'near_synonym_conditions': 'Pulses là hạt khô của cây họ đậu (đậu lăng, đậu gà khô); legumes '
                              'rộng hơn, gồm cả cây họ đậu tươi như đậu Hà Lan, đậu que.'}),
 (2026,
  'de25',
  'access barriers',
  {'example_en': 'Access barriers can justify limited exceptions for people who cannot use the '
                 'standard service.',
   'example_vi': 'Rào cản tiếp cận có thể biện minh cho những ngoại lệ giới hạn dành cho người '
                 'không dùng được dịch vụ tiêu chuẩn.'}),
 (2026,
  'de26',
  'relative incomes',
  {'example_vi': 'Hạnh phúc và sự an lạc không chỉ phụ thuộc vào thu nhập tương đối.'}),
 (2026,
  'de26',
  'ordinary wages',
  {'example_en': 'Ordinary wages alone may not close a wide income gap.',
   'example_vi': 'Chỉ riêng mức lương thông thường có thể không thu hẹp được khoảng cách thu nhập '
                 'lớn.',
   'near_synonym_conditions': 'Basic wage dễ bị hiểu là lương cơ bản/tối thiểu; ordinary wages '
                              'trong bài mẫu chỉ mức lương thông thường của người lao động, không '
                              'phải lương cao của giới giàu.',
   'vi': 'lương của người lao động thông thường'}),
 (2026, 'de31', 'suitability', {'example_vi': 'Sự phù hợp nên được đánh giá theo từng cá nhân.'}),
 (2026,
  'de35',
  'aptitude',
  {'example_en': 'A pupil’s aptitude should inform the route they choose after school.',
   'example_vi': 'Năng khiếu của học sinh nên định hướng con đường các em chọn sau khi rời '
                 'trường.'}),
 (2026, 'de35', 'long-term effort', {'ipa_br': '/ˌlɒŋˈtɜːm ˈefət/'}),
 (2026,
  'de38',
  'electronic games',
  {'example_en': 'Electronic games can dominate a teenager’s free time.',
   'example_vi': 'Trò chơi điện tử có thể chiếm phần lớn thời gian rảnh của thanh thiếu niên.'}),
 (2026, 'de38', 'heavy use', {'example_vi': 'Sử dụng quá nhiều có thể làm rối nếp sinh hoạt.'}),
 (2026,
  'de40',
  'public pension',
  {'near_synonym_conditions': 'State pension là lương hưu nhà nước trả cụ thể; public pension rộng '
                              'hơn, gồm lương hưu từ quỹ công nói chung.',
   'vi': 'lương hưu công'}),
 (2026,
  'de40',
  'public floor',
  {'near_synonym_conditions': 'Minimum public income nói rõ mức thu nhập tối thiểu; public floor '
                              'là cách nói ẩn dụ trong bài mẫu, không phải thuật ngữ chuẩn — khi '
                              'tự viết nên dùng minimum income guaranteed by the state.'}),
 (2026,
  'de41',
  'year-round',
  {'near_synonym_conditions': 'Throughout the year là cụm trạng ngữ đứng sau động từ; year-round '
                              'là tính từ đứng trước danh từ (year-round availability) hoặc sau be '
                              '(available year-round).'}),
 (2026, 'de41', 'in season', {'pos': 'prepositional phrase (predicative)'}),
 (2026,
  'de45',
  'e-book',
  {'example_en': 'Users can search within an e-book from home.',
   'example_vi': 'Người dùng có thể tra cứu trong sách điện tử ngay tại nhà.'}),
 (2026,
  'de47',
  'passive attention',
  {'near_synonym_conditions': 'Passive listening chỉ là nghe thụ động; passive attention rộng hơn: '
                              'tiếp nhận thông tin mà không tham gia, đối lập với việc chủ động '
                              'tham gia vào bài học.'}),
 (2026,
  'de47',
  'late-night screen use',
  {'near_synonym_conditions': 'Night-time device use gần nghĩa, nhấn thiết bị; late-night screen '
                              'use nhấn dùng màn hình vào khuya, khác screen time là tổng thời '
                              'lượng nhìn màn hình.'}),
 (2026,
  'de48',
  'poor balance',
  {'example_vi': 'Khả năng giữ thăng bằng kém có thể khiến lời khuyên chung khó thực hiện.'}),
 (2026,
  'de48',
  'low-impact',
  {'example_vi': 'Các chương trình cộng đồng cung cấp bài tập ít va đập.',
   'near_synonym_conditions': 'Gentle mơ hồ; low-impact chỉ bài tập ít va đập và ít tải lên khớp, '
                              'nhưng không chỉ giới hạn ở khớp.',
   'vi': 'ít va đập, nhẹ nhàng'}),
 (2026,
  'de50',
  'serious accident',
  {'near_synonym_conditions': 'Major accident nhấn quy mô vụ tai nạn; serious accident là cụm kết '
                              'hợp chuẩn cho tai nạn nghiêm trọng. Severe accident cũng dùng được, '
                              'còn severe thường đi với injury/pain/weather.'}),
 (2026,
  'de50',
  'defensible level',
  {'example_vi': 'Lệnh cấm phù hợp khi rủi ro không thể giảm xuống mức có thể biện minh được.',
   'near_synonym_conditions': 'Safe level nghe như an toàn tuyệt đối; a defensible level là mức '
                              'rủi ro còn lại mà cơ quan quản lý có thể biện minh là chấp nhận '
                              'được, không phải mức an toàn hoàn toàn.',
   'vi': 'mức rủi ro có thể chấp nhận và biện minh được'}),
 (2026,
  'de51',
  'full-time education',
  {'example_vi': 'Người trẻ nên tiếp tục học toàn thời gian đến năm 18 tuổi.'}),
 (2026,
  'de51',
  'compulsory schooling',
  {'near_synonym_conditions': 'Compulsory schooling là giai đoạn học bắt buộc ở trường phổ thông; '
                              'nó không tự nó có nghĩa là học toàn thời gian, và mandatory '
                              'education rộng hơn, có thể gồm đào tạo ngoài trường.'}),
 (2026,
  'de51',
  'attainment',
  {'example_vi': 'Học lâu hơn có thể nâng mức trình độ đạt được khi chất lượng giảng dạy cao.',
   'vi': 'mức trình độ đạt được'}),
 (2026,
  'de55',
  'demanding goal',
  {'example_vi': 'Một mục tiêu đòi hỏi cao giúp định hướng cho nỗ lực.'}),
 (2026,
  'de55',
  'persist',
  {'near_synonym_conditions': 'Keep going thông dụng; persist trang trọng hơn và đi với in + V-ing '
                              '(persist in trying), with (persist with a plan) hoặc through '
                              '(persist through setbacks).'}),
 (2026,
  'de60',
  'overharvesting',
  {'example_vi': 'Khai thác quá mức có thể làm cạn kiệt quần thể nhanh chóng.',
   'vi': 'khai thác quá mức tài nguyên sinh vật'}),
 (2026,
  'de60',
  'introduced species',
  {'near_synonym_conditions': 'Invasive species là loài ngoại lai lan mạnh/gây hại; introduced '
                              'species chỉ nguồn gốc được con người đưa vào, và species giữ nguyên '
                              'dạng ở số nhiều.',
   'pos': 'noun phrase [C; species không đổi dạng số nhiều]'}),
 (2026,
  'de68',
  'waste materials',
  {'example_en': 'Too few waste materials are recycled.',
   'example_vi': 'Quá ít vật liệu thải được tái chế.'}),
 (2026,
  'de68',
  'general waste',
  {'example_vi': 'Mọi người bỏ mọi thứ vào thùng rác thải thông thường.',
   'near_synonym_conditions': 'Ordinary rubbish là cách nói thông thường; general waste là thuật '
                              'ngữ phân loại rác còn lại sau khi đã tách rác tái chế/rác thực '
                              'phẩm, không phải mọi rác đều không tái chế được.',
   'vi': 'rác thải thông thường'}),
 (2026,
  'de68',
  'kerbside collection',
  {'example_vi': 'Thu gom bên lề đường kết hợp sự tiện lợi với động lực phân loại rác.'}),
 (2026,
  'de75',
  'task-specific practice',
  {'example_vi': 'Luyện tập theo nhiệm vụ cụ thể giúp người học lớn tuổi tiết kiệm thời gian.'}),
 (2026,
  'de75',
  'safety-critical skills',
  {'example_vi': 'Kỹ năng quan trọng về an toàn cần được giảng dạy bởi chuyên gia.'}),
 (2026,
  'de79',
  'temporary peaks',
  {'example_vi': 'Tính linh hoạt có thể đáp ứng những cao điểm tạm thời thực sự.'}),
 (2026,
  'de80',
  'monetary rewards',
  {'near_synonym_conditions': 'Financial incentives là động lực tài chính đưa ra trước để khuyến '
                              'khích hành vi; monetary rewards là phần thưởng tiền bạc, thường '
                              'trao sau khi đạt thành tích nhưng không nhất thiết luôn vậy.'}),
 (2026,
  'de80',
  'career progress',
  {'example_vi': 'Sự tiến triển trong sự nghiệp có thể giữ người ta ở lại một công việc.',
   'vi': 'sự tiến triển trong sự nghiệp'}),
 (2026,
  'de81',
  'precise feedback',
  {'example_en': 'Precise feedback showed her exactly which paragraph to rewrite.',
   'example_vi': 'Phản hồi chính xác chỉ cho cô ấy đúng đoạn văn cần viết lại.'}),
 (2026,
  'de81',
  'recurring fault',
  {'example_en': 'Her essays showed one recurring fault: unsupported claims.',
   'example_vi': 'Bài luận của cô ấy có một lỗi lặp lại: khẳng định không có bằng chứng.',
   'near_synonym_conditions': 'Repeated mistake dùng cho lỗi hành vi của người; recurring fault là '
                              'lỗi lặp đi lặp lại trong bài làm, quy trình hoặc hệ thống.'}),
 (2026, 'de81', 'access to opportunities', {'ipa_br': '/ˈækses tə ˌɒpəˈtjuːnətiz/'}),
 (2026,
  'de82',
  'long commute',
  {'example_vi': 'Chuyến đi làm dài để lại ít thời gian cho gia đình.',
   'vi': 'chuyến đi làm dài (xa hoặc tốn nhiều thời gian)'}),
 (2026,
  'de83',
  'domestic works',
  {'example_vi': 'Tác phẩm của nghệ sĩ trong nước chiếm phòng trưng bày đầu tiên.',
   'vi': 'tác phẩm của nghệ sĩ trong nước'}),
 (2026,
  'de83',
  'surviving example',
  {'example_vi': 'Tấm thảm thêu là mẫu vật còn sót lại duy nhất của nghề thủ công đó.',
   'vi': 'mẫu vật còn sót lại'}),
 (2026,
  'de88',
  'public proposals',
  {'example_vi': 'Cư dân có thể phản hồi các đề xuất đưa ra lấy ý kiến công chúng.',
   'vi': 'đề xuất đưa ra lấy ý kiến công chúng'}),
 (2026,
  'de88',
  'civic decisions',
  {'example_en': 'Voting in local elections is one of the civic decisions residents make together.',
   'example_vi': 'Bỏ phiếu trong bầu cử địa phương là một trong những quyết định công dân mà cư '
                 'dân cùng đưa ra.'}),
 (2026,
  'de88',
  'replacement bus stops',
  {'example_vi': 'Hành khách nên kiểm tra các điểm dừng xe buýt thay thế tàu trước khi đi.',
   'vi': 'điểm dừng xe buýt thay thế tàu'}),
 (2026,
  'de100',
  'price-sensitive drivers',
  {'example_vi': 'Người lái nhạy với giá có thể thay đổi lựa chọn đi lại khi không còn phải trả '
                 'vé.'}),
 (2026,
  'de100',
  'recurring charge',
  {'example_en': 'Removing the recurring charge for daily bus travel encourages bus use.',
   'example_vi': 'Bỏ khoản phí lặp lại cho việc đi xe buýt hằng ngày khuyến khích sử dụng xe '
                 'buýt.'}),
 (2026,
  'de106',
  'meaningful consent',
  {'example_en': 'Objects were removed without meaningful consent from the community.',
   'example_vi': 'Hiện vật đã bị lấy đi mà không có sự đồng thuận thực chất của cộng đồng.'}),
 (2026,
  'de106',
  'looting',
  {'example_en': 'Looting has stripped temples of objects without consent.',
   'example_vi': 'Cướp bóc đã lấy đi hiện vật khỏi đền chùa mà không có sự đồng thuận.'}),
 (2026,
  'de106',
  'source community',
  {'example_vi': 'Cộng đồng gốc của di sản quyết định khả năng tiếp cận.',
   'vi': 'cộng đồng gốc của di sản'}),
 (2026,
  'de116',
  'large-scale philanthropy',
  {'example_en': 'Governments should meet basic needs rather than rely on large-scale '
                 'philanthropy.',
   'example_vi': 'Chính phủ nên đáp ứng các nhu cầu cơ bản thay vì trông cậy vào hoạt động thiện '
                 'nguyện quy mô lớn.'}),
 (2026,
  'de119',
  'inhabitants',
  {'near_synonym_conditions': 'Inhabitants là dân số của một nơi nói chung; residents là những '
                              'người đang sống tại một nơi cụ thể (thành phố, toà nhà, viện dưỡng '
                              'lão) và không tự nó hàm ý tình trạng cư trú hợp pháp.'}),
 (2026,
  'de125',
  'later life',
  {'example_en': 'Later life still brings real difficulties, but practical support helps older '
                 'people stay in control.',
   'example_vi': 'Tuổi già vẫn có những khó khăn thực tế, nhưng sự hỗ trợ thiết thực giúp người '
                 'cao tuổi giữ quyền tự chủ.'}),
 (2026,
  'de125',
  'easy-to-use phone calls',
  {'example_vi': 'Sự giúp đỡ với việc thường ngày có thể giữ được sự độc lập tại nhà, trong khi '
                 'cuộc gọi điện thoại dễ thực hiện có thể giúp họ duy trì quan hệ gia đình bất '
                 'chấp khoảng cách.',
   'near_synonym_conditions': 'Accessible calls là cách nói gọn; easy-to-use phone calls trong bài '
                              'mẫu chỉ cuộc gọi dễ thực hiện đối với người cao tuổi, không tự nó '
                              'khẳng định thiết kế dành riêng cho người khuyết tật.',
   'vi': 'cuộc gọi điện thoại dễ thực hiện'}),
 (2026,
  'de131',
  'avoidable disease',
  {'example_en': 'Clean water and vaccination reduce avoidable disease.',
   'example_vi': 'Nước sạch và tiêm chủng làm giảm bệnh có thể phòng tránh được.'}),
 (2026,
  'de131',
  'population health',
  {'near_synonym_conditions': 'Public health là lĩnh vực/chính sách y tế công cộng; population '
                              'health là tình trạng sức khỏe của cả một dân số — hai khái niệm '
                              'liên quan chặt chẽ, không tách biệt tuyệt đối.'}),
 (2026,
  'de133',
  'locally produced films and programmes',
  {'near_synonym_conditions': 'Domestic films and TV programmes nhấn phim/chương trình của một '
                              'quốc gia so với nước ngoài; locally produced films and programmes '
                              'nhấn chúng được sản xuất tại địa phương/trong nước chứ không nhập '
                              'khẩu — domestic ở đây không có nghĩa là thị trường.'}),
 (2026,
  'de133',
  'bilingual town',
  {'example_en': 'A bilingual town may run its schools and council services in two languages.',
   'example_vi': 'Một thị trấn song ngữ có thể vận hành trường học và dịch vụ hội đồng bằng hai '
                 'ngôn ngữ.'}),
 (2026,
  'de134',
  'the impact of advertising',
  {'near_synonym_conditions': 'Advertising influence và the impact of advertising gần như thay thế '
                              'được cho nhau; impact nhấn mạnh mức độ tác động, influence nhấn ảnh '
                              'hưởng lên lựa chọn của người mua.'}),
 (2026,
  'de134',
  'influencer advertising',
  {'example_en': 'Hidden influencer advertising can create new risks for consumers.',
   'example_vi': 'Quảng cáo ẩn qua người ảnh hưởng có thể tạo ra rủi ro mới cho người tiêu dùng.'}),
 (2026,
  'de138',
  'memorised headlines',
  {'example_vi': 'Tiêu đề học thuộc nhanh chóng bị quên khi học sinh không hiểu câu chuyện.',
   'vi': 'tiêu đề học thuộc'})]

# ---------------------------------------------------------- Tab1
# (year, id, paraphrase_index_1based, {field: value})
TAB1_EDITS = [
 (2025,'de80',2,{
  'en':'The debate is whether people should have the right to use fresh water as they like or whether governments should strictly control its use.',
  'vi':'Tranh luận là người dân nên có quyền dùng nước ngọt theo ý muốn hay chính phủ nên kiểm soát nghiêm việc sử dụng nước.',
  'note':'Giữ right to use as they like và strictly control; không rút thành individual choice nhẹ hơn.'}),
 (2025,'de13',1,{
  'en':'Some people suggest that governments ought to fund artworks in shared spaces, from paintings to statues, to make towns and cities pleasanter places to live.',
  'vi':'Một số người đề xuất chính phủ nên tài trợ tác phẩm nghệ thuật ở không gian chung, từ tranh đến tượng, để thị trấn và thành phố trở thành nơi dễ sống hơn.',
  'note':'Giữ some people suggest và towns and cities; ought to fund giữ should spend money, shared spaces giữ public.'}),
 (2025,'de100',1,{
  'en':'Quality of life in large cities is deteriorating in many countries, and its causes and possible remedies need to be identified.',
  'vi':'Chất lượng sống ở các thành phố lớn đang xấu đi ở nhiều quốc gia, và cần xác định nguyên nhân cùng biện pháp khắc phục khả thi.',
  'note':'Deteriorating thay getting worse; giữ many countries, large cities và hai nhiệm vụ causes/measures.'}),
]
# (year, id, analysis_index_1based, new_text)
TAB1_ANALYSIS_EDITS = [
 (2025,'de66',3,
  'Ý kiến riêng phải chọn rõ: nghiêng về A (đại học là con đường tốt nhất), nghiêng về B (điều đó không còn đúng), hoặc nêu ranh giới tích hợp. Chỉ chia theo ngành/người học là lập trường tích hợp, không thay cho việc nghiêng về A hay B.'),
]

# ------------------------------------------- Tab3 formula / cloze
# D#33: one coordinated NP, one slot; JS chip classifier and
# source structure mirror still required (see docstring).
FORMULA_EDITS = [
 (2026,'de26','largely_agree','intro2',
  'Although [nội dung] also depends on [nội dung] and relationships, I largely agree that reducing the [nội dung] between [nội dung] is the best [nội dung] to ensure a happier [nội dung], because it relieves insecurity and broadens access to the conditions that support well-being.'),
]
# D cloze single-answer alternatives: (year,id,stance,slot,
# answers, hintVi); span unchanged.
CLOZE_VARIANT_EDITS = [
 (2025,'de108','completely_agree','b1s3',
  ['trust','confidence'],
  'Danh từ trong cụm requires … built through good relations (niềm tin được xây dựng qua quan hệ tốt).'),
 (2025,'de13','largely_disagree','b2s3',
  ['function','operate','work'],
  'Động từ sau cannot, đi với effectively: vận hành hiệu quả.'),
 (2026,'de56','completely_agree','b1_six_p_branch',
  ['supervised','guided'],
  'Tính từ đứng trước “practical work” trong cụm danh từ của câu mẫu.'),
 (2025,'de57','disagree','b1s4',
  ['effective','efficient','successful'],
  'Tính từ đứng trước “environmental outcomes” trong cụm danh từ của câu mẫu.'),
]

# Cloze multi-occurrence retargets: (records, hand-chosen
# single-occurrence span text, target, hintVi, answers).
# Span offsets are located by exact unique occurrence and
# asserted; hint must not contain any answer.
CLOZE_RETARGETS = [([(2025, 'de3', 'largely_agree', 'conclusion')],
  'essential',
  'collocation_head',
  'Tính từ trong cụm remains … for certain advanced professions (không thể thiếu đối với).',
  ['essential']),
 ([(2025, 'de3', 'completely_disagree', 'conclusion')],
  'disagree',
  'verb_pattern',
  'Động từ chính đi với mệnh đề that ngay sau chỗ trống, thể hiện không đồng ý hoàn toàn.',
  ['disagree']),
 ([(2025, 'de8', 'largely_agree', 'conclusion')],
  'opportunities',
  'collocation_head',
  'Danh từ trong cụm daily … for exercise (cơ hội hằng ngày để vận động).',
  ['opportunities']),
 ([(2025, 'de10', 'largely_agree', 'conclusion')],
  'essential',
  'collocation_head',
  'Tính từ trong cụm remains … for professional expertise (không thể thiếu đối với).',
  ['essential']),
 ([(2025, 'de10', 'completely_agree', 'conclusion')],
  'adapt',
  'collocation_head',
  'Động từ trong cụm helps graduates … across changing careers (thích nghi với).',
  ['adapt']),
 ([(2025, 'de10', 'completely_disagree', 'b2s1')],
  'enables',
  'verb_pattern',
  'Động từ trong mẫu … students to contribute (giúp ai có thể làm gì).',
  ['enables']),
 ([(2025, 'de11', 'agree', 'b1s1')],
  'earnings',
  'collocation_head',
  'Danh từ chủ ngữ của belong to them: số tiền người ta kiếm được.',
  ['earnings']),
 ([(2025, 'de16', 'completely_disagree', 'conclusion')],
  'independence',
  'collocation_head',
  'Danh từ trong cụm the … and cross-cultural understanding it develops (sự độc lập).',
  ['independence']),
 ([(2025, 'de17', 'largely_disagree', 'conclusion')],
  'responsible',
  'collocation_head',
  'Tính từ trong cụm are … for public amenities (chịu trách nhiệm về).',
  ['responsible']),
 ([(2025, 'de17', 'completely_disagree', 'b2s2')],
  'rely',
  'collocation_head',
  'Động từ trong cụm come to … on it (dựa vào).',
  ['rely']),
 ([(2025, 'de17', 'completely_disagree', 'b2s3')],
  'ties',
  'collocation_head',
  'Động từ trong cụm … access to where firms are based (gắn khả năng tiếp cận với).',
  ['ties']),
 ([(2025, 'de22', 'view_a_stronger', 'b2s2')],
  'protects',
  'collocation_head',
  'Động từ trong cụm … the public from violent offenders (bảo vệ ai khỏi).',
  ['protects']),
 ([(2025, 'de22', 'integrated', 'intro2')],
  'effective',
  'collocation_head',
  'Tính từ trong cụm more … for less serious offences (hiệu quả đối với).',
  ['effective']),
 ([(2025, 'de22', 'integrated', 'conclusion'), (2026, 'de151', 'integrated', 'conclusion')],
  'effective',
  'collocation_head',
  'Tính từ trong cụm more … for many less serious offences (hiệu quả đối với).',
  ['effective']),
 ([(2025, 'de24', 'default', 'b1s3')],
  'market',
  'collocation_head',
  'Động từ trong cụm aggressively … cosmetic surgery as a quick solution (quảng bá/bán như).',
  ['market']),
 ([(2025, 'de25', 'default', 'b1s1')],
  'driven',
  'collocation_head',
  'Phân từ trong cụm is … by labour-market demand (được thúc đẩy bởi).',
  ['driven']),
 ([(2025, 'de25', 'default', 'b2s2')],
  'pressure',
  'collocation_head',
  'Danh từ trong cụm place sustained … on students (gây áp lực lên).',
  ['pressure']),
 ([(2025, 'de27', 'default', 'intro1')],
  'role',
  'collocation_head',
  'Danh từ trong cụm plays an important … in most people’s lives (đóng vai trò).',
  ['role']),
 ([(2025, 'de27', 'default', 'b1s2')], 'reliable', 'collocation_head', 'Tính từ đứng trước information: thông tin đáng tin cậy.', ['reliable']),
 ([(2026, 'de147', 'default', 'b1s2')], 'reliable information', 'collocation_head', 'Cụm danh từ chỉ thông tin đáng tin cậy.', ['reliable information']),
 ([(2025, 'de28', 'default', 'intro2')], 'career mobility', 'collocation_head', 'Cụm danh từ chỉ khả năng chuyển việc/nơi làm việc vì nghề nghiệp.', ['career mobility']),
 ([(2025, 'de29', 'default', 'b2s1')], 'harsh penalties', 'collocation_head', 'Cụm danh từ chỉ hình phạt khắc nghiệt dành cho người phạm tội.', ['harsh penalties']),
 ([(2025, 'de34', 'completely_agree', 'b1s3')],
  'alternatives',
  'collocation_head',
  'Danh từ trong cụm offer young people … to committing offences (lựa chọn thay thế cho).',
  ['alternatives']),
 ([(2025, 'de34', 'completely_agree', 'b2g7_n16_de34_completely_agree_body2_rehab_qualification_s5')], 'lawful employment', 'collocation_head', 'Cụm danh từ chỉ việc làm hợp pháp, đúng luật.', ['lawful employment']),
 ([(2025, 'de40', 'view_a_stronger', 'conclusion')], 'equitable access', 'collocation_head', 'Cụm danh từ chỉ khả năng tiếp cận công bằng.', ['equitable access']),
 ([(2025, 'de43', 'view_a_stronger', 'b2s4'),
   (2025, 'de43', 'view_b_stronger', 'b1s4'),
   (2025, 'de43', 'integrated', 'b1s4')],
  'appeal',
  'collocation_head',
  'Động từ trong cụm can … to families (thu hút/hấp dẫn đối với).',
  ['appeal']),
 ([(2025, 'de44', 'view_a_stronger', 'conclusion')],
  'outweigh',
  'collocation_head',
  'Động từ trong cụm those wider benefits … the view that sport is merely a leisure activity (vượt '
  'trội hơn).',
  ['outweigh']),
 ([(2025, 'de44', 'view_b_stronger', 'b2s1')],
  'obtained',
  'collocation_head',
  'Phân từ trong cụm can be … in other ways (có thể đạt được bằng cách khác).',
  ['obtained']),
 ([(2025, 'de45', 'view_b_stronger', 'intro2')],
  'access',
  'collocation_head',
  'Danh từ trong cụm equal … to education (khả năng tiếp cận giáo dục).',
  ['access']),
 ([(2025, 'de48', 'integrated', 'conclusion')],
  'reinforce',
  'collocation_head',
  'Động từ trong cụm can … each other (củng cố lẫn nhau).',
  ['reinforce']),
 ([(2025, 'de52', 'completely_agree', 'conclusion')],
  'outweigh',
  'collocation_head',
  'Động từ trong cụm disadvantages … its advantages (vượt trội hơn).',
  ['outweigh']),
 ([(2025, 'de53', 'largely_disagree', 'conclusion')], 'sustainable growth', 'collocation_head', 'Cụm danh từ chỉ tăng trưởng bền vững, không đánh đổi tương lai.', ['sustainable growth']),
 ([(2025, 'de53', 'completely_agree', 'b1s1')],
  'deforestation',
  'collocation_head',
  'Danh từ trong cụm expansion based on … and pollution (phá rừng).',
  ['deforestation']),
 ([(2025, 'de61', 'largely_agree', 'b1s3'),
   (2025, 'de61', 'largely_disagree', 'b2s3'),
   (2025, 'de61', 'completely_disagree', 'b1s3')],
  'networks',
  'collocation_head',
  'Danh từ trong cụm build … (xây dựng mạng lưới quan hệ).',
  ['networks']),
 ([(2025, 'de67', 'integrated', 'intro2')],
  'biodiversity',
  'collocation_head',
  'Danh từ chủ ngữ của depends on ecological balance: đa dạng sinh học.',
  ['biodiversity']),
 ([(2025, 'de69', 'completely_disagree', 'conclusion')],
  'discourage',
  'verb_pattern',
  'Động từ trong mẫu … somebody from seeking help (khiến ai ngại/không làm gì).',
  ['discourage']),
 ([(2025, 'de71', 'completely_agree', 'conclusion')],
  'favour',
  'verb_pattern',
  'Động từ trong mẫu I … reducing non-essential flights (ủng hộ việc làm gì).',
  ['favour']),
 ([(2025, 'de74', 'default', 'b2s2')], 'ruthless', 'collocation_head', 'Tính từ đứng trước behaviour: hành vi tàn nhẫn, không khoan nhượng.', ['ruthless']),
 ([(2026, 'de55', 'default', 'b2s2')], 'ruthless behaviour', 'collocation_head', 'Cụm danh từ chỉ hành vi tàn nhẫn, không khoan nhượng.', ['ruthless behaviour']),
 ([(2025, 'de80', 'integrated', 'intro2')],
  'regulate',
  'collocation_head',
  'Động từ trong cụm governments should … excessive consumption (điều tiết/kiểm soát).',
  ['regulate']),
 ([(2025, 'de91', 'completely_disagree', 'conclusion')],
  'targeted',
  'collocation_head',
  'Tính từ đứng trước traffic management: quản lý giao thông có mục tiêu cụ thể.',
  ['targeted']),
 ([(2025, 'de93', 'largely_agree', 'b2s3')],
  'urgent',
  'collocation_head',
  'Tính từ đứng trước public services: dịch vụ công cấp thiết.',
  ['urgent']),
 ([(2025, 'de95', 'completely_agree', 'b1s1')],
  'principally',
  'collocation_head',
  'Trạng từ trong cụm depends … on genetics (chủ yếu phụ thuộc vào).',
  ['principally']),
 ([(2025, 'de96', 'default', 'conclusion')],
  'retrain',
  'collocation_head',
  'Động từ trong cụm faster than many can … (đào tạo lại).',
  ['retrain']),
 ([(2025, 'de102', 'view_a_stronger', 'b1s4'),
   (2025, 'de102', 'view_b_stronger', 'b2s4'),
   (2025, 'de102', 'integrated', 'b2s4')],
  'exposure',
  'collocation_head',
  'Danh từ trong cụm excessive … to advertising (sự tiếp xúc với).',
  ['exposure']),
 ([(2025, 'de102', 'view_a_stronger', 'b1s5'),
   (2025, 'de102', 'view_b_stronger', 'b2s5'),
   (2025, 'de102', 'integrated', 'b2s5')],
  'match',
  'collocation_head',
  'Động từ trong cụm simply to … their peers (theo kịp/bằng bạn bè).',
  ['match']),
 ([(2025,
    'de104',
    'completely_agree',
    'b2g7_n13_de104_completely_agree_body2_interview_worksamples_1_s4')],
  'revise',
  'collocation_head',
  'Động từ trong mẫu be asked to … a simple layout (sửa lại).',
  ['revise']),
 ([(2025, 'de106', 'default', 'b2s2')], 'population ageing', 'collocation_head', 'Cụm danh từ chỉ già hoá dân số.', ['population ageing']),
 ([(2025, 'de107', 'default', 'intro1')],
  'rapidly',
  'collocation_head',
  'Trạng từ trong cụm are growing … (tăng trưởng nhanh chóng).',
  ['rapidly']),
 ([(2025,
    'de112',
    'completely_disagree',
    'b2g7_n15_de112_completely_disagree_body2_creative_1_s3')],
  'depends',
  'verb_pattern',
  'Động từ chính trong cấu trúc … on designers, entrepreneurs and communicators (phụ thuộc vào '
  'ai).',
  ['depends', 'relies']),
 ([(2025, 'de114', 'default', 'intro1')],
  'harder',
  'collocation_head',
  'Tính từ so sánh hơn trong cụm find studying at university … than studying at school (khó hơn).',
  ['harder']),
 ([(2025, 'de115', 'default', 'b1s5')],
  'pushing',
  'collocation_head',
  'Động từ trong cụm … up demand for feed and farmland (đẩy nhu cầu tăng lên).',
  ['pushing']),
 ([(2026, 'de3', 'default', 'intro2')],
  'linked',
  'collocation_head',
  'Phân từ trong cụm are often … to time pressure (có liên quan đến).',
  ['linked']),
 ([(2026, 'de11', 'completely_disagree', 'b1s1')],
  'guarantee',
  'verb_pattern',
  'Động từ trong mẫu cannot … that any particular child studies (bảo đảm rằng).',
  ['guarantee']),
 ([(2026, 'de18', 'disadvantages_outweigh', 'b1_six_p_result'),
   (2026, 'de18', 'advantages_outweigh', 'b2_six_p_result')],
  'contribute',
  'collocation_head',
  'Động từ trong cụm … to the discussion (đóng góp vào).',
  ['contribute']),
 ([(2026, 'de27', 'largely_disagree', 'conclusion')],
  'burdened',
  'collocation_head',
  'Phân từ trong cụm should not be … with responsibilities (bị gánh thêm trách nhiệm).',
  ['burdened']),
 ([(2026, 'de27', 'completely_agree', 'conclusion')], 'staff retention', 'collocation_head', 'Cụm danh từ chỉ việc giữ chân nhân viên.', ['staff retention']),
 ([(2026, 'de28', 'largely_disagree', 'b2_six_p_detail'),
   (2026, 'de28', 'largely_agree', 'b1_six_p_detail')],
  'recorded',
  'collocation_head',
  'Tính từ đứng trước sales: doanh số được ghi nhận.',
  ['recorded']),
 ([(2026, 'de31', 'view_a_stronger', 'conclusion')],
  'assessments',
  'collocation_head',
  'Danh từ trong cụm demanding … (các bài đánh giá đòi hỏi cao).',
  ['assessments']),
 ([(2026, 'de36', 'default', 'conclusion')],
  'lack',
  'collocation_head',
  'Danh từ trong cụm a … of experience (sự thiếu kinh nghiệm).',
  ['lack']),
 ([(2026, 'de37', 'view_a_stronger', 'intro2')],
  'responsibility',
  'collocation_head',
  'Danh từ trong cụm give the state … for ensuring a healthy diet (giao trách nhiệm cho).',
  ['responsibility']),
 ([(2026, 'de43', 'default', 'b1s2')],
  'literacy',
  'collocation_head',
  'Danh từ trong cụm limited … (khả năng đọc viết hạn chế).',
  ['literacy']),
 ([(2026, 'de51', 'completely_agree', 'conclusion')],
  'qualify',
  'collocation_head',
  'Động từ trong cụm gives young people time to … (đủ điều kiện/đạt chứng chỉ).',
  ['qualify']),
 ([(2026, 'de62', 'integrated', 'b2_six_p_branch'),
   (2026, 'de62', 'view_a_stronger', 'b1_six_p_branch'),
   (2026, 'de62', 'view_b_stronger', 'b2_six_p_branch')],
  'graduates',
  'collocation_head',
  'Danh từ trong cụm goes directly to … (người tốt nghiệp).',
  ['graduates']),
 ([(2026, 'de62', 'view_a_stronger', 'b2s1')],
  'distributed',
  'collocation_head',
  'Phân từ trong cụm is not … according to family income (được phân bổ theo).',
  ['distributed']),
 ([(2026, 'de68', 'default', 'b1s1')], 'collection point', 'collocation_head', 'Cụm danh từ chỉ điểm thu gom để tái chế.', ['collection point']),
 ([(2026, 'de72', 'integrated', 'conclusion')],
  'resilient',
  'collocation_head',
  'Tính từ trong cụm outside ties remain … when jobs change (bền vững, khó bị phá vỡ).',
  ['resilient']),
 ([(2026, 'de75', 'view_b_stronger', 'intro2')], 'expert feedback', 'collocation_head', 'Cụm danh từ chỉ phản hồi của chuyên gia.', ['expert feedback']),
 ([(2026, 'de84', 'view_a_stronger', 'intro1'),
   (2026, 'de84', 'view_b_stronger', 'intro1'),
   (2026, 'de84', 'integrated', 'intro1')],
  'influence',
  'collocation_head',
  'Danh từ trong cụm has a greater … on their behaviour (ảnh hưởng lên).',
  ['influence']),
 ([(2026, 'de104', 'integrated', 'b1_six_p_result'),
   (2026, 'de104', 'view_a_stronger', 'b2_six_p_result'),
   (2026, 'de104', 'view_b_stronger', 'b1_six_p_result')],
  'assessment',
  'collocation_head',
  'Danh từ trong cụm a level of … (mức độ đánh giá).',
  ['assessment']),
 ([(2026, 'de110', 'default', 'conclusion')],
  'timely',
  'collocation_head',
  'Tính từ đứng trước access to information: tiếp cận kịp thời.',
  ['timely']),
 ([(2026, 'de110', 'negative', 'b2s1')],
  'misinformation',
  'collocation_head',
  'Danh từ trong cụm the spread of … (sự lan truyền thông tin sai lệch).',
  ['misinformation']),
 ([(2026, 'de114', 'default', 'b1_six_p_detail')],
  'standard',
  'collocation_head',
  'Danh từ trong cụm the same … applies to everyone (tiêu chuẩn áp dụng cho).',
  ['standard']),
 ([(2026, 'de116', 'largely_disagree', 'b2_six_p_branch'),
   (2026, 'de116', 'largely_agree', 'b1_six_p_branch')],
  'dependant',
  'collocation_head',
  'Danh từ trong cụm support a … for many years (người phụ thuộc).',
  ['dependant']),
 ([(2026, 'de118', 'view_b_stronger', 'intro2')],
  'efficiently',
  'collocation_head',
  'Trạng từ trong cụm building upwards uses land … (sử dụng đất hiệu quả).',
  ['efficiently']),
 ([(2026, 'de119', 'negative', 'b1_six_p_branch'), (2026, 'de119', 'positive', 'b2_six_p_branch')],
  'narrow',
  'collocation_head',
  'Tính từ đứng trước field: lĩnh vực hẹp/chuyên sâu.',
  ['narrow']),
 ([(2026, 'de119', 'negative', 'b2_six_p_branch'), (2026, 'de119', 'positive', 'b1_six_p_branch')],
  'nearby',
  'collocation_head',
  'Tính từ đứng trước flat: căn hộ gần đó.',
  ['nearby']),
 ([(2026, 'de120', 'largely_disagree', 'b1_six_p_branch'),
   (2026, 'de120', 'largely_agree', 'b2_six_p_branch')],
  'earnings',
  'collocation_head',
  'Danh từ trong cụm access to … (thu nhập).',
  ['earnings']),
 ([(2026, 'de120', 'largely_disagree', 'b2_six_p_detail'),
   (2026, 'de120', 'largely_agree', 'b1_six_p_detail')],
  'vacancies',
  'collocation_head',
  'Danh từ trong cụm fill … (lấp đầy vị trí trống).',
  ['vacancies']),
 ([(2026, 'de122', 'negative', 'conclusion')],
  'demonstrable',
  'collocation_head',
  'Tính từ đứng trước benefits: lợi ích có thể chứng minh được.',
  ['demonstrable']),
 ([(2026, 'de125', 'integrated', 'b2s2'), (2026, 'de125', 'view_b_stronger', 'b2s2')],
  'independence',
  'collocation_head',
  'Danh từ trong cụm preserve … at home (giữ sự độc lập).',
  ['independence']),
 ([(2026, 'de125', 'view_b_stronger', 'intro2')],
  'ageing',
  'collocation_head',
  'Danh từ trong cụm although … can bring real difficulties (sự già hoá).',
  ['ageing']),
 ([(2026, 'de127', 'completely_agree', 'b2_six_p_branch')],
  'admit',
  'collocation_head',
  'Động từ trong cụm can … capable applicants to a course (nhận ai vào khoá học).',
  ['admit']),
 ([(2026, 'de131', 'largely_agree', 'conclusion')],
  'prevention',
  'collocation_head',
  'Danh từ trong cụm the case for … (lý lẽ ủng hộ phòng ngừa).',
  ['prevention']),
 ([(2026, 'de131', 'largely_disagree', 'conclusion')],
  'ongoing',
  'collocation_head',
  'Tính từ đứng trước follow-up: việc theo dõi tiếp tục, thường xuyên.',
  ['ongoing']),
 ([(2026, 'de132', 'view_b_stronger', 'conclusion')],
  'redistribution',
  'collocation_head',
  'Danh từ chủ ngữ trong cụm …, public services and protecting land and water can reduce poverty '
  '(phân phối lại).',
  ['redistribution']),
 ([(2026, 'de140', 'view_a_stronger', 'conclusion')], 'public judgement', 'collocation_head', 'Cụm danh từ chỉ khả năng phán đoán của công chúng.', ['public judgement']),
 ([(2026, 'de146', 'integrated', 'b2_six_p_result'),
   (2026, 'de146', 'view_a_stronger', 'b1_six_p_result'),
   (2026, 'de146', 'view_b_stronger', 'b2_six_p_result')],
  'exposed',
  'collocation_head',
  'Phân từ trong cụm leaves residents … to a risk (khiến ai đối mặt với rủi ro).',
  ['exposed']),
 ([(2026, 'de148', 'completely_agree', 'b2_six_p_result')],
  'promotion',
  'collocation_head',
  'Danh từ chủ ngữ của can therefore increase the number sold: chương trình khuyến mãi.',
  ['promotion']),
 ([(2026, 'de152', 'default', 'b1_six_p_result')],
  'linked',
  'collocation_head',
  'Phân từ trong cụm are … to previous offending (có liên quan đến).',
  ['linked'])]

# ------------------------------------------------------ Assembly
# Hand-chunked specs: (records, movable, [(role,text),...])
# where movable is [(chunk_index_1based, initial, final)].
# Chunk ids/precedence are mechanical (c1..cn, chain over
# the non-movable chunks); every chunk text/role is
# hand-written and the join must stay byte-exact.
ASSEMBLY_SPECS = [([(2025, 'de5', 'default', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a household that replaces a functioning washing machine or fridge on credit'),
   ('verb_phrase', 'may reduce the money available'),
   ('prepositional_phrase', 'for rent, food, or savings.')]),
 ([(2025, 'de10', 'largely_agree', 'b2s5', 0),
   (2025, 'de10', 'largely_disagree', 'b1s5', 0),
   (2025, 'de10', 'completely_agree', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a graduate who combines computing with business or design'),
   ('verb_phrase',
    'can move between technical, product, and management roles more easily than someone trained '
    'for only one narrow task.')]),
 ([(2025, 'de10', 'completely_agree', 'b2g7_n23_de10_completely_agree_body2_bridge_s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'someone trained in computing and basic statistics'),
   ('verb_phrase', 'may find it easier'),
   ('adverbial', 'to learn the methods required for a new data-analysis role.')]),
 ([(2025, 'de18', 'largely_agree', 'b2s1', 0)],
  [],
  [('linker', 'More importantly,'),
   ('subject_np', 'structured online courses with assessed work and teacher feedback'),
   ('verb_phrase', 'can allow many children to study just as effectively at home,'),
   ('condition_clause', 'provided families ensure guidance and social interaction.')]),
 ([(2025, 'de18', 'completely_disagree', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a pupil left alone with recorded lessons'),
   ('verb_phrase', 'may skip every difficult exercise'),
   ('verb_phrase', 'and still appear to have completed the course.')]),
 ([(2025, 'de20', 'largely_agree', 'b2s5', 0),
   (2025, 'de20', 'largely_disagree', 'b1s5', 0),
   (2025, 'de20', 'completely_agree', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np',
    'a leader who carefully compares costs and customer needs before launching a product'),
   ('verb_phrase', 'can avoid an unsuitable investment.')]),
 ([(2025, 'de20', 'largely_disagree', 'b2s4', 0), (2025, 'de20', 'completely_disagree', 'b1s4', 0)],
  [(3,
    'Although this does not by itself guarantee long-term success,',
    'although this does not by itself guarantee long-term success')],
  [('subject_np', 'Leaders who prioritise empathy and ethics'),
   ('verb_phrase', 'can support loyalty and engagement among staff,'),
   ('concession_clause', 'although this does not by itself guarantee long-term success.')]),
 ([(2025, 'de27', 'default', 'b2s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np',
    'giving a verified improvement in local services the same prominence as a violent incident'),
   ('verb_phrase', 'would tell'),
   ('complement', 'residents both what is wrong and what is already being fixed.')]),
 ([(2025, 'de29', 'default', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a teenager whose peer group rewards shoplifting or fighting'),
   ('verb_phrase',
    'may repeat these behaviours to gain acceptance even if they initially viewed them as '
    'wrong.')]),
 ([(2025, 'de33', 'largely_agree', 'b2s1', 0)],
  [],
  [('linker', 'More importantly,'),
   ('subject_np', 'some traditional ideas held by older generations'),
   ('verb_phrase', 'can be outdated and even counterproductive in modern contexts.')]),
 ([(2025, 'de35', 'completely_disagree', 'b2s2', 0)],
  [],
  [('subject_np', 'Independent checks of water use, waste handling and site damage'),
   ('verb_phrase', 'can help'),
   ('complement', 'identify operators meeting verifiable environmental standards.')]),
 ([(2025, 'de43', 'view_a_stronger', 'b1s5', 0),
   (2025, 'de43', 'view_b_stronger', 'b2s5', 0),
   (2025, 'de43', 'integrated', 'b2s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a district of flats built around a railway station'),
   ('verb_phrase',
    'can house many residents within walking distance of trains, shops and a park.')]),
 ([(2025, 'de43', 'view_a_stronger', 'b2s5', 0),
   (2025, 'de43', 'view_b_stronger', 'b1s5', 0),
   (2025, 'de43', 'integrated', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'some suburbs built around detached houses with gardens'),
   ('verb_phrase', 'prioritise space and privacy for residents.')]),
 ([(2025, 'de46', 'integrated', 'b2_synthesis_c', 0)],
  [],
  [('main_clause', 'What matters is'),
   ('complement', 'whether crime-prevention tools and legal safeguards'),
   ('verb_phrase', 'can keep pace'),
   ('prepositional_phrase',
    'with the new forms of online offending that the same technologies make possible.')]),
 ([(2025, 'de47', 'view_a_stronger', 'b1s5', 0),
   (2025, 'de47', 'view_b_stronger', 'b2s5', 0),
   (2025, 'de47', 'integrated', 'b2s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a host city that borrows heavily for stadiums and infrastructure'),
   ('verb_phrase', 'may be left servicing those debts long after the event has ended.')]),
 ([(2025, 'de47', 'view_a_stronger', 'b2s4', 0),
   (2025, 'de47', 'view_b_stronger', 'b1s4', 0),
   (2025, 'de47', 'integrated', 'b1s4', 0)],
  [],
  [('subject_np', 'Improved transport and tourism infrastructure'),
   ('verb_phrase', 'can continue'),
   ('complement', 'serving residents and businesses after the event has ended.')]),
 ([(2025, 'de48', 'view_a_stronger', 'b2s5', 0),
   (2025, 'de48', 'view_b_stronger', 'b1s5', 0),
   (2025, 'de48', 'integrated', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a busy parent who prepares simple meals at the weekend and cycles to work'),
   ('verb_phrase', 'may stay active and eat well'),
   ('adverbial', 'without relying on any government programme.')]),
 ([(2025, 'de56', 'completely_agree', 'b2s2', 0)],
  [],
  [('subject_np', 'Research on disease, energy, food security and climate change'),
   ('verb_phrase', 'can generate'),
   ('complement',
    'benefits for entire populations that individual firms or donors may not capture '
    'financially.')]),
 ([(2025, 'de58', 'completely_agree', 'b2s2', 0)],
  [(1, 'Without examples of effective action,', ', without examples of effective action')],
  [('adverbial', 'Without examples of effective action,'),
   ('subject_np', 'audiences'),
   ('verb_phrase', 'may recognise'),
   ('complement', 'a problem yet have little idea how institutions or neighbours could respond.')]),
 ([(2025, 'de62', 'default', 'b2s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'training a new generation of language teachers'),
   ('verb_phrase', 'would require'),
   ('complement', 'funding before most employers or travellers could use the language.')]),
 ([(2025, 'de65', 'largely_disagree', 'conclusion', 0)],
  [],
  [('subject_np', 'I'),
   ('verb_phrase', 'largely disagree'),
   ('complement',
    'that work is the most important element in life and that life is meaningless without a '
    'satisfying career:'),
   ('main_clause', 'health, relationships and personal values are equally or more essential,'),
   ('main_clause', 'and they can give life meaning even'),
   ('subordinate_clause', 'when work is not satisfying.')]),
 ([(2025, 'de67', 'view_a_stronger', 'b2s5', 0),
   (2025, 'de67', 'view_b_stronger', 'b1s5', 0),
   (2025, 'de67', 'integrated', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'protecting wild bees and the meadows where they feed'),
   ('verb_phrase', 'can help nearby fruit trees set'),
   ('complement', 'fruit,'),
   ('adverbial', 'supporting both wildlife and local farmers.')]),
 ([(2025, 'de69', 'largely_agree', 'b2s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np',
    'parents whose teenager is repeatedly caught shoplifting and who, despite repeated warnings, '
    'take no reasonable steps to supervise or guide the child'),
   ('verb_phrase', 'could face a penalty, whereas parents who can show such steps would not.')]),
 ([(2025, 'de69', 'completely_disagree', 'b2s2', 0)],
  [],
  [('subject_np', 'Parents who fear fines or criminal liability'),
   ('verb_phrase', 'may be less willing'),
   ('complement',
    'to report drug use, violence or other warning signs to schools and support services.')]),
 ([(2025, 'de72', 'default', 'b1s5', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np',
    "a teenager who follows a pop star's posts about designer clothes and luxury holidays"),
   ('verb_phrase', 'may come to believe that wealth arrives quickly and without effort,'),
   ('adverbial', 'rather than through years of work.')]),
 ([(2025, 'de72', 'default', 'b2s1', 0)],
  [(1, 'However,', ', however')],
  [('linker', 'However,'),
   ('subject_np', 'the trend'),
   ('verb_phrase', 'is'),
   ('complement',
    'largely positive in practice because admiration usually attaches first to what a performer or '
    'athlete can demonstrably do,'),
   ('main_clause', 'and that is the part most young fans try to copy.')]),
 ([(2025, 'de73', 'largely_disagree', 'b2s1', 0), (2026, 'de99', 'largely_disagree', 'b2s1', 0)],
  [(1, 'However,', ', however')],
  [('linker', 'However,'),
   ('subject_np', 'I'),
   ('verb_phrase', 'believe'),
   ('complement', 'consumer and fashion trends reflect more than simple imitation,'),
   ('subordinate_clause', 'as they involve social identity and personal expression.')]),
 ([(2025, 'de78', 'completely_disagree', 'intro2', 0)],
  [],
  [('main_clause', 'I completely disagree'),
   ('that_clause', 'that digital devices generally make people lose face-to-face skills:'),
   ('main_clause', 'they can help arrange real meetings,'),
   ('concession_clause', 'while demanding situations still require direct conversation.')]),
 ([(2025, 'de83', 'largely_agree', 'b1s5', 0),
   (2025, 'de83', 'largely_disagree', 'b2s5', 0),
   (2025, 'de83', 'completely_disagree', 'b1s5', 0)],
  [],
  [('subject_np', 'A child who repeatedly sees the same fast-food brand in videos and games'),
   ('verb_phrase', 'may ask for that brand'),
   ('adverbial', 'when shopping with their parents.')]),
 ([(2025, 'de83', 'largely_agree', 'b2s1', 0)],
  [],
  [('linker', 'More importantly,'),
   ('subject_np', 'consumers with clear budgets and purchasing criteria'),
   ('verb_phrase', 'can enjoy or dislike advertisements'),
   ('adverbial', 'while still choosing according to actual needs.')]),
 ([(2025, 'de88', 'largely_agree', 'conclusion', 0)],
  [],
  [('subject_np', 'I'),
   ('verb_phrase', 'largely agree'),
   ('complement',
    'that traditional face-to-face classroom teaching between students and teachers will disappear '
    'by 2050 as routine instruction moves online,'),
   ('concession_clause',
    'even though some supervised and practical activities may still take place in person outside '
    'that classroom format.')]),
 ([(2025, 'de91', 'completely_disagree', 'b2s2', 0)],
  [],
  [('subject_np', 'Drivers who still need to cross or reach the city'),
   ('verb_phrase', 'may divert onto boundary roads,'),
   ('verb_phrase', 'park outside the restricted zone or make longer journeys around it.')]),
 ([(2025, 'de93', 'largely_disagree', 'intro2', 0)],
  [(1,
    'While I acknowledge that pressing social problems deserve substantial public funding,',
    ', while I acknowledge that pressing social problems deserve substantial public funding'),
   (5,
    'Because the technology drives scientific innovation with far-reaching benefits,',
    'because the technology drives scientific innovation with far-reaching benefits')],
  [('concession_clause',
    'While I acknowledge that pressing social problems deserve substantial public funding,'),
   ('subject_np', 'I'),
   ('verb_phrase', 'largely disagree'),
   ('complement',
    'both that spending on developing space-exploration technology is unjustified and that the '
    'same money would generally be more beneficial elsewhere,'),
   ('subordinate_clause',
    'because the technology drives scientific innovation with far-reaching benefits.')]),
 ([(2025, 'de93', 'completely_disagree', 'intro2', 0)],
  [],
  [('subject_np', 'I'),
   ('verb_phrase', 'completely disagree'),
   ('complement',
    'both that spending on developing space-exploration technology is unjustified and that there '
    'are more beneficial ways to spend the same money:'),
   ('main_clause',
    'this research drives scientific innovation, creates applications on Earth and encourages '
    'future specialists.')]),
 ([(2025, 'de95', 'completely_agree', 'b2s4', 0)],
  [],
  [('subject_np', 'A person who neglects diet and exercise'),
   ('verb_phrase', 'can therefore still reach old age in good health'),
   ('prepositional_phrase', 'through inherited robustness and effective treatment.')]),
 ([(2025, 'de95', 'completely_disagree', 'b1turn13_de95_completely_disagree_body1_primary_1', 0)],
  [(4,
    'Because treatment cannot by itself supply daily nutrition or physical activity,',
    'because treatment cannot by itself supply daily nutrition or physical activity')],
  [('subject_np', 'Medical treatment'),
   ('verb_phrase', 'likewise works best'),
   ('complement', 'alongside, not instead of, a healthy diet and regular exercise,'),
   ('subordinate_clause',
    'because treatment cannot by itself supply daily nutrition or physical activity.')]),
 ([(2025, 'de96', 'default', 'b2s2', 0)],
  [],
  [('subject_np', 'Employees whose work involves predictable enquiries or document handling'),
   ('verb_phrase', 'may struggle'),
   ('complement', 'to find comparable local jobs.')]),
 ([(2025, 'de101', 'default', 'b1s4', 0)],
  [],
  [('subject_np', 'Family expectations'),
   ('verb_phrase', 'can have'),
   ('complement',
    'a similar effect, as people raised to value achievement or to support relatives may feel '
    'obliged to keep working even'),
   ('subordinate_clause', 'when they are tired.')]),
 ([(2025, 'de103', 'default', 'intro2', 0)],
  [],
  [('prepositional_phrase', 'For young people in some countries,'),
   ('subject_np', 'a year spent working or travelling between high school and university'),
   ('verb_phrase', 'can provide personal growth and practical experience,'),
   ('main_clause',
    'but it can also be costly and make returning to academic study more difficult.')]),
 ([(2025, 'de106', 'default', 'b1s4', 0)],
  [],
  [('subject_np', 'Many couples'),
   ('verb_phrase', 'therefore postpone'),
   ('complement',
    'having children until their income is stable and their housing is more secure.')]),
 ([(2025, 'de113', 'largely_disagree', 'b1s3', 0)],
  [],
  [('subject_np', 'Health promotion,'),
   ('adverbial', 'by contrast,'),
   ('verb_phrase', 'works slowly'),
   ('main_clause', 'and its results are uncertain for any individual.')]),
 ([(2026, 'de3', 'default', 'conclusion', 0)],
  [],
  [('subject_np', 'Time pressure'),
   ('verb_phrase', 'encourages'),
   ('complement', 'reliance on convenient, nutritionally poor meals;'),
   ('main_clause',
    'protected meal breaks and practical food-planning support can help people adopt healthier '
    'routines.')]),
 ([(2026, 'de6', 'completely_disagree', 'b2s2', 0)],
  [(1, 'Even if construction is funded,', ', even if construction is funded')],
  [('condition_clause', 'Even if construction is funded,'),
   ('subject_np', 'vacancies'),
   ('verb_phrase', 'must match'),
   ('complement', 'households’ locations and needs before people can take them up.')]),
 ([(2026, 'de7', 'largely_disagree', 'b1_six_p_detail', 0),
   (2026, 'de7', 'largely_agree', 'b2_six_p_detail', 0)],
  [],
  [('subject_np', 'School and retirement'),
   ('verb_phrase', 'change'),
   ('complement',
    'where people spend their time, whom they meet and when they are free to visit a shop.')]),
 ([(2026, 'de9', 'largely_agree', 'b1s1', 0)],
  [(1, 'Admittedly,', ', admittedly')],
  [('linker', 'Admittedly,'),
   ('subject_np', 'modern societies'),
   ('verb_phrase', 'also create'),
   ('complement',
    'new pressures that reduce the time and freedom people have to enjoy daily life.')]),
 ([(2026, 'de10', 'largely_disagree', 'b2_six_p_branch', 0),
   (2026, 'de10', 'largely_agree', 'b1_six_p_branch', 0)],
  [],
  [('subject_np', 'A child discussing a story at home'),
   ('verb_phrase', 'can be asked'),
   ('complement', 'why a character acted in a certain way or what might happen next.')]),
 ([(2026, 'de12', 'completely_agree', 'b2partialfix_de12_completely_agree_body2_primary_ill1', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np',
    "a cooling system built to keep one spacecraft's instruments at a stable temperature in orbit"),
   ('verb_phrase',
    'might work perfectly there yet prove far too expensive for any hospital or laboratory on '
    'Earth to install.')]),
 ([(2026, 'de17', 'largely_agree', 'b1_six_p_result', 0)],
  [(1, 'Once those responsibilities are clear,', ', once those responsibilities are clear')],
  [('subordinate_clause', 'Once those responsibilities are clear,'),
   ('subject_np', 'the parties'),
   ('verb_phrase', 'can identify'),
   ('complement', 'what remains undone and who has the means to act.')]),
 ([(2026, 'de19', 'view_a_stronger', 'conclusion', 0)],
  [],
  [('concession_clause', 'Although local traditions may face pressure,'),
   ('main_clause', 'I regard greater international contact as mainly positive:'),
   ('main_clause',
    'it can deepen mutual understanding or help distinctive local products find sustainable '
    'markets abroad.')]),
 ([(2026, 'de22', 'positive', 'intro2', 0)],
  [(1,
    'Although smaller households can weaken daily family support,',
    ', although smaller households can weaken daily family support')],
  [('concession_clause', 'Although smaller households can weaken daily family support,'),
   ('subject_np', 'I'),
   ('verb_phrase', 'consider'),
   ('complement',
    'the trend mainly positive because greater privacy and freedom to organise work and '
    'relationships can improve personal autonomy.')]),
 ([(2026, 'de23', 'integrated', 'intro1', 0),
   (2026, 'de23', 'view_a_stronger', 'intro1', 0),
   (2026, 'de23', 'view_b_stronger', 'intro1', 0)],
  [],
  [('subject_np', 'People'),
   ('verb_phrase', 'have'),
   ('complement',
    'different views about whether libraries remain important places for information and books or '
    'have become a waste of money and resources now that advanced computers are available.')]),
 ([(2026, 'de23', 'integrated', 'b1s2', 0),
   (2026, 'de23', 'view_a_stronger', 'b2s2', 0),
   (2026, 'de23', 'view_b_stronger', 'b1s2', 0)],
  [],
  [('adverbial', 'Depending on what users lack,'),
   ('subject_np', 'library staff or public facilities'),
   ('verb_phrase', 'can help them assess sources, complete digital tasks'),
   ('verb_phrase', 'or concentrate on lengthy study.')]),
 ([(2026, 'de24', 'view_a_stronger', 'b1_six_p_branch', 0),
   (2026, 'de24', 'view_b_stronger', 'b2_six_p_branch', 0),
   (2026, 'de24', 'integrated', 'b2_six_p_branch', 0)],
  [],
  [('subject_np', 'A venue built for a major sporting event'),
   ('verb_phrase', 'can continue'),
   ('complement', 'to cost money after its spectators and athletes leave.')]),
 ([(2026, 'de24', 'view_a_stronger', 'b1partialfix_de24_view_a_stronger_body1_primary_ill1', 0),
   (2026, 'de24', 'view_b_stronger', 'b2partialfix_de24_view_b_stronger_body2_primary_ill1', 0),
   (2026, 'de24', 'integrated', 'b2partialfix_de24_integrated_body2_primary_ill1', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'a stadium built for a major tournament'),
   ('verb_phrase', 'may host'),
   ('subordinate_clause',
    'only a handful of local matches each year while its owner still pays for security guards and '
    'repairs to the roof.')]),
 ([(2026, 'de24', 'view_a_stronger', 'b2s2', 0),
   (2026, 'de24', 'view_b_stronger', 'b1s2', 0),
   (2026, 'de24', 'integrated', 'b1s2', 0)],
  [],
  [('subject_np', 'A host'),
   ('verb_phrase', 'may gain'),
   ('complement',
    'from facilities residents continue to use or from visitors attracted after the event,'),
   ('main_clause', 'but either outcome requires evidence'),
   ('adverbial', 'rather than an assumption.')]),
 ([(2026, 'de25', 'largely_disagree', 'b2_six_p_result', 0),
   (2026, 'de25', 'largely_agree', 'b1_six_p_result', 0)],
  [],
  [('subject_np', 'The additional travel and planning'),
   ('verb_phrase', 'can make a change difficult to maintain even'),
   ('subordinate_clause', 'when the household is willing to try it.')]),
 ([(2026, 'de27', 'largely_agree', 'b1_six_p_branch', 0),
   (2026, 'de27', 'largely_disagree', 'b2_six_p_branch', 0),
   (2026, 'de27', 'completely_disagree', 'b1_six_p_branch', 0)],
  [],
  [('subject_np', 'A facility run by a company'),
   ('verb_phrase', 'may be open to residents only'),
   ('prepositional_phrase', "at times that fit the sponsor's own operations.")]),
 ([(2026, 'de38', 'largely_agree', 'b2_six_p_branch', 0),
   (2026, 'de38', 'largely_disagree', 'b1_six_p_branch', 0)],
  [],
  [('subject_np', 'A device kept beside the bed'),
   ('verb_phrase', 'makes'),
   ('complement', 'it easy to begin another game after someone intended to stop.')]),
 ([(2026, 'de48', 'default', 'conclusion', 0)],
  [],
  [('subject_np', 'Uncertainty about what to do and difficulty reaching sessions'),
   ('verb_phrase', 'can both keep older patients'),
   ('prepositional_phrase', 'from following exercise advice.')]),
 ([(2026, 'de50', 'integrated', 'intro1', 0),
   (2026, 'de50', 'view_a_stronger', 'intro1', 0),
   (2026, 'de50', 'view_b_stronger', 'intro1', 0)],
  [],
  [('subject_np', 'There'),
   ('verb_phrase', 'is'),
   ('complement', 'disagreement over whether dangerous or extreme sports should be banned'),
   ('verb_phrase', 'or left to individual choice.')]),
 ([(2026, 'de50', 'integrated', 'b2_six_p_detail', 0),
   (2026, 'de50', 'view_a_stronger', 'b1_six_p_detail', 0),
   (2026, 'de50', 'view_b_stronger', 'b2_six_p_detail', 0)],
  [(1, 'For example,', ', for example')],
  [('linker', 'For example,'),
   ('subject_np', 'an organiser'),
   ('verb_phrase', 'can explain'),
   ('complement',
    'why a session might be cancelled and what a first-time participant will be expected to do.')]),
 ([(2026, 'de53', 'largely_disagree', 'b2_six_p_branch', 0),
   (2026, 'de53', 'largely_agree', 'b1_six_p_branch', 0)],
  [],
  [('subject_np', 'A project'),
   ('verb_phrase', 'can produce'),
   ('complement', 'a useful method'),
   ('condition_clause', 'even if the researchers do not yet know what it will be used for.')]),
 ([(2026, 'de56', 'completely_agree', 'b2s1', 0)],
  [],
  [('subject_np', 'A majority science budget'),
   ('verb_phrase', 'also reflects'),
   ('complement',
    'the high total cost of making practical teaching available, not the idea that humanities or '
    'languages have little worth.')]),
 ([(2026, 'de59', 'integrated', 'b2_six_p_result', 0),
   (2026, 'de59', 'view_a_stronger', 'b1_six_p_result', 0),
   (2026, 'de59', 'view_b_stronger', 'b2_six_p_result', 0)],
  [],
  [('subject_np', 'A gap between lost income and access to new work'),
   ('verb_phrase', 'can make the transition difficult'),
   ('prepositional_phrase', 'for people with little savings.')]),
 ([(2026, 'de63', 'largely_agree', 'b1s2', 0)],
  [],
  [('subject_np',
    'Safer junctions, traffic-calming measures, driver training and reliable public transport'),
   ('verb_phrase', 'can prevent'),
   ('complement', 'risky situations before an offence occurs.')]),
 ([(2026, 'de65', 'largely_disagree', 'conclusion', 1)],
  [],
  [('subject_np',
    'National plans set according to capacity, with voluntary coordination and support,'),
   ('verb_phrase', 'fit'),
   ('complement', 'differing energy systems better than an immediate universal requirement.')]),
 ([(2026, 'de70', 'largely_agree', 'b2_six_p_result', 0),
   (2026, 'de70', 'largely_disagree', 'b1_six_p_result', 0)],
  [],
  [('subject_np', 'Both sets of needs'),
   ('verb_phrase', 'can then be met'),
   ('complement', 'without one parent having to manage them alone.')]),
 ([(2026, 'de71', 'disadvantages_outweigh', 'b2_six_p_branch', 0),
   (2026, 'de71', 'advantages_outweigh', 'b1_six_p_branch', 0)],
  [],
  [('subject_np', 'A borrower who regularly charges groceries and other routine expenses'),
   ('verb_phrase', 'may already have an unpaid balance'),
   ('subordinate_clause', "when the next month's bills arrive.")]),
 ([(2026, 'de74', 'largely_disagree', 'b1s1', 0)],
  [(1, 'Admittedly,', ', admittedly')],
  [('linker', 'Admittedly,'),
   ('subject_np', 'periodic testing'),
   ('verb_phrase', 'can identify'),
   ('complement', 'drivers whose knowledge, eyesight or practical skills have deteriorated'),
   ('verb_phrase', 'and can refresh awareness of changing road rules.')]),
 ([(2026, 'de80', 'largely_disagree', 'b2_six_p_branch', 0),
   (2026, 'de80', 'largely_agree', 'b1_six_p_branch', 0)],
  [(3,
    'If unpredictable shifts make it impossible to arrange reliable childcare,',
    'if unpredictable shifts make it impossible to arrange reliable childcare')],
  [('subject_np', 'A parent offered a raise'),
   ('verb_phrase', 'may still leave paid employment'),
   ('condition_clause',
    'if unpredictable shifts make it impossible to arrange reliable childcare.')]),
 ([(2026, 'de86', 'view_b_stronger', 'intro2', 0)],
  [(1,
    'Although climate change creates serious risks,',
    ', although climate change creates serious risks')],
  [('concession_clause', 'Although climate change creates serious risks,'),
   ('subject_np', 'I'),
   ('verb_phrase', 'give'),
   ('complement',
    'more weight to the opportunities it creates for business generally: demand for products and '
    'services that help customers avoid disruption or reduce recurring energy costs can exceed the '
    'losses firms face.')]),
 ([(2026, 'de86', 'view_b_stronger', 'conclusion', 0)],
  [],
  [('linker', 'Overall,'),
   ('prepositional_phrase', 'for business generally,'),
   ('subject_np', 'the opportunities created by climate change'),
   ('complement',
    'outweigh the harm: demand for products and services that avoid disruption or cut recurring '
    'energy costs can exceed the losses firms face.')]),
 ([(2026, 'de95', 'largely_agree', 'b1_six_p_result', 0)],
  [],
  [('subject_np', 'That information'),
   ('verb_phrase', 'is'),
   ('complement', 'genuinely useful, but a public directory or review platform could provide it,'),
   ('main_clause', 'and media could be funded by subscriptions or public support,'),
   ('adverbial', 'without persuading anyone to buy.')]),
 ([(2026, 'de97', 'completely_disagree', 'b2_six_p_detail', 0)],
  [],
  [('subject_np', 'A mobile service that confirms receipt and explains the next step'),
   ('verb_phrase', 'can answer that question'),
   ('prepositional_phrase', 'without an in-person visit.')]),
 ([(2026, 'de102', 'largely_disagree', 'conclusion', 0)],
  [],
  [('main_clause', 'I largely reject a blanket ban:'),
   ('main_clause', 'pressure should be controlled through better coaching,'),
   ('concession_clause',
    'while well-managed competitions can help young people develop constructive ways'),
   ('adverbial', 'to respond to setbacks or shared responsibilities.')]),
 ([(2026, 'de108', 'completely_agree', 'b2s2', 0)],
  [],
  [('subject_np', 'People who leave custody with weak qualifications and limited work experience'),
   ('verb_phrase', 'may struggle to obtain lawful employment,'),
   ('relative_clause', 'which is one reason custody alone performs poorly.')]),
 ([(2026, 'de111', 'integrated', 'intro1', 0),
   (2026, 'de111', 'view_a_stronger', 'intro1', 0),
   (2026, 'de111', 'view_b_stronger', 'intro1', 0)],
  [],
  [('subject_np', 'People'),
   ('verb_phrase', 'have'),
   ('complement',
    'different views about whether governments or individuals should take responsibility for '
    'solving pollution from transporting goods and people.')]),
 ([(2026, 'de117', 'completely_agree', 'b2_six_p_detail', 0)],
  [],
  [('subject_np', 'The decision'),
   ('verb_phrase', 'can be'),
   ('complement', 'made using a requirement that staff and applicants can verify in advance.')]),
 ([(2026, 'de121', 'largely_disagree', 'intro2', 1)],
  [],
  [('subject_np', 'Students'),
   ('verb_phrase', 'may find'),
   ('complement', 'some books boring,'),
   ('main_clause',
    'but boredom is a reason to choose and teach texts better, not to abandon sustained '
    'reading.')]),
 ([(2026, 'de121', 'largely_disagree', 'b2s2', 0)],
  [],
  [('subject_np', 'Books'),
   ('verb_phrase', 'allow'),
   ('complement', 'learners to control pace, annotate and revisit detailed material;'),
   ('main_clause',
    'where students find a set text boring, a clear question, a better-chosen extract or a shorter '
    'passage can restore purpose'),
   ('adverbial', 'without giving up reading altogether.')]),
 ([(2026, 'de127', 'largely_disagree', 'b2_six_p_result', 0)],
  [(1, 'As the number of eligible students grows,', ', as the number of eligible students grows')],
  [('subordinate_clause', 'As the number of eligible students grows,'),
   ('subject_np', 'the government'),
   ('verb_phrase', 'must finance'),
   ('complement', 'these payments alongside assistance that changes who can attend.')]),
 ([(2026, 'de128', 'largely_agree', 'b2_six_p_result', 0)],
  [],
  [('subject_np', 'Repeated across many investigations, clearer evidence'),
   ('verb_phrase', 'helps identify and stop repeat offenders;'),
   ('subordinate_clause',
    'because the same records and alerts are installed across whole networks at once,'),
   ('subject_np', 'offences prevented or solved'),
   ('verb_phrase', 'should normally outnumber those merely displaced to another target, which is'),
   ('complement', 'why a fall in the overall rate is likely rather than merely possible.')]),
 ([(2026, 'de132', 'view_a_stronger', 'b2s1', 0)],
  [],
  [('subject_np', 'Economic growth'),
   ('verb_phrase', 'is'),
   ('complement', 'indispensable for ending hunger and poverty,'),
   ('subordinate_clause',
    'because it expands employment, tax revenue and the resources available for basic services;'),
   ('main_clause', 'redistribution alone cannot create jobs and services that do not yet exist.')]),
 ([(2026, 'de133', 'integrated', 'b2_six_p_branch', 0),
   (2026, 'de133', 'view_a_stronger', 'b1_six_p_branch', 0),
   (2026, 'de133', 'view_b_stronger', 'b2_six_p_branch', 0)],
  [],
  [('subject_np', 'A drama made in a bilingual town'),
   ('verb_phrase', 'can show'),
   ('complement', 'characters switching languages as they move between home and work.')]),
 ([(2026, 'de135', 'positive', 'b1_six_p_result', 0),
   (2026, 'de135', 'negative', 'b2_six_p_result', 0)],
  [],
  [('adverbial', 'In an online course built around recorded lectures,'),
   ('subject_np', 'the misunderstanding'),
   ('verb_phrase', 'may remain'),
   ('complement', 'hidden until assessed work is submitted.')]),
 ([(2026, 'de137', 'view_a_stronger', 'intro2', 0)],
  [(1,
    'Although global sameness can weaken local economies and culture,',
    ', although global sameness can weaken local economies and culture')],
  [('concession_clause', 'Although global sameness can weaken local economies and culture,'),
   ('subject_np', 'I'),
   ('verb_phrase', 'believe'),
   ('complement', 'the same shops and products can benefit consumers'),
   ('adverbial', 'by widening access to reliable goods at lower prices.')]),
 ([(2026, 'de150', 'integrated', 'b1_six_p_detail', 0),
   (2026, 'de150', 'view_a_stronger', 'b2_six_p_detail', 0),
   (2026, 'de150', 'view_b_stronger', 'b1_six_p_detail', 0)],
  [],
  [('subject_np', 'Young people who take part'),
   ('verb_phrase', 'learn'),
   ('complement', 'both when help is expected and how to offer it'),
   ('adverbial', 'without making the family ask.')]),
 ([(2025, 'de9', 'largely_disagree', 'intro2', 0)],
  [(1,
    'While I acknowledge that domestic food production strengthens national security,',
    ', while I acknowledge that domestic food production strengthens national security')],
  [('concession_clause',
    'While I acknowledge that domestic food production strengthens national security,'),
   ('subject_np', 'I'),
   ('verb_phrase', 'largely disagree with'),
   ('complement', 'aiming to produce almost all food domestically,'),
   ('subordinate_clause',
    'because a balanced approach combining domestic production with substantial, continuing '
    'imports is far more sensible.')])]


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
    # 1 blocking + 109 minors + 1 scan extra
    assert len(TAB2_EDITS) == 111, len(TAB2_EDITS)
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
    # Pre-sync 2561/679; on a synced-tree rerun the round35
    # sync attestation 2539/701 is the legitimate position.
    assert att in (Counter({'in_sentence': 2561,
                             'expansion': 679}),
                   Counter({'in_sentence': 2539,
                             'expansion': 701})), att

    # Tab1 hand edits
    for year, pid, idx, fields in TAB1_EDITS:
        para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
        for field, value in fields.items():
            para[field] = value
    for year, pid, idx, text in TAB1_ANALYSIS_EDITS:
        prompts[(year, pid)]["tab1_paraphrase"]["analysis"][idx - 1] = text
    report["tab1_edits"] = len(TAB1_EDITS) + len(TAB1_ANALYSIS_EDITS)

    def tab3_rec(year, pid, stance, slot):
        recs = [t for t in prompts[(year, pid)]["stances"][stance]
                ["tab3_sentence_structure"] if t["slot"] == slot]
        assert len(recs) == 1, (year, pid, stance, slot, len(recs))
        return recs[0]

    # Tab3 formula / cloze variant edits
    for year, pid, stance, slot, formula in FORMULA_EDITS:
        tab3_rec(year, pid, stance, slot)["formula"] = formula
    for year, pid, stance, slot, answers, hint in CLOZE_VARIANT_EDITS:
        cloze = tab3_rec(year, pid, stance, slot)["cloze"]
        if not cloze or cloze["span"]["text"] != answers[0]:
            continue  # synced-tree rerun: sync owns this record
        assert all(a.lower() not in hint.lower() for a in answers)
        cloze["answers"] = answers
        cloze["hintVi"] = hint
    report["formula_edits"] = len(FORMULA_EDITS)
    report["cloze_variant_edits"] = len(CLOZE_VARIANT_EDITS)

    # Cloze multi-occurrence retargets (exact records)
    n_retarget = 0
    for records, word, target, hint, answers in CLOZE_RETARGETS:
        assert all(a.lower() not in hint.lower() for a in answers), word
        for year, pid, stance, slot in records:
            rec = tab3_rec(year, pid, stance, slot)
            en = rec["example_en"]
            hits = [mm.start() for mm in re.finditer(
                r"(?<![A-Za-z'’-])" + re.escape(word)
                + r"(?![A-Za-z'’-])", en)]
            if len(hits) != 1:
                # Synced-tree rerun: EN hand rewrite moved the
                # span; round35_sync re-anchors/nulls/expands it.
                continue
            start = hits[0]
            rec["cloze"] = {
                "span": {"start": start, "end": start + len(word),
                         "text": word},
                "target": target, "answers": answers,
                "hintVi": hint}
            if "clozeReasonVi" in rec:
                del rec["clozeReasonVi"]
            n_retarget += 1
    report["cloze_retarget_records"] = n_retarget
    # Corpus: no cloze answer may occur more than once in its
    # example_en (masked render would show >1 blank and the
    # repeat would leak the answer on the cloze line).
    multi = []
    for p in d["prompts"]:
        for stance, s in p["stances"].items():
            for t in s["tab3_sentence_structure"]:
                c = t.get("cloze")
                if not c:
                    continue
                hits = set()
                for a in c["answers"]:
                    for mm in re.finditer(
                            r"(?<![A-Za-z'’-])" + re.escape(a)
                            + r"(?![A-Za-z'’-])",
                            t["example_en"], re.I):
                        hits.add((mm.start(), mm.end()))
                if len(hits) > 1:
                    multi.append((p["year"], p["id"], stance,
                                  t["slot"], c["answers"]))
    assert not multi, multi[:10]
    report["cloze_multi_occurrence_after"] = len(multi)

    # Assembly hand rechunks (exact records/parts).  Integrator:
    # 'More importantly,' is a non-final linker, so its three
    # specs (de18/de33/de83 b2s1) carry no movable group;
    # fronted position only.
    # Assembly hand rechunks (exact records/parts)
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
                # sentence; round35_sync phase C owns the chunking.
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

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
