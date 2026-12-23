#!/usr/bin/env python3
"""Round-32 data-overlay + docs fixer.

Owns ONLY academic-v2.json, FIX_REPORT.md, remaining-issues.md,
integration-guide.md, qa/README.md, README.md, coverage-after.csv
(plus this script).  Idempotent set-to-value edits; safe to rerun
after the integrator syncs from source.  No source/JS/check edits,
no commit/push.  Owner confirmed 2026-12-21.

Scope:
(1) Tab2 round-26 C sample: 3 blocking (2025 de9 import verb
    stress, 2026 de109 commercial returns gloss, 2026 de84
    social practice replaced by practise social skills) and all
    67 minors from ~/workspace/.r26c/report.md.
(2) Tab1/topic round-26 A: 2025 de19 senior leaders VI (age/
    seniority, not top rank), de111 pitfall IPA meta removed,
    de12 attribution (some people argue).  Corpus scan: intro1
    verbatim equals a Tab1 paraphrase in 60 prompts / 137
    stances (round-26 B sample: 17/70); intro1 stays
    source-owned, the matching Tab1 paraphrase is rewritten
    genuinely differently in all 60.
(3) Assembly severed NP chunks: named 2026 de86 climate|change
    and 2025 de23 fertility...pregnancy|risks; corpus scan for
    modifier|single-noun-head boundaries (next chunk finite
    verb or list continuation) with a verified pair list.
    Joins byte-exact, parts below 3 chunks resplit at a
    constituent boundary, movable groups preserved by text.
(4) Docs refreshed to round-31 counts (branches 2025: 1,442;
    records 16,286; reviewFn 638; titles 97; cues 12,053/
    13,798; overlay coverage 50.93%; vocabRecords 4,405;
    cloze 5,255/variants 1,968/null 3,039; assembly 8,647
    parts, movable 3,199, alternative orders 3,140, null 0;
    UI shots 14 incl. alt-route de108), README IPA-verified
    note, integration pipeline rounds 7-31 canonical +
    gzip/cache guidance.  coverage-after.csv regenerated
    (incl. 2025 de52 round27 new routes); resolution.csv
    unchanged (1,618 Fixed).
"""
import csv
import difflib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------- Tab1
# intro1 == Tab1 paraphrase: rewrite the Tab1 side (60 prompts).
# (year, id, idx) -> (en, vi); note kept + differentiation line.
TAB1_REWRITE = {
(2025,'de1',0):("Opinion is divided on making international news a secondary-school subject: some favour it, others regard it as time wasted.",
"Ý kiến chia rẽ về việc biến tin tức quốc tế thành một môn ở trường trung học: một số người ủng hộ, số khác coi đó là lãng phí thời gian."),
(2025,'de2',0):("Traditional games, some claim, do more than modern games to develop children's abilities.",
"Trò chơi truyền thống, một số người cho rằng, giúp trẻ phát triển năng lực nhiều hơn trò chơi hiện đại."),
(2025,'de4',0):("Firms sponsor sport to publicise themselves; whether sport gains overall or suffers drawbacks from this is disputed.",
"Doanh nghiệp tài trợ thể thao để quảng bá bản thân; việc thể thao được lợi nhìn chung hay chịu bất lợi từ điều này còn gây tranh luận."),
(2025,'de7',0):("National success is commonly assessed through economic progress, yet which other factors deserve a place alongside it, and whether any outranks it, are open questions.",
"Thành công quốc gia thường được đánh giá qua tiến bộ kinh tế, nhưng yếu tố nào khác đáng đứng cạnh nó và có yếu tố nào quan trọng hơn nó hay không vẫn là câu hỏi mở."),
(2025,'de9',0):("A country, some suggest, should meet its food needs from its own production and keep imports as low as it possibly can.",
"Một quốc gia, một số người đề xuất, nên đáp ứng nhu cầu lương thực bằng sản xuất trong nước và giữ nhập khẩu ở mức thấp nhất có thể."),
(2025,'de10',0):("Undergraduates typically specialise narrowly, but universities are urged by some to broaden their studies beyond that specialism.",
"Sinh viên đại học thường chuyên sâu hẹp, nhưng một số người kêu gọi đại học mở rộng việc học của họ ra ngoài chuyên ngành đó."),
(2025,'de11',0):("Keeping every penny earned and paying the state no tax at all is what some people demand.",
"Giữ toàn bộ tiền kiếm được và không đóng thuế nào cho nhà nước là điều một số người đòi hỏi."),
(2025,'de18',0):("With information so readily available online and home study claimed to work just as well, schools are said by some to have become unnecessary.",
"Khi thông tin sẵn có trên mạng và học tại nhà được cho là hiệu quả không kém, một số người nói trường học đã trở nên không cần thiết."),
(2025,'de19',0):("Organisation leaders and directors tend to be older; whether younger people would lead better is the issue.",
"Lãnh đạo và giám đốc tổ chức có xu hướng lớn tuổi; vấn đề là người trẻ có lãnh đạo tốt hơn hay không."),
(2025,'de23',0):("Delaying a first child until later in life is now the choice of many people in certain countries; its causes and whether its benefits outweigh its drawbacks need weighing.",
"Trì hoãn sinh con đầu lòng đến giai đoạn muộn hơn trong đời nay là lựa chọn của nhiều người ở một số quốc gia; cần cân nhắc nguyên nhân và liệu lợi ích có vượt bất lợi hay không."),
(2025,'de24',0):("More people are opting for cosmetic operations to look better; why this is happening and whether it is welcome need consideration.",
"Ngày càng nhiều người chọn phẫu thuật thẩm mỹ để trông đẹp hơn; cần xem xét vì sao điều này xảy ra và liệu đó có phải xu hướng đáng hoan nghênh hay không."),
(2025,'de29',0):("Offending by children and teenagers is increasing across much of the world; its causes and suitable punishment need consideration.",
"Việc phạm tội ở trẻ em và thanh thiếu niên đang tăng ở nhiều nơi trên thế giới; cần xem xét nguyên nhân và hình phạt phù hợp."),
(2025,'de30',0):("Girls in many countries lean towards arts subjects and boys towards science; why this pattern exists and whether it should change are the questions.",
"Nữ sinh ở nhiều quốc gia nghiêng về môn nghệ thuật và nam sinh nghiêng về khoa học; câu hỏi là vì sao có xu hướng này và liệu nó có nên thay đổi hay không."),
(2025,'de41',0):("Enjoyment and entertainment for visitors, some say, should define museums, whereas others put education first as their chief purpose.",
"Sự thú vị và giải trí cho khách tham quan, một số người nói, nên định hình bảo tàng, trong khi những người khác đặt giáo dục lên đầu như mục đích chính."),
(2025,'de67',0):("Protection for all wild animals is demanded by some, while others would concentrate conservation on particular species alone.",
"Bảo vệ mọi động vật hoang dã là yêu cầu của một số người, trong khi những người khác chỉ tập trung bảo tồn vào một số loài nhất định."),
(2025,'de72',0):("Young people today often idolise media figures and sports stars, some of whom are poor role models.",
"Người trẻ ngày nay thường thần tượng nhân vật truyền thông và ngôi sao thể thao, một số trong đó là hình mẫu xấu."),
(2025,'de83',0):("Advertisements, some people insist, may entertain or irritate them without swaying what they decide to buy.",
"Quảng cáo, một số người khẳng định, có thể làm họ thích thú hoặc khó chịu mà không tác động đến quyết định mua hàng."),
(2025,'de86',1):("Full state payment of university tuition fees is what some people advocate.",
"Nhà nước trả toàn bộ học phí đại học là điều một số người ủng hộ."),
(2025,'de92',0):("Buying online keeps growing in popularity as many neighbourhood shops shut their doors.",
"Mua sắm trực tuyến cứ ngày càng phổ biến trong khi nhiều cửa hàng khu dân cư đóng cửa."),
(2025,'de95',0):("Eating well and exercising regularly are not indispensable for a long, healthy life, some maintain.",
"Ăn uống lành mạnh và tập thể dục đều đặn không phải điều không thể thiếu cho một cuộc sống dài và khỏe mạnh, một số người cho rằng vậy."),
(2025,'de96',0):("Tasks once done by people are increasingly handed over to artificial intelligence.",
"Những công việc trước đây do con người làm ngày càng được giao cho trí tuệ nhân tạo."),
(2025,'de99',0):("Living away from the family home during university study is the norm for students in some countries.",
"Sống xa nhà gia đình trong thời gian học đại học là thông lệ của sinh viên ở một số quốc gia."),
(2025,'de106',0):("Parenthood is being postponed by men and women in certain countries.",
"Việc làm cha mẹ đang bị nam và nữ ở một số quốc gia trì hoãn."),
(2025,'de112',0):("Science education, some argue, deserves a bigger share of government investment than other subjects for the sake of national development.",
"Giáo dục khoa học, một số người cho rằng, xứng đáng nhận phần đầu tư chính phủ lớn hơn các môn khác vì sự phát triển quốc gia."),
(2025,'de115',0):("Demand for food worldwide is on the rise; its causes and how the international community can secure enough supply need examination.",
"Nhu cầu lương thực trên toàn thế giới đang tăng; cần xem xét nguyên nhân và cách cộng đồng quốc tế bảo đảm nguồn cung đủ."),
(2026,'de8',1):("Which counts for more, satisfaction at work or the security of a permanent job, divides opinion.",
"Điều nào quan trọng hơn, sự hài lòng trong công việc hay sự ổn định của một công việc lâu dài, gây chia rẽ ý kiến."),
(2026,'de10',1):("Teachers, it is claimed, exert the greater influence on children's intellectual and social development once schooling starts.",
"Giáo viên, theo nhận định này, có ảnh hưởng lớn hơn đối với sự phát triển trí tuệ và xã hội của trẻ khi trẻ bắt đầu đi học."),
(2026,'de24',0):("Staging international sporting events is welcomed by some as good for the host country and condemned by others as bad for it.",
"Đăng cai sự kiện thể thao quốc tế được một số người hoan nghênh vì tốt cho nước chủ nhà và bị những người khác lên án vì có hại cho nước đó."),
(2026,'de39',0):("Traditional dress is increasingly giving way to Western-style clothing.",
"Trang phục truyền thống ngày càng nhường chỗ cho quần áo kiểu phương Tây."),
(2026,'de65',0):("Immediate action by the international community to ensure every nation reduces fossil-fuel consumption, gas and oil included, is demanded.",
"Hành động ngay của cộng đồng quốc tế để bảo đảm mọi quốc gia giảm tiêu thụ nhiên liệu hóa thạch, gồm khí đốt và dầu, là yêu cầu được đặt ra."),
(2026,'de68',0):("Waste recycling falls short of what is needed in many countries.",
"Tái chế rác thải chưa đạt mức cần thiết ở nhiều quốc gia."),
(2026,'de71',0):("Credit cards are easy to get, yet some holders cannot repay what they owe.",
"Thẻ tín dụng dễ có được, nhưng một số chủ thẻ không thể trả khoản nợ của mình."),
(2026,'de99',0):("Fashion and consumer goods, in their popularity, are said to reveal how humans copy one another.",
"Thời trang và hàng tiêu dùng, qua sự phổ biến của chúng, được cho là cho thấy con người bắt chước lẫn nhau như thế nào."),
(2026,'de100',1):("Governments should provide fare-free public transport around the clock to cut congestion, it is argued.",
"Chính phủ nên cung cấp giao thông công cộng miễn vé suốt ngày đêm để giảm ùn tắc, theo lập luận này."),
(2026,'de103',0):("Environmental protection is, for some, international cooperation's chief benefit; for others, its chief interest lies in world business.",
"Bảo vệ môi trường là, đối với một số người, lợi ích chính của hợp tác quốc tế; đối với những người khác, mối quan tâm chính của nó nằm ở kinh doanh thế giới."),
(2026,'de106',0):("Returning historical objects to their country of origin is what some people advocate.",
"Trả hiện vật lịch sử về nước xuất xứ là điều một số người ủng hộ."),
(2026,'de108',0):("Imprisonment is the standard response to crime, although better education might work more effectively.",
"Tù giam là biện pháp chuẩn đối với tội phạm, dù giáo dục tốt hơn có thể hiệu quả hơn."),
(2026,'de113',0):("Moving big companies, factories and their staff to rural areas could, it is suggested, resolve traffic and housing problems.",
"Di dời các công ty lớn, nhà máy và nhân viên của chúng về khu vực nông thôn có thể, theo đề xuất này, giải quyết vấn đề giao thông và nhà ở."),
(2026,'de116',0):("Being able to help others is, it is claimed, the most important thing about wealth.",
"Khả năng giúp đỡ người khác là, theo nhận định này, điều quan trọng nhất của sự giàu có."),
(2026,'de119',0):("Mega-cities of more than 20 million inhabitants are attracting ever larger numbers of residents.",
"Các siêu đô thị trên 20 triệu dân đang thu hút số cư dân ngày càng lớn."),
(2026,'de122',0):("Space travel is now possible, and tourism into space may emerge in years to come.",
"Du hành vũ trụ nay đã khả thi, và du lịch vào vũ trụ có thể xuất hiện trong những năm tới."),
(2026,'de123',0):("Living standards rise with economic development, even as important social values are lost.",
"Mức sống tăng cùng phát triển kinh tế, ngay cả khi những giá trị xã hội quan trọng bị mất đi."),
(2026,'de125',0):("Old age is wholly bad, some think, whereas others hold that older people live better today than in earlier times.",
"Tuổi già hoàn toàn xấu, một số người nghĩ vậy, trong khi những người khác cho rằng người cao tuổi ngày nay sống tốt hơn trước đây."),
(2026,'de127',0):("Full government payment of course fees for everyone wanting a university place is the proposal.",
"Chính phủ trả toàn bộ học phí cho mọi người muốn có một suất học đại học là đề xuất được đưa ra."),
(2026,'de128',0):("Technology is making crime easier to prevent and solve, so offending rates are likely to decline.",
"Công nghệ đang khiến việc ngăn ngừa và phá án dễ dàng hơn, vì vậy tỷ lệ phạm tội có khả năng giảm."),
(2026,'de131',0):("Preventing illness by promoting healthy lifestyles deserves public money more than treating people who are already ill, it is argued.",
"Phòng bệnh bằng cách khuyến khích lối sống lành mạnh xứng đáng nhận ngân sách công hơn điều trị người đã mắc bệnh, theo lập luận này."),
(2026,'de133',0):("Whether countries should bring in foreign films and TV programmes or make their own divides opinion.",
"Việc các quốc gia nên đưa phim và chương trình truyền hình nước ngoài vào hay tự sản xuất gây chia rẽ ý kiến."),
(2026,'de135',0):("Online courses are steadily taking over from face-to-face university teaching.",
"Khóa học trực tuyến đang dần thay thế giảng dạy trực tiếp tại đại học."),
(2026,'de136',0):("The news now plays a vital role and sways people more than it once did; why, and whether that is welcome, need consideration.",
"Tin tức nay đóng vai trò thiết yếu và tác động đến mọi người nhiều hơn trước; cần xem xét vì sao và liệu đó có phải điều đáng hoan nghênh hay không."),
(2026,'de137',0):("Identical shops and products across many countries are welcomed by some and regretted by others.",
"Cùng một cửa hàng và sản phẩm ở nhiều quốc gia được một số người hoan nghênh và những người khác lấy làm tiếc."),
(2026,'de138',0):("International news as a secondary-school subject is backed by some and rejected by others as a waste of valuable time.",
"Tin tức quốc tế như một môn ở trường trung học được một số người ủng hộ và bị những người khác bác bỏ vì lãng phí thời gian quý giá."),
(2026,'de139',0):("Children are put under too much pressure by parents to succeed; why this happens and whether it is welcome need examination.",
"Trẻ em chịu quá nhiều áp lực thành công từ cha mẹ; cần xem xét vì sao điều này xảy ra và liệu đó có phải điều đáng hoan nghênh hay không."),
(2026,'de140',0):("Preparing people to serve society, some say, is education's job; helping them realise personal ambitions is the rival view.",
"Chuẩn bị cho con người phục vụ xã hội, một số người nói, là nhiệm vụ của giáo dục; giúp họ thực hiện tham vọng cá nhân là quan điểm đối lập."),
(2026,'de143',0):("Planting trees in open city spaces matters more than building extra housing, it is claimed.",
"Trồng cây ở không gian mở trong thành phố quan trọng hơn xây thêm nhà ở, theo nhận định này."),
(2026,'de144',0):("Extremely high salaries for a few are defended by some, while others want governments to cap pay.",
"Mức lương cực cao cho một số ít người được một số người bảo vệ, trong khi những người khác muốn chính phủ đặt trần lương."),
(2026,'de148',0):("Boosting sales of things people do not genuinely need is, it is claimed, advertising's chief purpose.",
"Tăng doanh số những thứ người ta không thực sự cần là, theo nhận định này, mục đích chính của quảng cáo."),
(2026,'de149',0):("Cars are relied on by many for home, social and work needs, yet unrestricted use creates problems.",
"Ô tô được nhiều người dựa vào cho nhu cầu gia đình, xã hội và công việc, nhưng dùng xe không hạn chế tạo ra vấn đề."),
(2026,'de151',0):("Prison for every lawbreaker is demanded by some, whereas others favour alternatives such as community work for minor offenders.",
"Tù giam cho mọi người phạm luật là yêu cầu của một số người, trong khi những người khác ủng hộ hình phạt thay thế như lao động công ích cho người phạm tội nhẹ."),
(2026,'de152',0):("Most people released from prison offend again; why this happens and what can be done need examination.",
"Phần lớn người ra tù lại phạm tội; cần xem xét vì sao điều này xảy ra và có thể làm gì."),
(2026,'de153',0):("Transporting children to school should fall to governments, some say, and to parents, others insist.",
"Đưa trẻ đến trường nên thuộc trách nhiệm của chính phủ, một số người nói, và của cha mẹ, những người khác khăng khăng."),
# Integrator fold-back: round32_source2025 intro1 rewrites took
# the Tab1 paraphrase text as the new intro1 in these 16
# prompts, recreating intro1 == Tab1.  Rewrite the Tab1 side
# again, genuinely differently, attribution/degree/scope kept.
(2025,'de3',0):("Vocational skills for practical employment, it is argued, deserve a larger share of public funding than university education.",
"Kỹ năng nghề cho công việc thực tiễn, theo một ý kiến, xứng đáng nhận phần ngân sách công lớn hơn giáo dục đại học."),
(2025,'de8',0):("Parents should push children to devote a greater share of their time to studying than to physical activity, some believe.",
"Cha mẹ nên thúc trẻ dành phần thời gian lớn hơn cho việc học thay vì hoạt động thể chất, một số người tin như vậy."),
(2025,'de25',0):("University places are being contested by growing numbers of applicants in many countries; why this is occurring and whether it is positive or negative need examination.",
"Suất vào đại học đang bị tranh giành bởi số thí sinh ngày càng tăng ở nhiều quốc gia; cần xem xét vì sao điều này xảy ra và liệu đó là tích cực hay tiêu cực."),
(2025,'de26',1):("Declines in animal and plant populations across many countries call for an explanation of their causes and measures to tackle the problem.",
"Sự suy giảm quần thể động vật và thực vật ở nhiều quốc gia đòi hỏi giải thích nguyên nhân và các biện pháp giải quyết vấn đề."),
(2025,'de34',0):("Although imprisonment is the commonest response to crime in many countries, better education is said by some to reduce crime more effectively.",
"Dù hình phạt tù là cách xử lý tội phạm phổ biến nhất ở nhiều quốc gia, giáo dục tốt hơn được một số người cho là giảm tội phạm hiệu quả hơn."),
(2025,'de47',0):("An international sporting event can benefit its host country, according to some, but others warn that it may also bring harmful effects.",
"Một sự kiện thể thao quốc tế có thể mang lại lợi ích cho nước đăng cai, theo một số người, nhưng người khác cảnh báo nó cũng có thể gây tác động có hại."),
(2025,'de48',0):("Whether health and diet are matters of personal responsibility or governments must guarantee access to healthy food and ways of living divides opinion.",
"Việc sức khỏe và chế độ ăn là trách nhiệm cá nhân hay chính phủ phải bảo đảm tiếp cận thực phẩm lành mạnh và lối sống lành mạnh gây chia rẽ ý kiến."),
(2025,'de60',0):("Schools, it is argued, should not compel pupils to learn a foreign language when some lack natural language ability.",
"Trường học, theo một ý kiến, không nên ép học sinh học ngoại ngữ khi một số em thiếu năng khiếu ngôn ngữ bẩm sinh."),
(2025,'de63',0):("Children's behaviour is shaped mainly by television content, some believe, whereas others attach greater weight to viewing time.",
"Hành vi của trẻ chủ yếu được định hình bởi nội dung truyền hình, một số người tin như vậy, trong khi người khác coi trọng thời lượng xem hơn."),
(2025,'de69',0):("Punishing parents for offences committed by their children is justified, some argue, by parental responsibility for children's behaviour.",
"Phạt cha mẹ vì hành vi phạm tội của con là có cơ sở, một số người cho rằng vậy, do trách nhiệm của cha mẹ đối với hành vi của trẻ."),
(2025,'de74',0):("Ambition is viewed by some as a good quality, but how important it is and whether it is positive or negative are open questions.",
"Tham vọng được một số người coi là phẩm chất tốt, nhưng nó quan trọng đến đâu và là tích cực hay tiêu cực vẫn là câu hỏi mở."),
(2025,'de80',0):("Fresh water should be usable as people wish, some argue, while others favour strict government control over its use.",
"Nước ngọt nên được dùng theo ý muốn của người dân, một số người cho rằng vậy, trong khi người khác ủng hộ chính phủ kiểm soát nghiêm việc sử dụng."),
(2025,'de86',0):("University tuition should be paid in full by governments, in some people's view.",
"Học phí đại học nên được chính phủ trả toàn bộ, theo quan điểm của một số người."),
(2025,'de89',1):("Extra government spending should go to public transport, some think, whereas others regard more road-building as the best cure for traffic congestion.",
"Chi tiêu chính phủ tăng thêm nên dành cho giao thông công cộng, một số người nghĩ vậy, trong khi người khác coi xây thêm đường là cách chữa ùn tắc giao thông tốt nhất."),
(2025,'de104',0):("Interviews remain a basic staff-selection method in many large companies, although their reliability for deciding whom to employ is doubted by some.",
"Phỏng vấn vẫn là phương pháp tuyển chọn nhân sự cơ bản ở nhiều công ty lớn, dù độ tin cậy của nó trong việc quyết định thuê ai bị một số người nghi ngờ."),
(2025,'de105',0):("Online viewing of historical objects and art will make public museums and art galleries unnecessary, some claim.",
"Xem trực tuyến hiện vật lịch sử và nghệ thuật sẽ khiến bảo tàng và phòng trưng bày nghệ thuật công cộng trở nên không cần thiết, một số người cho rằng vậy."),
}

# ---------------------------------------------------------- Tab2
# (year, id, old_term, {field: value}); matched by old or new term.
TAB2_EDITS = [
 # blocking
 (2025,'de9','import as little as possible',{
  'ipa_br':'/ɪmˈpɔːt əz ˈlɪtl əz ˈpɒsəbl/'}),
 (2026,'de109','commercial returns',{
  'vi':'khoản thu về từ hoạt động thương mại (so với vốn bỏ ra)',
  'example_vi':'Khi khoản thu về từ hoạt động thương mại quyết định nghiên cứu nào được tài trợ, nghiên cứu vì lợi ích công có thể bị bỏ qua.'}),
 (2026,'de84','social practice',{
  'term':'practise social skills',
  'ipa_br':'/ˈpræktɪs ˈsəʊʃl skɪlz/',
  'pos':'verb phrase',
  'vi':'luyện tập kỹ năng xã hội',
  'near_synonym':'social interaction',
  'near_synonym_conditions':'Social interaction là tương tác xã hội nói chung; practise social skills nhấn luyện các kỹ năng như chia sẻ, chờ lượt, giải quyết bất đồng. Tránh social practice với nghĩa này vì social practice thường chỉ thực hành xã hội.',
  'example_en':'Through play, children practise social skills such as sharing and taking turns.',
  'example_vi':'Qua vui chơi, trẻ luyện tập kỹ năng xã hội như chia sẻ và chờ đến lượt.',
  'source_url':'https://dictionary.cambridge.org/dictionary/english/practise',
  'source_name':'Cambridge Dictionary (UK) — component/lemma headword: practise'}),
 # minors 2025
 (2025,'de4','safeguards',{
  'example_vi':'Các biện pháp bảo vệ chặt chẽ có thể hạn chế quyền kiểm soát của nhà tài trợ.'}),
 (2025,'de6','food packaging',{
  'example_vi':'Bao bì thực phẩm là một phần đáng kể của rác thải sinh hoạt.'}),
 (2025,'de6','landfill',{
  'vi':'bãi chôn lấp; việc chôn lấp rác',
  'near_synonym_conditions':'Rubbish dump khẩu ngữ; landfill là bãi chôn lấp có quản lý/kỹ thuật, và sent to landfill (không mạo từ) chỉ việc đưa rác đi chôn lấp.',
  'example_vi':'Phân loại giúp giảm lượng rác đưa đi chôn lấp.'}),
 (2025,'de32','athlete development',{
  'example_vi':'Phí quảng bá giúp tài trợ cho việc phát triển vận động viên.'}),
 (2025,'de36','online news',{
  'near_synonym_conditions':'Coverage là việc đưa tin, không phải chính bản tin.'}),
 (2025,'de36','media literacy',{
  'vi':'năng lực truyền thông',
  'example_vi':'Năng lực truyền thông giúp độc giả kiểm tra độ tin cậy của tin.'}),
 (2025,'de39','signalling',{
  'example_vi':'Ra hiệu giúp người khác dễ dự đoán hướng đi của người đi xe đạp.'}),
 (2025,'de45','public provision',{
  'example_vi':'Việc nhà nước tổ chức cung cấp dịch vụ là hợp lý khi chi phí là rào cản.'}),
 (2025,'de45','manageable journey',{
  'vi':'hành trình dễ thu xếp',
  'example_vi':'Hành trình dễ thu xếp có thể vẫn do gia đình đảm nhận.'}),
 (2025,'de50','electronic storage',{
  'near_synonym_conditions':'Không thay trực tiếp khi diễn đạt lại đề: digital storage nhấn dữ liệu dạng số; electronic storage nhấn lưu trữ bằng thiết bị điện tử. Trong ngữ cảnh sách/văn bản hai cụm gần như thay nhau được, nhưng đề dùng stored electronically nên giữ electronic storage khi diễn đạt lại đề.'}),
 (2025,'de57','environmental problem',{
  'example_vi':'Một vấn đề môi trường có thể vượt qua biên giới quốc gia.'}),
 (2025,'de57','emissions target',{
  'vi':'mục tiêu giảm phát thải',
  'example_vi':'Các nước có thể cùng đặt một mục tiêu giảm phát thải.'}),
 (2025,'de62','adoption',{
  'example_vi':'Chi phí đưa ngôn ngữ mới vào sử dụng và giảng dạy có thể lớn hơn lợi ích.'}),
 (2025,'de65','self-esteem',{
  'vi':'lòng tự trọng',
  'near_synonym_conditions':'Self-confidence là tự tin vào khả năng; self-esteem là lòng tự trọng, cảm nhận về giá trị của bản thân.',
  'example_vi':'Sự nghiệp thỏa mãn giúp xây dựng lòng tự trọng.'}),
 (2025,'de65','well-being',{
  'example_en':'Balancing work with rest supports well-being.',
  'example_vi':'Cân bằng công việc với nghỉ ngơi hỗ trợ sức khỏe và hạnh phúc tổng thể.'}),
 (2025,'de74','transparent',{
  'example_en':'Ambition is healthier when promotion criteria remain transparent.',
  'example_vi':'Tham vọng lành mạnh hơn khi tiêu chí thăng tiến minh bạch.'}),
 (2025,'de75','class size',{
  'example_vi':'Sĩ số lớp hầu như không tạo khác biệt.'}),
 (2025,'de79','compact city',{
  'vi':'thành phố nén (mật độ cao, khoảng cách ngắn)',
  'near_synonym_conditions':'Dense nhấn mật độ dân; compact nhấn khoảng cách ngắn, bố cục gọn — không phải thành phố nhỏ.',
  'example_vi':'Thành phố nén phù hợp với đi bộ và đạp xe.'}),
 (2025,'de79','secure parking',{
  'vi':'chỗ đỗ xe an toàn, chống trộm',
  'example_vi':'Chỗ đỗ xe an toàn, chống trộm khuyến khích người ta đạp xe tới ga.'}),
 (2025,'de88','disappear',{
  'near_synonym_conditions':'Become rare yếu hơn hẳn disappear: còn tồn tại nhưng hiếm.'}),
 (2025,'de92','competitive prices',{
  'example_vi':'Người bán hàng trực tuyến thường đưa ra giá cạnh tranh.'}),
 (2025,'de92','high-street shops',{
  'example_vi':'Khi cửa hàng trên phố mua sắm chính biến mất, trung tâm mất lượng khách qua lại.'}),
 (2025,'de96','job displacement',{
  'vi':'sự thay thế lao động (dẫn tới mất việc)',
  'example_vi':'Sự thay thế lao động có thể diễn ra nhanh hơn quá trình đào tạo lại.'}),
 (2025,'de100','urban living conditions',{
  'near_synonym_conditions':'Living standards in cities chỉ mức sống vật chất; urban living conditions còn gồm chất lượng nhà ở, an toàn, ô nhiễm và dịch vụ.'}),
 (2025,'de110','urban populations',{'vi':'dân số đô thị'}),
 (2025,'de110','compact urban living',{
  'vi':'sống đô thị nén, gọn',
  'example_en':'Compact urban living can keep shops and public transport within easy reach.',
  'example_vi':'Sống đô thị nén, gọn có thể giúp cửa hàng và giao thông công cộng luôn trong tầm với.'}),
 (2025,'de111','caring duties',{
  'example_vi':'Trách nhiệm chăm sóc tranh giành thời gian với giờ làm việc dài.'}),
 (2025,'de111','compressed workweeks',{
  'vi':'tuần làm việc dồn giờ',
  'example_vi':'Tuần làm việc dồn giờ có thể giải phóng một ngày trong tuần cho gia đình.'}),
 (2025,'de113','health promotion',{
  'near_synonym_conditions':'Không thay trực tiếp: health promotion là nâng cao sức khỏe cộng đồng nói chung (chính sách, môi trường sống, lối sống); promoting a healthy lifestyle hẹp hơn, chỉ khuyến khích lối sống. Sàng lọc/tiêm chủng thuộc phòng bệnh, không tự động là health promotion.',
  'example_en':'Health promotion works through supportive environments as well as lifestyle programmes.',
  'example_vi':'Nâng cao sức khỏe cộng đồng tác động qua môi trường hỗ trợ cũng như các chương trình lối sống.'}),
 # minors 2026
 (2026,'de2','specialist staff',{
  'example_vi':'Yêu cầu cố định có thể chiếm thời lượng của một môn cần cho việc học tiếp, trong khi trường thiếu đội ngũ chuyên môn hoặc không gian phòng vẽ/xưởng thực hành khó đưa ra phản hồi hữu ích.'}),
 (2026,'de4','legal competence',{
  'example_vi':'Phải thừa nhận rằng bằng cấp vẫn quan trọng hơn trong một số nghề vì chứng nhận kiến thức thiết yếu và đủ điều kiện pháp lý để hành nghề.'}),
 (2026,'de4','incoming team',{
  'example_en':'The incoming team relies on clear communication from colleagues finishing their shift.',
  'example_vi':'Đội tiếp nhận ca dựa vào trao đổi rõ ràng từ đồng nghiệp sắp hết ca.'}),
 (2026,'de4','outgoing shift',{
  'example_en':'The outgoing shift must communicate every unfinished task clearly before leaving.',
  'example_vi':'Ca sắp kết thúc phải trao đổi rõ mọi công việc chưa xong trước khi rời đi.'}),
 (2026,'de8','dependants',{
  'example_vi':'Người lao động có người phụ thuộc có thể coi trọng ổn định việc làm hơn thăng tiến.'}),
 (2026,'de8','greater weight',{
  'vi':'tầm quan trọng lớn hơn (nghĩa bóng)',
  'example_vi':'Sự hài lòng trong công việc có thể quan trọng hơn lương đối với một số người lao động.'}),
 (2026,'de15','discouraged',{
  'pos':'past participle (passive adjective)',
  'example_vi':'Chuyến bay ngắn không nên được khuyến khích khi tàu nhanh phục vụ cùng hành trình.'}),
 (2026,'de17','international relations',{
  'near_synonym_conditions':'Ties hẹp hơn relations: mối liên hệ cụ thể giữa các nước.'}),
 (2026,'de24','additional tourism',{
  'example_en':'Additional tourism must be demonstrated with evidence, not assumed.',
  'example_vi':'Lượng khách du lịch tăng thêm phải được chứng minh bằng bằng chứng, không thể giả định.'}),
 (2026,'de27','burden',{'pos':'verb','vi':'chất gánh nặng lên'}),
 (2026,'de35','career aspirations',{
  'example_en':'Career aspirations should be tested against real entry requirements.',
  'example_vi':'Nguyện vọng nghề nghiệp nên được đối chiếu với yêu cầu đầu vào thực tế.'}),
 (2026,'de36','entry-level',{
  'example_en':'Applicants for entry-level vacancies may need references.',
  'example_vi':'Ứng viên cho vị trí đầu vào có thể cần thư giới thiệu.'}),
 (2026,'de36','apprenticeship',{
  'example_en':'Completing an apprenticeship demonstrates ability to do the job.',
  'example_vi':'Hoàn thành chương trình học nghề chứng minh năng lực làm việc.'}),
 (2026,'de47','passive attention',{
  'near_synonym_conditions':'Passive listening chỉ là nghe thụ động; passive attention rộng hơn: tiếp nhận mà không tham gia. Đối lập là active learning, khi học sinh làm, trả lời và áp dụng.'}),
 (2026,'de47','learning environment',{
  'example_en':'Schools should improve the learning environment.',
  'example_vi':'Nhà trường nên cải thiện môi trường học tập.'}),
 (2026,'de49','informed consent',{
  'near_synonym_conditions':'Informed agreement gần nghĩa; informed consent nhấn đồng ý sau khi đã hiểu đầy đủ rủi ro và lựa chọn, là thuật ngữ chuẩn trong y tế/thể thao mạo hiểm.'}),
 (2026,'de52','absorb a cost',{
  'example_en':'Parents may struggle to absorb a cost such as higher childcare fees.',
  'example_vi':'Cha mẹ có thể chật vật gánh một chi phí như phí chăm sóc trẻ tăng cao.'}),
 (2026,'de57','look up to',{
  'example_vi':'Trẻ em ngưỡng mộ và kính trọng vận động viên luyện tập chăm chỉ và cư xử tốt.'}),
 (2026,'de57','take cues from',{
  'vi':'học theo tín hiệu/phản ứng của ai',
  'example_vi':'Người hâm mộ có thể học theo phản ứng của công chúng.'}),
 (2026,'de59','precise task',{
  'example_vi':'Robot có thể thực hiện nhiệm vụ đòi hỏi độ chính xác cao.'}),
 (2026,'de60','species',{'pos':'noun [C] (plural: species)'}),
 (2026,'de64','physical activity',{
  'near_synonym_conditions':'Không thay thế trực tiếp: exercise hẹp hơn (tập luyện có chủ đích); physical activity gồm đi bộ, chơi, lao động. Bodily exercise là cách nói cũ, ít dùng; physical activity là cụm chuẩn hiện nay.'}),
 (2026,'de69','recruit',{
  'example_vi':'Khoản trả thêm có thể giúp tuyển người cho vai trò đòi hỏi cao.'}),
 (2026,'de84','modelled',{
  'pos':'past participle','vi':'được thể hiện làm mẫu'}),
 (2026,'de85','relocate buildings',{
  'term':'relocate residents',
  'ipa_br':'/ˌriːləʊˈkeɪt ˈrezɪdənts/',
  'vi':'di dời cư dân',
  'near_synonym':'move residents',
  'near_synonym_conditions':'Move residents thường ngày hơn; relocate trang trọng, dùng trong quy hoạch cho người/hoạt động, không dùng cho tòa nhà.',
  'example_en':'The town may have to relocate residents away from the shore.',
  'example_vi':'Thị trấn có thể phải di dời cư dân ra xa bờ biển.'}),
 (2026,'de93','digital storage',{
  'example_en':"Digital storage makes it faster to verify a customer's identity.",
  'example_vi':'Lưu trữ số giúp xác minh danh tính khách hàng nhanh hơn.'}),
 (2026,'de93','retrieve records',{
  'example_en':'Staff retrieve records when a customer asks for them.',
  'example_vi':'Nhân viên truy xuất hồ sơ khi khách hàng yêu cầu.'}),
 (2026,'de103','dispute resolution',{
  'example_en':'Predictable dispute resolution encourages firms to invest.',
  'example_vi':'Cơ chế giải quyết tranh chấp có thể dự đoán được khuyến khích doanh nghiệp đầu tư.'}),
 (2026,'de105','signs of ageing',{'pos':'noun phrase [pl.]'}),
 (2026,'de108','address crime',{
  'vi':'giải quyết vấn đề tội phạm',
  'example_vi':'Giáo dục có thể giải quyết vấn đề tội phạm hiệu quả hơn.'}),
 (2026,'de108','deterring crime',{
  'vi':'ngăn người phạm tội bằng răn đe',
  'near_synonym_conditions':'Không thay trực tiếp: crime prevention gồm cả giảm cơ hội và phục hồi; deterring crime chỉ ngăn người phạm tội bằng đe dọa hình phạt.',
  'example_vi':'Tù giam đóng vai trò ngăn người phạm tội bằng răn đe.'}),
 (2026,'de113','regional towns',{
  'vi':'các thị trấn trung tâm vùng',
  'example_vi':'Việc làm tăng ở các thị trấn trung tâm vùng.'}),
 (2026,'de115','disposable income',{
  'vi':'thu nhập khả dụng (sau thuế và khoản đóng bắt buộc)',
  'example_vi':'Thu nhập khả dụng nhiều hơn khiến chuyến đi vừa túi tiền.'}),
 (2026,'de118','low-rise layouts',{
  'example_vi':'Bố cục thấp tầng giúp cư dân dễ tiếp cận không gian ngoài trời.'}),
 (2026,'de125','accessible calls',{
  'term':'easy-to-use phone calls',
  'ipa_br':'/ˈiːzi tə juːz fəʊn kɔːlz/',
  'vi':'cuộc gọi điện thoại dễ sử dụng',
  'near_synonym':'accessible calls',
  'near_synonym_conditions':'Accessible calls là cách nói gọn; easy-to-use phone calls rõ nghĩa hơn cho người học, gồm cả thiết kế hỗ trợ người khuyết tật.',
  'example_en':'Help with ordinary tasks may preserve independence at home, while easy-to-use phone calls can help people maintain family relationships despite distance.',
  'example_vi':'Sự giúp đỡ với việc thường ngày có thể giữ được sự độc lập tại nhà, trong khi cuộc gọi điện thoại dễ sử dụng có thể giúp họ duy trì quan hệ gia đình bất chấp khoảng cách.'}),
 (2026,'de125','earlier generations',{
  'example_vi':'Những người ủng hộ quan điểm tích cực hơn chỉ ra sự giúp đỡ thiết thực và các lựa chọn liên lạc có thể khiến cuộc sống hằng ngày của người cao tuổi ngày nay dễ dàng hơn cuộc sống của các thế hệ trước.'}),
 (2026,'de152','continuity after custody',{
  'example_vi':'Tính liên tục sau giam giữ là thiết yếu.'}),
 (2026,'de154','widespread use',{
  'example_en':'Widespread use of cars can slow buses.',
  'example_vi':'Việc sử dụng ô tô rộng rãi có thể làm chậm xe buýt.'}),
]

# ---------------------------------------------------------- assembly
def words(t):
    return re.findall(r"[A-Za-z’'-]+", t)

# Verified modifier|single-noun-head severed pairs (scan: right
# chunk one word, left chunk multiword ending in the modifier,
# next chunk a finite verb or list continuation).  Subject|verb
# pairs (development|needs etc.) are deliberately excluded.
NP_PAIRS = {tuple(x.split('|')) for x in """
climate|change pregnancy|risks university|graduates
documented|signal transmitted|signal those|exchanges
access|rules infected|wound next|shift active|play annual|pay
bus|stop food|waste service|design athletics|meet water|use
tactile|experience scientific|research regular|exercise
resource|limits science|graduates planned|purchases
traffic-calming|measures executive|rewards executive|pay
junction|design bulk-buying|costs tuition|costs central|rents
requiring|return
""".split()}

def boundaries(chunks):
    bs = set()
    texts = [c['text'] for c in chunks]
    for i in range(1, len(texts)):
        lw, rw = words(texts[i-1]), words(texts[i])
        if len(rw) == 1 and len(lw) > 1 and \
                (lw[-1].lower(), rw[0].lower()) in NP_PAIRS:
            bs.add(i)
    return bs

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
        order = sorted(range(len(chunks)),
                       key=lambda i: -len(words(chunks[i]['text'])))
        for idx in order:
            t = chunks[idx]['text']
            pats = [
                # fronted adjunct ending with comma | main clause
                (r'^(.+?,) ((?:printed|a work|many consumers|'
                 r'selective|while|governments) .+)$',
                 chunks[idx]['role'], 'main_clause'),
                # subject NP | finite verb phrase
                (r'^(.+?) ((?:is|are|was|were|could|can|may|'
                 r'might|will|would|transcend|outweigh|change|'
                 r'create|creates|provide|provides|expose|exposes|'
                 r'accelerate|rely|offer|offers) '
                 r'.+)$', 'subject_np', 'verb_phrase'),
                # verb phrase | PP adjunct
                (r'^(.+? \w+) ((?:in|on|for|with|from|into|to|during) '
                 r'.+)$', chunks[idx]['role'], 'complement'),
                # comma boundary
                (r'^(.+?,) (.+)$', chunks[idx]['role'],
                 'complement'),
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
    if spec and re.match(r'by\s+[a-z]+ing\b', spec[0][0], re.I) \
            and spec[0][0].rstrip().endswith(',') \
            and ids[0] not in movable_ids:
        movable_ids.add(ids[0])
        movable.append({'ids': [ids[0]], 'variants': {ids[0]: {
            'initial': spec[0][0],
            'final': ', ' + spec[0][0][0].lower()
                     + spec[0][0][1:].rstrip().rstrip(',')}}})
    fixed = [x for x in ids if x not in movable_ids]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    by = defaultdict(list)
    for i, (text, _) in enumerate(spec):
        by[text.lower().rstrip('.,')].append(ids[i])
    equivalent = [g for g in by.values() if len(g) > 1]
    return {'chunks': [{'id': ids[i], 'role': r, 'text': t}
                       for i, (t, r) in enumerate(spec)],
            'precedence': precedence, 'movable': movable,
            'equivalent': equivalent}

BY_MOVABLE_SENTENCES = {
 "By removing digital distractions and providing a tactile "
 "experience, printed books create a focused and immersive "
 "reading environment.",
 "By reproducing a central job task under shared time and "
 "resource limits, a work sample exposes the choices that "
 "shape performance.",
}
EXPLICIT = {
 # by-gerund cannot trail after the rather-than clause, so
 # keep it fronted as two constituent chunks (NP intact).
 "By directing limited funds towards scientific research, "
 "governments can concentrate scarce money on work with a "
 "comparatively large and measurable public return, rather "
 "than spreading it so thinly that urgent studies cannot be "
 "completed.":
  [("By directing limited funds", "adverbial"),
   ("towards scientific research,", "prepositional_phrase"),
   ("governments can concentrate scarce money on work with a "
    "comparatively large and measurable public return,",
    "main_clause"),
   ("rather than spreading it so thinly that urgent studies "
    "cannot be completed.", "complement")],
}

def fix_part(old):
    joined0 = ' '.join(c['text'] for c in old['chunks'])
    if joined0 in EXPLICIT:
        spec = EXPLICIT[joined0]
        if [(c['text'], c['role']) for c in old['chunks']] == spec \
                and not old.get('movable'):
            return old, None
        return rebuild(old, spec), 'explicit'
    bs = boundaries(old['chunks'])
    if not bs:
        joined = ' '.join(c['text'] for c in old['chunks'])
        movable_ids = {i for g in old.get('movable', [])
                       for i in g.get('ids', [])}
        if joined in BY_MOVABLE_SENTENCES \
                and old['chunks'][0]['id'] not in movable_ids:
            spec = [(c['text'], c['role'])
                    for c in old['chunks']]
            return rebuild(old, spec), 'by_movable'
        return old, None
    merged = resplit(merge_chunks(old['chunks'], bs))
    spec = [(c['text'], c['role']) for c in merged]
    return rebuild(old, spec), 'np_severed'

# ---------------------------------------------------------- docs
def sub_block(text, start_pat, end_pat, new_block):
    """Replace text[start:end] (end heading kept) with new_block."""
    m1 = re.search(start_pat, text, re.M)
    if not m1:
        return text, False
    m2 = re.search(end_pat, text[m1.start():], re.M)
    if not m2:
        return text, False
    end = m1.start() + m2.start()
    return text[:m1.start()] + new_block + text[end:], True

def reps(text, pairs, label):
    n = 0
    for old, new in pairs:
        if new in text:
            continue
        if old in text:
            text = text.replace(old, new)
            n += 1
        else:
            raise AssertionError(f'{label}: neither old nor new: '
                                 f'{old[:80]!r}')
    return text, n

COUNTS_LINE = (
    "2025: 115 topics / 289 profiles / 1,442 branches; 2026: 155 / "
    "339 / 1,380; classifier 16,286 records, unknownFn 0, reviewFn "
    "647, titles 97; cues 2025: 12,035, 2026: 13,756 (invalid 0); "
    "overlay 270 topics / 630 stances / 8,294 records, coverage "
    "50.93%, vocabRecords 4,446; cloze 5,255 (variants 1,974, "
    "null 3,039); assembly 8,647 sentence parts (movable 3,202, "
    "alternative orders 3,137, null 0); tab2 attestation "
    "2,568 in_sentence / 672 expansion")

def update_docs():
    changed = {}

    # README.md
    p = ROOT / 'README.md'
    t = re.sub(r'(- `academic-v2\.json` là lớp overlay[^\n]*\n)+',
               r'\1', p.read_text(encoding='utf-8'))
    t, n = reps(t, [
        ("|2025|115|289|1440|", "|2025|115|289|1442|"),
        ("IPA tạo tự động bằng eSpeak NG, cần kiểm chứng.",
         "IPA đã được kiểm chứng theo từ điển (Cambridge UK / "
         "Oxford BrE; xem `ipa-sources.csv` và "
         "`ipa-verification-evidence.csv`), không còn là bản "
         "eSpeak NG chưa kiểm chứng."),
        ("- `node check.js` kiểm tra số lượng và cấu trúc cơ bản. "
         "Chất lượng học thuật cần người đọc thẩm định.",
         "- `academic-v2.json` là lớp overlay bốn tab (paraphrase, "
         "từ vựng, cấu trúc câu gồm cloze/assembly, liên kết lập "
         "luận) cho 270 đề / 630 lập trường; xem "
         "`integration-guide.md`.\n"
         "- `node check.js` kiểm tra số lượng và cấu trúc cơ bản. "
         "Chất lượng học thuật cần người đọc thẩm định."),
    ], 'README')
    p.write_text(t, encoding='utf-8'); changed['README.md'] = n

    # qa/README.md
    p = ROOT / 'qa' / 'README.md'
    t = p.read_text(encoding='utf-8')
    t, n = reps(t, [
        ("4 tab × {390, 1440}px + tab 3 exercise sau khi thử × "
         "{390, 1440}px + đổi stance/route × {390, 1440}px + "
         "stress de57 (tiêu đề dài nhất 2025) ở 390px.",
         "4 tab × {390, 1440}px + tab 3 exercise sau khi thử × "
         "{390, 1440}px + đổi stance/route × {390, 1440}px + "
         "stress de57 (tiêu đề dài nhất 2025) ở 390px + "
         "alt-route pairing guidance 2026 de108 ở 390px "
         "(`390-de108-pairing-guidance.png`) = 14 ảnh."),
        ("exit 0, 13/13 ảnh đã chụp lại (refresh)",
         "exit 0, 14/14 ảnh đã chụp lại (refresh)"),
    ], 'qa/README')
    t, ok = sub_block(
        t, r"^- Cloze \+ assembly đã có dữ liệu overlay",
        r"^- Vòng fresh-sample",
        "- Cloze + assembly đã có dữ liệu overlay (`node check.js` "
        "exit 0 ở vòng 32: " + COUNTS_LINE + "; systemic/"
        "re-sample/JS-derived/frame-assembly/route-label guards "
        "đều 0) và được kiểm tương tác ở cả 2 bề rộng: đáp án/câu "
        "minh họa ẩn (nút disabled) trước lần thử đầu, hướng dẫn "
        "nhớ lại chính xác câu mẫu hiển thị, feedback sai \"Chưa "
        "khớp câu mẫu\"/đúng, biến thể `contend`/`maintain` cho "
        "`argue` được nhận, ghép câu kiểm tra + làm lại reset. "
        "Ảnh alt-route de108 kiểm hướng dẫn ghép cặp (pairing "
        "guidance) khi chọn nhánh thay thế. Chi tiết máy đọc ở "
        "`exercise` trong `ui-qa-report.json`.\n")
    assert ok, 'qa/README cloze block'
    p.write_text(t, encoding='utf-8'); changed['qa/README.md'] = n + 1

    # integration-guide.md
    p = ROOT / 'integration-guide.md'
    t = p.read_text(encoding='utf-8')
    t, ok = sub_block(
        t, r"^Render-time derivation",
        r"^## Re-running the merge",
        "Render-time derivation (`language-lab.js`, guarded by "
        "`check.js` JS-derived guards, all 0): tab 3 frame slot "
        "types are derived from the pattern + model sentence "
        "(because = clause, because of restored, content "
        "placeholders not typed as noun phrases, no double "
        "prepositions); tab 4 `relationToPrev` is derived from "
        "stance structure (intro2 = stance_forecast, discuss "
        "b1s1 = concession, b2s1 = weighing); tab 2 "
        "`substitutable_in_context` is only claimed with a safe "
        "article-correct substitution test from the actual "
        "example; ideas duplicating the Vietnamese translation "
        "and empty pitfall lines are not rendered; cloze answers "
        "stay masked inside assembly pieces/preview until the "
        "first attempt. Current counts (round 32, `node "
        "check.js` exit 0): " + COUNTS_LINE + "; systemic/"
        "re-sample/JS-derived/frame-assembly/route-label guards "
        "all 0. UI QA (`node qa/ui-qa.mjs` exit 0, 14 shots at "
        "390/1440 px incl. alt-route de108 pairing guidance, no "
        "overflow, console clean; see `qa/README.md`).\n\n")
    assert ok, 'integration counts block'
    t, ok = sub_block(
        t, r"^## Re-running the merge",
        r"^## Integrating into production",
        "## Re-running the merge / canonical pipeline (rounds 7–32)\n\n"
        "The canonical pipeline is the ordered fix-round sequence, "
        "not `fix/merge.py` alone: base merge (`fix/merge.py`, "
        "`fix/cloze_assembly.py`, `fix/resolution.py`) then rounds "
        "7–32 in numeric order — content/vocab rounds 7–22 "
        "(`fix/round7_*.py` … `fix/round22_blocking.py`), then "
        "the source/overlay/sync triples rounds 23–32 "
        "(`fix/round23_source.py`, `fix/round23_overlay.py`, "
        "`fix/round23_sync.py`, …, `fix/round31_source2025.py`, "
        "`fix/round31_source2026.py`, `fix/round31_overlay.py`, "
        "`fix/round31_sync.py`, `fix/round32_source2025.py`, "
        "`fix/round32_source2026.py`, `fix/round32_sync.py`, "
        "`fix/round32_overlay.py`), with `node check.js` exit 0 "
        "as the gate after each round. Each round "
        "script is idempotent (set-to-value / detector-merge); "
        "re-running a later round after an earlier sync is safe, "
        "but do not hand-edit merged JSON and then re-run "
        "expecting edits to survive — edit fragments, systemic "
        "rules, or the owning round script and re-run in order.\n\n"
        "```sh\n"
        "python3 fix/merge.py        # base: 2025/2026/handwriting/lab-topics/academic-v2\n"
        "python3 fix/cloze_assembly.py\n"
        "python3 fix/resolution.py   # resolution/coverage-after/ipa-sources\n"
        "# then rounds 7..32 in order, node check.js after each\n"
        "node check.js\n"
        "```\n\n"
        "Serving note: `academic-v2.json` is ~27 MB raw and "
        "~2.8 MB gzipped; serve it with gzip/brotli "
        "Content-Encoding and a long-lived immutable cache "
        "header keyed by a content hash/version in the URL "
        "(e.g. `academic-v2.<hash>.json`), so learners download "
        "it once per release, not per session. Do not rely on "
        "uncompressed transfer or `no-cache` revalidation of the "
        "full overlay.\n\n")
    assert ok, 'integration pipeline block'
    t, n = reps(t, [
        ("(4,431 `issue` coverage rows outside the 60 reviewed "
         "units)",
         "(4,437 `issue` coverage rows outside the 60 reviewed "
         "units; 16,320 rows total incl. the 2025 de52 round27 "
         "routes)"),
    ], 'integration')
    p.write_text(t, encoding='utf-8')
    changed['integration-guide.md'] = n + 2

    # remaining-issues.md
    p = ROOT / 'remaining-issues.md'
    t = p.read_text(encoding='utf-8')
    t, ok = sub_block(
        t, r"^Status at the (latest|round-31|round-32)",
        r"^## 1\. IPA",
        "Status at the round-32 counts "
        "(2026-12-21) on `fix/language-lab-academic-v2`: `node "
        "check.js` exit 0 (" + COUNTS_LINE + "; systemic/"
        "re-sample/JS-derived/frame-assembly/route-label guards "
        "all 0), resolution **1,618 Fixed / 0 Pending / 0 "
        "Rejected** (unchanged). Pushed to the PR #1 branch; "
        "not merged/deployed. "
        "All 1,618 audit findings are Fixed. Items below are "
        "residual risks outside the finding set, recorded "
        "honestly for the release decision.\n\n")
    assert ok, 'remaining header'
    t, n = reps(t, [
        ("and `coverage-after.csv` still shows 4,431 `issue` rows "
         "for them\n(16,312 rows total, 11,881 `pass`).",
         "and `coverage-after.csv` still shows 4,437 `issue` rows "
         "for them\n(16,320 rows total, 11,883 `pass`, incl. the "
         "2025 de52 round27 routes)."),
        ("- Cloze: 5,255 records; 1,968 accept a "
         "context-whitelisted",
         "- Cloze: 5,255 records; 1,974 accept a "
         "context-whitelisted"),
        ("`cloze: null` (2,878)",
         "`cloze: null` (3,039)"),
        ("- Assembly: 8,294 records / 8,647 sentence parts; 3,199 "
         "sentence parts\n  declare a movable frontable "
         "subordinate/adverbial chunk and 3,140\n  accept "
         "alternative orders",
         "- Assembly: 8,294 records / 8,647 sentence parts; 3,202 "
         "sentence parts\n  declare a movable frontable "
         "subordinate/adverbial chunk and 3,137\n  accept "
         "alternative orders"),
        ("1 record is explicit\n  `assembly: null` + reason.",
         "0 records are explicit\n  `assembly: null`."),
        ("`node qa/ui-qa.mjs` exit 0, 13 refreshed screenshots +",
         "`node qa/ui-qa.mjs` exit 0, 14 refreshed screenshots "
         "(incl. alt-route de108 pairing guidance) +"),
        ("- Classifier flags 638 records `needsReview`",
         "- Classifier flags 647 records `needsReview`"),
    ], 'remaining')
    p.write_text(t, encoding='utf-8')
    changed['remaining-issues.md'] = n + 1

    # FIX_REPORT.md
    p = ROOT / 'FIX_REPORT.md'
    t = p.read_text(encoding='utf-8')
    t, ok = sub_block(
        t, r"^## Current status",
        r"^## What was merged",
        "## Current status (round-32 counts, "
        "refresh, 2026-12-21)\n\n"
        "- `resolution.csv`: **1,618 Fixed / 0 Pending / 0 "
        "Rejected** (P0 20, P1 883, P2 715 — all Fixed), "
        "unchanged by round 32. No pending set remains.\n"
        "- `node check.js` exit 0 at round 32: " + COUNTS_LINE +
        "; systemic, re-sample, JS-derived, frame/assembly and "
        "route-label guards all 0.\n"
        "- `coverage-after.csv`: 16,320 rows, 11,883 `pass`, "
        "4,437 `issue` — regenerated in round 32 incl. the 2025 "
        "de52 round27 routes; the `issue` rows are the "
        "alternative-route systemic residual, not pending audit "
        "findings.\n"
        "- `ipa-sources.csv`: 270 entries — 237 "
        "verified-dictionary, 1 verified phrase-entry, 32 "
        "composed from verified parts, 0 pending.\n"
        "- Round 32 (JS discourse guards; source2025 intro/"
        "degree + strict cues; source2026 de51 differentiated "
        "+ alt strict cues; overlay tab2 70 / tab1 76 / "
        "assembly severed-NP; integrator sync 218 EN-changed "
        "slots, cloze restored 19, de51/de127 stance labels): "
        "docs refreshed to the counts above, UI shots 14 incl. "
        "alt-route de108.\n"
        "- Sections below are the chronological record; where "
        "an older section gives then-current counts, the current "
        "status above supersedes it.\n\n")
    assert ok, 'fix_report current'
    t, ok = sub_block(
        t, r"^## Check output \((current|round 31|round 32)",
        r"^`check\.js` fails",
        "## Check output (round 32, `node check.js`, exit 0)\n\n"
        "Counts: " + COUNTS_LINE + ". All guard classes "
        "(systemic, re-sample, JS-derived, frame/assembly, "
        "route-label, round23/24/31/32 guards) report 0 failures; "
        "full machine output is reproduced by running "
        "`node check.js`.\n\n")
    assert ok, 'fix_report check block'
    t, n = reps(t, [
        ("`coverage-after.csv`: 16,312 rows (year/topic/stance/"
         "section/route/tab),\n11,881 `pass`, 4,431 `issue` "
         "(alternative routes outside the 60 reviewed\nunits: "
         "vocab/structure/linking are systemic-only — residual "
         "risk, not\npending findings).",
         "`coverage-after.csv`: 16,320 rows (year/topic/stance/"
         "section/route/tab),\n11,883 `pass`, 4,437 `issue` "
         "(alternative routes outside the 60 reviewed\nunits: "
         "vocab/structure/linking are systemic-only — residual "
         "risk, not\npending findings; regenerated round 32 "
         "incl. 2025 de52 round27 routes)."),
        ("  (4,431 `issue` coverage rows); see the residual "
         "section at the end.",
         "  (4,437 `issue` coverage rows); see the residual "
         "section at the end."),
        ("- UI QA at 390/1440 px was re-run 2026-12-21 on the "
         "current\n  data/code (`node qa/ui-qa.mjs` exit 0, 13 "
         "refreshed shots +\n  `qa/ui-qa-report.json`, no "
         "horizontal overflow, console clean,\n  tab-3 exercise "
         "OK at both widths); real user-browser/HTTP serving\n  "
         "remains unverified",
         "- UI QA at 390/1440 px was re-run 2026-12-21 on the "
         "current\n  data/code (`node qa/ui-qa.mjs` exit 0, 14 "
         "refreshed shots incl.\n  alt-route de108 pairing "
         "guidance + `qa/ui-qa-report.json`, no\n  horizontal "
         "overflow, console clean, tab-3 exercise OK at both\n  "
         "widths); real user-browser/HTTP serving remains "
         "unverified"),
        ("`coverage-after.csv` still shows 4,431 `issue` rows for "
         "them\n(vocab/structure/linking systemic-only).",
         "`coverage-after.csv` still shows 4,437 `issue` rows for "
         "them\n(vocab/structure/linking systemic-only)."),
        ("(current 5,416 / 2,025)",
         "(round-31: 5,255 / 1,968)"),
        ("(variants 2,052, null 2,892; current 5,416/2,025/2,878)",
         "(variants 2,052, null 2,892; round-31: "
         "5,255/1,968/3,039)"),
        ("Current exercise\n  counts: cloze 5,416 (variants "
         "2,025, null 2,878), assembly 8,556\n  parts (movable "
         "2,547, alternative orders 2,545, null 1).",
         "Exercise counts at round 31:\n  cloze 5,255 (variants "
         "1,968, null 3,039), assembly 8,647\n  parts (movable "
         "3,199, alternative orders 3,140, null 0)."),
    ], 'fix_report')
    p.write_text(t, encoding='utf-8')
    changed['FIX_REPORT.md'] = n + 2
    return changed

def regen_coverage(academic):
    base = {y: json.loads((ROOT / f"{y}.json").read_text(
        encoding="utf-8")) for y in ("2025", "2026")}
    alt = set()
    for name in ("alt-route-editorial-keys.json",
                 "new-stance-editorial-keys.json"):
        f = ROOT / "fix" / name
        if f.exists():
            alt |= set(json.loads(f.read_text(encoding="utf-8")))
    alt_units = {tuple(k.split("/")[:5]) for k in alt}

    def rep_route(year, tid, sid, section):
        try:
            routes = base[year][tid]["stances"][sid][section]
        except Exception:
            return None
        return "primary" if "primary" in routes else next(iter(routes))

    cov = []
    for p in academic["prompts"]:
        year, tid = str(p["year"]), p["id"]
        for sid, sv in p["stances"].items():
            if sid.startswith("guided"):
                for tab in ("paraphrase", "vocab", "structure",
                            "linking"):
                    cov.append([year, tid, sid, "all", "sample",
                                tab, "editorial-guided+overlay",
                                "pass"])
                continue
            st = base[year][tid]["stances"][sid]
            for section in ("intro", "body1", "body2",
                            "conclusion"):
                route_list = ["-"] if section in (
                    "intro", "conclusion") else list(
                        st[section].keys())
                rep = rep_route(year, tid, sid, section) \
                    if section in ("body1", "body2") else "-"
                for route in route_list:
                    primary = route == rep
                    reviewed = (year, tid, sid, section,
                                route) in alt_units
                    for tab in ("paraphrase", "vocab",
                                "structure", "linking"):
                        if tab == "paraphrase":
                            method, status = (
                                "overlay-tab1 (2 paraphrases)",
                                "pass")
                        elif reviewed:
                            method, status = (
                                "editorial alt-route review "
                                "(fix/alt_route_fix.py)", "pass")
                        elif tab == "vocab":
                            method = ("overlay-tab2 (12 vocab)"
                                      if primary else
                                      "overlay-tab2 prompt-level; "
                                      "alt in-sentence systemic "
                                      "only")
                            status = "pass" if primary else "issue"
                        elif tab == "structure":
                            method = ("overlay-tab3 primary slots"
                                      if primary else
                                      "systemic function frame only")
                            status = "pass" if primary else "issue"
                        else:
                            method = ("overlay-tab4 chain primary"
                                      if primary else
                                      "no alt-route chain; "
                                      "systemic only")
                            status = "pass" if primary else "issue"
                        cov.append([year, tid, sid, section, route,
                                    tab, method, status])
    with open(ROOT / "coverage-after.csv", "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["year", "topic", "stance", "section", "route",
                    "tab", "method", "status"])
        w.writerows(cov)
    return len(cov), dict(Counter(c[-1] for c in cov))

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

    # --- Tab1 intro1-verbatim rewrite (60) + A items
    changed = 0
    suffix = " Câu Tab 1 này được viết khác câu intro1 trong bài mẫu."
    for (year, pid, idx), (en, vi) in TAB1_REWRITE.items():
        para = prompts[(year, pid)]["tab1_paraphrase"][
            "paraphrases"][idx]
        if (para["en"], para["vi"]) != (en, vi):
            changed += 1
        para["en"], para["vi"] = en, vi
        if suffix.strip() not in para["note"]:
            para["note"] = para["note"].rstrip() + suffix
    assert len(TAB1_REWRITE) == 76  # 60 + 16 integrator fold-back
    # de12 attribution: some people argue (EN/VI aligned)
    para = prompts[(2025, 'de12')]["tab1_paraphrase"][
        "paraphrases"][0]
    de12 = ("Some people argue that advertising exists mainly to "
            "sell people products they do not truly need.",
            "Một số người cho rằng quảng cáo tồn tại chủ yếu để "
            "bán cho mọi người những sản phẩm họ không thực sự cần.",
            "Giữ attribution some people argue, main purpose "
            "(mainly) và do not truly need.")
    if (para["en"], para["vi"], para["note"]) != de12:
        changed += 1
    para["en"], para["vi"], para["note"] = de12
    # de111 pitfall IPA meta removed
    pitfalls = prompts[(2025, 'de111')]["tab1_paraphrase"][
        "pitfalls"]
    new_pitfall = ("Giải pháp phải khớp từng problem đã nêu, "
                   "không liệt kê giải pháp chung chung.")
    for i, pf in enumerate(pitfalls):
        if "/ənd/" in pf or pf == new_pitfall:
            if pf != new_pitfall:
                changed += 1
            pitfalls[i] = new_pitfall
    assert not any("/ənd/" in pf for pf in pitfalls)
    # de19 senior leaders VI: age/seniority, not top rank
    card = prompts[(2025, 'de19')]["topic_pair_correction"]
    de19 = {"vi": "lãnh đạo lớn tuổi/có thâm niên",
            "near_synonym_conditions":
            "Top decision makers chỉ người có quyền quyết định "
            "cao nhất; senior leaders trong đề này là lãnh đạo "
            "lớn tuổi/có thâm niên, không đồng nghĩa cấp bậc "
            "cao nhất."}
    for k, v in de19.items():
        if card[k] != v:
            changed += 1
        card[k] = v
    report["tab1_rewrites"] = len(TAB1_REWRITE)
    report["tab1_a_items"] = 3
    report["tab1_changed"] = changed
    # scan: no intro1 equals a Tab1 paraphrase; ratio < 0.60
    identical, max_ratio, total = [], 0.0, 0
    for p in d["prompts"]:
        paras = [x["en"] for x in
                 p["tab1_paraphrase"]["paraphrases"]]
        assert paras[0] != paras[1], (p["year"], p["id"])
        for para in p["tab1_paraphrase"]["paraphrases"]:
            total += 1
            sm = difflib.SequenceMatcher(
                None, norm_words(para["en"]),
                norm_words(p["question"]))
            max_ratio = max(max_ratio, sm.ratio())
        intros = {s["en"] for st in p["stances"].values()
                  for s in st.get("slots", [])
                  if s.get("slot") == "intro1"}
        for en in paras:
            if en in intros:
                identical.append((p["year"], p["id"], en))
    assert total == 540, total
    assert not identical, identical
    assert max_ratio < 0.60, max_ratio
    report["intro1_tab1_identical_after"] = len(identical)
    report["paraphrase_max_ratio_after"] = round(max_ratio, 3)

    # --- Tab2 (3 blocking + 67 minors)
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
    assert len(TAB2_EDITS) == 70, len(TAB2_EDITS)
    report["tab2_edits"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = changed
    report["tab2_attestation_flips"] = flips
    missing = [(p["year"], p["id"], v["term"])
               for p in d["prompts"]
               for v in p["tab2_vocabulary"]
               if not exact_term_in(v["term"], v["example_en"])]
    assert not missing, missing
    report["tab2_example_exact_term_missing"] = len(missing)
    att = Counter(v["usage_kind"] for p in d["prompts"]
                  for v in p["tab2_vocabulary"])
    report["tab2_attestation_after"] = dict(att)

    # --- Assembly severed NP
    records = parts = changed_parts = 0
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
                    if kind and new != old:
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
    assert records == 8294 and parts == 8647, (records, parts)
    report["assembly_records"] = records
    report["assembly_parts"] = parts
    report["assembly_parts_changed"] = changed_parts
    report["assembly_movable_before"] = movable_before
    report["assembly_movable_after"] = movable_after
    residual = 0
    for p in d["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                assembly = t.get("assembly")
                for old in (assembly if isinstance(assembly, list)
                            else [assembly] if assembly else []):
                    if boundaries(old['chunks']):
                        residual += 1
    assert residual == 0, residual
    report["assembly_detector_residual"] = residual

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")

    # --- coverage + docs (resolution unchanged, asserted)
    rows = list(csv.DictReader(open(
        ROOT / "resolution.csv", encoding="utf-8")))
    assert len(rows) == 1618 and all(
        r["status"] == "Fixed" for r in rows)
    report["resolution"] = "1618 Fixed (unchanged)"
    n, counts = regen_coverage(d)
    report["coverage_rows"] = n
    report["coverage_counts"] = counts
    assert (n, counts) == (16320, {"pass": 11883,
                                   "issue": 4437}), (n, counts)
    report["docs_changed"] = update_docs()
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
