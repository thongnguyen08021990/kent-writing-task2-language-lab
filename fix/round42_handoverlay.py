#!/usr/bin/env python3
"""Round-42 HAND-EDIT overlay fixer (academic-v2.json only).

Base 01bf6a09143016ece210ac1a465518b2428833bd, branch
fix/language-lab-academic-v2. Owns ONLY academic-v2.json plus
this script. No source/JS/check edits, no commit/push.
Owner rule: scans only nominate candidates; every change is
hand-read per record/class frame (duplicate sentences across
stances share one hand spec, every record key listed/asserted).
Idempotent set-to-value edits.

Scope (readers .r36a/.r36b/.r36c/.r36d, verified in data):
(1) Tab1 subject/quantifier/scope substitution. Named:
    2025 de68#1 VI hau het -> da so (majority/most);
    2025 de97#1 remain in education -> stay at school EN/VI;
    2026 de154#2 every household -> everyone;
    2026 de22#2 urban residents -> people in large cities.
    Corpus scan (narrowing subject noun absent from question /
    VI quantifier upgrade / EN quantifier upgrade): 42
    candidates hand-read; confirmed extra: 2025 de27#1/#2 and
    2026 de89#1/#2 most rendered hau het -> da so (all hau het
    in Tab1 VI = these 5 incl. de68). Rest equivalents
    (pupils=students in school context, consumers buying food,
    each=every, anyone=everybody, whole/full=toan bo,
    households buying household goods de5-2025).
(2) Cloze accepted variants, hand-verified per class frame:
    argue/contend/maintain + claim (353; 344 X argue that +
    9 parenthetical some/critics argue, claim fits both);
    say added only 2026 de16 intro1 x2 (Some people say that,
    register fits; not bulk-added to Supporters/Critics sets).
    argued/contended/maintained + claimed/suggested (8,
    it is argued that/parenthetical; incl. de100 x2).
    acknowledge/recognise/accept + admit (62, all
    While I ___ that; incl. de2-2025 x2).
    For example/For instance + To illustrate (534, all
    sentence-initial). Admittedly/To be fair + Granted (203,
    all initial). More importantly/Above all + Most
    importantly (56, all initial). On balance/All things
    considered + Overall (100) and Overall/On the whole +
    On balance (66), all initial verdict linkers.
    believe (single) + think (33, believe that/NP, never
    believe in). largely agree that + believe (118; degree
    preserved; completely/plain agree NOT given believe).
    rather than (single): 81 hand-read, instead of added to
    52 where complement is NP/adj/PP/V-ing; 29 rejected
    (bare-VP complement: instead of read/replace/falls etc.
    ungrammatical, whether-clause, because-clause).
    Common verb synonyms hand-read: reduce + lower/decrease
    (28 transitive), provide + offer (9), improve + enhance
    (15); use + utilise read and rejected (register-only,
    collocation teaching point).
    Named single-verb spans hand per record: donated+given
    (de83-2026 x2), accept+take (de26-2026 x2, de111-2025,
    de18-2026 x2, de49-2026; rejected de48 accept the value),
    combining+blending/integrating (de3-2025 x3, de59, de74),
    revise+modify (de104-2025, de110-2026 x2),
    replaced+substituted (de35-2026 x3 passive by-phrase;
    rejected de101 vehicles to be replaced),
    8 hand-read exclusions where the variant word already
    occurs elsewhere in the sentence (masked-render leak).
    compete+vie (de134-2026 x2 incl. vie for attention,
    de104-2026, de144-2026 x3).
(3) Severed/non-constituent rechunks, join byte-exact.
    Named: de64-2026 break|from sitting x2; de83-2026
    donated|by family + practised|in district x2; de65-2025
    whether-adjunct+subject x2; de104-2025 response|to brief;
    de5-2026 complement+yet-clause x2; de111-2026
    removes|a car journey|even though x3; de151-2026
    adjunct+subject; de77-2025 conclusion list severed;
    de54-2025 complement+attribution x3; de65-2026 PP
    adverbial+purpose x2.
    Corpus scans hand-read: (A) chunk ending in
    head/participle + PP fragment: 103 records/68 unique;
    confirmed severed beyond named rechunked below
    (de91-2025 x3+1, de40-2026 x2, de57, de62 x3+1, de21,
    de80 x2, de108-2025, de111-2025, de115-2025, de113-2026
    x2, de120 x2, de18, de144, de15 x3, de151 conclusion);
    rest are true VP+PP constituents (judged by, linked to,
    focus on...). (B) subject_np with comma adjunct: 47
    records/26 unique; 21 records confirmed adjunct+subject
    fused and split; whether-clause subjects (10 unique)
    are true nominal clauses, left. (C) complement with
    , yet/but + independent clause: 31 records/27 unique;
    28 records split (incl. named de5 x2, de44 colon+yet);
    rejected de64-2025 (but also NP coordination) and
    de86-2026 (but for PP).
(4) Tab2 C substantive minors: de113-2025 largely disagree
    condition modelled unnatural disagree that -> with the
    claim/view that; de24-2025 topic cosmetic surgery
    condition said aesthetic may include reconstructive ->
    excluded, aligned with record; de61-2025 topic
    unemployment condition claimed period of joblessness
    impossible -> corrected (also same false claim in Tab1
    pitfalls); de106-2026 repatriate IPA stress unified to
    topic near IPA /ˌriːˈpætrieɪt/; de145-2026 quality of
    life condition claimed how well people live cannot be
    nominal -> nominal clause can be subject, not object of
    maintain; de9-2026 sanitation gloss dropped nuoc sach
    (clean water is the separate coordinated noun).
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------- Tab1
TAB1_EDITS = [
 (2025, 'de68', 1, {
  'vi': 'Nghiên cứu gần đây cho thấy đa số người bị đưa vào '
        'tù lại phạm tội sau khi ra tù. Vì sao điều này xảy '
        'ra và có thể làm gì?'}),
 (2025, 'de97', 1, {
  'en': 'Everybody should stay at school until eighteen, '
        'according to one view.',
  'vi': 'Có đề xuất rằng mọi người nên ở lại trường đến '
        'tuổi mười tám.',
  'note': 'Everybody giữ everyone, không thu hẹp thành '
          'young people; stay at school giữ nguyên trường '
          'học, không mở rộng thành remain in education '
          '(gồm đào tạo ngoài trường).'}),
 (2026, 'de154', 2, {
  'en': 'Whether society gains more than it loses if '
        'everyone has a car, a TV and a fridge is open to '
        'question.',
  'vi': 'Liệu xã hội được nhiều hơn mất nếu mọi người đều '
        'có ô tô, tivi và tủ lạnh hay không vẫn là vấn đề '
        'cần bàn.',
  'note': 'Gains more than it loses giữ phép cân '
          'disadvantages/advantages; everyone giữ nguyên '
          'chủ thể từng người, không đổi thành every '
          'household.'}),
 (2026, 'de22', 2, {
  'en': 'People in large cities in many countries '
        'increasingly live on their own or in small family '
        'units instead of with extended family.',
  'vi': 'Người dân ở các thành phố lớn tại nhiều nước '
        'ngày càng sống một mình hoặc trong hộ gia đình nhỏ '
        'thay vì với đại gia đình.',
  'note': 'People in large cities giữ nguyên phạm vi đề; '
          'không mở rộng thành urban residents (mọi đô thị). '
          'Increasingly diễn đạt xu hướng mà không khẳng '
          'định has become the norm.'}),
 # scan: most rendered hau het (almost all) -> da so
 (2025, 'de27', 1, {
  'vi': 'Tin tức là trung tâm đời sống của đa số mọi '
        'người, nhưng sự kiện tiêu cực chiếm phần lớn tin '
        'bài, vì vậy cần xem xét lý do tin tức quan trọng, '
        'lý do tập trung vào tiêu cực, và liệu có nên đưa '
        'tin tích cực nhiều hơn thay vào đó hay không.'}),
 (2025, 'de27', 2, {
  'vi': 'Dù tin tức quan trọng với đa số mọi người, tin '
        'bài thường tập trung vào sự kiện tiêu cực, đặt ra '
        'câu hỏi vì sao tin tức quan trọng đến vậy, vì sao '
        'tiêu cực chiếm ưu thế, và liệu có nên đưa tin tích '
        'cực nhiều hơn thay vào đó hay không.'}),
 (2026, 'de89', 1, {
  'vi': 'Tính cạnh tranh được coi trọng ở đa số xã hội, '
        'nhưng cần xem xét nó ảnh hưởng cá nhân ra sao và '
        'là phẩm chất tốt hay xấu.'}),
 (2026, 'de89', 2, {
  'vi': 'Ở đa số xã hội, tính cạnh tranh được coi là phẩm '
        'chất tích cực, nhưng cần đánh giá nó ảnh hưởng cá '
        'nhân thế nào và xu hướng này tích cực hay tiêu '
        'cực.'}),
]

# ---------------------------------------------------------- Tab2
TAB2_EDITS = [
 (2025, 'de113', 'largely disagree',
  {'near_synonym_conditions':
   'Mainly disagree cùng mức độ phần lớn; largely là trạng '
   'từ mức độ (phần lớn), không có nghĩa \'một cách lớn\'. '
   'Mẫu đúng: I largely disagree with the claim/view '
   'that... (disagree đi với with + danh từ/quan điểm); '
   'giữ phán quyết một phần, chưa bác bỏ toàn bộ.'}),
 (2026, 'de106', 'repatriate',
  {'ipa_br': '/ˌriːˈpætrieɪt/'}),
 (2026, 'de145', 'quality of life',
  {'near_synonym_conditions':
   'How well people live là mệnh đề danh từ: đứng được làm '
   'chủ ngữ (How well people live matters) nhưng không '
   'đứng sau động từ như maintain; quality of life là cụm '
   'danh từ (maintain quality of life).'}),
 (2026, 'de9', 'sanitation',
  {'vi': 'vệ sinh môi trường (hệ thống xử lý chất thải và '
         'nước thải)'}),
]
# topic_pair_correction condition edits (year, id, term, value)
TOPIC_EDITS = [
 (2025, 'de24', 'cosmetic surgery',
  'Ngữ cảnh trang trọng/y tế; aesthetic surgery là thuật '
  'ngữ lâm sàng gần nghĩa với cosmetic surgery, đều nhằm '
  'cải thiện ngoại hình. Phẫu thuật tái tạo '
  '(reconstructive surgery) là nhánh khác, khôi phục chức '
  'năng/hình dạng sau bệnh hoặc chấn thương, không thuộc '
  'cosmetic/aesthetic surgery.'),
 (2025, 'de61', 'unemployment',
  'Joblessness chỉ trạng thái/tỷ lệ không có việc; a '
  'period of joblessness cũng dùng được cho một khoảng '
  'thời gian, nhưng unemployment là thuật ngữ chuẩn/thống '
  'kê và tự nhiên hơn trong a period of unemployment.'),
]
# same false joblessness claim in de61 Tab1 pitfalls
PITFALL_EDITS = [
 (2025, 'de61',
  'Joblessness không thay được a period of unemployment '
  '(khoảng thời gian).',
  'A period of joblessness dùng được, nhưng a period of '
  'unemployment là cách nói chuẩn/tự nhiên hơn.'),
]

# ------------------------------------------- Cloze explicit keys
# rather than single, hand-read 81, instead of approved 52
RATHER_KEYS_PLACEHOLDER = [[2025, 'de2', 'completely_agree', 'b2s2'], [2025, 'de11', 'agree', 'intro2'], [2025, 'de11', 'agree', 'b2s1'], [2025, 'de13', 'completely_disagree', 'conclusion'], [2025, 'de24', 'default', 'b2s5'], [2025, 'de30', 'default', 'b1s3'], [2025, 'de30', 'default', 'b2s2'], [2025, 'de30', 'default', 'b2s3'], [2025, 'de32', 'completely_agree', 'b2s3'], [2025, 'de33', 'completely_agree', 'b2s1'], [2025, 'de33', 'completely_disagree', 'b2g7_n16_de33_completely_disagree_body2_family_ritual_s5'], [2025, 'de35', 'completely_agree', 'b2s2'], [2025, 'de36', 'default', 'b2s3'], [2025, 'de37', 'disagree', 'b2s4'], [2025, 'de39', 'completely_disagree', 'b2s1'], [2025, 'de41', 'view_a_stronger', 'b1s3'], [2025, 'de41', 'view_b_stronger', 'b2s3'], [2025, 'de57', 'agree', 'b1s1'], [2025, 'de66', 'integrated', 'b2s2'], [2025, 'de68', 'default', 'b1s3'], [2025, 'de83', 'largely_agree', 'b2s3'], [2025, 'de83', 'largely_agree', 'b2s4'], [2025, 'de83', 'largely_disagree', 'b1s3'], [2025, 'de83', 'largely_disagree', 'b1partialfix_de83_largely_disagree_body1_primary_cons1'], [2025, 'de83', 'largely_disagree', 'b1s4'], [2025, 'de108', 'largely_disagree', 'b2p2_de108_largely_disagree_body2_primary_cons1'], [2026, 'de3', 'default', 'b2s2'], [2026, 'de5', 'largely_agree', 'b2s1'], [2026, 'de12', 'completely_agree', 'b1s1'], [2026, 'de28', 'largely_agree', 'b2s1'], [2026, 'de29', 'integrated', 'b1_six_p_result'], [2026, 'de29', 'view_a_stronger', 'b2_six_p_result'], [2026, 'de29', 'view_b_stronger', 'b1_six_p_result'], [2026, 'de31', 'integrated', 'b1s2'], [2026, 'de31', 'view_a_stronger', 'b2s2'], [2026, 'de49', 'largely_disagree', 'b2s2'], [2026, 'de49', 'largely_agree', 'b1s2'], [2026, 'de53', 'largely_agree', 'b2s2'], [2026, 'de60', 'largely_disagree', 'b2s1'], [2026, 'de69', 'largely_agree', 'b1s2'], [2026, 'de69', 'largely_disagree', 'b2s2'], [2026, 'de96', 'view_a_stronger', 'b2s1'], [2026, 'de98', 'largely_disagree', 'b1s2'], [2026, 'de98', 'largely_disagree', 'b2_six_p_result'], [2026, 'de105', 'default', 'b2s1'], [2026, 'de109', 'advantages_outweigh', 'intro1'], [2026, 'de109', 'disadvantages_outweigh', 'intro1'], [2026, 'de120', 'largely_disagree', 'intro1'], [2026, 'de120', 'largely_agree', 'intro1'], [2026, 'de124', 'default', 'b1s1'], [2026, 'de128', 'largely_agree', 'b2_six_p_result'], [2026, 'de129', 'advantages_outweigh', 'b2_six_p_branch']]
# single-verb named/hand per record: (key, added variants)
SINGLE_VERB_EDITS = [
 ((2026, 'de83', 'largely_disagree', 'b1_six_p_branch'),
  ['given']),
 ((2026, 'de83', 'largely_agree', 'b2_six_p_branch'),
  ['given']),
 ((2026, 'de26', 'largely_disagree', 'b1_six_p_branch'),
  ['take']),
 ((2026, 'de26', 'largely_agree', 'b2_six_p_branch'),
  ['take']),
 ((2025, 'de111', 'default', 'b1s3'), ['take']),
 ((2026, 'de18', 'disadvantages_outweigh',
   'b2_six_p_branch'), ['take']),
 ((2026, 'de18', 'advantages_outweigh',
   'b1_six_p_branch'), ['take']),
 ((2026, 'de49', 'largely_disagree', 'b2s1'), ['take']),
 ((2025, 'de3', 'largely_agree', 'b2s3'),
  ['blending', 'integrating']),
 ((2025, 'de3', 'largely_disagree', 'b1s3'),
  ['blending', 'integrating']),
 ((2025, 'de3', 'completely_agree', 'b1s3'),
  ['blending', 'integrating']),
 ((2025, 'de59', 'largely_agree', 'b2s3'),
  ['blending', 'integrating']),
 ((2025, 'de74', 'default', 'b2s3'),
  ['blending', 'integrating']),
 ((2025, 'de104', 'completely_agree',
   'b2g7_n13_de104_completely_agree_body2_'
   'interview_worksamples_1_s4'), ['modify']),
 ((2026, 'de110', 'default', 'b2_six_p_result'),
  ['modify']),
 ((2026, 'de110', 'negative', 'b1_six_p_result'),
  ['modify']),
 ((2026, 'de35', 'integrated', 'b2s2'), ['substituted']),
 ((2026, 'de35', 'view_a_stronger', 'b1s2'),
  ['substituted']),
 ((2026, 'de35', 'view_b_stronger', 'b2s2'),
  ['substituted']),
 ((2026, 'de134', 'default', 'conclusion'), ['vie']),
 ((2026, 'de134', 'default', 'b2_six_p_result'), ['vie']),
 ((2026, 'de104', 'view_a_stronger', 'b2s1'), ['vie']),
 ((2026, 'de144', 'integrated', 'b1_six_p_branch'),
  ['vie']),
 ((2026, 'de144', 'view_a_stronger', 'b2_six_p_branch'),
  ['vie']),
 ((2026, 'de144', 'view_b_stronger', 'b1_six_p_branch'),
  ['vie']),
]

# Hand-read exclusions (integrator, round 42): variant word
# already occurs elsewhere in the sentence, so accepting it
# would leak/multi-occur in the masked render (claim as noun
# de11/de64, overall as adverb de49/de89/de71x2/de93, offer
# as second verb de23).  Keyed (year, id, stance, slot,
# variant); add_variants skips these.
CLOZE_VARIANT_EXCLUSIONS = {
 (2025, 'de11', 'disagree', 'b1s4', 'claim'),
 (2025, 'de49', 'view_a_stronger', 'conclusion', 'Overall'),
 (2025, 'de64', 'view_b_stronger', 'intro2', 'claim'),
 (2025, 'de89', 'view_b_stronger', 'conclusion', 'Overall'),
 (2026, 'de23', 'view_b_stronger', 'intro2', 'offer'),
 (2026, 'de71', 'disadvantages_outweigh', 'conclusion',
  'Overall'),
 (2026, 'de71', 'advantages_outweigh', 'conclusion',
  'Overall'),
 (2026, 'de93', 'advantages_outweigh', 'conclusion',
  'Overall'),
}

# ------------------------------------------------------ Assembly
ASSEMBLY_SPECS = [
 # named de64 break|from sitting x2
 [[[2026, 'de64', 'largely_agree', 'b2_six_p_result', 0],
   [2026, 'de64', 'largely_disagree', 'b1_six_p_result', 0]],
  [['subject_np', 'The child'],
   ['verb_phrase', 'can return'],
   ['prepositional_phrase', 'to the remaining work'],
   ['adverbial', 'with a break from sitting'],
   ['adverbial', 'and a more manageable task ahead.']]],
 # named de83 donated|by + practised|in x2
 [[[2026, 'de83', 'largely_disagree', 'b1_six_p_branch', 0],
   [2026, 'de83', 'largely_agree', 'b2_six_p_branch', 0]],
  [['subject_np', 'An ordinary tool donated by a local family'],
   ['verb_phrase', 'may be'],
   ['complement',
    'the only surviving example of a craft once practised '
    'in its district.']]],
 # named de65-2025 whether-adjunct+subject x2
 [[[2025, 'de65', 'largely_agree', 'b2s4', 0],
   [2025, 'de65', 'largely_disagree', 'b1s4', 0]],
  [['adverbial',
    'Whether through professional achievements or creative '
    'contributions to others,'],
   ['subject_np', 'meaningful work'],
   ['verb_phrase', 'can reinforce'],
   ['complement', "a person's sense of usefulness and purpose."]]],
 # named de104-2025 response|to brief
 [[[2025, 'de104', 'completely_agree',
    'b2g7_n13_de104_completely_agree_body2_'
    'interview_worksamples_1_s4', 0]],
  [['subject_np', 'A graphic designer'],
   ['verb_phrase', 'could be asked'],
   ['adverbial', 'to revise a simple layout'],
   ['adverbial', 'in response to a client brief'],
   ['adverbial', 'within a fixed period.']]],
 # named de5-2026 complement+yet-clause x2
 [[[2026, 'de5', 'largely_agree', 'b1s2', 0],
   [2026, 'de5', 'largely_disagree', 'b2s2', 0]],
  [['subject_np',
    'Urban air pollution, plastic waste, preventable '
    'disease and unsafe water'],
   ['verb_phrase', 'are'],
   ['complement', 'urgent problems worldwide,'],
   ['main_clause',
    'yet many of their causes can be tackled through '
    'national budgets, institutions and regulation.']]],
 # named de111 removes|car journey|even though x3
 [[[2026, 'de111', 'integrated', 'b2_six_p_detail', 0],
   [2026, 'de111', 'view_a_stronger', 'b1_six_p_detail', 0],
   [2026, 'de111', 'view_b_stronger', 'b2_six_p_detail', 0]],
  [['subject_np', 'Making that switch regularly'],
   ['verb_phrase', 'removes'],
   ['complement', 'a car journey'],
   ['concession_clause',
    'even though the transport network itself has not '
    'changed.']]],
 # named de151 adjunct+subject
 [[[2026, 'de151', 'integrated', 'b2s1', 0]],
  [['adverbial',
    'For a first minor offence where supervision is enough,'],
   ['subject_np', 'alternative punishments'],
   ['verb_phrase', 'can address'],
   ['complement', 'the root causes of offending.']]],
 # named de77 conclusion list severed
 [[[2025, 'de77', 'largely_disagree', 'conclusion', 0]],
  [['linker', 'Overall,'],
   ['subject_np', 'I'],
   ['verb_phrase',
    'largely disagree that only government action can '
    'solve housing shortages:'],
   ['main_clause',
    'government must lead on land, infrastructure and '
    'affordability rules,'],
   ['main_clause',
    'but private developers and community providers are '
    'also necessary to deliver the homes.']]],
 # named de54 complement+attribution x3
 [[[2025, 'de54', 'view_a_stronger', 'intro1', 0],
   [2025, 'de54', 'view_b_stronger', 'intro1', 0],
   [2025, 'de54', 'integrated', 'intro1', 0]],
  [['subject_np',
    'Closer business and cultural contact between countries'],
   ['verb_phrase', 'brings'],
   ['complement', 'many benefits,'],
   ['main_clause', 'some people believe,'],
   ['concession_clause', 'while others argue'],
   ['that_clause',
    'that it can lead to a loss of national identity.']]],
 # named de65-2026 PP adverbial+purpose x2
 [[[2026, 'de65', 'largely_agree', 'intro1', 0],
   [2026, 'de65', 'largely_disagree', 'intro1', 0]],
  [['subject_np', 'The international community'],
   ['verb_phrase', 'must act'],
   ['adverbial', 'at once'],
   ['adverbial',
    'to make sure every nation cuts its consumption of '
    'fossil fuels such as gas and oil.']]],
 # --- scan A confirmed severed
 [[[2025, 'de91', 'largely_agree', 'b2s3', 0],
   [2025, 'de91', 'largely_disagree', 'b1s3', 0],
   [2025, 'de91', 'completely_agree', 'b1s3', 0]],
  [['subject_np',
    'Streets previously used for parking or through-traffic'],
   ['verb_phrase', 'can be redesigned'],
   ['adverbial',
    'with pedestrian zones, cycle routes, trees, seating, '
    'and other public space.']]],
 [[[2025, 'de91', 'completely_disagree',
    'b2g7_de91_body2_consequence', 0]],
  [['subject_np', 'Quieter streets inside the zone'],
   ['verb_phrase', 'may then coincide'],
   ['prepositional_phrase',
    'with longer queues and greater exposure to exhaust '
    'fumes for people living just outside it.']]],
 [[[2026, 'de40', 'integrated', 'b1s1', 0],
   [2026, 'de40', 'view_b_stronger', 'b1s1', 0]],
  [['subject_np', 'Supporters of government support for retirees'],
   ['verb_phrase', 'argue'],
   ['that_clause',
    'that government support for retirees is necessary '
    'because not everyone can accumulate adequate savings '
    'during working life.']]],
 [[[2026, 'de57', 'default', 'b2_six_p_branch', 0]],
  [['subject_np', 'Young fans'],
   ['verb_phrase', 'may take'],
   ['complement', "their cues from the response to a star's conduct"],
   ['adverbial', 'as much as from the conduct itself.']]],
 [[[2026, 'de62', 'integrated', 'b2_six_p_branch', 0],
   [2026, 'de62', 'view_a_stronger', 'b1_six_p_branch', 0],
   [2026, 'de62', 'view_b_stronger', 'b2_six_p_branch', 0]],
  [['subject_np', 'Some of the return from university'],
   ['verb_phrase', 'goes'],
   ['complement',
    'directly to graduates in the form of access to '
    'occupations that require a degree.']]],
 [[[2026, 'de62', 'view_a_stronger', 'conclusion', 0]],
  [['subject_np', 'I'],
   ['verb_phrase', 'favour'],
   ['complement',
    'funding university education publicly as part of a '
    'commitment to free education at every level.']]],
 [[[2026, 'de21', 'positive', 'intro2', 1]],
  [['linker', 'However,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'consider'],
   ['complement', 'this mainly positive'],
   ['subordinate_clause',
    'because global food trade gives consumers access to a '
    'wider and more reliable range of products throughout '
    'the year.']]],
 [[[2026, 'de80', 'largely_disagree', 'b2s1', 0]],
  [['subject_np', 'Money'],
   ['verb_phrase', 'is'],
   ['complement', 'not always the most important factor'],
   ['subordinate_clause',
    'because motivation also depends on meaningful work, '
    'control over one’s job, relationships, career '
    'progress and working conditions.']]],
 [[[2026, 'de80', 'largely_agree', 'b1s1', 0]],
  [['linker', 'Admittedly,'],
   ['subject_np', 'money'],
   ['verb_phrase', 'is'],
   ['complement', 'not always the most important factor'],
   ['subordinate_clause',
    'because motivation also depends on meaningful work, '
    'control over one’s job, relationships, career '
    'progress and working conditions.']]],
 [[[2025, 'de108', 'completely_disagree', 'b1s4', 0]],
  [['subject_np', 'Calling relations more important now'],
   ['verb_phrase', 'therefore mistakes'],
   ['complement', 'a change in the problems'],
   ['prepositional_phrase',
    'for a change in what was at stake.']]],
 [[[2025, 'de111', 'default', 'b1s5', 0]],
  [['subject_np',
    'A parent who commutes for two hours and answers '
    'messages at night,'],
   ['adverbial', 'for example,'],
   ['verb_phrase', 'has'],
   ['complement', 'little time left for children or sleep.']]],
 [[[2025, 'de115', 'default', 'intro1', 0]],
  [['subject_np', 'Global demand for food'],
   ['verb_phrase', 'is'],
   ['complement', 'rising.']]],
 [[[2026, 'de113', 'largely_disagree', 'b2_six_p_result', 0],
   [2026, 'de113', 'largely_agree', 'b1_six_p_result', 0]],
  [['subject_np', 'Rents and demand for local services'],
   ['verb_phrase', 'can rise'],
   ['subordinate_clause',
    'even as pressure eases in the city the factory left.']]],
 [[[2026, 'de120', 'largely_disagree', 'b1_six_p_branch', 0],
   [2026, 'de120', 'largely_agree', 'b2_six_p_branch', 0]],
  [['subject_np',
    'A graduate whose qualification opens a specialised career'],
   ['verb_phrase', 'may have'],
   ['complement',
    'access to earnings that would have been difficult to '
    'obtain before university.']]],
 [[[2026, 'de18', 'advantages_outweigh', 'conclusion', 1]],
  [['subject_np', 'Harmful pressure'],
   ['verb_phrase', 'can have'],
   ['complement', 'serious consequences,'],
   ['main_clause',
    'but constructive expectations among friends build '
    'habits and confidence more often than pressure to '
    'conform causes lasting harm.']]],
 [[[2026, 'de144', 'view_b_stronger', 'intro2', 0]],
  [['concession_clause',
    'Although exceptional contribution can justify high pay,'],
   ['subject_np', 'I'],
   ['verb_phrase', 'favour'],
   ['complement',
    'an enforceable government cap on extreme salaries'],
   ['subordinate_clause',
    'because weak oversight too often lets senior employees '
    'secure rewards unrelated to long-term performance.']]],
 [[[2026, 'de15', 'largely_agree', 'b2s2', 0],
   [2026, 'de15', 'largely_disagree', 'b1s2', 0],
   [2026, 'de15', 'completely_agree', 'b1s2', 0]],
  [['subject_np', 'A long-haul flight'],
   ['verb_phrase', 'can involve'],
   ['complement',
    'substantial emissions, so avoiding an unnecessary trip '
    'can reduce the emissions associated with that journey.']]],
 [[[2026, 'de151', 'integrated', 'conclusion', 0]],
  [['subject_np', 'Prison and alternatives'],
   ['verb_phrase', 'each govern'],
   ['complement', 'a substantial set of cases:'],
   ['main_clause',
    'custody answers serious crime and repeated minor '
    'offending,'],
   ['subordinate_clause',
    'while a first minor offence is met in the community '
    'under supervision.']]],
]
SPECS_BC_PLACEHOLDER = [([[2025, 'de21', 'default', 'b2s1', 0]], [['adverbial', 'On the positive side,'], ['subject_np', 'longer opening hours'], ['verb_phrase', 'mainly benefit'], ['complement', 'consumers through greater convenience,'], ['main_clause', 'and they can also help some retailers retain customers.']]), ([[2025, 'de34', 'completely_disagree', 'b2g7_n16_de34_completely_disagree_body2_deterrence_certainty_s3', 0]], [['adverbial', 'For some planned offences,'], ['subject_np', 'the expectation of being detected and receiving a lawful sentence'], ['verb_phrase', 'may affect'], ['complement', 'whether a potential offender proceeds.']]), ([[2025, 'de48', 'view_a_stronger', 'b2s2', 0]], [['adverbial', 'Within the limits of their resources and circumstances,'], ['subject_np', 'individuals'], ['verb_phrase', 'still make'], ['complement', 'daily food and activity choices that public policy cannot implement for them.']]), ([[2025, 'de48', 'view_b_stronger', 'b1s2', 0]], [['adverbial', 'Within the limits of their resources and circumstances,'], ['subject_np', 'individuals'], ['verb_phrase', 'still make'], ['complement', 'daily food and activity choices that public policy cannot implement for them.']]), ([[2025, 'de48', 'integrated', 'b1s2', 0]], [['adverbial', 'Within the limits of their resources and circumstances,'], ['subject_np', 'individuals'], ['verb_phrase', 'still make'], ['complement', 'daily food and activity choices that public policy cannot implement for them.']]), ([[2025, 'de48', 'view_b_stronger', 'conclusion', 0]], [['linker', 'On balance,'], ['subject_np', 'governments'], ['verb_phrase', 'should ensure'], ['that_clause', 'that citizens have access to healthy food and lifestyles,'], ['subordinate_clause', 'because individuals cannot take responsibility for daily choices'], ['subordinate_clause', 'when healthy food is unaffordable or their environment is unsafe.']]), ([[2025, 'de52', 'largely_disagree', 'b1s4', 0]], [['adverbial', 'Over time,'], ['subject_np', 'poorer sleep and constant comparison with others online'], ['verb_phrase', 'can leave'], ['complement', 'users more anxious and less able to concentrate.']]), ([[2025, 'de65', 'largely_agree', 'b2s3', 0]], [['adverbial', 'By achieving career goals and gaining professional recognition,'], ['subject_np', 'individuals'], ['verb_phrase', 'often experience'], ['complement', 'greater life satisfaction and personal growth.']]), ([[2025, 'de65', 'largely_disagree', 'b1s3', 0]], [['adverbial', 'By achieving career goals and gaining professional recognition,'], ['subject_np', 'individuals'], ['verb_phrase', 'often experience'], ['complement', 'greater life satisfaction and personal growth.']]), ([[2025, 'de79', 'default', 'b1s2', 0]], [['adverbial', 'In sprawling cities,'], ['subject_np', 'long distances between homes and jobs'], ['verb_phrase', 'often make'], ['complement', 'driving a more practical choice.']]), ([[2025, 'de108', 'largely_agree', 'b1s5', 0]], [['adverbial', 'During a pandemic, for instance,'], ['subject_np', 'countries that trust each other'], ['verb_phrase', 'can align'], ['complement', 'travel rules and vaccine supply more quickly.']]), ([[2026, 'de31', 'view_b_stronger', 'conclusion', 0]], [['linker', 'On balance,'], ['subject_np', 'the second view'], ['verb_phrase', 'is stronger:'], ['main_clause', "women are unsuitable for an equal role in a country's police or military forces,"], ['subordinate_clause', 'because that role demands unpredictable, sustained physical performance from every member,'], ['concession_clause', 'even though many individual duties depend on judgement and technical skill.']]), ([[2026, 'de37', 'view_b_stronger', 'b2s2', 0]], [['adverbial', 'Within the limits of their resources and circumstances,'], ['subject_np', 'individuals'], ['verb_phrase', 'still make'], ['complement', 'daily food choices that public policy cannot implement for them.']]), ([[2026, 'de37', 'view_a_stronger', 'b1s2', 0]], [['adverbial', 'Within the limits of their resources and circumstances,'], ['subject_np', 'individuals'], ['verb_phrase', 'still make'], ['complement', 'daily food choices that public policy cannot implement for them.']]), ([[2026, 'de37', 'integrated', 'b2s2', 0]], [['adverbial', 'Within the limits of their resources and circumstances,'], ['subject_np', 'individuals'], ['verb_phrase', 'still make'], ['complement', 'daily food choices that public policy cannot implement for them.']]), ([[2026, 'de52', 'default', 'intro1', 0]], [['adverbial', 'In some countries,'], ['subject_np', 'parenthood'], ['verb_phrase', 'now comes'], ['complement', 'later in life than it did in the past.']]), ([[2026, 'de78', 'disagree', 'b1_six_p_branch', 0]], [['adverbial', 'In a class that moves quickly through new vocabulary,'], ['subject_np', 'a pupil who needs more repetitions'], ['verb_phrase', 'may still be trying to recall'], ['complement', 'the first set of words'], ['subordinate_clause', 'when the next test arrives.']]), ([[2026, 'de125', 'integrated', 'b2_six_p_result', 0]], [['adverbial', 'In places where such support is now easier to obtain,'], ['subject_np', 'older people'], ['verb_phrase', 'can remain'], ['prepositional_phrase', 'at home longer'], ['subordinate_clause', 'than they could when families had to manage the same difficulties without it.']]), ([[2026, 'de125', 'view_b_stronger', 'b2_six_p_result', 0]], [['adverbial', 'In places where such support is now easier to obtain,'], ['subject_np', 'older people'], ['verb_phrase', 'can remain'], ['prepositional_phrase', 'at home longer'], ['subordinate_clause', 'than they could when families had to manage the same difficulties without it.']]), ([[2026, 'de141', 'advantages_outweigh', 'b2_six_p_branch', 0]], [['adverbial', 'On a street usually divided by moving traffic,'], ['subject_np', 'a temporary restriction'], ['verb_phrase', 'can make'], ['complement', 'it easier for people to cross between shops and public spaces.']]), ([[2026, 'de141', 'disadvantages_outweigh', 'b1_six_p_branch', 0]], [['adverbial', 'On a street usually divided by moving traffic,'], ['subject_np', 'a temporary restriction'], ['verb_phrase', 'can make'], ['complement', 'it easier for people to cross between shops and public spaces.']]), ([[2025, 'de38', 'largely_agree', 'b1s4', 0]], [['subject_np', 'These supporting measures'], ['verb_phrase', 'are'], ['complement', 'therefore valuable,'], ['main_clause', 'but they work alongside a higher age limit rather than replacing it.']]), ([[2025, 'de39', 'largely_agree', 'b1s5', 0]], [['linker', 'For example,'], ['subject_np', 'a protected lane'], ['verb_phrase', 'can separate'], ['complement', 'cyclists from fast traffic,'], ['main_clause', 'but a rider still needs to know when to yield at the junction where the lane ends.']]), ([[2025, 'de53', 'largely_disagree', 'conclusion', 0]], [['subject_np', 'I'], ['verb_phrase', 'therefore oppose'], ['complement', 'stopping economic growth in general,'], ['main_clause', 'but growth alone is not the only way to end poverty:'], ['main_clause', 'sustainable growth reduces poverty best when combined with fair distribution and access to services.']]), ([[2025, 'de83', 'largely_agree', 'b1s2', 0]], [['subject_np', 'Repeated exposure to brand names and logos'], ['verb_phrase', 'may therefore bring'], ['complement', 'one option to mind first,'], ['main_clause', 'but recognition alone does not settle'], ['complement', 'whether it is bought.']]), ([[2025, 'de83', 'largely_agree', 'b1s5', 0]], [['linker', 'For example,'], ['subject_np', 'a child who repeatedly sees the same fast-food brand in videos'], ['verb_phrase', 'may recognise'], ['complement', 'it in a food court,'], ['main_clause', 'yet the family still chooses where to eat by price, queues and what the parents judge suitable.']]), ([[2025, 'de104', 'largely_agree', 'intro1', 0]], [['subject_np', 'Many large firms'], ['verb_phrase', 'rely on'], ['complement', 'interviews as a basic way of selecting staff,'], ['main_clause', 'yet some doubt that interviews can reliably identify whom to hire.']]), ([[2025, 'de104', 'largely_disagree', 'intro1', 0]], [['subject_np', 'Many large firms'], ['verb_phrase', 'rely on'], ['complement', 'interviews as a basic way of selecting staff,'], ['main_clause', 'yet some doubt that interviews can reliably identify whom to hire.']]), ([[2025, 'de104', 'completely_agree', 'intro1', 0]], [['subject_np', 'Many large firms'], ['verb_phrase', 'rely on'], ['complement', 'interviews as a basic way of selecting staff,'], ['main_clause', 'yet some doubt that interviews can reliably identify whom to hire.']]), ([[2025, 'de104', 'completely_disagree', 'intro1', 0]], [['subject_np', 'Many large firms'], ['verb_phrase', 'rely on'], ['complement', 'interviews as a basic way of selecting staff,'], ['main_clause', 'yet some doubt that interviews can reliably identify whom to hire.']]), ([[2026, 'de4', 'largely_agree', 'conclusion', 1]], [['subject_np', 'Qualifications'], ['verb_phrase', 'establish'], ['complement', 'the technical foundation,'], ['main_clause', 'but in jobs that depend on cooperation or contact with clients, communication determines how well that knowledge is put to use.']]), ([[2026, 'de7', 'largely_agree', 'b2s2', 0]], [['subject_np', 'Income'], ['verb_phrase', 'may decide'], ['complement', 'whether a particular item is affordable,'], ['main_clause', 'but transitions such as entering school,'], ['adverbial', 'raising children or retiring can change when people shop and where they first look.']]), ([[2026, 'de11', 'completely_disagree', 'b1s2', 0]], [['subject_np', 'Online courses, videos and platforms'], ['verb_phrase', 'can present'], ['complement', 'material,'], ['main_clause', 'but presenting material is not the same as teaching a particular child.']]), ([[2026, 'de13', 'negative', 'conclusion', 1]], [['subject_np', 'Online services'], ['verb_phrase', 'can be'], ['complement', 'easier to use,'], ['main_clause', 'but the gain in convenience is outweighed'], ['subordinate_clause', 'when individuals cannot control where their information goes or how long it remains in use.']]), ([[2026, 'de17', 'largely_agree', 'conclusion', 1]], [['subject_np', 'Friendly relations'], ['verb_phrase', 'alone do not guarantee'], ['complement', 'effective action,'], ['main_clause', 'but trust and timely contact make a joint response far easier to organise.']]), ([[2026, 'de30', 'largely_agree', 'conclusion', 1]], [['main_clause', 'The family continues'], ['adverbial', 'to shape'], ['complement', 'how children respond to new settings,'], ['main_clause', 'but peers and teachers exert the stronger cumulative effect on choices, abilities and identity.']]), ([[2026, 'de61', 'largely_disagree', 'conclusion', 1]], [['subject_np', 'Regular guidance'], ['verb_phrase', 'has'], ['complement', 'value,'], ['main_clause', 'but support'], ['that_clause', 'that families can reach'], ['subordinate_clause', 'when a specific difficulty arises is more likely to address their needs than attendance on a fixed timetable.']]), ([[2026, 'de62', 'view_a_stronger', 'conclusion', 1]], [['subject_np', 'Graduates'], ['verb_phrase', 'can gain'], ['complement', 'privately,'], ['main_clause', 'but charging tuition risks deterring capable applicants and losing the wider benefits of their education.']]), ([[2026, 'de69', 'largely_disagree', 'conclusion', 1]], [['subject_np', 'A higher salary'], ['verb_phrase', 'can help'], ['complement', 'recruit people for demanding roles,'], ['main_clause', "but a gap of that size weakens other workers' confidence that pay reflects responsibility"], ['adverbial', 'rather than rank;'], ['main_clause', 'bonuses and total executive pay do not settle the salary question either way.']]), ([[2026, 'de85', 'largely_disagree', 'b2_six_p_branch', 0]], [['subject_np', 'A coastal town'], ['verb_phrase', 'can strengthen'], ['complement', 'a sea wall to withstand a higher water level,'], ['main_clause', 'but maintaining that protection becomes harder'], ['condition_clause', 'if the level keeps rising.']]), ([[2026, 'de95', 'largely_agree', 'b1_six_p_result', 0]], [['subject_np', 'That information'], ['verb_phrase', 'is'], ['complement', 'genuinely useful,'], ['main_clause', 'but a public directory or review platform could provide it,'], ['main_clause', 'and media could be funded by subscriptions or public support,'], ['adverbial', 'without persuading anyone to buy.']]), ([[2026, 'de102', 'largely_agree', 'b1_six_p_result', 0]], [['subject_np', 'Those lessons'], ['verb_phrase', 'are'], ['complement', 'real,'], ['main_clause', 'but cooperative training and non-competitive games can teach the same responses without ranking young people against each other.']]), ([[2026, 'de107', 'negative', 'conclusion', 1]], [['subject_np', 'Remote access'], ['verb_phrase', 'can make'], ['complement', 'essential activities possible,'], ['main_clause', 'but replacing ordinary meetings and difficult conversations with screen-based contact can weaken relationships in ways that convenience does not readily offset.']]), ([[2026, 'de131', 'completely_disagree', 'b2_six_p_detail', 0]], [['subject_np', 'The patient'], ['verb_phrase', 'benefits from'], ['complement', 'the healthy habit,'], ['main_clause', 'but the health service still has to provide care once the condition appears.']]), ([[2026, 'de135', 'negative', 'conclusion', 1]], [['subject_np', 'Flexibility'], ['verb_phrase', 'can expand'], ['complement', 'access,'], ['main_clause', 'but replacing face-to-face teaching with online courses can remove the discussion, feedback and supervised practice through which students show how they reason or perform.']]), ([[2026, 'de137', 'view_b_stronger', 'conclusion', 1]], [['subject_np', 'Familiar products'], ['verb_phrase', 'can make'], ['complement', 'shopping easier,'], ['main_clause', 'but losing local businesses and the skills they sustain is a more lasting cost'], ['subordinate_clause', 'when a standard range cannot replace'], ['complement', 'what they provide.']]), ([[2026, 'de143', 'largely_disagree', 'conclusion', 1]], [['subject_np', 'Existing green spaces'], ['verb_phrase', 'perform'], ['complement', 'valuable local functions,'], ['main_clause', 'but on suitable open sites housing normally outweighs additional planting, most clearly'], ['subordinate_clause', 'where shortages are severe.']]), ([[2025, 'de44', 'view_b_stronger', 'b2s3', 0]], [['subject_np', 'Participation'], ['verb_phrase', 'is'], ['complement', 'also optional and uneven:'], ['main_clause', 'many people never play or watch sport,'], ['main_clause', 'yet their health, friendships and standing in the community do not depend on it.']])]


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

    changed = 0
    for year, pid, term, value in TOPIC_EDITS:
        topic = prompts[(year, pid)]["topic_pair_correction"]
        assert topic["term"] == term, (year, pid, topic["term"])
        if topic["near_synonym_conditions"] != value:
            changed += 1
        topic["near_synonym_conditions"] = value
    report["topic_edits"] = len(TOPIC_EDITS)
    report["topic_fields_changed"] = changed

    changed = 0
    for year, pid, old, new in PITFALL_EDITS:
        pitfalls = prompts[(year, pid)]["tab1_paraphrase"][
            "pitfalls"]
        if old in pitfalls:
            pitfalls[pitfalls.index(old)] = new
            changed += 1
        else:
            assert new in pitfalls, (year, pid)
    report["pitfall_fields_changed"] = changed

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

    # ---------------- cloze variants (frame-asserted classes)
    cloze_counts = Counter()
    cloze_changed = Counter()

    def add_variants(key, rec, added, cls):
        added = [a for a in added
                 if (*key, a) not in CLOZE_VARIANT_EXCLUSIONS]
        cloze_counts[cls] += 1
        answers = [a for a in rec["cloze"]["answers"]
                   if (*key, a)
                   not in CLOZE_VARIANT_EXCLUSIONS]
        for a in added:
            if a not in answers:
                answers.append(a)
        if answers != rec["cloze"]["answers"]:
            cloze_changed[cls] += 1
        rec["cloze"]["answers"] = answers

    for p in d["prompts"]:
        for stance, s in p["stances"].items():
            for t in s["tab3_sentence_structure"]:
                c = t.get("cloze")
                if not c:
                    continue
                key = (p["year"], p["id"], stance, t["slot"])
                en = t["example_en"]
                span = c["span"]
                assert en[span["start"]:span["end"]] == \
                    span["text"], key
                after = en[span["end"]:].strip()
                before = en[:span["start"]].strip()
                ans = c["answers"]
                # idempotence: match on span+base answers subset
                if span["text"] == "argue" and \
                        set(ans) >= {"argue", "contend",
                                     "maintain"}:
                    assert after.startswith("that") or \
                        after[:1] in (",", "."), (key, en)
                    added = ["claim"]
                    if key[:2] == (2026, "de16") and \
                            t["slot"] == "intro1":
                        assert before == "Some people", key
                        added.append("say")
                    add_variants(key, t, added, "argue+claim")
                elif span["text"] == "argued" and \
                        set(ans) >= {"argued", "contended",
                                     "maintained"}:
                    assert "it is" in before.lower(), (key, en)
                    add_variants(key, t,
                                 ["claimed", "suggested"],
                                 "argued+claimed/suggested")
                elif span["text"] == "acknowledge" and \
                        set(ans) >= {"acknowledge",
                                     "recognise", "accept"}:
                    assert before == "While I" and \
                        after.startswith("that"), (key, en)
                    add_variants(key, t, ["admit"],
                                 "acknowledge+admit")
                elif set(ans) >= {"For example",
                                  "For instance"} and \
                        span["start"] == 0:
                    add_variants(key, t, ["To illustrate"],
                                 "for-example+to-illustrate")
                elif set(ans) >= {"Admittedly", "To be fair"} \
                        and span["start"] == 0:
                    add_variants(key, t, ["Granted"],
                                 "admittedly+granted")
                elif set(ans) >= {"More importantly",
                                  "Above all"} and \
                        span["start"] == 0:
                    add_variants(key, t, ["Most importantly"],
                                 "more-importantly+most")
                elif set(ans) >= {"On balance",
                                  "All things considered"} and \
                        span["start"] == 0:
                    add_variants(key, t, ["Overall"],
                                 "on-balance+overall")
                elif set(ans) >= {"Overall", "On the whole"} \
                        and span["start"] == 0:
                    add_variants(key, t, ["On balance"],
                                 "overall+on-balance")
                elif span["text"] == "believe" and \
                        ans[0] == "believe" and \
                        set(ans) <= {"believe", "think"}:
                    assert not after.startswith("in "), (key, en)
                    add_variants(key, t, ["think"],
                                 "believe+think")
                elif span["text"] == "agree" and \
                        set(ans) <= {"agree", "believe"} and \
                        before.split()[-1:] == ["largely"] and \
                        after.startswith("that"):
                    add_variants(key, t, ["believe"],
                                 "largely-agree+believe")
                elif span["text"] == "reduce" and \
                        set(ans) <= {"reduce", "lower",
                                     "decrease"}:
                    assert after.split()[0].strip(",.").lower() \
                        not in ("to", "in", "by", "from", "for",
                                "with", "on", "at"), (key, en)
                    add_variants(key, t,
                                 ["lower", "decrease"],
                                 "reduce+lower/decrease")
                elif span["text"] == "provide" and \
                        set(ans) <= {"provide", "offer"}:
                    add_variants(key, t, ["offer"],
                                 "provide+offer")
                elif span["text"] == "improve" and \
                        set(ans) <= {"improve", "enhance"}:
                    add_variants(key, t, ["enhance"],
                                 "improve+enhance")

    for year, pid, stance, slot in RATHER_KEYS_PLACEHOLDER:
        rec = tab3_rec(year, pid, stance, slot)
        assert rec["cloze"]["span"]["text"] == "rather than"
        add_variants((year, pid, stance, slot), rec,
                     ["instead of"], "rather-than+instead-of")
    for (year, pid, stance, slot), added in SINGLE_VERB_EDITS:
        rec = tab3_rec(year, pid, stance, slot)
        assert len(rec["cloze"]["answers"]) >= 1
        add_variants((year, pid, stance, slot), rec, added,
                     "single-verb-named")
    report["cloze_class_records"] = dict(cloze_counts)
    report["cloze_class_changed"] = dict(cloze_changed)
    report["cloze_records_total"] = sum(cloze_counts.values())

    # ---------------- assembly rechunks
    n_asm = 0
    movable_kept = 0
    movable_dropped = 0
    all_specs = ASSEMBLY_SPECS + SPECS_BC_PLACEHOLDER
    for records, chunk_specs in all_specs:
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
            if joined != old_join and \
                    old_join == rec["example_en"]:
                # Sync-owned: source EN rewrite already
                # re-chunked this record byte-exact (round42
                # de65 largely_agree b2s4); spec was for the
                # pre-rewrite EN.  Skip, do not flip back.
                report["assembly_sync_owned_skipped"] = \
                    report.get(
                        "assembly_sync_owned_skipped", 0) + 1
                continue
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
    report["assembly_specs"] = len(all_specs)
    report["assembly_records_total"] = sum(
        len(r) for r, _ in all_specs)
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
