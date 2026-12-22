#!/usr/bin/env python3
"""Round 33 HAND-EDIT fixer — source 2025 only (2025.json), base cffbdca.

Owner order: rules ONLY scan candidates; every final string below was
hand-written per record (EN/VI/idea/words/structure/title). This script
contains no text generation: it applies literal exact replacements,
selected by (prompt, exact old EN) so copied duplicate records receive
the same hand-written text, plus a few hand-written exact substring
pairs for VI/EN wording shared across records. Idempotent: a second
run reports zero changes. No commit/push/overlay/JS.

Candidate scans (scratch ~/workspace/.r33h25/scan*.txt):
 1 integrated synthesis policy insertion: 26 integrated prompts /
   60 synthesis records hand-read; policy wording only where the
   question itself is policy (de40/48/81/89) except de44 (fixed,
   incl. two own-voice public-money body slots).
 2 intro1 unattributed assertion vs stance: 52 records / 23 prompts
   without attribution markers + 17 statement-question disagree
   intro1s hand-read; fixed de73 (named), de108, de78, de113;
   rest are whether-debate frames, trend premises or attributed.
 3 cue missing obligatory complement: verb-pattern scan + next-token
   scan (102 unique cue/EN) hand-read; fixed verb+prep/particle and
   truncated-head cues listed below; adjunct PP / comparative NP
   cues reviewed and kept as complete collocations.
 4 title function mismatch: title inventory + marker scans +
   idea-prefix scan (193 records/130 unique) hand-read; fixed
   concession/opposing-view/consequence mislabels below.
Plus named de58 intro1 VI quantity and cheap r27a/r27e minors (2025).
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"

# (prompt, exact old EN, {field: hand-written new value})
EDITS = [
 # ---- de44 integrated: collapse + public-support synthesis (named)
 ("de44",
  "Sport has an important role in society through its health and community benefits, but for many people it is also simply a leisure activity; its social role and recreational value can coexist.",
  {"en": "In my view, sport does have an important role in society when it improves health and brings communities together, but this does not refute the other view: for some people, a game remains nothing more than a leisure activity, with no wider social purpose.",
   "vi": "Theo tôi, thể thao thực sự có vai trò quan trọng trong xã hội khi nó cải thiện sức khỏe và gắn kết cộng đồng, nhưng điều đó không bác bỏ quan điểm còn lại: với một số người, một trận đấu vẫn chỉ là hoạt động giải trí, không mang mục đích xã hội rộng hơn.",
   "idea": "Lập trường của bài: thể thao có vai trò xã hội khi cải thiện sức khỏe và gắn kết cộng đồng, nhưng với một số người vẫn chỉ là giải trí",
   "words": ["important role in society", "nothing more than a leisure activity", "no wider social purpose"],
   "structure": "In my view, [nội dung] does have an important [nội dung] in society when it improves [nội dung] and brings communities together, but this does not refute the other view: for some people, a game remains nothing more than a [nội dung] activity, with no wider social [nội dung]."}),
 ("de44",
  "Overall, sport can have an important role in society while remaining a leisure activity for some people; the two descriptions apply to different participants and settings.",
  {"en": "Overall, sport's social importance is real but conditional: organised sport can improve health and strengthen community ties, whereas for some participants it is still nothing more than a leisure activity pursued for enjoyment alone.",
   "vi": "Nhìn chung, tầm quan trọng xã hội của thể thao là có thật nhưng có điều kiện: thể thao có tổ chức có thể cải thiện sức khỏe và củng cố gắn kết cộng đồng, trong khi với một số người tham gia, nó vẫn chỉ là hoạt động giải trí vì niềm vui đơn thuần.",
   "idea": "Khép lập luận: vai trò xã hội của thể thao có điều kiện; với một số người nó vẫn chỉ là giải trí",
   "words": ["social importance is real but conditional", "nothing more than a leisure activity", "enjoyment alone"],
   # Integrator: placeholder masks "sport's" whole (no "'s" tail),
   # else token alignment collapses the frame (structureCollapse).
   "structure": "Overall, [nội dung] social importance is real but [nội dung]: organised sport can improve [nội dung] and strengthen community ties, whereas for some participants it is still nothing more than a [nội dung] activity pursued for enjoyment alone."}),
 ("de44",
  "Public support for sport is strongest where it creates benefits beyond personal entertainment, particularly accessible physical activity and opportunities for communities to meet.",
  {"en": "The two views therefore describe different cases rather than one cancelling the other: sport contributes to society when participation improves health or connects a community, but a purely recreational game can remain nothing more than leisure for the people playing it.",
   "vi": "Hai quan điểm vì vậy mô tả những trường hợp khác nhau chứ không triệt tiêu lẫn nhau: thể thao đóng góp cho xã hội khi việc tham gia cải thiện sức khỏe hoặc kết nối cộng đồng, nhưng một trận đấu thuần giải trí vẫn có thể chỉ là thú tiêu khiển đối với người chơi.",
   "idea": "Tổng hợp hai phía: thể thao đóng góp cho xã hội khi cải thiện sức khỏe/kết nối cộng đồng; trận đấu thuần giải trí vẫn chỉ là tiêu khiển",
   "words": ["contributes to society", "purely recreational game", "nothing more than leisure"],
   "structure": "The two views therefore describe different [nội dung] rather than one cancelling the other: sport contributes to [nội dung] when participation improves [nội dung] or connects a community, but a purely recreational [nội dung] can remain nothing more than leisure for the people playing it."}),
 ("de44",
  "Public money for sport is therefore easiest to justify when facilities also serve wider needs, such as providing affordable exercise for residents who could not otherwise afford a gym.",
  {"en": "For such players, the value of the game is exhausted by the enjoyment itself: nothing in the activity is aimed at health policy, social cohesion or any purpose beyond the match.",
   "vi": "Với những người chơi như vậy, giá trị của trận đấu nằm trọn trong niềm vui của chính nó: không điều gì trong hoạt động hướng tới chính sách sức khỏe, gắn kết xã hội hay mục đích nào ngoài trận đấu.",
   "idea": "Hệ quả: với người chơi thuần giải trí, giá trị trận đấu nằm trọn trong niềm vui",
   "words": ["value of the game", "enjoyment itself", "beyond the match"],
   "structure": "For such [nội dung], the value of the [nội dung] is exhausted by the enjoyment itself: nothing in the activity is aimed at [nội dung] policy, social cohesion or any purpose beyond the match."}),
 ("de44",
  "Before funding a new sports centre, a council might therefore compare it with a community hall that could host choirs, classes and volunteer groups as well as sports.",
  {"en": "That substitutability is the point: if the same enjoyment and company can be had from a choir or a volunteer group, the sporting element itself carries no special social weight.",
   "vi": "Khả năng thay thế ấy chính là điểm cốt lõi: nếu cùng niềm vui và sự đồng hành có thể đến từ dàn hợp xướng hay nhóm tình nguyện, yếu tố thể thao tự nó không mang trọng lượng xã hội đặc biệt nào.",
   "idea": "Hệ quả: niềm vui/đồng hành thay thế được bằng hợp xướng hay tình nguyện nên thể thao không có trọng lượng xã hội riêng",
   "words": ["same enjoyment and company", "no special social weight"],
   "structure": "That [nội dung] is the point: if the same enjoyment and [nội dung] can be had from a choir or a volunteer group, the sporting element itself carries no special social [nội dung]."}),
 # ---- de73 intro1 attribution (named); de58 intro1 quantity (named)
 ("de73",
  "Imitation is a strong human tendency, as the popularity of consumer goods and fashion demonstrates.",
  {"en": "It is argued that the popularity of fashion and consumer goods shows a human tendency to copy one another.",
   "vi": "Theo một quan điểm, sự phổ biến của thời trang và hàng tiêu dùng cho thấy xu hướng bắt chước lẫn nhau của con người.",
   "idea": "Diễn đạt lại đề: theo một quan điểm, phổ biến thời trang/hàng tiêu dùng cho thấy xu hướng bắt chước",
   "words": ["popularity of fashion and consumer goods", "tendency to copy one another"],
   "structure": "It is argued that the [nội dung] of fashion and consumer goods shows a human [nội dung] to copy one another."}),
 ("de58",
  "More positive stories, it is argued, should feature in news reporting.",
  {"en": "It is argued that news reporting should include a greater number of positive stories.",
   "vi": "Theo một quan điểm, báo chí nên đưa thêm nhiều câu chuyện tích cực hơn.",
   "idea": "Diễn đạt lại đề: theo một quan điểm, báo chí nên đưa thêm nhiều câu chuyện tích cực hơn",
   "words": ["a greater number of positive stories", "news reporting"],
   "structure": "It is argued that [nội dung] reporting should include a greater [nội dung] of positive stories."}),
 # ---- intro1 unattributed assertion vs stance (scan class 2)
 ("de108",
  "Good relationships between countries are becoming more important than ever as the world faces more problems that affect the entire planet.",
  {"en": "It is argued that, as more problems affect the entire planet, good relationships between countries are becoming more important than ever.",
   "vi": "Theo một quan điểm, khi ngày càng nhiều vấn đề ảnh hưởng đến toàn hành tinh, quan hệ tốt giữa các nước đang trở nên quan trọng hơn bao giờ hết.",
   "idea": "Diễn đạt lại đề: theo một quan điểm, quan hệ tốt giữa các nước quan trọng hơn bao giờ hết khi vấn đề toàn cầu tăng",
   "words": ["good relationships between countries", "more important than ever"],
   "structure": "It is argued that, as more [nội dung] affect the entire planet, good relationships between [nội dung] are becoming more important than ever."}),
 ("de78",
  "As more and more people use mobile phones and computers, people are therefore losing the ability to communicate face to face.",
  {"en": "It is argued that, as more and more people use mobile phones and computers, they are losing the ability to communicate face to face.",
   "vi": "Theo một quan điểm, khi ngày càng nhiều người dùng điện thoại di động và máy tính, họ đang mất dần khả năng giao tiếp trực tiếp.",
   "idea": "Diễn đạt lại đề: theo một quan điểm, dùng điện thoại/máy tính nhiều khiến mất khả năng giao tiếp trực tiếp",
   "words": ["mobile phones and computers", "ability to communicate face to face"],
   "structure": "It is argued that, as more and more [nội dung] use mobile phones and [nội dung], they are losing the ability to communicate face to face."}),
 ("de113",
  "Spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill.",
  {"en": "It is argued that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill.",
   "vi": "Theo một quan điểm, chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi cho điều trị người đã mắc bệnh.",
   "idea": "Diễn đạt lại đề: theo một quan điểm, phòng bệnh bằng lối sống lành mạnh quan trọng hơn điều trị",
   "words": ["promoting a healthy lifestyle", "prevent illness", "treating people who are already ill"],
   "structure": "It is argued that spending public [nội dung] on promoting a healthy [nội dung] to prevent illness is more important than spending it on treating [nội dung] who are already ill."}),
 # ---- cue obligatory complement / truncated head (named + scan class 3)
 ("de53", "More importantly, economic expansion based on deforestation and pollution can damage the resources on which poor communities depend for their livelihoods.",
  {"words": ["deforestation and pollution", "resources on which poor communities depend"]}),
 ("de53", "Economic growth must be stopped because expansion based on deforestation and pollution destroys the resources on which poor communities depend for their livelihoods.",
  {"words": ["deforestation and pollution", "resources on which poor communities depend"]}),
 ("de46", "What matters is whether crime-prevention tools and legal safeguards can keep pace with the new forms of online offending that the same technologies make possible.",
  {"words": ["crime-prevention tools and legal safeguards", "can keep pace with the new forms"]}),
 ("de60", "Learning another language also exercises memory and attention, because pupils must hold new words in mind and switch between two systems of rules.",
  {"words": ["hold new words in mind", "switch between two systems of rules"]}),
 ("de60", "However, I disagree that a lack of natural ability for languages means foreign-language study should not be compulsory: it should remain compulsory for all pupils, with goals, methods and support adapted to their needs.",
  {"words": ["compulsory for all pupils", "adapted to their needs"],
   "idea": "Luận điểm chính: thiếu năng khiếu không phải lý do bỏ bắt buộc; mục tiêu, phương pháp và hỗ trợ điều chỉnh theo nhu cầu học sinh"}),
 ("de97", "Delaying a suitable training place can also waste years in which practical skills could have been built under supervision.",
  {"words": ["Delaying a suitable training place", "practical skills"]}),
 ("de59", "Checking those details helps learners distinguish an eyewitness account from a later interpretation or a dramatic reconstruction of the same event.",
  {"words": ["distinguish an eyewitness account from a later interpretation"]}),
 ("de83", "A fixed spending limit can prevent an entertaining advertisement from becoming a purchase when the product offers little practical value.",
  {"words": ["prevent an entertaining advertisement from becoming a purchase"]}),
 ("de94", "Fees, travel costs and a shortage of nearby facilities can prevent interested children from taking part.",
  {"words": ["prevent interested children from taking part", "shortage of nearby facilities"]}),
 ("de77", "Private owners can adapt underused property to residential use when renovation is financially feasible and legally permitted.",
  {"words": ["adapt underused property to residential use"]}),
 ("de64", "Global charities can address the most urgent crises, prevent mass suffering, and promote long-term international stability.",
  {"words": ["prevent mass suffering", "long-term international stability"]}),
 ("de35", "I completely agree that it is impossible to be a responsible tourist: travelling itself damages the environment of the places visited, and no visitor can control or verify the full cultural and environmental effects of the services they buy.",
  {"words": ["impossible to be a responsible tourist", "control or verify the full cultural and environmental effects"]}),
 ("de86", "A government expanding free medical and engineering places must pay for specialist staff, equipment and placements as well as lectures.",
  {"words": ["expanding free medical and engineering places", "specialist staff, equipment and placements"]}),
 ("de108", "The consequences of failed diplomacy were severe long before today’s interconnected environmental and economic challenges.",
  {"words": ["consequences of failed diplomacy", "interconnected environmental and economic challenges"]}),
 ("de79", "Bicycles occupy less road and parking space than cars while making physical movement part of a normal journey.",
  {"words": ["less road and parking space", "making physical movement part of a normal journey"]}),
 ("de6", "Households would be able to recycle more consistently, reducing the amount of waste sent to landfill.",
  {"words": ["recycle more consistently", "reducing the amount of waste sent to landfill"]}),
 ("de80", "I believe that governments should strictly control the use of fresh water, as consumption without limits threatens long-term sustainability.",
  {"words": ["strictly control the use of fresh water", "consumption without limits"]}),
 ("de34", "Better education is a more effective long-term solution because it addresses some root causes of offending.",
  {"words": ["more effective long-term solution", "root causes of offending"]}),
 ("de34", "Admittedly, education can address some social causes of offending before offences occur.",
  {"words": ["address some social causes of offending"]}),
 ("de105", "Some claim that, because historical objects and works of art can be viewed online, there will be no further need for public museums or art galleries.",
  {"words": ["viewed online", "no further need for public museums"]}),
 ("de106", "Uncertain employment and the cost of housing can make prospective parents reluctant to take on the expenses of raising a child.",
  {"words": ["reluctant to take on the expenses of raising a child"]}),
 ("de23", "Uncertain employment can also make prospective parents reluctant to take on the sustained costs of childcare.",
  {"words": ["reluctant to take on the sustained costs of childcare"]}),
 ("de68", "Overall, reoffending is best addressed through prison reform, employment programmes, and community reintegration, since the underlying pressure comes from social exclusion, inadequate rehabilitation, and lack of post-release support.",
  {"words": ["community reintegration", "underlying pressure comes from social exclusion"]}),
 ("de52", "Communication technology plainly helps people coordinate work and stay in touch across distance, but that convenience is outweighed when the same channels repeatedly displace undivided attention from family and friends.",
  {"words": ["stay in touch across distance", "displace undivided attention from family and friends"]}),
 ("de46", "Once victims submit those details, stolen funds may be moved through several accounts before the deception is discovered.",
  {"words": ["stolen funds", "moved through several accounts"]}),
 # ---- title function mismatch (named de11 + scan class 4)
 ("de11", "Supporters of zero tax point out that high taxation can discourage productivity. In my view, however, that is an argument for fair tax rates, not for abolishing tax altogether.",
  {"title": "Nhượng bộ có giới hạn"}),
 ("de12", "Some advertising undoubtedly creates artificial desires and promotes products of questionable value, but this does not show that doing so is advertising's main purpose.",
  {"title": "Luận điểm chính (nhượng bộ có giới hạn)"}),
 ("de13", "Admittedly, essential services must be protected when budgets are limited, but this does not require postponing all public art spending.",
  {"title": "Luận điểm chính (nhượng bộ có giới hạn)"}),
 ("de18", "The Internet certainly gives children access to a vast range of information and educational resources, although access alone does not guarantee that they learn effectively.",
  {"title": "Luận điểm chính (nhượng bộ)"}),
 ("de58", "Supporters of more positive coverage argue that the media should report more positive news stories to help counter the psychological effects of a news cycle dominated by conflict, disaster and crime.",
  {"title": "Luận điểm chính (nhượng bộ)"}),
 ("de71", "Admittedly, cars are also a major source of emissions, so the case for targeting flights first is not that road transport is harmless.",
  {"title": "Luận điểm chính (nhượng bộ)"}),
 ("de97", "Admittedly, schooling until 18 would not suit some teenagers if it meant only academic subjects, because they learn better through practical programmes.",
  {"title": "Luận điểm chính (nhượng bộ)"}),
 ("de97", "Admittedly, schooling until 18 would not suit some teenagers if it meant only academic subjects, because they need practical vocational programmes within their schooling.",
  {"title": "Luận điểm chính (nhượng bộ)"}),
 ("de112", "This priority should not, however, remove the humanities and arts that develop critical thinking and communication.",
  {"title": "Giới hạn/điều kiện"}),
 ("de112", "Science still deserves proper funding for laboratories and specialist teachers.",
  {"title": "Luận điểm chính (nhượng bộ)"}),
 ("de113", "Treatment nevertheless cannot be neglected, because people who are already ill need help now.",
  {"title": "Giới hạn/điều kiện"}),
 ("de34", "Many crimes stem from poverty, unemployment and lack of opportunity, problems that education can help to address over time.",
  {"title": "Nhượng bộ có giới hạn"}),
 ("de53", "Admittedly, production growth based on pollution and overexploitation seriously damages ecosystems on which people depend.",
  {"title": "Luận điểm chính (nhượng bộ)"}),
 ("de60", "Some argue that making languages optional would allow students to focus on their genuine strengths.",
  {"title": "Quan điểm đối lập",
   "words": ["making languages optional", "allow students to focus on their genuine strengths"]}),
 ("de105", "Some argue that physical museums may become less relevant as digital alternatives improve.",
  {"title": "Quan điểm đối lập"}),
 ("de11", "On this ownership view, allowing citizens to retain all their earnings protects their choice over spending and contributions.",
  {"title": "Cơ chế"}),
 ("de7", "Together, education and healthcare show whether economic progress brings healthier lives and wider opportunities.",
  {"title": "Ý nghĩa rộng hơn"}),
 ("de39", "Dedicated bike lanes, better signage and driver education are also needed, but they do not check whether an individual cyclist knows the rules before using public roads.",
  {"title": "Nhượng bộ có giới hạn"}),
 ("de39", "These measures should therefore accompany a test rather than replace the requirement to pass one.",
  {"title": "Khuyến nghị"}),
 ("de28", "However, prolonged time apart can weaken family bonds and create emotional strain, especially for children and older parents.",
  {"title": "Hệ quả"}),
 ("de56", "Other disciplines remain valuable, but many can also receive support from universities, charities, cultural institutions or private foundations when state budgets are extremely constrained.",
  {"title": "Giới hạn/điều kiện"}),
 ("de86", "If funding fails to keep pace, universities may face crowded classes or inadequate practical training.",
  {"title": "Hệ quả"}),
 ("de10", "Studying a range of subjects cultivates critical thinking, creativity, and the ability to connect ideas across domains.",
  {"title": "Cơ chế"}),
 # ---- cheap r27a/r27e minors, 2025 only
 ("de49", "While some argue that selecting students by academic ability allows schools to deliver more appropriately challenging lessons, I firmly believe that mixed-ability classrooms are generally better because they promote social equality and prepare students for diverse real-world environments.",
  {"vi": "Dù một số người cho rằng tuyển chọn học sinh theo năng lực học tập giúp trường học đưa ra mức thử thách phù hợp hơn, tôi tin chắc rằng lớp học nhiều trình độ thường tốt hơn vì hỗ trợ bình đẳng xã hội và giúp học sinh chuẩn bị cho môi trường thực tế đa dạng.",
   "idea": "Lập trường của bài: tin chắc lớp nhiều trình độ tốt hơn vì bình đẳng xã hội và môi trường đa dạng"}),
 ("de114", "This is mainly because university requires independent learning and heavier academic demands, so both schools and universities should ease the transition.",
  {"en": "This is mainly because study at university or college requires independent learning and heavier academic demands, so schools, universities and colleges should all ease the transition.",
   "vi": "Điều này chủ yếu vì học ở đại học hoặc cao đẳng đòi hỏi học tập tự chủ và yêu cầu học thuật nặng hơn, nên trường phổ thông, đại học và cao đẳng đều nên làm nhẹ quá trình chuyển tiếp.",
   "idea": "Nêu lập trường / báo trước: đại học/cao đẳng đòi hỏi tự chủ và yêu cầu nặng hơn; các cấp trường cùng làm nhẹ chuyển tiếp",
   "words": ["university or college", "independent learning", "ease the transition"],
   "structure": "This is mainly because study at [nội dung] or college requires independent learning and heavier academic [nội dung], so schools, universities and colleges should all ease the [nội dung]."}),
 ("de114", "In conclusion, university study is harder because of independent learning and heavier academic demands, and schools and universities should share responsibility for easing the transition.",
  {"en": "In conclusion, study at university or college is harder because of independent learning and heavier academic demands, and schools, universities and colleges should share responsibility for easing the transition.",
   "vi": "Tóm lại, học ở đại học hoặc cao đẳng khó hơn vì đòi hỏi học tập tự chủ và yêu cầu học thuật nặng hơn, và trường phổ thông, đại học cùng cao đẳng nên chia sẻ trách nhiệm làm nhẹ quá trình chuyển tiếp.",
   "idea": "Khép lập luận: đại học/cao đẳng khó hơn vì tự chủ và yêu cầu nặng; các cấp trường chia sẻ trách nhiệm chuyển tiếp",
   "words": ["university or college", "independent learning", "share responsibility"],
   "structure": "In conclusion, study at [nội dung] or college is harder because of independent learning and heavier academic [nội dung], and schools, universities and colleges should share [nội dung] for easing the transition."}),
 ("de79", "For example, cycle routes connected to a railway station can allow commuters to cycle the first leg instead of driving the entire way.",
  {"idea": "Minh họa: tuyến xe đạp nối ga tàu giúp người đi làm đạp xe chặng đầu thay vì lái ô tô suốt hành trình",
   "words": ["cycle routes connected to a railway station", "cycle the first leg"]}),
 ("de86", "Funding tuition for a large student population could require higher taxes or reallocating money from other public services.",
  {"idea": "Lý do trực tiếp: chi học phí cho số lượng lớn sinh viên có thể đòi hỏi tăng thuế hoặc chuyển ngân sách từ dịch vụ công khác"}),
 ("de111", "Individuals and families also need to protect time outside work by setting boundaries on availability, sharing caring duties and planning rest, which can also improve retention and productivity.",
  {"idea": "Hệ quả: cá nhân/gia đình đặt giới hạn sẵn sàng, chia sẻ chăm sóc và lên kế hoạch nghỉ ngơi"}),
 ("de42", "Aptitude can also appear in motor coordination: some beginners control a bow, brush or chisel steadily from their first lessons, while others need months to produce a clean line or note.",
  {"vi": "Năng khiếu còn có thể thể hiện ở phối hợp vận động: một số người mới kiểm soát vĩ đàn, cọ vẽ hoặc đục vững vàng ngay từ những buổi học đầu, trong khi người khác cần nhiều tháng mới tạo được một đường nét gọn hoặc một nốt nhạc tròn trịa."}),
 ("de36", "A student reading about a new policy can examine both newspaper coverage and the published government announcement instead of relying on one broadcast.",
  {"vi": "Một học sinh đọc về chính sách mới có thể xem cả nội dung đưa tin trên báo lẫn thông báo công khai của chính phủ thay vì dựa vào một chương trình phát sóng.",
   "idea": "Minh họa: học sinh đối chiếu đưa tin trên báo với thông báo chính phủ thay vì dựa vào một bản tin"}),
 ("de38", "When very young drivers travel with peers, they may take risks to avoid appearing hesitant in front of their passengers.",
  {"words": ["young drivers travel with peers", "take risks"]}),
 ("de38", "For instance, a teenager who cannot yet drive alone cannot legally take friends home from a late event and be pressed to hurry through unfamiliar junctions.",
  {"words": ["cannot yet drive alone", "unfamiliar junctions"]}),
 ("de69", "A tailored response can promote learning and restitution while avoiding the assumption that every offence reflects deficient parenting.",
  {"words": ["promote learning and restitution", "every offence reflects deficient parenting"]}),
 ("de84", "Young adults must make decisions about budgeting, saving, borrowing, and everyday spending soon after leaving school.",
  {"words": ["make decisions about budgeting, saving, borrowing", "soon after leaving school"]}),
 ("de97", "Age alone does not show whether continued schooling or supervised work-based learning will develop a particular teenager's skills more effectively.",
  {"words": ["Age alone does not show", "supervised work-based learning"]}),
]

# Hand-written exact substring pairs: (prompt, fields, old, new)
SUBS = [
 ("de46", ("vi", "idea"), "phân tích pháp y", "phân tích giám định"),
 ("de46", ("vi", "idea"), "cơ sở dữ liệu pháp y", "cơ sở dữ liệu pháp chứng"),
 ("de46", ("vi", "idea"), "phát hiện pháp y", "phát hiện giám định"),
 ("de46", ("vi", "idea"), "chuyên môn pháp y số", "chuyên môn giám định số"),
 ("de46", ("vi", "idea"), "giám sát, pháp y và phản ứng nhanh", "giám sát, giám định và phản ứng nhanh"),
 ("de38", ("vi", "idea"), "có xác suất gây tai nạn cao hơn", "dễ gặp tai nạn hơn"),
 ("de85", ("en", "structure"), "illiterate adults", "adults who cannot read or write"),
 ("de59", ("en",), "written records do", "written documents do"),
]

PROMPT_TITLES = [
 ("de63", "Children's Behaviour: TV Content or Screen Time?",
  "Children's Behaviour: TV Content or Viewing Time?"),
 ("de91", "Should City Centres Be Car-Free?",
  "Should City Centres Be Largely Car-Free?"),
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

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = json.loads(SRC.read_text(encoding="utf-8"))
    changes = []
    for pid, old_en, fields in EDITS:
        matched = already = 0
        for path, r in records(data, pid):
            if r["en"] == old_en:
                matched += 1
                for f, new in fields.items():
                    if r.get(f) != new:
                        changes.append((path, f, r.get(f), new))
                        r[f] = new
            elif "en" in fields and r["en"] == fields["en"]:
                already += 1
        print(f"{pid} edit matched={matched} already={already} :: {old_en[:70]}")
        if not matched and not already:
            print(f"  UNMATCHED {pid}: {old_en}", file=sys.stderr)
    for pid, fields, old, new in SUBS:
        n = 0
        for path, r in records(data, pid):
            for f in fields:
                if isinstance(r.get(f), str) and old in r[f]:
                    changes.append((path, f, r[f], r[f].replace(old, new)))
                    r[f] = r[f].replace(old, new)
                    n += 1
        print(f"{pid} sub x{n} :: {old} -> {new}")
    for pid, old, new in PROMPT_TITLES:
        if data[pid]["title"] == old:
            changes.append((pid, "title", old, new))
            data[pid]["title"] = new
        print(f"{pid} prompt-title -> {data[pid]['title']}")
    # verification of touched records: cues verbatim, idea != vi
    touched = {c[0] for c in changes}
    errors = []
    for pid in data:
        for path, r in records(data, pid):
            if path not in touched:
                continue
            for cue in r["words"]:
                if cue.lower() not in r["en"].lower():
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
