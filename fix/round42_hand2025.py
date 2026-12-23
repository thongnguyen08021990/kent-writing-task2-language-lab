#!/usr/bin/env python3
"""Round 42 HAND-EDIT fixer - source 2025 only (2025.json), base 01bf6a0.
Owner: "Xac nhan, cu xu ly repo Language Lab tiep di". Rules only scanned
candidates (scratch ~/workspace/.r42h25/scan.txt); every final string is
hand-written per record, keyed by exact path + exact old EN.
Idempotent: rerun = 0 changes. No commit/overlay/JS edits here.

BLOCKING A (round36 sample, verified in data):
1 de12 largely_agree often-drift: intro2/conclusion now state main purpose
  = increase sales of products people do not genuinely need (EN/VI),
  matching body2 topic; concession kept.
2 de49 view_a_stronger had benefit only, no verdict: intro2/conclusion/
  body2 topic x2/route labels now weigh matched challenge against mixed
  classes' equality/social preparation and state selective admission is
  the stronger/better view overall.
3 de65 largely_agree can/many-adults -> categorical largely agree work is
  the most important element in a person's life (intro2/conclusion/body2
  topic x2), body2 s4 x2 routes argue the ranking over health/
  relationships/values; rejecting "meaningless" kept. Labels updated.
4 de82 view_a every-child overclaim aligned with b2s3 caveat (many pupils,
  reach depends on implementation/access): intro2/body2 topic x2/
  conclusion/alt s3/labels now broad-but-not-universal reach.
5 de97 largely_agree conditional contradiction: intro2 no longer makes
  support conditional on flexible curriculum; flexibility is a benefit
  that makes the years work well, not a condition (matches conclusion).
  Body2 s2 x3 "remaining in education" -> "remaining in school".
E de65 cue "parent caring" -> "a parent caring for a child" (1 copy).

CORPUS SCANS (scan.py, hand-read every candidate):
- S1 often/usually thesis/topic 38 rows: true de12 + de47 view_b
  conclusion "often outweigh" softening firm verdict -> categorical
  outweigh. Rest: often modifies evidence/mechanism/concession, or
  de8 often-more-time strengthens completely_disagree.
- S2 stronger no explicit verdict lexeme 43 stances: only de49 lacked a
  weighing verdict; rest carry favour/prioritise/greater weight/justify/
  essential/waste/best/main-responsibility or state the chosen-view
  proposition itself (should/important role/not necessary/deserve).
- S3 largely can/many/often thesis 20: true de65 + de18 largely_agree
  "unnecessary for many with suitable home support" vs largely_disagree
  "necessary for most / motivated learners" near-collapse -> categorical
  largely agree schools are no longer necessary (intro2/conclusion/body2
  topic x3). Rest: concession/mechanism or proposition intact.
- S4 every/all thesis/topic 179 rows / 120 unique EN: only de82
  overclaims against own caveat; rest are prompt-scope propositions,
  negations, concessions, or intentional completely stances.
- S5 largely conditional intro2 6: only de97 contradicted by conclusion;
  de13 capped share, de17 size qualifier, de69 repeat-offence condition,
  de70 reassessment, de73 especially-when are consistent largely
  qualifiers in intro and conclusion.

OVERLAY SYNC NOTES (integrator): mirror every changed en/vi/idea/words/
structure + labels to overlay Tab1 stance position, Tab3 chunks/cues
(incl. de65 cue) and Tab4 segments. Tab1 items owned by overlay slice:
de68 VI majority (hau het -> da so) and de97 remain-in-education
paraphrase -> remain/stay at school; source mirrors here are de97 intro2
unconditional + body2 s2 "remaining in school". Tab1 analysis/pitfalls
must not restate: de12 often-unneeded, de49 benefit-without-verdict,
de65 can/many-adults, de82 every-child/equal-terms reach, de97
flexibility-as-condition, de18 many-with-support, de47 often-outweigh.
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def P(pid, stance, *rest): return (pid, "stances", stance) + rest
def E(paths, old, en, vi, idea, words, structure):
    return (paths, old, {"en": en, "vi": vi, "idea": idea, "words": words, "structure": structure})

FIELD_EDITS = [
 # 1 de12 largely_agree restore proposition
 E([P("de12","largely_agree","intro","intro2")],
  "While I acknowledge that advertising also informs consumers, supports competition and helps fund free media, I largely agree that its main purpose is to stimulate demand, often for products people do not genuinely need.",
  "While I acknowledge that advertising also informs consumers, supports competition and helps fund free media, I largely agree that its main purpose is to increase sales of products people do not genuinely need.",
  "Dù thừa nhận quảng cáo cũng cung cấp thông tin cho người tiêu dùng, hỗ trợ cạnh tranh và góp phần tài trợ truyền thông miễn phí, tôi phần lớn đồng ý rằng mục đích chính của nó là tăng doanh số của những sản phẩm người ta không thực sự cần.",
  "Lập trường của bài: phần lớn đồng ý mục đích chính của quảng cáo là tăng doanh số sản phẩm người ta không thực sự cần",
  ["largely agree","main purpose is to increase sales of products people do not genuinely need"],
  "While I acknowledge that advertising also informs [nội dung], supports competition and helps fund free [nội dung], I largely agree that its main purpose is to increase sales of products people do not genuinely need."),
 E([P("de12","largely_agree","conclusion","conclusion")],
  "Overall, I largely agree that advertising's main purpose is to stimulate demand, often for products people do not genuinely need, even though it also informs consumers, supports competition and helps fund free media.",
  "Overall, I largely agree that advertising's main purpose is to increase sales of products people do not genuinely need, even though it also informs consumers, supports competition and helps fund free media.",
  "Nhìn chung, tôi phần lớn đồng ý rằng mục đích chính của quảng cáo là tăng doanh số của những sản phẩm người ta không thực sự cần, dù nó cũng thông tin cho người tiêu dùng, hỗ trợ cạnh tranh và giúp tài trợ truyền thông miễn phí.",
  "Khép lập luận: phần lớn đồng ý mục đích chính của quảng cáo là tăng doanh số sản phẩm không thực sự cần",
  ["largely agree","increase sales of products people do not genuinely need"],
  "Overall, I largely agree that advertising's main [nội dung] is to increase sales of products people do not genuinely need, even though it also informs consumers, supports competition and helps fund free media."),
 # 2 de49 view_a verdict
 E([P("de49","view_a_stronger","intro","intro2")],
  "While some argue that non-selective schools, where students of different abilities study together, support equality and prepare students for diverse social environments, I believe selective admission by academic ability can help schools match the level of challenge more closely to learners' needs.",
  "While mixed-ability schooling supports equality and prepares students for diverse social environments, I believe the case for selective admission by academic ability is stronger overall, because matching the level of challenge to learners' needs matters more for their progress than the social benefits of mixed classes.",
  "Dù học chung nhiều trình độ hỗ trợ bình đẳng và chuẩn bị cho học sinh môi trường xã hội đa dạng, tôi tin lập luận ủng hộ tuyển chọn đầu vào theo năng lực học tập mạnh hơn xét tổng thể, vì khớp mức thử thách với nhu cầu của người học quan trọng hơn cho tiến bộ của các em so với lợi ích xã hội của lớp nhiều trình độ.",
  "Lập trường của bài: quan điểm tuyển chọn theo năng lực mạnh hơn; khớp thử thách quan trọng hơn lợi ích xã hội của lớp nhiều trình độ",
  ["case for selective admission by academic ability is stronger overall","matching the level of challenge"],
  "While mixed-ability schooling supports [nội dung] and prepares students for diverse social environments, I believe the case for selective admission by academic ability is stronger overall, because matching the level of [nội dung] to learners' needs matters more for their progress than the social benefits of mixed classes."),
 E([P("de49","view_a_stronger","conclusion","conclusion")],
  "On balance, selective admission by academic ability can help schools provide appropriately challenging lessons matched to learners' current attainment.",
  "On balance, selective admission by academic ability is the better approach overall: appropriately challenging lessons matched to learners' current attainment outweigh the equality and social-preparation benefits of mixed-ability classes.",
  "Xét tổng thể, tuyển chọn đầu vào theo năng lực học tập là cách tiếp cận tốt hơn: bài học có độ thử thách phù hợp với trình độ hiện tại của người học vượt trội hơn lợi ích bình đẳng và chuẩn bị xã hội của lớp nhiều trình độ.",
  "Khép lập luận: tuyển chọn theo năng lực tốt hơn xét tổng thể; bài học vừa sức vượt lợi ích bình đẳng của lớp nhiều trình độ",
  ["selective admission by academic ability is the better approach overall","outweigh the equality and social-preparation benefits"],
  "On balance, selective admission by academic [nội dung] is the better approach overall: appropriately challenging lessons matched to learners' current [nội dung] outweigh the equality and social-preparation benefits of mixed-ability classes."),
 E([P("de49","view_a_stronger","body2","primary","b2s1")],
  "I believe that selecting pupils by academic ability allows schools to deliver appropriately challenging lessons to classes with a narrower range of attainment.",
  "I believe selecting pupils by academic ability is the stronger view because appropriately challenging lessons for a narrower range of attainment do more for progress than mixed classes do for equality.",
  "Tôi tin tuyển chọn học sinh theo năng lực học tập là quan điểm mạnh hơn vì bài học có mức thách thức phù hợp cho dải thành tích hẹp hơn đóng góp cho tiến bộ nhiều hơn điều lớp nhiều trình độ đóng góp cho bình đẳng.",
  "Luận điểm chính: tuyển chọn là quan điểm mạnh hơn; bài học vừa sức đóng góp cho tiến bộ hơn lớp nhiều trình độ cho bình đẳng",
  ["selecting pupils by academic ability is the stronger view","appropriately challenging lessons"],
  "I believe selecting pupils by academic [nội dung] is the stronger view because appropriately challenging lessons for a narrower range of attainment do more for [nội dung] than mixed classes do for equality."),
 E([P("de49","view_a_stronger","body2","g7_n26_de49_view_a_stronger_body2_alternative","b2s1")],
  "I believe that selecting students by academic ability allows schools to deliver more appropriately challenging lessons.",
  "I believe selecting students by academic ability is the stronger view because more appropriately challenging lessons outweigh the social benefits of studying in mixed-ability classes.",
  "Tôi tin tuyển chọn học sinh theo năng lực học tập là quan điểm mạnh hơn vì bài học có độ thử thách phù hợp hơn vượt trội hơn lợi ích xã hội của việc học trong lớp nhiều trình độ.",
  "Luận điểm chính: tuyển chọn là quan điểm mạnh hơn; bài học vừa sức vượt lợi ích xã hội của lớp nhiều trình độ",
  ["selecting students by academic ability is the stronger view","appropriately challenging lessons"],
  "I believe selecting students by academic [nội dung] is the stronger view because more appropriately challenging lessons outweigh the social [nội dung] of studying in mixed-ability classes."),
 # 3 de65 largely_agree categorical + ranking
 E([P("de65","largely_agree","intro","intro2")],
  "While I acknowledge that relationships and personal values also create meaning, I largely agree that work can be the most important pillar for many adults because it combines income, purpose and social contribution; however, lacking a satisfying career does not make a life worthless.",
  "While I acknowledge that health, relationships and personal values also create meaning, I largely agree that work is the most important element in a person's life because it combines income, purpose and social contribution in a way no other element does; however, lacking a satisfying career does not make a life meaningless.",
  "Dù thừa nhận sức khỏe, các mối quan hệ và giá trị cá nhân cũng tạo ý nghĩa, tôi phần lớn đồng ý rằng công việc là yếu tố quan trọng nhất trong cuộc sống của một người vì nó kết hợp thu nhập, mục tiêu và đóng góp xã hội theo cách không yếu tố nào khác làm được; tuy nhiên, không có sự nghiệp thỏa mãn không khiến cuộc sống vô nghĩa.",
  "Lập trường của bài: phần lớn đồng ý công việc là yếu tố quan trọng nhất; không có sự nghiệp thỏa mãn không làm cuộc sống vô nghĩa",
  ["largely agree that work is the most important element in a person's life","does not make a life meaningless"],
  "While I acknowledge that health, relationships and personal [nội dung] also create meaning, I largely agree that work is the most important element in a person's life because it combines income, [nội dung] and social contribution in a way no other element does; however, lacking a satisfying [nội dung] does not make a life meaningless."),
 E([P("de65","largely_agree","conclusion","conclusion")],
  "I largely agree that work is the most important pillar for many adults because it combines income, purpose and social contribution, but reject the claim that life without a satisfying career is meaningless.",
  "I largely agree that work is the most important element in a person's life because it alone combines income, purpose and social contribution, but I reject the claim that life without a satisfying career is meaningless.",
  "Tôi phần lớn đồng ý rằng công việc là yếu tố quan trọng nhất trong cuộc sống của một người vì chỉ nó kết hợp thu nhập, mục tiêu và đóng góp xã hội, nhưng tôi bác bỏ ý kiến rằng không có sự nghiệp thỏa mãn thì cuộc sống vô nghĩa.",
  "Khép lập luận: phần lớn đồng ý công việc là yếu tố quan trọng nhất; bác bỏ cuộc sống vô nghĩa khi thiếu sự nghiệp thỏa mãn",
  ["work is the most important element in a person's life","reject the claim"],
  "I largely agree that work is the most important element in a person's [nội dung] because it alone combines income, [nội dung] and social contribution, but I reject the claim that life without a satisfying [nội dung] is meaningless."),
 E([P("de65","largely_agree","body2",r,"b2s1") for r in ("primary","g7_11_alt")],
  "More importantly, work can combine income with a sense of purpose, identity and social contribution.",
  "More importantly, work is the most important element in life because it combines income with a sense of purpose, identity and social contribution, whereas health, relationships and values each supply only part of that whole.",
  "Quan trọng hơn, công việc là yếu tố quan trọng nhất trong cuộc sống vì nó kết hợp thu nhập với cảm giác có mục tiêu, bản sắc và đóng góp xã hội, trong khi sức khỏe, các mối quan hệ và giá trị mỗi thứ chỉ cung cấp một phần của tổng thể ấy.",
  "Luận điểm chính: công việc quan trọng nhất vì kết hợp thu nhập, mục tiêu, bản sắc, đóng góp; yếu tố khác chỉ một phần",
  ["work is the most important element in life","sense of purpose, identity and social contribution"],
  "More importantly, work is the most important element in [nội dung] because it combines income with a sense of [nội dung], [nội dung] and social contribution, whereas health, relationships and values each supply only part of that whole."),
 E([P("de65","largely_agree","body2","primary","b2s4")],
  "Whether through professional achievements or creative contributions to others, meaningful work can reinforce a person's sense of usefulness and purpose.",
  "That combination is why work ranks above the other elements: relationships give belonging and health gives capacity, but work is what turns both into income, achievement and a contribution others can use.",
  "Chính sự kết hợp ấy khiến công việc xếp trên các yếu tố khác: quan hệ cho cảm giác thuộc về và sức khỏe cho năng lực, nhưng công việc mới biến cả hai thành thu nhập, thành tựu và đóng góp người khác dùng được.",
  "Hệ quả: công việc xếp trên yếu tố khác vì biến quan hệ và sức khỏe thành thu nhập, thành tựu, đóng góp",
  ["work ranks above the other elements","income, achievement and a contribution"],
  "That combination is why work ranks above the other [nội dung]: relationships give belonging and health gives capacity, but work is what turns both into income, achievement and a contribution others can use."),
 E([P("de65","largely_agree","body2","g7_11_alt","b2g7_11_de65_largely_agree_body2_alt_s4")],
  "Seeing a tangible benefit to others can reinforce commitment to a job even when it brings little public recognition.",
  "Seeing a tangible benefit to others is part of why work ranks first: no other element simultaneously pays a person, structures their days and lets them contribute beyond their own household.",
  "Nhìn thấy lợi ích cụ thể cho người khác là một phần lý do công việc xếp thứ nhất: không yếu tố nào khác đồng thời trả thu nhập cho một người, tổ chức ngày sống của họ và cho họ đóng góp vượt ra ngoài gia đình mình.",
  "Cơ chế: công việc xếp thứ nhất vì đồng thời cho thu nhập, cấu trúc ngày sống và đóng góp ngoài gia đình",
  ["work ranks first","contribute beyond their own household"],
  "Seeing a tangible benefit to others is part of why work ranks first: no other [nội dung] simultaneously pays a person, structures their days and lets them contribute beyond their own household."),
 # 4 de82 align reach with caveat
 E([P("de82","view_a_stronger","intro","intro2")],
  "Although families model everyday waste habits, I believe children should be taught recycling and waste avoidance at school, because only schools can give organised lessons to children from a wide range of backgrounds on equal terms.",
  "Although families model everyday waste habits, I believe children should be taught recycling and waste avoidance at school, because organised lessons can reach pupils from a wide range of backgrounds, even though that reach depends on implementation and school access.",
  "Dù gia đình làm mẫu thói quen rác thải hằng ngày, tôi tin trẻ em nên được dạy tái chế và tránh lãng phí ở trường, vì bài học bài bản đến được với học sinh từ nhiều hoàn cảnh khác nhau, dù phạm vi ấy phụ thuộc vào việc triển khai và khả năng tiếp cận trường học.",
  "Lập trường của bài: dạy tái chế, tránh lãng phí ở trường; phạm vi rộng nhưng phụ thuộc triển khai và tiếp cận",
  ["taught recycling and waste avoidance at school","reach depends on implementation and school access"],
  "Although families model everyday waste [nội dung], I believe children should be taught recycling and waste avoidance at school, because organised lessons can reach pupils from a wide range of backgrounds, even though that reach depends on implementation and school access."),
 E([P("de82","view_a_stronger","body2",r,"b2s1") for r in ("primary","g7_n27_de82_view_a_stronger_body2_alternative")],
  "I believe children should be taught recycling and waste avoidance at school, where organised lessons can reach pupils from many backgrounds on equal terms.",
  "I believe children should be taught recycling and waste avoidance at school, where organised lessons can reach many pupils from different backgrounds, although how far that reach extends depends on implementation and school access.",
  "Tôi tin trẻ em nên được dạy tái chế và tránh lãng phí ở trường, nơi bài học bài bản đến được với nhiều học sinh từ các hoàn cảnh khác nhau, dù phạm vi ấy đi xa đến đâu phụ thuộc vào việc triển khai và khả năng tiếp cận trường học.",
  "Luận điểm chính: dạy ở trường đến được với nhiều học sinh; phạm vi phụ thuộc triển khai và tiếp cận",
  ["taught recycling and waste avoidance at school","depends on implementation and school access"],
  "I believe children should be taught recycling and waste avoidance at [nội dung], where organised lessons can reach many pupils from different backgrounds, although how far that reach extends depends on implementation and school access."),
 E([P("de82","view_a_stronger","body2","g7_n27_de82_view_a_stronger_body2_alternative","b2g7_n27_de82_view_a_stronger_body2_alt_s3")],
  "School-wide sorting routines can make recycling knowledge consistent across pupils with very different home environments.",
  "School-wide sorting routines can make recycling knowledge more consistent among pupils with very different home environments, where the routines are actually implemented.",
  "Quy trình phân loại toàn trường có thể khiến kiến thức về tái chế nhất quán hơn giữa các học sinh có điều kiện gia đình rất khác nhau, ở nơi quy trình thực sự được triển khai.",
  "Cơ chế: quy trình toàn trường làm kiến thức nhất quán hơn nơi thực sự triển khai",
  ["make recycling knowledge more consistent","actually implemented"],
  "[nội dung] sorting routines can make recycling [nội dung] more consistent among pupils with very different home environments, where the routines are actually implemented."),
 E([P("de82","view_a_stronger","conclusion","conclusion")],
  "On balance, children should be taught recycling and waste avoidance at school, where systematic lessons reach every child whatever waste habits they happen to see at home.",
  "On balance, children should be taught recycling and waste avoidance at school, where systematic lessons can reach many pupils whatever waste habits they see at home, provided implementation and school access allow it.",
  "Xét tổng thể, trẻ em nên được dạy tái chế và tránh lãng phí ở trường, nơi bài học hệ thống đến được với nhiều học sinh bất kể thói quen rác thải các em thấy ở nhà, miễn việc triển khai và khả năng tiếp cận trường học cho phép.",
  "Khép lập luận: dạy ở trường đến được với nhiều học sinh, tùy triển khai và tiếp cận",
  ["taught recycling and waste avoidance at school","systematic lessons can reach many pupils"],
  "On balance, children should be taught recycling and waste avoidance at [nội dung], where systematic lessons can reach many pupils whatever waste habits they see at home, provided implementation and school access allow it."),
 # 5 de97 remove condition
 E([P("de97","largely_agree","intro","intro2")],
  "While I acknowledge that some teenagers need more practical vocational programmes, I largely agree with remaining in school until 18, with a curriculum flexible enough to keep learners engaged and help them gain useful qualifications.",
  "While I acknowledge that some teenagers need more practical vocational programmes, I largely agree that everyone should remain in school until 18; a flexible curriculum is a benefit that makes those years work well, not a condition for supporting them.",
  "Dù thừa nhận một số thanh thiếu niên cần chương trình nghề thực tiễn hơn, tôi phần lớn đồng ý rằng mọi người nên tiếp tục học ở trường tới 18 tuổi; chương trình linh hoạt là lợi ích làm những năm ấy hiệu quả, không phải điều kiện để ủng hộ chúng.",
  "Lập trường của bài: phần lớn đồng ý ở lại trường tới 18; chương trình linh hoạt là lợi ích, không phải điều kiện",
  ["largely agree that everyone should remain in school until 18","not a condition for supporting them"],
  "While I acknowledge that some teenagers need more practical vocational [nội dung], I largely agree that everyone should remain in school until 18; a flexible [nội dung] is a benefit that makes those years work well, not a condition for supporting them."),
 E([P("de97","largely_agree","body2",r,"b2s2") for r in ("primary","g7_n13_edu_keep_1","g7_n13_edu_keep_2")],
  "Remaining in education provides more time for guided learning before young people enter the labour market without useful qualifications.",
  "Remaining in school provides more time for guided learning before young people enter the labour market without useful qualifications.",
  "Tiếp tục học ở trường tạo thêm thời gian được hướng dẫn trước khi người trẻ bước vào thị trường lao động mà chưa có bằng cấp hữu ích.",
  "Lý do trực tiếp: tiếp tục học ở trường tạo thêm thời gian được hướng dẫn trước khi vào thị trường lao động",
  ["Remaining in school","guided learning"],
  "Remaining in [nội dung] provides more [nội dung] for guided learning before young people enter the [nội dung] market without useful qualifications."),
 # scan extra de18 categorical
 E([P("de18","largely_agree","intro","intro2")],
  "While I acknowledge that some children still need direct school-based guidance, I largely agree that the Internet can make traditional school attendance unnecessary for many with suitable home support, because it provides structured lessons and feedback remotely.",
  "While I acknowledge that some children still need direct school-based guidance, I largely agree that schools are no longer necessary, because structured online lessons, assessed work and teacher feedback can now supply schooling itself, not merely information.",
  "Dù thừa nhận một số trẻ vẫn cần sự hướng dẫn trực tiếp ở trường, tôi phần lớn đồng ý rằng trường học không còn cần thiết nữa, vì bài học trực tuyến có lộ trình, bài đánh giá và phản hồi của giáo viên nay cung cấp được chính việc học, không chỉ thông tin.",
  "Lập trường của bài: phần lớn đồng ý trường học không còn cần thiết; học trực tuyến cung cấp chính việc học",
  ["largely agree that schools are no longer necessary","structured online lessons"],
  "While I acknowledge that some children still need direct school-based [nội dung], I largely agree that schools are no longer necessary, because structured online lessons, assessed work and teacher [nội dung] can now supply schooling itself, not merely information."),
 E([P("de18","largely_agree","conclusion","conclusion")],
  "I largely support replacing school attendance with Internet-based learning where families can ensure guidance, social interaction and daily support.",
  "I largely agree that schools are no longer necessary: Internet-based learning with assessed work and teacher feedback can replace school attendance, even though families must still organise guidance and social interaction.",
  "Tôi phần lớn đồng ý rằng trường học không còn cần thiết nữa: học qua Internet với bài đánh giá và phản hồi của giáo viên thay thế được việc đến trường, dù gia đình vẫn phải tổ chức hướng dẫn và tương tác xã hội.",
  "Khép lập luận: phần lớn đồng ý trường học không còn cần thiết; học Internet thay thế được việc đến trường",
  ["schools are no longer necessary","replace school attendance"],
  "I largely agree that schools are no longer necessary: Internet-based learning with assessed work and teacher [nội dung] can replace school attendance, even though families must still organise guidance and social interaction."),
 E([P("de18","largely_agree","body2",r,"b2s1") for r in ("primary","g7_full_online_pacing","g7_full_online_distance")],
  "More importantly, structured online courses with assessed work and teacher feedback can allow many children to study just as effectively at home, provided families ensure guidance and social interaction.",
  "More importantly, structured online courses with assessed work and teacher feedback let children study just as effectively at home, which is why schools are no longer necessary as the place where learning must happen.",
  "Quan trọng hơn, các khóa học trực tuyến có lộ trình, có bài đánh giá và phản hồi của giáo viên, giúp trẻ học tại nhà hiệu quả không kém, và đó là lý do trường học không còn cần thiết như nơi việc học buộc phải diễn ra.",
  "Luận điểm chính: học trực tuyến hiệu quả không kém nên trường học không còn cần thiết",
  ["assessed work and teacher feedback","schools are no longer necessary"],
  "More importantly, structured [nội dung] courses with assessed work and teacher feedback let children study just as effectively at [nội dung], which is why schools are no longer necessary as the place where learning must happen."),
 # scan extra de47 categorical verdict
 E([P("de47","view_b_stronger","conclusion","conclusion")],
  "On balance, the enormous costs and long-term burdens often outweigh the advantages, even though hosting international sporting events can bring economic and cultural benefits.",
  "On balance, the enormous costs and long-term burdens outweigh the advantages, even though hosting international sporting events can bring economic and cultural benefits.",
  "Xét tổng thể, chi phí lớn và gánh nặng lâu dài vượt lợi ích, dù đăng cai sự kiện thể thao quốc tế có thể đem lại lợi ích kinh tế và văn hóa.",
  "Khép lập luận: chi phí và gánh nặng lâu dài vượt lợi ích",
  ["costs and long-term burdens outweigh the advantages","cultural benefits"],
  "On balance, the enormous costs and [nội dung] burdens outweigh the advantages, even though hosting international sporting events can bring economic and cultural benefits."),
]
LABEL_EDITS = [
 ("de49","view_a_stronger","body2","primary",
  "Chính — tuyển chọn đầu vào giúp bài học vừa sức thách thức",
  "Chính — tuyển chọn mạnh hơn xét tổng thể: bài học vừa sức vượt lợi ích bình đẳng của lớp nhiều trình độ"),
 ("de49","view_a_stronger","body2","g7_n26_de49_view_a_stronger_body2_alternative",
  "Thay thế — tuyển chọn theo năng lực giúp bài học có độ thử thách phù hợp",
  "Thay thế — tuyển chọn mạnh hơn: bài học vừa sức vượt lợi ích xã hội của lớp nhiều trình độ"),
 ("de65","largely_agree","body2","primary",
  "Chính — thành tựu và công nhận tăng hài lòng sống",
  "Chính — công việc quan trọng nhất vì kết hợp thu nhập, mục tiêu, bản sắc và đóng góp; xếp trên sức khỏe và quan hệ"),
 ("de65","largely_agree","body2","g7_11_alt",
  "Thay thế — công việc cũng cho phép mọi người đóng góp cho xã hội, thể hiện sáng tạo và để lại di sản lâu dài",
  "Thay thế — công việc xếp thứ nhất vì đồng thời cho thu nhập, cấu trúc ngày sống và đóng góp ngoài gia đình"),
 ("de82","view_a_stronger","body2","primary",
  "Chính — đưa tái chế vào chương trình giúp mọi học sinh nhận hướng dẫn nhất quán, có cơ sở tại trường",
  "Chính — đưa tái chế vào chương trình giúp nhiều học sinh nhận hướng dẫn nhất quán, phạm vi tùy triển khai và tiếp cận"),
 ("de82","view_a_stronger","body2","g7_n27_de82_view_a_stronger_body2_alternative",
  "Thay thế — quy trình phân loại toàn trường có thể khiến kiến thức về tái chế đồng đều giữa các học sinh có điều kiện gia đình rất khác nhau",
  "Thay thế — quy trình phân loại toàn trường làm kiến thức nhất quán hơn nơi thực sự triển khai"),
]
CUE_EDITS = [
 ("de65","For instance, a parent caring for a child or a volunteer coaching a youth group can see the direct effects of their effort.",
  "parent caring","a parent caring for a child"),
]
def records(data, pid):
    out=[]
    def w(o,p):
        if isinstance(o,dict):
            if "en" in o and "words" in o: out.append((p,o))
            else:
                for k,v in o.items(): w(v,p+"/"+k)
    w(data[pid],pid); return out
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--src",default=str(ROOT/"2025.json")); ap.add_argument("--out",default=None)
    args=ap.parse_args(); data=json.loads(Path(args.src).read_text(encoding="utf-8")); assert len(data)==115
    changes,unmatched,subset_dropped=[],[],0
    for paths,old_en,new in FIELD_EDITS:
        for cue in new.get("words",[]): assert cue in new["en"],(paths,cue)
        for path in paths:
            rec=data
            for k in path: rec=rec[k]
            if rec["en"]==old_en:
                for f,v in new.items():
                    if rec.get(f)!=v: rec[f]=v; changes.append(("/".join(path),f))
            elif rec["en"]==new["en"]:
                # Integrator structure-mask fold (de18 conclusion
                # masked learning -> feedback): set-to-value on
                # already-rewritten records, idempotent.
                for f,v in new.items():
                    if rec.get(f)!=v: rec[f]=v; changes.append(("/".join(path),f))
            else: unmatched.append(f"{'/'.join(path)}: {rec['en']!r}")
    for pid,stance,body,route,old,new in LABEL_EDITS:
        labs=data[pid]["stances"][stance]["route_labels"][body]
        if labs.get(route)==old: labs[route]=new; changes.append((f"{pid}/{stance}/{body}/{route}","label"))
        elif labs.get(route)!=new: unmatched.append(f"{pid} label {stance}/{body}/{route}: {labs.get(route)!r}")
    for pid,en,old_cue,new_cue in CUE_EDITS:
        assert new_cue in en; matched=already=0
        for path,r in records(data,pid):
            if r["en"]!=en: continue
            if old_cue in r["words"]:
                matched+=1; words=[]
                for w in r["words"]:
                    if w==old_cue:
                        if new_cue not in words: words.append(new_cue)
                    elif w==new_cue or w in new_cue: subset_dropped+=1
                    else: words.append(w)
                r["words"]=words; changes.append((path,"words"))
            elif new_cue in r["words"]: already+=1
        if not matched and not already: unmatched.append(f"{pid} cue {old_cue!r}")
    touched={c[0] for c in changes}
    for pid in data:
        for path,r in records(data,pid):
            if path in touched:
                for cue in r["words"]: assert cue in r["en"],(path,cue)
    if unmatched: print("UNMATCHED:",*unmatched,sep="\n",file=sys.stderr); return 1
    Path(args.out or args.src).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    from collections import Counter
    print(f"changes={len(changes)} touched_paths={len(touched)} subset_dropped={subset_dropped}")
    print(Counter(f for _,f in changes)); return 0
if __name__=="__main__": sys.exit(main())
