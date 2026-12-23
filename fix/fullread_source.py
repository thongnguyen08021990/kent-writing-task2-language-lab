#!/usr/bin/env python3
"""HT-06 Language Lab fullread slice A (source/handwriting) hand-fix script.

Owner authorisations (verbatim, relayed by parent):
 21/12 "Xác nhận, cứ xử lý repo Language Lab tiếp đi"
 08:49 23/12 "Chốt điểm dừng: confirm8 không sạch thì đọc sửa tay 100%
   Tab 3 assembly và route phụ, không vá theo mẫu nữa"
 10:35 23/12 "Tao xác nhận" (apply fullread fixes despite execution-risk
   warning; no merge/deploy)
Base: repo HEAD 1f6921c. This script NEVER writes the repo directly by
default: pass --target <copy-dir>. Integrator applies it on the repo copy
after slices B/C freeze order is respected (source first, then sync).
Severity gate: report.md §4 upgrades #1-3,7 applied (capital-Render
blocking already B6; linker-trapped none in slice A; cloze hint POS
2025-12-M06 upgraded; cue fragment 2025-04-M08 + 2026-08-F31 upgraded).
Content below is hand-written per record; rules only scan candidates
(--check cue-fragment generator incl. confirm8-F C28-3/4/6/7 fixtures).
Idempotent, exact-keyed (old value + EN anchor). No commit/push/merge/deploy.

Usage:
  python3 fullfix_source.py --target <dir>           # apply
  python3 fullfix_source.py --target <dir> --check   # verify only
Target dir must contain 2025.json 2026.json handwriting.json
academic-v2.json and optionally fragments/batch-*.json (mirrors synced).
"""
import argparse, glob, json, re, sys
from pathlib import Path

# ---------------------------------------------------------------- edits
# CUE_EDITS: (finding, year, old_cue, new_cues[list], en_anchor_substr)
CUE_EDITS = [
 # --- blocking C28 ---
 ("2025-03:B8",2025,"does not by itself guarantee long-term",["does not by itself guarantee long-term success"],"guarantee long-term success"),
 ("2025-03:B8",2025,"reduced day-to-day",["reduced day-to-day parental guidance"],"day-to-day parental guidance"),
 ("2025-10:B11",2025,"drive to a night",["drive to a night shift"],"night shift"),
 ("2025-10:B11",2025,"a makeup",["a makeup look"],"makeup look"),
 ("2025-10:B11",2025,"face-to-face conversations pick",["face-to-face conversations pick up where they left off"],"pick up where they left off"),
 ("2025-10:B11",2025,"touch with distant friends or colleagues",["stay in touch with distant friends or colleagues"],"stay in touch"),
 ("2025-10:B11",2025,"losing the habit of meeting",["without losing the habit of meeting in person"],"without losing the habit"),
 ("2026-10:B05",2026,"major reason trends",["a major reason trends become popular"],"major reason trends become popular"),
 ("2026-11:B5",2026,"resist that pressure may avoid a danger that vehicle-handling skills alone",["resist that pressure","vehicle-handling skills alone would not prevent"],"vehicle-handling skills alone would not prevent"),
 # --- upgraded §4#7 ---
 ("2025-04:M08*",2025,"illegal wildlife",["illegal wildlife trade"],"illegal wildlife trade"),
 ("2025-04:M08",2025,"safety staff despite modest ticket receipts",["safety staff","modest ticket receipts"],"safety staff despite modest ticket receipts"),
 ("2026-08:F31*",2026,"fit the lesson",["fit the lesson into an ordinary evening"],"fit the lesson into"),
 ("2026-08:F31*",2026,"often cannot diagnose their own errors",["cannot diagnose their own errors"],"cannot diagnose their own errors"),
 ("2026-08:F31*",2026,"communication",["communication costs"],"reduces communication costs"),
 ("2026-08:F31*",2026,"pass the language",["pass the language on to another generation"],"pass the language on"),
 ("2026-08:F31*",2026,"technical manual published",["technical manual published in English"],"published in English"),
 ("2026-08:F31*",2026,"workers rely on overtime",["cover rent and family costs"],"rely on overtime pay to cover rent"),
 ("2026-08:F31*",2026,"extra work fills",["extra work fills a gap"],"extra work fills a gap"),
 ("2026-08:F31*",2026,"harder to meet",["those bills harder to meet"],"bills harder to meet"),
 ("2026-08:F31*",2026,"lose interest",["lose interest in continuing"],"lose interest in continuing"),
 ("2026-08:F31*",2026,"often matter",["matter more than effort alone"],"often matter more than effort"),
 ("2026-08:F31*",2026,"get a chance",["get a chance to show how well they would do the work"],"get a chance to show"),
 # --- minor concrete C28 ---
 ("2025-03:M5",2025,"to learn",["enables leaders to learn rapidly"],"enables leaders to learn rapidly"),
 ("2025-03:M5",2025,"possible turnover",["possible turnover gains"],"possible turnover gains"),
 ("2025-03:M5",2025,"custody alone",["custody alone may not resolve"],"custody alone may not resolve"),
 ("2025-03:M5",2025,"first child",["postpone having their first child"],"postpone having their first child"),
 ("2025-03:M5",2025,"first child",["delay their first child"],"delay their first child"),
 ("2025-03:M5",2025,"first child",["arrival of their first child"],"arrival of their first child"),
 ("2025-05:M05",2025,"safe road",["safe road positioning"],"safe road positioning"),
 ("2025-05:M05",2025,"teenager concrete ways",["concrete ways to avoid repeating the offence"],"concrete ways to avoid repeating"),
 ("2025-11:M7",2025,"a consumer",["which brands a consumer considers"],"which brands a consumer considers"),
 ("2025-11:M7",2025,"compulsory risks",["risks displacing other essential lessons"],"risks displacing other essential"),
 ("2025-11:M7",2025,"new message",["less persuasive in that particular context"],"less persuasive in that particular"),
 ("2025-11:M7",2025,"every advertisement",["every advertisement works"],"every advertisement works"),
 ("2025-11:M7",2025,"Financial choices",["become less daunting"],"Financial choices become less daunting"),
 ("2025-11:M7",2025,"University costs",["extend beyond tuition"],"University costs extend beyond tuition"),
 ("2026-05:M6",2026,"to stop",["hard to stop"],"hard to stop"),
 ("2026-05:M6",2026,"office life in ways",["suitable for school or office life"],"suitable for school or office life"),
 ("2026-05:M6",2026,"requiring a trip",["without requiring a trip to every archive"],"without requiring a trip"),
 ("2026-05:M6",2026,"opportunities to move",["opportunities to move on"],"opportunities to move on"),
 ("2026-06:M06",2026,"substantial research waste concerns",["concerns funding mistakes repeated across many projects"],"concerns funding mistakes"),
 ("2026-06:M06",2026,"is genuinely useful",["research is genuinely useful"],"research is genuinely useful"),
 ("2026-06:M06",2026,"researchers from investing in an assumption",["save later researchers from investing in an assumption"],"save later researchers from investing"),
 ("2026-06:M06",2026,"difficulties often need tailored professional support",["families with serious difficulties often need tailored professional support"],"families with serious difficulties"),
 ("2026-06:M06",2026,"changes rapidly and a regular opportunity",["child development changes rapidly"],"child development changes rapidly"),
 ("2026-09:M02",2026,"is reported",["how much detail is reported"],"how much detail is reported"),
 ("2026-09:M02",2026,"legal processes",["before legal processes are complete"],"before legal processes are complete"),
 ("2026-09:M02",2026,"A television report",["giving the uncertainty much less attention"],"giving the uncertainty much less"),
 ("2026-09:M02",2026,"bulletin on such stories",["crowd out reporting"],"crowd out reporting"),
 ("2026-09:M02",2026,"more informed",["know what is being decided"],"know what is being decided"),
 ("2026-09:M02",2026,"much text",["how much text people encounter and produce"],"how much text people encounter"),
 ("2026-09:M02",2026,"transaction history with the time",["transaction history"],"compare the transaction history"),
 ("2026-09:M02",2026,"begin in a building",["unsure where to begin"],"unsure where to begin"),
 ("2026-09:M02",2026,"Future visitors",["understand a craft and the community that relied on it"],"understand a craft"),
 ("2026-09:M02",2026,"grow for renewable energy",["Demand can grow for renewable energy"],"Demand can grow for renewable"),
 ("2026-12:F12-M08",2026,"investment at scales",["investment at scales individuals cannot match"],"scales individuals cannot match"),
 ("2026-12:F12-M08",2026,"cut emissions across millions",["cut emissions across millions of transactions"],"millions of transactions"),
 ("2026-12:F12-M08",2026,"the income",["the income available after graduation"],"income available after graduation"),
 # candidate-scan hand-read (same C28 fragment shape, found by --check generator)
 ("guard-candidate",2026,"better suited to",["a subject the pupil is better suited to"],"subject the pupil is better suited to"),
]
# drop nested duplicate cue when its replacement already contains it
CUE_DROPS = [("2026-08:F31*",2026,"fills a gap","extra work fills a gap")]

# FIELD_EDITS: (finding, (year,de,stance,section,route,slot), field, old, new)
FIELD_EDITS = [
 # idea blocking/minor
 ("2025-09:B18",(2025,"de69","largely_disagree","body2","g7_n17_parent_teen_1","b2s1"),"idea",
  "Tôi phần lớn phản đối phạt cha mẹ chỉ vì con phạm tội, người trẻ cần trách",
  "Luận điểm chính: Tôi phần lớn phản đối phạt cha mẹ chỉ vì con phạm tội; người trẻ cần trách nhiệm phù hợp độ tuổi, còn cha mẹ chỉ chịu trách nhiệm về sai phạm của chính họ"),
 ("2025-09:B18",(2025,"de69","largely_disagree","body2","g7_n17_parent_teen_2","b2s1"),"idea",
  "Tôi phần lớn phản đối phạt cha mẹ chỉ vì con phạm tội, người trẻ cần trách",
  "Luận điểm chính: Tôi phần lớn phản đối phạt cha mẹ chỉ vì con phạm tội; người trẻ cần trách nhiệm phù hợp độ tuổi, còn cha mẹ chỉ chịu trách nhiệm về sai phạm của chính họ"),
 ("2025-13:F13-B09",(2025,"de95","largely_disagree","body2","g7_n28_de95_largely_disagree_body2_alternative","b2s1"),"idea",
  "Luận điểm chính: Tôi hoàn toàn không đồng ý với quan điểm này",
  "Luận điểm chính: Tôi phần lớn không đồng ý với quan điểm này, vì bằng chứng khoa học liên kết ăn uống và vận động với sức khỏe tốt hơn và tuổi thọ dài hơn"),
 ("2025-03:M8",(2025,"de23","default","body1","primary","b1s3"),"idea",
  "Lý do bổ sung: Chăm sóc trẻ và giáo dục ngày càng tăng khiến việc nuôi con đắt đỏ hơn đáng kể so với các thế hệ trước",
  "Lý do bổ sung: Chi phí nhà ở, chăm sóc trẻ và giáo dục ngày càng tăng khiến việc nuôi con đắt đỏ hơn đáng kể so với các thế hệ trước"),
 ("2025-04:M07",(2025,"de29","default","body2","primary","b2s3"),"idea",
  "Cơ chế: Tư vấn và đào tạo nghề có thể giúp người phạm tội trẻ hòa nhập lại xã hội và tránh tái phạm",
  "Cơ chế: Chương trình phục hồi, tư vấn và đào tạo nghề có thể giúp người phạm tội trẻ hòa nhập lại xã hội và tránh tái phạm"),
 ("2025-04:M07",(2025,"de31","default","body1","primary","b1s3"),"idea",
  "Lý do bổ sung: Săn trộm và buôn bán động vật hoang dã bất hợp pháp trực tiếp làm giảm quần thể động vật vượt quá khả năng phục hồi của chúng",
  "Lý do bổ sung: Đánh bắt quá mức, săn trộm và buôn bán động vật hoang dã bất hợp pháp trực tiếp làm giảm quần thể động vật vượt quá khả năng phục hồi của chúng"),
 ("2025-09:M07",(2025,"de64","view_a_stronger","body1","primary","b1s3"),"idea",
  "Cơ chế: Thực phẩm và chỗ trú cho người ở vùng khủng hoảng có thể đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được",
  "Cơ chế: Cung cấp chăm sóc y tế, thực phẩm và chỗ trú ở vùng khủng hoảng có thể đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được"),
 ("2025-09:M07",(2025,"de64","view_b_stronger","body2","primary","b2s3"),"idea",
  "Cơ chế: Thực phẩm và chỗ trú cho người ở vùng khủng hoảng có thể đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được",
  "Cơ chế: Cung cấp chăm sóc y tế, thực phẩm và chỗ trú ở vùng khủng hoảng có thể đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được"),
 ("2025-09:M07",(2025,"de64","integrated","body2","primary","b2s3"),"idea",
  "Cơ chế: Thực phẩm và chỗ trú cho người ở vùng khủng hoảng có thể đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được",
  "Cơ chế: Cung cấp chăm sóc y tế, thực phẩm và chỗ trú ở vùng khủng hoảng có thể đáp ứng nhu cầu cứu sống mà nguồn lực địa phương không đáp ứng được"),
 ("2025-09:M07",(2025,"de65","completely_disagree","body1","primary","b1s1"),"idea",
  "Luận điểm chính: Các mối quan hệ và giá trị cá nhân thiết yếu ngang bằng hoặc hơn",
  "Luận điểm chính: Sức khỏe, các mối quan hệ và giá trị cá nhân thiết yếu ngang bằng hoặc hơn"),
 # title C09 source part (overlay function mirrored below)
 ("2025-12:B06",(2025,"de89","view_a_stronger","body2","primary","b2s3"),"title","Giới hạn/điều kiện","Cơ chế"),
]
# LABEL_EDITS: (finding,(year,de,stance,body,route),old,new)
LABEL_EDITS = [
 ("2025-10:B12",(2025,"de77","largely_agree","body1","g7_n19_77_conversion"),
  "Thay thế 2 — chủ sở hữu tư nhân có thể chuyển công trình ít sử dụng thành nhà ở khi cải tạo khả thi về tài chính và được pháp luật cho phép",
  "Thay thế 2 — chủ sở hữu tư nhân chỉ chuyển công trình ít sử dụng thành nhà ở phục vụ giảm thiếu nhà trong chương trình chuyển đổi của chính phủ ấn định tiền thuê và điều kiện được ở"),
]

# RECORD_REWRITES: (finding, loc, old_en, {field:new}) hand-written route
# framing so single-alt assembly keeps the stance's body role (C31).
RECORD_REWRITES = [
 ("2025-14:F29",(2025,"de112","largely_agree","body1","g7_n15_balance_1","b1s1"),
  "Admittedly, a balanced curriculum helps pupils develop a range of capabilities.",
  {"en":"Science education should receive the larger share of funding, although a protected basic level for other subjects remains essential.",
   "vi":"Giáo dục khoa học nên nhận phần tài trợ lớn hơn, mặc dù mức cơ bản được bảo vệ cho các môn khác vẫn thiết yếu.",
   "idea":"Luận điểm chính: Giáo dục khoa học nên nhận phần tài trợ lớn hơn, nhưng các môn khác vẫn cần mức cơ bản được bảo vệ",
   "words":["larger share of funding","protected basic level"],"title":"Luận điểm chính",
   "structure":"Science education should receive the larger share of [nội dung], although a protected basic level for other subjects remains essential."}),
 ("2025-14:F29",(2025,"de112","largely_agree","body1","g7_n15_balance_1","b1g7_n15_de112_largely_agree_body1_balance_1_s5"),
  "Training beyond science can therefore make scientific expertise more useful rather than compete with it for its own sake.",
  {"en":"That safeguard strengthens rather than weakens the case for prioritising science, because scientific expertise is more useful when graduates can apply and explain it responsibly.",
   "vi":"Lớp bảo vệ ấy củng cố chứ không làm yếu lập luận ưu tiên khoa học, vì chuyên môn khoa học hữu ích hơn khi người tốt nghiệp biết ứng dụng và giải thích nó có trách nhiệm.",
   "idea":"Hệ quả: Bảo vệ các môn khác củng cố lập luận ưu tiên khoa học, vì chuyên môn khoa học hữu ích hơn khi được ứng dụng và giải thích có trách nhiệm",
   "words":["strengthens rather than weakens","prioritising science"],
   "structure":"That safeguard strengthens rather than weakens the case for prioritising [nội dung], because scientific expertise is more useful when graduates can apply and explain it responsibly."}),
 ("2025-14:F30",(2025,"de112","largely_agree","body1","g7_n15_balance_2","b1s1"),
  "Admittedly, a balanced curriculum helps pupils develop a range of capabilities.",
  {"en":"Prioritising science in the budget is justified, provided other subjects keep enough funding to develop judgement beyond technical skill.",
   "vi":"Ưu tiên khoa học trong ngân sách là hợp lý, miễn là các môn khác giữ đủ tài trợ để phát triển năng lực phán đoán vượt ngoài kỹ năng kỹ thuật.",
   "idea":"Luận điểm chính: Ưu tiên khoa học trong ngân sách là hợp lý nếu các môn khác vẫn đủ tài trợ để phát triển năng lực phán đoán",
   "words":["Prioritising science in the budget","judgement beyond technical skill"],"title":"Luận điểm chính",
   "structure":"Prioritising [nội dung] in the budget is justified, provided other subjects keep enough funding to develop judgement beyond technical skill."}),
 ("2025-14:F30",(2025,"de112","largely_agree","body1","g7_n15_balance_2","b1g7_n15_de112_largely_agree_body1_balance_2_s5"),
  "Such reasoning prepares future workers and citizens to question how inventions are used, not just whether they function.",
  {"en":"Protecting that wider judgement therefore supports, rather than cancels, the case for giving science the larger share.",
   "vi":"Vì vậy bảo vệ năng lực phán đoán rộng hơn ấy hỗ trợ, chứ không hủy bỏ, lập luận dành phần lớn hơn cho khoa học.",
   "idea":"Hệ quả: Bảo vệ năng lực phán đoán rộng hơn hỗ trợ lập luận dành phần tài trợ lớn hơn cho khoa học",
   "words":["giving science the larger share"],
   "structure":"Protecting that wider [nội dung] therefore supports, rather than cancels, the case for giving science the larger share."}),
 ("2025-14:F31",(2025,"de112","largely_disagree","body1","g7_n15_science_1","b1s1"),
  "Supporters of prioritising science education argue that investing in science education drives technological innovation and economic development.",
  {"en":"Science education clearly deserves proper funding, but that does not justify a permanently larger share than other subjects.",
   "vi":"Giáo dục khoa học rõ ràng xứng đáng được tài trợ tử tế, nhưng điều đó không biện minh cho một phần lớn hơn vĩnh viễn so với các môn khác.",
   "idea":"Luận điểm chính: Khoa học xứng đáng được tài trợ tử tế, nhưng không vì thế mà nhận phần lớn hơn vĩnh viễn so với các môn khác",
   "words":["deserves proper funding","permanently larger share"],"title":"Luận điểm chính",
   "structure":"Science education clearly deserves proper [nội dung], but that does not justify a permanently larger share than other subjects."}),
 ("2025-14:F31",(2025,"de112","largely_disagree","body1","g7_n15_science_1","b1g7_n15_de112_largely_disagree_body1_science_1_s5"),
  "Those habits of measurement and verification support innovation because promising ideas must survive evidence-based testing.",
  {"en":"Those habits justify funding laboratories and specialist teachers properly, not giving science a permanently larger share at the expense of a balanced curriculum.",
   "vi":"Những thói quen ấy biện minh cho việc tài trợ tử tế phòng thí nghiệm và giáo viên chuyên môn, chứ không phải dành cho khoa học phần lớn hơn vĩnh viễn gây thiệt cho chương trình cân bằng.",
   "idea":"Hệ quả: Thói quen đo lường và kiểm chứng biện minh tài trợ tử tế cho khoa học, không biện minh phần lớn hơn vĩnh viễn gây thiệt cho chương trình cân bằng",
   "words":["funding laboratories and specialist teachers properly","balanced curriculum"],
   "structure":"Those habits justify funding [nội dung] and specialist teachers properly, not giving science a permanently larger share at the expense of a balanced curriculum."}),
 ("2025-14:F32",(2025,"de112","largely_disagree","body1","g7_n15_science_2","b1s1"),
  "Supporters of prioritising science education argue that investing in science education drives technological innovation and economic development.",
  {"en":"Proper funding for science is necessary, yet a permanently larger share is not the right general rule.",
   "vi":"Tài trợ tử tế cho khoa học là cần thiết, nhưng một phần lớn hơn vĩnh viễn không phải quy tắc chung đúng đắn.",
   "idea":"Luận điểm chính: Tài trợ tử tế cho khoa học là cần thiết, nhưng phần lớn hơn vĩnh viễn không phải quy tắc chung đúng",
   "words":["Proper funding for science","permanently larger share"],"title":"Luận điểm chính",
   "structure":"Proper funding for [nội dung] is necessary, yet a permanently larger share is not the right general rule."}),
 ("2025-14:F32",(2025,"de112","largely_disagree","body1","g7_n15_science_2","b1g7_n15_de112_largely_disagree_body1_science_2_s5"),
  "Such work encourages evidence-based problem-solving and may inspire some students to enter research or environmental engineering.",
  {"en":"Such work shows why science needs dependable support, while funding should still follow actual costs rather than a permanently larger share.",
   "vi":"Công việc như vậy cho thấy vì sao khoa học cần hỗ trợ đáng tin cậy, trong khi tài trợ vẫn nên theo chi phí thực tế chứ không phải một phần lớn hơn vĩnh viễn.",
   "idea":"Hệ quả: Khoa học cần hỗ trợ đáng tin cậy, nhưng tài trợ nên theo chi phí thực tế chứ không phải phần lớn hơn vĩnh viễn",
   "words":["dependable support","funding should still follow actual costs"],
   "structure":"Such work shows why [nội dung] needs dependable support, while funding should still follow actual costs rather than a permanently larger share."}),
 ("2025-14:F33",(2025,"de113","largely_agree","body1","g7_9_alt","b1s1"),
  "Admittedly, caring for the sick is a fundamental moral and social obligation.",
  {"en":"Promoting a healthy lifestyle should take priority, although caring for people who are already ill remains a fundamental obligation.",
   "vi":"Thúc đẩy lối sống lành mạnh nên được ưu tiên, mặc dù chăm sóc người đã mắc bệnh vẫn là nghĩa vụ cơ bản.",
   "idea":"Luận điểm chính: Thúc đẩy lối sống lành mạnh nên được ưu tiên, nhưng chăm sóc người đã bệnh vẫn là nghĩa vụ cơ bản",
   "words":["should take priority","fundamental obligation"],"title":"Luận điểm chính",
   "structure":"Promoting a healthy [nội dung] should take priority, although caring for people who are already ill remains a fundamental obligation."}),
 ("2025-14:F33",(2025,"de113","largely_agree","body1","g7_9_alt","b1g7_9_de113_largely_agree_body1_alt_s4"),
  "Reducing hospital capacity on the assumption that promoting a healthy lifestyle will remove these needs could delay diagnosis or ongoing treatment.",
  {"en":"Prevention therefore deserves the larger share, provided hospital capacity for unavoidable illness is protected rather than cut on optimistic assumptions.",
   "vi":"Vì vậy phòng ngừa xứng đáng nhận phần lớn hơn, miễn là năng lực bệnh viện cho bệnh không tránh được được bảo vệ thay vì bị cắt dựa trên giả định lạc quan.",
   "idea":"Hệ quả: Phòng ngừa xứng đáng nhận phần lớn hơn nếu năng lực bệnh viện cho bệnh không tránh được vẫn được bảo vệ",
   "words":["Prevention therefore deserves the larger share","unavoidable illness"],
   "structure":"Prevention therefore deserves the larger [nội dung], provided hospital capacity for unavoidable illness is protected rather than cut on optimistic assumptions."}),
 ("2025-13:F13-B10",(2025,"de104","completely_disagree","body1","g7_n13_interview_structured_1","b1s1"),
  "Structured interviews remain a valuable recruitment tool because they allow comparisons of communication and responses to job-related situations.",
  {"en":"Interviews in general, not only structured ones, are a reliable recruitment tool because they allow comparisons of communication and responses to job-related situations.",
   "vi":"Phỏng vấn nói chung, không chỉ phỏng vấn có cấu trúc, là công cụ tuyển dụng đáng tin cậy vì cho phép so sánh cách giao tiếp và xử lý tình huống gắn công việc.",
   "idea":"Luận điểm chính: Phỏng vấn nói chung, không chỉ loại có cấu trúc, đáng tin cậy vì cho phép so sánh giao tiếp và xử lý tình huống công việc",
   "words":["Interviews in general","not only structured ones"],
   "structure":"Interviews in general, not only structured ones, are a reliable recruitment [nội dung] because they allow comparisons of [nội dung] and responses to job-related situations."}),
 ("2025-13:F13-B10",(2025,"de104","completely_disagree","body1","g7_n13_interview_structured_2","b1s1"),
  "Structured interviews remain a valuable recruitment tool because they allow comparisons of communication and responses to job-related situations.",
  {"en":"Interviews in general, not only structured ones, reveal whether a candidate can explain decisions and respond to job-related situations.",
   "vi":"Phỏng vấn nói chung, không chỉ phỏng vấn có cấu trúc, cho thấy ứng viên có giải thích được quyết định và xử lý tình huống gắn công việc hay không.",
   "idea":"Luận điểm chính: Phỏng vấn nói chung, không chỉ loại có cấu trúc, cho thấy ứng viên giải thích quyết định và xử lý tình huống công việc ra sao",
   "words":["Interviews in general","explain decisions"],
   "structure":"Interviews in general, not only structured ones, reveal whether a candidate can explain [nội dung] and respond to job-related situations."}),
 # minor C31 employment drift: remove school-attendance from employment route
 ("2025-09:M11",(2025,"de70","completely_agree","body2","g7_n11_employment","b2s2"),
  "Frequent moves, insecure shelter and homelessness make it difficult to maintain school attendance, sleep routines or reliable transport to a job.",
  {"en":"Frequent moves, insecure shelter and homelessness make it difficult to maintain sleep routines or reliable transport to a job.",
   "vi":"Thường xuyên chuyển chỗ, nơi ở bấp bênh và tình trạng không có nhà khiến việc duy trì nề nếp ngủ nghỉ hoặc đi làm đều đặn khó hơn.",
   "idea":"Lý do trực tiếp: Thường xuyên chuyển chỗ, nơi ở bấp bênh và không có nhà khiến duy trì nề nếp ngủ nghỉ hoặc đi làm đều đặn khó hơn",
   "words":["reliable transport to a job","maintain sleep routines"],
   "structure":"Frequent moves, insecure [nội dung] and [nội dung] make it difficult to maintain sleep routines or reliable transport to a [nội dung]."}),
]
LABEL_EDITS += [
 ("2025-14:F29",(2025,"de112","largely_agree","body1","g7_n15_balance_1"),
  "Thay thế 1 — kỹ năng giao tiếp và suy luận đạo đức giúp người tốt nghiệp ứng dụng khám phá kỹ thuật có trách nhiệm và giải thích cho cộng đồng chịu tác động",
  "Thay thế 1 — khoa học nhận phần tài trợ lớn hơn, các môn khác giữ mức cơ bản được bảo vệ để chuyên môn được ứng dụng có trách nhiệm"),
 ("2025-14:F30",(2025,"de112","largely_agree","body1","g7_n15_balance_2"),
  "Thay thế 2 — giảng dạy ngoài khoa học có thể phát triển năng lực cân nhắc đánh đổi khi công nghệ mới tác động khác nhau tới các nhóm",
  "Thay thế 2 — ưu tiên khoa học trong ngân sách, đồng thời bảo vệ năng lực cân nhắc đánh đổi của các môn khác"),
 ("2025-14:F31",(2025,"de112","largely_disagree","body1","g7_n15_science_1"),
  "Thay thế 1 — giảng dạy khoa học tốt xây dựng kỹ năng thực nghiệm mà kỹ sư và nhà nghiên cứu tương lai cần để kiểm thử giải pháp đáng tin",
  "Thay thế 1 — khoa học được tài trợ tử tế cho lab và giáo viên chuyên môn, không nhận phần lớn hơn vĩnh viễn"),
 ("2025-14:F32",(2025,"de112","largely_disagree","body1","g7_n15_science_2"),
  "Thay thế 2 — giáo dục khoa học có thể kết nối kiến thức lớp học với vấn đề địa phương cần quan sát và kiểm thử có hệ thống",
  "Thay thế 2 — khoa học cần hỗ trợ đáng tin cậy theo chi phí thực tế, không theo phần lớn hơn vĩnh viễn"),
 ("2025-14:F33",(2025,"de113","largely_agree","body1","g7_9_alt"),
  "Thay thế — chăm sóc người đang mắc bệnh là nghĩa vụ đạo đức và xã hội cơ bản",
  "Thay thế — phòng ngừa nhận phần lớn hơn, năng lực điều trị bệnh không tránh được vẫn được bảo vệ"),
 ("2025-13:F13-B10",(2025,"de104","completely_disagree","body1","g7_n13_interview_structured_1"),
  "Thay thế 1 — đưa cùng một tình huống công việc cho mọi ứng viên giúp so sánh câu trả lời theo tiêu chí liên quan dễ hơn",
  "Thay thế 1 — phỏng vấn nói chung cho phép so sánh giao tiếp và xử lý cùng tình huống công việc"),
 ("2025-13:F13-B10",(2025,"de104","completely_disagree","body1","g7_n13_interview_structured_2"),
  "Thay thế 2 — người phỏng vấn cũng có thể dùng câu hỏi tiếp theo nhất quán khi câu trả lời chưa giải thích một quyết định quan trọng",
  "Thay thế 2 — phỏng vấn nói chung cho thấy ứng viên giải thích quyết định qua câu hỏi tiếp theo"),
]

# TEXT_EDITS: (finding,year,field,old_substr,new_substr,en_anchor) all copies
TEXT_EDITS=[
 ("2026-02:M6",2026,"vi","Một lần phóng bổ sung","Một lần phóng tàu khám phá không gian","A space-exploration launch"),
 ("2026-02:M6",2026,"idea","Một lần phóng bổ sung","Một lần phóng tàu khám phá không gian","A space-exploration launch"),
 ("2026-03:M8",2026,"vi","chỉ sở hữu máy tính cá nhân chưa chắc bảo đảm","chỉ một máy tính cá nhân không thể bảo đảm","libraries remain valuable"),
 ("2026-03:M8",2026,"idea","chỉ sở hữu máy tính cá nhân chưa chắc bảo đảm","chỉ một máy tính cá nhân không thể bảo đảm","libraries remain valuable"),
 ("2026-05:M9",2026,"idea","Lý do trực tiếp: Khuyết tật và trách nhiệm chăm sóc không lương",
  "Lý do trực tiếp: Lương thấp, thất nghiệp, khuyết tật và trách nhiệm chăm sóc không lương","Low wages, unemployment"),
 ("2026-10:M08",2026,"idea","Cơ chế: Kho hàng và dịch vụ","Cơ chế: Nhân viên bệnh viện, kho hàng và dịch vụ","Hospital, warehouse and hospitality workers"),
]
# OVERLAY edits (handwriting-labelled chunk/hint/title findings in slice A)
# (finding,(year,de,stance,slot),old_chunks[(role,text)],new_chunks)
CHUNK_EDITS = [
 ("2025-03:B5",(2025,"de17","completely_disagree","b2s3"),
  [("subject_np","Expecting companies to provide these facilities also ties access to where profitable firms"),("verb_phrase","happen"),("prepositional_phrase","to be based, not to where residents need them most.")],
  [("subject_np","Expecting companies to provide these facilities"),("verb_phrase","also ties"),("complement","access to where profitable firms happen to be based, not to where residents need them most.")]),
 ("2025-03:B5",(2025,"de22","view_a_stronger","b2s3"),
  [("subject_np","A clear custodial sentence also deters repeated non-violent offending by showing that each new offence"),("verb_phrase","brings"),("complement","a real loss of liberty, not another warning.")],
  [("subject_np","A clear custodial sentence"),("verb_phrase","also deters"),("complement","repeated non-violent offending by showing that each new offence brings a real loss of liberty, not another warning.")]),
 ("2025-03:B6",(2025,"de20","largely_agree","intro1"),
  [("subject_np","Intelligence,"),("adverbial","it is claimed,"),("verb_phrase","is"),("complement","the most important quality a leader needs to have.")],
  [("subject_np","Intelligence"),("adverbial","it is claimed,"),("verb_phrase","is"),("complement","the most important quality a leader needs to have.")]),
]
# B6 copies: same intro1 in 4 stances
for _st in ("largely_disagree","completely_agree","completely_disagree"):
    CHUNK_EDITS.append(("2025-03:B6",(2025,"de20",_st,"intro1"),CHUNK_EDITS[-1][2],CHUNK_EDITS[-1][3]))
# HINT_EDITS: (finding, old_hint, new_hint, answer_text)
HINT_EDITS = [
 ("2025-05:F11","Động từ kết hợp với “addressing dangerous road-user” trong câu mẫu.",
  "Danh từ làm chủ ngữ phối hợp với “safer road design”, đi với cụm “addressing dangerous road-user behaviour”.","measures"),
 ("2025-09:M03","Phân từ quá khứ bổ nghĩa đi với “from prison go” trong câu mẫu.",
  "Phân từ quá khứ bổ nghĩa cho offenders, đi với “from prison” trong câu mẫu.","released"),
 ("2025-12:M06*","Tính từ đứng trước “technology” trong cụm danh từ của câu mẫu.",
  "Dạng -ing sau “than” trong cấu trúc so sánh của câu mẫu.","developing"),
]
# overlay stance label with Chinese chars (2025-07:M10, de50 integrated)
STANCE_LABEL_EDITS = [("2025-07:M10",2025,"de50","integrated","Tích hợp theo用途","Tích hợp theo mục đích sử dụng")]
# overlay function mirror for B06
FUNCTION_EDITS = [("2025-12:B06",(2025,"de89","view_a_stronger","b2s3"),"Giới hạn/điều kiện","Cơ chế")]

# ---------------------------------------------------------------- engine
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def save(p,data,indent): Path(p).write_text(json.dumps(data,ensure_ascii=False,indent=indent)+"\n",encoding="utf-8")

def iter_records(src,year):
    for de,top in src.items():
        for stance,st in top["stances"].items():
            for sec in ("intro","conclusion"):
                for slot,r in st.get(sec,{}).items():
                    yield (year,de,stance,sec,"-",slot),r
            for sec in ("body1","body2"):
                for route,slots in st.get(sec,{}).items():
                    for slot,r in slots.items():
                        yield (year,de,stance,sec,route,slot),r

def get_rec(srcs,loc):
    year,de,stance,sec,route,slot=loc
    st=srcs[year][de]["stances"][stance]
    return st[sec][slot] if sec in ("intro","conclusion") else st[sec][route][slot]

FRAG_END={"the","a","an","this","that","these","those","each","every","any","no",
 "can","could","will","would","may","might","must","should","very","more","most",
 "less","least","to","of","for","with","in","on","at","by","from","and","or","but",
 "than","as","into","over","under","per","via","its","their","his","her","our","your"}
def cue_fragment(cue):
    toks=re.findall(r"[A-Za-z][A-Za-z'-]*",cue.lower())
    return bool(toks) and toks[-1] in FRAG_END
SYNTHETIC=["receive the","age group can","offer very","serves each"]  # confirm8-F C28-3/4/6/7
# Candidate cues hand-read 23/12: complete constituents (comparative more/most/less
# with complement inside cue, phrasal on/in/from, numeric age) - not fragments.
# Any NEW candidate fails --check until hand-read and added here or fixed.
REVIEWED_CANDIDATES={"need them most","both enjoy themselves and leave understanding more",
 "household worse off despite earning more","matter more",
 "larger share signals that those abilities matter less","in-person support residents need most",
 "include information intended to help a distant recipient identify where the signal came from",
 "opportunities to move on","until at least 18",
 "decide what work is necessary before sending anyone in","need that practice most",
 "little savings to draw on","likely to fall because detection and prevention are increasingly built in",
 "switched on","a subject the pupil is better suited to"}  # stranded-prep relative, complete NP

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--target",required=True)
    ap.add_argument("--check",action="store_true"); a=ap.parse_args()
    T=Path(a.target); problems=[]; changes=[]
    srcs={y:load(T/f"{y}.json") for y in (2025,2026)}
    hw=load(T/"handwriting.json"); acad=load(T/"academic-v2.json")
    frag_files=sorted(glob.glob(str(T/"fragments"/"batch-*.json")))
    frags={f:load(f) for f in frag_files}
    mirror=[]  # (loc,field,old,new,en_old)

    def note(finding,what): changes.append(f"{finding} {what}")

    # cue edits (all copies matching old cue + EN anchor)
    for finding,year,old,new,anchor in CUE_EDITS:
        hits=[(loc,r) for loc,r in iter_records(srcs[year],year)
              if old in (r.get("words") or []) and anchor in r["en"]]
        done=[(loc,r) for loc,r in hits if all(c in r["words"] for c in new)]
        if not hits and not a.check:
            # maybe already applied: verify new present somewhere with anchor
            if not any(anchor in r["en"] and all(c in (r.get("words") or []) for c in new)
                       for _,r in iter_records(srcs[year],year)):
                problems.append(f"{finding} cue not found: {old!r} anchor {anchor!r}")
            continue
        for loc,r in hits:
            if not a.check:
                idx=r["words"].index(old); r["words"][idx:idx+1]=new
                mirror.append((loc,"words",old,new,r["en"]))
            note(finding,f"cue {loc} {old!r}->{new!r}")
    for finding,year,drop,anchor in CUE_DROPS:
        for loc,r in iter_records(srcs[year],year):
            if drop in (r.get("words") or []) and anchor in " ".join(r["words"]):
                if not a.check: r["words"].remove(drop); mirror.append((loc,"words",drop,[],r["en"]))
                note(finding,f"drop nested cue {loc} {drop!r}")
    # field edits
    for finding,loc,field,old,new in FIELD_EDITS:
        r=get_rec(srcs,loc)
        if r.get(field)==new: continue
        if r.get(field)!=old: problems.append(f"{finding} {loc} {field} mismatch: {r.get(field)!r}"); continue
        if not a.check: r[field]=new; mirror.append((loc,field,old,new,r["en"]))
        note(finding,f"{loc} {field}")
    # record rewrites
    for finding,loc,old_en,fields in RECORD_REWRITES:
        r=get_rec(srcs,loc)
        if r["en"]==fields["en"]:
            for k,v in fields.items():
                if r.get(k)!=v: problems.append(f"{finding} {loc} already-rewritten but {k} differs")
            continue
        if r["en"]!=old_en: problems.append(f"{finding} {loc} EN mismatch: {r['en']!r}"); continue
        if not a.check:
            for k,v in fields.items():
                mirror.append((loc,k,r.get(k),v,old_en)); r[k]=v
        note(finding,f"rewrite {loc}")
    # text substring edits (all copies)
    for finding,year,field,old,new,anchor in TEXT_EDITS:
        hits=[(loc,r) for loc,r in iter_records(srcs[year],year) if old in r.get(field,"") and anchor in r["en"]]
        if not hits and not any(new in r.get(field,"") and anchor in r["en"] for _,r in iter_records(srcs[year],year)):
            problems.append(f"{finding} text not found {field} {old!r}")
        for loc,r in hits:
            if not a.check:
                mirror.append((loc,field,r[field],r[field].replace(old,new),r["en"])); r[field]=r[field].replace(old,new)
            note(finding,f"text {loc} {field}")
    # labels
    for finding,(year,de,stance,body,route),old,new in LABEL_EDITS:
        lab=srcs[year][de]["stances"][stance].get("route_labels",{}).get(body,{})
        if lab.get(route)==new: continue
        if lab.get(route)!=old: problems.append(f"{finding} label mismatch {de} {route}: {lab.get(route)!r}"); continue
        if not a.check: lab[route]=new
        note(finding,f"label {de}/{stance}/{body}/{route}")
    # overlay chunk/hint/function/stance-label
    prompts={(p["year"],p["id"]):p for p in acad["prompts"]}
    for finding,(year,de,stance,slot),old,new in CHUNK_EDITS:
        st=prompts[(year,de)]["stances"].get(stance)
        if not st: problems.append(f"{finding} overlay stance missing {de} {stance}"); continue
        t=[x for x in st["tab3_sentence_structure"] if x["slot"]==slot]
        if not t: problems.append(f"{finding} overlay slot missing {de} {stance} {slot}"); continue
        cur=[(c["role"],c["text"]) for c in t[0]["assembly"]["chunks"]]
        if cur==new: continue
        if cur!=old: problems.append(f"{finding} chunks mismatch {de} {stance} {slot}: {cur}"); continue
        if not a.check:
            t[0]["assembly"]["chunks"]=[{"id":f"c{i+1}","role":ro,"text":tx} for i,(ro,tx) in enumerate(new)]
            t[0]["assembly"]["precedence"]=[[f"c{i+1}",f"c{i+2}"] for i in range(len(new)-1)]
        note(finding,f"chunks {de}/{stance}/{slot}")
    for finding,old,new,ans in HINT_EDITS:
        found=0; replaced=0
        for p in acad["prompts"]:
            for st in p["stances"].values():
                for t in st["tab3_sentence_structure"]:
                    cl=t.get("cloze")
                    if cl and cl.get("hintVi")==old and ans in (cl.get("answers") or []):
                        found+=1; replaced+=1
                        if not a.check: cl["hintVi"]=new
                    elif cl and cl.get("hintVi")==new: found+=1
        if not found: problems.append(f"{finding} hint not found ans={ans}")
        elif replaced: note(finding,f"hint x{replaced}")
    for finding,(year,de,stance,slot),old,new in FUNCTION_EDITS:
        st=prompts[(year,de)]["stances"][stance]
        for t in st["tab3_sentence_structure"]:
            if t["slot"]==slot:
                if t["function"]==new: continue
                if t["function"]!=old: problems.append(f"{finding} function mismatch {t['function']!r}")
                elif not a.check: t["function"]=new; note(finding,"function")
    for finding,year,de,stance,old,new in STANCE_LABEL_EDITS:
        st=prompts[(year,de)]["stances"][stance]
        if st.get("label")==new: continue
        if st.get("label")!=old: problems.append(f"{finding} stance label mismatch {st.get('label')!r}"); continue
        if not a.check: st["label"]=new
        note(finding,"stance label")
    # ---- sync mirrors to overlay + fragments (only when applying) ----
    sync_counts={"overlay":0,"fragment":0}
    if not a.check:
        for loc,field,old,new,en_old in mirror:
            year,de,stance,sec,route,slot=loc
            p=prompts.get((year,de)); st=p["stances"].get(stance) if p else None
            if st:
                for sl in st["slots"]:
                    if sl["slot"]!=slot: continue
                    if field=="words":
                        if old in (sl.get("words") or []) and en_old==sl["en"]:
                            if new: sl["words"][sl["words"].index(old):sl["words"].index(old)+1]=new
                            else: sl["words"].remove(old)
                            sync_counts["overlay"]+=1
                    elif sl.get(field)==old and (field=="en" or sl["en"]==en_old):
                        sl[field]=new; sync_counts["overlay"]+=1
                for t in st["tab3_sentence_structure"]:
                    if t["slot"]!=slot: continue
                    if field=="title" and t["function"]==old: t["function"]=new; sync_counts["overlay"]+=1
                    if field=="structure" and t["formula"]==old: t["formula"]=new; sync_counts["overlay"]+=1
                    if field=="en" and t["example_en"]==old: t["example_en"]=new; sync_counts["overlay"]+=1
            def walk(o):
                n=0
                if isinstance(o,dict):
                    if o.get("en")==en_old:
                        if field=="words" and old in (o.get("words") or []):
                            if new: o["words"][o["words"].index(old):o["words"].index(old)+1]=new
                            else: o["words"].remove(old)
                            n+=1
                        elif field!="words" and o.get(field)==old:
                            o[field]=new; n+=1
                    for v in o.values(): n+=walk(v)
                elif isinstance(o,list):
                    for v in o: n+=walk(v)
                return n
            for f in frag_files: sync_counts["fragment"]+=walk(frags[f])
    # ---- verification (both modes, on in-memory post state) ----
    # edited cues verbatim + old cue absent under anchor
    for finding,year,old,new,anchor in CUE_EDITS:
        for loc,r in iter_records(srcs[year],year):
            if anchor in r["en"] and old in (r.get("words") or []):
                problems.append(f"{finding} old cue remains {loc} {old!r}")
            for c in new:
                if c in (r.get("words") or []) and c not in r["en"]:
                    problems.append(f"{finding} cue not verbatim {loc} {c!r}")
    # all cues in edited records verbatim; handwriting guided cues verbatim
    for pol,slots in hw.items():
        for slot,r in slots.items():
            for c in r.get("words") or []:
                if c not in r["en"]: problems.append(f"handwriting {pol}/{slot} cue not verbatim {c!r}")
    # cue fragment candidate scan + synthetic fixtures
    for s in SYNTHETIC:
        if not cue_fragment(s): problems.append(f"guard misses confirm8-F fixture {s!r}")
    candidates=[]
    for year in (2025,2026):
        for loc,r in iter_records(srcs[year],year):
            for c in r.get("words") or []:
                if cue_fragment(c): candidates.append((loc,c))
    # chunk join reconstructs example_en (B6 parenthetical comma exception)
    for finding,(year,de,stance,slot),old,new in CHUNK_EDITS:
        st=prompts[(year,de)]["stances"][stance]
        t=[x for x in st["tab3_sentence_structure"] if x["slot"]==slot][0]
        joined=" ".join(c["text"] for c in t["assembly"]["chunks"])
        if joined!=t["example_en"] and not (de=="de20" and joined.replace("Intelligence it","Intelligence, it")==t["example_en"]):
            problems.append(f"{finding} chunk join != EN {de} {slot}: {joined!r}")
    # sync/stale: source primary/intro/conclusion vs overlay slot fields
    stale=0; stale_ex=[]
    for year in (2025,2026):
        for loc,r in iter_records(srcs[year],year):
            y,de,stance,sec,route,slot=loc
            if route not in ("primary","-"): continue
            p=prompts.get((y,de)); st=p["stances"].get(stance) if p else None
            if not st: continue
            sl=[x for x in st["slots"] if x["slot"]==slot]
            if not sl: continue
            for f in ("en","vi","idea","words","title","structure"):
                if sl[0].get(f)!=r.get(f):
                    stale+=1
                    if len(stale_ex)<5: stale_ex.append((loc,f))
    print(f"changes={len(changes)} sync={sync_counts} cue_fragment_candidates={len(candidates)} stale_primary_fields={stale} {stale_ex}")
    for loc,c in candidates:
        if c not in REVIEWED_CANDIDATES: problems.append(f"unreviewed cue-fragment candidate {loc} {c!r}")
    if problems:
        print("PROBLEMS:"); [print(" ",p) for p in problems]; return 1
    if a.check:
        print("CHECK OK (no writes)"); return 0
    save(T/"2025.json",srcs[2025],2); save(T/"2026.json",srcs[2026],2)
    save(T/"academic-v2.json",acad,1)
    for f in frag_files:
        lines=Path(f).read_text(encoding="utf-8").splitlines()
        ind=len(lines[1])-len(lines[1].lstrip()) if len(lines)>1 else 1
        save(f,frags[f],ind or 1)
    print("APPLIED"); [print(" ",c) for c in changes]
    return 0

if __name__=="__main__": sys.exit(main())
