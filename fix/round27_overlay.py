#!/usr/bin/env python3
"""Round-27 data-overlay fixer.

Owns ONLY academic-v2.json.  Idempotent set-to-value edits; safe to
rerun after the integrator syncs from source.  No source/JS/check/
docs edits, no commit.  IDs preserved.

Scope:
- Tab1 verbatim corpus: paraphrase/question token containment
  (set and multiset) > 0.85.  2025: 24/230 by set containment
  (6 at 1.00: de33 de66 de86 de88 de105 de110), 27 by the union
  of set+multiset; 2026: 20 by set, 21 by union.  All 48 union
  hits are genuinely rewritten (EN/VI/note), preserving the
  proposition, quantifiers, modality, attribution and task scope
  recorded in each prompt's existing note/pitfalls.  The script
  asserts the whole 540-paraphrase corpus is <= 0.85 on both
  metrics after the edits.
- Tab2 minors (round21C): condition overstatements (vocational
  training certificate/system/employer claims, friends = close
  friends, job interviews register/perspective, teaching of
  science = classroom only, discharge limits = liquid only,
  maintain/upkeep POS heading marker so the JS heading reads
  "Tuong phan -- khong thay the" instead of "Gan nghia" for a
  noun paired with a verb); IPA secondary stress (time-limited
  offers, home schooling); POS/gloss (medical care [U], ridicule
  noun-only gloss, avoidable glosses/POS, freedom glosses/POS,
  commercially led research gloss/POS); examples (rental,
  compact areas/urban living, retrain, safeguard(s), social/
  lasting effects, time-limited offers, retain trained staff
  between school terms).
- usage_kind: home schooling / tax break / safeguard are attested
  in slot sentences only in non-exact forms (homeschooling,
  tax breaks, safeguards).  The attestation definition (check.js
  round-23, integrator recomputes) requires the exact term at a
  word boundary, so expansion is correct and NOT relabelled;
  the script reports the exact-form attestation state and leaves
  usage_kind untouched for the integrator's recompute.
- Titles: none edited here.  Prompt titles live in overlay
  prompts[].title and source 2025.json/2026.json [de].title
  (currently identical, 0 diffs); slot titles live in overlay
  slots[].title and sync from source slot records.  Title sync
  stays with the integrator; no divergent titles invented here.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------------- Tab1
# (year, id, paraphrase_index) -> (en, vi, note)
TAB1_EDITS = {
    (2025, "de5", 0): (
        "Households in many countries are purchasing a growing "
        "variety of items for the home, from televisions and "
        "microwave ovens to rice cookers.",
        "Hộ gia đình ở nhiều quốc gia đang mua ngày càng nhiều "
        "loại đồ dùng trong nhà, từ tivi, lò vi sóng đến nồi cơm "
        "điện.",
        "Growing variety of items for the home thay increasingly "
        "wide range of household goods; giữ people/households, xu "
        "hướng tăng và cả ba ví dụ của đề."),
    (2025, "de6", 0): (
        "The volume of domestic waste, food packaging among it, "
        "keeps rising in numerous countries.",
        "Lượng rác thải sinh hoạt, trong đó có bao bì thực phẩm, "
        "tiếp tục tăng ở nhiều quốc gia.",
        "Volume/domestic waste thay amount/household waste; keeps "
        "rising giữ xu hướng tăng, không thêm rapid/pressing."),
    (2025, "de8", 0): (
        "Some hold that parents ought to steer children towards "
        "spending a larger proportion of their time on schoolwork "
        "rather than on exercise and sport.",
        "Một số người cho rằng cha mẹ nên hướng trẻ dành tỉ lệ "
        "thời gian lớn hơn cho việc học thay vì vận động và thể "
        "thao.",
        "Steer towards/larger proportion thay encourage/more time; "
        "giữ so sánh với physical activities (exercise and sport) "
        "và chủ thể parents."),
    (2025, "de14", 0): (
        "Certain cities are replacing public parks and other open "
        "areas with garden plots where nearby residents may "
        "cultivate fruit and vegetables for themselves.",
        "Một số thành phố đang thay công viên công cộng và các "
        "khu đất trống khác bằng những mảnh vườn nơi cư dân gần "
        "đó có thể tự trồng rau quả.",
        "Replacing/garden plots/cultivate thay changed into "
        "gardens/grow; giữ public, local (nearby), can (may) và "
        "their own (for themselves)."),
    (2025, "de20", 0): (
        "No quality matters more for a leader, it is claimed, "
        "than intelligence.",
        "Theo khẳng định được nêu, không phẩm chất nào của nhà "
        "lãnh đạo quan trọng hơn trí tuệ.",
        "No quality matters more diễn đạt lại the most important "
        "quality bằng phủ định so sánh; giữ quy chiếu it is "
        "claimed, không thêm khung tranh luận."),
    (2025, "de28", 0): (
        "Extended absences from family life, whether driven by "
        "employment or by other circumstances, are becoming more "
        "common.",
        "Việc vắng mặt dài ngày khỏi đời sống gia đình, dù vì "
        "công việc hay hoàn cảnh khác, đang trở nên phổ biến hơn.",
        "Extended absences/becoming more common thay long periods "
        "away/increasing numbers; giữ cả hai lý do work or other "
        "reasons."),
    (2025, "de33", 0): (
        "Older people often retain traditional views on how one "
        "ought to live, think and conduct oneself, yet some "
        "contend that such views are unhelpful in equipping "
        "younger generations for modern life.",
        "Người lớn tuổi thường giữ quan niệm truyền thống về cách "
        "sống, cách nghĩ và cách ứng xử đúng đắn, nhưng một số "
        "người cho rằng những quan niệm ấy không hữu ích trong "
        "việc trang bị cho thế hệ trẻ bước vào đời sống hiện đại.",
        "Retain views/conduct oneself/equipping thay hold "
        "ideas/behave/preparing; giữ often, right way (ought), ba "
        "phạm vi live/think/behave và quy chiếu some people."),
    (2025, "de44", 0): (
        "One view assigns sport a significant place in society; "
        "another dismisses it as merely a pastime enjoyed by "
        "some.",
        "Một quan điểm dành cho thể thao vị trí quan trọng trong "
        "xã hội; quan điểm còn lại coi nó chỉ là thú tiêu khiển "
        "của một số người.",
        "Significant place/merely a pastime thay important "
        "role/nothing more than a leisure activity; giữ for some "
        "people, không nâng thành vital."),
    (2025, "de47", 0): (
        "Playing host to an international sporting event "
        "benefits the country concerned, some believe, while "
        "others point to possible harmful consequences.",
        "Đăng cai một sự kiện thể thao quốc tế mang lại lợi ích "
        "cho nước liên quan, một số người tin như vậy, trong khi "
        "người khác chỉ ra những hậu quả có hại có thể xảy ra.",
        "Playing host/possible harmful consequences thay hosting/"
        "can have negative effects; giữ một sự kiện số ít và "
        "tính khả năng can/possible."),
    (2025, "de51", 0): (
        "Advertising is encountered ever more frequently in "
        "daily life.",
        "Quảng cáo xuất hiện ngày càng thường xuyên trong đời "
        "sống hằng ngày.",
        "Encountered ever more frequently/daily life thay "
        "becoming more and more common/everyday life; giữ xu "
        "hướng đang diễn ra."),
    (2025, "de52", 0): (
        "As communication technology — smartphones, tablets and "
        "other mobile devices included — advances at speed, some "
        "maintain that its drawbacks outweigh its benefits.",
        "Khi công nghệ truyền thông — gồm điện thoại thông minh, "
        "máy tính bảng và các thiết bị di động khác — tiến bộ "
        "nhanh chóng, một số người cho rằng bất lợi của nó vượt "
        "lợi ích.",
        "Advances at speed/drawbacks/benefits thay rapid "
        "development/disadvantages/advantages; giữ đủ phạm vi "
        "thiết bị và its chỉ communication technology."),
    (2025, "de66", 0): (
        "Some regard studying at university as the best route to "
        "a successful life; others maintain that this is no "
        "longer the case.",
        "Một số người coi học đại học là con đường tốt nhất để "
        "thành công trong cuộc sống; người khác cho rằng điều "
        "này không còn đúng nữa.",
        "Best route/no longer the case thay best way/no longer "
        "true; giữ best (không đổi thành most reliable) và cả "
        "hai phía."),
    (2025, "de71", 0): (
        "The heavy fuel consumption and substantial pollution "
        "associated with long-distance flying lead some to favour "
        "discouraging non-essential flights over restricting the "
        "use of cars.",
        "Mức tiêu thụ nhiên liệu lớn và ô nhiễm đáng kể gắn với "
        "bay đường dài khiến một số người ủng hộ việc làm cho "
        "các chuyến bay không thiết yếu kém hấp dẫn hơn thay vì "
        "hạn chế dùng ô tô.",
        "Favour X over Y giữ phép thay thế rather than; giữ "
        "long-distance, large amounts of fuel và significantly "
        "ở tiền đề."),
    (2025, "de84", 0): (
        "Every pupil, it is argued, should be taught at school "
        "how to handle their own money, from drawing up a budget "
        "to putting money aside.",
        "Mọi học sinh, theo ý kiến được nêu, nên được dạy ở "
        "trường cách quản lý tiền của mình, từ lập ngân sách đến "
        "để dành tiền tiết kiệm.",
        "Every pupil/handle their own money thay all students/"
        "manage personal finances; drawing up a budget và "
        "putting money aside giữ hai ví dụ budgeting/saving."),
    (2025, "de86", 0): (
        "Governments, some believe, ought to meet university "
        "students' tuition charges in full.",
        "Chính phủ, một số người tin, nên chi trả toàn bộ học "
        "phí cho sinh viên đại học.",
        "Meet tuition charges in full thay pay the full tuition "
        "fees; giữ full và university students, không thêm điều "
        "kiện nhập học."),
    (2025, "de88", 0): (
        "By 2050, some forecast, the conventional classroom "
        "lesson, with teacher and students face to face, will "
        "have ceased to exist.",
        "Đến năm 2050, một số người dự đoán, bài học truyền "
        "thống trên lớp, với giáo viên và học sinh đối diện trực "
        "tiếp, sẽ không còn tồn tại.",
        "Conventional/ceased to exist thay traditional/disappear; "
        "giữ predict (forecast), face-to-face giữa students và "
        "teachers và mốc 2050."),
    (2025, "de91", 1): (
        "It is argued that cars should largely be excluded from "
        "city centres to reduce pollution and improve quality of "
        "life.",
        "Có ý kiến cho rằng ô tô nên phần lớn bị loại khỏi trung "
        "tâm thành phố để giảm ô nhiễm và cải thiện chất lượng "
        "sống.",
        "Largely be excluded thay be made largely car-free; giữ "
        "should, mức largely và cả hai mục đích pollution/quality "
        "of life."),
    (2025, "de94", 1): (
        "Certain countries pour substantial sums into getting "
        "athletes ready for major global competitions like the "
        "Olympics or the FIFA World Cup, yet some contend the "
        "money would do more good if used to encourage children "
        "into sport from a young age.",
        "Một số nước đổ khoản tiền lớn vào việc chuẩn bị vận "
        "động viên cho các giải đấu toàn cầu lớn như Olympic hay "
        "FIFA World Cup, nhưng có ý kiến cho rằng số tiền đó sẽ "
        "có ích hơn nếu dùng để khuyến khích trẻ em tham gia thể "
        "thao từ nhỏ.",
        "Pour substantial sums/would do more good thay spend "
        "large amounts/would be better spent; giữ some countries, "
        "hai ví dụ giải và from an early age."),
    (2025, "de102", 0): (
        "Advertising, some suggest, can benefit the economy, "
        "while others point to social harm rooted in people's "
        "dissatisfaction with themselves and with what they own.",
        "Quảng cáo, một số người gợi ý, có thể có lợi cho kinh "
        "tế, trong khi người khác chỉ ra tác hại xã hội bắt nguồn "
        "từ sự bất mãn của con người với bản thân và với những "
        "gì họ sở hữu.",
        "Can benefit the economy/social harm thay may have "
        "positive economic/negative social effects; giữ may/can "
        "và cả hai nguồn bất mãn who they are/what they have."),
    (2025, "de104", 0): (
        "Many large firms rely on interviews as a basic way of "
        "selecting staff, yet some doubt that interviews can "
        "reliably identify whom to hire.",
        "Nhiều công ty lớn dựa vào phỏng vấn như cách tuyển chọn "
        "nhân sự cơ bản, nhưng một số người nghi ngờ phỏng vấn có "
        "thể xác định đáng tin cậy nên thuê ai.",
        "Rely on/basic way of selecting thay basic selection "
        "method used by; giữ basic, many (không phải most) và "
        "whom to employ (whom to hire)."),
    (2025, "de105", 0): (
        "Some claim that, because historical objects and works "
        "of art can be viewed online, there will be no further "
        "need for public museums or art galleries.",
        "Một số người cho rằng, vì hiện vật lịch sử và tác phẩm "
        "nghệ thuật có thể xem trực tuyến, sẽ không còn cần bảo "
        "tàng và phòng trưng bày nghệ thuật công cộng nữa.",
        "No further need thay will no longer be needed; giữ "
        "public, thì tương lai và lý do xem trực tuyến."),
    (2025, "de107", 0): (
        "The world's major cities are expanding at speed, and "
        "the difficulties they confront are mounting in step.",
        "Các thành phố lớn trên thế giới đang mở rộng nhanh "
        "chóng, và những khó khăn chúng đối mặt cũng tăng theo "
        "tương ứng.",
        "Expanding at speed/mounting in step thay growing rapidly/"
        "growing too; giữ song song tăng trưởng đô thị và vấn đề "
        "của thành phố."),
    (2025, "de109", 0): (
        "Family members and friends struggle to set aside enough "
        "time to care for elderly people in some countries.",
        "Thành viên gia đình và bạn bè gặp khó khăn trong việc "
        "dành đủ thời gian chăm sóc người cao tuổi ở một số quốc "
        "gia.",
        "Struggle to set aside/care for thay find it difficult "
        "to spend/look after; giữ chủ thể family members and "
        "friends và phạm vi in some countries."),
    (2025, "de110", 0): (
        "Growing urban populations mean that increasing numbers "
        "of people occupy homes offering little or no space "
        "outdoors.",
        "Dân số đô thị tăng khiến ngày càng nhiều người sống "
        "trong nhà có ít hoặc không có không gian ngoài trời.",
        "Occupy homes/space outdoors thay live in homes/outdoor "
        "space; giữ little or no và outdoor space không đếm được."),
    (2025, "de113", 0): (
        "Using public funds to encourage healthy ways of living, "
        "and thereby prevent illness, matters more than using "
        "them to treat people who are already unwell.",
        "Dùng ngân sách công để khuyến khích lối sống lành mạnh, "
        "qua đó phòng bệnh, quan trọng hơn dùng ngân sách ấy để "
        "điều trị người đã mắc bệnh.",
        "Public funds/matters more/already unwell thay public "
        "money/more important/already ill; giữ so sánh importance, "
        "không biến thành ưu tiên ngân sách hay bịa quy chiếu."),
    (2025, "de113", 1): (
        "Preventing illness by promoting a healthy lifestyle is "
        "a more important use of public money than treating "
        "those who are already ill.",
        "Phòng bệnh bằng cách khuyến khích lối sống lành mạnh là "
        "cách dùng tiền công quan trọng hơn điều trị những người "
        "đã mắc bệnh.",
        "Đảo trọng tâm sang preventing illness; giữ more "
        "important, public money ở cả hai vế và already ill, "
        "không thêm quy chiếu some people argue."),
    (2025, "de114", 0): (
        "Studying becomes harder for many students once they "
        "move from school to university or college.",
        "Việc học trở nên khó hơn đối với nhiều sinh viên khi họ "
        "chuyển từ trường phổ thông lên đại học hay cao đẳng.",
        "Becomes harder once they move thay find it harder at "
        "university than at school; giữ so sánh university/college "
        "với school, không thêm nguyên nhân."),
    (2026, "de3", 0): (
        "Contemporary ways of living and ever busier timetables "
        "have reshaped eating patterns and led to serious ill "
        "health.",
        "Lối sống đương đại và lịch sinh hoạt ngày càng bận rộn "
        "đã làm thay đổi thói quen ăn uống và dẫn đến vấn đề sức "
        "khỏe nghiêm trọng.",
        "Contemporary ways of living/reshaped eating patterns "
        "thay modern lifestyles/affected eating habits; giữ cả "
        "hai nguyên nhân và serious health problems."),
    (2026, "de4", 0): (
        "Many employers regard good social skills and good "
        "qualifications as equally important for doing well in a "
        "job.",
        "Nhiều nhà tuyển dụng coi kỹ năng xã hội tốt và trình độ "
        "chuyên môn tốt quan trọng ngang nhau để làm tốt công "
        "việc.",
        "Equally important/doing well thay as important as/"
        "success; giữ quy chiếu many employers và qualifications "
        "rộng hơn bằng cấp."),
    (2026, "de6", 0): (
        "Governments should provide homes at no cost to people "
        "unable to pay for housing, because a home is a basic "
        "necessity.",
        "Chính phủ nên cấp nhà miễn phí cho những người không đủ "
        "khả năng chi trả nhà ở, vì nhà ở là nhu cầu cơ bản.",
        "Homes at no cost/basic necessity thay free housing/basic "
        "need; giữ people who cannot afford it, không thêm all "
        "citizens hay hạ thành trợ cấp một phần."),
    (2026, "de7", 0): (
        "Age group shapes people's buying habits more powerfully "
        "than any other factor does.",
        "Nhóm tuổi định hình thói quen mua sắm của mọi người "
        "mạnh hơn bất kỳ yếu tố nào khác.",
        "Shapes/buying habits thay are affected/shopping habits; "
        "giữ age group (nhóm tuổi, không phải age) và so sánh "
        "more than any other factor."),
    (2026, "de8", 0): (
        "For some, job satisfaction outweighs job security in "
        "importance; others place greater value on having a "
        "permanent job.",
        "Với một số người, sự hài lòng trong công việc quan trọng "
        "hơn an toàn việc làm; người khác coi trọng hơn việc có "
        "công việc lâu dài.",
        "Outweighs in importance/place greater value thay is more "
        "important; giữ phía B là permanent job, không thay bằng "
        "job security."),
    (2026, "de9", 0): (
        "In the twenty-first century, quality of life is higher "
        "than it was in previous centuries.",
        "Ở thế kỷ 21, chất lượng cuộc sống cao hơn so với các "
        "thế kỷ trước.",
        "Higher than it was thay have a better quality of life; "
        "giữ mốc twenty-first century và previous centuries số "
        "nhiều."),
    (2026, "de10", 0): (
        "After starting school, children are influenced more by "
        "teachers than by their families in both intellectual "
        "and social development.",
        "Sau khi bắt đầu đi học, trẻ chịu ảnh hưởng từ giáo viên "
        "nhiều hơn từ gia đình ở cả phát triển trí tuệ lẫn xã "
        "hội.",
        "Are influenced more by thay have more influence; giữ vế "
        "so sánh families và cả hai mặt intellectual/social."),
    (2026, "de13", 0): (
        "Growing numbers of people now share personal and "
        "private details online when banking, shopping or "
        "socialising in everyday life.",
        "Ngày càng nhiều người nay chia sẻ thông tin cá nhân và "
        "riêng tư trên mạng khi giao dịch ngân hàng, mua sắm hay "
        "giao tiếp xã hội trong đời sống hằng ngày.",
        "Growing numbers/share details thay more people/put "
        "information; giữ personal and private, everyday life và "
        "đủ ba hoạt động."),
    (2026, "de20", 0): (
        "More and more consumers are opting for imported rather "
        "than locally produced food.",
        "Ngày càng nhiều người tiêu dùng chọn thực phẩm nhập "
        "khẩu thay vì thực phẩm sản xuất tại địa phương.",
        "Opting for thay choose; more and more giữ xu hướng tăng "
        "(không khẳng định đa số), locally là tại địa phương."),
    (2026, "de33", 0): (
        "Some children treat sport as a serious pursuit; others "
        "play only in their spare time.",
        "Một số trẻ coi thể thao là hoạt động nghiêm túc; những "
        "trẻ khác chỉ chơi vào thời gian rảnh.",
        "Serious pursuit/spare time thay take seriously/free "
        "time; giữ đối lập some/others và only."),
    (2026, "de40", 1): (
        "Financial support for people in retirement should come "
        "from governments, some argue; others believe "
        "individuals ought to save for their own retirement "
        "themselves.",
        "Hỗ trợ tài chính cho người nghỉ hưu nên đến từ chính "
        "phủ, một số người cho là vậy; người khác tin cá nhân nên "
        "tự tiết kiệm cho tuổi hưu của mình.",
        "Support should come from/save themselves thay "
        "governments should support/individuals should save; giữ "
        "khả năng cả hai phía cùng đóng góp, không biến thành "
        "either/or."),
    (2026, "de50", 0): (
        "Banning dangerous or extreme sports is favoured by "
        "some, while others defend people's freedom to choose "
        "them.",
        "Cấm thể thao nguy hiểm hoặc mạo hiểm được một số người "
        "ủng hộ, trong khi người khác bảo vệ tự do lựa chọn "
        "chúng của con người.",
        "Banning is favoured/freedom to choose thay should be "
        "banned/free to choose; giữ cả hai phía."),
    (2026, "de54", 0): (
        "Community gardens, where residents cultivate fruit and "
        "vegetables, are taking the place of public parks and "
        "open spaces.",
        "Vườn cộng đồng, nơi cư dân trồng rau quả, đang thay thế "
        "công viên công cộng và không gian mở.",
        "Taking the place of/cultivate thay being converted into/"
        "grow; giữ public parks/open spaces và residents grow "
        "fruit and vegetables."),
    (2026, "de56", 0): (
        "The bulk of state funding ought to go into teaching "
        "science rather than other subjects, so as to advance "
        "national development.",
        "Phần lớn kinh phí nhà nước nên dành cho dạy khoa học "
        "thay vì các môn khác, nhằm thúc đẩy phát triển quốc "
        "gia.",
        "Bulk of state funding/advance thay most government "
        "funding/promote; giữ most (phần lớn, không hạ thành "
        "more) và rather than other subjects."),
    (2026, "de57", 0): (
        "Celebrities from media and sport are admired by young "
        "people even when they fail to set a good example.",
        "Người nổi tiếng trong truyền thông và thể thao được "
        "người trẻ ngưỡng mộ ngay cả khi họ không làm gương tốt.",
        "Celebrities/fail to set thay stars/do not set; giữ even "
        "when và điều kiện không làm gương tốt."),
    (2026, "de83", 0): (
        "Museums and art galleries ought to focus chiefly on "
        "works reflecting their own nation's history and "
        "culture, rather than pieces from elsewhere in the "
        "world.",
        "Bảo tàng và phòng trưng bày nghệ thuật nên tập trung "
        "chủ yếu vào các tác phẩm phản ánh lịch sử và văn hóa của "
        "nước mình, thay vì tác phẩm từ những nơi khác trên thế "
        "giới.",
        "Focus chiefly/reflecting/elsewhere thay concentrate on/"
        "showing/other parts; mệnh đề trực tiếp, không thêm quy "
        "chiếu, ưu tiên tương đối không thành loại trừ tuyệt đối."),
    (2026, "de97", 0): (
        "Communication technology — smartphones, tablets and "
        "other mobile devices among it — is advancing rapidly, "
        "and some believe its drawbacks outweigh its benefits.",
        "Công nghệ truyền thông — trong đó có điện thoại thông "
        "minh, máy tính bảng và các thiết bị di động khác — đang "
        "tiến bộ nhanh chóng, và một số người tin bất lợi của nó "
        "vượt lợi ích.",
        "Advancing rapidly/drawbacks/benefits thay rapid "
        "advancement/disadvantages/advantages; giữ cả ba ví dụ "
        "thiết bị và outweigh."),
    (2026, "de109", 0): (
        "Private firms, rather than the state, finance and "
        "conduct the majority of scientific research.",
        "Doanh nghiệp tư nhân, chứ không phải nhà nước, tài trợ "
        "và thực hiện phần lớn nghiên cứu khoa học.",
        "Finance/majority thay pay for/most; giữ cả pay for + "
        "conduct và rather than governments (the state)."),
    (2026, "de117", 0): (
        "Improving road safety, it is claimed, is best achieved "
        "by raising the lowest age at which people may legally "
        "drive cars or motorbikes.",
        "Cải thiện an toàn đường bộ, theo khẳng định được nêu, "
        "đạt hiệu quả tốt nhất bằng cách nâng tuổi thấp nhất mà "
        "mọi người được phép lái ô tô hoặc xe máy hợp pháp.",
        "Best achieved/lowest age legally thay best way/minimum "
        "legal age; giữ the best và cả cars/motorbikes."),
    (2026, "de120", 0): (
        "Students ought to bear the entire cost of a university "
        "education, since the gains accrue to individuals, not "
        "to society.",
        "Sinh viên nên gánh toàn bộ chi phí giáo dục đại học, vì "
        "lợi ích thuộc về cá nhân, không phải xã hội.",
        "Bear the entire cost/gains accrue thay pay the full "
        "cost/benefits; giữ full cost (không thu hẹp thành học "
        "phí) và rather than society là phủ định, không phải so "
        "sánh hơn."),
    (2026, "de129", 0): (
        "Places across the globe are growing ever more alike.",
        "Các nơi trên khắp thế giới ngày càng giống nhau hơn.",
        "Across the globe/growing ever more alike thay around "
        "the world/becoming increasingly similar; không nâng "
        "thành khác biệt biến mất."),
}

# ---------------------------------------------------------------- Tab2
# (year, id, term) -> {field: value}; term must match exactly once.
TAB2_EDITS = {
    # --- condition overstatements: vocational
    (2025, "de29", "vocational training"): {
        "near_synonym_conditions":
            "Gần nghĩa; vocational training là thuật ngữ chính thức "
            "cho đào tạo hướng tới một nghề, job training thường "
            "gắn với một công việc cụ thể hơn."},
    (2026, "de108", "vocational training"): {
        "near_synonym_conditions":
            "Vocational training là thuật ngữ giáo dục chính thức "
            "cho đào tạo nghề; job training thường gắn với một "
            "công việc cụ thể, dù do doanh nghiệp hay cơ sở đào "
            "tạo tổ chức."},
    (2025, "de66", "vocational training"): {
        "near_synonym_conditions":
            "Job training thường đào tạo cho một việc cụ thể; "
            "vocational training hướng tới kỹ năng của một nghề "
            "hoặc lĩnh vực nghề."},
    (2025, "de68", "vocational training"): {
        "near_synonym_conditions":
            "Job skills training hẹp vào kỹ năng cho một việc; "
            "vocational training hướng tới một nghề hoặc lĩnh vực "
            "nghề."},
    (2025, "de97", "vocational training"): {
        "near_synonym_conditions":
            "Job training hẹp vào một công việc; vocational "
            "training hướng tới một nghề hoặc lĩnh vực nghề."},
    # --- condition overstatements: friends (not necessarily close)
    (2025, "de69", "peer group"): {
        "near_synonym_conditions":
            "Friends là bạn bè nói chung; peer group là nhóm cùng "
            "tuổi/địa vị, không nhất thiết là bạn bè."},
    (2026, "de30", "peers"): {
        "near_synonym_conditions":
            "Friends là bạn bè nói chung; peers là người cùng "
            "tuổi/địa vị, không nhất thiết là bạn bè."},
    (2026, "de18", "social pressure from peers"): {
        "near_synonym_conditions":
            "Pressure from friends hẹp hơn vì bạn đồng trang lứa "
            "không nhất thiết là bạn bè."},
    (2026, "de10", "peer interaction"): {
        "near_synonym_conditions":
            "Playing with friends hẹp hơn: peers gồm bạn cùng lớp/"
            "cùng tuổi, không nhất thiết là bạn bè."},
    # --- condition overstatements: job interviews
    (2025, "de104", "job interviews"): {
        "near_synonym_conditions":
            "Gần nghĩa; recruitment interviews nhấn bối cảnh tuyển "
            "dụng của tổ chức, job interviews là thuật ngữ chung "
            "cho phỏng vấn xin việc."},
    # --- condition overstatements: teaching science
    (2025, "de112", "science education"): {
        "near_synonym_conditions":
            "The teaching of science nhấn hoạt động giảng dạy; "
            "science education rộng hơn, gồm chương trình học và "
            "các hình thức học khoa học trong và ngoài trường."},
    (2026, "de56", "science education"): {
        "near_synonym_conditions":
            "The teaching of science nhấn hoạt động giảng dạy; "
            "science education gồm chương trình và quá trình học "
            "khoa học nói chung."},
    # --- condition overstatements: discharge
    (2026, "de103", "discharge limits"): {
        "near_synonym_conditions":
            "Emission limits thường dùng cho phát thải ra không "
            "khí; discharge limits thường dùng cho nước thải xả "
            "ra nguồn nước."},
    # --- maintain/upkeep: POS heading marker + upkeep meaning
    (2026, "de24", "maintain"): {
        "near_synonym_conditions":
            "Tương phản — không thay thế (khác loại từ): upkeep là "
            "danh từ chỉ công việc/chi phí giữ tình trạng tốt, còn "
            "maintain là động từ."},
    # --- IPA secondary stress (+ offer example)
    (2025, "de12", "time-limited offers"): {
        "ipa_br": "/ˌtaɪm ˈlɪmɪtɪd ˈɒfəz/",
        "example_en":
            "Time-limited offers can pressure shoppers to decide "
            "quickly.",
        "example_vi":
            "Ưu đãi có thời hạn có thể gây áp lực khiến người mua "
            "phải quyết định nhanh."},
    (2025, "de15", "home schooling"): {
        "ipa_br": "/ˌhəʊm ˈskuːlɪŋ/",
        "pos": "noun phrase [U]"},
    # --- POS/gloss: medical care / ridicule / avoidable / freedom
    #     / commercially
    (2025, "de95", "medical care"): {
        "pos": "noun phrase [U]",
        "near_synonym_conditions":
            "Healthcare thường chỉ hệ thống/dịch vụ chăm sóc sức "
            "khỏe nói chung; medical care nhấn việc chăm sóc, điều "
            "trị y tế."},
    (2026, "de84", "ridicule"): {
        "vi": "sự chế giễu, lời chế giễu",
        "near_synonym_conditions":
            "Gần nghĩa; mockery và ridicule đều là danh từ chỉ sự "
            "chế giễu, ridicule ở đây dùng như danh từ [U]."},
    (2026, "de15", "avoidable air travel"): {
        "pos": "noun phrase [U]",
        "vi": "di chuyển hàng không có thể tránh được"},
    (2026, "de111", "avoidable journeys"): {
        "vi": "chuyến đi có thể tránh được"},
    (2026, "de68", "avoidable waste"): {
        "pos": "noun phrase [U]",
        "vi": "chất thải có thể tránh được",
        "example_vi":
            "Biện pháp khuyến khích có thể giảm chất thải có thể "
            "tránh được."},
    (2026, "de131", "avoidable disease"): {
        "vi": "bệnh có thể phòng tránh được"},
    (2026, "de79", "freedom to earn"): {
        "pos": "noun phrase [U]",
        "vi": "tự do kiếm thu nhập",
        "near_synonym_conditions":
            "Choice to earn extra pay cụ thể vào thu nhập thêm; "
            "freedom to earn là tự do kiếm thu nhập nói chung.",
        "example_vi":
            "Trần giờ hạn chế tự do kiếm thu nhập của người lao "
            "động."},
    (2026, "de116", "personal freedom"): {
        "pos": "noun phrase [U]"},
    (2026, "de150", "individual freedom"): {
        "pos": "noun phrase [U]"},
    (2026, "de109", "commercially led research"): {
        "pos": "noun phrase [U]",
        "vi": "nghiên cứu định hướng thương mại",
        "near_synonym_conditions":
            "Business research là nghiên cứu về kinh doanh; "
            "commercially led research là nghiên cứu được định "
            "hướng bởi mục tiêu thương mại.",
        "example_vi":
            "Nghiên cứu định hướng thương mại có thể bỏ qua câu "
            "hỏi công ích."},
    # --- examples: rental / compact / retrain / safeguard /
    #     effects / between school terms
    (2025, "de107", "rental"): {
        "example_en":
            "Competition for an affordable rental near the city "
            "centre is fierce.",
        "example_vi":
            "Cạnh tranh giành một căn nhà cho thuê giá phải chăng "
            "gần trung tâm thành phố rất gay gắt."},
    (2025, "de43", "compact areas"): {
        "vi": "khu vực bố cục gọn",
        "example_vi":
            "Nhà ở trong khu vực bố cục gọn giúp rút ngắn khoảng "
            "cách đi lại."},
    (2025, "de110", "compact urban living"): {
        "example_en":
            "Compact urban living can place homes close to shops "
            "and public transport.",
        "example_vi":
            "Sống trong nhà ở đô thị nhỏ gọn có thể đưa nhà ở gần "
            "cửa hàng và giao thông công cộng."},
    (2026, "de28", "retrain"): {
        "example_en":
            "Transferable reasoning skills can help graduates "
            "retrain when occupations change.",
        "example_vi":
            "Kỹ năng tư duy có thể chuyển đổi giúp người mới tốt "
            "nghiệp đào tạo lại khi nghề nghiệp thay đổi."},
    (2025, "de32", "safeguards"): {
        "example_en":
            "Safeguards can stop sponsors from controlling how a "
            "sport is run.",
        "example_vi":
            "Biện pháp bảo vệ có thể ngăn nhà tài trợ kiểm soát "
            "cách vận hành một môn thể thao."},
    (2025, "de57", "safeguard"): {
        "example_en":
            "International agreements can safeguard shared rivers "
            "against overuse.",
        "example_vi":
            "Thỏa thuận quốc tế có thể bảo vệ các con sông chung "
            "khỏi bị khai thác quá mức."},
    (2026, "de50", "safeguard"): {
        "example_en":
            "A safeguard such as a safety harness must be checked "
            "by organisers before each climb.",
        "example_vi":
            "Một biện pháp bảo đảm an toàn như dây đai an toàn "
            "phải được đơn vị tổ chức kiểm tra trước mỗi lần leo."},
    (2025, "de102", "social effects"): {
        "example_en":
            "Critics point to negative social effects such as "
            "dissatisfaction with one's appearance and possessions.",
        "example_vi":
            "Người phê bình chỉ ra tác động xã hội tiêu cực như "
            "bất mãn với ngoại hình và tài sản của bản thân."},
    (2026, "de93", "lasting effects"): {
        "vi": "tác động lâu dài",
        "example_en":
            "A copied record can have lasting effects on a "
            "person's reputation.",
        "example_vi":
            "Hồ sơ bị sao chép có thể gây tác động lâu dài tới "
            "danh tiếng của một người."},
    (2026, "de116", "retain trained staff"): {
        "example_en":
            "A tutoring programme may struggle to retain trained "
            "staff between school terms.",
        "example_vi":
            "Chương trình dạy kèm có thể gặp khó khăn trong việc "
            "giữ chân nhân viên đã qua đào tạo trong kỳ nghỉ giữa "
            "các học kỳ."},
}

# usage_kind spot-checks: exact-term attestation only (see docstring)
USAGE_CHECKS = [(2025, "de15", "home schooling"),
                (2025, "de77", "tax break"),
                (2025, "de46", "safeguard"),
                (2025, "de57", "safeguard"),
                (2026, "de50", "safeguard")]


def tokens(text):
    return re.findall(r"[a-z']+", text.lower())


def overlap(para_en, question):
    q = set(tokens(question))
    p = tokens(para_en)
    return (len(set(p) & q) / len(set(p)),
            sum(t in q for t in p) / len(p))


def exact_in(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])",
                     text, re.I) is not None


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # --- Tab1 rewrites
    changed = 0
    for (year, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx]
        if (para["en"], para["vi"], para["note"]) != (en, vi, note):
            changed += 1
        para["en"], para["vi"], para["note"] = en, vi, note
    report["tab1_targets"] = len(TAB1_EDITS)
    report["tab1_changed"] = changed
    report["tab1_by_year"] = dict(sorted(Counter(
        y for y, _, _ in TAB1_EDITS).items()))

    # --- Tab1 corpus overlap scan, both years, both metrics
    scan = Counter()
    worst = []
    for p in d["prompts"]:
        for i, para in enumerate(p["tab1_paraphrase"]["paraphrases"]):
            s, m = overlap(para["en"], p["question"])
            scan[f"{p['year']}_total"] += 1
            if s > 0.85:
                scan[f"{p['year']}_set_over"] += 1
            if m > 0.85:
                scan[f"{p['year']}_multi_over"] += 1
            worst.append((max(s, m), p["year"], p["id"], i))
    worst.sort(reverse=True)
    report["tab1_scan"] = dict(sorted(scan.items()))
    report["tab1_worst"] = [f"{y}{pid}P{i + 1}={v:.3f}"
                            for v, y, pid, i in worst[:5]]
    assert scan["2025_set_over"] == scan["2025_multi_over"] == 0, scan
    assert scan["2026_set_over"] == scan["2026_multi_over"] == 0, scan

    # --- Tab2 edits
    fields_changed = 0
    for (year, pid, term), fields in TAB2_EDITS.items():
        hits = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
                if v["term"] == term]
        assert len(hits) == 1, (year, pid, term, len(hits))
        v = hits[0]
        for field, value in fields.items():
            if v[field] != value:
                fields_changed += 1
            v[field] = value
        assert exact_in(v["term"], v["example_en"]), (year, pid, term)
    report["tab2_targets"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = fields_changed
    # Integrator consistency: the home schooling secondary-stress
    # IPA above must match the same term in de15's
    # topic_pair_correction, or check.js tab2IpaInconsistent
    # fires on the two spellings of one term.
    pair = prompts[(2025, "de15")]["topic_pair_correction"]
    assert pair["term"] == "home schooling", pair
    pair_changed = pair["ipa_br"] != "/ˌhəʊm ˈskuːlɪŋ/"
    pair["ipa_br"] = "/ˌhəʊm ˈskuːlɪŋ/"
    report["topic_pair_ipa_aligned"] = int(pair_changed)

    # --- usage_kind: report exact attestation, never relabel here
    usage = {}
    for year, pid, term in USAGE_CHECKS:
        p = prompts[(year, pid)]
        v = [x for x in p["tab2_vocabulary"] if x["term"] == term][0]
        slots = [s["en"] for st in p["stances"].values()
                 for s in st["slots"]]
        usage[f"{year}{pid}:{term}"] = {
            "usage_kind": v["usage_kind"],
            "exact_attested": any(exact_in(term, t) for t in slots)}
    report["usage_kind_checks"] = usage
    report["usage_kind_relabelled"] = 0

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
