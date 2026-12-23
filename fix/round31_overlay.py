#!/usr/bin/env python3
"""Round-31 data-overlay fixer.

Owns ONLY academic-v2.json (plus this script).  Idempotent
set-to-value / detector-merge edits; safe to rerun after the
integrator syncs from source.  No source, JS, check or docs edits,
no commit.  Owner confirmed 2026-12-21.

Scope:
(1) Tab1.  2025 de79 P2 answered the why/better questions
    ("reasons lie mainly in...", "differ in value..."): rewritten
    as restatement only.  Corpus scan of why-question
    paraphrases for answer patterns (reasons lie / mainly
    because / differ in value): de79 P2 was the only hit.
    Near-verbatim: token-sequence ratio >= 0.60 vs the full
    question = 30 hits, all rewritten, plus named minors
    2025 de49 P1 / de90 P1 / de97 P1 below the threshold.
    After the edits max ratio < 0.60 over all 540.
    Guided 2026 de1 P1 VI: pen narrowed to "but muc" -> "but".
(2) Tab2 (round-25 C sample).  Blocking 2026 de70#5
    "intensive care needs" (reads as ICU need) replaced by
    "round-the-clock care" (term/example/gloss/near/IPA/source;
    usage_kind recomputed from slot sentences, so it flips to
    expansion until the integrator syncs the source sentences).
    All sample minors fixed (41 listed
    items; report headline says 42) (VI/example drift, example
    naturalness, term/POS/gloss, near/head, title 2026 de51).
    Meta-example scan of all 3,240 examples ("is compared
    with" / "the term" / "refers to" class): 1 hit
    (2025 de3#3), rewritten as a usage model.
(3) Assembly severed chunks.  Named: 2025 de81 targeted|taxes,
    de88 Adaptive|exercises, de66 Outside|regulated|fields,
    2026 de104 pool|within walking distance ... that|would
    recur.  Corpus scan: (a) single-word-side adj|noun
    boundaries and the targeted|taxes class (modifier-ending
    chunk | single noun head, and single modifier | noun
    chunk) via a verified pair list; (b) relative severed
    (chunk ends that/which/who, next chunk is the relative
    verb).  75 parts rechunked (47 adj|noun,
    2 relative, 26 explicit named/adjacent), joins byte-exact, parts
    dropping below 3 chunks resplit at a constituent
    boundary, movable groups preserved by exact text.
"""
import difflib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# (year, id, idx) -> (en, vi, note)
TAB1_EDITS = {
(2025,'de79',1):("Cars are gaining ground over bicycles in some cities while cycling is displacing driving in others; the reasons for both trends and which is preferable need to be considered.",
"Ô tô đang lấn át xe đạp ở một số thành phố trong khi đạp xe đang thay thế lái xe ở những nơi khác; cần xem xét lý do của cả hai xu hướng và xu hướng nào đáng chuộng hơn.",
"Chỉ diễn đạt lại đề: nêu hai xu hướng đối nghịch và hai câu hỏi why/better, không trả lời bằng nguyên nhân hay phán quyết."),
(2025,'de49',0):("Admission by academic ability is favoured by some, whereas others prefer pupils of differing abilities to be educated side by side.",
"Một số người chuộng tuyển sinh theo năng lực học tập, trong khi những người khác thích học sinh có năng lực khác nhau được học cạnh nhau.",
"Admission by academic ability giữ schools select students; side by side giữ studying together, không đổi thành phân nhóm trong lớp."),
(2025,'de90',0):("Because health matters greatly to everyone, medical care should not be run for profit, some argue; whether private provision's benefits exceed its drawbacks is the question.",
"Vì sức khỏe rất quan trọng với mọi người, một số người cho rằng dịch vụ y tế không nên vận hành vì lợi nhuận; câu hỏi là lợi ích của y tế tư nhân có vượt bất lợi hay không.",
"Run for profit giữ profit-making companies; benefits exceed drawbacks giữ phép cân outweigh."),
(2025,'de97',0):("Everybody should remain in education until eighteen, according to one view.",
"Có đề xuất rằng mọi người nên tiếp tục học đến tuổi mười tám.",
"Everybody giữ everyone, không thu hẹp thành young people; remain in education thay stay at school."),
(2025,'de13',0):("Governments ought to fund artworks in shared spaces, from paintings to statues, to make urban areas pleasanter to inhabit.",
"Chính phủ nên tài trợ tác phẩm nghệ thuật ở không gian chung, từ tranh đến tượng, để làm đô thị dễ sống hơn.",
"Ought to fund giữ should spend money; shared spaces giữ public, giữ ví dụ paintings/statues."),
(2026,'de83',1):("Whether galleries and museums ought to prioritise material reflecting their own nation's past and culture, rather than exhibits from elsewhere, is disputed.",
"Liệu phòng trưng bày và bảo tàng có nên ưu tiên hiện vật phản ánh lịch sử và văn hóa của chính quốc gia mình, thay vì hiện vật từ nơi khác, hay không vẫn gây tranh luận.",
"Ought to prioritise giữ should concentrate on; exhibits from elsewhere giữ works from other parts of the world."),
(2025,'de55',1):("One view favours a unified legal framework for the whole world; the opposing view insists that law-making should remain a national matter.",
"Một quan điểm chuộng khung pháp lý thống nhất cho toàn thế giới; quan điểm đối lập khăng khăng việc làm luật nên vẫn là chuyện của từng quốc gia.",
"Unified legal framework thay single global legal system; national matter giữ each country its own laws."),
(2026,'de66',0):("The past is dismissed by some as offering no lessons, whereas others maintain that examining it illuminates the world we now live in.",
"Quá khứ bị một số người gạt đi vì cho rằng nó chẳng dạy điều gì, trong khi những người khác khẳng định tìm hiểu nó giúp sáng tỏ thế giới ta đang sống.",
"Offering no lessons giữ little or nothing to tell us; illuminates giữ helps us understand the present."),
(2025,'de35',0):("Travellers who call themselves responsible have lately tried to protect local culture and nature, although critics doubt such tourism is achievable at all.",
"Du khách tự nhận là có trách nhiệm gần đây đã cố bảo vệ văn hóa và thiên nhiên địa phương, dù người phê phán nghi ngờ kiểu du lịch ấy có thể thực hiện được.",
"Protect thay preserving; doubt achievable giữ impossible to be a responsible tourist."),
(2025,'de87',0):("Working from home has become more common than commuting daily, raising the question of whether its benefits exceed its drawbacks.",
"Làm việc tại nhà đã trở nên phổ biến hơn đi lại hằng ngày tới nơi làm việc, đặt ra câu hỏi liệu lợi ích của nó có vượt bất lợi hay không.",
"Commuting daily thay travelling to a workplace every day; benefits exceed drawbacks giữ outweigh."),
(2026,'de104',0):("Views differ on whether sports-facility spending should favour elite competitors or provision for the general public.",
"Quan điểm khác nhau về việc chi tiêu cho cơ sở thể thao nên ưu tiên vận động viên đỉnh cao hay trang thiết bị cho công chúng nói chung.",
"Favour giữ spend more on...versus; elite competitors thay top athletes, general public thay ordinary people."),
(2026,'de112',0):("Discarding and replacing damaged goods, rather than mending and reusing them, has become more common; the reasons for this shift and the problems it creates need examination.",
"Vứt bỏ và thay thế đồ hỏng, thay vì sửa chữa và dùng lại, đã trở nên phổ biến hơn; cần xem xét lý do của sự thay đổi này và các vấn đề nó gây ra.",
"Discarding/mending thay throw away/repairing; chỉ nêu câu hỏi why/problems, không trả lời."),
(2026,'de35',0):("Career choice divides opinion: unrestricted freedom for the young is defended by some, while others urge a more practical outlook on their prospects.",
"Lựa chọn nghề nghiệp gây chia rẽ ý kiến: một số người bảo vệ quyền tự do không hạn chế cho người trẻ, trong khi những người khác kêu gọi cái nhìn thực tế hơn về triển vọng của họ.",
"Unrestricted freedom giữ free to pursue any career they like; practical outlook giữ realistic about their future."),
(2026,'de110',0):("Online sources have replaced print and broadcast for many people's news, a change whose value is disputed.",
"Nguồn trực tuyến đã thay báo in và truyền hình/truyền thanh đối với tin tức của nhiều người, một thay đổi mà giá trị của nó còn gây tranh luận.",
"Replaced...for many people's news giữ more people get news from the Internet instead of newspapers or TV; value disputed giữ positive or negative."),
(2026,'de101',0):("The cost of public transport keeps climbing, so the causes of the rise and possible remedies need to be considered.",
"Chi phí giao thông công cộng cứ tăng, vì vậy cần xem xét nguyên nhân của đà tăng và biện pháp khắc phục khả thi.",
"Cost keeps climbing thay prices are constantly increasing; chỉ nêu câu hỏi why/solved, không trả lời."),
(2026,'de106',1):("Historic artefacts ought to be returned to the countries they came from, it is argued.",
"Hiện vật lịch sử nên được trả về các quốc gia nơi chúng xuất xứ, theo một quan điểm.",
"Historic artefacts thay historical objects; countries they came from giữ country of origin."),
(2026,'de130',0):("Artists remain highly regarded in an age dominated by science and technology, raising the issue of what the arts can reveal about human life beyond those fields.",
"Nghệ sĩ vẫn được đánh giá cao trong thời đại khoa học và công nghệ chiếm ưu thế, đặt ra vấn đề nghệ thuật có thể hé lộ điều gì về đời sống con người ngoài các lĩnh vực ấy.",
"Highly regarded thay highly valued; what the arts can reveal giữ câu hỏi what can the arts tell us, không trả lời bằng because."),
(2025,'de76',0):("Firms adopt a range of tactics to sell more; those tactics and the question of which works best need to be examined.",
"Doanh nghiệp áp dụng nhiều chiến thuật để bán được nhiều hơn; cần xem xét các chiến thuật ấy và câu hỏi chiến thuật nào hiệu quả nhất.",
"Tactics to sell more thay methods to increase sales; works best giữ most effective."),
(2026,'de146',0):("Searching for life beyond Earth divides opinion: some support public spending on it, while others call it wasteful given the problems facing our own planet.",
"Tìm kiếm sự sống ngoài Trái Đất gây chia rẽ ý kiến: một số người ủng hộ chi tiêu công cho việc này, trong khi những người khác gọi đó là lãng phí xét các vấn đề hành tinh của chúng ta đang đối mặt.",
"Public spending giữ governments spend money; wasteful given problems giữ waste while Earth has many problems."),
(2025,'de93',0):("Spending on space-exploration technology is criticised by some as unjustifiable when the same funds could be used more beneficially.",
"Chi tiêu cho công nghệ thám hiểm không gian bị một số người phê phán là không thể biện minh khi cùng số tiền ấy có thể dùng có ích hơn.",
"Unjustifiable giữ not justified; used more beneficially giữ more beneficial ways to spend."),
(2025,'de54',0):("Closer commercial and cultural ties between nations bring many benefits, some believe, while others fear they erode national identity.",
"Quan hệ thương mại và văn hóa chặt chẽ hơn giữa các quốc gia mang lại nhiều lợi ích, một số người tin vậy, trong khi những người khác lo ngại chúng làm xói mòn bản sắc dân tộc.",
"Commercial/cultural ties thay business and cultural contact; erode giữ loss of national identity."),
(2025,'de64',0):("Charitable help should be confined to the donor's own country, some argue, whereas others would extend aid to anyone in serious need, wherever they live.",
"Một số người cho rằng trợ giúp từ thiện nên giới hạn trong nước của người cho, trong khi những người khác sẽ mở rộng viện trợ tới bất kỳ ai thực sự cần, dù họ sống ở đâu.",
"Confined to giữ only help people in their own country; anyone in serious need giữ anyone in great need."),
(2025,'de48',1):("Responsibility for health is disputed: individuals should look after their own diet and well-being, some say, while others expect governments to guarantee access to nutritious food and healthy living conditions.",
"Trách nhiệm về sức khỏe còn gây tranh luận: một số người nói cá nhân nên tự lo chế độ ăn và sức khỏe của mình, trong khi những người khác kỳ vọng chính phủ bảo đảm khả năng tiếp cận thực phẩm bổ dưỡng và điều kiện sống lành mạnh.",
"Look after their own diet giữ responsible for their own health and diet; guarantee access giữ ensure access."),
(2026,'de150',0):("Whether the young should conform to social customs or be free to express their individuality is a matter of debate.",
"Liệu người trẻ nên tuân theo phong tục xã hội hay được tự do thể hiện cá tính vẫn là vấn đề tranh luận.",
"Conform to social customs thay follow the traditions of society; express their individuality thay behave as individuals."),
(2025,'de108',0):("As worldwide problems multiply, good relations between nations matter more than ever, it is argued.",
"Khi các vấn đề toàn cầu nhân lên, quan hệ tốt giữa các quốc gia quan trọng hơn bao giờ hết, theo một quan điểm.",
"Worldwide problems multiply thay faces more problems that affect the entire planet; good relations giữ good relationships."),
(2025,'de95',1):("A long and healthy life does not depend on eating well and exercising regularly, according to one view.",
"Một cuộc sống dài và khỏe mạnh không phụ thuộc vào ăn uống lành mạnh và tập thể dục đều đặn, theo một quan điểm.",
"Does not depend on giữ not essential for; eating well/exercising regularly thay healthy diet and regular exercise."),
(2026,'de94',0):("Museums should entertain their visitors, some believe, whereas others see their role as educating the public.",
"Một số người tin bảo tàng nên làm khách tham quan thích thú, trong khi những người khác coi vai trò của bảo tàng là giáo dục công chúng.",
"Entertain their visitors giữ enjoyable places that entertain people; role as educating giữ purpose is to educate, không thêm main."),
(2025,'de74',0):("Ambition is regarded by some as a desirable quality, raising questions about its importance and whether it should be viewed positively or negatively.",
"Tham vọng được một số người coi là phẩm chất đáng mong muốn, đặt ra câu hỏi về tầm quan trọng của nó và liệu nên nhìn nó tích cực hay tiêu cực.",
"Desirable quality thay good quality; giữ cả ba câu hỏi của đề."),
(2026,'de27',0):("Large firms, it is argued, ought to provide sporting and social amenities for the communities around them.",
"Có ý kiến cho rằng các công ty lớn nên cung cấp tiện ích thể thao và xã hội cho cộng đồng xung quanh họ.",
"Firms/amenities thay companies/facilities; communities around them giữ local communities."),
(2026,'de5',0):("International cooperation is presented as the sole route to solving the world's most pressing problems.",
"Hợp tác quốc tế được trình bày như con đường duy nhất để giải quyết các vấn đề cấp bách nhất của thế giới.",
"Sole route giữ only be solved through; most pressing thay most urgent."),
(2026,'de76',0):("English spreading worldwide is claimed to bring benefits that will go on exceeding its costs.",
"Việc tiếng Anh lan rộng khắp thế giới được cho là mang lại lợi ích sẽ tiếp tục vượt chi phí của nó.",
"Spreading worldwide thay spread as a global language; go on exceeding giữ will continue to outweigh."),
(2025,'de17',0):("Whether firms ought to provide sporting and social amenities for local communities is disputed.",
"Liệu doanh nghiệp có nên cung cấp tiện ích thể thao và xã hội cho cộng đồng địa phương hay không vẫn gây tranh luận.",
"Giữ nguyên should của đề trong mệnh đề whether; firms/amenities thay companies/facilities."),
(2025,'de1',1):("Teaching international news as a distinct secondary-school subject is supported by some and dismissed by others as wasting pupils' time.",
"Dạy tin tức quốc tế như một môn riêng ở trường trung học được một số người ủng hộ và bị những người khác gạt đi vì cho là lãng phí thời gian của học sinh.",
"Distinct subject giữ taught as a subject; wasting pupils' time giữ waste of students' time."),
(2025,'de39',0):("Cyclists should have to pass a test before using public roads, some experts argue, in the interests of road safety.",
"Một số chuyên gia cho rằng người đi xe đạp nên phải qua một bài kiểm tra trước khi dùng đường công cộng, vì an toàn giao thông.",
"Have to pass a test giữ required to pass a test; in the interests of road safety giữ for road safety."),
}

# ---------------------------------------------------------- Tab2
# (year, id, old_term, {field: value}); matched by old or new term
# so term replacements stay idempotent.
TAB2_EDITS = [
 # blocking: intensive care needs reads as need for intensive
 # care (ICU); replace with round-the-clock care.
 (2026,'de70','intensive care needs',{
  'term':'round-the-clock care',
  'ipa_br':'/ˌraʊnd ðə ˈklɒk keə/',
  'pos':'noun phrase [U]',
  'vi':'chăm sóc suốt ngày đêm',
  'near_synonym':'constant care',
  'near_synonym_conditions':'Constant care nhấn chăm sóc liên tục không gián đoạn; round-the-clock care nhấn chăm sóc suốt 24 giờ, cả ngày lẫn đêm. Tránh intensive care needs vì intensive care thường chỉ chăm sóc đặc biệt trong bệnh viện.',
  'example_en':'A newborn needs round-the-clock care in the first weeks after birth.',
  'example_vi':'Trẻ sơ sinh cần chăm sóc suốt ngày đêm trong những tuần đầu sau khi chào đời.',
  'source_url':'https://dictionary.cambridge.org/dictionary/english/care',
  'source_name':'Cambridge Dictionary (UK) — component/lemma headword: care'}),
 # VI / example drift
 (2025,'de3','university education',{
  'example_en':'University education can open doors to professional careers.',
  'example_vi':'Giáo dục đại học có thể mở ra cơ hội vào các nghề chuyên môn.'}),
 (2025,'de48','take ownership of',{
  'example_vi':'Bệnh nhân nên chủ động chịu trách nhiệm về những thói quen vừa sức của mình.'}),
 (2025,'de62','established language',{
  'example_vi':'Một ngôn ngữ đã phổ biến sẵn đã đáp ứng nhiều nhu cầu.'}),
 (2025,'de89','spend money on',{
  'example_vi':'Chính phủ nên chi tiền cho xe buýt và tàu trước.'}),
 (2025,'de101','well-being',{
  'example_vi':'Chăm chỉ không nên làm tổn hại sức khỏe và hạnh phúc toàn diện.'}),
 (2026,'de1','handwriting',{
  'example_vi':'Đây chủ yếu là một diễn biến tiêu cực vì chữ viết tay vẫn hỗ trợ kỹ năng vận động tinh và một số hình thức học tập.'}),
 (2026,'de11','planned timetable',{
  'example_vi':'Với thời khóa biểu có kế hoạch, giảng dạy có phản hồi và hoạt động nhóm được tổ chức, học tại nhà có thể đảm nhiệm nhiều chức năng của trường học đối với trẻ được hỗ trợ đầy đủ.'}),
 (2026,'de70','very small employers',{
  'example_vi':'Việc vắng mặt có thể khó để các doanh nghiệp tuyển dụng rất nhỏ gánh chịu.'}),
 (2026,'de73','varied backgrounds',{
  'example_vi':'Trường học dạy trẻ đến từ nhiều hoàn cảnh xuất thân khác nhau.'}),
 (2026,'de98','highly processed food',{
  'example_vi':'Thực phẩm chế biến kỹ có thể gây hại sức khỏe khi thành lựa chọn thường xuyên.'}),
 (2026,'de131','ongoing treatment',{
  'example_vi':'Không phải bệnh hoặc chấn thương nào cũng có thể tránh bằng thay đổi lối sống, nên người bệnh vẫn có thể cần điều trị khẩn cấp hoặc điều trị liên tục.'}),
 # example naturalness / relevance
 (2025,'de49','peer',{
  'example_en':'A pupil can learn from a peer whose strengths differ from their own.',
  'example_vi':'Một học sinh có thể học từ bạn cùng lớp có thế mạnh khác với mình.'}),
 (2026,'de35','employment pathways',{
  'example_en':'Advisers can explore realistic employment pathways with each learner.',
  'example_vi':'Cố vấn có thể cùng từng người học tìm hiểu các lộ trình việc làm thực tế.'}),
 (2026,'de39','limited budget',{
  'example_en':'Families on a limited budget often choose cheaper Western-style clothes.',
  'example_vi':'Gia đình có ngân sách hạn chế thường chọn quần áo kiểu phương Tây rẻ hơn.'}),
 (2026,'de39','informal',{
  'example_en':'Casual, informal clothing is increasingly worn for everyday occasions.',
  'example_vi':'Quần áo thoải mái, không trang trọng ngày càng được mặc trong các dịp hằng ngày.'}),
 (2026,'de58','screen notification',{
  'example_en':'A printed book does not interrupt reading with a screen notification.',
  'example_vi':'Sách in không làm gián đoạn việc đọc bằng thông báo trên màn hình.'}),
 (2026,'de58','search function',{
  'example_en':'The search function makes it quicker to locate a particular passage.',
  'example_vi':'Chức năng tìm kiếm giúp định vị một đoạn cụ thể nhanh hơn.'}),
 (2026,'de92','fragmented attention',{
  'example_en':'Constant short messages can encourage fragmented attention.',
  'example_vi':'Tin nhắn ngắn liên tục có thể khuyến khích sự chú ý phân mảnh.'}),
 (2026,'de109','downtime',{
  'example_en':'A trial can reveal how much downtime a system experiences.',
  'example_vi':'Một đợt thử nghiệm có thể cho thấy hệ thống ngừng hoạt động bao lâu.'}),
 (2026,'de113','mass relocation',{
  'example_en':'Mass relocation could simply move congestion to another area.',
  'example_vi':'Di dời hàng loạt có thể chỉ chuyển ùn tắc sang khu vực khác.'}),
 (2026,'de144','rigid ceiling',{
  'example_en':'A rigid ceiling would prevent even exceptional salaries from rising above a fixed upper limit.',
  'example_vi':'Trần cứng sẽ ngăn ngay cả lương đặc biệt cao vượt quá một mức tối đa cố định.'}),
 (2026,'de148','call-out fee',{
  'example_en':'An advertisement for a repair service may emphasise a low call-out fee.',
  'example_vi':'Quảng cáo dịch vụ sửa chữa có thể nhấn mạnh phí gọi thợ đến tận nơi thấp.'}),
 (2026,'de153','manageable journey',{
  'example_en':'A short, direct route makes for a manageable journey to school.',
  'example_vi':'Tuyến đường ngắn, thẳng tạo nên hành trình tới trường thu xếp được.'}),
 # term / POS / gloss
 (2025,'de15','home schooling',{
  'term':'homeschooling',
  'pos':'noun [U]',
  'near_synonym_conditions':'Home education là thuật ngữ thường dùng ở Anh cho giáo dục tại nhà thay trường học; homeschooling viết một từ như trong đề, home schooling là biến thể viết hai từ.',
  'example_en':'Homeschooling is increasing in some countries.'}),
 (2025,'de67','species',{
  'near_synonym_conditions':'Type of animal thông dụng và mơ hồ; species là đơn vị phân loại sinh học, số nhiều vẫn là species (one species / several species).'}),
 (2025,'de103','encouraged',{
  'example_en':'Young people feel encouraged to travel during a gap year.',
  'example_vi':'Người trẻ cảm thấy được khuyến khích du lịch trong năm trống.'}),
 (2025,'de107','rental',{
  'term':'rented property',
  'ipa_br':'/ˈrentɪd ˈprɒpəti/',
  'pos':'noun phrase',
  'vi':'nhà/căn hộ cho thuê',
  'near_synonym':'rental',
  'near_synonym_conditions':'Rental dùng như danh từ phổ biến hơn ở tiếng Anh Mỹ; văn Anh ưu tiên rented property hoặc rented accommodation.',
  'example_en':'Competition for affordable rented property near the city centre is fierce.',
  'example_vi':'Cạnh tranh giành nhà cho thuê giá phải chăng gần trung tâm thành phố rất gay gắt.',
  'source_url':'https://dictionary.cambridge.org/dictionary/english/property',
  'source_name':'Cambridge Dictionary (UK) — component/lemma headword: property'}),
 (2026,'de19','sustainable markets',{
  'term':'sustainable demand',
  'ipa_br':'/səˈsteɪnəbl dɪˈmɑːnd/',
  'pos':'noun phrase [U]',
  'vi':'nhu cầu bền vững/lâu dài',
  'near_synonym':'lasting demand',
  'near_synonym_conditions':'Lasting demand nhấn nhu cầu kéo dài theo thời gian; sustainable demand nhấn nhu cầu duy trì được lâu dài, không phải thị trường thân thiện môi trường.',
  'example_en':'Small producers can use international trade fairs to find sustainable demand for distinctive local products.',
  'example_vi':'Nhà sản xuất nhỏ có thể dùng hội chợ thương mại quốc tế để tìm nhu cầu bền vững cho sản phẩm địa phương đặc trưng.'}),
 (2026,'de27','burden',{
  'vi':'chất gánh nặng lên; gánh nặng (danh từ)'}),
 (2026,'de50','severe accident',{
  'term':'serious accident',
  'ipa_br':'/ˈsɪəriəs ˈæksɪdənt/',
  'vi':'tai nạn nghiêm trọng',
  'near_synonym_conditions':'Major accident nhấn quy mô vụ tai nạn; serious accident là cụm kết hợp chuẩn cho tai nạn nghiêm trọng, severe thường đi với injury/pain/weather.',
  'example_en':'A serious accident imposes costs beyond the participant.',
  'source_url':'https://dictionary.cambridge.org/dictionary/english/serious',
  'source_name':'Cambridge Dictionary (UK) — component/lemma headword: serious'}),
 (2026,'de64','universal instruction',{
  'term':'one-size-fits-all rule',
  'ipa_br':'/ˌwʌn saɪz fɪts ˈɔːl ruːl/',
  'vi':'quy định áp dụng chung cho mọi trường hợp',
  'near_synonym_conditions':'Blanket rule nhấn áp dụng không ngoại lệ, sắc thái phê phán hơn; one-size-fits-all rule nhấn một quy định chung cho mọi trường hợp khác nhau.',
  'example_en':'A one-size-fits-all rule requiring children to study less is too broad.',
  'example_vi':'Quy định áp dụng chung yêu cầu trẻ học ít hơn là quá rộng.',
  'source_url':'https://dictionary.cambridge.org/dictionary/english/rule',
  'source_name':'Cambridge Dictionary (UK) — component/lemma headword: rule'}),
 (2026,'de79','hours spent at work',{'pos':'noun phrase [pl.]'}),
 (2026,'de83','comparative collections',{
  'term':'comparative displays',
  'ipa_br':'/kəmˈpærətɪv dɪˈspleɪz/',
  'vi':'trưng bày mang tính so sánh',
  'near_synonym':'displays for comparison',
  'near_synonym_conditions':'Displays for comparison là cụm giải thích; comparative displays là cách nói gọn cho trưng bày đặt hiện vật cạnh nhau để so sánh.',
  'example_en':'Comparative displays place local history in context.',
  'example_vi':'Trưng bày so sánh đặt lịch sử địa phương trong bối cảnh.'}),
 (2026,'de116','at a scale',{
  'term':'on a large scale',
  'ipa_br':'/ɒn ə lɑːdʒ skeɪl/',
  'vi':'ở quy mô lớn',
  'near_synonym':'at scale',
  'near_synonym_conditions':'At scale cần bổ ngữ mức độ phía sau (at a scale unavailable to...); on a large scale tự đủ nghĩa quy mô lớn.',
  'example_en':'Charities can help on a large scale in ways unavailable to most individuals.',
  'example_vi':'Tổ chức từ thiện có thể giúp đỡ ở quy mô lớn theo cách phần lớn cá nhân không thể.'}),
 (2026,'de153','barriers to attendance',{'pos':'noun phrase [pl.]'}),
 (2025,'de45','barriers to attendance',{'pos':'noun phrase [pl.]'}),
 # near / head
 (2025,'de27','editorial choices',{
  'near_synonym':'selection of stories',
  'near_synonym_conditions':'Selection of stories nhấn việc chọn tin để đăng; editorial choices rộng hơn, gồm cả cách đặt tít, vị trí và mức độ nổi bật. Censorship là kiểm duyệt, không phải lựa chọn biên tập.'}),
 (2025,'de34','crime prevention',{
  'near_synonym_conditions':'Tương phản — không thay thế: deterring crime (ngăn tội phạm bằng đe dọa hình phạt) chỉ là một phần của crime prevention, không tương đương phòng ngừa tội phạm nói chung.'}),
 (2025,'de80','aquifer',{
  'near_synonym':'underground water-bearing rock',
  'near_synonym_conditions':'Underground water-bearing rock là cụm giải thích; aquifer là tầng đá/đất chứa và dẫn nước ngầm, còn water table là mặt nước ngầm trong tầng đó.'}),
 (2026,'de14','selected visual recordings',{
  'near_synonym':'chosen visual recordings',
  'near_synonym_conditions':'Chosen visual recordings gần nghĩa và giữ số nhiều; selected nhấn việc chọn lọc có chủ đích để xem xét.'}),
 (2026,'de103','demonstrate compliance',{
  'near_synonym_conditions':'Tương phản — không thay thế: compliance là tuân thủ quy định; obedience là vâng lời người/cơ quan, không dùng cho tiêu chuẩn.'}),
]

# title narrowing full-time education (incl. vocational/college)
TITLE_EDITS = {(2026,'de51'):'Full-Time Education Until 18'}

# ---------------------------------------------------------- assembly
def words(t):
    return re.findall(r"[A-Za-z’'-]+", t)

# Verified adj|noun / targeted|taxes-class boundary pairs:
# (last word of left chunk, first word of right chunk), applied
# only when one side is a single-word chunk.  Predicative
# adjectives (is | important | because) and subject|verb /
# verb|object single chunks are not in this list.
ADJ_NOUN_PAIRS = {tuple(x.split('|')) for x in """
longer|visits late|shifts repeated|organised practical|controls
verified|stories digital|work outside|regulated regulated|fields
digital|exchanges higher|prices targeted|taxes adaptive|exercises
only|direct direct|evidence anti-smoking|campaigns
substantial|influence repeated|practice interactive|exercises
urgent|needs outside|influences continued|operation poor|designs
meaningful|fines low-income|states current|affairs repeated|tests
difficult|repairs protected|cycle qualified|students digital|updates
approved|opinions missed|exchanges assessed|work emissions|controls
hard|work improvement|budget land|prices pressing|needs safe|cycle
science|budget self-check|exercises space|budget structured|tests
handwriting|practice lost|income open|land
""".split()}

# Explicit rechunks (exact sentence -> [(text, role)]), join-exact.
EXPLICIT = {
 "Combining fruit-and-vegetable subsidies with targeted taxes on clearly unhealthy products offers the strongest balance, especially if tax revenue is recycled into making fruit and vegetables affordable for lower-income consumers.":
  [("Combining fruit-and-vegetable subsidies", "subject_np"),
   ("with targeted taxes on clearly unhealthy products",
    "prepositional_phrase"),
   ("offers the strongest balance,", "verb_phrase"),
   ("especially if tax revenue is recycled into making fruit "
    "and vegetables affordable for lower-income consumers.",
    "condition_clause")],
 "Adaptive exercises and recorded lessons can let students adjust their pace, while live online activities may still require a fixed schedule.":
  [("Adaptive exercises and recorded lessons", "subject_np"),
   ("can let students adjust their pace,", "verb_phrase"),
   ("while live online activities may still require a fixed "
    "schedule.", "concession_clause")],
 "Outside regulated fields, however, employers often judge portfolios, experience and results rather than certificates.":
  [("Outside regulated fields, however,", "adverbial"),
   ("employers often judge portfolios, experience and results",
    "main_clause"),
   ("rather than certificates.", "complement")],
 "A reasonably priced pool within walking distance removes two costs that would recur on every visit.":
  [("A reasonably priced pool within walking distance",
    "subject_np"),
   ("removes two costs", "verb_phrase"),
   ("that would recur on every visit.", "relative_clause")],
 "If the nearest permitted drop-off point is several streets away, a journey that is ordinarily manageable can become impractical.":
  [("If the nearest permitted drop-off point is several "
    "streets away,", "condition_clause"),
   ("a journey that is ordinarily manageable", "subject_np"),
   ("can become impractical.", "verb_phrase")],
 "Protected cycle lanes, secure parking and links to public transport reduce both safety concerns and the practical limits of cycling.":
  [("Protected cycle lanes, secure parking and links to public transport", "subject_np"),
   ("reduce both safety concerns", "verb_phrase"),
   ("and the practical limits of cycling.", "complement")],
 "For example, a centre with frequent buses and safe cycle routes can restrict private cars while still allowing shoppers and workers to arrive conveniently.":
  [("For example,", "linker"),
   ("a centre with frequent buses and safe cycle routes", "subject_np"),
   ("can restrict private cars", "verb_phrase"),
   ("while still allowing shoppers and workers to arrive conveniently.", "adverbial")],
 "High fees deter some academically qualified students who cannot borrow or rely on family support.":
  [("High fees deter some academically qualified students", "main_clause"),
   ("who cannot borrow", "relative_clause"),
   ("or rely on family support.", "verb_phrase")],
 "If the same budget could extend access through a service people already use, the building's continued operation deserves review.":
  [("If the same budget could extend access through a service people already use,", "condition_clause"),
   ("the building's continued operation", "subject_np"),
   ("deserves review.", "verb_phrase")],
 "Over time, those missed exchanges can leave the employee unsure whom to approach when a problem arises.":
  [("Over time,", "adverbial"),
   ("those missed exchanges", "subject_np"),
   ("can leave the employee unsure whom to approach when a problem arises.", "verb_phrase")],
 "Reducing repeated tests makes it easier for a small supplier to sell abroad without increasing its production budget substantially.":
  [("Reducing repeated tests", "subject_np"),
   ("makes it easier for a small supplier to sell abroad", "verb_phrase"),
   ("without increasing its production budget substantially.", "adverbial")],
 "Investing time in these non-work roles gives people belonging, contribution, and identity that do not depend on career status.":
  [("Investing time in these non-work roles", "subject_np"),
   ("gives people belonging, contribution, and identity", "verb_phrase"),
   ("that do not depend on career status.", "relative_clause")],
 "Including verified stories of recovery and everyday improvement shows that serious problems do not define every aspect of public life.":
  [("Including verified stories of recovery and everyday improvement", "subject_np"),
   ("shows", "verb_phrase"),
   ("that serious problems do not define every aspect of public life.", "that_clause")],
 "Someone considering repeated organised theft may reconsider if investigations are reliable and serious convictions carry predictable consequences.":
  [("Someone considering repeated organised theft", "subject_np"),
   ("may reconsider", "verb_phrase"),
   ("if investigations are reliable", "condition_clause"),
   ("and serious convictions carry predictable consequences.", "main_clause")],
 "Current affairs, some claim, bear no relation to ordinary existence, so following bulletins in print or on screen merely squanders time.":
  [("Current affairs, some claim,", "subject_np"),
   ("bear no relation to ordinary existence, so following bulletins", "main_clause"),
   ("in print or on screen merely squanders time.", "prepositional_phrase")],
 "The family can make fewer shopping trips and discard less food that would otherwise spoil.":
  [("The family can make", "main_clause"),
   ("fewer shopping trips", "complement"),
   ("and discard less food that would otherwise spoil.", "verb_phrase")],
}

REL_VERBS = {'would','could','should','will','can','may','might',
             'is','are','was','were','do','does','exists','exist'}
COMPLEMENTISER_PREV = {'argue','say','claim','believe','think',
                       'suggest','maintain','contend','shows',
                       'show','means','argues','says','claims'}

def boundaries(chunks):
    bs, kinds = set(), {}
    texts = [c['text'] for c in chunks]
    for i in range(1, len(texts)):
        left, right = texts[i-1], texts[i]
        lw, rw = words(left), words(right)
        kind = None
        if (lw[-1].lower(), rw[0].lower()) in ADJ_NOUN_PAIRS \
                and (len(lw) == 1 or len(rw) == 1):
            kind = 'adj_noun'
        elif re.search(r"\b(that|which|who)$", left.strip('.,')) \
                and not left.rstrip().endswith(',') \
                and len(lw) > 1 \
                and lw[-2].lower() not in COMPLEMENTISER_PREV \
                and rw[0].lower() in REL_VERBS:
            kind = 'relative_severed'
        if kind:
            bs.add(i)
            kinds[i] = kind
    return bs, kinds

def merge_chunks(chunks, bs):
    out, i = [], 0
    while i < len(chunks):
        text, role, j = chunks[i]['text'], chunks[i]['role'], i
        while j + 1 in bs:
            j += 1
            text = text + ' ' + chunks[j]['text']
        out.append({'role': role, 'text': text})
        i = j + 1
    return out

def resplit(chunks):
    """Ensure >=3 chunks by splitting at a constituent boundary."""
    while len(chunks) < 3:
        done = False
        # longest chunk first
        order = sorted(range(len(chunks)),
                       key=lambda i: -len(words(chunks[i]['text'])))
        for idx in order:
            t = chunks[idx]['text']
            pats = [
                # fronted clause/adjunct ending however,/claim,
                (r'^(.+?, (?:however|some claim),) (.+)$',
                 chunks[idx]['role'], 'main_clause'),
                # subject NP | finite verb phrase
                (r'^((?:That|The|A|An) .+?) '
                 r'((?:uses|reduce|reduces|can|could|will|would|'
                 r'should|may|might|is|are) .+)$',
                 'subject_np', 'verb_phrase'),
                # verb phrase | PP / than / before adjunct
                (r'^(.+? \w+) '
                 r'((?:in|on|for|with|from|into|to|than|before) '
                 r'.+)$',
                 'verb_phrase' if re.match(
                     r'^(can|could|will|would|should|may|might|'
                     r'often|sales and entrepreneurship) ', t)
                 else chunks[idx]['role'], 'complement'),
                # coordination: NP | and VP
                (r'^(.+?) (and (?:discard|reduce|make|give) .+)$',
                 chunks[idx]['role'], 'complement'),
                # comma boundary
                (r'^(.+?,) (.+)$',
                 chunks[idx]['role'], 'complement'),
            ]
            for pat, r1, r2 in pats:
                m = re.search(pat, t)
                if m and len(words(m.group(1))) >= 2 \
                        and len(words(m.group(2))) >= 2:
                    chunks[idx:idx+1] = [
                        {'role': r1, 'text': m.group(1)},
                        {'role': r2, 'text': m.group(2)}]
                    done = True
                    break
            if done:
                break
        if not done:
            break
    return chunks

def rebuild(old, spec):
    ids = [f'c{i+1}' for i in range(len(spec))]
    old_by_id = {c['id']: c for c in old.get('chunks', [])}
    movable, movable_ids = [], set()
    for group in old.get('movable', []):
        old_texts = [old_by_id[i]['text']
                     for i in group.get('ids', []) if i in old_by_id]
        if len(old_texts) != 1:
            continue
        if old_texts[0] not in [t for t, _ in spec]:
            continue
        idx = [t for t, _ in spec].index(old_texts[0])
        if idx not in (0, len(spec) - 1):
            continue
        movable_ids.add(ids[idx])
        movable.append({'ids': [ids[idx]], 'variants': {
            ids[idx]: v for v in group.get('variants', {}).values()}})
    fixed = [x for x in ids if x not in movable_ids]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    from collections import defaultdict
    by = defaultdict(list)
    for i, (text, _) in enumerate(spec):
        by[text.lower().rstrip('.,')].append(ids[i])
    equivalent = [g for g in by.values() if len(g) > 1]
    return {'chunks': [{'id': ids[i], 'role': r, 'text': t}
                       for i, (t, r) in enumerate(spec)],
            'precedence': precedence, 'movable': movable,
            'equivalent': equivalent}

def fix_part(old):
    chunks = old['chunks']
    txt = ' '.join(c['text'] for c in chunks)
    if txt in EXPLICIT:
        spec = EXPLICIT[txt]
        if [(c['text'], c['role']) for c in chunks] == spec:
            return old, None
        return rebuild(old, spec), 'explicit'
    bs, kinds = boundaries(chunks)
    if not bs:
        return old, None
    merged = resplit(merge_chunks(chunks, bs))
    spec = [(c['text'], c['role']) for c in merged]
    return rebuild(old, spec), '+'.join(sorted(set(kinds.values())))

# ---------------------------------------------------------- main
def norm_words(s):
    return re.findall(r"[a-z']+", s.lower().replace("\u2019", "'"))

def exact_term_in(term, text):
    return re.search(
        r"(?<![A-Za-z’'])" + re.escape(term)
        + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None

def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # --- Tab1
    changed = 0
    for (year, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        para = prompts[(year, pid)]["tab1_paraphrase"][
            "paraphrases"][idx]
        if (para["en"], para["vi"], para["note"]) != (en, vi, note):
            changed += 1
        para["en"], para["vi"], para["note"] = en, vi, note
    # guided pen VI (2026 de1 P1, shown for both guided stances)
    para = prompts[(2026, 'de1')]["tab1_paraphrase"][
        "paraphrases"][0]
    guided_vi = ("Viết tay bằng bút, bút chì hoặc bút lông đang "
                 "trở nên ít phổ biến hơn, và cần đánh giá cả lý "
                 "do của sự suy giảm này lẫn giá trị của nó.")
    guided_note = ("Becoming less common thay fewer and fewer "
                   "people; giữ đủ ba dụng cụ pen, pencil, brush; "
                   "pen = bút, không thu hẹp thành bút mực.")
    if (para["vi"], para["note"]) != (guided_vi, guided_note):
        changed += 1
    para["vi"], para["note"] = guided_vi, guided_note
    report["tab1_edits"] = len(TAB1_EDITS) + 1
    report["tab1_changed"] = changed
    max_ratio, total, why_hits = 0.0, 0, []
    answer_pat = re.compile(
        r"(reasons lie|mainly because|differ in value)", re.I)
    for p in d["prompts"]:
        for para in p["tab1_paraphrase"]["paraphrases"]:
            total += 1
            sm = difflib.SequenceMatcher(
                None, norm_words(para["en"]),
                norm_words(p["question"]))
            max_ratio = max(max_ratio, sm.ratio())
            if re.search(r"\bwhy\b", p["question"], re.I) \
                    and answer_pat.search(para["en"]):
                why_hits.append((p["year"], p["id"], para["en"]))
    assert total == 540, total
    assert max_ratio < 0.60, max_ratio
    assert not why_hits, why_hits
    report["paraphrases_scanned"] = total
    report["paraphrase_max_ratio_after"] = round(max_ratio, 3)
    report["why_answer_hits_after"] = len(why_hits)

    # --- Tab2
    changed = 0
    edited = []
    for year, pid, old_term, fields in TAB2_EDITS:
        new_term = fields.get('term', old_term)
        vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
              if v["term"] in (old_term, new_term)]
        assert len(vs) == 1, (year, pid, old_term, len(vs))
        for field, value in fields.items():
            if vs[0][field] != value:
                changed += 1
            vs[0][field] = value
        edited.append((prompts[(year, pid)], vs[0]))
    for (year, pid), title in TITLE_EDITS.items():
        if prompts[(year, pid)]["title"] != title:
            changed += 1
        prompts[(year, pid)]["title"] = title
    # attestation recompute for edited items only
    flips = []
    for p, v in edited:
        slot_texts = [s["en"] for st in p["stances"].values()
                      for s in st.get("slots", [])]
        want = 'in_sentence' if any(
            exact_term_in(v["term"], t) for t in slot_texts) \
            else 'expansion'
        if v["usage_kind"] != want:
            flips.append((p["year"], p["id"], v["term"],
                          v["usage_kind"], want))
            v["usage_kind"] = want
    report["tab2_edits"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = changed
    report["tab2_attestation_flips"] = flips
    meta_pat = re.compile(
        r"\b(is compared with|the term|the phrase|refers to|"
        r"is called|as used here|in this essay)\b", re.I)
    meta_hits = [(p["year"], p["id"], v["term"])
                 for p in d["prompts"]
                 for v in p["tab2_vocabulary"]
                 if meta_pat.search(v["example_en"])]
    assert not meta_hits, meta_hits
    report["tab2_meta_example_hits_after"] = len(meta_hits)
    missing = [(p["year"], p["id"], v["term"])
               for p in d["prompts"]
               for v in p["tab2_vocabulary"]
               if not exact_term_in(v["term"], v["example_en"])]
    assert not missing, missing
    report["tab2_example_exact_term_missing"] = len(missing)
    att = Counter(v["usage_kind"] for p in d["prompts"]
                  for v in p["tab2_vocabulary"])
    report["tab2_attestation_after"] = dict(att)

    # --- Assembly
    records = parts = changed_parts = 0
    kinds = Counter()
    movable_before = movable_after = 0
    for p in d["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                assembly = t.get("assembly")
                old_parts = assembly if isinstance(assembly, list) \
                    else [assembly] if assembly else []
                if not old_parts:
                    continue
                records += 1
                parts += len(old_parts)
                new_parts = []
                for old in old_parts:
                    movable_before += len(old.get("movable", []))
                    new, kind = fix_part(old)
                    movable_after += len(new.get("movable", []))
                    if kind:
                        kinds[kind] += 1
                    if new != old:
                        changed_parts += 1
                    assert 3 <= len(new["chunks"]) <= 6, \
                        (p["year"], p["id"], t["slot"], new)
                    assert " ".join(c["text"]
                                    for c in new["chunks"]) \
                        == " ".join(c["text"]
                                    for c in old["chunks"]), \
                        (p["year"], p["id"], t["slot"])
                    new_parts.append(new)
                joined = " ".join(c["text"] for part in new_parts
                                  for c in part["chunks"])
                assert joined == t["example_en"], \
                    (p["year"], p["id"], t["slot"], joined)
                t["assembly"] = new_parts if isinstance(
                    assembly, list) else new_parts[0]
    # Integrator: 8645 -> 8647 parts after round31_sync
    # re-chunked the 16 EN-changed slots (de93 advantages
    # intro2/conclusion each gained a sentence: the safeguards
    # clause became its own unconditional benefit sentence).
    assert records == 8294 and parts == 8647, (records, parts)
    report["assembly_records"] = records
    report["assembly_parts"] = parts
    report["assembly_parts_changed"] = changed_parts
    report["assembly_kinds"] = dict(sorted(kinds.items()))
    report["assembly_movable_before"] = movable_before
    report["assembly_movable_after"] = movable_after
    residual = 0
    for p in d["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                assembly = t.get("assembly")
                for old in (assembly if isinstance(assembly, list)
                            else [assembly] if assembly else []):
                    _, kind = fix_part(old)
                    if kind:
                        residual += 1
    assert residual == 0, residual
    report["assembly_detector_residual"] = residual

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
