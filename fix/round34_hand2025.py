#!/usr/bin/env python3
"""Round 34 HAND-EDIT fixer — source 2025 only (2025.json), base 475352d.

Owner order: rules ONLY scan candidates; every final string below was
hand-written per record (EN/VI/idea/words/structure/label). This script
contains no text generation: it applies literal exact replacements
(full-record rewrites keyed by prompt + optional path filter + exact old
EN; hand-written cue pairs applied only where the new cue is a verbatim
word-boundary substring of that record's EN; hand-written VI/idea
substring pairs; route-label replacements). Idempotent: a second run
reports zero changes. No commit/push/overlay/JS.

Round28 readers: A stance2025 (de42 view_b_stronger collapse BLOCKING +
minors), E alt (4 obligatory-complement cue BLOCKING + minors
#1/#2/#3/#7/#9/#11/#13/#14/#15/#16), D tab3 (overlay/JS-owned, not here).
Tab1 paraphrases and Tab4 chains/position are overlay-owned, not here.

Candidate scan (scratch ~/workspace/.r34h25/scan*.txt), unique
prompt/EN/cue over 8,280 records / 12,064 cues / 6,986 unique:
 - make+NP missing more/less/ADJ complement: 60 make-cues hand-read.
 - cue followed in EN by away/from/with/to/into/against: 301 unique
   hand-read (incl. verb_prep subset 18).
 - cue ending in adjective-suffix modifier with following token: 93
   hand-read (named 'existing city' -> plans added by hand).
True positives are the CUE_PAIRS below; the rest were adjunct PPs,
purpose infinitives, NP cues whose governing verb sits outside the cue,
stance markers ('largely disagree' + with...), or complete collocations.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"

# (prompt, path_contains_or_None, exact old EN, {field: hand-written new})
EDITS = [
 # ---- de42 view_b_stronger collapse (BLOCKING): B = innate talent only
 # some possess; training refines, never creates. Distinct from
 # integrated (anyone can develop; aptitude affects speed/distance) and
 # view_a (anyone can develop through dedication/practice/exposure).
 ("de42", "view_b_stronger",
  "While some argue that anyone can develop artistic ability through dedication and practice, I believe natural aptitude plays a substantial role in exceptional artistic achievement, although training still improves skill.",
  {"en": "While some argue that anyone can develop artistic ability through dedication and practice, I believe it is an innate talent that only some people possess: training can refine that talent, but it cannot create it where it does not exist.",
   "vi": "Dù một số người cho rằng bất cứ ai cũng có thể phát triển khả năng nghệ thuật bằng nỗ lực và luyện tập, tôi cho rằng đó là tài năng bẩm sinh mà chỉ một số người có: đào tạo có thể mài giũa tài năng ấy, nhưng không thể tạo ra nó ở nơi nó không tồn tại.",
   "idea": "Lập trường của bài: khả năng nghệ thuật là tài năng bẩm sinh chỉ một số người có; đào tạo mài giũa chứ không tạo ra tài năng",
   "words": ["innate talent that only some people possess", "training can refine that talent"],
   "structure": "While some argue that anyone can develop artistic [nội dung] through [nội dung] and practice, I believe it is an innate talent that only some people possess: training can refine that [nội dung], but it cannot create it where it does not exist."}),
 ("de42", "view_b_stronger",
  "On balance, exceptional artistic achievement depends substantially on innate aptitude, even though practice can improve artistic skill for most people.",
  {"en": "On balance, artistic ability is an innate talent possessed by only some people; lessons and practice can polish it in those who have it, but they cannot give it to those who do not.",
   "vi": "Xét tổng thể, khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có; bài học và luyện tập có thể mài giũa nó ở người đã có tài năng, nhưng không thể trao nó cho người không có.",
   "idea": "Khép lập luận: khả năng nghệ thuật là tài năng bẩm sinh chỉ một số người có; luyện tập mài giũa chứ không trao được tài năng",
   "words": ["innate talent possessed by only some people", "cannot give it to those who do not"],
   "structure": "On balance, artistic [nội dung] is an innate talent possessed by only some people; lessons and practice can polish it in those who have it, but they cannot give it to those who do not."}),
 ("de42", "view_b_stronger/body2",
  "I believe that exceptional artistic ability is an innate gift that cannot be fully acquired through training.",
  {"en": "I believe that artistic ability is an innate talent that only some people possess, and that training refines this gift rather than creating it.",
   "vi": "Tôi cho rằng khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có, và đào tạo mài giũa món quà ấy chứ không tạo ra nó.",
   "idea": "Luận điểm chính: khả năng nghệ thuật là tài năng bẩm sinh chỉ một số người có; đào tạo mài giũa chứ không tạo ra",
   "words": ["innate talent that only some people possess", "training refines this gift"],
   "structure": "I believe that artistic [nội dung] is an innate talent that only some people possess, and that training refines this [nội dung] rather than creating it."}),
 ("de42", "view_b_stronger/body2/primary",
  "From this perspective, exceptional artistic achievement may depend partly on individual aptitude rather than training alone.",
  {"en": "From this perspective, training can refine a talent that is already there, but it cannot create artistic ability in someone who was not born with it.",
   "vi": "Theo góc nhìn này, đào tạo có thể mài giũa tài năng đã có sẵn, nhưng không thể tạo ra khả năng nghệ thuật ở người không sinh ra với nó.",
   "idea": "Ý nghĩa rộng hơn: đào tạo mài giũa tài năng có sẵn, không tạo ra khả năng nghệ thuật ở người không có bẩm sinh",
   "words": ["refine a talent that is already there", "cannot create artistic ability"],
   "structure": "From this perspective, training can refine a [nội dung] that is already there, but it cannot create artistic [nội dung] in someone who was not born with it."}),
 # de42 view_a opponent reframed as exceptional (A minor): restore B as
 # only-some-possess, attributed, in intro2 and opponent body topic.
 ("de42", "view_a_stronger/intro",
  "While some argue that exceptional artistic ability is an innate gift that cannot be fully acquired through training, I firmly believe that artistic ability can be developed by anyone through dedication, practice, and creative exposure.",
  {"en": "While some argue that artistic ability is an innate talent that only some people possess, I firmly believe that anyone can develop it through dedication, practice and creative exposure.",
   "vi": "Dù một số người cho rằng khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có, tôi tin chắc bất cứ ai cũng có thể phát triển nó qua tận tâm, luyện tập và tiếp xúc sáng tạo.",
   "idea": "Lập trường của bài: đối thủ coi khả năng nghệ thuật là tài năng bẩm sinh chỉ một số người có; bài tin ai cũng phát triển được",
   "words": ["innate talent that only some people possess", "anyone can develop it"],
   "structure": "While some argue that artistic [nội dung] is an innate talent that only some people possess, I firmly believe that anyone can develop it through [nội dung], practice and creative [nội dung]."}),
 ("de42", "view_a_stronger/body1",
  "Those who see artistic ability as innate argue that exceptional artistic ability is an innate gift that cannot be fully acquired through training.",
  {"en": "Supporters of the opposing view argue that artistic ability is an innate talent that only some people possess.",
   "vi": "Người ủng hộ quan điểm đối lập cho rằng khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có.",
   "idea": "Luận điểm chính: quan điểm đối lập coi khả năng nghệ thuật là tài năng bẩm sinh chỉ một số người có",
   "words": ["opposing view", "innate talent that only some people possess"],
   "structure": "Supporters of the opposing [nội dung] argue that artistic [nội dung] is an innate talent that only some people possess."}),
 # de42 integrated body2 topic said "I believe exceptional..." for the B
 # view it presents; attribute it accurately (consistency check).
 ("de42", "integrated/body2",
  "Those who see artistic ability as innate argue that exceptional artistic ability is an innate gift that cannot be fully acquired through training.",
  {"en": "Those who hold the second view maintain that artistic ability is an innate talent that only some people possess.",
   "vi": "Người giữ quan điểm thứ hai khẳng định khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có.",
   "idea": "Luận điểm chính: quan điểm thứ hai coi khả năng nghệ thuật là tài năng bẩm sinh chỉ một số người có",
   "words": ["second view", "innate talent that only some people possess"],
   "structure": "Those who hold the second [nội dung] maintain that artistic [nội dung] is an innate talent that only some people possess."}),
 # ---- A minors in source
 ("de5", None,
  "Households in many countries now own a widening array of appliances, from rice cookers and microwave ovens to televisions.",
  {"en": "In many countries, people are buying a wider and wider range of goods for the home, from televisions to microwave ovens and rice cookers.",
   "vi": "Ở nhiều nước, người dân đang mua ngày càng nhiều loại đồ dùng cho gia đình, từ tivi đến lò vi sóng và nồi cơm điện.",
   "idea": "Diễn đạt lại đề: người dân ở nhiều nước mua ngày càng nhiều loại đồ dùng gia đình, từ tivi đến lò vi sóng và nồi cơm điện",
   "words": ["buying a wider and wider range", "goods for the home"],
   "structure": "In many countries, people are buying a wider and wider [nội dung] of goods for the [nội dung], from televisions to microwave ovens and rice cookers."}),
 ("de8", None,
  "Some hold that parents ought to steer children towards spending a larger proportion of their time on schoolwork rather than on exercise and sport.",
  {"en": "Some hold that parents ought to encourage children to devote more of their time to studying and less to physical activities of all kinds.",
   "vi": "Một số người cho rằng cha mẹ nên khuyến khích trẻ dành nhiều thời gian hơn cho việc học và ít hơn cho mọi loại hoạt động thể chất.",
   "idea": "Diễn đạt lại đề: cha mẹ nên khuyến khích trẻ dành nhiều thời gian hơn cho việc học, ít hơn cho mọi loại hoạt động thể chất",
   "words": ["devote more of their time to studying", "physical activities of all kinds"],
   "structure": "Some hold that parents ought to encourage children to devote more of their [nội dung] to studying and less to physical activities of all kinds."}),
 ("de32", "completely_disagree/intro",
  "I completely disagree with a generally negative assessment of large companies using sports events to promote their products because promotional fees finance sport and can expand the audience that competitions reach.",
  {"en": "I completely disagree that the use by large companies of sports events to promote their products has a negative impact on sport, because promotional fees finance sport and can expand the audience that competitions reach.",
   "vi": "Tôi hoàn toàn không đồng ý rằng việc các công ty lớn dùng sự kiện thể thao để quảng bá sản phẩm có tác động tiêu cực đến thể thao, vì phí quảng bá hỗ trợ tài chính cho thể thao và có thể mở rộng lượng khán giả mà các giải đấu tiếp cận.",
   "idea": "Lập trường của bài: hoàn toàn không đồng ý rằng công ty lớn dùng sự kiện thể thao quảng bá sản phẩm gây tác động tiêu cực; phí quảng bá tài trợ thể thao và mở rộng khán giả",
   "words": ["negative impact on sport", "promotional fees finance sport"],
   "structure": "I completely disagree that the use by large companies of sports [nội dung] to promote their products has a negative [nội dung] on sport, because promotional fees finance sport and can expand the [nội dung] that competitions reach."}),
 ("de46", None,
  "Whether technological advancement reduces or facilitates criminal activity remains a subject of debate.",
  {"en": "It is debated whether technological development helps to reduce crime or instead opens up new opportunities for criminal activity.",
   "vi": "Người ta tranh luận liệu phát triển công nghệ giúp giảm tội phạm hay ngược lại mở ra cơ hội mới cho hoạt động tội phạm.",
   "idea": "Diễn đạt lại đề: tranh luận liệu phát triển công nghệ giúp giảm tội phạm hay mở cơ hội mới cho tội phạm",
   "words": ["helps to reduce crime", "opens up new opportunities"],
   "structure": "It is debated whether technological [nội dung] helps to reduce [nội dung] or instead opens up new opportunities for criminal [nội dung]."}),
 ("de50", None,
  "Some think printed books are not necessary in the digital era because all writing can be stored electronically, while others think printed books still play an important role.",
  {"en": "In an age when texts can be kept in electronic form, some argue that printed books are no longer needed, whereas others maintain that they still have an important part to play.",
   "vi": "Trong thời đại văn bản có thể được lưu ở dạng điện tử, một số người cho rằng sách in không còn cần thiết, trong khi những người khác khẳng định sách in vẫn có vai trò quan trọng.",
   "idea": "Diễn đạt lại đề: văn bản lưu điện tử được nên có người cho sách in hết cần thiết, người khác khẳng định sách in vẫn quan trọng",
   "words": ["kept in electronic form", "important part to play"],
   "structure": "In an age when texts can be kept in electronic [nội dung], some argue that printed books are no longer needed, whereas others maintain that they still have an important part to play."}),
 ("de63", "view_a_stronger/intro",
  "While some emphasise the harm of excessive viewing when it displaces sleep, exercise and social contact, I believe content has a more direct influence on children's behaviour, values and worldview.",
  {"en": "While some emphasise the harm of excessive viewing when it displaces sleep, exercise and social contact, I believe what children watch has a greater influence on their behaviour, values and worldview than how long they watch.",
   "vi": "Dù một số người nhấn mạnh tác hại của việc xem quá lâu khi nó lấn át ngủ, vận động và giao tiếp, tôi tin nội dung trẻ xem ảnh hưởng lớn hơn đến hành vi, giá trị và thế giới quan của trẻ so với thời lượng xem.",
   "idea": "Lập trường của bài: nội dung trẻ xem ảnh hưởng lớn hơn thời lượng xem đến hành vi, giá trị và thế giới quan",
   "words": ["excessive viewing", "greater influence"],
   "structure": "While some emphasise the harm of excessive viewing when it displaces sleep, exercise and social [nội dung], I believe what children watch has a greater [nội dung] on their behaviour, values and [nội dung] than how long they watch."}),
 ("de70", None,
  "Because shelter is a basic human need, free housing should be provided by the state to everyone unable to pay for it, some argue.",
  {"en": "Because a home is a basic human need, the state should provide free housing to everyone who cannot afford it, some argue.",
   "vi": "Vì nhà ở là nhu cầu cơ bản của con người, nhà nước nên cung cấp nhà ở miễn phí cho mọi người không đủ khả năng chi trả, một số người lập luận.",
   "idea": "Diễn đạt lại đề: nhà ở là nhu cầu cơ bản nên nhà nước nên cấp nhà miễn phí cho người không đủ khả năng chi trả",
   "words": ["basic human need", "free housing", "cannot afford it"],
   "structure": "Because a [nội dung] is a basic human need, the state should provide free housing to everyone who cannot afford it, some argue."}),
 ("de71", None,
  "Long-distance flights consume large amounts of fuel and contribute significantly to pollution, so some people argue that non-essential air travel should be discouraged rather than restricting car use.",
  {"en": "Because long-haul flying burns a great deal of fuel and adds substantially to pollution, some argue that policy should make non-essential air travel less attractive rather than restrict the use of cars.",
   "vi": "Vì bay đường dài đốt lượng nhiên liệu lớn và góp phần đáng kể vào ô nhiễm, một số người cho rằng chính sách nên làm cho đi lại hàng không không thiết yếu kém hấp dẫn thay vì hạn chế việc dùng ô tô.",
   "idea": "Diễn đạt lại đề: bay đường dài tốn nhiên liệu, gây ô nhiễm nên chính sách nên làm bay không thiết yếu kém hấp dẫn thay vì hạn chế ô tô",
   "words": ["long-haul flying", "make non-essential air travel less attractive"],
   # Final integrator: mask fuel/pollution, not the gerund head
   # flying (structureCollapse guard).
   "structure": "Because long-haul flying burns a great deal of [nội dung] and adds substantially to [nội dung], some argue that policy should make non-essential air travel less attractive rather than restrict the use of cars."}),
 # de71 discouraged = kém hấp dẫn (not hạn chế) in intro2/conclusion VI
 ("de71", "largely_agree/intro",
  "I largely agree that non-essential flights should be discouraged rather than restricting car use, because a discretionary flight is easier to give up or replace than the everyday journeys people depend on.",
  {"vi": "Tôi phần lớn đồng ý rằng nên làm cho các chuyến bay không thiết yếu kém hấp dẫn thay vì hạn chế việc dùng ô tô, vì một chuyến bay tùy ý dễ từ bỏ hoặc thay thế hơn những hành trình hằng ngày mà người ta phụ thuộc vào.",
   "idea": "Phần lớn đồng ý: làm bay không thiết yếu kém hấp dẫn thay vì hạn chế ô tô"}),
 ("de71", "largely_agree/conclusion",
  "In conclusion, I largely agree that policy should discourage non-essential flights instead of imposing restrictions on car use, since discretionary flying can be reduced or replaced far more readily than essential daily travel.",
  {"vi": "Tóm lại, tôi phần lớn đồng ý rằng chính sách nên làm cho các chuyến bay không thiết yếu kém hấp dẫn thay vì áp hạn chế lên việc dùng ô tô, vì bay tùy ý có thể giảm hoặc thay thế dễ dàng hơn nhiều so với đi lại thiết yếu hằng ngày.",
   "idea": "Kết: làm bay không thiết yếu kém hấp dẫn thay vì hạn chế ô tô"}),
 ("de71", "largely_disagree/intro",
  "While I acknowledge that air travel has a significant environmental impact, I largely disagree that non-essential flights should be discouraged instead of restricting car use, because cars remain a major source of emissions and must be regulated directly.",
  {"vi": "Dù thừa nhận đi lại hàng không tác động môi trường đáng kể, tôi phần lớn không đồng ý làm cho chuyến bay không thiết yếu kém hấp dẫn thay vì hạn chế dùng ô tô, vì ô tô vẫn là nguồn khí thải lớn và phải được điều tiết trực tiếp.",
   "idea": "Phản đối thay hạn chế ô tô bằng làm bay kém hấp dẫn"}),
 ("de71", "largely_disagree/conclusion",
  "I therefore largely disagree with discouraging non-essential flights instead of restricting car use: cars remain a major source of emissions and must be regulated directly, even though air travel also has a significant environmental impact.",
  {"vi": "Vì vậy tôi phần lớn không đồng ý làm cho chuyến bay không thiết yếu kém hấp dẫn thay vì hạn chế dùng ô tô: ô tô vẫn là nguồn khí thải lớn và phải được điều tiết trực tiếp, dù đi lại hàng không cũng tác động môi trường đáng kể.",
   "idea": "Kết: không thay hạn chế ô tô bằng làm bay kém hấp dẫn"}),
 ("de71", "completely_disagree/conclusion",
  "Road emissions should be addressed directly through car regulation, and discouraging flights should not be used as a substitute policy, especially where air links have no realistic lower-emission alternative. I completely disagree with reducing flights instead of addressing car use.",
  {"vi": "Khí thải đường bộ nên được xử lý trực tiếp qua điều tiết ô tô, và việc làm cho chuyến bay kém hấp dẫn không nên dùng làm chính sách thay thế, nhất là nơi liên kết hàng không không có lựa chọn phát thải thấp thực tế. Tôi hoàn toàn không đồng ý với việc chỉ giảm chuyến bay thay vì xử lý sử dụng ô tô.",
   "idea": "Kết: không dùng việc làm bay kém hấp dẫn thay ô tô"}),
 ("de83", "largely_agree/intro",
  "While I acknowledge that advertising can make brands more memorable, I largely agree that amusement or irritation need not change the purchases of consumers with clear needs, budgets and prior experience.",
  {"en": "While I acknowledge that advertising can make brands more memorable, I largely agree that finding an advertisement amusing or annoying does not in itself influence what people buy.",
   "vi": "Dù thừa nhận quảng cáo có thể làm thương hiệu dễ nhớ hơn, tôi phần lớn đồng ý rằng thấy quảng cáo vui hay khó chịu tự nó không ảnh hưởng đến việc người ta mua gì.",
   "idea": "Lập trường của bài: phần lớn đồng ý quảng cáo vui/khó chịu tự nó không ảnh hưởng quyết định mua, dù thương hiệu dễ nhớ hơn",
   "words": ["make brands more memorable", "does not in itself influence what people buy"],
   "structure": "While I acknowledge that advertising can make brands more [nội dung], I largely agree that finding an advertisement amusing or annoying does not in itself influence what people buy."}),
 ("de83", "largely_agree/conclusion",
  "I largely agree that reactions to advertisements need not change purchases, especially among consumers with clear budgets and experience, but do not regard everyone as wholly immune to influence.",
  {"en": "I largely agree that amusement or irritation at advertisements does not, for the most part, influence purchasing decisions, even though no consumer is wholly immune to influence.",
   "vi": "Tôi phần lớn đồng ý rằng cảm giác vui hay khó chịu trước quảng cáo phần lớn không ảnh hưởng quyết định mua hàng, dù không người tiêu dùng nào hoàn toàn miễn nhiễm ảnh hưởng.",
   "idea": "Khép lập luận: phần lớn đồng ý quảng cáo vui/khó chịu không ảnh hưởng quyết định mua, dù không ai hoàn toàn miễn nhiễm",
   "words": ["influence purchasing decisions", "wholly immune to influence"],
   "structure": "I largely agree that amusement or irritation at advertisements does not, for the most part, influence purchasing [nội dung], even though no consumer is wholly immune to influence."}),
 ("de99", None,
  "On balance, the independence and practical skills gained by living away from home outweigh the extra financial and emotional pressure for many university students.",
  {"en": "On balance, the independence and practical skills gained by living away from home outweigh the extra financial and emotional pressure.",
   "vi": "Xét tổng thể, tính tự lập và kỹ năng thực tế từ việc sống xa nhà vượt áp lực tài chính và tình cảm tăng thêm.",
   "idea": "Khép lập luận: tính tự lập và kỹ năng thực tế từ sống xa nhà vượt áp lực tài chính và tình cảm tăng thêm",
   "words": ["practical skills", "living away from home", "extra financial and emotional pressure"],
   "structure": "On balance, the [nội dung] and practical skills gained by living away from home outweigh the extra financial and emotional [nội dung]."}),
 ("de102", None,
  "Some people think advertisements may have positive economic effects, whereas others think there are negative social effects because individuals are not satisfied with who they are and what they have.",
  {"en": "Advertising, some argue, can benefit the economy, while others point to social harm, since it can leave people dissatisfied with themselves and with what they own.",
   "vi": "Quảng cáo, theo một số người, có thể có lợi cho kinh tế, trong khi những người khác chỉ ra tác hại xã hội, vì nó có thể khiến người ta bất mãn với bản thân và với những gì mình sở hữu.",
   "idea": "Diễn đạt lại đề: quảng cáo có thể lợi cho kinh tế nhưng cũng gây hại xã hội khi khiến người ta bất mãn với bản thân và tài sản",
   "words": ["benefit the economy", "dissatisfied with themselves"],
   "structure": "Advertising, some argue, can benefit the [nội dung], while others point to social [nội dung], since it can leave people dissatisfied with themselves and with what they own."}),
 # ---- E minors in source (idea/structure/VI)
 ("de114", None,
  "Orientation programmes, mentoring, and academic writing workshops help students adapt to independent learning more smoothly.",
  {"idea": "Lý do trực tiếp: chương trình định hướng, cố vấn và hội thảo viết học thuật giúp sinh viên thích nghi với học tập độc lập suôn sẻ hơn"}),
 ("de52", None,
  "Frequent notifications interrupt conversations by drawing attention away from the person who is physically present.",
  {"structure": "Frequent [nội dung] interrupt conversations by drawing attention away from the [nội dung] who is physically present."}),
 ("de61", None,
  "Workers trapped in unfulfilling jobs often experience burnout, depression, and a persistent sense of meaninglessness.",
  {"structure": "Workers trapped in unfulfilling jobs often experience [nội dung], [nội dung], and a persistent sense of [nội dung]."}),
 ("de33", None,
  "In a multinational workplace, for example, refusing to challenge a manager's proposal may be read not as respect but as having nothing to contribute.",
  {"structure": "In a multinational [nội dung], for example, refusing to challenge a manager's [nội dung] may be read not as [nội dung] but as having nothing to contribute."}),
]

# Hand-written cue pairs: (prompt, old cue, new cue). Applied to every
# record of the prompt carrying the old cue where the new cue is a
# verbatim word-boundary substring of that record's EN; copies of the
# same sentence in other stances/routes therefore get the same fix.
CUE_PAIRS = [
 # E BLOCKING named
 ("de52", "drawing attention", "drawing attention away from the person"),
 ("de47", "existing city", "existing city plans"),
 ("de47", "make everyday journeys", "make everyday journeys more reliable"),
 ("de59", "combine archival images", "combine archival images with narration"),
 ("de112", "make scientific expertise", "make scientific expertise more useful"),
 # scan true positives: make + NP missing complement
 ("de41", "make learning", "make learning more enjoyable"),
 ("de80", "making heavy discretionary consumption", "making heavy discretionary consumption more expensive"),
 ("de92", "can make the area", "can make the area less attractive"),
 ("de102", "make ordinary lifestyles appear", "make ordinary lifestyles appear inadequate"),
 ("de13", "make the finished work feel", "make the finished work feel connected"),
 ("de24", "make surgery", "make surgery appear worth its costs"),
 ("de32", "make smaller competitions financially", "make smaller competitions financially viable"),
 ("de56", "make the findings", "make the findings available"),
 ("de59", "make settings", "make settings, activities and social interaction visible"),
 ("de84", "Making finance lessons", "Making finance lessons compulsory"),
 ("de91", "oppose making centres", "oppose making centres mostly car-free"),
 ("de99", "make living expenses", "make living expenses far higher"),
 ("de98", "make readers judge loyalty", "make readers judge loyalty and loss"),
 ("de12", "can make an optional", "can make an optional purchase feel urgent"),
 # scan true positives: away/from/against complement dropped
 ("de86", "without weighing tuition debt", "without weighing tuition debt against modest starting salaries"),
 ("de32", "draw attention", "draw attention away from sporting achievement"),
 ("de52", "pull a person", "pull a person away from work"),
 ("de89", "divert through-traffic", "divert through-traffic away from local streets"),
 ("de20", "distinguish what remains useful", "distinguish what remains useful from steps"),
 ("de34", "Removing violent offenders", "Removing violent offenders from society"),
 ("de35", "distinguish independently checked performance", "distinguish independently checked performance from claims"),
 ("de69", "prevent a problem", "prevent a problem from escalating"),
 ("de75", "repeated errors", "prevent repeated errors from becoming habits"),
 # scan true positives: into complement dropped
 ("de1", "I therefore favour integrating global news", "integrating global news into existing lessons"),
 ("de20", "act before a small problem grows", "a small problem grows into a crisis"),
 ("de29", "young offenders reintegrate", "reintegrate into society"),
 ("de52", "extend work demands", "extend work demands into evenings and weekends"),
 ("de52", "break longer tasks", "break longer tasks into short intervals"),
 ("de61", "opportunities to move", "opportunities to move into a better role"),
 ("de77", "turn approved building sites", "turn approved building sites into completed homes"),
 # scan true positives: to complement dropped
 ("de10", "explain technical ideas", "explain technical ideas to people"),
 ("de10", "concentrated time and access", "access to specialist resources"),
 ("de21", "late-opening shop instead of travelling", "instead of travelling to a distant store"),
 ("de21", "lose evening customers", "lose evening customers to larger competitors"),
 ("de3", "explain difficult decisions", "explain difficult decisions to the public"),
 ("de3", "commit large sums", "commit large sums to a project"),
 ("de32", "move a final", "move a final to a time"),
 ("de36", "losing audiences", "losing audiences to online sources"),
 ("de49", "explain a difficult experiment", "explain a difficult experiment to a classmate"),
 ("de50", "immediate access", "immediate access to a large personal library"),
 ("de50", "updated digital handbook", "distribute an updated digital handbook to hundreds of pupils"),
 ("de56", "investigate the meanings communities attach", "meanings communities attach to places"),
 ("de57", "shifting environmental responsibility", "shifting environmental responsibility to one another"),
 ("de60", "open doors", "open doors to holiday jobs"),
 ("de70", "provide temporary free accommodation", "provide temporary free accommodation to a family"),
 ("de70", "free housing", "provide free housing to everyone"),
 ("de72", "inspire young people", "inspire young people to pursue their own goals"),
 ("de73", "adapts a trend", "adapts a trend to fit their own values"),
 ("de78", "responses and sensitivity", "sensitivity to tone"),
 ("de82", "assigning responsibility exclusively", "assigning responsibility exclusively to either"),
 ("de84", "teach practical financial education", "teach practical financial education to all students"),
 ("de84", "support teaching financial literacy", "teaching financial literacy to all students"),
 ("de85", "healthcare and access", "access to public services"),
 ("de86", "address disadvantaged students' real barriers", "real barriers to participation"),
 ("de91", "reduced access", "reduced access to central services"),
 ("de91", "displace traffic and pollution", "displace traffic and pollution to surrounding neighbourhoods"),
 ("de93", "young people", "inspire young people to pursue education"),
 # scan true positives: with complement dropped
 ("de1", "discussing international issues", "discussing international issues with visitors or classmates"),
 ("de104", "would manage a disagreement", "manage a disagreement with a colleague"),
 ("de104", "handled a disagreement", "handled a disagreement with a colleague"),
 ("de104", "explain a past disagreement", "explain a past disagreement with a colleague"),
 ("de12", "celebrity repeatedly associates a brand", "associates a brand with popularity"),
 ("de16", "compare an imagined career", "compare an imagined career with its everyday responsibilities"),
 ("de18", "sharing one phone", "sharing one phone with siblings"),
 ("de29", "new association", "new association with older offenders"),
 ("de39", "cyclists later share space", "share space with motorists and pedestrians"),
 ("de43", "form friendships", "form friendships with neighbouring families"),
 ("de54", "combine knowledge of local materials", "combine knowledge of local materials with overseas technology"),
 ("de56", "inexpensive screening test", "compare an inexpensive screening test with current methods"),
 ("de58", "combining evidence of progress", "combining evidence of progress with remaining challenges"),
 ("de60", "hold a simple conversation", "hold a simple conversation with a visitor"),
 ("de60", "practise basic pronunciation regularly", "practise basic pronunciation regularly with each pupil"),
 ("de70", "means-tested assistance", "means-tested assistance with rent"),
 ("de74", "combining ambition", "combining ambition with ethical principles"),
 ("de8", "better able to cooperate", "cooperate with others"),
 ("de8", "extra practice", "extra practice with fractions"),
 ("de8", "can help children become comfortable", "become comfortable with movement"),
 ("de84", "real constraints", "Discussing these real constraints with parents"),
 ("de87", "social interaction", "social interaction with colleagues"),
 ("de87", "professional contact", "professional contact with colleagues"),
 ("de93", "compare retrofitting public buildings", "compare retrofitting public buildings with funding another exploratory mission"),
 ("de93", "evidence conflicts", "evidence conflicts with it"),
 ("de99", "Sharing accommodation", "Sharing accommodation with unfamiliar people"),
 # scan true positives: verb + on/for/to complement (verb_prep subset)
 ("de49", "concentrate staff and resources", "concentrate staff and resources on their current level"),
 ("de35", "depend on service providers", "depend on service providers for information"),
 ("de53", "resources on which poor communities depend", "depend for their livelihoods"),
 ("de85", "rely on others", "rely on others to read contracts"),
 # scan true positives: adjective modifier missing head noun
 ("de14", "can give participants seasonal", "give participants seasonal produce"),
 ("de40", "reducing the digital", "reducing the digital divide"),
 ("de77", "modest apartment", "modest apartment block"),
 ("de94", "develop athletes with exceptional", "develop athletes with exceptional potential"),
 # E minors: weak/fragment cues in sampled routes
 ("de68", "criminal record", "leave prison with a criminal record"),
 ("de68", "job applications", "repeatedly fails job applications"),
 ("de42", "learner progress rapidly", "help a learner progress rapidly"),
 ("de54", "learn techniques passed down", "learn techniques passed down through generations"),
 ("de54", "default choice", "becomes the default choice"),
 ("de50", "no device", "needs no device, battery or internet connection"),
 ("de56", "only for scientific research", "support only for scientific research"),
 ("de56", "only for scientific research", "provided only for scientific research"),
 ("de16", "money and time", "staying within limits"),
 ("de114", "workshops and regular feedback", "Early workshops and regular feedback"),
 ("de33", "rather than judgement", "deference rather than judgement"),
 ("de33", "evidence or present circumstances", "tested against evidence or present circumstances"),
 ("de33", "new context", "reading a new context"),
 ("de61", "protecting income", "protecting income is not the only consideration"),
 ("de61", "working conditions", "which working conditions produced the problem"),
 ("de59", "expressed themselves in the social settings", "expressed themselves in the social settings of their time"),
 ("de59", "fit together", "different roles fit together"),
 # weak cues inside the four E BLOCKING routes
 ("de52", "weakened face-to-face interaction", "contributed to social isolation"),
 ("de52", "small interruptions", "these small interruptions may reduce"),
 ("de52", "physical world", "engaging with family, friends, and the physical world"),
 ("de47", "global audience", "showcasing the nation's culture to a global audience"),
 ("de59", "old workshop alongside genuine photographs", "reconstruction of an old workshop alongside genuine photographs"),
 ("de59", "engaging for modern audiences", "more accessible and emotionally engaging for modern audiences"),
 ("de112", "clear writing", "needs clear writing and an understanding of social concerns"),
]

# Hand-written exact substring pairs: (prompt, fields, old, new)
SUBS = [
 ("de8", ("vi", "idea"), "dành nhiều thời gian học hơn cho hoạt động thể chất",
  "dành nhiều thời gian cho việc học hơn là cho hoạt động thể chất"),
 ("de54", ("vi", "idea"), "không thấy động lực học", "thấy ít lý do để học"),
 ("de61", ("vi",), ", không quá tải", ""),
 ("de16", ("vi", "idea"), "có thể buộc người trẻ đưa ra", "có thể đòi hỏi người trẻ đưa ra"),
 ("de16", ("vi", "idea"), "phù hợp với số tiền còn lại", "vừa với ngân sách còn lại"),
 ("de33", ("vi",), "sẽ gây tác dụng ngược", "sẽ phản tác dụng"),
 ("de59", ("vi", "idea"), "có thể làm rõ những đóng góp", "có thể làm hiện rõ những đóng góp"),
 ("de59", ("vi", "idea"), "có chú thích cẩn thận", "được chú giải cẩn thận"),
 ("de59", ("vi", "idea"), "còn phim tái hiện có thể", "còn phim diễn lại có thể"),
 ("de47", ("vi", "idea"), "tuyến xe buýt cải thiện để chở khán giả",
  "tuyến xe buýt được cải tạo cho khán giả"),
 ("de112", ("vi", "idea"), "chứ không chỉ cạnh tranh nguồn lực",
  "chứ không phải cạnh tranh với nó chỉ vì chính nó"),
 ("de42", ("vi", "idea"),
  "thường viện dẫn người học tiến bộ rất nhanh như một dấu hiệu khác biệt cá nhân, dù tốc độ cũng có thể",
  "thường chỉ ra sự tiến bộ nhanh bất thường như bằng chứng của khác biệt cá nhân, dù tốc độ học cũng có thể"),
 ("de42", ("vi", "idea"), "có thể khác rõ về mức dễ dàng",
  "có thể khác nhau về mức độ dễ dàng"),
]

# Route-label replacements: (prompt, stance, body, route, old, new)
LABELS = [
 ("de68", "default", "body1", "g7_13_main",
  "Thay thế 1 — loại trừ sau ra tù, không nhà ở hay việc làm",
  "Thay thế 1 — sau khi ra tù, tiền án cùng thiếu nhà ở và việc làm khiến nhiều người quay lại phạm tội"),
 ("de33", "completely_agree", "body2", "g7_n16_rigid_behaviour",
  "Thay thế 2 — quy tắc cố định giả định mọi người cùng phong tục",
  "Thay thế 2 — phép tắc ứng xử không đổi phản tác dụng khi bối cảnh mới đòi hỏi đọc tình huống và thích nghi"),
 ("de33", "completely_agree", "body1", "primary",
  "Chính — lời khuyên thời một nghề cả đời không hợp lựa chọn nay",
  "Chính — lời khuyên theo một nghề cả đời không còn hợp với lựa chọn nghề nghiệp ngày nay"),
 ("de33", "completely_agree", "body1", "g7_n16_outdated_career",
  "Thay thế 1 — xếp nghề theo danh tiếng xưa, bỏ qua kỹ năng thật",
  "Thay thế 1 — lời khuyên xếp hạng nghề theo danh tiếng xưa có thể bỏ qua việc người trẻ có kỹ năng mà nghề ấy thực sự cần hay không"),
 ("de33", "completely_agree", "body2", "primary",
  "Chính — tình huống hiện đại không có đáp án thừa hưởng",
  "Chính — đời sống hiện đại liên tục đặt ra tình huống mà quan niệm thừa hưởng không có sẵn đáp án"),
 ("de33", "completely_agree", "body2", "g7_n16_deference_digital",
  "Thay thế 1 — phục tùng tốn kém online, không ai duyệt hộ",
  "Thay thế 1 — thói quen phục tùng gây tốn kém trên môi trường số, nơi không ai duyệt hộ quyết định"),
 ("de59", "completely_agree", "body2", "g7_full_visible_social_roles",
  "Thay thế 3 — bản ghi hình có thể cho thấy nhiều người hành động cùng lúc",
  "Thay thế 3 — bản ghi hình cho thấy nhiều người hành động cùng lúc, giúp thấy các vai trò phối hợp và những đóng góp ít được văn bản nhắc tới"),
]

# Route-label substring pairs: (prompt, old, new) across all stances
LABEL_SUBS = [
 ("de59", "phim tài liệu có chú thích cẩn thận", "phim tài liệu được chú giải cẩn thận"),
]

def records(data, pid):
    out = []
    def walk(o, p):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}")
    walk(data[pid], pid)
    return out

def verbatim(en, cue):
    return re.search(r"(?<![A-Za-z])" + re.escape(cue) + r"(?![A-Za-z])",
                     en, re.I) is not None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = json.loads(SRC.read_text(encoding="utf-8"))
    changes = []
    for pid, path_contains, old_en, fields in EDITS:
        matched = already = 0
        for path, r in records(data, pid):
            if path_contains and path_contains not in path:
                continue
            if r["en"] == old_en:
                matched += 1
                for f, new in fields.items():
                    if r.get(f) != new:
                        changes.append((path, f))
                        r[f] = new
            elif "en" in fields and r["en"] == fields["en"]:
                # Final integrator: EN already rewritten on a
                # rerun; still set the remaining hand fields so a
                # revised structure/vi/idea/words value lands
                # (set-to-value, idempotent).
                already += 1
                for f, new in fields.items():
                    if r.get(f) != new:
                        changes.append((path, f))
                        r[f] = new
            elif "en" not in fields and all(r.get(f) == v for f, v in fields.items()):
                already += 1
        print(f"{pid} edit matched={matched} already={already} :: {old_en[:70]}")
        if not matched and not already:
            print(f"  UNMATCHED {pid} [{path_contains}]: {old_en}", file=sys.stderr)
    for pid, old_cue, new_cue in CUE_PAIRS:
        n = skipped = 0
        for path, r in records(data, pid):
            if old_cue in r["words"]:
                if verbatim(r["en"], new_cue):
                    r["words"] = [new_cue if w == old_cue else w
                                  for w in r["words"]]
                    changes.append((path, "words"))
                    n += 1
                else:
                    skipped += 1
        print(f"{pid} cue x{n} skipped={skipped} :: {old_cue!r} -> {new_cue!r}")
    for pid, fields, old, new in SUBS:
        n = 0
        for path, r in records(data, pid):
            for f in fields:
                if isinstance(r.get(f), str) and old in r[f]:
                    r[f] = r[f].replace(old, new)
                    changes.append((path, f))
                    n += 1
        print(f"{pid} sub x{n} :: {old} -> {new}")
    for pid, stance, body, route, old, new in LABELS:
        labels = data[pid]["stances"][stance]["route_labels"][body]
        if labels.get(route) == old:
            labels[route] = new
            changes.append((f"{pid}/{stance}/{body}/{route}", "route_label"))
            print(f"{pid} label fixed :: {route}")
        elif labels.get(route) == new:
            print(f"{pid} label already :: {route}")
        else:
            print(f"  LABEL UNMATCHED {pid}/{stance}/{body}/{route}: "
                  f"{labels.get(route)!r}", file=sys.stderr)
    for pid, old, new in LABEL_SUBS:
        n = 0
        for stance in data[pid]["stances"].values():
            for body in stance.get("route_labels", {}).values():
                for route, label in body.items():
                    if old in label:
                        body[route] = label.replace(old, new)
                        changes.append((pid, "route_label"))
                        n += 1
        print(f"{pid} label-sub x{n} :: {old} -> {new}")
    # verification of touched records: cues verbatim, idea != vi
    touched = {c[0] for c in changes}
    errors = []
    for pid in data:
        for path, r in records(data, pid):
            if path not in touched:
                continue
            for cue in r["words"]:
                if not verbatim(r["en"], cue):
                    errors.append(f"{path} cue not verbatim: {cue!r}")
            if r["idea"].strip() == r["vi"].strip():
                errors.append(f"{path} idea == vi")
            if r["structure"].strip() == r["en"].strip():
                errors.append(f"{path} structure == en")
    print(f"changes={len(changes)} touched_records={len(touched)} errors={len(errors)}")
    for e in errors:
        print("ERR", e, file=sys.stderr)
    if errors:
        return 1
    if args.dry_run:
        print("dry-run: no write")
    elif changes:
        SRC.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        print(f"wrote {SRC}")
    else:
        print("no changes (idempotent no-op)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
