#!/usr/bin/env python3
"""Round 35 HAND-EDIT fixer — source 2025 only (2025.json), base 7d275c5.

Owner order: rules ONLY scan candidates; every final string below was
hand-written per record (EN/VI/idea/words/structure/title/label). No
text generation: literal exact replacements (full-record rewrites keyed
by prompt + optional path filter + exact old EN; hand-written cue pairs
applied only where the new cue is a verbatim word-boundary substring of
that record's EN; hand-written VI/idea substring pairs; route-label
substring pairs). Idempotent: second run reports zero changes.
No commit/push/overlay/JS. Tab1 paraphrases/analysis and Tab4
chains/position are overlay-owned, not here (de66 Tab1 analysis line
and de54 Tab1 erode wording noted for overlay worker).

Round29 readers: A stance2025 (de66 all-stance collapse + de54 intro1
attribution BLOCKING; minors de47/113/42/32/94/61/105/112/10/7,
quantifier softenings, duplicated conclusions), E alt (de46 list
boundary, de68 title+particle, de56 cue object BLOCKING; weak/fragment
cues, shorthand labels, VI shifts in sampled 2025 routes), D tab3
(overlay/JS-owned; chunk records 2025 source EN unchanged).

Corpus scans (scratch ~/workspace/.r35h25/scan*.txt):
- integrated vs stronger intro2/conclusion Jaccard>=0.22: 13 candidate
  pairs hand-read; true collapses de66 (known), de48 A==integrated,
  de63 integrated==A, de40 B~integrated conditional; de44/de67
  near, differentiated; de1/de50/de22 false. Identical body1 topics
  integrated==view_b in 23 prompts = attributed view-A presentation
  by design, false; no identical body2 topics.
- cue complement: verb-final cues + spend/give patterns hand-read;
  true positives in CUE_PAIRS (give X missing Y, excludes/reduce/
  restrict/show/leaves/damages/marks/outweighs/targets/signals).
- structure particle deletion: 43 candidates; hyphen compounds
  (drop-off/one-off/trade-off/well-off/blacked-out) false, verb
  particles back/away hand-fixed in EDITS structure rewrites.
- list boundary: 21 candidates; true merges de46/de53/de61/de92/
  de93/de102 hand-fixed, rest retain visible list items, false.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"

# (prompt, path_contains_or_None, exact old EN, {field: hand-written new})
EDITS = [
 # ===== de66 BLOCKING: A commits best generally, B commits no longer
 # true (alternatives equal/better for most), integrated by-career split
 ("de66", "view_a_stronger/intro",
  "While some argue that alternative pathways can better suit many goals, I believe university remains the best route for many careers because it provides structured knowledge, recognised qualifications and professional networks.",
  {"en": "While some argue that this is no longer true and that alternatives now serve most people as well as or better than university, I believe a university education remains the best way to become successful in life in general, because it combines structured knowledge, recognised qualifications and professional networks in a single route.",
   "vi": "Dù một số người cho rằng điều này không còn đúng và các lựa chọn thay thế nay phục vụ hầu hết mọi người tốt ngang hoặc hơn đại học, tôi tin giáo dục đại học vẫn là cách tốt nhất để thành công trong cuộc sống nói chung, vì nó kết hợp kiến thức có hệ thống, bằng cấp được công nhận và mạng lưới nghề nghiệp trong một lộ trình duy nhất.",
   "idea": "Lập trường của bài: đối thủ nói đại học không còn là cách tốt nhất; bài khẳng định đại học vẫn là cách tốt nhất nói chung nhờ kết hợp kiến thức, bằng cấp và mạng lưới",
   "words": ["best way to become successful in life in general", "recognised qualifications"],
   "structure": "While some argue that this is no longer true and that alternatives now serve most people as well as or better than university, I believe a university [nội dung] remains the best way to become successful in life in general, because it combines structured [nội dung], recognised qualifications and professional networks in a single route."}),
 ("de66", "view_a_stronger/conclusion",
  "On balance, university remains the best route to success in many careers because it provides specialised knowledge, recognised credentials and professional networks, even though alternative paths can also succeed.",
  {"en": "On balance, university remains the best route to success in general: alternatives can work, and occasionally work brilliantly, but none matches the combination of knowledge, credentials and networks a degree provides.",
   "vi": "Xét tổng thể, đại học vẫn là con đường tốt nhất tới thành công nói chung: các lựa chọn thay thế có thể hiệu quả, đôi khi rất hiệu quả, nhưng không lựa chọn nào sánh được sự kết hợp kiến thức, văn bằng và mạng lưới mà một tấm bằng mang lại.",
   "idea": "Khép lập luận: đại học vẫn là con đường tốt nhất nói chung; lựa chọn thay thế có thể hiệu quả nhưng không sánh được tổ hợp kiến thức, văn bằng, mạng lưới",
   "words": ["best route to success in general", "none matches the combination"],
   "structure": "On balance, university remains the best [nội dung] to success in general: alternatives can work, and occasionally work brilliantly, but none matches the combination of [nội dung], credentials and networks a degree provides."}),
 ("de66", "view_a_stronger/body1",
  "Those who stress alternatives to university argue that university is not the best route for everyone because alternatives can better fit their skills, resources and career goals.",
  {"en": "Those who hold the opposing view argue that university is no longer the best way to succeed, because vocational training, entrepreneurship and work experience now serve most people as well as or better than a degree.",
   "vi": "Người giữ quan điểm đối lập cho rằng đại học không còn là cách tốt nhất để thành công, vì đào tạo nghề, khởi nghiệp và kinh nghiệm làm việc nay phục vụ hầu hết mọi người tốt ngang hoặc hơn một tấm bằng.",
   "idea": "Luận điểm chính: quan điểm đối lập nói đại học không còn là cách tốt nhất; đào tạo nghề, khởi nghiệp, kinh nghiệm phục vụ hầu hết mọi người ngang hoặc hơn bằng cấp",
   "words": ["no longer the best way to succeed", "as well as or better than a degree"],
   "structure": "Those who hold the opposing [nội dung] argue that university is no longer the best way to succeed, because vocational training, entrepreneurship and work experience now serve most people as well as or better than a degree."}),
 ("de66", "view_a_stronger/body2",
  "I believe that a university education provides essential knowledge, credentials, and networks that significantly boost career prospects.",
  {"en": "I believe a university education remains the best way to become successful in life in general, because it provides essential knowledge, credentials and networks that no alternative route combines.",
   "vi": "Tôi tin giáo dục đại học vẫn là cách tốt nhất để thành công trong cuộc sống nói chung, vì nó cung cấp kiến thức thiết yếu, văn bằng và mạng lưới mà không lộ trình thay thế nào kết hợp được.",
   "idea": "Luận điểm chính: đại học vẫn là cách tốt nhất nói chung nhờ tổ hợp kiến thức, văn bằng, mạng lưới không lộ trình nào khác có đủ",
   "words": ["best way to become successful in life in general", "no alternative route combines"],
   "structure": "I believe a university [nội dung] remains the best way to become successful in life in general, because it provides essential [nội dung], credentials and networks that no alternative route combines."}),
 ("de66", "view_b_stronger/intro",
  "Although university is the strongest route into professions that require a degree, I do not regard it as the best route for everyone; vocational training, entrepreneurship and work experience can better match other goals.",
  {"en": "Although university is still presented as the best way to become successful in life, I believe this is no longer true: for most people, vocational training, entrepreneurship and work experience now lead to success as reliably as, or more reliably than, a degree.",
   "vi": "Dù đại học vẫn được coi là cách tốt nhất để thành công trong cuộc sống, tôi tin điều này không còn đúng: với hầu hết mọi người, đào tạo nghề, khởi nghiệp và kinh nghiệm làm việc nay dẫn tới thành công đáng tin cậy ngang hoặc hơn một tấm bằng.",
   "idea": "Lập trường của bài: đại học không còn là cách tốt nhất; với hầu hết mọi người, đào tạo nghề, khởi nghiệp, kinh nghiệm đáng tin cậy ngang hoặc hơn bằng cấp",
   "words": ["this is no longer true", "as reliably as, or more reliably than, a degree"],
   "structure": "Although university is still presented as the best way to become successful in life, I believe this is no longer true: for most [nội dung], vocational training, entrepreneurship and work experience now lead to success as reliably as, or more reliably than, a degree."}),
 ("de66", "view_b_stronger/conclusion",
  "University is not the best route for everyone: practical skills, entrepreneurship and work experience can better fit goals that do not require a degree.",
  {"en": "On balance, a university education is no longer the best way to become successful in life, because alternatives now match or beat it for most people while avoiding years of fees and delayed earnings.",
   "vi": "Xét tổng thể, giáo dục đại học không còn là cách tốt nhất để thành công trong cuộc sống, vì các lựa chọn thay thế nay ngang bằng hoặc vượt nó đối với hầu hết mọi người, đồng thời tránh nhiều năm học phí và thu nhập bị trì hoãn.",
   "idea": "Khép lập luận: đại học không còn là cách tốt nhất; lựa chọn thay thế ngang hoặc vượt nó với hầu hết mọi người và tránh học phí, trì hoãn thu nhập",
   "words": ["no longer the best way to become successful in life", "match or beat it for most people"],
   "structure": "On balance, a university [nội dung] is no longer the best way to become successful in life, because alternatives now match or beat it for most people while avoiding years of fees and delayed earnings."}),
 ("de66", "view_b_stronger/body1",
  "Supporters of university education argue that a university education provides essential knowledge, credentials, and networks that significantly boost career prospects.",
  {"en": "Supporters of university education argue that it remains the best way to become successful in life in general, because it provides essential knowledge, credentials and networks.",
   "vi": "Người ủng hộ giáo dục đại học cho rằng nó vẫn là cách tốt nhất để thành công trong cuộc sống nói chung, vì nó cung cấp kiến thức thiết yếu, văn bằng và mạng lưới.",
   "idea": "Luận điểm chính: quan điểm ủng hộ đại học nói nó vẫn là cách tốt nhất nói chung nhờ kiến thức, văn bằng, mạng lưới",
   "words": ["best way to become successful in life in general", "essential knowledge, credentials and networks"],
   "structure": "Supporters of university [nội dung] argue that it remains the best way to become successful in life in general, because it provides essential [nội dung], credentials and networks."}),
 ("de66", "view_b_stronger/body2",
  "I believe university is not the best route for everyone, because credible vocational and work-based paths can better match some people's goals.",
  {"en": "I believe a university education is no longer the best way to become successful in life, because credible vocational and work-based paths now serve most people as well as or better than a degree.",
   "vi": "Tôi tin giáo dục đại học không còn là cách tốt nhất để thành công trong cuộc sống, vì các lộ trình nghề nghiệp và học tại nơi làm việc đáng tin cậy nay phục vụ hầu hết mọi người tốt ngang hoặc hơn một tấm bằng.",
   "idea": "Luận điểm chính: đại học không còn là cách tốt nhất; lộ trình nghề và học tại nơi làm việc phục vụ hầu hết mọi người ngang hoặc hơn bằng cấp",
   "words": ["no longer the best way to become successful in life", "as well as or better than a degree"],
   "structure": "I believe a university [nội dung] is no longer the best way to become successful in life, because credible vocational and work-based paths now serve most people as well as or better than a degree."}),
 ("de66", "integrated/intro",
  "University remains the strongest route for careers that require advanced academic or professional training, but vocational education, entrepreneurship and workplace progression can lead to success in fields where a degree is not essential.",
  {"en": "Neither claim holds for everyone: university is the strongest route where a career requires advanced academic or professional training, whereas vocational education, entrepreneurship and workplace progression are equally good or better where a degree is not essential.",
   "vi": "Không khẳng định nào đúng cho mọi người: đại học là con đường mạnh nhất khi nghề nghiệp đòi hỏi đào tạo học thuật hoặc chuyên môn nâng cao, trong khi giáo dục nghề, khởi nghiệp và thăng tiến tại nơi làm việc tốt ngang hoặc hơn khi bằng cấp không thiết yếu.",
   "idea": "Lập trường của bài: chia theo nghề — đại học mạnh nhất khi nghề đòi hỏi đào tạo nâng cao, lựa chọn khác ngang hoặc hơn khi bằng không thiết yếu",
   "words": ["Neither claim holds for everyone", "where a degree is not essential"],
   "structure": "Neither claim holds for everyone: [nội dung] is the strongest route where a career requires advanced academic or professional training, whereas vocational education, entrepreneurship and workplace progression are equally good or better where a degree is not essential."}),
 ("de66", "integrated/conclusion",
  "A degree remains essential for professions that require advanced academic training, but success outside those fields can also come through vocational education, entrepreneurship and workplace progression.",
  {"en": "The answer therefore depends on the career: a degree remains essential for professions requiring advanced academic training, while success in other fields is just as reachable through vocational education, entrepreneurship and workplace progression.",
   "vi": "Vì vậy đáp án phụ thuộc vào nghề nghiệp: tấm bằng vẫn thiết yếu cho các nghề đòi hỏi đào tạo học thuật nâng cao, trong khi thành công ở các lĩnh vực khác cũng đạt được qua giáo dục nghề, khởi nghiệp và thăng tiến tại nơi làm việc.",
   "idea": "Khép lập luận: đáp án phụ thuộc nghề — bằng thiết yếu cho nghề đào tạo nâng cao, lĩnh vực khác thành công qua giáo dục nghề, khởi nghiệp, thăng tiến",
   "words": ["depends on the career", "just as reachable through vocational education"],
   "structure": "The answer therefore depends on the [nội dung]: a degree remains essential for professions requiring advanced academic training, while success in other fields is just as reachable through vocational education, entrepreneurship and workplace progression."}),
 ("de66", "integrated/body1",
  "Supporters of university education argue that a university education provides essential knowledge, credentials, and networks that significantly boost career prospects.",
  {"en": "For careers requiring advanced academic or professional training, university remains the strongest route, because it provides essential knowledge, credentials and supervised preparation.",
   "vi": "Với các nghề đòi hỏi đào tạo học thuật hoặc chuyên môn nâng cao, đại học vẫn là con đường mạnh nhất, vì nó cung cấp kiến thức thiết yếu, văn bằng và sự chuẩn bị có giám sát.",
   "idea": "Luận điểm chính: nghề đòi hỏi đào tạo nâng cao thì đại học mạnh nhất nhờ kiến thức, văn bằng, chuẩn bị có giám sát",
   "words": ["strongest route", "supervised preparation"],
   "structure": "For careers requiring advanced academic or professional training, university remains the strongest route, because it provides essential [nội dung], credentials and supervised preparation."}),
 ("de66", "integrated/body2",
  "Those who stress alternatives to university argue that university is not the best route for everyone because alternatives can better fit their skills, resources and career goals.",
  {"en": "For fields where a degree is not essential, vocational education, entrepreneurship and workplace progression can lead to success just as reliably.",
   "vi": "Với các lĩnh vực mà bằng cấp không thiết yếu, giáo dục nghề, khởi nghiệp và thăng tiến tại nơi làm việc có thể dẫn tới thành công đáng tin cậy không kém.",
   "idea": "Luận điểm chính: lĩnh vực bằng không thiết yếu thì giáo dục nghề, khởi nghiệp, thăng tiến dẫn tới thành công không kém",
   "words": ["where a degree is not essential", "just as reliably"],
   "structure": "For fields where a degree is not essential, vocational [nội dung], entrepreneurship and workplace progression can lead to success just as reliably."}),
 # ===== de54 BLOCKING intro1 both views attributed (all stances)
 ("de54", None,
  "Closer commercial and cultural ties between nations bring many benefits, some argue, but they may also erode national identity.",
  {"en": "Closer business and cultural contact between countries brings many benefits, some people believe, while others argue that it can lead to a loss of national identity.",
   "vi": "Tiếp xúc thương mại và văn hoá gần gũi hơn giữa các quốc gia mang lại nhiều lợi ích, một số người tin như vậy, trong khi những người khác cho rằng nó có thể dẫn tới sự mất đi bản sắc dân tộc.",
   "idea": "Diễn đạt lại đề: một số người tin tiếp xúc thương mại, văn hoá gần gũi hơn mang lại nhiều lợi ích; người khác cho rằng nó có thể làm mất bản sắc dân tộc",
   "words": ["business and cultural contact", "loss of national identity"],
   "structure": "Closer business and cultural [nội dung] between countries brings many benefits, some people believe, while others argue that it can lead to a loss of national identity."}),
 # ===== corpus true collapses: de48 A primary vs integrated shared vs B primary
 ("de48", "view_a_stronger/intro",
  "Although governments should ensure that citizens have access to healthy food and lifestyles, I believe individuals should take responsibility for their everyday diet and activity choices, while recognising that income, illness and living conditions also affect health.",
  {"en": "Although governments can help by ensuring access to healthy food and lifestyles, I believe responsibility lies mainly with individuals, whose everyday diet and activity choices determine their health far more than policy does.",
   "vi": "Dù chính phủ có thể hỗ trợ bằng cách bảo đảm tiếp cận thực phẩm và lối sống lành mạnh, tôi tin trách nhiệm chủ yếu thuộc về cá nhân, vì lựa chọn ăn uống và vận động hằng ngày của họ quyết định sức khỏe nhiều hơn chính sách.",
   "idea": "Lập trường của bài: trách nhiệm chủ yếu thuộc cá nhân; chính phủ chỉ hỗ trợ tiếp cận",
   "words": ["responsibility lies mainly with individuals", "far more than policy does"],
   "structure": "Although governments can help by ensuring access to healthy food and lifestyles, I believe responsibility lies mainly with [nội dung], whose everyday diet and activity choices determine their health far more than policy does."}),
 ("de48", "view_a_stronger/conclusion",
  "On balance, individuals are responsible for their own health and diet, while governments should still ensure that citizens have access to healthy food and lifestyles by reducing the income and environmental barriers that make healthy choices difficult.",
  {"en": "On balance, individuals bear the main responsibility for their own health and diet; governments should remove the barriers that make healthy choices difficult, but that supporting role does not transfer responsibility away from the person making the choices.",
   "vi": "Xét tổng thể, cá nhân chịu trách nhiệm chính về sức khỏe và chế độ ăn của mình; chính phủ nên gỡ bỏ rào cản khiến lựa chọn lành mạnh trở nên khó, nhưng vai trò hỗ trợ đó không chuyển trách nhiệm khỏi người đưa ra lựa chọn.",
   "idea": "Khép lập luận: cá nhân chịu trách nhiệm chính; chính phủ gỡ rào cản nhưng không nhận thay trách nhiệm",
   "words": ["bear the main responsibility", "does not transfer responsibility"],
   "structure": "On balance, individuals bear the main responsibility for their own [nội dung] and diet; governments should remove the barriers that make healthy choices difficult, but that supporting role does not transfer responsibility away from the person making the choices."}),
 ("de48", "view_a_stronger/body2",
  "I believe individuals should take responsibility for the everyday health choices they can control, while public policy addresses barriers such as cost and access.",
  {"en": "I believe individuals bear the main responsibility for the everyday health choices they can control, and public policy can only support those choices, not make them.",
   "vi": "Tôi tin cá nhân chịu trách nhiệm chính về những lựa chọn sức khỏe hằng ngày mà họ kiểm soát được, và chính sách công chỉ có thể hỗ trợ chứ không thể đưa ra lựa chọn thay họ.",
   "idea": "Luận điểm chính: cá nhân chịu trách nhiệm chính; chính sách chỉ hỗ trợ, không chọn thay",
   "words": ["bear the main responsibility", "not make them"],
   "structure": "I believe individuals bear the main responsibility for the everyday health [nội dung] they can control, and public policy can only support those choices, not make them."}),
 ("de48", "integrated/intro",
  "Individuals remain responsible for their everyday diet and lifestyle choices, while governments should ensure that citizens have access to healthy food and lifestyles by making healthy choices affordable, accessible and clearly supported by public-health policy.",
  {"en": "Responsibility is genuinely shared: individuals control their everyday diet and lifestyle choices, while governments must ensure citizens have access to healthy food and lifestyles by making healthy choices affordable, accessible and clearly supported by public-health policy.",
   "vi": "Trách nhiệm thực sự được chia sẻ: cá nhân kiểm soát lựa chọn ăn uống và lối sống hằng ngày, trong khi chính phủ phải bảo đảm công dân tiếp cận thực phẩm và lối sống lành mạnh bằng cách làm lựa chọn lành mạnh phải chăng, dễ tiếp cận và được chính sách y tế công cộng hỗ trợ rõ ràng.",
   "idea": "Lập trường của bài: trách nhiệm chia sẻ thật sự giữa cá nhân và chính phủ",
   "words": ["Responsibility is genuinely shared", "governments must ensure"],
   "structure": "Responsibility is genuinely shared: [nội dung] control their everyday diet and lifestyle choices, while governments must ensure citizens have access to healthy food and lifestyles by making healthy choices affordable, accessible and clearly supported by public-health policy."}),
 ("de48", "integrated/conclusion",
  "Individual choices and public policy can reinforce each other: people manage daily habits while governments ensure that citizens have access to healthy food and lifestyles by making healthier options affordable, accessible and easier to identify.",
  {"en": "Neither side can do the job alone: individual choices and public policy must reinforce each other, with people managing daily habits while governments ensure citizens have access to healthy food and lifestyles.",
   "vi": "Không bên nào tự làm được việc này: lựa chọn cá nhân và chính sách công phải củng cố lẫn nhau, khi người dân quản lý thói quen hằng ngày còn chính phủ bảo đảm công dân tiếp cận thực phẩm và lối sống lành mạnh.",
   "idea": "Khép lập luận: không bên nào tự làm được; lựa chọn cá nhân và chính sách phải củng cố lẫn nhau",
   "words": ["Neither side can do the job alone", "must reinforce each other"],
   "structure": "Neither side can do the job alone: individual [nội dung] and public policy must reinforce each other, with people managing daily habits while governments ensure citizens have access to healthy food and lifestyles."}),
 ("de48", "view_b_stronger/conclusion",
  "On balance, individuals remain responsible for their daily choices, but governments should ensure that citizens have access to healthy food and lifestyles by changing the conditions that make healthy choices possible at scale.",
  {"en": "On balance, governments bear the main responsibility: they should ensure citizens have access to healthy food and lifestyles by changing the conditions that make healthy choices possible at scale, because individual effort cannot overcome unaffordable food or unsafe environments.",
   "vi": "Xét tổng thể, chính phủ chịu trách nhiệm chính: họ nên bảo đảm công dân tiếp cận thực phẩm và lối sống lành mạnh bằng cách thay đổi điều kiện để lựa chọn lành mạnh khả thi ở quy mô lớn, vì nỗ lực cá nhân không thể vượt qua thực phẩm quá đắt hay môi trường không an toàn.",
   "idea": "Khép lập luận: chính phủ chịu trách nhiệm chính vì nỗ lực cá nhân không vượt được thực phẩm đắt, môi trường không an toàn",
   "words": ["governments bear the main responsibility", "cannot overcome unaffordable food"],
   "structure": "On balance, governments bear the main responsibility: they should ensure citizens have access to healthy [nội dung] and lifestyles by changing the conditions that make healthy choices possible at scale, because individual effort cannot overcome unaffordable food or unsafe environments."}),
 # de63 integrated was A (content stronger) -> interaction, no ranking
 ("de63", "integrated/intro",
  "Both what children watch and how long they watch it matter, but at a comparable viewing duration content matters more: harmful material can directly shape attitudes and behaviour, while excessive viewing time sets the level of exposure and can displace sleep, study, exercise and social interaction.",
  {"en": "What children watch and how long they watch it work together rather than one dominating the other: content supplies the attitudes and behaviour children may copy, while duration decides how deeply that influence is reinforced and what healthier activities it displaces.",
   "vi": "Nội dung trẻ xem và thời lượng xem tác động cùng nhau thay vì một yếu tố lấn át yếu tố kia: nội dung cung cấp thái độ và hành vi trẻ có thể bắt chước, còn thời lượng quyết định ảnh hưởng ấy được củng cố sâu đến đâu và nó lấn át những hoạt động lành mạnh nào.",
   "idea": "Lập trường của bài: nội dung và thời lượng tác động cùng nhau, không yếu tố nào lấn át; nội dung cho mẫu bắt chước, thời lượng quyết định độ củng cố",
   "words": ["work together rather than one dominating the other", "how deeply that influence is reinforced"],
   "structure": "What children watch and how long they watch it work together rather than one dominating the other: [nội dung] supplies the attitudes and behaviour children may copy, while duration decides how deeply that influence is reinforced and what healthier activities it displaces."}),
 ("de63", "integrated/conclusion",
  "Children's television habits should be judged by both content and duration, but content is the stronger influence at a comparable viewing duration because harmful material can shape behaviour, while excessive viewing can crowd out sleep, study, exercise and social contact.",
  {"en": "Children's television habits should therefore be judged by content and duration together, since neither influence is generally stronger: harmful material shapes what children learn, and excessive viewing determines how much of it they absorb and what it crowds out.",
   "vi": "Vì vậy thói quen xem truyền hình của trẻ nên được đánh giá bằng cả nội dung lẫn thời lượng, vì không ảnh hưởng nào mạnh hơn nói chung: nội dung có hại định hình điều trẻ học, còn xem quá nhiều quyết định trẻ tiếp nhận bao nhiêu và nó lấn át điều gì.",
   "idea": "Khép lập luận: đánh giá cả nội dung lẫn thời lượng; không ảnh hưởng nào mạnh hơn nói chung",
   "words": ["neither influence is generally stronger", "how much of it they absorb"],
   "structure": "Children's television habits should therefore be judged by [nội dung] and duration together, since neither influence is generally stronger: harmful material shapes what children learn, and excessive viewing determines how much of it they absorb and what it crowds out."}),
 # de40 B was integrated-conditional -> B commits waste/not every town
 ("de40", "view_b_stronger/intro",
  "While some emphasise free libraries' role in reducing unequal access to knowledge, I believe wider online access weakens the case for a separate library in every town, particularly where local demand is low.",
  {"en": "While some emphasise free libraries' role in reducing unequal access to knowledge, I believe building a free library in every town is now a waste of money, because information is available online and the funds would do more good spent on digital access.",
   "vi": "Dù một số người nhấn mạnh vai trò của thư viện miễn phí trong việc giảm bất bình đẳng tiếp cận tri thức, tôi tin xây thư viện miễn phí ở mọi thị trấn nay là lãng phí tiền, vì thông tin có trên mạng và kinh phí sẽ hữu ích hơn nếu chi cho tiếp cận số.",
   "idea": "Lập trường của bài: thư viện miễn phí ở mọi thị trấn là lãng phí; nên chi cho tiếp cận số",
   "words": ["a waste of money", "spent on digital access"],
   "structure": "While some emphasise free libraries' role in reducing unequal access to knowledge, I believe building a free [nội dung] in every town is now a waste of money, because information is available online and the funds would do more good spent on digital access."}),
 ("de40", "view_b_stronger/conclusion",
  "On balance, online information weakens the case for a separate library in every town; investment should reflect actual demand while still supporting people who face digital barriers.",
  {"en": "On balance, a free library in every town is a waste of money in the internet age; public funds should instead widen digital access, which reaches residents wherever they live.",
   "vi": "Xét tổng thể, thư viện miễn phí ở mọi thị trấn là lãng phí tiền trong thời đại internet; kinh phí công nên dùng để mở rộng tiếp cận số, thứ đến được với cư dân dù họ sống ở đâu.",
   "idea": "Khép lập luận: thư viện ở mọi thị trấn là lãng phí; kinh phí nên mở rộng tiếp cận số",
   "words": ["a waste of money in the internet age", "widen digital access"],
   "structure": "On balance, a free [nội dung] in every town is a waste of money in the internet age; public funds should instead widen digital access, which reaches residents wherever they live."}),
 ("de40", "view_b_stronger/body2",
  "I believe wider online access reduces the need for separate library buildings, especially where local use is low.",
  {"en": "I believe a separate library building in every town is no longer justified, because online access now meets most information needs at far lower cost.",
   "vi": "Tôi tin một tòa thư viện riêng ở mọi thị trấn không còn hợp lý, vì tiếp cận trực tuyến nay đáp ứng hầu hết nhu cầu thông tin với chi phí thấp hơn nhiều.",
   "idea": "Luận điểm chính: thư viện riêng ở mọi thị trấn không còn hợp lý vì trực tuyến đáp ứng nhu cầu rẻ hơn nhiều",
   "words": ["no longer justified", "at far lower cost"],
   "structure": "I believe a separate [nội dung] building in every town is no longer justified, because online access now meets most information needs at far lower cost."}),
 ("de40", "view_a_stronger/conclusion",
  "On balance, free public libraries remain important because they provide equitable access, community support and opportunities for lifelong learning that online information alone does not fully replace. On balance, that public value outweighs the case for relying on online information alone.",
  {"en": "On balance, free public libraries remain essential in every town because they provide equitable access, community support and opportunities for lifelong learning that online information alone does not replace.",
   "vi": "Xét tổng thể, thư viện công miễn phí vẫn thiết yếu ở mọi thị trấn vì tạo khả năng tiếp cận công bằng, hỗ trợ cộng đồng và cơ hội học suốt đời mà thông tin trực tuyến đơn thuần không thay thế được.",
   "idea": "Khép lập luận: thư viện công miễn phí thiết yếu ở mọi thị trấn; trực tuyến không thay thế được",
   "words": ["essential in every town", "does not replace"],
   "structure": "On balance, free public [nội dung] remain essential in every town because they provide equitable access, community support and opportunities for lifelong learning that online information alone does not replace."}),
 # de44 integrated wording, de67 A commits in-own-right vs tiered integrated
 ("de44", "integrated/intro",
  "In my view, sport does have an important role in society when it improves health and brings communities together, but this does not refute the other view: for some people, a game remains nothing more than a leisure activity, with no wider social purpose.",
  {"en": "Sport's role depends on how it is organised: organised sport has an important role in society when it improves health and brings communities together, whereas casual play is, for some people, nothing more than a leisure activity.",
   "vi": "Vai trò của thể thao phụ thuộc cách nó được tổ chức: thể thao có tổ chức có vai trò quan trọng trong xã hội khi cải thiện sức khỏe và gắn kết cộng đồng, trong khi chơi tự phát, với một số người, chỉ là hoạt động giải trí.",
   "idea": "Lập trường của bài: vai trò thể thao phụ thuộc cách tổ chức — có tổ chức thì quan trọng xã hội, tự phát chỉ là giải trí với một số người",
   "words": ["depends on how it is organised", "nothing more than a leisure activity"],
   "structure": "Sport's role depends on how it is organised: organised [nội dung] has an important role in society when it improves health and brings communities together, whereas casual play is, for some people, nothing more than a leisure activity."}),
 ("de67", "view_a_stronger/intro",
  "While some argue that limited conservation resources should focus on species at imminent risk of extinction, I believe all wild animals deserve protection because species are interconnected within ecosystems.",
  {"en": "While some argue that limited conservation resources should focus on species at imminent risk of extinction, I believe all wild animals deserve protection in their own right, not only those close to extinction, because species are interconnected within ecosystems.",
   "vi": "Dù một số người cho rằng nguồn lực bảo tồn hạn chế nên tập trung vào loài có nguy cơ tuyệt chủng cận kề, tôi tin mọi động vật hoang dã xứng đáng được bảo vệ vì chính chúng, không chỉ loài sắp tuyệt chủng, vì các loài liên kết với nhau trong hệ sinh thái.",
   "idea": "Lập trường của bài: mọi động vật hoang dã xứng đáng được bảo vệ vì chính chúng, không chỉ loài sắp tuyệt chủng",
   "words": ["deserve protection in their own right", "not only those close to extinction"],
   "structure": "While some argue that limited conservation resources should focus on species at imminent risk of extinction, I believe all wild [nội dung] deserve protection in their own right, not only those close to extinction, because species are interconnected within ecosystems."}),
 # ===== A minors
 # de47 A commits support generally vs integrated only-when
 ("de47", "view_a_stronger/intro",
  "While some argue that hosting can have serious negative effects, I believe an event can bring significant economic and cultural advantages when budgets are realistic and facilities have lasting uses.",
  {"en": "While some argue that hosting can have serious negative effects, I believe hosting an international sporting event benefits the host country on balance, because its economic and cultural advantages outweigh the costs when budgets are kept realistic.",
   "vi": "Dù một số người cho rằng đăng cai có thể gây tác động tiêu cực nghiêm trọng, tôi tin đăng cai sự kiện thể thao quốc tế nhìn chung có lợi cho nước chủ nhà, vì lợi ích kinh tế và văn hóa vượt chi phí khi ngân sách được giữ thực tế.",
   "idea": "Lập trường của bài: đăng cai nhìn chung có lợi; lợi ích kinh tế, văn hóa vượt chi phí khi ngân sách thực tế",
   "words": ["benefits the host country on balance", "outweigh the costs"],
   "structure": "While some argue that hosting can have serious negative effects, I believe hosting an international sporting [nội dung] benefits the host country on balance, because its economic and cultural advantages outweigh the costs when budgets are kept realistic."}),
 ("de47", "view_a_stronger/conclusion",
  "On balance, I support hosting an international sporting event when budgets are realistic and infrastructure has lasting uses, because the economic and cultural benefits can then outweigh the costs.",
  {"en": "On balance, I support hosting an international sporting event: its economic and cultural benefits outweigh the costs, provided budgets are realistic and infrastructure is planned for lasting use.",
   "vi": "Xét tổng thể, tôi ủng hộ đăng cai sự kiện thể thao quốc tế: lợi ích kinh tế và văn hóa vượt chi phí, miễn ngân sách thực tế và hạ tầng được quy hoạch để dùng lâu dài.",
   "idea": "Khép lập luận: ủng hộ đăng cai; lợi ích vượt chi phí khi ngân sách thực tế, hạ tầng dùng lâu dài",
   "words": ["I support hosting", "benefits outweigh the costs"],
   "structure": "On balance, I support hosting an international sporting [nội dung]: its economic and cultural benefits outweigh the costs, provided budgets are realistic and infrastructure is planned for lasting use."}),
 ("de47", "view_a_stronger/body2",
  "I believe hosting an international sporting event can bring significant economic and cultural benefits if hosts control costs and plan for lasting use of facilities.",
  {"en": "I believe hosting an international sporting event benefits the host country on balance, bringing significant economic and cultural gains that outweigh well-controlled costs.",
   "vi": "Tôi tin đăng cai sự kiện thể thao quốc tế nhìn chung có lợi cho nước chủ nhà, mang lại lợi ích kinh tế và văn hóa đáng kể vượt chi phí được kiểm soát tốt.",
   "idea": "Luận điểm chính: đăng cai nhìn chung có lợi; lợi ích đáng kể vượt chi phí kiểm soát tốt",
   "words": ["benefits the host country on balance", "outweigh well-controlled costs"],
   "structure": "I believe hosting an international sporting [nội dung] benefits the host country on balance, bringing significant economic and cultural gains that outweigh well-controlled costs."}),
 # de113 intro1 invented attribution removed; conclusion VI scope restored
 ("de113", None,
  "It is argued that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill.",
  {"en": "Spending public money on promoting a healthy lifestyle in order to prevent illness is more important than spending it on the treatment of people who are already ill.",
   "vi": "Chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó cho điều trị người đã mắc bệnh.",
   "idea": "Diễn đạt lại đề: chi tiền công khuyến khích lối sống lành mạnh để phòng bệnh quan trọng hơn chi cho điều trị người đã bệnh",
   "words": ["promoting a healthy lifestyle", "treatment of people who are already ill"],
   "structure": "Spending public money on promoting a healthy [nội dung] in order to prevent illness is more important than spending it on the treatment of people who are already ill."}),
 ("de113", "largely_disagree/conclusion",
  "In conclusion, I largely disagree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, although health-promotion programmes also deserve investment.",
  {"vi": "Kết lại, tôi phần lớn không đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, mặc dù chương trình khuyến khích lối sống lành mạnh cũng xứng đáng được đầu tư."}),
 ("de113", "completely_agree/conclusion",
  "In conclusion, I completely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, because preventing illness protects more healthy life.",
  {"vi": "Kết lại, tôi hoàn toàn đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, vì phòng bệnh bảo vệ nhiều đời sống khoẻ mạnh hơn."}),
 ("de113", "completely_disagree/conclusion",
  "In conclusion, I completely disagree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, because relieving present illness is more important.",
  {"vi": "Kết lại, tôi hoàn toàn không đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, vì giảm nhẹ bệnh tật hiện tại quan trọng hơn."}),
 # de42 create vs develop attribution
 ("de42", "view_b_stronger/intro",
  "While some argue that anyone can develop artistic ability through dedication and practice, I believe it is an innate talent that only some people possess: training can refine that talent, but it cannot create it where it does not exist.",
  {"en": "While some argue that anyone can create art, I believe artistic ability is an innate talent that only some people possess: training can refine that talent, but it cannot create it where it does not exist.",
   "vi": "Dù một số người cho rằng bất cứ ai cũng có thể sáng tạo nghệ thuật, tôi cho rằng khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có: đào tạo có thể mài giũa tài năng ấy, nhưng không thể tạo ra nó ở nơi nó không tồn tại.",
   "idea": "Lập trường của bài: đối thủ nói ai cũng sáng tạo nghệ thuật được; bài coi khả năng nghệ thuật là tài năng bẩm sinh chỉ một số người có",
   "words": ["anyone can create art", "innate talent that only some people possess"],
   "structure": "While some argue that anyone can create [nội dung], I believe artistic ability is an innate talent that only some people possess: training can refine that talent, but it cannot create it where it does not exist."}),
 ("de42", None,
  "Those who see artistic ability as developable argue that artistic ability can be developed by anyone through dedication, practice, and creative exposure.",
  {"en": "Those who hold the first view argue that anyone can create art, developing artistic ability through dedication, practice and creative exposure.",
   "vi": "Người giữ quan điểm thứ nhất cho rằng bất cứ ai cũng có thể sáng tạo nghệ thuật, phát triển khả năng nghệ thuật qua tận tâm, luyện tập và tiếp xúc sáng tạo.",
   "idea": "Luận điểm chính: quan điểm thứ nhất nói ai cũng sáng tạo nghệ thuật được nhờ tận tâm, luyện tập, tiếp xúc sáng tạo",
   "words": ["anyone can create art", "creative exposure"],
   "structure": "Those who hold the first view argue that anyone can create [nội dung], developing artistic ability through dedication, practice and creative exposure."}),
 ("de42", "view_a_stronger/intro",
  "While some argue that artistic ability is an innate talent that only some people possess, I firmly believe that anyone can develop it through dedication, practice and creative exposure.",
  {"en": "While some argue that artistic ability is an innate talent that only some people possess, I firmly believe that anyone can create art, developing the ability through dedication, practice and creative exposure.",
   "vi": "Dù một số người cho rằng khả năng nghệ thuật là tài năng bẩm sinh mà chỉ một số người có, tôi tin chắc bất cứ ai cũng có thể sáng tạo nghệ thuật, phát triển khả năng ấy qua tận tâm, luyện tập và tiếp xúc sáng tạo.",
   "idea": "Lập trường của bài: đối thủ coi khả năng nghệ thuật là bẩm sinh; bài tin ai cũng sáng tạo nghệ thuật được",
   "words": ["anyone can create art", "innate talent that only some people possess"],
   "structure": "While some argue that artistic ability is an innate talent that only some people possess, I firmly believe that anyone can create [nội dung], developing the ability through dedication, practice and creative exposure."}),
 ("de42", "view_a_stronger/conclusion",
  "On balance, artistic ability can be developed by anyone through education, practice and feedback, even though natural talent may give some individuals an advantage.",
  {"en": "On balance, anyone can create art, because artistic ability can be developed through education, practice and feedback, even though natural talent may give some individuals an advantage.",
   "vi": "Xét tổng thể, bất cứ ai cũng có thể sáng tạo nghệ thuật, vì khả năng nghệ thuật có thể phát triển nhờ giáo dục, luyện tập và phản hồi, dù năng khiếu tự nhiên có thể tạo lợi thế cho một số người.",
   "idea": "Khép lập luận: ai cũng sáng tạo nghệ thuật được nhờ giáo dục, luyện tập, phản hồi",
   "words": ["anyone can create art", "developed through education, practice and feedback"],
   "structure": "On balance, anyone can create [nội dung], because artistic ability can be developed through education, practice and feedback, even though natural talent may give some individuals an advantage."}),
 # de32 largely conditions removed
 ("de32", "largely_agree/intro",
  "While I acknowledge that corporate funding helps finance competitions, facilities and athlete development at many levels, I largely agree that excessive commercial influence can harm sporting integrity and competitive values.",
  {"en": "While I acknowledge that corporate funding helps finance competitions, facilities and athlete development at many levels, I largely agree that large companies using sports events to promote their products has a negative impact on sport, because commercial influence harms sporting integrity and competitive values.",
   "vi": "Dù thừa nhận tài trợ doanh nghiệp giúp cấp kinh phí cho giải đấu, cơ sở vật chất và phát triển vận động viên ở nhiều cấp, tôi phần lớn đồng ý rằng việc các công ty lớn dùng sự kiện thể thao để quảng bá sản phẩm có tác động tiêu cực đến thể thao, vì ảnh hưởng thương mại gây hại tính liêm chính và giá trị thi đấu.",
   "idea": "Lập trường của bài: phần lớn đồng ý quảng bá sản phẩm tại sự kiện thể thao gây tác động tiêu cực vì ảnh hưởng thương mại hại liêm chính",
   "words": ["negative impact on sport", "harms sporting integrity"],
   "structure": "While I acknowledge that corporate funding helps finance competitions, facilities and athlete development at many levels, I largely agree that large companies using sports events to promote their [nội dung] has a negative impact on sport, because commercial influence harms sporting integrity and competitive values."}),
 ("de32", "largely_agree/conclusion",
  "Overall, I largely agree that large companies using sports events to promote their products has a negative impact on sport when promotional demands influence decisions and financial dependence weakens safeguards, even though funding also helps finance events, facilities and development programmes.",
  {"en": "Overall, I largely agree that large companies using sports events to promote their products has a negative impact on sport: promotional demands influence decisions and financial dependence weakens safeguards, even though funding also helps finance events, facilities and development programmes.",
   "vi": "Nhìn chung, tôi phần lớn đồng ý rằng việc các công ty lớn dùng sự kiện thể thao để quảng bá sản phẩm có tác động tiêu cực đến thể thao: yêu cầu quảng bá ảnh hưởng quyết định và sự phụ thuộc tài chính làm yếu biện pháp bảo vệ, dù tài trợ cũng giúp cấp kinh phí cho sự kiện, cơ sở và chương trình phát triển.",
   "idea": "Khép lập luận: phần lớn đồng ý tác động tiêu cực; yêu cầu quảng bá ảnh hưởng quyết định, phụ thuộc tài chính làm yếu bảo vệ",
   "words": ["negative impact on sport", "weakens safeguards"],
   "structure": "Overall, I largely agree that large companies using sports events to promote their [nội dung] has a negative impact on sport: promotional demands influence decisions and financial dependence weakens safeguards, even though funding also helps finance events, facilities and development programmes."}),
 ("de32", "largely_disagree/body2",
  "However, I largely disagree because, when promotional rights are properly managed, the fees large companies pay to promote their products at sports events can provide substantial financial support for sport.",
  {"en": "However, I largely disagree because the fees large companies pay to promote their products at sports events provide substantial financial support for sport.",
   "vi": "Tuy nhiên, tôi phần lớn không đồng ý vì khoản phí các công ty lớn trả để quảng bá sản phẩm tại sự kiện thể thao tạo hỗ trợ tài chính đáng kể cho thể thao.",
   "idea": "Luận điểm chính: phần lớn không đồng ý vì phí quảng bá tạo hỗ trợ tài chính đáng kể cho thể thao",
   "words": ["substantial financial support for sport", "promote their products at sports events"],
   "structure": "However, I largely disagree because the fees large companies pay to promote their [nội dung] at sports events provide substantial financial support for sport."}),
 # de94 intro1 agent shift; duplicated conclusions de94/de9/de10/de13/de61
 ("de94", None,
  "Elite athletes receive large sums in preparation for events such as the World Cup and the Olympics in some countries, although critics would redirect that money towards children's early participation in sport.",
  {"en": "Some countries spend large amounts of money preparing athletes for major international competitions such as the Olympic Games and the FIFA World Cup, but some people argue that this money would be better spent encouraging children to participate in sport from an early age.",
   "vi": "Một số quốc gia chi khoản tiền lớn chuẩn bị vận động viên cho các giải quốc tế lớn như Olympic và FIFA World Cup, nhưng một số người cho rằng số tiền đó nên dùng để khuyến khích trẻ em tham gia thể thao từ nhỏ.",
   "idea": "Diễn đạt lại đề: một số nước chi lớn chuẩn bị vận động viên cho giải quốc tế; một số người cho rằng tiền nên khuyến khích trẻ tham gia thể thao từ nhỏ",
   "words": ["spend large amounts of money", "better spent encouraging children"],
   "structure": "Some countries spend large amounts of [nội dung] preparing athletes for major international competitions such as the Olympic Games and the FIFA World Cup, but some people argue that this money would be better spent encouraging children to participate in sport from an early age."}),
 ("de94", "largely_agree/conclusion",
  "The money would be better spent encouraging children to participate in sport from an early age, as this delivers broader and more lasting public benefits, even though elite sports bring national pride and international recognition. I largely agree that the money would be better spent encouraging children to participate in sport from an early age.",
  {"en": "I largely agree that the money would be better spent encouraging children to participate in sport from an early age, as this delivers broader and more lasting public benefits, even though elite sports bring national pride and international recognition.",
   "vi": "Tôi phần lớn đồng ý rằng số tiền đó nên dùng để khuyến khích trẻ em tham gia thể thao từ nhỏ, vì điều này mang lại lợi ích công cộng rộng và lâu dài hơn, dù thể thao đỉnh cao mang lại niềm tự hào dân tộc và sự công nhận quốc tế.",
   "idea": "Khép lập luận: phần lớn đồng ý tiền nên khuyến khích trẻ tham gia thể thao từ nhỏ vì lợi ích công rộng, lâu dài hơn",
   "words": ["largely agree", "broader and more lasting public benefits"],
   "structure": "I largely agree that the money would be better spent encouraging [nội dung] to participate in sport from an early age, as this delivers broader and more lasting public benefits, even though elite sports bring national pride and international recognition."}),
 ("de94", "completely_agree/conclusion",
  "The money would therefore be better spent encouraging children to participate in sport from an early age than preparing athletes for major international competitions, because it widens access and provides recurring health and social benefits. I completely agree that the large sums some countries spend preparing athletes for the Olympic Games or the FIFA World Cup would be better spent encouraging children to participate in sport from an early age.",
  {"en": "I completely agree that the large sums some countries spend preparing athletes for the Olympic Games or the FIFA World Cup would be better spent encouraging children to participate in sport from an early age, because that widens access and provides recurring health and social benefits.",
   "vi": "Tôi hoàn toàn đồng ý rằng khoản tiền lớn một số nước chi chuẩn bị vận động viên cho Olympic hay FIFA World Cup nên dùng để khuyến khích trẻ em tham gia thể thao từ nhỏ, vì điều đó mở rộng tiếp cận và mang lại lợi ích sức khỏe, xã hội lặp lại.",
   "idea": "Khép lập luận: hoàn toàn đồng ý tiền chuẩn bị vận động viên nên chuyển sang khuyến khích trẻ tham gia thể thao từ nhỏ",
   "words": ["completely agree", "widens access"],
   "structure": "I completely agree that the large sums some countries spend preparing [nội dung] for the Olympic Games or the FIFA World Cup would be better spent encouraging children to participate in sport from an early age, because that widens access and provides recurring health and social benefits."}),
 ("de9", "largely_agree/conclusion",
  "A country should produce almost all its food and import as little as possible to improve resilience to trade disruptions, with imports kept only for foods its climate cannot supply. I largely agree that a country should produce almost all its food and import as little as possible.",
  {"en": "I largely agree that a country should produce almost all its food and import as little as possible to improve resilience to trade disruptions, with imports kept only for foods its climate cannot supply.",
   "vi": "Tôi phần lớn đồng ý rằng một quốc gia nên sản xuất gần như toàn bộ lương thực và nhập khẩu càng ít càng tốt để tăng khả năng chống chịu khi thương mại gián đoạn, chỉ giữ nhập khẩu cho thực phẩm khí hậu trong nước không cung cấp được.",
   "idea": "Khép lập luận: phần lớn đồng ý sản xuất gần như toàn bộ lương thực, nhập càng ít càng tốt để chống chịu gián đoạn thương mại",
   "words": ["largely agree", "resilience to trade disruptions"],
   "structure": "I largely agree that a country should produce almost all its [nội dung] and import as little as possible to improve resilience to trade disruptions, with imports kept only for foods its climate cannot supply."}),
 ("de9", "largely_disagree/conclusion",
  "Combining domestic production with substantial, continuing imports is far more sensible than aiming to produce almost all food at home, even though domestic production can strengthen food security. I largely disagree with aiming to produce almost all food domestically.",
  {"en": "I largely disagree with aiming to produce almost all food domestically, because combining domestic production with substantial, continuing imports is far more sensible, even though domestic production can strengthen food security.",
   "vi": "Tôi phần lớn không đồng ý với mục tiêu sản xuất gần như toàn bộ lương thực trong nước, vì kết hợp sản xuất trong nước với nhập khẩu đáng kể, thường xuyên hợp lý hơn nhiều, dù sản xuất trong nước có thể tăng cường an ninh lương thực.",
   "idea": "Khép lập luận: phần lớn không đồng ý tự sản xuất gần như toàn bộ; kết hợp nhập khẩu đáng kể hợp lý hơn",
   "words": ["largely disagree", "substantial, continuing imports"],
   "structure": "I largely disagree with aiming to produce almost all [nội dung] domestically, because combining domestic production with substantial, continuing imports is far more sensible, even though domestic production can strengthen food security."}),
 ("de10", "largely_agree/conclusion",
  "Universities should encourage students to explore additional subjects because this fosters intellectual flexibility and better prepares them for an interconnected world, even though deep specialisation remains essential for professional expertise. I largely agree that universities should encourage students to explore additional subjects.",
  {"en": "I largely agree that universities should encourage students to explore additional subjects because this fosters intellectual flexibility and better prepares them for an interconnected world, even though deep specialisation remains essential for professional expertise.",
   "vi": "Tôi phần lớn đồng ý rằng đại học nên khuyến khích sinh viên khám phá thêm các môn học khác vì điều này nuôi dưỡng sự linh hoạt trí tuệ và chuẩn bị tốt hơn cho một thế giới liên kết, dù chuyên môn hóa sâu vẫn thiết yếu cho năng lực nghề nghiệp.",
   "idea": "Khép lập luận: phần lớn đồng ý khuyến khích học thêm môn khác vì linh hoạt trí tuệ, dù chuyên sâu vẫn thiết yếu",
   "words": ["largely agree", "intellectual flexibility"],
   "structure": "I largely agree that universities should encourage students to explore additional [nội dung] because this fosters intellectual flexibility and better prepares them for an interconnected world, even though deep specialisation remains essential for professional expertise."}),
 ("de10", "largely_disagree/conclusion",
  "I favour guiding students towards specialist depth rather than encouraging broader study, even though additional subjects can develop interdisciplinary thinking and adaptability. I largely disagree that universities should actively encourage students to study a wider range of subjects in addition to their main field.",
  {"en": "I largely disagree that universities should actively encourage students to study a wider range of subjects in addition to their main field; guidance should favour specialist depth, even though additional subjects can develop interdisciplinary thinking and adaptability.",
   "vi": "Tôi phần lớn không đồng ý rằng đại học nên chủ động khuyến khích sinh viên học nhiều môn hơn ngoài lĩnh vực chính; định hướng nên ưu tiên chuyên sâu, dù môn bổ sung có thể phát triển tư duy liên ngành và khả năng thích nghi.",
   "idea": "Khép lập luận: phần lớn không đồng ý chủ động khuyến khích học rộng; định hướng ưu tiên chuyên sâu",
   "words": ["largely disagree", "favour specialist depth"],
   "structure": "I largely disagree that universities should actively encourage students to study a wider range of [nội dung] in addition to their main field; guidance should favour specialist depth, even though additional subjects can develop interdisciplinary thinking and adaptability."}),
 ("de10", "completely_agree/conclusion",
  "Universities should encourage broader study in addition to a main field, because interdisciplinary knowledge improves intellectual flexibility and helps graduates adapt across changing careers. I completely agree that universities should encourage broader study.",
  {"en": "I completely agree that universities should encourage broader study in addition to a main field, because interdisciplinary knowledge improves intellectual flexibility and helps graduates adapt across changing careers.",
   "vi": "Tôi hoàn toàn đồng ý rằng đại học nên khuyến khích học rộng hơn ngoài lĩnh vực chính, vì kiến thức liên ngành tăng sự linh hoạt trong tư duy và giúp người tốt nghiệp thích nghi khi nghề nghiệp thay đổi.",
   "idea": "Khép lập luận: hoàn toàn đồng ý khuyến khích học rộng ngoài lĩnh vực chính vì kiến thức liên ngành",
   "words": ["completely agree", "interdisciplinary knowledge"],
   "structure": "I completely agree that universities should encourage broader [nội dung] in addition to a main field, because interdisciplinary knowledge improves intellectual flexibility and helps graduates adapt across changing careers."}),
 ("de10", "completely_disagree/conclusion",
  "On balance, specialist depth, which supports both professional competence and advanced research, should not be diluted by actively encouraging broader study, although students should remain free to choose outside subjects for themselves. I completely disagree that universities should actively encourage broader study.",
  {"en": "I completely disagree that universities should actively encourage broader study: specialist depth, which supports both professional competence and advanced research, should not be diluted, although students should remain free to choose outside subjects for themselves.",
   "vi": "Tôi hoàn toàn không đồng ý rằng đại học nên chủ động khuyến khích sinh viên học rộng hơn: chuyên sâu, yếu tố hỗ trợ cả năng lực nghề nghiệp lẫn nghiên cứu chuyên sâu, không nên bị pha loãng, dù sinh viên vẫn nên được tự do tự chọn môn ngoài ngành.",
   "idea": "Khép lập luận: hoàn toàn không đồng ý chủ động khuyến khích học rộng; không pha loãng chuyên sâu, sinh viên tự chọn môn ngoài ngành",
   "words": ["completely disagree", "remain free to choose outside subjects"],
   "structure": "I completely disagree that universities should actively encourage broader [nội dung]: specialist depth, which supports both professional competence and advanced research, should not be diluted, although students should remain free to choose outside subjects for themselves."}),
 ("de13", "largely_agree/conclusion",
  "Governments should therefore fund public art within a capped share of spending, alongside protected budgets for essential services, because it enriches daily life and strengthens community pride. I largely agree that governments should still fund public art now, within a capped share of spending.",
  {"en": "I largely agree that governments should still fund public art now, within a capped share of spending and alongside protected budgets for essential services, because it enriches daily life and strengthens community pride.",
   "vi": "Tôi phần lớn đồng ý rằng chính phủ vẫn nên chi cho nghệ thuật công cộng ngay từ bây giờ, trong một tỷ lệ chi tiêu có giới hạn và song song ngân sách được bảo vệ cho dịch vụ thiết yếu, vì nó làm phong phú đời sống hằng ngày và củng cố niềm tự hào cộng đồng.",
   "idea": "Khép lập luận: phần lớn đồng ý vẫn chi cho nghệ thuật công cộng trong giới hạn, bảo vệ ngân sách dịch vụ thiết yếu",
   "words": ["largely agree", "capped share of spending"],
   "structure": "I largely agree that governments should still fund public [nội dung] now, within a capped share of spending and alongside protected budgets for essential services, because it enriches daily life and strengthens community pride."}),
 ("de13", "largely_disagree/conclusion",
  "Governments should defer spending on artworks until infrastructure, healthcare and other essential public services are adequately funded, even though well-chosen public art can improve the appearance of towns and cities and strengthen local cultural identity. I largely disagree with spending government money on it until essential infrastructure and public services are adequately funded.",
  {"en": "I largely disagree with spending government money on public art until essential infrastructure and public services are adequately funded, even though well-chosen public art can improve the appearance of towns and cities and strengthen local cultural identity.",
   "vi": "Tôi phần lớn không đồng ý với việc chi tiền nhà nước cho nghệ thuật công cộng cho đến khi hạ tầng thiết yếu và dịch vụ công được tài trợ đầy đủ, dù nghệ thuật công cộng được lựa chọn phù hợp có thể làm đẹp thị trấn và thành phố, đồng thời củng cố bản sắc văn hóa địa phương.",
   "idea": "Khép lập luận: phần lớn không đồng ý chi tiền nhà nước cho nghệ thuật công cộng trước khi hạ tầng, dịch vụ thiết yếu đủ kinh phí",
   "words": ["largely disagree", "adequately funded"],
   "structure": "I largely disagree with spending government [nội dung] on public art until essential infrastructure and public services are adequately funded, even though well-chosen public art can improve the appearance of towns and cities and strengthen local cultural identity."}),
 # de61 narrowing + largely marker
 ("de61", None,
  "Some people argue that being unemployed is preferable to having a job that brings no satisfaction.",
  {"en": "Some people believe it is better to be unemployed than to have a job one does not enjoy.",
   "vi": "Một số người tin rằng thất nghiệp tốt hơn có một công việc mình không thích.",
   "idea": "Diễn đạt lại đề: một số người tin thất nghiệp tốt hơn làm công việc mình không thích",
   "words": ["better to be unemployed", "a job one does not enjoy"],
   "structure": "Some people believe it is better to be unemployed than to have a [nội dung] one does not enjoy."}),
 ("de61", "largely_disagree/intro",
  "While I acknowledge that job satisfaction matters, I believe remaining employed while seeking an alternative is generally preferable to unemployment because it preserves income and career opportunities.",
  {"en": "While I acknowledge that job satisfaction matters, I largely disagree that unemployment is preferable: remaining employed while seeking an alternative is generally better because it preserves income and career opportunities.",
   "vi": "Dù thừa nhận sự hài lòng trong công việc quan trọng, tôi phần lớn không đồng ý rằng thất nghiệp tốt hơn: tiếp tục làm việc trong khi tìm lựa chọn khác nhìn chung tốt hơn vì duy trì thu nhập và cơ hội nghề nghiệp.",
   "idea": "Lập trường của bài: phần lớn không đồng ý thất nghiệp tốt hơn; tiếp tục làm trong khi tìm việc khác tốt hơn",
   "words": ["largely disagree that unemployment is preferable", "preserves income and career opportunities"],
   "structure": "While I acknowledge that job satisfaction matters, I largely disagree that [nội dung] is preferable: remaining employed while seeking an alternative is generally better because it preserves income and career opportunities."}),
 ("de61", "largely_disagree/conclusion",
  "Employment can preserve income, routine and opportunities to move on, so I favour staying in work while seeking a better alternative, although job satisfaction still matters. I largely disagree that being unemployed is preferable to having a job that brings no satisfaction.",
  {"en": "I largely disagree that being unemployed is preferable to having a job one does not enjoy: employment preserves income, routine and opportunities to move on while a better alternative is sought, although job satisfaction still matters.",
   "vi": "Tôi phần lớn không đồng ý rằng thất nghiệp tốt hơn có một công việc mình không thích: việc làm duy trì thu nhập, nề nếp và cơ hội chuyển việc trong lúc tìm lựa chọn tốt hơn, dù sự hài lòng nghề nghiệp vẫn quan trọng.",
   "idea": "Khép lập luận: phần lớn không đồng ý thất nghiệp tốt hơn công việc không thích; việc làm duy trì thu nhập, nề nếp, cơ hội chuyển việc",
   "words": ["largely disagree", "move on while a better alternative is sought"],  # integrator: cue completed, not severed
   "structure": "I largely disagree that being unemployed is preferable to having a [nội dung] one does not enjoy: employment preserves income, routine and opportunities to move on while a better alternative is sought, although job satisfaction still matters."}),
 # de105 galleries restored
 ("de105", "disagree/intro",
  "While digital technology provides convenient access, I disagree that museums will become unnecessary because seeing originals, experiencing their scale and joining on-site education offer value distinct from online reproductions.",
  {"en": "While digital technology provides convenient access, I disagree that public museums and art galleries will no longer be needed, because seeing originals, experiencing their scale and joining on-site education offer value distinct from online reproductions.",
   "vi": "Dù công nghệ số tạo truy cập thuận tiện, tôi không đồng ý rằng bảo tàng và phòng trưng bày nghệ thuật công cộng sẽ không còn cần thiết, vì xem hiện vật gốc, cảm nhận quy mô và tham gia giáo dục tại chỗ tạo giá trị khác với bản sao trực tuyến.",
   "idea": "Lập trường của bài: không đồng ý bảo tàng, phòng trưng bày không còn cần thiết; hiện vật gốc, quy mô, giáo dục tại chỗ có giá trị riêng",
   "words": ["public museums and art galleries will no longer be needed", "value distinct from online reproductions"],
   "structure": "While digital technology provides convenient access, I disagree that public [nội dung] and art galleries will no longer be needed, because seeing originals, experiencing their scale and joining on-site education offer value distinct from online reproductions."}),
 ("de105", "disagree/conclusion",
  "Public museums and galleries remain valuable for experiencing originals, on-site education and cultural identity, although digital access offers convenient alternatives.",
  {"en": "Public museums and art galleries remain valuable for experiencing originals, on-site education and cultural identity, although digital access offers convenient alternatives.",
   "vi": "Bảo tàng và phòng trưng bày nghệ thuật công cộng vẫn có giá trị về trải nghiệm hiện vật gốc, giáo dục tại chỗ và bản sắc văn hóa, dù truy cập số tạo lựa chọn thuận tiện.",
   "idea": "Khép lập luận: bảo tàng, phòng trưng bày nghệ thuật công cộng vẫn có giá trị về hiện vật gốc, giáo dục tại chỗ, bản sắc",
   "words": ["Public museums and art galleries remain valuable", "on-site education"],
   "structure": "Public [nội dung] and art galleries remain valuable for experiencing originals, on-site education and cultural identity, although digital access offers convenient alternatives."}),
 # de112 largely vs completely; de10 largely optional allowance
 ("de112", "largely_disagree/intro",
  "I largely disagree with giving science a larger share of funding as a general rule, although science itself is clearly important.",
  {"en": "I largely disagree with giving science a larger share of funding as a general rule, although science should still be funded properly for its laboratory and specialist-teacher costs.",
   "vi": "Tôi phần lớn không đồng ý việc dành cho khoa học phần ngân sách lớn hơn như quy tắc chung, mặc dù khoa học vẫn nên được cấp kinh phí tử tế cho chi phí phòng thí nghiệm và giáo viên chuyên môn.",
   "idea": "Lập trường của bài: phần lớn không đồng ý phần lớn hơn như quy tắc chung, nhưng khoa học vẫn cần kinh phí tử tế cho phòng thí nghiệm, giáo viên chuyên môn",
   "words": ["largely disagree", "funded properly for its laboratory"],
   "structure": "I largely disagree with giving science a larger share of funding as a general rule, although science should still be funded properly for its [nội dung] and specialist-teacher costs."}),
 ("de112", "largely_disagree/conclusion",
  "In conclusion, I largely disagree with giving science a larger share as a general rule, because a balanced curriculum serves national development better.",
  {"en": "In conclusion, I largely disagree with giving science a larger share as a general rule: funding should follow actual costs, including laboratories, rather than a permanently larger share, because a balanced curriculum serves national development better.",
   "vi": "Kết lại, tôi phần lớn không đồng ý việc dành cho khoa học phần lớn hơn như quy tắc chung: kinh phí nên theo chi phí thực tế, gồm phòng thí nghiệm, thay vì phần lớn hơn vĩnh viễn, vì chương trình học cân bằng phục vụ phát triển quốc gia tốt hơn.",
   "idea": "Khép lập luận: phần lớn không đồng ý phần lớn hơn vĩnh viễn; kinh phí theo chi phí thực tế, chương trình cân bằng tốt hơn",
   "words": ["funding should follow actual costs", "balanced curriculum"],
   "structure": "In conclusion, I largely disagree with giving science a larger share as a general rule: funding should follow actual costs, including [nội dung], rather than a permanently larger share, because a balanced curriculum serves national development better."}),
 ("de10", "largely_disagree/intro",
  "While I acknowledge that broader study can develop interdisciplinary thinking and adaptability, I largely disagree that universities should actively encourage it, because limited study and advising time should primarily support specialist depth.",
  {"en": "While I acknowledge that broader study can develop interdisciplinary thinking and adaptability, I largely disagree that universities should actively encourage it as a general policy, because limited study and advising time should primarily support specialist depth, although occasional optional broader study is worthwhile.",
   "vi": "Dù thừa nhận học rộng hơn có thể phát triển tư duy liên ngành và khả năng thích nghi, tôi phần lớn không đồng ý rằng đại học nên chủ động khuyến khích điều này như chính sách chung, vì thời gian học và hướng dẫn hạn chế nên ưu tiên chuyên sâu, dù thỉnh thoảng học rộng tự chọn vẫn đáng giá.",
   "idea": "Lập trường của bài: phần lớn không đồng ý chủ động khuyến khích học rộng như chính sách chung; thỉnh thoảng tự chọn vẫn đáng giá",
   "words": ["largely disagree", "occasional optional broader study"],
   "structure": "While I acknowledge that broader study can develop interdisciplinary thinking and adaptability, I largely disagree that universities should actively encourage it as a general [nội dung], because limited study and advising time should primarily support specialist depth, although occasional optional broader study is worthwhile."}),
 # quantifier/agent softenings + de7 alone + de14 + de100 + de60 attribution
 ("de7", None,
  "Overall, education and health reveal dimensions of success that economic progress alone misses; I place education above economic progress because human capabilities are both an end in themselves and a foundation for lasting prosperity.",
  {"en": "Overall, education and health reveal dimensions of success that economic progress misses; I place education above economic progress because human capabilities are both an end in themselves and a foundation for lasting prosperity.",
   "vi": "Nhìn chung, giáo dục và y tế cho thấy những khía cạnh thành công mà tiến bộ kinh tế bỏ sót; tôi đặt giáo dục trên tiến bộ kinh tế vì năng lực con người vừa là mục đích tự thân vừa là nền tảng thịnh vượng lâu dài.",
   "idea": "Khép lập luận: giáo dục, y tế cho thấy khía cạnh tiến bộ kinh tế bỏ sót; giáo dục trên tiến bộ kinh tế",
   "words": ["dimensions of success", "place education above economic progress"],
   "structure": "Overall, education and health reveal dimensions of [nội dung] that economic progress misses; I place education above economic progress because human capabilities are both an end in themselves and a foundation for lasting prosperity."}),
 ("de37", None,
  "Young offenders who commit serious crimes should receive the same punishment as adults, some people believe.",
  {"en": "Some people believe that young people who commit serious crimes should be punished in the same way as adults.",
   "vi": "Một số người tin rằng người trẻ phạm tội nghiêm trọng nên bị phạt giống người trưởng thành.",
   "idea": "Diễn đạt lại đề: một số người tin người trẻ phạm tội nghiêm trọng nên bị phạt giống người trưởng thành",
   "words": ["young people who commit serious crimes", "punished in the same way as adults"],
   "structure": "Some people believe that young [nội dung] who commit serious crimes should be punished in the same way as adults."}),
 ("de23", None,
  "Delayed parenthood is largely driven by career priorities and the rising financial cost of raising children.",
  {"en": "Having a first child later in life is largely driven by career priorities and the rising financial cost of raising children.",
   "vi": "Sinh con đầu lòng muộn hơn trong đời phần lớn xuất phát từ ưu tiên sự nghiệp và chi phí nuôi con ngày càng cao.",
   "idea": "Luận điểm chính: sinh con đầu lòng muộn phần lớn do ưu tiên sự nghiệp và chi phí nuôi con tăng",
   "words": ["first child later in life", "financial cost of raising children"],
   "structure": "Having a first [nội dung] later in life is largely driven by career priorities and the rising financial cost of raising children."}),
 ("de23", None,
  "Overall, delayed parenthood is largely driven by career and financial pressures, and its advantages generally outweigh its disadvantages for parents and children.",
  {"en": "Overall, having a first child later in life is largely driven by career and financial pressures, and its advantages generally outweigh its disadvantages for parents and children.",
   "vi": "Nhìn chung, sinh con đầu lòng muộn hơn trong đời chủ yếu xuất phát từ áp lực sự nghiệp và tài chính, và lợi ích của nó thường vượt hạn chế đối với cha mẹ và con cái.",
   "idea": "Khép lập luận: sinh con đầu lòng muộn do áp lực sự nghiệp, tài chính; lợi ích thường vượt hạn chế",
   "words": ["first child later in life", "advantages generally outweigh"],
   "structure": "Overall, having a first [nội dung] later in life is largely driven by career and financial pressures, and its advantages generally outweigh its disadvantages for parents and children."}),
 ("de28", None,
  "Long absences from family, for employment or other reasons, are becoming more common, and both their causes and their effects on those involved deserve examination.",
  {"en": "Increasing numbers of people are spending long periods away from their families for work or other reasons, and both the causes and the effects on individuals and their families deserve examination.",
   "vi": "Ngày càng nhiều người dành thời gian dài xa gia đình vì công việc hoặc lý do khác, và cả nguyên nhân lẫn tác động lên cá nhân cùng gia đình họ đều cần được xem xét.",
   "idea": "Diễn đạt lại đề: ngày càng nhiều người xa gia đình thời gian dài vì công việc, lý do khác; xét nguyên nhân và tác động",
   "words": ["Increasing numbers of people", "long periods away from their families"],
   "structure": "Increasing numbers of people are spending [nội dung] away from their families for work or other reasons, and both the causes and the effects on individuals and their families deserve examination."}),
 ("de30", None,
  "Arts subjects tend to attract girls, whereas science subjects are more often chosen by boys, in many countries.",
  {"en": "In many countries, girls tend to choose arts subjects while boys often select science subjects.",
   "vi": "Ở nhiều quốc gia, nữ sinh có xu hướng chọn môn nghệ thuật trong khi nam sinh thường chọn môn khoa học.",
   "idea": "Diễn đạt lại đề: ở nhiều nước, nữ sinh có xu hướng chọn nghệ thuật, nam sinh thường chọn khoa học",
   "words": ["girls tend to choose arts subjects", "boys often select science subjects"],
   "structure": "In many countries, girls tend to choose arts [nội dung] while boys often select science subjects."}),
 ("de14", None,
  "Some cities are turning parks and other open land into community gardens where residents grow fruit and vegetables for themselves.",
  {"en": "In some cities, public parks and open spaces are being turned into gardens where local residents can grow their own fruit and vegetables.",
   "vi": "Ở một số thành phố, công viên công cộng và không gian mở đang được biến thành vườn nơi cư dân địa phương có thể tự trồng rau quả.",
   "idea": "Diễn đạt lại đề: một số thành phố biến công viên công cộng, không gian mở thành vườn cho cư dân tự trồng rau quả",
   "words": ["public parks and open spaces", "grow their own fruit and vegetables"],
   "structure": "In some cities, public [nội dung] and open spaces are being turned into gardens where local residents can grow their own fruit and vegetables."}),
 ("de100", None,
  "Two causes stand out: population growth outpacing housing and services, and planning that concentrates jobs in centres poorly served by public transport.",
  {"en": "Two causes stand out: population growth outpacing housing and services, and car-dependent planning that lengthens daily journeys.",
   "vi": "Hai nguyên nhân nổi bật: dân số tăng nhanh hơn nhà ở và dịch vụ, và quy hoạch phụ thuộc ô tô kéo dài hành trình hằng ngày.",
   "idea": "Luận điểm chính: hai nguyên nhân — dân số vượt nhà ở, dịch vụ; quy hoạch phụ thuộc ô tô kéo dài hành trình",
   "words": ["Two causes stand out", "car-dependent planning"],
   "structure": "Two causes stand out: population [nội dung] outpacing housing and services, and car-dependent planning that lengthens daily journeys."}),
 ("de60", "disagree/body1",
  "For example, a school could let older pupils choose a vocational elective instead of an additional language course after completing a common foundation.",
  {"en": "Critics of compulsion suggest, for example, that a school could let older pupils choose a vocational elective instead of an additional language course after completing a common foundation.",
   "vi": "Người phê phán sự bắt buộc đề xuất, chẳng hạn, trường có thể cho học sinh lớn chọn môn nghề thay một khóa ngoại ngữ bổ sung sau khi các em hoàn thành nền tảng chung.",
   "idea": "Minh họa: người phê phán bắt buộc đề xuất cho học sinh lớn chọn môn nghề thay ngoại ngữ bổ sung sau nền tảng chung",
   "words": ["Critics of compulsion suggest", "vocational elective"],
   "structure": "Critics of compulsion suggest, for example, that a [nội dung] could let older pupils choose a vocational elective instead of an additional language course after completing a common foundation."}),
 # ===== E BLOCKING
 ("de46", None,
  "Cybercrime, identity theft, and online fraud have grown rapidly, allowing criminals to target victims across borders anonymously.",
  {"structure": "[nội dung], [nội dung], and [nội dung] have grown rapidly, allowing criminals to target victims across borders anonymously."}),
 ("de68", None,
  "Reliable support during this vulnerable period may prevent crises that could otherwise push a person back into harmful habits.",
  {"title": "Hệ quả",
   "idea": "Hệ quả: hỗ trợ đáng tin cậy trong giai đoạn dễ tổn thương ngăn khủng hoảng đẩy người ta trở lại thói quen có hại",
   "words": ["Reliable support during this vulnerable period", "push a person back into harmful habits"],
   "structure": "Reliable support during this vulnerable [nội dung] may prevent crises that could otherwise push a person back into harmful habits."}),
 # list-boundary true merges (structure only, hand-written frames)
 ("de53", None,
  "Industrial expansion, deforestation, and fossil fuel consumption have led to climate change, biodiversity loss, and widespread pollution.",
  {"structure": "Industrial [nội dung], [nội dung], and [nội dung] have led to climate change, [nội dung], and [nội dung]."}),
 ("de61", None,
  "However, I largely disagree that unemployment is preferable, as employment provides essential financial security, purpose, and career prospects that unemployment cannot offer.",
  {"structure": "However, I largely disagree that unemployment is preferable, as employment provides essential financial [nội dung], [nội dung], and [nội dung] prospects that unemployment cannot offer."}),
 ("de92", None,
  "The growth of online shopping has brought clear benefits to consumers, particularly in convenience, choice, and price.",
  {"structure": "The growth of online shopping has brought clear benefits to consumers, particularly in [nội dung], [nội dung], and [nội dung]."}),
 ("de93", None,
  "Critics argue that governments should prioritise urgent social problems such as poverty, healthcare, and education over space programmes.",
  {"structure": "[nội dung] argue that governments should prioritise urgent social problems such as [nội dung], [nội dung], and [nội dung] over space programmes."}),
 ("de102", None,
  "Excessive exposure to advertising is linked to low self-esteem, anxiety, and unhealthy consumption patterns.",
  {"structure": "Excessive exposure to advertising is linked to low [nội dung], [nội dung], and [nội dung] patterns."}),
 # structure particle retained (hand-written frames)
 ("de16", None, "Away from familiar routines, young travellers may need to plan transport, organise accommodation and keep within a budget.",
  {"structure": "Away from familiar [nội dung], young travellers may need to plan transport, organise [nội dung] and keep within a budget."}),
 ("de22", None, "The immediate safety of victims can require keeping a dangerous repeat offender away from people they have threatened.",
  {"structure": "The [nội dung] of victims can require keeping a dangerous repeat [nội dung] away from [nội dung] they have threatened."}),
 ("de28", None, "Money earned away from home can improve housing and schooling, but financial transfers cannot replace every form of daily care.",
  {"structure": "[nội dung] earned away from [nội dung] can improve housing and schooling, but financial transfers cannot replace every form of daily [nội dung]."}),
 ("de29", None, "A young offender who receives counselling, education, and supervised job training has a clearer route back into society than one who is simply punished and released.",
  {"structure": "A young [nội dung] who receives counselling, [nội dung], and supervised [nội dung] training has a clearer route back into [nội dung] than [nội dung] who is simply punished and released."}),
 ("de32", None, "Heavy commercial branding can draw attention away from sporting achievement and make event organisers appear to prioritise advertisers over spectators.",
  {"structure": "[nội dung] commercial branding can draw [nội dung] away from sporting achievement and make event organisers appear to prioritise advertisers over spectators."}),
 ("de35", None, "Buying the souvenir then sustains the redesign, so the purchase itself moves the tradition away from its original purpose.",
  {"structure": "Buying the [nội dung] then sustains the [nội dung], so the purchase itself moves the [nội dung] away from its original [nội dung]."}),
 ("de41", None, "Entertainment-oriented museums also appeal to families and children, giving them a reason to spend time there and come back together.",
  {"structure": "Entertainment-oriented museums also appeal to families and [nội dung], giving them a [nội dung] to spend [nội dung] there and come back together."}),
 ("de42", None, "Because learners develop at different rates, a single pace of instruction may hold back the most able while leaving slower learners behind.",
  {"structure": "Because learners develop at different rates, a single [nội dung] of [nội dung] may hold back the most able while leaving slower learners behind."}),
 ("de43", None, "Keeping farmland intact can help a region continue producing food locally, rather than depending entirely on supplies transported from far away.",
  {"structure": "Keeping [nội dung] intact can help a [nội dung] continue producing [nội dung] locally, rather than depending entirely on supplies transported from far away."}),
 ("de49", None, "High-achieving students can progress faster without being held back, while struggling learners receive focused support at their own pace.",
  {"structure": "High-achieving students can progress faster without being held back, while struggling learners receive focused support at their own [nội dung]."}),
 ("de61", None, "Time away can be used to seek support, restore a manageable routine and evaluate which working conditions produced the problem.",
  {"structure": "Time away can be used to seek support, [nội dung] a manageable [nội dung] and evaluate which working conditions produced the [nội dung]."}),
 ("de71", None, "When policy shifts some demand away from aviation, rail services gain a larger passenger base and a stronger case for investment.",
  {"structure": "When [nội dung] shifts some demand away from [nội dung], [nội dung] services gain a larger [nội dung] and a stronger [nội dung] for investment."}),
 ("de79", None, "Urban layout and cycling infrastructure help explain why cities differ in their use of cars and bicycles; where cycling is safe and practical, I see a shift away from cars as the better development.",
  {"structure": "Urban [nội dung] and cycling [nội dung] help explain why cities differ in their use of cars and bicycles; where cycling is safe and practical, I see a shift away from cars as the better development."}),
 ("de89", None, "A bypass around a crowded town centre can divert through-traffic away from local streets.",
  {"structure": "A [nội dung] around a crowded [nội dung] can divert through-traffic away from local streets."}),
 ("de89", None, "A targeted bypass can divert freight and through-traffic away from streets that also serve shops and homes.",
  {"structure": "A targeted [nội dung] can divert [nội dung] and through-traffic away from streets that also serve shops and homes."}),
 ("de89", None, "A wider road network can divert freight and through-traffic away from streets that also serve shops and homes, while still serving the many trips fixed routes miss.",
  {"structure": "A wider [nội dung] can divert [nội dung] and through-traffic away from streets that also serve shops and homes, while still serving the many trips fixed routes miss."}),
 ("de89", None, "For example, a bypass around a crowded town centre can divert through-traffic away from local streets, reducing congestion where shoppers and buses compete for space.",
  {"structure": "For example, a [nội dung] around a crowded [nội dung] can divert through-traffic away from local streets, reducing [nội dung] where shoppers and buses compete for [nội dung]."}),
 ("de94", None, "While I acknowledge the broad benefits of children's sport, I largely oppose shifting funding priority away from elite athlete preparation because international achievement can develop specialist systems and role models that inspire participation.",
  {"structure": "While I acknowledge the [nội dung] benefits of [nội dung] sport, I largely oppose shifting funding [nội dung] away from [nội dung] because international achievement can develop [nội dung] systems and [nội dung] models that inspire [nội dung]."}),
 ("de94", None, "I largely oppose shifting funding priority away from elite athlete preparation because specialist systems and successful role models can benefit people beyond medal winners, although children's sport still needs substantial resources.",
  {"structure": "I largely oppose shifting funding [nội dung] away from [nội dung] because [nội dung] systems and successful [nội dung] models can benefit [nội dung] beyond medal winners, although [nội dung] sport still needs substantial resources."}),
 ("de97", None, "A universal school-leaving age can also hold back teenagers who are ready for recognised training outside school.",
  {"structure": "A universal school-leaving [nội dung] can also hold back teenagers who are ready for recognised training outside [nội dung]."}),
 ("de99", None, "The main disadvantage of living away from home is the additional financial and emotional pressure placed on students.",
  {"structure": "The main disadvantage of living away from [nội dung] is the additional financial and emotional [nội dung] placed on students."}),
 ("de99", None, "Moving away can also remove the informal support students relied on at home during stressful periods.",
  {"structure": "Moving away can also remove the informal support students relied on at [nội dung] during stressful periods."}),
 ("de99", None, "Nevertheless, I believe the advantages outweigh these drawbacks because living away from home develops independence and practical life skills.",
  {"structure": "Nevertheless, I believe the advantages outweigh these drawbacks because living away from [nội dung] develops independence and practical [nội dung] skills."}),
 ("de99", None, "In some countries, it is common for university students to live away from the family home while they study.",
  {"structure": "In some countries, it is common for [nội dung] students to live away from the family [nội dung] while they study."}),
 ("de99", None, "Although living away from home increases costs and can cause homesickness, I believe the advantages outweigh the disadvantages because independent living develops self-reliance, practical skills, and personal growth.",
  {"structure": "Although living away from [nội dung] increases costs and can cause [nội dung], I believe the advantages outweigh the disadvantages because independent living develops self-reliance, practical skills, and personal [nội dung]."}),
 ("de100", None, "Developing jobs and services in smaller cities and rural areas can spread demand away from the largest cities, where housing and transport are overloaded.",
  {"structure": "Developing [nội dung] and services in smaller cities and rural areas can spread demand away from the largest cities, where housing and transport are overloaded."}),
 ("de100", None, "Developing jobs and services in smaller cities and rural areas can spread demand away from the largest cities.",
  {"structure": "Developing [nội dung] and services in smaller cities and rural areas can spread demand away from the largest cities."}),
 ("de103", None, "That maturity can help them settle into university life, manage deadlines and cope with living away from home.",
  {"structure": "That [nội dung] can help them settle into [nội dung], manage deadlines and cope with living away from [nội dung]."}),
 ("de109", None, "Work that requires long hours, commuting or moving away for work leaves adults unable to be with their parents regularly.",
  {"structure": "Work that requires long [nội dung], commuting or moving away for work leaves adults unable to be with their parents regularly."}),
 ("de110", None, "A child in a flat with no balcony, for instance, cannot easily play outside after school if the nearest park is a bus ride away.",
  {"structure": "A [nội dung] in a [nội dung] with no [nội dung], for instance, cannot easily play outside after [nội dung] if the nearest [nội dung] is a [nội dung] ride away."}),
 ("de97", None, "A trainee electrician, for instance, may learn circuit safety while practising on equipment under an instructor’s supervision.",
  {"structure": "A [nội dung] electrician, for instance, may learn [nội dung] while practising on equipment under an instructor’s supervision."}),
]

CUE_PAIRS = [
 # E BLOCKING + scan true positives (obligatory complement)
 ("de56", "online benefit application excludes", "online benefit application excludes elderly residents"),
 ("de56", "give public agencies", "give public agencies a defensible basis"),
 ("de65", "give life", "give life meaning"),
 ("de70", "give support workers", "give support workers a dependable way"),
 ("de76", "give hesitant customers", "give hesitant customers an immediate reason"),
 ("de77", "change gives multiple builders", "change gives multiple builders the chance"),
 ("de112", "disagree with giving science", "disagree with giving science a larger share"),
 ("de94", "offer talented young athletes", "offer talented young athletes a credible progression route"),
 ("de52", "these small interruptions may reduce", "these small interruptions may reduce the sense"),
 ("de87", "caring duties restrict", "caring duties restrict daily travel"),
 ("de97", "Age alone does not show", "Age alone does not show whether"),
 ("de6", "cannot recycle leaves", "cannot recycle leaves households discarding"),
 ("de109", "moving away for work leaves", "moving away for work leaves adults unable"),
 ("de35", "resources and damages", "damages the destination"),
 ("de22", "crime and marks", "marks the seriousness of offending"),
 ("de72", "draw from visible achievement outweighs", "outweighs the narrower harm"),
 ("de38", "Consistent speed enforcement targets", "targets a dangerous behaviour"),
 ("de112", "larger share signals", "larger share signals that those abilities matter less"),
 # E minors weak/fragment cues, sampled 2025 routes
 ("de53", "Economic growth", "Economic growth creates jobs"),
 ("de53", "food-processing plant", "hire local workers"),
 ("de53", "predictable contracts", "under predictable contracts"),
 ("de53", "household budgets", "lift household budgets permanently"),
 ("de53", "jobs and public revenue", "creates jobs and public revenue"),
 ("de53", "Wages and reliable demand", "can lift household budgets"),
 ("de53", "education and healthcare", "public services such as education and healthcare"),
 ("de47", "international sporting event", "hosting an international sporting event"),
 ("de47", "international sporting event", "Playing host to an international sporting event"),
 ("de47", "international sporting event", "Hosting an international sporting event can be beneficial"),
 ("de47", "host country", "benefits the host country"),
 ("de47", "improved bus corridor", "An improved bus corridor built for spectators"),
 ("de44", "social cohesion", "promotes physical health, social cohesion"),
 ("de44", "regular physical activity", "make regular physical activity easier to sustain"),
 ("de44", "guidance from coaches", "Scheduled sessions and guidance from coaches"),
 ("de44", "supervised exercise", "offer pupils supervised exercise"),
 ("de44", "self-discipline and teamwork", "practising self-discipline and teamwork"),
 ("de50", "printed book", "Reading a printed book"),
 ("de50", "printed novels", "class set of printed novels"),
 ("de50", "licence fees", "without licence fees or software updates"),
 ("de50", "sustained reading", "require sustained reading"),
 ("de50", "sustained reading", "retaining print for sustained reading"),
 ("de50", "sustained reading", "remain available for sustained reading"),
 ("de50", "sustained reading", "important role in sustained reading"),
 ("de50", "cultural significance", "device-free access and cultural significance"),
 ("de52", "useful information", "makes useful information more accessible"),
 ("de52", "mobile messaging", "mobile messaging allows everyday decisions"),
 ("de52", "another city", "working in another city"),
 ("de52", "unexpected change", "an unexpected change requires a quick response"),
 ("de52", "largely disagree", "I largely disagree that the disadvantages outweigh"),
 ("de52", "largely disagree", "I largely disagree that the disadvantages of communication technology outweigh"),
 ("de54", "national identity", "loss of national identity"),
 ("de54", "national identity", "weaken national identity"),
 ("de54", "Global brands", "Global brands, media, and consumer culture"),
 ("de77", "housing supply", "contribution to new housing supply"),
 ("de77", "housing supply", "contribute to urban housing supply"),
 ("de77", "delivery capacity", "finance and delivery capacity"),
 ("de77", "ventilation standards", "meeting fire and ventilation standards"),
 ("de77", "entirely new development", "starting an entirely new development"),
 ("de70", "social instability", "crime, and social instability"),
 ("de70", "health problems", "linked to severe health problems"),
 ("de70", "unsafe household", "leaving an unsafe household"),
 ("de70", "prolonged exclusion", "becomes prolonged exclusion"),
 ("de83", "enjoyment of an advertisement", "separate enjoyment of an advertisement from their purchasing plans"),
 ("de83", "background entertainment", "treat them as mere background entertainment"),
 ("de83", "humorous snack commercial", "laugh at a humorous snack commercial"),
 ("de83", "memorable emotional reaction", "a memorable emotional reaction does not necessarily create"),
 ("de97", "schooling until 18", "schooling until 18 would not suit"),
 ("de97", "schooling until 18", "I support schooling until 18 for everyone"),
 ("de97", "supervised task", "connect each technical principle to a supervised task"),
 ("de97", "instructor’s supervision", "under an instructor’s supervision"),
 ("de109", "assistance easier to schedule", "make family assistance easier to schedule"),
 ("de109", "without abandoning employment", "accompany a parent to a clinic without abandoning employment"),
 ("de109", "support systems", "expanding support systems for elderly care"),
 ("de109", "elderly care", "support systems for elderly care"),
 ("de109", "home care services", "Subsidised home care services"),
 ("de63", "a pupil", "a pupil who watches television throughout the evening"),
 ("de63", "greater influence", "viewing time has the greater influence"),
 ("de63", "greater influence", "has a greater influence on their behaviour"),
 ("de63", "excessive viewing", "excessive viewing damages"),
 ("de63", "excessive viewing", "harm of excessive viewing"),
 ("de63", "excessive viewing", "excessive viewing reduces time"),
 ("de63", "excessive viewing", "excessive viewing displaces sleep"),
 ("de63", "can affect behaviour", "can affect behaviour even when the programmes are educational"),
 ("de68", "Rehabilitation services", "Rehabilitation services should identify"),
 ("de68", "someone attend scheduled treatment sessions", "helping someone attend scheduled treatment sessions"),
 ("de46", "false payment page", "lead to a false payment page"),
 ("de46", "stolen funds", "stolen funds may be moved"),
 ("de46", "detect and prosecute", "difficult to detect and prosecute"),
 ("de46", "identity theft", "Online fraud and identity theft"),
 ("de46", "identity theft", "identity theft, and online fraud"),
 ("de56", "social sciences", "humanities and social sciences provide benefits"),
 ("de56", "social sciences", "funding social sciences, governments can develop"),
 ("de56", "science alone", "benefits that science alone cannot deliver"),
 ("de56", "cultural understanding", "deepens cultural understanding"),
]

SUBS = [
 ("de56", ("vi", "idea"), "đơn xin trợ cấp trực tuyến gây khó cho người cao tuổi",
  "đơn xin trợ cấp trực tuyến loại trừ người cao tuổi"),
 ("de56", ("vi", "idea"), "khoa học tự nhiên không thể tự mình cung cấp",
  "khoa học đơn thuần không thể cung cấp"),
 ("de109", ("vi", "idea"), "điều chỉnh giờ làm một ngày mỗi tuần",
  "điều chỉnh giờ làm mỗi tuần một lần"),
]

# Route-label substring pairs across stances (shorthand -> full gist)
LABEL_SUBS = [
 ("de53", "tăng trưởng liên tục chiếm đất/năng lượng/nguyên liệu",
  "tăng trưởng liên tục chiếm thêm đất, năng lượng và nguyên liệu nên gây hại môi trường"),
 ("de53", "nhà máy đẩy chi phí nước thải sang hộ/nông trại",
  "nhà máy tăng sản lượng mà không xử lý nước thải đẩy chi phí sang hộ dân và nông trại lân cận"),
 ("de53", "phá rừng mở mỏ làm yếu chống lũ/xói mòn",
  "phá rừng để mở mỏ hoặc đồn điền làm yếu hệ thống tự nhiên chống lũ và xói mòn"),
 ("de53", "dịch vụ trực tiếp bỏ nhu cầu thu nhập tăng để mua",
  "cung cấp dịch vụ trực tiếp giảm nhu cầu tăng thu nhập chỉ để mua sắm"),
 ("de53", "tài nguyên đã có, tập trung vào tiêu dùng thừa",
  "tài nguyên đã tồn tại nhưng tập trung vào tiêu dùng thừa của người giàu"),
 ("de53", "chia sẻ việc sang chăm sóc/sửa chữa/phục hồi",
  "chia sẻ việc làm sang chăm sóc, sửa chữa và phục hồi môi trường"),
 ("de53", "phân bổ không tăng trưởng chỉ xáo tổng cố định",
  "phân bổ lại mà không tăng trưởng chỉ xáo trộn một tổng cố định"),
 ("de53", "doanh nghiệp mở rộng tạo việc đều cho hộ bấp bênh",
  "doanh nghiệp mở rộng tạo việc làm thu nhập ổn định cho hộ trước đó kiếm sống bấp bênh"),
 ("de53", "hoạt động thêm mở cơ sở thuế cho trường/phòng khám",
  "hoạt động kinh tế gia tăng mở rộng cơ sở thuế cho trường học, phòng khám và hạ tầng"),
 ("de53", "trả giá phát thải thúc thiết kế lại quy trình",
  "buộc trả giá phát thải thúc doanh nghiệp thiết kế lại quy trình sản xuất"),
 ("de53", "tăng trưởng tài trợ nghiên cứu/thiết bị sạch hơn",
  "tăng trưởng tài trợ nghiên cứu và thiết bị sản xuất sạch hơn"),
 ("de53", "giới hạn thực thi tách giá trị khỏi thiệt hại",
  "giới hạn được thực thi giúp tách giá trị kinh tế khỏi thiệt hại môi trường"),
 ("de52", "những công nghệ này tạo ra cơ hội chưa từng có",
  "công nghệ giao tiếp tạo cơ hội liên lạc, học tập và làm việc chưa từng có"),
 ("de77", "ưu đãi hạ chi phí → tư nhân triển khai thêm dự án",
  "ưu đãi hạ chi phí giúp nhà phát triển tư nhân triển khai thêm dự án nhà ở"),
 ("de83", "cảm xúc/màu/người nổi tiếng → liên tưởng tiềm thức",
  "cảm xúc, màu sắc và người nổi tiếng trong quảng cáo tạo liên tưởng tiềm thức với thương hiệu"),
 ("de50", "khác với màn hình đa chức năng",
  "sách in khác màn hình đa chức năng vì không gây xao nhãng số"),
 ("de63", "bắt chước trên truyền hình thành thái độ",
  "trẻ bắt chước hành vi trên truyền hình và hình thành thái độ từ đó"),
 ("de109", "công việc chiếm thời gian",
  "công việc chiếm quá nhiều thời gian khiến người lớn ít chăm sóc cha mẹ già"),
 ("de109", "người chăm sóc tại nhà và trung tâm ban ngày",
  "người chăm sóc tại nhà và trung tâm chăm sóc ban ngày hỗ trợ người cao tuổi"),
 ("de30", "định hướng nghệ thuật/khoa học theo giới",
  "định kiến giới định hướng nữ sinh vào nghệ thuật, nam sinh vào khoa học"),
 ("de44", "tham gia tự chọn, lợi ích thay thế được, xã hội không phụ thuộc vào thể thao",
  "tham gia thể thao là tự chọn, lợi ích của nó thay thế được và xã hội không phụ thuộc vào nó"),
 ("de70", "nhà ở ổn định cải thiện việc học của trẻ em",
  "nhà ở ổn định giúp trẻ em đi học đều và học tốt hơn"),
 ("de70", "Hướng 2 — nhà ở ổn định giúp người lớn duy trì việc làm",
  "Hướng 2 — chỗ ở ổn định giúp người lớn giữ việc làm và thu nhập"),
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

# Round-35 edit targets later rounds rewrote again (de48
# conclusion round 36, de61/de30 intro1 round 35 sync mirrors,
# de37 intro1 round 37): rerun on the current tree reports
# SUPERSEDED, not UNMATCHED, with changes=0.
SUPERSEDED_EN = {
    "On balance, individuals remain responsible for their "
    "daily choices, but governments should ensure that "
    "citizens have access to healthy food and lifestyles by "
    "changing the conditions that make healthy choices "
    "possible at scale.",
    "Some people argue that being unemployed is preferable "
    "to having a job that brings no satisfaction.",
    "Young offenders who commit serious crimes should "
    "receive the same punishment as adults, some people "
    "believe.",
    "Arts subjects tend to attract girls, whereas science "
    "subjects are more often chosen by boys, in many "
    "countries.",
}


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
            if r["en"] == old_en or ("en" in fields and r["en"] == fields["en"]):
                if r["en"] == old_en:
                    matched += 1
                else:
                    already += 1
                for f, new in fields.items():
                    if r.get(f) != new:
                        changes.append((path, f))
                        r[f] = new
            elif "en" not in fields and all(r.get(f) == v for f, v in fields.items()):
                already += 1
        print(f"{pid} edit matched={matched} already={already} :: {old_en[:70]}")
        if not matched and not already:
            if old_en in SUPERSEDED_EN:
                # Later hand rounds rewrote this record again, so
                # neither the round-35 old nor new EN survives on
                # the current tree; changes stay 0.  On the
                # 7d275c5 base this branch never triggers (the
                # edit matches there), so the round-35 pipeline
                # still reproduces a546f47 byte-exact.
                print(f"  SUPERSEDED by later round {pid} "
                      f"[{path_contains}]: {old_en[:70]}")
            else:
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
