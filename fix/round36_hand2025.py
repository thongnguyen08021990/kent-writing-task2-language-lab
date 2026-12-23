#!/usr/bin/env python3
"""Round 36 HAND-EDIT fixer — source 2025 only (2025.json), base a546f47.

Owner order: rules ONLY scan candidates; every final string below was
hand-written per record (EN/VI/idea/words/structure). No text
generation: literal exact replacements (full-record rewrites keyed by
prompt + path filter + exact old EN; hand-written cue pairs applied
only where the new cue is a verbatim word-boundary substring of that
record's EN). Idempotent: second run reports zero changes.
No commit/push/overlay/JS. Tab1 paraphrases/analysis, Tab4 chains and
stance `position` fields are overlay-owned, not here: de87 Tab1 P1
trend->prevalence, de38 Tab1 P2 / de57 Tab1 P1 wording and de66
view_a/view_b `position` narrower than the (already full) source
intro2/conclusion are noted for the overlay worker.

Round30 readers: A stance2025 (de48 view_b conclusion governments
main-responsibility flip BLOCKING; minors de38 single measure, de57
VI attribution, de50/de82 near-integrated, duplicated conclusions
de78/de12/de77/de84/de88, de66 position sync, de113 higher
priority), E alt+guided (2025 blocking routes de45 give children /
replace several separate car, de77 water services and public
transport, de104 feeling and first impressions; minor routes' list-
truncated cues), D tab3 (overlay/JS-owned; no 2025 source EN change).

Corpus scans (scratch ~/workspace/.r36h25/scan*.txt), hand-read:
- cue list-deletion: 1a comma-suffix cue containing 'and' 29 deduped
  candidates, 1b comma cue + EN 'and ...' continuation 6, 1c modifier
  word before 'and'-cue 75; true positives in CUE_PAIRS, rest are
  sentence-initial adverbials (Together,/Admittedly,/On balance,) or
  complete collocations, false.
- ditransitive give/show/offer: all 43 give/show/offer cues read;
  true missing-second-object de45 give children, de71 give operators,
  de86 give qualified students; severed/list kin de66 offer a
  quicker, de93 offer regular blood-pressure, de88/de113/de65 list
  objects. Rest complete.
- modifier-head severed: 60 candidates; true de45 car journeys,
  de18 science display, de21 family time, de36 media algorithms,
  de45 family school run, de53 tax base, de58 school funds, de60
  language classes, de68 job placement services, de97 school place,
  de39 safe road positioning. Rest head already in cue, false.
- conclusion degree flip vs intro2: Jaccard + degree-marker scan,
  62 candidates hand-read; only true flip de48 view_b (known).
  Also de44 view_a duplicated 'On balance' and de36 conclusion
  dropping intro2's 'largely' hand-fixed. Duplicated stance-sentence
  conclusions are systemic corpus-wide; this round fixes the
  A-named prompts (de78/de12/de77/de84/de88) only.
Integrator flip-flop fix: de88 conclusion structure slot
masks education, not the -ing noun teaching (structure-
collapse guard), so this script alone re-run on the synced
tree is zero-hash-change.

"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"

# (prompt, path_contains_or_None, exact old EN, {field: hand-written new})
EDITS = [
 # ===== de48 BLOCKING view_b conclusion: ensure access (govt duty)
 # + individual daily responsibility, no main-responsibility flip.
 # Distinct from A (individuals bear main) and integrated (shared).
 ("de48", "view_b_stronger/conclusion",
  "On balance, governments bear the main responsibility: they should ensure citizens have access to healthy food and lifestyles by changing the conditions that make healthy choices possible at scale, because individual effort cannot overcome unaffordable food or unsafe environments.",
  {"en": "On balance, governments should ensure that citizens have access to healthy food and lifestyles, because individuals cannot take responsibility for daily choices when healthy food is unaffordable or their environment is unsafe; once that access is secured, everyday diet and activity remain each person's own responsibility.",
   "vi": "Xét tổng thể, chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, vì cá nhân không thể chịu trách nhiệm về lựa chọn hằng ngày khi thực phẩm lành mạnh quá đắt hoặc môi trường của họ không an toàn; khi khả năng tiếp cận ấy đã được bảo đảm, ăn uống và vận động hằng ngày vẫn là trách nhiệm của chính mỗi người.",
   "idea": "Khép lập luận: chính phủ bảo đảm tiếp cận thực phẩm và lối sống lành mạnh; cá nhân vẫn chịu trách nhiệm lựa chọn ăn uống, vận động hằng ngày",
   "words": ["ensure that citizens have access to healthy food and lifestyles", "remain each person's own responsibility"],
   "structure": "On balance, governments should ensure that citizens have access to healthy [nội dung] and lifestyles, because individuals cannot take responsibility for daily choices when healthy food is unaffordable or their environment is unsafe; once that access is secured, everyday diet and activity remain each person's own responsibility."}),
 # ===== de38 minor: 'single measure' qualifier added to best way
 ("de38", "largely_agree/intro",
  "While I acknowledge that training and safer infrastructure remain necessary, I largely agree that a higher minimum age is the best single measure for improving road safety, because it delays independent driving while experience and self-control are limited.",
  {"en": "While I acknowledge that training and safer infrastructure remain necessary, I largely agree that increasing the minimum legal driving age is the best way to improve road safety, because it delays independent driving while experience and self-control are limited.",
   "vi": "Dù thừa nhận đào tạo và hạ tầng an toàn vẫn cần thiết, tôi phần lớn đồng ý rằng nâng độ tuổi lái xe hợp pháp tối thiểu là cách tốt nhất để cải thiện an toàn giao thông, vì nó trì hoãn việc tự lái khi kinh nghiệm và khả năng kiểm soát còn hạn chế.",
   "idea": "Lập trường của bài: phần lớn đồng ý nâng tuổi lái xe tối thiểu là cách tốt nhất cải thiện an toàn giao thông, dù đào tạo và hạ tầng vẫn cần",
   "words": ["largely agree", "best way to improve road safety"],
   "structure": "While I acknowledge that training and safer [nội dung] remain necessary, I largely agree that increasing the minimum legal driving [nội dung] is the best way to improve road safety, because it delays independent driving while experience and self-control are limited."}),
 ("de38", "largely_agree/conclusion",
  "Overall, I largely agree that a higher minimum age is the best single measure for improving road safety, while training and safer infrastructure remain necessary supporting measures.",
  {"en": "Overall, I largely agree that increasing the minimum legal driving age is the best way to improve road safety, while training and safer infrastructure remain necessary supporting measures.",
   "vi": "Nhìn chung, tôi phần lớn đồng ý rằng nâng độ tuổi lái xe hợp pháp tối thiểu là cách tốt nhất để cải thiện an toàn giao thông, trong khi đào tạo và hạ tầng an toàn vẫn là biện pháp hỗ trợ cần thiết.",
   "idea": "Khép lập luận: phần lớn đồng ý nâng tuổi lái xe tối thiểu là cách tốt nhất; đào tạo, hạ tầng là biện pháp hỗ trợ",
   "words": ["largely agree", "best way to improve road safety"],
   "structure": "Overall, I largely agree that increasing the minimum legal driving [nội dung] is the best way to improve road safety, while training and safer [nội dung] remain necessary supporting measures."}),
 ("de38", "completely_agree/body2",
  "Delaying independent driving until drivers are older reduces crashes caused by impulsivity as well as inexperience, which no other single measure achieves.",
  {"en": "Delaying independent driving until drivers are older reduces crashes caused by impulsivity as well as inexperience, which is why it improves safety more than any other change.",
   "vi": "Trì hoãn việc tự lái đến khi người lái lớn tuổi hơn giảm tai nạn do bốc đồng cũng như thiếu kinh nghiệm, và đó là lý do nó cải thiện an toàn hơn bất kỳ thay đổi nào khác.",
   "idea": "Luận điểm chính: trì hoãn tự lái giảm tai nạn do bốc đồng và thiếu kinh nghiệm, cải thiện an toàn hơn mọi thay đổi khác",
   "words": ["Delaying independent driving", "more than any other change"],
   "structure": "Delaying independent driving until drivers are older reduces crashes caused by [nội dung] as well as inexperience, which is why it improves safety more than any other change."}),
 # ===== de57 minor: VI attribution for 'it is argued' made explicit
 ("de57", "intro/intro1",
  "Environmental problems, it is argued, should be tackled by an international body rather than by individual national governments.",
  {"vi": "Có ý kiến cho rằng các vấn đề môi trường nên được xử lý bởi một cơ quan quốc tế thay vì từng chính phủ quốc gia.",
   "idea": "Diễn đạt lại đề: có ý kiến cho rằng vấn đề môi trường nên do cơ quan quốc tế xử lý thay vì từng chính phủ quốc gia"}),
 # ===== de50 minor: view_a near-integrated -> commits unnecessary
 ("de50", "view_a_stronger/intro",
  "While some value printed books for their physical reading experience and device-free access, I believe electronic storage makes printed books unnecessary for most purposes because writing can be stored, searched and distributed electronically.",
  {"en": "While some value printed books for their physical reading experience and device-free access, I believe printed books are not necessary in the digital era, because all writing can be stored, searched and distributed electronically.",
   "vi": "Dù một số người coi trọng sách in vì trải nghiệm đọc vật lý và khả năng tiếp cận không cần thiết bị, tôi tin sách in không còn cần thiết trong kỷ nguyên số, vì mọi văn bản đều có thể được lưu trữ, tìm kiếm và phân phối điện tử.",
   "idea": "Lập trường của bài: sách in không còn cần thiết trong kỷ nguyên số vì văn bản lưu trữ, tìm kiếm, phân phối điện tử được",
   "words": ["printed books are not necessary in the digital era", "stored, searched and distributed electronically"],
   "structure": "While some value printed [nội dung] for their physical reading experience and device-free access, I believe printed books are not necessary in the digital era, because all writing can be stored, searched and distributed electronically."}),
 ("de50", "view_a_stronger/conclusion",
  "On balance, electronic formats make printed copies unnecessary for most purposes because storage, search and distribution are cheaper and faster, even though printed books still serve important educational and cultural functions.",
  {"en": "On balance, printed books are not necessary in the digital era: electronic storage, search and distribution do everything print once did, faster and more cheaply, so keeping printed copies is now a preference rather than a need.",
   "vi": "Xét tổng thể, sách in không còn cần thiết trong kỷ nguyên số: lưu trữ, tìm kiếm và phân phối điện tử làm được mọi điều sách in từng làm, nhanh và rẻ hơn, nên giữ bản in nay là sở thích chứ không phải nhu cầu.",
   "idea": "Khép lập luận: sách in không còn cần thiết; giữ bản in là sở thích, không phải nhu cầu",
   "words": ["not necessary in the digital era", "a preference rather than a need"],
   "structure": "On balance, printed [nội dung] are not necessary in the digital era: electronic storage, search and distribution do everything print once did, faster and more cheaply, so keeping printed copies is now a preference rather than a need."}),
 ("de50", "view_a_stronger/body2",
  "I believe electronic books make printed copies unnecessary for most purposes because readers can store and search large collections at lower distribution costs.",
  {"en": "I believe electronic books make printed copies unnecessary, because readers can store and search large collections at lower distribution costs.",
   "vi": "Tôi tin sách điện tử khiến bản in trở nên không cần thiết, vì người đọc có thể lưu trữ và tìm kiếm bộ sưu tập lớn với chi phí phân phối thấp hơn.",
   "idea": "Luận điểm chính: sách điện tử khiến bản in không cần thiết nhờ lưu trữ, tìm kiếm rẻ hơn",
   "words": ["make printed copies unnecessary", "lower distribution costs"],
   "structure": "I believe electronic [nội dung] make printed copies unnecessary, because readers can store and search large collections at lower distribution costs."}),
 # ===== de82 minor: view_a near-integrated -> school teaches, full stop
 ("de82", "view_a_stronger/intro",
  "Although families model everyday waste habits, I believe children should be taught recycling and waste avoidance at school because schools can provide organised lessons to children from a wide range of backgrounds, reinforced by practice at home.",
  {"en": "Although families model everyday waste habits, I believe children should be taught recycling and waste avoidance at school, because only schools can give organised lessons to children from a wide range of backgrounds on equal terms.",
   "vi": "Dù gia đình làm mẫu thói quen rác thải hằng ngày, tôi tin trẻ em nên được dạy tái chế và tránh lãng phí ở trường, vì chỉ trường học mới có thể dạy bài bản cho trẻ từ nhiều hoàn cảnh khác nhau trên cơ sở bình đẳng.",
   "idea": "Lập trường của bài: dạy tái chế, tránh lãng phí ở trường vì chỉ trường dạy bài bản, bình đẳng cho mọi hoàn cảnh",
   "words": ["taught recycling and waste avoidance at school", "on equal terms"],
   "structure": "Although families model everyday waste habits, I believe children should be taught recycling and waste avoidance at [nội dung], because only schools can give organised lessons to children from a wide range of backgrounds on equal terms."}),
 ("de82", "view_a_stronger/conclusion",
  "On balance, schools are well placed to teach recycling systematically to children from varied backgrounds, although families help form and reinforce everyday waste habits.",
  {"en": "On balance, children should be taught recycling and waste avoidance at school, where systematic lessons reach every child whatever waste habits they happen to see at home.",
   "vi": "Xét tổng thể, trẻ em nên được dạy tái chế và tránh lãng phí ở trường, nơi bài học hệ thống đến được với mọi trẻ bất kể thói quen rác thải các em thấy ở nhà.",
   "idea": "Khép lập luận: dạy tái chế, tránh lãng phí ở trường để bài học hệ thống đến với mọi trẻ",
   "words": ["taught recycling and waste avoidance at school", "systematic lessons reach every child"],
   "structure": "On balance, children should be taught recycling and waste avoidance at [nội dung], where systematic lessons reach every child whatever waste habits they happen to see at home."}),
 ("de82", "view_a_stronger/body2",
  "I believe children should be taught recycling and waste avoidance at school, where organised lessons can reach pupils from many backgrounds, reinforced by practice at home.",
  {"en": "I believe children should be taught recycling and waste avoidance at school, where organised lessons can reach pupils from many backgrounds on equal terms.",
   "vi": "Tôi tin trẻ em nên được dạy tái chế và tránh lãng phí ở trường, nơi bài học bài bản đến được với học sinh từ nhiều hoàn cảnh trên cơ sở bình đẳng.",
   "idea": "Luận điểm chính: dạy tái chế, tránh lãng phí ở trường, bài bản và bình đẳng cho mọi hoàn cảnh",
   "words": ["taught recycling and waste avoidance at school", "on equal terms"],
   "structure": "I believe children should be taught recycling and waste avoidance at [nội dung], where organised lessons can reach pupils from many backgrounds on equal terms."}),
 # ===== de113 minor: importance, not higher priority
 ("de113", "largely_agree/conclusion",
  "In conclusion, I largely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill. People who are already ill must still receive proper care, but prevention remains the higher priority.",
  {"en": "In conclusion, I largely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, although people who are already ill must still receive proper care.",
   "vi": "Kết lại, tôi phần lớn đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, mặc dù người đã bệnh vẫn phải nhận chăm sóc tử tế.",
   "idea": "Khép lập luận: phần lớn đồng ý phòng bệnh quan trọng hơn điều trị; người đã bệnh vẫn phải được chăm sóc tử tế",
   "words": ["more important than spending it on treating", "must still receive proper care"],
   "structure": "In conclusion, I largely agree that spending public money on promoting a healthy [nội dung] to prevent illness is more important than spending it on treating people who are already ill, although people who are already ill must still receive proper care."}),
 # ===== duplicated conclusions (A-named): stance sentence repeated
 # verbatim after already stating it -> single hand-written close
 ("de78", "largely_disagree/conclusion",
  "I do not consider people generally to be losing face-to-face ability because many work and relationship settings still provide regular practice, although excessive device use can reduce these opportunities. I largely disagree that people are generally losing this ability.",
  {"en": "Overall, I largely disagree that people are generally losing the ability to communicate face to face, because work, education and personal relationships still provide regular in-person practice, even though excessive device use can reduce those opportunities.",
   "vi": "Nhìn chung, tôi phần lớn không đồng ý rằng con người nói chung đang mất khả năng giao tiếp trực tiếp, vì công việc, giáo dục và quan hệ cá nhân vẫn tạo cơ hội thực hành trực tiếp thường xuyên, dù dùng thiết bị quá mức có thể giảm những cơ hội ấy.",
   "idea": "Khép lập luận: phần lớn không đồng ý con người đang mất khả năng giao tiếp trực tiếp; công việc, học tập, quan hệ vẫn cho thực hành trực tiếp",
   "words": ["largely disagree", "regular in-person practice"],
   "structure": "Overall, I largely disagree that people are generally losing the ability to communicate face to face, because work, education and personal relationships still provide regular in-person [nội dung], even though excessive device use can reduce those opportunities."}),
 ("de78", "completely_disagree/conclusion",
  "I reject the claim that people are generally losing face-to-face ability because devices can facilitate meetings and important situations still require live interpersonal skills. I completely disagree that digital devices generally make people lose face-to-face skills.",
  {"en": "Overall, I completely disagree that digital devices generally make people lose face-to-face skills, because devices can help arrange real meetings and important situations still require live interpersonal skills.",
   "vi": "Nhìn chung, tôi hoàn toàn không đồng ý rằng thiết bị số nói chung khiến con người mất kỹ năng giao tiếp trực tiếp, vì thiết bị có thể giúp sắp xếp gặp gỡ thật và những tình huống quan trọng vẫn đòi hỏi kỹ năng giao tiếp trực tiếp.",
   "idea": "Khép lập luận: hoàn toàn không đồng ý thiết bị số làm mất kỹ năng trực tiếp; thiết bị giúp hẹn gặp, tình huống quan trọng vẫn cần giao tiếp trực tiếp",
   "words": ["completely disagree", "live interpersonal skills"],
   "structure": "Overall, I completely disagree that digital [nội dung] generally make people lose face-to-face skills, because devices can help arrange real meetings and important situations still require live interpersonal skills."}),
 ("de12", "largely_agree/conclusion",
  "Advertising is primarily designed to stimulate demand, often for non-essential purchases, even though it also informs consumers, supports competition and helps fund free media. I largely agree that advertising's main purpose is to stimulate demand, often for products people do not genuinely need.",
  {"en": "Overall, I largely agree that advertising's main purpose is to stimulate demand, often for products people do not genuinely need, even though it also informs consumers, supports competition and helps fund free media.",
   "vi": "Nhìn chung, tôi phần lớn đồng ý rằng mục đích chính của quảng cáo là kích thích nhu cầu, thường đối với sản phẩm người ta không thực sự cần, dù nó cũng thông tin cho người tiêu dùng, hỗ trợ cạnh tranh và giúp tài trợ truyền thông miễn phí.",
   "idea": "Khép lập luận: phần lớn đồng ý mục đích chính của quảng cáo là kích thích nhu cầu sản phẩm không thực sự cần",
   "words": ["largely agree", "stimulate demand"],
   "structure": "Overall, I largely agree that advertising's main [nội dung] is to stimulate demand, often for products people do not genuinely need, even though it also informs consumers, supports competition and helps fund free media."}),
 ("de12", "largely_disagree/conclusion",
  "I reject the description of advertising's main purpose as creating unnecessary demand, because many campaigns provide information that helps buyers meet existing needs. I largely disagree that advertising's main purpose is to sell unnecessary products.",
  {"en": "Overall, I largely disagree that advertising's main purpose is to sell unnecessary products, because many campaigns provide information that helps buyers meet existing, genuine needs.",
   "vi": "Nhìn chung, tôi phần lớn không đồng ý rằng mục đích chính của quảng cáo là bán sản phẩm không cần thiết, vì nhiều chiến dịch cung cấp thông tin giúp người mua đáp ứng nhu cầu có sẵn, thực sự.",
   "idea": "Khép lập luận: phần lớn không đồng ý mục đích chính của quảng cáo là bán đồ không cần; quảng cáo giúp đáp ứng nhu cầu thực sự",
   "words": ["largely disagree", "existing, genuine needs"],
   "structure": "Overall, I largely disagree that advertising's main [nội dung] is to sell unnecessary products, because many campaigns provide information that helps buyers meet existing, genuine needs."}),
 ("de12", "completely_agree/conclusion",
  "Advertising mainly increases sales of non-essential products by cultivating perceived emotional needs and creating incentives to buy more than originally planned. I completely agree that advertising mainly seeks to sell more non-essential products by giving optional goods emotional significance and using promotions to encourage extra purchases.",
  {"en": "Overall, I completely agree that advertising mainly seeks to sell more non-essential products, by giving optional goods emotional significance and using promotions to encourage purchases beyond what people originally planned.",
   "vi": "Nhìn chung, tôi hoàn toàn đồng ý rằng quảng cáo chủ yếu tìm cách bán thêm sản phẩm không thiết yếu, bằng cách gán ý nghĩa cảm xúc cho hàng hoá tuỳ chọn và dùng khuyến mãi để khuyến khích mua vượt kế hoạch ban đầu.",
   "idea": "Khép lập luận: hoàn toàn đồng ý quảng cáo chủ yếu bán thêm đồ không thiết yếu qua ý nghĩa cảm xúc và khuyến mãi",
   "words": ["completely agree", "sell more non-essential products"],
   "structure": "Overall, I completely agree that advertising mainly seeks to sell more non-essential [nội dung], by giving optional goods emotional significance and using promotions to encourage purchases beyond what people originally planned."}),
 ("de77", "largely_disagree/conclusion",
  "Government action is essential, but it cannot solve city housing shortages alone; private and community providers are also necessary contributors. I largely disagree that only government action can solve housing shortages.",
  {"en": "Overall, I largely disagree that only government action can solve housing shortages: government action is essential, but private developers and community providers are also necessary contributors.",
   "vi": "Nhìn chung, tôi phần lớn không đồng ý rằng chỉ hành động của chính phủ mới giải quyết được thiếu nhà ở: hành động của chính phủ thiết yếu, nhưng nhà phát triển tư nhân và nhà cung cấp cộng đồng cũng là bên đóng góp cần thiết.",
   "idea": "Khép lập luận: phần lớn không đồng ý chỉ chính phủ giải quyết được thiếu nhà; tư nhân và cộng đồng cũng cần thiết",
   "words": ["largely disagree", "also necessary contributors"],
   "structure": "Overall, I largely disagree that only government [nội dung] can solve housing shortages: government action is essential, but private developers and community providers are also necessary contributors."}),
 ("de77", "completely_disagree/conclusion",
  "I oppose relying on governments alone because private supply and community initiatives can complement public programmes; solving housing shortages requires collaboration among several contributors. I completely disagree that only governments can solve housing shortages.",
  {"en": "Overall, I completely disagree that only governments can solve housing shortages, because private supply and community initiatives can complement public programmes and an effective strategy needs several contributors.",
   "vi": "Nhìn chung, tôi hoàn toàn không đồng ý rằng chỉ chính phủ mới giải quyết được thiếu nhà ở, vì nguồn cung tư nhân và sáng kiến cộng đồng có thể bổ sung chương trình công và một chiến lược hiệu quả cần nhiều bên đóng góp.",
   "idea": "Khép lập luận: hoàn toàn không đồng ý chỉ chính phủ giải quyết được thiếu nhà; cần nhiều bên đóng góp",
   "words": ["completely disagree", "needs several contributors"],
   "structure": "Overall, I completely disagree that only governments can solve housing [nội dung], because private supply and community initiatives can complement public programmes and an effective strategy needs several contributors."}),
 ("de84", "largely_agree/conclusion",
  "Schools should teach financial literacy so every student has an opportunity to develop practical money skills, although curriculum time is limited and families also shape habits. I largely agree that schools should teach financial literacy so every student can develop practical money skills.",
  {"en": "Overall, I largely agree that schools should teach financial literacy so every student can develop practical money skills, although curriculum time is limited and families also shape money habits.",
   "vi": "Nhìn chung, tôi phần lớn đồng ý rằng trường học nên dạy hiểu biết tài chính để mọi học sinh phát triển kỹ năng tiền bạc thực tế, dù thời lượng chương trình hạn chế và gia đình cũng định hình thói quen tiền bạc.",
   "idea": "Khép lập luận: phần lớn đồng ý trường dạy hiểu biết tài chính cho mọi học sinh, dù thời lượng hạn chế",
   "words": ["largely agree", "practical money skills"],
   "structure": "Overall, I largely agree that schools should teach financial [nội dung] so every student can develop practical money skills, although curriculum time is limited and families also shape money habits."}),
 ("de84", "completely_agree/conclusion",
  "Practical financial education belongs in school because it prepares all students to manage money independently, and curriculum time must be found for it. I completely agree that schools should teach practical financial education to all students.",
  {"en": "Overall, I completely agree that schools should teach practical financial education to all students, because it prepares them to manage money independently and curriculum time must be found for it.",
   "vi": "Nhìn chung, tôi hoàn toàn đồng ý rằng trường học nên dạy giáo dục tài chính thực tế cho mọi học sinh, vì nó chuẩn bị cho các em quản lý tiền độc lập và phải tìm được thời lượng chương trình cho nó.",
   "idea": "Khép lập luận: hoàn toàn đồng ý dạy giáo dục tài chính thực tế cho mọi học sinh",
   "words": ["completely agree", "manage money independently"],
   "structure": "Overall, I completely agree that schools should teach practical financial [nội dung] to all students, because it prepares them to manage money independently and curriculum time must be found for it."}),
 ("de88", "largely_disagree/conclusion",
  "I do not expect face-to-face classes to disappear by 2050 because they retain a role in supervised practice and personal support, although technology will continue to change education. I largely disagree that face-to-face classroom teaching will disappear by 2050.",
  {"en": "Overall, I largely disagree that face-to-face classroom teaching will disappear by 2050, because it retains a role in supervised practice, social learning and personal support, although technology will continue to change education.",
   "vi": "Nhìn chung, tôi phần lớn không đồng ý rằng dạy học trực tiếp trong lớp sẽ biến mất vào năm 2050, vì nó vẫn giữ vai trò trong thực hành có giám sát, học tập xã hội và hỗ trợ cá nhân, dù công nghệ sẽ tiếp tục thay đổi giáo dục.",
   "idea": "Khép lập luận: phần lớn không đồng ý lớp trực tiếp biến mất năm 2050; vẫn cần thực hành giám sát, học xã hội, hỗ trợ cá nhân",
   "words": ["largely disagree", "supervised practice, social learning and personal support"],
   "structure": "Overall, I largely disagree that face-to-face classroom teaching will disappear by 2050, because it retains a role in supervised practice, social learning and personal support, although technology will continue to change [nội dung]."}),
 ("de88", "completely_disagree/conclusion",
  "Face-to-face classes will not disappear by 2050 because on-site support, equipment-based practice and social interaction still give them a lasting role. I completely disagree that face-to-face classes will disappear by 2050.",
  {"en": "Overall, I completely disagree that face-to-face classes will disappear by 2050, because on-site support, equipment-based practice and social interaction still give them a lasting role.",
   "vi": "Nhìn chung, tôi hoàn toàn không đồng ý rằng lớp học trực tiếp sẽ biến mất vào năm 2050, vì hỗ trợ tại chỗ, thực hành với thiết bị và tương tác xã hội vẫn cho chúng vai trò lâu dài.",
   "idea": "Khép lập luận: hoàn toàn không đồng ý lớp trực tiếp biến mất năm 2050; hỗ trợ tại chỗ, thực hành thiết bị, tương tác xã hội còn vai trò lâu dài",
   "words": ["completely disagree", "a lasting role"],
   "structure": "Overall, I completely disagree that face-to-face [nội dung] will disappear by 2050, because on-site support, equipment-based practice and social interaction still give them a lasting role."}),
 # ===== scan finds: de44 duplicated On balance, de36 largely dropped
 ("de44", "view_a_stronger/conclusion",
  "On balance, sport has an important social role because its health, community and youth-development benefits extend beyond leisure. On balance, those wider benefits outweigh the view that sport is merely a leisure activity.",
  {"en": "On balance, sport has an important role in society because it promotes physical health, social cohesion and youth development, benefits that extend well beyond leisure.",
   "vi": "Xét tổng thể, thể thao có vai trò quan trọng trong xã hội vì nó thúc đẩy sức khỏe thể chất, gắn kết xã hội và phát triển thanh niên, những lợi ích vượt xa giải trí.",
   "idea": "Khép lập luận: thể thao có vai trò quan trọng trong xã hội nhờ sức khỏe, gắn kết, phát triển thanh niên",
   "words": ["important role in society", "physical health, social cohesion and youth development"],
   "structure": "On balance, sport has an important role in [nội dung] because it promotes physical health, social cohesion and youth development, benefits that extend well beyond leisure."}),
 ("de36", "default/conclusion",
  "On balance, online news is a positive development because faster, broader access to information outweighs the risks created by misinformation.",
  {"en": "On balance, online news is largely a positive development, because faster, broader access to information outweighs the risks created by misinformation.",
   "vi": "Xét tổng thể, tin tức trực tuyến phần lớn là thay đổi tích cực, vì khả năng tiếp cận thông tin nhanh và rộng hơn vượt những rủi ro do thông tin sai lệch gây ra.",
   "idea": "Khép lập luận: tin tức trực tuyến phần lớn tích cực vì tiếp cận nhanh, rộng vượt rủi ro thông tin sai lệch",
   "words": ["largely a positive development", "faster, broader access to information"],
   "structure": "On balance, online [nội dung] is largely a positive development, because faster, broader access to information outweighs the risks created by misinformation."}),
]

# Hand-written cue completions: (prompt, old cue, new cue). Applied
# only where new cue is verbatim in that record's EN.
CUE_PAIRS = [
 # E blocking 2025
 ("de45", "give children", "give children without a family car a regular journey"),
 ("de45", "replace several separate car", "replace several separate car journeys"),
 ("de77", "water services and public transport", "roads, water services and public transport"),
 ("de104", "feeling and first impressions", "gut feeling and first impressions"),
 # E minor sampled routes, list truncation hand-completed
 ("de35", "fragile ecosystems", "fragile ecosystems and local communities"),
 ("de35", "pressure on residents", "pressure on residents or ecosystems"),
 ("de112", "scientific methods to test ideas", "scientific methods to test ideas, evaluate evidence and develop technologies"),
 ("de112", "might help pupils compare water samples", "help pupils compare water samples and design a small study"),
 ("de46", "same payment account", "same payment account or device"),
 ("de42", "rhythms or spatial patterns", "complex rhythms or spatial patterns"),
 ("de3", "technical occupation", "a trade or technical occupation"),
 ("de3", "afford several years", "afford several years without paid employment"),
 ("de46", "several providers", "several providers and jurisdictions"),
 ("de10", "focused study", "focused study and rigorous training"),
 ("de77", "organise shared ownership", "organise shared ownership or below-market rentals"),
 ("de71", "freight demand", "travel and freight demand"),
 ("de71", "reduce emissions from journeys", "reduce emissions from journeys that people cannot reasonably avoid"),
 # scan 1a comma-suffix list cues, first item restored
 ("de17", "opening hours and accessibility", "location, opening hours and accessibility"),
 ("de41", "storytelling and interactive experiences", "engaging displays, storytelling and interactive experiences"),
 ("de46", "identity theft, and online fraud", "Cybercrime, identity theft, and online fraud"),
 ("de46", "detection and prevention", "monitoring, detection and prevention"),
 ("de50", "device-free access and cultural significance", "physical reading experience, device-free access and cultural significance"),
 ("de52", "connectivity and skills", "suitable devices, connectivity and skills"),
 ("de58", "airtime and staffing", "space, airtime and staffing"),
 ("de58", "accuracy and scrutiny of power", "public importance, accuracy and scrutiny of power"),
 ("de59", "activities and social interaction", "settings, activities and social interaction"),
 ("de63", "exercise and social contact", "sleep, exercise and social contact"),
 ("de70", "crime, and social instability", "severe health problems, crime, and social instability"),
 ("de78", "facial expression and pauses", "tone of voice, facial expression and pauses"),
 ("de82", "plastic and food waste", "paper, plastic and food waste"),
 ("de97", "occupational skills and employability", "literacy, occupational skills and employability"),
 ("de98", "painters and writers", "Musicians, painters and writers"),
 ("de106", "migration and longevity", "overall births, migration and longevity"),
 ("de109", "meals and basic health", "company, meals and basic health checks"),
 ("de112", "creativity and communication", "critical thinking, creativity and communication"),
 ("de112", "entrepreneurs and communicators", "designers, entrepreneurs and communicators"),
 ("de114", "coursework and revision themselves", "reading, coursework and revision"),
 # scan 1b comma cue, final list item restored
 ("de44", "promotes physical health, social cohesion", "promotes physical health, social cohesion and youth development"),
 ("de68", "stigma, exclusion", "stigma, exclusion and lack of housing or work after release"),
 ("de91", "cleaner air, safer streets", "cleaner air, safer streets and a better quality of life"),
 ("de95", "genetics, living conditions", "genetics, living conditions and access to medical care"),
 ("de108", "borders, reparations", "determined borders, reparations and whether former enemies would fight again"),
 # scan 1c modifier before and-cue restored
 ("de7", "literacy and numeracy skills", "strong literacy and numeracy skills"),
 ("de12", "legitimate and necessary functions", "several legitimate and necessary functions"),
 ("de25", "tutoring and elite schools", "private tutoring and elite schools"),
 ("de29", "adult guidance and supervision", "consistent adult guidance and supervision"),
 ("de39", "health and environmental benefits", "significant health and environmental benefits"),
 ("de39", "signage and driver education", "Dedicated bike lanes, better signage and driver education"),
 ("de39", "signals and safe road", "signals and safe road positioning"),
 ("de39", "infrastructure and shared education", "safer infrastructure and shared education"),
 ("de47", "economic and cultural advantages", "significant economic and cultural advantages"),
 ("de72", "training and resilience", "consistent training and resilience"),
 ("de86", "medical and engineering places", "free medical and engineering places"),
 ("de88", "devices, connectivity and support", "suitable devices, connectivity and support"),
 ("de91", "environmental and social benefits", "substantial environmental and social benefits"),
 ("de94", "pitches and low-cost coaching", "school clubs, local pitches and low-cost coaching"),
 # ditransitive / severed-object scan
 ("de71", "give operators", "give operators stronger grounds to improve rail frequency and capacity"),
 ("de86", "give qualified students", "give qualified students from lower-income homes a viable route into costly professional training"),
 ("de66", "offer a quicker", "offer a quicker start than a degree"),
 ("de93", "offer regular blood-pressure", "offer regular blood-pressure screening"),
 ("de88", "offer timely reassurance", "offer timely reassurance and tailored explanations"),
 ("de113", "offer safe walking groups", "offer safe walking groups and beginner exercise sessions"),
 ("de65", "give people relationships", "give people relationships, responsibilities and achievements"),
 ("de11", "give workers clearer control", "give workers clearer control over how to support dependants"),
 # modifier-head severed scan
 ("de18", "preparing a science", "preparing a science display"),
 ("de21", "reduced family", "reduced family time"),
 ("de36", "Social media", "Social media algorithms"),
 ("de45", "replacing every manageable family", "replacing every manageable family school run"),
 ("de53", "the tax", "the tax base"),
 ("de58", "investigation into misuse of school", "investigation into misuse of school funds"),
 ("de60", "Compulsory language", "Compulsory language classes"),
 ("de68", "offering job", "offering job placement services"),
 ("de97", "Keeping a school", "Keeping a school place"),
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
    unmatched = []
    for pid, path_contains, old_en, fields in EDITS:
        matched = already = 0
        for path, r in records(data, pid):
            if path_contains and path_contains not in path:
                continue
            is_old = r["en"] == old_en
            is_new = "en" in fields and r["en"] == fields["en"]
            if is_old or is_new:
                if is_old and not all(r.get(f) == v for f, v in fields.items()):
                    matched += 1
                else:
                    already += 1
                for f, new in fields.items():
                    if r.get(f) != new:
                        changes.append((path, f))
                        r[f] = new
        print(f"{pid} edit matched={matched} already={already} :: {old_en[:70]}")
        if not matched and not already:
            unmatched.append(f"{pid} [{path_contains}]: {old_en}")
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
        if skipped:
            unmatched.append(f"{pid} cue skipped={skipped}: {old_cue!r} -> {new_cue!r}")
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
    print(f"changes={len(changes)} touched_records={len(touched)} "
          f"errors={len(errors)} unmatched={len(unmatched)}")
    for e in errors + unmatched:
        print("ERR", e, file=sys.stderr)
    if errors or unmatched:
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
