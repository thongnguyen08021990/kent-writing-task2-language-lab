#!/usr/bin/env python3
"""Round 41 HAND-EDIT fixer - source 2025 only (2025.json), base 024cf88.
Owner: "Xac nhan, cu xu ly repo Language Lab tiep di". Rules only scanned
candidates (scratch ~/workspace/.r41h25/scan.txt); every final string is
hand-written per record, keyed by exact path + exact old EN/VI/cue/label.
Idempotent: rerun = 0 changes. No commit/overlay/JS edits here.

BLOCKING A (round35 sample, verified in data):
1 de34 completely_agree body1 topic (x3 routes) narrowed the claim to
  "more effective long-term solution / some root causes" (= largely).
  Topic now states the full proposition vs imprisonment, no condition.
2 de41 integrated was view_b_stronger hierarchy (education core/central,
  entertainment serves learning). Integrated now co-equal purposes judged
  by both enjoyment and learning, split by gallery/audience: intro2,
  conclusion, synthesis x2, body1 s2 x2, body2 primary s3.
3 de64 view_b_stronger redefined "anyone in great need, regardless of
  where they live" as most-urgent/humanitarian crises. Restored scope in
  intro2, body2 topic x2, conclusion, body2 s2 x2/s4, plus the same
  redefined B-proposition copies in view_a intro2/body1 topic x2 and
  integrated body2 topic x2.
4 de77 largely_agree ~= largely_disagree (government leads rules/
  infrastructure + private supply). Largely_agree now: only government
  action solves it; firms build solely as commissioned delivery agents
  inside a government programme that sets numbers, price and allocation,
  and uncommissioned market building does not solve the shortage.
  Largely_disagree (private/community as necessary independent suppliers
  of most homes) unchanged. Intro2/conclusion/body1 s1-s2 x3 routes,
  primary s3-s5, alt-route s3-s5 subordinated, body2 topic x3, label.
5 de83 largely_agree widened "some people say they are not influenced"
  to "people", with subgroup evidence (clear budgets/criteria).
  Restored quantifier: those people are largely right about their own
  decisions; body2 evidence generalised to ordinary comparison of need,
  price and quality. Intro2/conclusion/body2 topic x3/primary s2,s4,cons.
6+7 de89 view_a_stronger was conditional (long-term / heavily populated
  / if services frequent) ~= integrated. Now unconditional stronger:
  spend more on public transport as the best way to cut congestion
  overall; road building secondary. Intro2 (VI firmly restored:
  "tin chac"), conclusion, body2 topic x2, primary s3, label, plus the
  redefined A-proposition copies in view_b/integrated body1 topic x2.
E de20 cue "will interpret a decision" dropped "as arbitrary" ->
  "interpret a decision as arbitrary" (3 copies, source-owned words).

CORPUS SCANS (scan.py, hand-read every candidate):
- VI degree drop intro2/conclusion/topic: 12 rows. True: de54 view_a
  intro2 firmly, de81 both stronger intro2 firmly (VI-only fixes below),
  de89 above. Others carry degree in VI (kien quyet/chu yeu/nhin chung/
  gan nhu) - left.
- Conditional intro2/conclusion: 35 rows, mostly concessions, mechanism
  conditions or integrated-by-design. True same-class: de56
  completely_agree "when funding is genuinely scarce" escape hatch vs
  largely_agree exceptions -> unconditional only-for-science (intro2,
  conclusion, body1 topic x5 routes, body2 primary s3/s4, label).
- Scope narrowing topic/intro/conclusion: 55 rows, mostly scope stated
  in the question itself. True: de95 largely_agree "only in the narrow
  sense" trivialised the claim toward largely_disagree -> largely agree
  diet/exercise are not essential, genetics/care dominate (intro2,
  conclusion, body2 topic x2, primary s4). de13 capped share is a
  genuine largely qualifier, distinct from disagree - left.
- Subgroup evidence body s1/s2: 19 rows; only de83 above is subgroup
  evidence under a general claim; rest are mechanism/example subgroups.

OVERLAY SYNC NOTES (integrator): mirror every changed en/vi/idea/words/
structure + labels below to overlay Tab1 stance position, Tab3 chunks/
cues (incl. de20 cue) and Tab4 segments of the same records; Tab1
analysis/pitfall lines for de34/de41/de64/de77/de83/de89/de56/de95 must
not re-state the old conditional/narrowed propositions (education
long-term-only; education-core hierarchy for integrated; most-urgent-
only aid; government-leads-plus-private-supply for largely_agree;
people-uninfluenced; public transport only long-term/dense; science
only when genuinely scarce; narrow-sense diet/exercise).
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def P(pid, stance, *rest): return (pid, "stances", stance) + rest
def E(paths, old, en, vi, idea, words, structure):
    return (paths, old, {"en": en, "vi": vi, "idea": idea, "words": words, "structure": structure})

FIELD_EDITS = [
 # 1 de34 completely topic x3
 E([P("de34","completely_agree","body1",r,"b1s1") for r in ("primary","g7_n16_education_pathways","g7_n16_education_conflict")],
  "Better education is a more effective long-term solution because it addresses some root causes of offending.",
  "Better education is a more effective way to reduce crime than imprisonment because it tackles the causes of offending before offences happen.",
  "Giáo dục tốt hơn là cách giảm tội phạm hiệu quả hơn phạt tù vì nó xử lý các nguyên nhân dẫn đến phạm pháp trước khi hành vi phạm tội xảy ra.",
  "Luận điểm chính: giáo dục tốt hơn giảm tội phạm hiệu quả hơn phạt tù vì xử lý nguyên nhân trước khi phạm pháp xảy ra",
  ["more effective way to reduce crime than imprisonment","tackles the causes of offending"],
  "Better education is a more effective way to reduce crime than imprisonment because it tackles the causes of offending before offences happen."),
 # 2 de41 integrated co-equal
 E([P("de41","integrated","intro","intro2")],
  "Museums should retain education as their core purpose while using engaging displays, storytelling and interactive experiences to make that learning accessible and memorable.",
  "Museums should treat enjoyment and education as co-equal purposes: some galleries should be led by play, storytelling and hands-on entertainment, others by scholarship and heritage, and a visit succeeds when visitors both enjoy themselves and leave understanding more.",
  "Bảo tàng nên coi giải trí và giáo dục là hai mục đích ngang hàng: một số phòng trưng bày nên do vui chơi, kể chuyện và trải nghiệm tương tác dẫn dắt, số khác do học thuật và di sản dẫn dắt, và một chuyến tham quan thành công khi khách vừa thích thú vừa ra về với hiểu biết sâu hơn.",
  "Lập trường của bài: giải trí và giáo dục ngang hàng trong bảo tàng; thành công là vừa thích thú vừa hiểu biết hơn",
  ["co-equal purposes","both enjoy themselves and leave understanding more"],
  "Museums should treat enjoyment and education as co-equal purposes: some galleries should be led by play, storytelling and hands-on entertainment, others by scholarship and heritage, and a visit succeeds when visitors both enjoy themselves and leave understanding more."),
 E([P("de41","integrated","conclusion","conclusion")],
  "Museums serve the public best when education remains central and engaging presentation helps visitors understand and remember what they learn.",
  "Museums serve the public best when neither purpose is merely the other's servant: entertainment-led and education-led spaces sit side by side, and the institution is judged on enjoyment and learning alike.",
  "Bảo tàng phục vụ công chúng tốt nhất khi không mục đích nào chỉ là công cụ của mục đích còn lại: không gian thiên về giải trí và không gian thiên về giáo dục đứng cạnh nhau, và bảo tàng được đánh giá theo cả mức thích thú lẫn mức học hỏi.",
  "Khép lập luận: giải trí và giáo dục ngang hàng, không mục đích nào là công cụ của mục đích kia",
  ["neither purpose is merely the other's servant","judged on enjoyment and learning alike"],
  "Museums serve the public best when neither purpose is merely the other's servant: entertainment-led and education-led spaces sit side by side, and the institution is judged on enjoyment and learning alike."),
 E([P("de41","integrated","body2",r,"b2_synthesis_c") for r in ("primary","g7_n30_de41_integrated_body2_alternative")],
  "Interactive displays are most valuable when they help visitors examine artefacts and understand their historical significance, rather than replacing evidence with entertainment for its own sake.",
  "The two purposes therefore divide the building rather than rank within it: a children's discovery gallery can be judged on delight and curiosity, a research gallery on accuracy and depth, and neither standard should be used to dismiss the other.",
  "Hai mục đích vì vậy phân chia không gian bảo tàng thay vì xếp hạng trong đó: phòng khám phá cho trẻ em có thể được đánh giá theo niềm vui và sự tò mò, phòng nghiên cứu theo độ chính xác và chiều sâu, và không tiêu chuẩn nào nên dùng để phủ nhận tiêu chuẩn còn lại.",
  "Tổng hợp: hai mục đích phân chia không gian, mỗi không gian một tiêu chuẩn, không xếp hạng",
  ["divide the building rather than rank within it","neither standard should be used to dismiss the other"],
  "The two purposes therefore divide the building rather than rank within it: a children's discovery gallery can be judged on delight and curiosity, a research gallery on accuracy and depth, and neither standard should be used to dismiss the other."),
 E([P("de41","integrated","body1",r,"b1s2") for r in ("primary","g7_n30_de41_integrated_body1_alternative")],
  "Interactive exhibits, multimedia displays, and hands-on activities can make learning more enjoyable and memorable for visitors of all ages.",
  "Interactive exhibits, multimedia displays, and hands-on activities give visitors pleasure in their own right, quite apart from anything they happen to learn.",
  "Triển lãm tương tác, màn hình đa phương tiện và hoạt động thực hành mang lại niềm vui tự thân cho khách tham quan, tách biệt với bất cứ điều gì họ tình cờ học được.",
  "Lý do trực tiếp: trải nghiệm tương tác mang lại niềm vui tự thân, không chỉ phục vụ việc học",
  ["pleasure in their own right"],
  "Interactive exhibits, multimedia displays, and hands-on activities give visitors pleasure in their own right, quite apart from anything they happen to learn."),
 E([P("de41","integrated","body2","primary","b2s3")],
  "By providing structured educational programmes, exhibitions, and curated narratives, museums help visitors develop critical understanding rather than mere amusement.",
  "By providing structured educational programmes, exhibitions, and curated narratives, museums develop critical understanding as a good in itself, alongside the pleasure other galleries provide.",
  "Bằng cách cung cấp chương trình giáo dục có cấu trúc, triển lãm và câu chuyện được tuyển chọn, bảo tàng phát triển hiểu biết phê phán như một giá trị tự thân, bên cạnh niềm vui mà các phòng trưng bày khác mang lại.",
  "Cơ chế: hiểu biết phê phán là giá trị tự thân, bên cạnh niềm vui ở phòng khác",
  ["critical understanding as a good in itself"],
  "By providing structured educational programmes, exhibitions, and curated narratives, museums develop critical understanding as a good in itself, alongside the pleasure other galleries provide."),
 # 3 de64 restore anyone in great need
 E([P("de64","view_b_stronger","intro","intro2")],
  "While some argue that charities should help only people in their own country, addressing the pressing needs of their own community rather than sending aid abroad, I firmly believe that charity organisations should extend aid wherever it is most urgently needed, as humanitarian crises cannot be limited by national borders.",
  "While some argue that charities should help only people in their own country, I firmly believe they should provide aid to anyone in great need, regardless of where that person lives, because severe need does not lose its claim at a border.",
  "Dù một số người cho rằng tổ chức từ thiện chỉ nên giúp người trong nước mình, tôi tin chắc họ nên viện trợ cho bất kỳ ai thực sự cần, bất kể người đó sống ở đâu, vì nhu cầu nghiêm trọng không mất quyền được giúp khi qua biên giới.",
  "Lập trường của bài: tin chắc viện trợ cho bất kỳ ai thực sự cần, bất kể sống ở đâu",
  ["anyone in great need","regardless of where that person lives"],
  "While some argue that charities should help only people in their own country, I firmly believe they should provide aid to anyone in great need, regardless of where that person lives, because severe need does not lose its claim at a border."),
 E([P("de64","view_b_stronger","body2",r,"b2s1") for r in ("primary","g7_n26_de64_view_b_stronger_body2_alternative")],
  "I believe that charity organisations should extend aid wherever it is most urgently needed, as humanitarian crises cannot be limited by national borders.",
  "I believe charitable organisations should provide aid to anyone in great need, regardless of where they live.",
  "Tôi tin tổ chức từ thiện nên viện trợ cho bất kỳ ai thực sự cần, bất kể họ sống ở đâu.",
  "Luận điểm chính: viện trợ cho bất kỳ ai thực sự cần, bất kể sống ở đâu",
  ["anyone in great need","regardless of where they live"],
  "I believe charitable organisations should provide aid to anyone in great need, regardless of where they live."),
 E([P("de64","view_b_stronger","conclusion","conclusion")],
  "On balance, charities should extend aid wherever human suffering is most severe, as humanitarian values transcend national borders, even though domestic charity is understandable.",
  "On balance, charities should aid anyone in great need, at home or abroad, because the strength of a person's need, not their address, is what gives them a claim on help.",
  "Xét tổng thể, tổ chức từ thiện nên giúp bất kỳ ai thực sự cần, trong nước hay ở nước ngoài, vì mức độ nhu cầu của một người, chứ không phải địa chỉ của họ, mới tạo quyền được giúp đỡ.",
  "Khép lập luận: giúp bất kỳ ai thực sự cần; nhu cầu, không phải địa chỉ, tạo quyền được giúp",
  ["anyone in great need","not their address"],
  "On balance, charities should aid anyone in great need, at home or abroad, because the strength of a person's need, not their address, is what gives them a claim on help."),
 E([P("de64","view_b_stronger","body2",r,"b2s2") for r in ("primary","g7_n26_de64_view_b_stronger_body2_alternative")],
  "People in war zones, famine-stricken regions, and disaster areas often face far more severe suffering than those in developed countries.",
  "Great need takes many forms - war and famine, but also chronic poverty, untreated disease and homelessness - and none of them stops mattering because it occurs abroad.",
  "Nhu cầu lớn có nhiều dạng - chiến tranh và nạn đói, nhưng cũng cả nghèo đói kéo dài, bệnh không được điều trị và vô gia cư - và không dạng nào mất ý nghĩa chỉ vì xảy ra ở nước ngoài.",
  "Lý do trực tiếp: nhu cầu lớn nhiều dạng, kể cả nghèo đói và bệnh tật kéo dài, ở đâu cũng quan trọng",
  ["Great need takes many forms","none of them stops mattering because it occurs abroad"],
  "Great need takes many forms - war and famine, but also chronic poverty, untreated disease and homelessness - and none of them stops mattering because it occurs abroad."),
 E([P("de64","view_b_stronger","body2","primary","b2s4")],
  "Global charities can address the most urgent crises, prevent mass suffering, and promote long-term international stability.",
  "Charities that follow need across borders can relieve severe suffering wherever it is found and treat a stranger's hunger or illness as seriously as a neighbour's.",
  "Tổ chức từ thiện đi theo nhu cầu qua biên giới có thể giảm đau khổ nghiêm trọng ở bất cứ nơi nào nó xuất hiện và coi cơn đói hay bệnh tật của người lạ nghiêm túc như của người hàng xóm.",
  "Hệ quả: đi theo nhu cầu qua biên giới, coi người lạ như hàng xóm",
  ["follow need across borders","as seriously as a neighbour's"],
  "Charities that follow need across borders can relieve severe suffering wherever it is found and treat a stranger's hunger or illness as seriously as a neighbour's."),
 E([P("de64","view_a_stronger","intro","intro2")],
  "While some argue that charities should help wherever need is most urgent regardless of borders, I believe charitable organisations should help only people in their own country, because local knowledge and accountability make that responsibility clearer and support more effective.",
  "While some argue that charities should aid anyone in great need regardless of where they live, I believe charitable organisations should help only people in their own country, because local knowledge and accountability make that responsibility clearer and support more effective.",
  "Dù một số người cho rằng tổ chức từ thiện nên giúp bất kỳ ai thực sự cần bất kể họ sống ở đâu, tôi tin tổ chức từ thiện chỉ nên giúp người trong nước mình, vì hiểu biết địa phương và trách nhiệm giải trình làm trách nhiệm đó rõ hơn và hỗ trợ hiệu quả hơn.",
  "Lập trường của bài: chỉ giúp người trong nước, dù phía kia nói giúp bất kỳ ai thực sự cần",
  ["anyone in great need regardless of where they live","help only people in their own country"],
  "While some argue that charities should aid anyone in great need regardless of where they live, I believe charitable organisations should help only people in their own country, because local knowledge and accountability make that responsibility clearer and support more effective."),
 E([P("de64","view_a_stronger","body1","primary","b1s1"),P("de64","view_a_stronger","body1","g7_n26_de64_view_a_stronger_body1_alternative","b1s1"),
    P("de64","integrated","body2","primary","b2s1"),P("de64","integrated","body2","g7_n30_de64_integrated_body2_alternative","b2s1")],
  "Supporters of aid wherever need is greatest argue that charity organisations should extend aid wherever it is most urgently needed, as humanitarian crises cannot be limited by national borders.",
  "Supporters of aid based on need argue that charitable organisations should provide aid to anyone in great need, regardless of where they live.",
  "Người ủng hộ viện trợ theo nhu cầu cho rằng tổ chức từ thiện nên viện trợ cho bất kỳ ai thực sự cần, bất kể họ sống ở đâu.",
  "Luận điểm chính: viện trợ cho bất kỳ ai thực sự cần, bất kể sống ở đâu",
  ["anyone in great need","regardless of where they live"],
  "Supporters of aid based on need argue that charitable organisations should provide aid to anyone in great need, regardless of where they live."),
 # 4 de77 largely_agree: government alone solves, firms only commissioned agents
 E([P("de77","largely_agree","intro","intro2")],
  "While private firms can build many of the homes, I largely agree that only government action can solve the housing shortage, because only government can set land-use rules, fund infrastructure and require affordable housing across a whole city.",
  "While private firms may physically construct buildings, I largely agree that only government action can solve the housing shortage: government must decide how many homes are built, where, at what price and for whom, and commission firms merely to deliver that programme.",
  "Dù doanh nghiệp tư nhân có thể trực tiếp xây dựng công trình, tôi phần lớn đồng ý rằng chỉ hành động của chính phủ mới giải quyết được thiếu nhà: chính phủ phải quyết định xây bao nhiêu nhà, ở đâu, giá bao nhiêu và cho ai, rồi đặt hàng doanh nghiệp chỉ để thực hiện chương trình đó.",
  "Lập trường của bài: phần lớn đồng ý chỉ chính phủ giải quyết được; doanh nghiệp chỉ là bên được đặt hàng thực hiện",
  ["only government action can solve","commission firms merely to deliver that programme"],
  "While private firms may physically construct buildings, I largely agree that only government action can solve the housing shortage: government must decide how many homes are built, where, at what price and for whom, and commission firms merely to deliver that programme."),
 E([P("de77","largely_agree","conclusion","conclusion")],
  "I largely agree that only government action can solve city housing shortages: private firms may build homes, but without government land, infrastructure and affordability rules their building alone will not solve the shortage.",
  "I largely agree that only government action can solve city housing shortages: firms can be hired to build, but the decision, funding, land and allocation that turn building into a solution are government's alone, and uncommissioned market building leaves the shortage untouched.",
  "Tôi phần lớn đồng ý rằng chỉ hành động của chính phủ mới giải quyết được thiếu nhà đô thị: doanh nghiệp có thể được thuê để xây, nhưng quyết định, nguồn vốn, đất đai và phân bổ biến việc xây dựng thành giải pháp là của riêng chính phủ, còn xây dựng thị trường không được đặt hàng thì không chạm được vào tình trạng thiếu nhà.",
  "Khép lập luận: doanh nghiệp được thuê xây; quyết định, vốn, đất, phân bổ là của riêng chính phủ",
  ["only government action can solve","uncommissioned market building leaves the shortage untouched"],
  "I largely agree that only government action can solve city housing shortages: firms can be hired to build, but the decision, funding, land and allocation that turn building into a solution are government's alone, and uncommissioned market building leaves the shortage untouched."),
 E([P("de77","largely_agree","body1",r,"b1s1") for r in ("primary","g7_n19_77_private_finance","g7_n19_77_conversion")],
  "Admittedly, private investment can make a substantial contribution to new housing supply.",
  "Admittedly, private firms have the construction capacity to build homes quickly when government commissions them to do so.",
  "Phải thừa nhận rằng doanh nghiệp tư nhân có năng lực thi công để xây nhà nhanh khi chính phủ đặt hàng họ làm việc đó.",
  "Luận điểm chính: doanh nghiệp có năng lực thi công khi chính phủ đặt hàng",
  ["when government commissions them"],
  "Admittedly, private firms have the construction capacity to build homes quickly when government commissions them to do so."),
 E([P("de77","largely_agree","body1",r,"b1s2") for r in ("primary","g7_n19_77_private_finance","g7_n19_77_conversion")],
  "Private developers can make substantial supply contributions through finance and delivery capacity, complementing limited public construction budgets.",
  "That capacity, however, is only a delivery tool: left to the market, developers build what is profitable, not the affordable homes a shortage city needs.",
  "Năng lực ấy, tuy nhiên, chỉ là công cụ thực hiện: để thị trường tự quyết, nhà phát triển xây thứ có lãi, không phải nhà giá phải chăng mà thành phố thiếu nhà cần.",
  "Lý do trực tiếp: năng lực tư nhân chỉ là công cụ; thị trường xây thứ có lãi, không phải nhà cần thiết",
  ["only a delivery tool","build what is profitable"],
  "That capacity, however, is only a delivery tool: left to the market, developers build what is profitable, not the affordable homes a shortage city needs."),
 E([P("de77","largely_agree","body1","primary","b1s3")],
  "When tax breaks and streamlined regulations lower development costs, private developers can bring forward projects that public budgets alone would not finance.",
  "Incentives alone therefore change little, because a subsidised developer still chooses the site, the price and the buyer.",
  "Ưu đãi đơn thuần vì vậy thay đổi rất ít, vì nhà phát triển được trợ cấp vẫn tự chọn địa điểm, giá bán và người mua.",
  "Cơ chế: ưu đãi không đổi được quyền chọn địa điểm, giá và người mua của nhà phát triển",
  ["Incentives alone therefore change little"],
  "Incentives alone therefore change little, because a subsidised developer still chooses the site, the price and the buyer."),
 E([P("de77","largely_agree","body1","primary","b1s4")],
  "Private developers can then add housing supply faster than public construction alone, while government incentives can steer new projects towards affordability.",
  "Only when government specifies the number, price and allocation of homes in a binding commission does private building capacity serve the shortage at all.",
  "Chỉ khi chính phủ quy định số lượng, giá và phân bổ nhà ở trong một hợp đồng đặt hàng ràng buộc thì năng lực xây dựng tư nhân mới phục vụ việc giải quyết thiếu nhà.",
  "Hệ quả: chỉ hợp đồng đặt hàng ràng buộc của chính phủ mới hướng năng lực tư nhân vào thiếu nhà",
  ["binding commission"],
  "Only when government specifies the number, price and allocation of homes in a binding commission does private building capacity serve the shortage at all."),
 E([P("de77","largely_agree","body1","primary","b1s5")],
  "For example, a city council could provide land for a new housing estate while a private developer builds the homes, with a share of them reserved as affordable housing.",
  "For example, a council that commissions a fixed number of affordable homes on its own land, at set rents for households on its waiting list, is solving the shortage; the contractor pouring the concrete is not.",
  "Ví dụ, hội đồng đặt hàng một số lượng cố định nhà giá phải chăng trên đất của mình, với tiền thuê ấn định cho các hộ trong danh sách chờ, là đang giải quyết thiếu nhà; nhà thầu đổ bê tông thì không.",
  "Minh họa: hội đồng đặt hàng nhà giá phải chăng mới là bên giải quyết, không phải nhà thầu",
  ["commissions a fixed number of affordable homes","the contractor pouring the concrete is not"],
  "For example, a council that commissions a fixed number of affordable homes on its own land, at set rents for households on its waiting list, is solving the shortage; the contractor pouring the concrete is not."),
 E([P("de77","largely_agree","body1","g7_n19_77_private_finance","b1g7_n19_de77_largely_agree_b1_77_private_finance_s5")],
  "Once occupied, the additional units can relieve some pressure on the local market without requiring the government to construct them.",
  "Such units relieve the shortage only insofar as a government commission has already fixed their number, price and occupants.",
  "Những căn nhà ấy chỉ giảm thiếu nhà trong chừng mực hợp đồng đặt hàng của chính phủ đã ấn định số lượng, giá và người ở.",
  "Hệ quả: nhà tư nhân chỉ giảm thiếu nhà khi chính phủ đã ấn định số lượng, giá, người ở",
  ["government commission has already fixed"],
  "Such units relieve the shortage only insofar as a government commission has already fixed their number, price and occupants."),
 E([P("de77","largely_agree","body1","g7_n19_77_conversion","b1g7_n19_de77_largely_agree_b1_77_conversion_s3")],
  "Private owners can adapt underused property to residential use when renovation is financially feasible and legally permitted.",
  "Private owners can adapt underused property to residential use, but they will do so for the shortage only under a government conversion programme that sets rents and eligibility.",
  "Chủ sở hữu tư nhân có thể chuyển công trình ít sử dụng thành nhà ở, nhưng họ chỉ làm vậy cho mục tiêu giảm thiếu nhà trong một chương trình chuyển đổi của chính phủ ấn định tiền thuê và điều kiện được ở.",
  "Cơ chế: chuyển đổi tư nhân chỉ phục vụ thiếu nhà trong chương trình của chính phủ",
  ["only under a government conversion programme"],
  "Private owners can adapt underused property to residential use, but they will do so for the shortage only under a government conversion programme that sets rents and eligibility."),
 E([P("de77","largely_agree","body2",r,"b2s1") for r in ("primary","g7_n19_77_zoning","g7_n19_77_infrastructure")],
  "More importantly, governments can change land-use rules, invest in infrastructure and fund affordability measures that individual firms cannot establish across an entire city.",
  "More importantly, only government can solve the shortage because only government can assemble land, fund infrastructure, set prices and allocate homes across a whole city, then commission builders to deliver them.",
  "Quan trọng hơn, chỉ chính phủ mới giải quyết được thiếu nhà vì chỉ chính phủ mới có thể gom đất, tài trợ hạ tầng, ấn định giá và phân bổ nhà trên toàn thành phố, rồi đặt hàng nhà thầu thực hiện.",
  "Luận điểm chính: chỉ chính phủ gom đất, tài trợ, ấn định giá, phân bổ và đặt hàng xây dựng",
  ["only government can solve the shortage","commission builders to deliver them"],
  "More importantly, only government can solve the shortage because only government can assemble land, fund infrastructure, set prices and allocate homes across a whole city, then commission builders to deliver them."),
 # 5 de83 restore some-people quantifier + general evidence
 E([P("de83","largely_agree","intro","intro2")],
  "While advertising can make a brand easier to notice, I largely agree that people are not influenced by advertisements when making purchasing decisions, because for most purchases need, price and prior experience, not the advert, determine what is finally bought.",
  "While advertising can make a brand easier to notice, I largely agree with the people who say advertisements do not influence their purchasing decisions, because for most of their purchases need, price and prior experience, not the advert, determine what is finally bought.",
  "Dù quảng cáo có thể khiến một thương hiệu dễ được chú ý hơn, tôi phần lớn đồng ý với những người nói quảng cáo không ảnh hưởng quyết định mua sắm của họ, vì với hầu hết lần mua của họ, nhu cầu, giá cả và kinh nghiệm trước đó, chứ không phải quảng cáo, quyết định món đồ cuối cùng được mua.",
  "Lập trường của bài: phần lớn đồng ý với những người nói quảng cáo không ảnh hưởng quyết định mua của họ",
  ["the people who say advertisements do not influence their purchasing decisions"],
  "While advertising can make a brand easier to notice, I largely agree with the people who say advertisements do not influence their purchasing decisions, because for most of their purchases need, price and prior experience, not the advert, determine what is finally bought."),
 E([P("de83","largely_agree","conclusion","conclusion")],
  "I largely agree that people are not influenced by advertisements when making purchasing decisions: adverts may make brands recognisable, but need, budget and comparison normally decide what is bought.",
  "I largely agree with those who say advertisements do not influence their purchasing decisions: adverts may make brands recognisable, but their own need, budget and comparison normally decide what they buy.",
  "Tôi phần lớn đồng ý với những người nói quảng cáo không ảnh hưởng quyết định mua sắm của họ: quảng cáo có thể khiến thương hiệu dễ nhận ra, nhưng nhu cầu, ngân sách và sự so sánh của chính họ thường quyết định món đồ họ mua.",
  "Khép lập luận: phần lớn đồng ý với những người nói quảng cáo không ảnh hưởng quyết định mua của họ",
  ["those who say advertisements do not influence their purchasing decisions"],
  "I largely agree with those who say advertisements do not influence their purchasing decisions: adverts may make brands recognisable, but their own need, budget and comparison normally decide what they buy."),
 E([P("de83","largely_agree","body2",r,"b2s1") for r in ("primary","g7_n17_ad_budget_1","g7_n17_ad_budget_2")],
  "More importantly, consumers with clear budgets and purchasing criteria can enjoy or dislike advertisements while still choosing according to actual needs.",
  "More importantly, ordinary shopping itself supplies the check: people routinely compare need, price and quality before paying, so enjoying or disliking an advert rarely settles the purchase.",
  "Quan trọng hơn, chính việc mua sắm thông thường tạo ra cơ chế kiểm chứng: mọi người thường xuyên so sánh nhu cầu, giá cả và chất lượng trước khi trả tiền, nên thích hay ghét một quảng cáo hiếm khi quyết định việc mua.",
  "Luận điểm chính: mua sắm thông thường tự kiểm chứng bằng so sánh nhu cầu, giá, chất lượng",
  ["ordinary shopping itself supplies the check","routinely compare need, price and quality"],
  "More importantly, ordinary shopping itself supplies the check: people routinely compare need, price and quality before paying, so enjoying or disliking an advert rarely settles the purchase."),
 E([P("de83","largely_agree","body2","primary","b2s2")],
  "Consumers who decide in advance what they need and how much they can spend have a clear standard against which to judge each product.",
  "A shopper looking at a price tag, a size, a warranty or a bank balance is already judging the product against her own circumstances, not against the advert she saw.",
  "Người mua nhìn vào nhãn giá, kích cỡ, bảo hành hay số dư tài khoản là đã đang đánh giá sản phẩm theo hoàn cảnh của chính mình, không phải theo quảng cáo đã xem.",
  "Lý do trực tiếp: nhãn giá, bảo hành, số dư là tiêu chuẩn của chính người mua",
  ["judging the product against her own circumstances"],
  "A shopper looking at a price tag, a size, a warranty or a bank balance is already judging the product against her own circumstances, not against the advert she saw."),
 E([P("de83","largely_agree","body2","primary","b2s6_de83_largely_agree_body2_primary_cons1")],
  "Shoppers who buy in this way can therefore spend their money on products that genuinely suit them, instead of paying more for a familiar brand.",
  "Shoppers therefore generally spend their money on products that genuinely suit them, instead of paying more for a familiar brand.",
  "Người mua vì vậy thường chi tiền cho những sản phẩm thực sự phù hợp với mình, thay vì trả nhiều hơn cho một thương hiệu quen thuộc.",
  "Hệ quả: người mua thường chi cho sản phẩm phù hợp thay vì thương hiệu quen thuộc",
  ["generally spend their money on products that genuinely suit them"],
  "Shoppers therefore generally spend their money on products that genuinely suit them, instead of paying more for a familiar brand."),
 E([P("de83","largely_agree","body2","primary","b2s4")],
  "Consumers with clear criteria can therefore base a purchase on need and price rather than on the advertisements they enjoyed or disliked.",
  "Most purchases are therefore based on need and price rather than on the advertisements buyers enjoyed or disliked.",
  "Hầu hết lần mua vì vậy dựa trên nhu cầu và giá cả thay vì quảng cáo mà người mua thích hay ghét.",
  "Hệ quả: hầu hết lần mua dựa trên nhu cầu và giá, không phải quảng cáo",
  ["Most purchases are therefore based on need and price"],
  "Most purchases are therefore based on need and price rather than on the advertisements buyers enjoyed or disliked."),
 # 6+7 de89 unconditional stronger + VI firmly
 E([P("de89","view_a_stronger","intro","intro2")],
  "While some argue that expanding road capacity can relieve congestion in areas where existing routes are overloaded, I firmly believe that greater investment in public transport is a more effective long-term strategy for heavily populated cities.",
  "While some argue that building more roads is the best way to reduce traffic congestion, I firmly believe governments should spend more money on public transport, because moving people by bus and rail cuts congestion more effectively than adding road space for cars.",
  "Dù một số người cho rằng xây thêm đường là cách tốt nhất để giảm ùn tắc giao thông, tôi tin chắc chính phủ nên chi nhiều tiền hơn cho giao thông công cộng, vì chở người bằng xe buýt và đường sắt giảm ùn tắc hiệu quả hơn việc thêm không gian đường cho ô tô.",
  "Lập trường của bài: tin chắc nên chi nhiều hơn cho giao thông công cộng, hiệu quả hơn thêm đường cho ô tô",
  ["firmly believe governments should spend more money on public transport","cuts congestion more effectively than adding road space"],
  "While some argue that building more roads is the best way to reduce traffic congestion, I firmly believe governments should spend more money on public transport, because moving people by bus and rail cuts congestion more effectively than adding road space for cars."),
 E([P("de89","view_a_stronger","conclusion","conclusion")],
  "On balance, greater investment in public transport is a more effective long-term strategy for heavily populated cities.",
  "On balance, governments should spend more money on public transport: it is the best way to reduce traffic congestion, and road building should remain the secondary option.",
  "Xét tổng thể, chính phủ nên chi nhiều tiền hơn cho giao thông công cộng: đó là cách tốt nhất để giảm ùn tắc giao thông, còn xây đường nên là lựa chọn thứ yếu.",
  "Khép lập luận: chi nhiều hơn cho giao thông công cộng là cách tốt nhất giảm ùn tắc; xây đường thứ yếu",
  ["spend more money on public transport","best way to reduce traffic congestion","secondary option"],
  "On balance, governments should spend more money on public transport: it is the best way to reduce traffic congestion, and road building should remain the secondary option."),
 E([P("de89","view_a_stronger","body2",r,"b2s1") for r in ("primary","g7_n27_de89_view_a_stronger_body2_alternative")],
  "I believe governments should spend more money on public transport because greater investment in it is a more effective long-term strategy for heavily populated cities.",
  "I believe governments should spend more money on public transport because it is the best way to reduce traffic congestion.",
  "Tôi tin chính phủ nên chi nhiều tiền hơn cho giao thông công cộng vì đó là cách tốt nhất để giảm ùn tắc giao thông.",
  "Luận điểm chính: chi nhiều hơn cho giao thông công cộng là cách tốt nhất giảm ùn tắc",
  ["spend more money on public transport","best way to reduce traffic congestion"],
  "I believe governments should spend more money on public transport because it is the best way to reduce traffic congestion."),
 E([P("de89","view_a_stronger","body2","primary","b2s3")],
  "If services are frequent, reliable, and affordable, commuters have a realistic alternative to driving during peak periods.",
  "Extra spending buys exactly what makes that alternative real: frequent, reliable and affordable services that commuters can use instead of driving at peak times.",
  "Chi tiêu thêm mua đúng thứ làm lựa chọn thay thế ấy thành hiện thực: dịch vụ thường xuyên, đáng tin cậy và giá phải chăng mà người đi làm có thể dùng thay cho lái xe vào giờ cao điểm.",
  "Cơ chế: chi thêm tạo dịch vụ thường xuyên, đáng tin cậy, giá phải chăng thay cho lái xe",
  ["Extra spending buys exactly what makes that alternative real"],
  "Extra spending buys exactly what makes that alternative real: frequent, reliable and affordable services that commuters can use instead of driving at peak times."),
 E([P("de89","view_b_stronger","body1","primary","b1s1"),P("de89","view_b_stronger","body1","g7_n27_de89_view_b_stronger_body1_alternative","b1s1"),
    P("de89","integrated","body1","primary","b1s1"),P("de89","integrated","body1","g7_n30_de89_integrated_body1_alternative","b1s1")],
  "Supporters of spending more money on public transport argue that governments should spend more on it because greater investment is a more effective long-term strategy for heavily populated cities.",
  "Supporters of spending more money on public transport argue that governments should spend more on it because it is the best way to reduce traffic congestion.",
  "Người ủng hộ chi nhiều tiền hơn cho giao thông công cộng cho rằng chính phủ nên chi nhiều hơn cho lĩnh vực này vì đó là cách tốt nhất để giảm ùn tắc giao thông.",
  "Luận điểm chính: chi nhiều hơn cho giao thông công cộng là cách tốt nhất giảm ùn tắc",
  ["spending more money on public transport","best way to reduce traffic congestion"],
  "Supporters of spending more money on public transport argue that governments should spend more on it because it is the best way to reduce traffic congestion."),
 # scan: de56 completely unconditional
 E([P("de56","completely_agree","intro","intro2")],
  "I completely agree that, when government research funding is genuinely scarce, it should be reserved for scientific research because science produces large public benefits and addresses urgent problems that private markets may underfund.",
  "I completely agree that government financial support for postgraduate research should be provided only for scientific research, because science produces large public benefits and addresses urgent problems that private markets may underfund.",
  "Tôi hoàn toàn đồng ý rằng hỗ trợ tài chính của chính phủ cho nghiên cứu sau đại học chỉ nên dành cho nghiên cứu khoa học, vì khoa học tạo lợi ích công lớn và giải quyết những vấn đề cấp bách mà thị trường tư nhân có thể không đầu tư đủ.",
  "Lập trường của bài: hoàn toàn đồng ý hỗ trợ nhà nước chỉ dành cho nghiên cứu khoa học",
  ["completely agree","only for scientific research"],
  "I completely agree that government financial support for postgraduate research should be provided only for scientific research, because science produces large public benefits and addresses urgent problems that private markets may underfund."),
 E([P("de56","completely_agree","conclusion","conclusion")],
  "When public research funds are genuinely scarce, I would reserve them for science because of its large public benefits and expensive work that private markets may underfund. I completely agree that when government research funding is genuinely scarce, it should be reserved for scientific research.",
  "I completely agree that government support should be provided only for scientific research, because of its large public benefits and expensive work that private markets may underfund; other subjects must find their funding elsewhere.",
  "Tôi hoàn toàn đồng ý rằng hỗ trợ của chính phủ chỉ nên dành cho nghiên cứu khoa học, vì lợi ích công lớn của nó và những công trình tốn kém mà thị trường tư nhân có thể không đầu tư đủ; các ngành khác phải tìm nguồn tài trợ ở nơi khác.",
  "Khép lập luận: hoàn toàn đồng ý hỗ trợ nhà nước chỉ cho khoa học; ngành khác tìm nguồn khác",
  ["completely agree","only for scientific research","find their funding elsewhere"],
  "I completely agree that government support should be provided only for scientific research, because of its large public benefits and expensive work that private markets may underfund; other subjects must find their funding elsewhere."),
 E([P("de56","completely_agree","body1",r,"b1s1") for r in ("primary","g7_full_development","g7_full_scalable_public_use","g7_b8_clinical_trials","g7_b8_energy_resilience")],
  "When government research funding is genuinely scarce, support should be provided only for scientific research because it produces direct and measurable benefits in urgent areas such as disease treatment and energy.",
  "Government support should be provided only for scientific research because it produces direct and measurable benefits in urgent areas such as disease treatment and energy.",
  "Hỗ trợ của chính phủ chỉ nên dành cho nghiên cứu khoa học vì nó tạo lợi ích trực tiếp và đo lường được trong những lĩnh vực cấp bách như điều trị bệnh và năng lượng.",
  "Luận điểm chính: hỗ trợ nhà nước chỉ cho khoa học vì lợi ích trực tiếp, đo lường được",
  ["only for scientific research","direct and measurable benefits"],
  "Government support should be provided only for scientific research because it produces direct and measurable benefits in urgent areas such as disease treatment and energy."),
 E([P("de56","completely_agree","body2","primary","b2s3")],
  "Other disciplines remain valuable, but many can also receive support from universities, charities, cultural institutions or private foundations when state budgets are extremely constrained.",
  "Other disciplines remain valuable, but they should receive their support from universities, charities, cultural institutions or private foundations, not from government.",
  "Các ngành khác vẫn có giá trị, nhưng chúng nên nhận hỗ trợ từ đại học, tổ chức từ thiện, thiết chế văn hóa hoặc quỹ tư nhân, không phải từ chính phủ.",
  "Cơ chế: ngành khác nhận hỗ trợ ngoài nhà nước, không phải từ chính phủ",
  ["not from government"],
  "Other disciplines remain valuable, but they should receive their support from universities, charities, cultural institutions or private foundations, not from government."),
 E([P("de56","completely_agree","body2","primary","b2s4")],
  "Under a strict scarcity condition, directing government funds to scientific research can therefore produce the greatest immediate public return from limited resources.",
  "Directing every government research grant to scientific research therefore produces the greatest public return from limited resources, with no exceptions for less useful subjects.",
  "Hướng mọi khoản tài trợ nghiên cứu của chính phủ vào nghiên cứu khoa học vì vậy tạo lợi ích công lớn nhất từ nguồn lực hạn chế, không có ngoại lệ cho các ngành ít hữu ích hơn.",
  "Hệ quả: mọi tài trợ nhà nước cho khoa học, không ngoại lệ",
  ["every government research grant","no exceptions"],
  "Directing every government research grant to scientific research therefore produces the greatest public return from limited resources, with no exceptions for less useful subjects."),
 # scan: de95 largely agree not narrow-sense
 E([P("de95","largely_agree","intro","intro2")],
  "While I acknowledge that healthy eating and exercise improve the chances of good health, I largely agree with the claim only in the narrow sense that they are not absolute prerequisites determining every individual's lifespan; genetics, circumstances and medical care also matter.",
  "While I acknowledge that healthy eating and exercise improve the chances of good health, I largely agree that they are not essential for a long and healthy life, because genetics, circumstances and medical care matter more to how long and how well a person lives.",
  "Dù thừa nhận ăn uống lành mạnh và vận động cải thiện cơ hội có sức khỏe tốt, tôi phần lớn đồng ý rằng chúng không thiết yếu cho một cuộc sống dài và khỏe mạnh, vì di truyền, hoàn cảnh và chăm sóc y tế quan trọng hơn đối với việc một người sống bao lâu và khỏe đến mức nào.",
  "Lập trường của bài: phần lớn đồng ý ăn uống, vận động không thiết yếu; di truyền, hoàn cảnh, y tế quan trọng hơn",
  ["largely agree that they are not essential","matter more"],
  "While I acknowledge that healthy eating and exercise improve the chances of good health, I largely agree that they are not essential for a long and healthy life, because genetics, circumstances and medical care matter more to how long and how well a person lives."),
 E([P("de95","largely_agree","conclusion","conclusion")],
  "I largely agree only in the narrow sense that diet and exercise are not absolute prerequisites determining every person's lifespan; this does not make them unimportant or provide a reason to dismiss their health benefits.",
  "I largely agree that a healthy diet and regular exercise are not essential for a long and healthy life: they improve the odds, but genetics, circumstances and medical care are what mainly decide the outcome.",
  "Tôi phần lớn đồng ý rằng chế độ ăn lành mạnh và vận động thường xuyên không thiết yếu cho một cuộc sống dài và khỏe mạnh: chúng cải thiện xác suất, nhưng di truyền, hoàn cảnh và chăm sóc y tế mới là yếu tố chính quyết định kết quả.",
  "Khép lập luận: phần lớn đồng ý không thiết yếu; di truyền, hoàn cảnh, y tế quyết định chính",
  ["largely agree","not essential for a long and healthy life","mainly decide the outcome"],
  "I largely agree that a healthy diet and regular exercise are not essential for a long and healthy life: they improve the odds, but genetics, circumstances and medical care are what mainly decide the outcome."),
 E([P("de95","largely_agree","body2",r,"b2s1") for r in ("primary","g7_n28_de95_largely_agree_body2_alternative")],
  "More importantly, lifespan also depends on genetics, living conditions and access to medical care, so it cannot be inferred from diet and exercise alone.",
  "More importantly, how long and how well a person lives depends mainly on genetics, living conditions and access to medical care, which is why diet and exercise, however helpful, are not essential.",
  "Quan trọng hơn, một người sống bao lâu và khỏe đến mức nào phụ thuộc chủ yếu vào di truyền, điều kiện sống và khả năng tiếp cận chăm sóc y tế, vì vậy ăn uống và vận động, dù hữu ích, không thiết yếu.",
  "Luận điểm chính: tuổi thọ phụ thuộc chủ yếu di truyền, điều kiện sống, y tế nên ăn uống, vận động không thiết yếu",
  ["depends mainly on genetics","not essential"],
  "More importantly, how long and how well a person lives depends mainly on genetics, living conditions and access to medical care, which is why diet and exercise, however helpful, are not essential."),
 E([P("de95","largely_agree","body2","primary","b2s4")],
  "Healthy habits therefore cannot guarantee any one person's lifespan, but they can still improve the chances of good health across a population.",
  "Healthy habits therefore improve the chances of good health, but a person can still live long and well without them, so they are beneficial rather than essential.",
  "Thói quen lành mạnh vì vậy cải thiện cơ hội có sức khỏe tốt, nhưng một người vẫn có thể sống lâu và khỏe mà không có chúng, nên chúng có lợi chứ không thiết yếu.",
  "Hệ quả: thói quen có lợi chứ không thiết yếu",
  ["beneficial rather than essential"],
  "Healthy habits therefore improve the chances of good health, but a person can still live long and well without them, so they are beneficial rather than essential."),
]
# VI-only degree restorations: (path, old_vi, new_vi)
VI_EDITS = [
 (P("de54","view_a_stronger","intro","intro2"),
  "Dù một số người cho rằng tiếp xúc toàn cầu tăng lên đe dọa truyền thống riêng và đẩy nhanh sự mai một bản sắc quốc gia, tôi tin giao lưu thương mại và văn hóa nhìn chung tích cực vì làm phong phú xã hội và tạo cơ hội mới.",
  "Dù một số người cho rằng tiếp xúc toàn cầu tăng lên đe dọa truyền thống riêng và đẩy nhanh sự mai một bản sắc quốc gia, tôi tin chắc giao lưu thương mại và văn hóa nhìn chung tích cực vì làm phong phú xã hội và tạo cơ hội mới."),
 (P("de81","view_a_stronger","intro","intro2"),
  "Dù một số người cho rằng đánh thuế sản phẩm không lành mạnh hiệu quả và bền vững tài chính hơn, tôi tin giảm giá rau quả là cách trực tiếp nhất để giúp người tiêu dùng lựa chọn thực phẩm lành mạnh hơn.",
  "Dù một số người cho rằng đánh thuế sản phẩm không lành mạnh hiệu quả và bền vững tài chính hơn, tôi tin chắc giảm giá rau quả là cách trực tiếp nhất để giúp người tiêu dùng lựa chọn thực phẩm lành mạnh hơn."),
 (P("de81","view_b_stronger","intro","intro2"),
  "Dù một số người cho rằng giảm giá rau quả là cách trực tiếp nhất để khuyến khích ăn lành mạnh, tôi tin thuế có mục tiêu lên sản phẩm không lành mạnh hiệu quả và bền vững tài chính hơn để cải thiện dinh dưỡng cộng đồng.",
  "Dù một số người cho rằng giảm giá rau quả là cách trực tiếp nhất để khuyến khích ăn lành mạnh, tôi tin chắc thuế có mục tiêu lên sản phẩm không lành mạnh hiệu quả và bền vững tài chính hơn để cải thiện dinh dưỡng cộng đồng."),
]
LABEL_EDITS = [
 ("de77","largely_agree","body1","primary",
  "Chính — ưu đãi hạ chi phí giúp nhà phát triển tư nhân triển khai thêm nhà ở mới",
  "Chính — ưu đãi đơn thuần không giải quyết thiếu nhà; chỉ đặt hàng ràng buộc của chính phủ mới hướng năng lực tư nhân vào nhà giá phải chăng"),
 ("de89","view_a_stronger","body2","primary",
  "Chính — đáng tin cậy và có giá phải chăng, người đi làm có lựa chọn thực tế thay cho lái xe vào giờ cao điểm",
  "Chính — chi thêm tạo dịch vụ thường xuyên, đáng tin cậy, giá phải chăng thay cho lái xe giờ cao điểm"),
 ("de56","completely_agree","body2","primary",
  "Chính — các ngành khác vẫn có giá trị, nhưng nhiều ngành cũng có thể nhận hỗ trợ từ đại học, tổ chức từ thiện, thiết chế văn hóa hoặc quỹ tư nhân khi ngân sách nhà nước cực kỳ hạn chế",
  "Chính — các ngành khác vẫn có giá trị nhưng nhận hỗ trợ ngoài nhà nước; mọi tài trợ chính phủ cho khoa học, không ngoại lệ"),
]
CUE_EDITS = [
 ("de20","Addressing those barriers makes changes more workable and reduces the likelihood that staff will interpret a decision as arbitrary.",
  "will interpret a decision","interpret a decision as arbitrary"),
]
# Integrator supplementary (round 41): hand-masked structures
# for the 43 unique rewritten sentences whose FIELD_EDITS
# structure was the EN verbatim (69 records); content heads
# masked per record, function frame kept.  Keyed by exact EN.
STRUCT_EDITS = {
 'Better education is a more effective way to reduce crime than imprisonment because it tackles the causes of offending before offences happen.':
  'Better [nội dung] is a more effective [nội dung] to reduce [nội dung] than imprisonment because it tackles the causes of offending before offences happen.',
 'Interactive exhibits, multimedia displays, and hands-on activities give visitors pleasure in their own right, quite apart from anything they happen to learn.':
  'Interactive exhibits, multimedia displays, and hands-on activities give [nội dung] pleasure in their own right, quite apart from anything they happen to learn.',
 'By providing structured educational programmes, exhibitions, and curated narratives, museums develop critical understanding as a good in itself, alongside the pleasure other galleries provide.':
  'By providing structured educational [nội dung], exhibitions, and curated narratives, museums develop critical understanding as a good in itself, alongside the [nội dung] other galleries provide.',
 "The two purposes therefore divide the building rather than rank within it: a children's discovery gallery can be judged on delight and curiosity, a research gallery on accuracy and depth, and neither standard should be used to dismiss the other.":
  "The two [nội dung] therefore divide the building rather than rank within it: a children's discovery gallery can be judged on delight and curiosity, a research gallery on accuracy and depth, and neither [nội dung] should be used to dismiss the other.",
 'Museums should treat enjoyment and education as co-equal purposes: some galleries should be led by play, storytelling and hands-on entertainment, others by scholarship and heritage, and a visit succeeds when visitors both enjoy themselves and leave understanding more.':
  'Museums should treat [nội dung] and [nội dung] as co-equal purposes: some galleries should be led by play, storytelling and hands-on entertainment, others by scholarship and heritage, and a visit succeeds when visitors both enjoy themselves and leave understanding more.',
 "Museums serve the public best when neither purpose is merely the other's servant: entertainment-led and education-led spaces sit side by side, and the institution is judged on enjoyment and learning alike.":
  "Museums serve the public best when neither [nội dung] is merely the other's servant: entertainment-led and education-led spaces sit side by side, and the institution is judged on [nội dung] and learning alike.",
 'Government support should be provided only for scientific research because it produces direct and measurable benefits in urgent areas such as disease treatment and energy.':
  'Government support should be provided only for scientific [nội dung] because it produces direct and measurable [nội dung] in urgent areas such as disease treatment and energy.',
 'Other disciplines remain valuable, but they should receive their support from universities, charities, cultural institutions or private foundations, not from government.':
  'Other [nội dung] remain valuable, but they should receive their support from universities, charities, cultural institutions or private foundations, not from government.',
 'Directing every government research grant to scientific research therefore produces the greatest public return from limited resources, with no exceptions for less useful subjects.':
  'Directing every government research grant to scientific [nội dung] therefore produces the greatest public [nội dung] from limited resources, with no exceptions for less useful subjects.',
 'I completely agree that government financial support for postgraduate research should be provided only for scientific research, because science produces large public benefits and addresses urgent problems that private markets may underfund.':
  'I completely agree that government financial support for postgraduate [nội dung] should be provided only for scientific [nội dung], because science produces large public benefits and addresses urgent problems that private markets may underfund.',
 'I completely agree that government support should be provided only for scientific research, because of its large public benefits and expensive work that private markets may underfund; other subjects must find their funding elsewhere.':
  'I completely agree that government [nội dung] should be provided only for scientific [nội dung], because of its large public benefits and expensive work that private markets may underfund; other subjects must find their funding elsewhere.',
 'Supporters of aid based on need argue that charitable organisations should provide aid to anyone in great need, regardless of where they live.':
  'Supporters of aid based on need argue that charitable organisations should provide [nội dung] to anyone in great need, regardless of where they live.',
 'While some argue that charities should aid anyone in great need regardless of where they live, I believe charitable organisations should help only people in their own country, because local knowledge and accountability make that responsibility clearer and support more effective.':
  'While some argue that charities should aid [nội dung] in great need regardless of where they live, I believe charitable organisations should help only people in their own country, because local knowledge and accountability make that responsibility clearer and support more effective.',
 'I believe charitable organisations should provide aid to anyone in great need, regardless of where they live.':
  'I believe charitable organisations should provide [nội dung] to anyone in great need, regardless of where they live.',
 'Great need takes many forms - war and famine, but also chronic poverty, untreated disease and homelessness - and none of them stops mattering because it occurs abroad.':
  'Great need takes many [nội dung] - war and famine, but also chronic poverty, untreated disease and homelessness - and none of them stops mattering because it occurs abroad.',
 "Charities that follow need across borders can relieve severe suffering wherever it is found and treat a stranger's hunger or illness as seriously as a neighbour's.":
  "Charities that follow need across [nội dung] can relieve severe suffering wherever it is found and treat a stranger's hunger or illness as seriously as a neighbour's.",
 'While some argue that charities should help only people in their own country, I firmly believe they should provide aid to anyone in great need, regardless of where that person lives, because severe need does not lose its claim at a border.':
  'While some argue that charities should help only people in their own country, I firmly believe they should provide [nội dung] to anyone in great need, regardless of where that person lives, because severe need does not lose its claim at a border.',
 "On balance, charities should aid anyone in great need, at home or abroad, because the strength of a person's need, not their address, is what gives them a claim on help.":
  "On balance, charities should aid [nội dung] in great need, at home or abroad, because the strength of a person's need, not their address, is what gives them a claim on help.",
 'Admittedly, private firms have the construction capacity to build homes quickly when government commissions them to do so.':
  'Admittedly, private firms have the construction [nội dung] to build homes quickly when government commissions them to do so.',
 'That capacity, however, is only a delivery tool: left to the market, developers build what is profitable, not the affordable homes a shortage city needs.':
  'That capacity, however, is only a delivery [nội dung]: left to the market, developers build what is profitable, not the affordable homes a shortage city needs.',
 'Incentives alone therefore change little, because a subsidised developer still chooses the site, the price and the buyer.':
  'Incentives alone therefore change little, because a subsidised developer still chooses the [nội dung], the price and the buyer.',
 'Only when government specifies the number, price and allocation of homes in a binding commission does private building capacity serve the shortage at all.':
  'Only when government specifies the number, price and allocation of homes in a binding [nội dung] does private building capacity serve the shortage at all.',
 'For example, a council that commissions a fixed number of affordable homes on its own land, at set rents for households on its waiting list, is solving the shortage; the contractor pouring the concrete is not.':
  'For example, a council that commissions a fixed number of affordable homes on its own land, at set rents for households on its waiting list, is solving the [nội dung]; the contractor pouring the concrete is not.',
 'Such units relieve the shortage only insofar as a government commission has already fixed their number, price and occupants.':
  'Such units relieve the [nội dung] only insofar as a government commission has already fixed their number, price and occupants.',
 'Private owners can adapt underused property to residential use, but they will do so for the shortage only under a government conversion programme that sets rents and eligibility.':
  'Private owners can adapt underused property to residential use, but they will do so for the shortage only under a government conversion [nội dung] that sets rents and eligibility.',
 'More importantly, only government can solve the shortage because only government can assemble land, fund infrastructure, set prices and allocate homes across a whole city, then commission builders to deliver them.':
  'More importantly, only government can solve the [nội dung] because only government can assemble land, fund infrastructure, set prices and allocate homes across a whole city, then commission builders to deliver them.',
 'While private firms may physically construct buildings, I largely agree that only government action can solve the housing shortage: government must decide how many homes are built, where, at what price and for whom, and commission firms merely to deliver that programme.':
  'While private firms may physically construct buildings, I largely agree that only government action can solve the housing [nội dung]: government must decide how many homes are built, where, at what price and for whom, and commission firms merely to deliver that programme.',
 "I largely agree that only government action can solve city housing shortages: firms can be hired to build, but the decision, funding, land and allocation that turn building into a solution are government's alone, and uncommissioned market building leaves the shortage untouched.":
  "I largely agree that only government action can solve city housing [nội dung]: firms can be hired to build, but the decision, funding, land and allocation that turn building into a solution are government's alone, and uncommissioned market building leaves the shortage untouched.",
 'More importantly, ordinary shopping itself supplies the check: people routinely compare need, price and quality before paying, so enjoying or disliking an advert rarely settles the purchase.':
  'More importantly, ordinary shopping itself supplies the [nội dung]: people routinely compare need, price and quality before paying, so enjoying or disliking an advert rarely settles the purchase.',
 'A shopper looking at a price tag, a size, a warranty or a bank balance is already judging the product against her own circumstances, not against the advert she saw.':
  'A shopper looking at a price tag, a size, a warranty or a bank balance is already judging the [nội dung] against her own circumstances, not against the advert she saw.',
 'Shoppers therefore generally spend their money on products that genuinely suit them, instead of paying more for a familiar brand.':
  'Shoppers therefore generally spend their money on [nội dung] that genuinely suit them, instead of paying more for a familiar brand.',
 'Most purchases are therefore based on need and price rather than on the advertisements buyers enjoyed or disliked.':
  'Most [nội dung] are therefore based on need and price rather than on the advertisements buyers enjoyed or disliked.',
 'While advertising can make a brand easier to notice, I largely agree with the people who say advertisements do not influence their purchasing decisions, because for most of their purchases need, price and prior experience, not the advert, determine what is finally bought.':
  'While advertising can make a brand easier to notice, I largely agree with the people who say advertisements do not influence their purchasing [nội dung], because for most of their purchases need, price and prior experience, not the advert, determine what is finally bought.',
 'I largely agree with those who say advertisements do not influence their purchasing decisions: adverts may make brands recognisable, but their own need, budget and comparison normally decide what they buy.':
  'I largely agree with those who say advertisements do not influence their purchasing [nội dung]: adverts may make brands recognisable, but their own need, budget and comparison normally decide what they buy.',
 'I believe governments should spend more money on public transport because it is the best way to reduce traffic congestion.':
  'I believe governments should spend more money on public [nội dung] because it is the best way to reduce traffic congestion.',
 'Extra spending buys exactly what makes that alternative real: frequent, reliable and affordable services that commuters can use instead of driving at peak times.':
  'Extra spending buys exactly what makes that alternative real: frequent, reliable and affordable [nội dung] that commuters can use instead of driving at peak times.',
 'While some argue that building more roads is the best way to reduce traffic congestion, I firmly believe governments should spend more money on public transport, because moving people by bus and rail cuts congestion more effectively than adding road space for cars.':
  'While some argue that building more roads is the best way to reduce traffic [nội dung], I firmly believe governments should spend more money on public transport, because moving people by bus and rail cuts congestion more effectively than adding road space for cars.',
 'On balance, governments should spend more money on public transport: it is the best way to reduce traffic congestion, and road building should remain the secondary option.':
  'On balance, governments should spend more money on public [nội dung]: it is the best way to reduce traffic congestion, and road building should remain the secondary option.',
 'Supporters of spending more money on public transport argue that governments should spend more on it because it is the best way to reduce traffic congestion.':
  'Supporters of spending more money on public transport argue that governments should spend more on it because it is the best way to reduce traffic [nội dung].',
 'More importantly, how long and how well a person lives depends mainly on genetics, living conditions and access to medical care, which is why diet and exercise, however helpful, are not essential.':
  'More importantly, how long and how well a person lives depends mainly on [nội dung], living conditions and access to medical care, which is why diet and exercise, however helpful, are not essential.',
 'Healthy habits therefore improve the chances of good health, but a person can still live long and well without them, so they are beneficial rather than essential.':
  'Healthy habits therefore improve the chances of good [nội dung], but a person can still live long and well without them, so they are beneficial rather than essential.',
 'While I acknowledge that healthy eating and exercise improve the chances of good health, I largely agree that they are not essential for a long and healthy life, because genetics, circumstances and medical care matter more to how long and how well a person lives.':
  'While I acknowledge that healthy eating and exercise improve the chances of good health, I largely agree that they are not essential for a long and healthy [nội dung], because genetics, circumstances and medical care matter more to how long and how well a person lives.',
 'I largely agree that a healthy diet and regular exercise are not essential for a long and healthy life: they improve the odds, but genetics, circumstances and medical care are what mainly decide the outcome.':
  'I largely agree that a healthy diet and regular exercise are not essential for a long and healthy [nội dung]: they improve the odds, but genetics, circumstances and medical care are what mainly decide the outcome.',
}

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
            elif rec["en"]!=new["en"]: unmatched.append(f"{'/'.join(path)}: {rec['en']!r}")
    for path,old_vi,new_vi in VI_EDITS:
        rec=data
        for k in path: rec=rec[k]
        if rec.get("vi")==old_vi: rec["vi"]=new_vi; changes.append(("/".join(path),"vi"))
        elif rec.get("vi")!=new_vi: unmatched.append(f"{'/'.join(path)} vi: {rec.get('vi')!r}")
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
    for en, structure in STRUCT_EDITS.items():
        matched=0
        for pid in data:
            for path,r in records(data,pid):
                if r["en"]!=en: continue
                matched+=1
                if r.get("structure")!=structure:
                    r["structure"]=structure; changes.append((path,"structure"))
        if not matched: unmatched.append(f"struct {en!r}")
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
