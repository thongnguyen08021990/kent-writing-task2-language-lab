#!/usr/bin/env python3
"""Round 40 HAND-EDIT fixer - source 2025 only (2025.json), base 2813cae.

Owner confirmed 2026-12-21: "Xac nhan, cu xu ly repo Language Lab
tiep di". Rules ONLY scanned candidates (scratch ~/workspace/.r40h25);
every final string below is hand-written per record, keyed by exact
path + exact old EN (or exact old cue/label). Idempotent: rerun = 0.
No commit/push/overlay/JS edits in this script.

BLOCKING A (stance sample):
- de24 Tab1 analysis preview promised social media/celebrity/
  marketing/workplace, but the primary route deploys filtered
  images/idealised standards + marketing, and workplace only in
  the alternative route. Source-owned fix: intro2 + conclusion now
  preview exactly the primary causes; alternative body1 label now
  names the workplace gist. OVERLAY NOTE (exact, integrator):
  de24 tab1_paraphrase.analysis[2] old "Mo bai nen bao truoc du
  cac nguyen nhan se trien khai: social media, celebrity,
  marketing va ap luc ngoai hinh noi lam viec." -> new "Mo bai
  bao truoc hai nguyen nhan cua tuyen chinh: ap luc ngoai hinh tu
  hinh anh da loc/tieu chuan sac dep ly tuong hoa va tiep thi
  phau thuat tham my; ap luc noi lam viec chi thuoc tuyen thay
  the body1, khong dua vao mo bai tuyen chinh." (with diacritics
  in the report; ASCII here only to keep this docstring plain).
- de47 view_a_stronger was conditional (benefits outweigh costs
  when/provided budgets realistic), collapsing into integrated.
  Now truly A-stronger unconditional: intro2, conclusion, body2
  topic (3 routes), body2 primary s2/s5 and primary label assert
  lasting gains outweigh even substantial costs; the conditional
  criterion remains only in integrated. OVERLAY NOTE: de47 Tab1
  analysis line "Dieu kien ngan sach thuc te/ha tang dung lau dai
  la tieu chi cua quan diem A va y kien tich hop..." must become
  "Quan diem A khang dinh loi ich lau dai vuot chi phi khong dieu
  kien; dieu kien ngan sach thuc te/ha tang dung lau dai chi la
  tieu chi cua y kien tich hop." Stance position/label overlay
  copies of view_a take the new source text via sync.
- de49 view B (students of different abilities studying together)
  had been redefined as mixed-ability classrooms. Intro1 (3
  stances), both stronger intro2s, integrated intro2/conclusion,
  view_b conclusion, B topic sentences (view_a body1 x2 routes,
  view_b body2 x2, integrated body2 x2) and B primary labels now
  tie B to non-selective schools where students of different
  abilities study together; mixed-ability classes/tasks remain
  only as the in-school mechanism. view_a conclusion drops its
  provided-clause so A is not conditional either.

BLOCKING E (alt-route sample):
- de70 cue "add further costs year" cut the idiom -> "add further
  costs year after year" (6 copies).
- de66 alt labels were the generic "lua chon ngoai dai hoc nhanh
  va dang gia" although the routes run through a vocational
  course / electrical apprentice; labels rewritten per stance
  with the course/apprentice gist (3 labels).

CORPUS SCANS 2025 (scratch .r40h25/scan*.txt, hand-read):
- Stronger conditional collapse: conditional-marker scan of
  stronger intro2/conclusion/labels 49 rows + body s1/s2 35 rows.
  True collapses hand-fixed: de46 view_a (provided safeguards /
  when safeguards; body topic "carefully governed", opposing
  topic in view_b body1 x3 routes), de54 view_b (weakens identity
  only when support is lacking -> unconditional weakening),
  de48 view_b conclusion (once access secured, individual
  responsibility = integrated shared stance -> removed), de49
  view_a conclusion above, de82 primary label dependence clause
  (3 stances) sharpened. Concessions (even if/even though),
  mechanism conditions and where-clauses left unchanged.
- B redefinition: 26 discuss-both prompts hand-read (question vs
  view_b intro2/conclusion/body2 topic + opposing topic). Only
  de49 redefined B's mechanism; de45 minor: government-funded ->
  government-organised (intro2 + body1 topic x2) to match view_a
  "organise" and the question's responsibility wording. Others
  are elaborations of B, not substitutions; left unchanged.
- Tab1 preview not deployed: 45 preview-ish analysis lines
  hand-read against source intro/body; specific preview lists
  de24/de25/de26/de27/de28/de29/de36 checked - only de24
  mismatched (fixed above); de47 analysis conditional line is
  the overlay note above.
- Cue idiom/head cut: idiom-next scan 16 raw/3 uniq (de70 fixed;
  de44 "free time" + adjunct, de65 below); cue-ends-function 3
  (elliptical/complete, left); adj-suffix-next 400/228 and
  possessive/comparative-end 41/24 hand-read - true head cuts
  completed: de22 repeated non-violent offending, de26 safeguard
  plant as well as animal species, de37 feel like a denial of
  that justice (x4), de15 tailor lessons to match their child's
  unique learning pace (x2, contained "learning pace" dropped),
  de35 to the community's own rhythms (x3) / culture on the
  community's own terms, de72 young people's values (x2),
  de65 Investing time in these non-work roles.
- Label gist duplicates primary: within-body overlap scan 3
  (de100/de103/de107) - primary/alt labels rewritten to each
  route's distinct gist; short labels <=6 words 5 (de110/de111/
  de112/de113 x2) sharpened to route gist.
- Cue not verbatim (case only): 7 raw/4 uniq fixed to verbatim
  (de47 Hosting, de103 A gap year, de104 Many large firms x4,
  de113 public money).

OVERLAY SYNC NOTES: every EN/vi/idea/words/structure, label and
cue change below syncs to overlay/Tab3/Tab4 copies of the same
record (incl. dropped contained cue de15); plus the two exact
Tab1 analysis replacements for de24/de47 above. No other overlay
text is owned by this script.
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def P(pid, stance, *rest):
    return (pid, "stances", stance) + rest

# (paths, exact old EN, {field: hand-written new})
FIELD_EDITS = [
 # ---- de24 preview = primary route ----
 ([P("de24","default","intro","intro2")],
  "Appearance pressure from social media, celebrity culture and the marketing of cosmetic surgery is a major driver of this trend; I believe it is largely negative because it poses significant health risks and reinforces dissatisfaction with appearance.",
  {"en": "Appearance pressure from filtered images and idealised beauty standards, together with the marketing of cosmetic surgery, is a major driver of this trend; I believe it is largely negative because it poses significant health risks and reinforces dissatisfaction with appearance.",
   "vi": "Áp lực ngoại hình từ hình ảnh đã lọc và tiêu chuẩn sắc đẹp lý tưởng hóa, cùng với tiếp thị phẫu thuật thẩm mỹ, là động lực lớn của xu hướng này; tôi tin nó phần lớn tiêu cực vì đặt ra rủi ro sức khỏe đáng kể và củng cố sự bất mãn với ngoại hình.",
   "idea": "Lập trường của bài: áp lực ngoại hình từ hình ảnh đã lọc, tiêu chuẩn sắc đẹp lý tưởng hóa và tiếp thị phẫu thuật thẩm mỹ là động lực lớn; xu hướng phần lớn tiêu cực vì rủi ro sức khỏe và bất mãn ngoại hình",
   "words": ["Appearance pressure", "idealised beauty standards", "marketing of cosmetic surgery"],
   "structure": "[nội dung] from filtered images and idealised [nội dung] standards, together with the marketing of cosmetic [nội dung], is a major [nội dung] of this [nội dung]; I believe it is largely negative because it poses significant [nội dung] risks and reinforces dissatisfaction with [nội dung]."}),
 ([P("de24","default","conclusion","conclusion")],
  "On balance, appearance pressure from social media, celebrity culture and marketing drives much cosmetic surgery, and I regard the trend as largely negative because of health risks and the potential to deepen dissatisfaction with appearance.",
  {"en": "On balance, appearance pressure from filtered images and idealised beauty standards, together with marketing, drives much cosmetic surgery, and I regard the trend as largely negative because of health risks and the potential to deepen dissatisfaction with appearance.",
   "vi": "Xét tổng thể, áp lực ngoại hình từ hình ảnh đã lọc và tiêu chuẩn sắc đẹp lý tưởng hóa, cùng với tiếp thị, thúc đẩy phần lớn phẫu thuật thẩm mỹ, và tôi coi xu hướng này phần lớn tiêu cực vì rủi ro sức khỏe và nguy cơ làm sâu thêm bất mãn với ngoại hình.",
   "idea": "Khép lập luận: áp lực ngoại hình từ hình ảnh đã lọc, tiêu chuẩn sắc đẹp lý tưởng hóa và tiếp thị thúc đẩy phẫu thuật thẩm mỹ; xu hướng phần lớn tiêu cực vì rủi ro sức khỏe và bất mãn ngoại hình",
   "words": ["idealised beauty standards", "regard the trend", "dissatisfaction with appearance"],
   "structure": "On balance, [nội dung] from filtered images and idealised [nội dung] standards, together with marketing, drives much cosmetic [nội dung], and I regard the [nội dung] as largely negative because of [nội dung] risks and the potential to deepen [nội dung] with [nội dung]."}),
 # ---- de47 view_a unconditional ----
 ([P("de47","view_a_stronger","intro","intro2")],
  "While some argue that hosting can have serious negative effects, I believe hosting an international sporting event benefits the host country on balance, because its economic and cultural advantages outweigh the costs when budgets are kept realistic.",
  {"en": "While some argue that hosting can have serious negative effects, I believe hosting an international sporting event benefits the host country on balance, because its lasting economic and cultural advantages outweigh even substantial costs.",
   "vi": "Dù một số người cho rằng đăng cai có thể gây tác động tiêu cực nghiêm trọng, tôi tin đăng cai sự kiện thể thao quốc tế nhìn chung có lợi cho nước chủ nhà, vì lợi ích kinh tế và văn hóa lâu dài của nó vượt cả những chi phí đáng kể.",
   "idea": "Lập trường của bài: đăng cai nhìn chung có lợi; lợi ích kinh tế, văn hóa lâu dài vượt cả chi phí đáng kể",
   "words": ["benefits the host country on balance", "outweigh even substantial costs"],
   "structure": "While some argue that hosting can have serious negative effects, I believe hosting an international sporting [nội dung] benefits the host country on balance, because its lasting economic and cultural advantages outweigh even substantial costs."}),
 ([P("de47","view_a_stronger","conclusion","conclusion")],
  "On balance, I support hosting an international sporting event: its economic and cultural benefits outweigh the costs, provided budgets are realistic and infrastructure is planned for lasting use.",
  {"en": "On balance, I support hosting an international sporting event: its lasting economic and cultural benefits outweigh the costs and leave gains long after the event ends.",
   "vi": "Xét tổng thể, tôi ủng hộ đăng cai sự kiện thể thao quốc tế: lợi ích kinh tế và văn hóa lâu dài của nó vượt chi phí và để lại thành quả rất lâu sau khi sự kiện kết thúc.",
   "idea": "Khép lập luận: ủng hộ đăng cai; lợi ích kinh tế, văn hóa lâu dài vượt chi phí",
   "words": ["I support hosting", "benefits outweigh the costs"],
   "structure": "On balance, I support hosting an international sporting [nội dung]: its lasting economic and cultural benefits outweigh the costs and leave gains long after the [nội dung] ends."}),
 ([P("de47","view_a_stronger","body2","primary","b2s1"),
   P("de47","view_a_stronger","body2","g7_12_main","b2s1"),
   P("de47","view_a_stronger","body2","g7_12_alt","b2s1")],
  "I believe hosting an international sporting event benefits the host country on balance, bringing significant economic and cultural gains that outweigh well-controlled costs.",
  {"en": "I believe hosting an international sporting event benefits the host country on balance, bringing significant economic and cultural gains that outweigh the costs of staging it.",
   "vi": "Tôi tin đăng cai sự kiện thể thao quốc tế nhìn chung có lợi cho nước chủ nhà, mang lại thành quả kinh tế và văn hóa đáng kể vượt chi phí tổ chức.",
   "idea": "Luận điểm chính: đăng cai nhìn chung có lợi; thành quả kinh tế, văn hóa vượt chi phí tổ chức",
   "words": ["benefits the host country on balance", "outweigh the costs of staging it"],
   "structure": "I believe hosting an international sporting [nội dung] benefits the host country on balance, bringing significant economic and cultural gains that outweigh the costs of staging it."}),
 ([P("de47","view_a_stronger","body2","primary","b2s2")],
  "When costs are controlled, events create jobs, boost tourism and attract foreign investment while showcasing the nation's culture to a global audience.",
  {"en": "Events create jobs, boost tourism and attract foreign investment while showcasing the nation's culture to a global audience.",
   "vi": "Sự kiện tạo việc làm, thúc đẩy du lịch và thu hút đầu tư nước ngoài, đồng thời giới thiệu văn hóa của quốc gia với khán giả toàn cầu.",
   "idea": "Lý do trực tiếp: sự kiện tạo việc làm, thúc đẩy du lịch, thu hút đầu tư và giới thiệu văn hóa",
   "words": ["create jobs, boost tourism and attract foreign investment"],
   "structure": "Events create jobs, boost tourism and attract foreign [nội dung] while showcasing the nation's culture to a global [nội dung]."}),
 ([P("de47","view_a_stronger","body2","primary","b2s5")],
  "For example, a host city that reuses existing venues and links event spending to long-term urban projects may gain tourism and regeneration benefits without relying on prestige alone.",
  {"en": "For example, a host city can gain visitors, business and improved transport links that continue serving residents long after the closing ceremony.",
   "vi": "Ví dụ, một thành phố đăng cai có thể có thêm khách, hoạt động kinh doanh và các tuyến giao thông được cải thiện, tiếp tục phục vụ người dân rất lâu sau lễ bế mạc.",
   "idea": "Minh họa: thành phố đăng cai có thêm khách, kinh doanh và giao thông tốt hơn lâu dài",
   "words": ["improved transport links", "long after the closing ceremony"],
   "structure": "For example, a host [nội dung] can gain visitors, business and improved transport links that continue serving residents long after the closing [nội dung]."}),
 # ---- de49 B = non-selective schools, studying together ----
 ([P("de49",s,"intro","intro1") for s in ("view_a_stronger","view_b_stronger","integrated")],
  "Whether schools should select students based on academic ability or promote mixed-ability classrooms remains a subject of debate.",
  {"en": "Whether schools should select students based on academic ability or admit students of different abilities to study together without selection remains a subject of debate.",
   "vi": "Việc trường học nên tuyển chọn học sinh theo năng lực học tập hay nhận học sinh có năng lực khác nhau vào học cùng nhau mà không tuyển chọn vẫn là chủ đề tranh luận.",
   "idea": "Diễn đạt lại đề: tuyển chọn theo năng lực học tập hay nhận học sinh khác năng lực học cùng nhau không tuyển chọn",
   "words": ["students of different abilities to study together", "subject of debate"],
   "structure": "Whether schools should select students based on academic [nội dung] or admit students of different abilities to study together without selection remains a subject of debate."}),
 ([P("de49","view_a_stronger","intro","intro2")],
  "While some argue that mixed-ability classes support equality and prepare students for diverse social environments, I believe selective admission by academic ability can help schools match the level of challenge more closely to learners' needs.",
  {"en": "While some argue that non-selective schools, where students of different abilities study together, support equality and prepare students for diverse social environments, I believe selective admission by academic ability can help schools match the level of challenge more closely to learners' needs.",
   "vi": "Dù một số người cho rằng trường không tuyển chọn, nơi học sinh có năng lực khác nhau học cùng nhau, hỗ trợ bình đẳng và chuẩn bị cho học sinh môi trường xã hội đa dạng, tôi tin tuyển chọn đầu vào theo năng lực học tập có thể giúp trường khớp mức thử thách sát hơn với nhu cầu của người học.",
   "idea": "Lập trường của bài: tuyển chọn theo năng lực giúp khớp mức thử thách với nhu cầu người học, dù trường không tuyển chọn hỗ trợ bình đẳng",
   "words": ["non-selective schools", "selective admission by academic ability"],
   "structure": "While some argue that non-selective [nội dung], where students of different abilities study together, support equality and prepare students for diverse social environments, I believe selective admission by academic [nội dung] can help schools match the level of challenge more closely to learners' needs."}),
 ([P("de49","view_a_stronger","conclusion","conclusion")],
  "On balance, selective admission by academic ability can help schools provide appropriately challenging lessons, provided selection is reassessed and transfer remains possible.",
  {"en": "On balance, selective admission by academic ability can help schools provide appropriately challenging lessons matched to learners' current attainment.",
   "vi": "Xét tổng thể, tuyển chọn đầu vào theo năng lực học tập có thể giúp trường đưa ra bài học có độ thử thách phù hợp với trình độ hiện tại của người học.",
   "idea": "Khép lập luận: tuyển chọn theo năng lực giúp bài học vừa sức thách thức với trình độ hiện tại",
   "words": ["selective admission by academic ability", "appropriately challenging lessons"],
   "structure": "On balance, selective admission by academic [nội dung] can help schools provide appropriately challenging lessons matched to learners' current [nội dung]."}),
 ([P("de49","view_b_stronger","intro","intro2")],
  "While some argue that selecting students by academic ability allows schools to deliver more appropriately challenging lessons, I firmly believe that mixed-ability classrooms are generally better because they promote social equality and prepare students for diverse real-world environments.",
  {"en": "While some argue that selecting students by academic ability allows schools to deliver more appropriately challenging lessons, I firmly believe that non-selective schools, where students of different abilities study together, are generally better because they promote social equality and prepare students for diverse real-world environments.",
   "vi": "Dù một số người cho rằng tuyển chọn học sinh theo năng lực học tập giúp trường đưa ra mức thử thách phù hợp hơn, tôi tin chắc rằng trường không tuyển chọn, nơi học sinh có năng lực khác nhau học cùng nhau, thường tốt hơn vì thúc đẩy bình đẳng xã hội và chuẩn bị cho học sinh môi trường thực tế đa dạng.",
   "idea": "Lập trường của bài: tin chắc trường không tuyển chọn, học sinh khác năng lực học cùng nhau, tốt hơn vì bình đẳng xã hội và môi trường đa dạng",
   "words": ["non-selective schools", "students of different abilities study together", "social equality"],
   "structure": "While some argue that selecting students by academic [nội dung] allows schools to deliver more appropriately challenging lessons, I firmly believe that non-selective [nội dung], where students of different abilities study together, are generally better because they promote social [nội dung] and prepare students for diverse real-world environments."}),
 ([P("de49","view_b_stronger","conclusion","conclusion")],
  "On balance, mixed-ability classrooms are generally better because they foster equality, empathy, and well-rounded development, even though selective education can challenge high-achievers.",
  {"en": "On balance, non-selective schools where students of different abilities study together are generally better because they foster equality, empathy, and well-rounded development, even though selective education can challenge high-achievers.",
   "vi": "Xét tổng thể, trường không tuyển chọn, nơi học sinh có năng lực khác nhau học cùng nhau, thường tốt hơn vì nuôi dưỡng bình đẳng, đồng cảm và phát triển toàn diện, dù giáo dục tuyển chọn có thể thử thách học sinh giỏi.",
   "idea": "Khép lập luận: trường không tuyển chọn, học sinh khác năng lực học cùng nhau, tốt hơn vì bình đẳng, đồng cảm, phát triển toàn diện",
   "words": ["non-selective schools", "students of different abilities study together", "On balance"],
   "structure": "On balance, non-selective [nội dung] where students of different abilities study together are generally better because they foster equality, empathy, and well-rounded development, even though selective education can challenge high-achievers."}),
 ([P("de49","integrated","intro","intro2")],
  "Mixed-ability schools should remain the default because they support inclusion and social learning, while selective admission should be limited to cases where a school's programme genuinely requires a particular level of prior attainment.",
  {"en": "Schools that do not select by academic ability, where students of different abilities study together, should remain the default because they support inclusion and social learning, while selective admission should be limited to cases where a school's programme genuinely requires a particular level of prior attainment.",
   "vi": "Trường không tuyển chọn theo năng lực học tập, nơi học sinh có năng lực khác nhau học cùng nhau, nên vẫn là mặc định vì hỗ trợ hòa nhập và học tập xã hội, còn tuyển chọn đầu vào chỉ nên giới hạn ở những trường hợp chương trình của trường thực sự đòi hỏi một mức trình độ đầu vào nhất định.",
   "idea": "Lập trường của bài: trường không tuyển chọn là mặc định vì hòa nhập và học tập xã hội; tuyển chọn chỉ khi chương trình thực sự đòi hỏi",
   "words": ["do not select by academic ability", "students of different abilities study together", "selective admission"],
   "structure": "Schools that do not select by academic [nội dung], where students of different abilities study together, should remain the default because they support inclusion and social learning, while selective admission should be limited to cases where a school's programme genuinely requires a particular level of prior [nội dung]."}),
 ([P("de49","integrated","conclusion","conclusion")],
  "Mixed-ability schooling should remain the norm for inclusion, with selective admission used only where a programme genuinely requires it and later transfer remains possible.",
  {"en": "Non-selective schooling, with students of different abilities studying together, should remain the norm for inclusion, with selective admission used only where a programme genuinely requires it and later transfer remains possible.",
   "vi": "Giáo dục không tuyển chọn, với học sinh có năng lực khác nhau học cùng nhau, nên vẫn là chuẩn mực vì hòa nhập, còn tuyển chọn đầu vào chỉ dùng khi chương trình thực sự đòi hỏi và việc chuyển trường sau này vẫn khả thi.",
   "idea": "Khép lập luận: trường không tuyển chọn là chuẩn mực hòa nhập; tuyển chọn chỉ khi chương trình đòi hỏi, vẫn chuyển trường được",
   "words": ["Non-selective schooling", "students of different abilities studying together", "selective admission"],
   "structure": "Non-selective schooling, with students of different abilities studying together, should remain the [nội dung] for inclusion, with selective admission used only where a programme genuinely requires it and later transfer remains possible."}),
 ([P("de49","view_a_stronger","body1","primary","b1s1"),
   P("de49","view_a_stronger","body1","g7_n26_de49_view_a_stronger_body1_alternative","b1s1"),
   P("de49","integrated","body2","primary","b2s1"),
   P("de49","integrated","body2","g7_n30_de49_integrated_body2_alternative","b2s1")],
  "Supporters of mixed-ability classrooms argue that mixed-ability classrooms are generally better because they promote social equality and prepare students for diverse real-world environments.",
  {"en": "Supporters of non-selective schools argue that having students of different abilities study together is generally better because it promotes social equality and prepares students for diverse real-world environments.",
   "vi": "Người ủng hộ trường không tuyển chọn cho rằng để học sinh có năng lực khác nhau học cùng nhau thường tốt hơn vì thúc đẩy bình đẳng xã hội và chuẩn bị cho học sinh môi trường thực tế đa dạng.",
   "idea": "Luận điểm chính: trường không tuyển chọn, học sinh khác năng lực học cùng nhau, tốt hơn vì bình đẳng xã hội và môi trường đa dạng",
   "words": ["Supporters of non-selective schools", "students of different abilities study together"],
   "structure": "Supporters of non-selective [nội dung] argue that having students of different abilities study together is generally better because it promotes social [nội dung] and prepares students for diverse real-world environments."}),
 ([P("de49","view_b_stronger","body2","primary","b2s1"),
   P("de49","view_b_stronger","body2","g7_n26_de49_view_b_stronger_body2_alternative","b2s1")],
  "I believe that mixed-ability classrooms are generally better because they promote social equality and prepare students for diverse real-world environments.",
  {"en": "I believe that non-selective schools, where students of different abilities study together, are generally better because they promote social equality and prepare students for diverse real-world environments.",
   "vi": "Tôi tin rằng trường không tuyển chọn, nơi học sinh có năng lực khác nhau học cùng nhau, thường tốt hơn vì thúc đẩy bình đẳng xã hội và chuẩn bị cho học sinh môi trường thực tế đa dạng.",
   "idea": "Luận điểm chính: trường không tuyển chọn, học sinh khác năng lực học cùng nhau, tốt hơn vì bình đẳng xã hội và môi trường đa dạng",
   "words": ["non-selective schools", "students of different abilities study together", "promote social equality"],
   "structure": "I believe that non-selective [nội dung], where students of different abilities study together, are generally better because they promote social [nội dung] and prepare students for diverse real-world environments."}),
 # ---- corpus: de46 view_a unconditional ----
 ([P("de46","view_a_stronger","intro","intro2")],
  "Although technology creates opportunities for new forms of crime, I believe its tools can prevent and detect crime more effectively than offenders can exploit them, provided effective safeguards govern their use.",
  {"en": "Although technology creates opportunities for new forms of crime, I believe its tools prevent and detect crime more effectively than offenders can exploit them.",
   "vi": "Dù công nghệ tạo cơ hội cho các hình thức tội phạm mới, tôi tin các công cụ của nó phòng ngừa và phát hiện tội phạm hiệu quả hơn mức tội phạm lợi dụng được chúng.",
   "idea": "Lập trường của bài: công cụ phòng ngừa, phát hiện tội phạm nặng hơn cơ hội phạm tội mới",
   "words": ["prevent and detect crime", "more effectively than offenders can exploit them"],
   "structure": "Although [nội dung] creates opportunities for new forms of [nội dung], I believe its tools prevent and detect [nội dung] more effectively than offenders can exploit them."}),
 ([P("de46","view_a_stronger","conclusion","conclusion")],
  "On balance, technological tools can improve monitoring, detection and prevention; I give these benefits greater weight when safeguards address the new forms of offending they enable.",
  {"en": "On balance, technological tools improve monitoring, detection and prevention, and I give these benefits greater weight than the new criminal opportunities technology creates.",
   "vi": "Xét tổng thể, công cụ công nghệ tăng hiệu quả giám sát, phát hiện và phòng ngừa, và tôi coi lợi ích này quan trọng hơn những cơ hội phạm tội mới mà công nghệ tạo ra.",
   "idea": "Khép lập luận: lợi ích giám sát, phát hiện, phòng ngừa nặng hơn cơ hội phạm tội mới",
   "words": ["monitoring, detection and prevention", "greater weight than the new criminal opportunities"],
   "structure": "On balance, technological tools improve monitoring, [nội dung] and [nội dung], and I give these benefits greater [nội dung] than the new criminal opportunities technology creates."}),
 ([P("de46","view_a_stronger","body2",r,"b2s1") for r in ("primary","g7_12_main","g7_12_alt")],
  "I believe technology can make crime prevention and investigation more effective through carefully governed surveillance, forensic analysis and rapid information sharing.",
  {"en": "I believe technology makes crime prevention and investigation more effective through surveillance, forensic analysis and rapid information sharing.",
   "vi": "Tôi tin công nghệ làm phòng ngừa và điều tra tội phạm hiệu quả hơn nhờ giám sát, phân tích giám định và chia sẻ thông tin nhanh.",
   "idea": "Luận điểm chính: công nghệ làm phòng ngừa, điều tra hiệu quả hơn nhờ giám sát, giám định, chia sẻ thông tin",
   "words": ["crime prevention and investigation", "rapid information sharing"],
   "structure": "I believe [nội dung] makes crime prevention and investigation more effective through surveillance, forensic [nội dung] and rapid information sharing."}),
 ([P("de46","view_b_stronger","body1",r,"b1s1") for r in ("primary","g7_12_main","g7_12_alt")],
  "Those who stress technology in crime prevention argue that technology can strengthen prevention and investigation through forensic analysis and rapid information sharing, when safeguards are in place.",
  {"en": "Those who stress technology in crime prevention argue that technology strengthens prevention and investigation through forensic analysis and rapid information sharing.",
   "vi": "Người nhấn mạnh vai trò của công nghệ trong phòng chống tội phạm cho rằng công nghệ tăng cường phòng ngừa và điều tra nhờ phân tích giám định và chia sẻ thông tin nhanh.",
   "idea": "Luận điểm chính: phía đối lập nói công nghệ tăng cường phòng ngừa, điều tra nhờ giám định và chia sẻ thông tin",
   "words": ["strengthens prevention and investigation", "rapid information sharing"],
   "structure": "Those who stress [nội dung] in crime prevention argue that technology strengthens prevention and investigation through forensic [nội dung] and rapid information sharing."}),
 # ---- corpus: de54 view_b unconditional ----
 ([P("de54","view_b_stronger","intro","intro2")],
  "Although international contact creates economic and cultural opportunities, I believe its expansion can weaken national identity when local languages, skills and traditions receive too little support.",
  {"en": "Although international contact creates economic and cultural opportunities, I believe its expansion weakens national identity by pushing local languages, skills and traditions to the margins.",
   "vi": "Dù giao lưu quốc tế tạo ra cơ hội kinh tế và văn hóa, tôi cho rằng sự mở rộng ấy làm suy yếu bản sắc dân tộc bằng cách đẩy ngôn ngữ, kỹ năng và truyền thống địa phương ra bên lề.",
   "idea": "Lập trường của bài: mở rộng giao lưu quốc tế làm suy yếu bản sắc dân tộc, đẩy ngôn ngữ, kỹ năng, truyền thống địa phương ra bên lề",
   "words": ["weakens national identity", "pushing local languages, skills and traditions to the margins"],
   "structure": "Although international [nội dung] creates economic and cultural opportunities, I believe its [nội dung] weakens national [nội dung] by pushing local languages, skills and traditions to the margins."}),
 ([P("de54","view_b_stronger","conclusion","conclusion")],
  "For these reasons, I give greater weight to the risk to national identity: expanding international contact can weaken local languages, skills and traditions when they receive too little support, so protecting those practices matters more than simply expanding contact further.",
  {"en": "For these reasons, I give greater weight to the loss of national identity: expanding international contact weakens local languages, skills and traditions, so protecting those practices matters more than expanding contact further.",
   "vi": "Vì những lý do ấy, tôi coi trọng hơn sự mai một bản sắc dân tộc: mở rộng giao lưu quốc tế làm suy yếu ngôn ngữ, kỹ năng và truyền thống địa phương, vì vậy bảo vệ những thực hành ấy quan trọng hơn việc mở rộng giao lưu thêm.",
   "idea": "Khép lập luận: mai một bản sắc dân tộc nặng hơn; bảo vệ ngôn ngữ, kỹ năng, truyền thống địa phương quan trọng hơn mở rộng giao lưu",
   "words": ["loss of national identity", "weakens local languages, skills and traditions"],
   "structure": "For these reasons, I give greater [nội dung] to the loss of national [nội dung]: expanding international [nội dung] weakens local languages, skills and traditions, so protecting those practices matters more than expanding [nội dung] further."}),
 # ---- corpus: de48 view_b conclusion not shared stance ----
 ([P("de48","view_b_stronger","conclusion","conclusion")],
  "On balance, governments should ensure that citizens have access to healthy food and lifestyles, because individuals cannot take responsibility for daily choices when healthy food is unaffordable or their environment is unsafe; once that access is secured, everyday diet and activity remain each person's own responsibility.",
  {"en": "On balance, governments should ensure that citizens have access to healthy food and lifestyles, because individuals cannot take responsibility for daily choices when healthy food is unaffordable or their environment is unsafe.",
   "vi": "Xét tổng thể, chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, vì cá nhân không thể chịu trách nhiệm về lựa chọn hằng ngày khi thực phẩm lành mạnh quá đắt hoặc môi trường của họ không an toàn.",
   "idea": "Khép lập luận: chính phủ bảo đảm tiếp cận thực phẩm và lối sống lành mạnh vì cá nhân không tự gỡ được rào cản giá cả, môi trường",
   "words": ["ensure that citizens have access to healthy food and lifestyles"],
   "structure": "On balance, governments should ensure that citizens have access to healthy [nội dung] and lifestyles, because individuals cannot take responsibility for daily choices when healthy food is unaffordable or their environment is unsafe."}),
 # ---- corpus: de45 funded -> organised (responsibility wording) ----
 ([P("de45","view_b_stronger","intro","intro2")],
  "Although government-funded school transport can improve equal access to education, I believe parents should transport their children to school because they can respond to individual needs and strengthen family bonds.",
  {"en": "Although government-organised school transport can improve equal access to education, I believe parents should transport their children to school because they can respond to individual needs and strengthen family bonds.",
   "vi": "Dù đưa đón học sinh do chính phủ tổ chức có thể cải thiện tiếp cận giáo dục bình đẳng, tôi tin cha mẹ nên đưa con đến trường vì họ có thể đáp ứng nhu cầu cá nhân và tăng gắn kết gia đình.",
   "idea": "Lập trường của bài: cha mẹ nên đưa con đến trường vì đáp ứng nhu cầu cá nhân và tăng gắn kết gia đình",
   "words": ["government-organised school transport", "individual needs", "family bonds"],
   "structure": "Although government-organised [nội dung] transport can improve equal [nội dung] to education, I believe parents should transport their [nội dung] to school because they can respond to individual needs and strengthen family bonds."}),
 ([P("de45","view_b_stronger","body1","primary","b1s1"),
   P("de45","view_b_stronger","body1","g7_11_alt","b1s1")],
  "Supporters of government-funded school transport argue that it can improve access to education for children whose families cannot arrange a safe journey.",
  {"en": "Supporters of government-organised school transport argue that it can improve access to education for children whose families cannot arrange a safe journey.",
   "vi": "Người ủng hộ đưa đón học sinh do chính phủ tổ chức cho rằng dịch vụ này có thể giúp trẻ tiếp cận giáo dục khi gia đình không thu xếp được hành trình an toàn.",
   "idea": "Luận điểm chính: đưa đón do chính phủ tổ chức giúp trẻ tiếp cận giáo dục khi gia đình không thu xếp được hành trình an toàn",
   "words": ["government-organised school transport", "safe journey"],
   "structure": "Supporters of government-organised [nội dung] transport argue that it can improve [nội dung] to education for [nội dung] whose families cannot arrange a [nội dung]."}),
]

# (prompt, stance, body, route, exact old label, hand-written new label)
LABEL_EDITS = [
 ("de24","default","body1","g7_n22_de24_body1_distinct_development",
  "Thay thế — áp lực ngoại hình thúc đẩy phẫu thuật thẩm mỹ",
  "Thay thế — áp lực ngoại hình nơi làm việc: ngành chú trọng ngoại hình gắn phần thưởng nghề nghiệp với việc tuân theo sở thích thị giác hẹp"),
 ("de47","view_a_stronger","body2","primary",
  "Chính — việc làm/du lịch/đầu tư chỉ thành lợi ích ròng khi chi phí được kiểm soát",
  "Chính — việc làm, du lịch, đầu tư và hạ tầng dùng lâu dài vượt chi phí đăng cai"),
 ("de49","view_a_stronger","body1","primary",
  "Chính — học sinh được chuẩn bị tốt hơn cho môi trường làm việc và cộng đồng bao trùm",
  "Chính — trường không tuyển chọn theo năng lực: học sinh khác trình độ học cùng nhau, chuẩn bị cho môi trường bao trùm"),
 ("de49","view_b_stronger","body2","primary",
  "Chính — học sinh được chuẩn bị tốt hơn cho môi trường làm việc và cộng đồng bao trùm",
  "Chính — trường không tuyển chọn theo năng lực: học sinh khác trình độ học cùng nhau, chuẩn bị cho môi trường bao trùm"),
 ("de49","integrated","body2","primary",
  "Chính — học sinh được chuẩn bị tốt hơn cho môi trường làm việc và cộng đồng bao trùm",
  "Chính — trường không tuyển chọn theo năng lực: học sinh khác trình độ học cùng nhau, chuẩn bị cho môi trường bao trùm"),
 ("de66","view_a_stronger","body1","g7_n27_de66_view_a_stronger_body1_alternative",
  "Thay thế — lựa chọn ngoài đại học nhanh và đáng giá",
  "Thay thế — khóa nghề ngắn dạy kỹ năng chuyên biệt; thợ điện học việc có lương, lợi thế trực tiếp cho nghề xác định hẹp"),
 ("de66","view_b_stronger","body2","g7_n27_de66_view_b_stronger_body2_alternative",
  "Thay thế — lựa chọn ngoài đại học nhanh và đáng giá",
  "Thay thế — đào tạo tại nơi làm việc dạy đúng việc được trả lương; thợ điện học việc được đánh giá bằng năng lực thực tế"),
 ("de66","integrated","body2","g7_n30_de66_integrated_body2_alternative",
  "Thay thế — lựa chọn ngoài đại học nhanh và đáng giá",
  "Thay thế — năng lực nghề qua việc có hướng dẫn; thợ điện học việc vừa kiếm tiền vừa đạt năng lực được công nhận"),
 ("de82","view_a_stronger","body2","primary",
  "Chính — đưa tái chế vào chương trình giúp nhiều học sinh nhận được hướng dẫn nhất quán có cơ sở, dù hiệu quả còn phụ thuộc việc thực hiện và tiếp cận trường học",
  "Chính — đưa tái chế vào chương trình giúp mọi học sinh nhận hướng dẫn nhất quán, có cơ sở tại trường"),
 ("de82","view_b_stronger","body1","primary",
  "Chính — đưa tái chế vào chương trình giúp nhiều học sinh nhận được hướng dẫn nhất quán có cơ sở, dù hiệu quả còn phụ thuộc việc thực hiện và tiếp cận trường học",
  "Chính — đưa tái chế vào chương trình giúp mọi học sinh nhận hướng dẫn nhất quán, có cơ sở tại trường"),
 ("de82","integrated","body1","primary",
  "Chính — đưa tái chế vào chương trình giúp nhiều học sinh nhận được hướng dẫn nhất quán có cơ sở, dù hiệu quả còn phụ thuộc việc thực hiện và tiếp cận trường học",
  "Chính — đưa tái chế vào chương trình giúp mọi học sinh nhận hướng dẫn nhất quán, có cơ sở tại trường"),
 ("de100","default","body2","primary",
  "Chính — phát triển việc làm và dịch vụ ở các thành phố nhỏ hơn cùng khu vực nông thôn có thể phân tán nhu cầu khỏi các thành phố lớn nhất, nơi nhà ở và giao thông quá tải",
  "Chính — cải cách quy hoạch, đầu tư dịch vụ công, giao thông, nhà ở và không gian xanh trong thành phố lớn"),
 ("de103","default","body1","primary",
  "Chính — làm việc hoặc du lịch ở nơi xa lạ cho người trẻ tiếp xúc với văn hóa, ngôn ngữ và quan điểm mới mở rộng thế giới quan của họ",
  "Chính — năm nghỉ mở rộng thế giới quan, đồng thời rèn trưởng thành và tự lập trước đại học"),
 ("de103","default","body1","g7_n29_de103_default_body1_alternative",
  "Thay thế — du lịch và làm việc ở nước ngoài cho người trẻ tiếp xúc với văn hóa, ngôn ngữ và quan điểm mới mở rộng thế giới quan của họ",
  "Thay thế — làm việc thực tế hoặc tình nguyện có cấu trúc ở nước ngoài rèn tự lập qua trách nhiệm thật"),
 ("de107","default","body2","g7_n21_de107_body2_distinct_development",
  "Thay thế — chính phủ nên thực hiện chính sách nhà ở giá phải chăng và chương trình việc làm cho thanh niên",
  "Thay thế — kiểm soát tiền thuê, nhà ở trợ giá và đất gần giao thông giảm chi phí sống cho người trẻ"),
 ("de110","default","body2","primary",
  "Chính — hại sức khoẻ/gia đình nặng hơn",
  "Chính — mất không gian ngoài trời gây hại sức khỏe thể chất, tinh thần và đời sống gia đình nặng hơn lợi ích thực tế"),
 ("de111","default","body1","primary",
  "Chính — vấn đề từ hai phía",
  "Chính — khối lượng công việc, kỳ vọng luôn sẵn sàng cùng áp lực tài chính, chăm sóc và đi lại phá vỡ cân bằng"),
 ("de112","largely_agree","body2","primary",
  "Chính — giữ nhân văn, nghệ thuật",
  "Chính — đầu tư thêm cho khoa học nhưng vẫn giữ tài trợ cho nhân văn, nghệ thuật và các môn khác"),
 ("de113","largely_agree","body1","primary",
  "Chính — ngăn bệnh trước khi gây hại",
  "Chính — lối sống lành mạnh ngăn bệnh trước khi bệnh gây đau đớn, tàn tật và chi phí điều trị"),
 ("de113","largely_disagree","body2","primary",
  "Chính — dự phòng vẫn quan trọng",
  "Chính — dự phòng có giá trị nhưng không nên nhận phần chi lớn hơn điều trị người đang bệnh"),
]

# (prompt, exact EN, exact old cue, hand-written completed cue)
CUE_EDITS = [
 ('de70', 'Building homes requires land, materials and skilled labour, all of which are expensive, while repairs, utilities and management add further costs year after year.', 'add further costs year', 'add further costs year after year'),
 ('de22', 'A clear custodial sentence also deters repeated non-violent offending by showing that each new offence brings a real loss of liberty, not another warning.', 'repeated non-violent', 'repeated non-violent offending'),
 ('de26', 'The decline is driven mainly by habitat destruction and climate pressures; to address it, governments should protect and restore habitats, safeguard plant as well as animal species, and reduce the emissions intensifying climate change.', 'safeguard plant', 'safeguard plant as well as animal species'),
 ('de37', 'Victims and their families deserve justice regardless of the age of the perpetrator, and lenient treatment may feel like a denial of that justice.', 'feel like', 'feel like a denial of that justice'),
 ('de15', "In a home setting, parents can tailor lessons to match their child's unique learning pace, interests, and strengths.", "tailor lessons to match their child's", "tailor lessons to match their child's unique learning pace"),
 ('de35', "Businesses competing for visitors adapt menus, performances and opening hours to outsiders rather than to the community's own rhythms.", "to the community's", "to the community's own rhythms"),
 ('de35', "What survives is therefore selected for sale to visitors, which is the opposite of preserving the culture on the community's own terms.", "culture on the community's", "culture on the community's own terms"),
 ('de72', "Critics argue that blind admiration of celebrities with poor behaviour can negatively influence young people's values and lifestyle choices.", "young people's", "young people's values"),
 ('de65', 'Investing time in these non-work roles gives people belonging, contribution, and identity that do not depend on career status.', 'Investing time', 'Investing time in these non-work roles'),
 # verbatim case fixes
 ('de47', 'Hosting an international sporting event can be beneficial when existing infrastructure, realistic budgets and long-term use plans limit the financial risk; without those conditions, prestige alone does not justify the cost.', 'hosting an international sporting event', 'Hosting an international sporting event'),
 ('de103', 'A gap year therefore offers gains in maturity and practical experience, while also bringing financial cost and the risk of losing academic momentum.', 'a gap year', 'A gap year'),
 ('de104', 'Many large firms rely on interviews as a basic way of selecting staff, yet some doubt that interviews can reliably identify whom to hire.', 'many large firms', 'Many large firms'),
 ('de113', 'Treatment is therefore the more important use of public money when current needs are at stake.', 'Public money', 'public money'),
]

def records(data, pid):
    out = []
    def w(o, p):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, o))
            else:
                for k, v in o.items():
                    w(v, p + "/" + k)
    w(data[pid], pid)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ROOT / "2025.json"))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    data = json.loads(Path(args.src).read_text(encoding="utf-8"))
    assert len(data) == 115, len(data)
    changes, unmatched, subset_dropped = [], [], 0

    for paths, old_en, new in FIELD_EDITS:
        for cue in new.get("words", []):
            assert cue in new["en"], (paths, cue)
        for path in paths:
            rec = data
            for k in path:
                rec = rec[k]
            if rec["en"] == old_en:
                for f, v in new.items():
                    if rec.get(f) != v:
                        rec[f] = v
                        changes.append(("/".join(path), f))
            elif rec["en"] != new["en"]:
                unmatched.append(f"{'/'.join(path)}: {rec['en']!r}")

    for pid, stance, body, route, old, new in LABEL_EDITS:
        labs = data[pid]["stances"][stance]["route_labels"][body]
        if labs.get(route) == old:
            labs[route] = new
            changes.append((f"{pid}/{stance}/{body}/{route}", "label"))
        elif labs.get(route) != new:
            unmatched.append(f"{pid} label {stance}/{body}/{route}: {labs.get(route)!r}")

    for pid, en, old_cue, new_cue in CUE_EDITS:
        assert new_cue in en, (pid, new_cue)
        matched = already = 0
        for path, r in records(data, pid):
            if r["en"] != en:
                continue
            if old_cue in r["words"]:
                matched += 1
                words = []
                for w in r["words"]:
                    if w == old_cue:
                        if new_cue not in words:
                            words.append(new_cue)
                    elif w == new_cue or w in new_cue:
                        subset_dropped += 1
                    else:
                        words.append(w)
                r["words"] = words
                changes.append((path, "words"))
            elif new_cue in r["words"]:
                already += 1
        if not matched and not already:
            unmatched.append(f"{pid} cue: {old_cue!r} in {en!r}")

    # verify touched records: every cue verbatim in its EN
    touched = {c[0] for c in changes}
    for pid in data:
        for path, r in records(data, pid):
            if path in touched:
                for cue in r["words"]:
                    assert cue in r["en"], (path, cue, r["en"])
    if unmatched:
        print("UNMATCHED:", *unmatched, sep="\n", file=sys.stderr)
        return 1
    out = args.out or args.src
    Path(out).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"changes={len(changes)} touched_paths={len(touched)} subset_dropped={subset_dropped}")
    from collections import Counter
    print(Counter(f for _, f in changes))
    return 0

if __name__ == "__main__":
    sys.exit(main())
