#!/usr/bin/env python3
"""Round-3 blockers, area B: 2025 content (de1-de115).

Transforms academic-v2.json (2025 prompts only) and 2025.json, idempotent,
no commit. Other workers own other years / exercises; re-run this script
after their merges to reapply:

    python3 fix/round3_2025.py

Systemic fixes (sampled de59/67/71/75/79/83/87/91/95/103/107/111/115 and
de1/5/.../57, then corpus-scanned across all 2025):
1. Topic-pair contradictions: relation normalised to the enum
   (substitutable_in_context / narrower / broader /
   related_not_substitutable / register_variant); a condition saying the
   pair can be substituted no longer sits under related_not_substitutable.
   English near-synonym conditions translated to Vietnamese (40 pairs).
   The matching tab2 entry is synced to the corrected condition.
2. Truncated / meta / lowercase / label-only stance positions replaced by
   the stance's full intro-2 Vietnamese sentence.
3. Tab-4 argument chains regenerated from the actual slot ideas
   (Vietnamese, content-specific) -- kills the generic template chains
   (de16-30), the scope template with leaked English fragments
   (de91-105), "khép đúng position / verdict / body" meta lines and
   English fragment chains elsewhere.
4. Slot titles "Tổng hợp Position C" -> "Tổng hợp hai phía" (NOTE:
   language-lab.js FUNCTION_TABLE needs 'body1|Tổng hợp hai phía' and
   'body2|Tổng hợp hai phía' -> 'synthesis'; that file is owned by the
   exercises worker, not touched here). Idea fields: title-prefix and
   meta leaks stripped; an idea that merely repeats the VI sentence is
   shortened to a gist clause (idea != vi); meta/truncated ideas are
   rebuilt as a gist of the VI sentence.
5. Tab-1 analysis/pitfalls: English dev meta and garbled slot references
   rewritten in learner Vietnamese (intro/body/VI/EN/similar/alternative/
   default, "mở bài câu lập trường", "thân 1 câu 5", "cụm từ then chốt",
   "báo trước lệch", ...), with hand rewrites for the garbled sampled
   pitfalls (de59 etc.).

Named content fixes: de25 garbled condition formula on the However topic
sentence; de29 youth-crime gloss; de37 agree stance keeps "in the same
way as adults" (no adult-level weakening); de41 paraphrase drops the
added "mainly" on the entertainment side; de49 selective admission (not
ability grouping) as view A; de57 paraphrase/intro drops the added
"primary" and plural "organisations"; de63 screens -> television;
de71 long-distance scope restored in intro 1 and "discourage" VI fixed;
de83 example no longer presented as proof of being unaffected; de87
remote working -> working from home in the essay, output VI corrected
(not productivity); de91 "redesigned as ... trees" -> "redesigned with";
de95 stance logic (not essential, not "unnecessary"; completely =
completely in body/conclusion); de103 conclusion no longer an outweigh
verdict, scope restored; de111 only-if solution widened beyond
employers/governments, "reward constant availability" -> "encourage".

English sentence changes are applied to slot en/vi/idea/words/structure,
tab3 example_en/formula, assembly chunk texts and cloze answers, and
recursively to the matching records in 2025.json; cloze spans are
relocated in the new sentence.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
counts = Counter()
examples = {}

def bump(key, example=None):
    counts[key] += 1
    if example and key not in examples:
        examples[key] = example

VI_CHARS = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", re.I)

# ---------------------------------------------------------------- pair fixes
# Vietnamese translations of the 40 English topic-pair conditions.
COND_VI = {
    "de16": "Chỉ dùng cho kinh nghiệm thực hành tại nơi làm việc; work experience còn gồm thực tập ở trường, quan sát nghề và kinh nghiệm làm việc nói chung.",
    "de17": "Chỉ là cách diễn giải đơn giản; cụm này mất nghĩa cơ sở vật chất/thiết bị được cung cấp của facilities, và exercise hẹp hơn sport.",
    "de18": "Chỉ dùng khi việc học được cung cấp qua internet; online learning là hoạt động của người học, education nghe thiên về thể chế và internet-based loại trừ học số ngoại tuyến.",
    "de19": "Chỉ dùng cho người có quyền quyết định cuối cùng; senior leaders có thể cấp cao mà không phải người ra quyết định cao nhất.",
    "de20": "Chỉ dùng khi hiệu quả đã được xác lập; leadership qualities trung tính, traits gợi đặc điểm cá nhân ổn định hơn là kỹ năng học được.",
    "de21": "Chỉ dùng cho cửa hàng/doanh nghiệp mở cửa buôn bán; extended opening hours còn gồm thư viện, bảo tàng và dịch vụ, và longer là so sánh trong khi extended có thể nghĩa dài hơn lịch thường lệ.",
    "de22": "Chỉ dùng cho hình phạt do tòa áp đặt không kèm giam giữ; alternatives to prison còn gồm chương trình phục hồi hoặc điều trị không đóng khung là hình phạt.",
    "de23": "Chỉ dùng khi việc trì hoãn là quyết định chủ ý; delay parenthood có thể do hoàn cảnh, và postpone hàm ý thời điểm dự định sau đó.",
    "de24": "Ngữ cảnh trang trọng/y tế; aesthetic surgery là thuật ngữ lâm sàng và có thể gồm phẫu thuật tái tạo, cosmetic chỉ hàm ý ngoại hình.",
    "de25": "Chỉ dùng cho việc bắt đầu học đại học; admission là quyết định/quá trình xét nhận chính thức, entry có thể chỉ là bắt đầu theo học.",
    "de26": "Chỉ dùng khi đa dạng thực sự đang mất đi; declining mô tả xu hướng giảm có thể một phần hoặc đảo ngược được, loss nghe dứt khoát.",
    "de27": "Chỉ dùng cho tin tức về sự kiện gây hại cụ thể; negative news còn gồm số liệu kinh tế xấu, phê phán hoặc dự báo bi quan không gắn một sự kiện.",
    "de28": "Chỉ dùng khi nói người thân nói chung; family có thể là hộ gia đình/bạn đời và con cái, relatives mở rộng tới họ hàng.",
    "de29": "Ngữ cảnh pháp lý/trang trọng và người phạm tội dưới tuổi thành niên; youth crime là thuật ngữ thường ngày và youth có thể gồm cả người trẻ trưởng thành.",
    "de30": "Chỉ dùng cho điều học sinh muốn học; choices là lựa chọn thực tế đã đưa ra, preferences có thể không thành hiện thực.",
    "de91": "Chỉ là cách diễn giải; car-free zones là khu vực được quy định không ô tô, closed to cars có thể chỉ đóng tạm thời.",
    "de92": "Chỉ dùng cho mua hàng hóa; online shopping còn gồm dịch vụ, đặt chỗ và xem hàng mà không mua.",
    "de93": "Chỉ là cách diễn giải; space exploration là thuật ngữ chuẩn cho hoạt động khoa học/công nghệ, exploring outer space nghe như đi tới đó.",
    "de94": "Chỉ dùng cho thể thao thi đấu ở cấp cao nhất; elite sport còn gồm tập luyện của vận động viên đỉnh cao và bối cảnh biểu diễn không thi đấu.",
    "de95": "Ngữ cảnh chung; life expectancy là chỉ số thống kê cho dân số, expected lifespan nghe như tuổi thọ dự đoán của một cá nhân.",
    "de96": "Ngữ cảnh kỹ thuật; machine intelligence là thuật ngữ rộng/cũ hơn, artificial intelligence là thuật ngữ chuẩn cho lĩnh vực và hệ thống của nó.",
    "de97": "Chỉ dùng khi giáo dục nói chung là bắt buộc; schooling chỉ rõ việc đến trường, mandatory education có thể thực hiện tại nhà hoặc nơi khác.",
    "de98": "Chỉ dùng khi nói sáng tạo nói chung; artistic expression gắn riêng với nghệ thuật, creative expression gồm cả lối sáng tạo khác.",
    "de99": "Chỉ dùng cho người trẻ rời nhà cha mẹ; independent living còn gồm người khuyết tật/người già sống không cần chăm sóc thể chế, và sống xa nhà vẫn có thể phụ thuộc.",
    "de100": "Chỉ dùng cho mức sống vật chất; living conditions còn gồm chất lượng nhà ở, an toàn, ô nhiễm và dịch vụ, standards hàm ý mức được đo lường.",
    "de101": "Chỉ là cách diễn giải; work ethic là hệ giá trị về công việc (chăm chỉ, trung thực, kỷ luật), không chỉ thái độ với làm việc chăm chỉ.",
    "de102": "Chỉ dùng cho khoản lợi đo được; benefits rộng hơn và có thể phi tiền tệ hoặc dài hạn, gains hàm ý mức tăng đã đạt được.",
    "de103": "Chỉ là cách diễn giải; gap year là năm nghỉ thông lệ giữa phổ thông và đại học (thường du lịch/làm việc), a year out có thể xảy ra ở bất kỳ giai đoạn nào vì bất kỳ lý do nào.",
    "de104": "Ngữ cảnh trang trọng/nhân sự; recruitment interviews là một phần quy trình tuyển dụng, job interviews là thuật ngữ thường ngày từ phía ứng viên.",
    "de105": "Chỉ dùng khi nói không gian trưng bày nói chung; galleries là cơ sở/doanh nghiệp có thể bán tác phẩm, exhibition spaces có thể là địa điểm tạm thời.",
    "de106": "Chỉ là cách diễn giải; later parenthood là thuật ngữ nhân khẩu học, having children later in life đơn giản hơn và tương đối so với chuẩn không nêu rõ.",
    "de107": "Chỉ dùng cho người trẻ sống ở thành phố; urban youth là nhóm nhân khẩu gồm cả thị trấn và văn hóa giới trẻ, residents nhấn việc cư trú tại đó.",
    "de108": "Chỉ dùng cho mối liên hệ giữa các nước; international relations còn là ngành học và gồm ngoại giao, thương mại, xung đột, ties nghe tích cực.",
    "de109": "Chỉ là cách diễn giải; elderly care là thuật ngữ dịch vụ/lĩnh vực, caring for older people mô tả hoạt động, thường do gia đình làm.",
    "de110": "Chỉ dùng khi nói khu vực không mái che; outdoor space có thể gồm sân hiên có mái và thường không đếm được, areas là địa điểm đếm được.",
    "de111": "Chỉ là cách diễn giải; work-life balance là thuật ngữ cố định, personal life rộng hơn đời sống ngoài công việc ở một số cách hiểu.",
    "de112": "Chỉ dùng cho việc dạy trên lớp; science education còn gồm chương trình học, học phi chính quy và hiểu biết khoa học của công chúng.",
    "de113": "Chỉ dùng cho phòng ngừa bệnh; preventive healthcare còn gồm tầm soát, tiêm chủng và nâng cao sức khỏe dưới dạng dịch vụ chăm sóc.",
    "de114": "Chỉ dùng cho yêu cầu chính thức của việc học; academic demands gồm khối lượng, độ khó và kỳ vọng đặt lên học sinh.",
    "de115": "Chỉ là cách diễn giải; global food demand là thuật ngữ kinh tế cho tổng cầu, worldwide demand nghe như nhu cầu ở mọi quốc gia.",
}

def normalise_relation(rel, cond):
    rel = (rel or "").strip()
    if rel in ("substitutable_in_context", "narrower", "broader",
               "related_not_substitutable", "register_variant"):
        new = rel
    elif "narrower" in rel:
        new = "narrower"
    elif "broader" in rel:
        new = "broader"
    elif "register" in rel:
        new = "register_variant"
    else:  # explanatory paraphrase / evaluative / stronger / weaker / technical ...
        new = "related_not_substitutable"
    # Contradiction: condition says the pair substitutes, relation denies it.
    if new == "related_not_substitutable" and re.search(
            r"thay (nhau )?được|thay thế được|gần thay|cùng nghĩa", cond or "", re.I):
        new = "substitutable_in_context"
    return new

# ------------------------------------------------------- named content fixes
# (prompt, [(old, new), ...]) applied to slot/tab3/vocab-example fields and
# recursively to 2025.json records. Order matters (longest first).
TEXT_FIXES = {
    "de25": [  # garbled condition formula on the However topic sentence
        ("[Luận điểm chính của đoạn] + [phạm vi/điều kiện] — cụm then chốt: mental health.",
         "However, I believe [đánh giá tổng thể] because [hại 1] and [hại 2]."),
        ("[Luận điểm chính của đoạn] + [phạm vi/điều kiện] — cụm then chốt: social expectations around higher education.",
         "[Hiện tượng] is driven by both [nguyên nhân 1] and [nguyên nhân 2]."),
    ],
    "de37": [  # agree must keep same-way, not weaken to adult-level
        ("From this perspective, adult-level penalties can be justified for serious crimes, while detention conditions and rehabilitative support should remain age-appropriate.",
         "From this perspective, the same penalties as adults are justified for serious crimes, and any education or rehabilitative support in custody should not reduce the penalty itself."),
    ],
    "de41": [  # paraphrase: drop added "mainly" on the entertainment side
        ("Whether museums should mainly entertain visitors or exist chiefly to educate them remains a subject of debate.",
         "Whether museums should entertain visitors or exist chiefly to educate them remains a subject of debate."),
        ("Việc bảo tàng nên chủ yếu giải trí cho khách hay tồn tại chủ yếu để giáo dục họ vẫn là vấn đề còn tranh luận.",
         "Việc bảo tàng nên giải trí cho khách hay tồn tại chủ yếu để giáo dục họ vẫn là vấn đề còn tranh luận."),
    ],
    "de49": [  # view A is selective admission, not ability grouping
        ("While some argue that mixed-ability classes support equality and prepare students for diverse social environments, I believe grouping by current attainment can help teachers match the level of challenge more closely to learners' needs.",
         "While some argue that mixed-ability classes support equality and prepare students for diverse social environments, I believe selective admission by academic ability can help schools match the level of challenge more closely to learners' needs."),
        ("I believe that grouping pupils by current attainment, rather than selecting them permanently by ability, allows teachers to deliver appropriately challenging lessons.",
         "I believe that selecting pupils by academic ability allows schools to deliver appropriately challenging lessons to classes with a narrower range of attainment."),
        ("Matching lessons to current attainment can help avoid work that is too easy or too difficult, provided assessments are updated and pupils can move between groups.",
         "Matching lessons to the attainment range of an admitted class can help avoid work that is too easy or too difficult, provided selection is reviewed and pupils can transfer if their attainment changes."),
        ("For example, a teacher can temporarily group pupils for mathematics tasks at different levels of difficulty, reassess them as they progress and move pupils between groups when the work no longer matches their attainment.",
         "For example, a selective school can set mathematics work at a demanding level for pupils admitted with strong results, while a pupil whose attainment rises later can still transfer in after reassessment."),
        ("On balance, grouping by current attainment can help teachers provide appropriately challenging lessons, provided pupils have opportunities for reassessment and movement between groups.",
         "On balance, selective admission by academic ability can help schools provide appropriately challenging lessons, provided selection is reassessed and transfer remains possible."),
        ("While some argue that grouping students by ability allows teachers to deliver more appropriately challenging lessons, I firmly believe that mixed-ability classrooms are generally better because they promote social equality and prepare students for diverse real-world environments.",
         "While some argue that selecting students by academic ability allows schools to deliver more appropriately challenging lessons, I firmly believe that mixed-ability classrooms are generally better because they promote social equality and prepare students for diverse real-world environments."),
        ("Supporters of the opposing view argue that grouping students by ability allows teachers to deliver more appropriately challenging lessons.",
         "Supporters of the opposing view argue that selecting students by academic ability allows schools to deliver more appropriately challenging lessons."),
        ("Supporters of the first view argue that grouping students by ability allows teachers to deliver more appropriately challenging lessons.",
         "Supporters of the first view argue that selecting students by academic ability allows schools to deliver more appropriately challenging lessons."),
        ("For example, a teacher can temporarily group pupils for mathematics tasks at different levels of difficulty and reassess them as they progress.",
         "For example, a selective school can set mathematics work at a demanding level for pupils admitted with strong results, instead of pitching every lesson at the middle of a wide ability range."),
    ],
    "de57": [  # drop added "primary" / plural organisations
        ("This essay will discuss whether primary responsibility for environmental problems should lie with an international organisation or with national governments.",
         "This essay will discuss whether responsibility for solving environmental problems should lie with an international organisation or with each national government."),
        ("Bài viết sẽ thảo luận xem trách nhiệm chính đối với các vấn đề môi trường nên thuộc về một tổ chức quốc tế hay các chính phủ quốc gia.",
         "Bài viết sẽ thảo luận xem trách nhiệm giải quyết các vấn đề môi trường nên thuộc về một tổ chức quốc tế hay từng chính phủ quốc gia."),
        ("Primary responsibility diễn đạt rõ rather than mà không thêm cooperation là đủ.",
         "Giữ an international organisation (số ít) và each national government; không thêm primary vào mệnh đề gốc."),
        ("It is often argued that international organisations should take primary responsibility for solving environmental problems, rather than individual national governments.",
         "It is often argued that solving environmental problems should be the responsibility of an international organisation rather than each national government."),
        ("primary responsibility", "responsibility"),
    ],
    "de63": [  # screens -> television (scope), behaviour on television
        ("Children who spend hours in front of screens often lack physical exercise, face-to-face interaction, and adequate sleep.",
         "Children who spend hours watching television often lack physical exercise, face-to-face interaction, and adequate sleep."),
        ("By modelling behaviour they see on screen, children internalise attitudes towards violence, gender, and social relationships.",
         "By modelling behaviour they see on television, children internalise attitudes towards violence, gender, and social relationships."),
        ("behaviour they see on screen", "behaviour they see on television"),
        ("trước màn hình", "trước truyền hình"),
        ("trên màn hình", "trên truyền hình"),
    ],
    "de71": [  # scope: long-distance premise; discourage VI
        ("It is often argued that non-essential air travel should be discouraged instead of restricting car use to reduce environmental harm.",
         "Because long-distance flights consume large amounts of fuel and contribute significantly to pollution, some people argue that non-essential air travel should be discouraged rather than restricting car use."),
        ("Người ta thường cho rằng nên hạn chế những chuyến bay không cần thiết thay vì hạn chế sử dụng ô tô để giảm tác động môi trường.",
         "Vì các chuyến bay đường dài tiêu thụ nhiều nhiên liệu và góp phần đáng kể vào ô nhiễm, một số người cho rằng nên làm cho việc đi lại hàng không không thiết yếu kém hấp dẫn hơn thay vì hạn chế sử dụng ô tô."),
        ("nên hạn chế khuyến khích đi lại hàng không không thiết yếu", "nên làm cho việc đi lại hàng không không thiết yếu kém hấp dẫn hơn"),
        ("Chuyến bay không thiết yếu nên bị hạn chế khuyến khích.", "Chuyến bay không thiết yếu nên được làm cho kém hấp dẫn hơn."),
        ("Chính phủ có thể hạn chế khuyến khích chuyến bay không cần thiết.", "Chính phủ có thể làm cho các chuyến bay không cần thiết kém hấp dẫn hơn."),
        ("hạn chế khuyến khích", "làm cho kém hấp dẫn hơn"),
        ("bác bỏ discouraging flights như chính sách thay thế", "bác bỏ việc làm cho chuyến bay kém hấp dẫn hơn như chính sách thay thế"),
    ],
    "de83": [  # example is not proof of being unaffected
        ("Some people appear completely unaffected by advertising when making shopping choices.",
         "Consumers with clear criteria can therefore base a purchase on need and price rather than on the advertisements they enjoyed or disliked."),
        ("Một số người dường như hoàn toàn không bị ảnh hưởng bởi quảng cáo khi đưa ra lựa chọn mua sắm.",
         "Người tiêu dùng có tiêu chí rõ ràng vì vậy có thể quyết định mua theo nhu cầu và giá, thay vì theo quảng cáo họ thích hay ghét."),
    ],
    "de87": [  # remote -> working from home; output VI
        ("Although remote working can reduce social interaction with colleagues, I believe its advantages generally outweigh this drawback because it offers flexibility, saves commuting time and can improve work-life balance.",
         "Although working from home can reduce social interaction with colleagues, I believe its advantages generally outweigh this drawback because it offers flexibility, saves commuting time and can improve work-life balance."),
        ("The main drawback of remote working is the loss of regular social and professional contact with colleagues.",
         "The main drawback of working from home is the loss of regular social and professional contact with colleagues."),
        ("Teams may find it harder to build trust and informal relationships when most interaction is remote.",
         "Teams may find it harder to build trust and informal relationships when most interaction takes place from home."),
        ("Despite these concerns, the advantages are greater for many workers because remote working offers substantial flexibility and saves commuting time.",
         "Despite these concerns, the advantages are greater for many workers because working from home offers substantial flexibility and saves commuting time."),
        ("On balance, remote working's flexibility and time savings outweigh the risks of isolation for many employees, especially when work is managed in ways that preserve team contact and clear boundaries.",
         "On balance, the flexibility and time savings of working from home outweigh the risks of isolation for many employees, especially when work is managed in ways that preserve team contact and clear boundaries."),
        ("remote working", "working from home"),
        ("Remote Working: Advantages and Disadvantages", "Working from Home: Advantages and Disadvantages"),
        ("làm việc từ xa", "làm việc tại nhà"),
        ("tương tác diễn ra từ xa", "tương tác diễn ra từ nhà"),
        ("mà không nhất thiết làm giảm năng suất.", "mà không nhất thiết làm giảm kết quả công việc."),
        ("Kết quả công việc không nhất thiết giảm khi làm từ xa.", "Kết quả công việc không nhất thiết giảm khi làm việc tại nhà."),
        ("Output need not fall when people work remotely.", "Output need not fall when people work from home."),
    ],
    "de91": [  # redesigned as ... trees -> redesigned with
        ("Streets previously used for parking or through-traffic can be redesigned as pedestrian zones, cycle routes, trees, seating, and other public space.",
         "Streets previously used for parking or through-traffic can be redesigned with pedestrian zones, cycle routes, trees, seating, and other public space."),
        ("Streets can be redesigned as pedestrian zones.", "Streets can be redesigned with pedestrian zones and seating."),
        ("Đường phố có thể được thiết kế lại thành khu vực dành cho người đi bộ.", "Đường phố có thể được thiết kế lại với khu vực dành cho người đi bộ và chỗ ngồi."),
    ],
    "de95": [  # stance logic: not essential != unnecessary; completely stays complete
        ("I largely agree with the claim only in the narrow sense", "I largely agree with the claim only in the narrow sense"),
        ("I agree only in the narrow sense that diet and exercise are not absolute prerequisites",
         "I largely agree only in the narrow sense that diet and exercise are not absolute prerequisites"),
        ("Tôi chỉ đồng ý theo nghĩa hẹp rằng ăn uống và vận động không phải điều kiện tuyệt đối",
         "Tôi chỉ phần lớn đồng ý theo nghĩa hẹp rằng ăn uống và vận động không phải điều kiện tuyệt đối"),
        ("However, I strongly disagree with this view", "However, I completely disagree with this view"),
        ("Healthy eating and regular exercise are important ways to improve the chances of a long, healthy life, although they do not guarantee lifespan or remove the influence of genetics and medical care.",
         "I completely disagree that healthy eating and regular exercise are not essential: they are basic ways to improve the chances of a long, healthy life and reduce disease risk, even though they do not guarantee lifespan or remove the influence of genetics and medical care."),
        ("Ăn uống lành mạnh và vận động thường xuyên là những cách quan trọng để tăng cơ hội sống lâu, khỏe mạnh, dù không bảo đảm tuổi thọ hay xóa bỏ ảnh hưởng của di truyền và chăm sóc y tế.",
         "Tôi hoàn toàn không đồng ý rằng ăn uống lành mạnh và vận động thường xuyên không thiết yếu: chúng là những cách cơ bản để tăng cơ hội sống lâu, khỏe mạnh và giảm nguy cơ bệnh, dù không bảo đảm tuổi thọ hay xóa bỏ ảnh hưởng của di truyền và chăm sóc y tế."),
        ("Tôi phần lớn không đồng ý rằng ăn uống và vận động là không cần thiết",
         "Tôi phần lớn không đồng ý rằng ăn uống và vận động không thiết yếu để sống lâu và khỏe mạnh."),
        ("Tôi hoàn toàn không đồng ý rằng ăn uống lành mạnh và vận động là không cần thiết",
         "Tôi hoàn toàn không đồng ý rằng ăn uống lành mạnh và vận động không thiết yếu để sống lâu và khỏe mạnh."),
    ],
    "de103": [  # no outweigh verdict; scope in intro 2
        ("A gap year can provide personal growth and practical experience, but it can also be costly and make returning to academic study more difficult.",
         "For young people in some countries, a year spent working or travelling between high school and university can provide personal growth and practical experience, but it can also be costly and make returning to academic study more difficult."),
        ("Một năm nghỉ trước đại học có thể đem lại sự trưởng thành và kinh nghiệm thực tế, nhưng cũng có thể tốn kém và khiến việc quay lại học tập khó khăn hơn.",
         "Với người trẻ ở một số nước, một năm làm việc hoặc du lịch giữa trung học và đại học có thể đem lại sự trưởng thành và kinh nghiệm thực tế, nhưng cũng có thể tốn kém và khiến việc quay lại học tập khó khăn hơn."),
        ("Taking a gap year can be worthwhile when its gains in maturity and practical experience justify the financial cost and the risk of losing academic momentum.",
         "A gap year therefore offers gains in maturity and practical experience, while also bringing financial cost and the risk of losing academic momentum."),
        ("Nghỉ một năm có thể đáng giá khi lợi ích về sự trưởng thành và kinh nghiệm thực tế đủ bù cho chi phí tài chính và nguy cơ mất đà học tập.",
         "Một năm nghỉ như vậy đem lại sự trưởng thành và kinh nghiệm thực tế, đồng thời kèm theo chi phí tài chính và nguy cơ mất đà học tập."),
        ("Supporters argue that taking a gap year provides valuable life experience and personal growth that formal education alone cannot offer.",
         "Taking a gap year can provide valuable life experience and personal growth that formal education alone cannot offer."),
        ("Những người ủng hộ cho rằng nghỉ một năm mang lại trải nghiệm cuộc sống quý giá và phát triển cá nhân mà chỉ giáo dục chính quy không thể cung cấp.",
         "Nghỉ một năm có thể mang lại trải nghiệm cuộc sống quý giá và phát triển cá nhân mà chỉ giáo dục chính quy không thể cung cấp."),
        ("However, critics argue that a gap year has significant disadvantages, especially financial cost and loss of academic momentum.",
         "However, a gap year also has significant disadvantages, especially financial cost and loss of academic momentum."),
        ("Tuy nhiên, các nhà phê bình cho rằng năm nghỉ có nhược điểm đáng kể, đặc biệt là chi phí tài chính và mất đà học tập.",
         "Tuy nhiên, năm nghỉ cũng có nhược điểm đáng kể, đặc biệt là chi phí tài chính và mất đà học tập."),
    ],
    "de111": [  # only-if widened; reward -> encourage
        ("Excessive workloads and employer expectations often reward constant availability, including messages in the evening.",
         "Excessive workloads and employer expectations often encourage constant availability, including messages in the evening."),
        ("Khối lượng công việc quá mức và kỳ vọng của người sử dụng lao động thường tưởng thưởng việc luôn sẵn sàng, kể cả tin nhắn buổi tối.",
         "Khối lượng công việc quá mức và kỳ vọng của người sử dụng lao động thường khuyến khích việc luôn sẵn sàng, kể cả tin nhắn buổi tối."),
        ("[Vấn đề 1] and [vấn đề 2] often reward [hành vi], including [ví dụ].",
         "[Vấn đề 1] and [vấn đề 2] often encourage [hành vi], including [ví dụ]."),
        ("Employer expectations reward constant availability.", "Employer expectations can encourage constant availability."),
        ("Kỳ vọng của người sử dụng lao động tưởng thưởng việc luôn sẵn sàng.", "Kỳ vọng của người sử dụng lao động có thể khuyến khích việc luôn sẵn sàng."),
        ("These problems can be overcome only if employers and governments change working practices.",
         "These problems can be overcome when employers and governments change working practices and individuals and families can protect time outside work."),
        ("Các vấn đề này chỉ có thể được khắc phục nếu người sử dụng lao động và chính phủ thay đổi cách tổ chức công việc.",
         "Các vấn đề này có thể được khắc phục khi người sử dụng lao động và chính phủ thay đổi cách tổ chức công việc, đồng thời cá nhân và gia đình bảo vệ được thời gian ngoài công việc."),
        ("These problems can be overcome only if [chủ thể] change [thực hành].",
         "These problems can be overcome when [chủ thể] change [thực hành] and [phía cá nhân/gia đình] protect [thời gian ngoài công việc]."),
    ],
}

# Hand rewrites of garbled analysis/pitfalls (exact old -> new), by prompt.
NOTE_FIXES = {
    "de59": [
        ("Cụm từ then chốt 'i firmly believe' không có trong không đồng ý phần lớn mở bài câu lập trường.",
         "Dùng 'I firmly believe' trong lập trường không đồng ý phần lớn làm sai mức độ: firmly là hoàn toàn, không phải phần lớn."),
        ("Dry written texts là đánh giá cảm tính, cụm từ then chốt không nguyên văn.",
         "Gọi tài liệu viết là dry là đánh giá cảm tính, chưa chứng minh chúng kém hơn cho việc học đời sống quá khứ."),
        ("Minh họa tự phá lập trường; similar ở không đồng ý phần lớn thân 1 câu 5 dùng chung câu nhưng ở đó lại hợp phía nhượng bộ.",
         "Minh họa kết thúc bằng việc tra hồi ký tự phá lập trường đồng ý; cùng minh họa đó chỉ hợp ở phía nhượng bộ của lập trường không đồng ý."),
        ("Thêm alone vào phép so sánh đồng ý hoàn toàn.",
         "Thêm alone vào phía tài liệu viết làm nhẹ phía đối lập, biến đồng ý hoàn toàn thành so sánh không công bằng."),
        ("Minh họa phải ủng hộ đúng phía: ví dụ kết thúc bằng tra hồi ký cho thấy phim chưa đủ, lệch phía đồng ý phần lớn.",
         "Minh họa phải ủng hộ đúng phía: ví dụ kết thúc bằng tra hồi ký cho thấy phim chưa đủ, nên không đỡ được lập trường đồng ý phần lớn."),
    ],
    "de49": [
        ("Đánh đồng selective admission với ability grouping.",
         "Đánh đồng tuyển chọn đầu vào theo năng lực (selective admission) với phân nhóm trong lớp (ability grouping): hai cơ chế khác nhau."),
        ("Hệ quả thân 2 câu 4 'produce top performers' nhảy cóc, không nối cơ chế khớp mức thách thức.",
         "Nói trường tuyển chọn tạo ra học sinh giỏi nhất mà không nối cơ chế khớp mức thách thức là nhảy cóc lập luận."),
        ("Minh họa thân 2 câu 5 là nhóm tạm thời trong lớp, không minh họa tuyển chọn vào trường.",
         "Minh họa nhóm tạm thời trong lớp không minh họa được tuyển chọn vào trường; ví dụ phải gắn với đầu vào của trường tuyển chọn."),
        ("VI thân 2 câu 2 quan điểm B: 'chúng' cho students và 'tài năng đa dạng' dịch cứng diverse talents.",
         "Tránh dịch students thành 'chúng' và diverse talents thành 'tài năng đa dạng' một cách cứng nhắc."),
    ],
    "de57": [
        ("Chức năng câu thân 1 câu 4 ghi sai, cụm từ then chốt rỗng.",
         "Câu về tiêu chuẩn chung là câu cơ chế, không phải câu cân trọng lượng."),
        ("Nhãn chức năng phải khớp câu: câu cơ chế diễn đàn chung không phải câu cân trọng lượng, và cụm từ then chốt phải có nguyên văn trong câu.",
         "Câu về diễn đàn chung là câu cơ chế, không phải câu cân trọng lượng."),
    ],
    "de41": [
        ("Mainly/chiefly ở cả hai vế chỉ dùng khi đã cân nhắc: bản này giữ tương phản nhưng ghi chú primary purpose gốc thuộc phía giáo dục.",
         "Chiefly chỉ gắn với phía giáo dục như primary purpose trong đề; không thêm mainly vào phía giải trí."),
    ],
    "de71": [
        ("Cars must also be regulated là nhượng bộ, chưa phải không đồng ý phần lớn nếu thiếu phủ định instead of.",
         "Nói ô tô cũng phải được điều tiết mới là nhượng bộ; lập trường không đồng ý phần lớn phải phủ định rõ phép thay thế instead of/rather than."),
    ],
    "de83": [
        ("Tự nhận không bị ảnh hưởng được dùng làm bằng chứng không bị ảnh hưởng.",
         "Việc người mua tự nhận không bị ảnh hưởng không phải bằng chứng họ không bị ảnh hưởng; ví dụ phải gắn với tiêu chí mua rõ ràng."),
    ],
    "de87": [
        ("Đổi thành remote working là normal feature: mất xu hướng more và daily travel.",
         "Đổi làm việc tại nhà thành remote working nói chung làm mất phạm vi tại nhà, xu hướng more và việc đi lại mỗi ngày."),
        ("Nêu blur boundary ở intro nhưng Thân bài 1 không triển khai: hứa hẹn không trả.",
         "Nêu ranh giới công việc-đời sống bị mờ ở mở bài thì thân bài phải triển khai ý đó, không hứa rồi bỏ."),
    ],
    "de95": [
        ("Đổi not essential thành unnecessary rồi bác bỏ bản mạnh hơn đề.",
         "Đổi not essential (không thiết yếu) thành unnecessary (không cần thiết) rồi bác bỏ là tranh luận với mệnh đề mạnh hơn đề."),
    ],
    "de103": [
        ("Kết luận outweigh khi đề không hỏi.",
         "Kết luận cân lợi ích nặng hơn bất lợi khi đề chỉ hỏi thảo luận hai mặt, không hỏi outweigh."),
    ],
    "de111": [
        ("Giải pháp chỉ từ employer/government, thiếu phía cá nhân/gia đình.",
         "Giải pháp chỉ từ người sử dụng lao động/chính phủ là thiếu phía cá nhân và gia đình."),
    ],
}

# Generic learner-Vietnamese cleanup for analysis/pitfalls/notes.
NOTE_REGEX = [
    (r"mở bài câu lập trường", "câu lập trường ở mở bài"),
    (r"thân (\d) câu (\d)(?:–thân \1 câu (\d))?", lambda m: f"câu {m.group(2)}" + (f"–{m.group(3)}" if m.group(3) else "") + f" của thân bài {m.group(1)}"),
    (r"[Tt]hân bài (\d) câu (\d)", r"câu \2 của thân bài \1"),
    (r"cụm từ then chốt", "cụm then chốt"),
    (r"'i firmly believe'", "'I firmly believe'"),
    (r"cụm then chốt rỗng", "không có cụm then chốt trong câu mẫu"),
    (r"cụm then chốt sai", "cụm then chốt không khớp câu mẫu"),
    (r"cụm then chốt bị cắt", "cụm then chốt bị cắt cụt"),
    (r"không nguyên văn", "không xuất hiện nguyên văn trong câu mẫu"),
    (r"báo trước lệch", "phần báo trước không khớp thân bài"),
    (r"hướng lập luận thay thế", "hướng lập luận khác"),
    (r"dùng chung câu", "dùng lại cùng một câu"),
    (r"\bsimilar\b", "câu dùng lại"),
    (r"\balternative\b", "hướng thay thế"),
    (r"\bdefault\b", "mặc định"),
    (r"\bsynthesis\b", "tổng hợp"),
    (r"\bintro\b", "mở bài"),
    (r"\bbody\b", "thân bài"),
    (r"(?<![A-Za-zÀ-ỹ])VI(?![A-Za-zÀ-ỹ])", "bản dịch tiếng Việt"),
    (r"(?<![A-Za-zÀ-ỹ])EN(?![A-Za-zÀ-ỹ])", "câu tiếng Anh"),
    (r"\bposition\b", "lập trường"),
    (r"\bstance\b", "lập trường"),
    (r"\bverdict\b", "phán quyết"),
    (r"Discuss both views", "Thảo luận hai quan điểm"),
    (r"\bopinion\b", "ý kiến riêng"),
    (r"\bview\b", "quan điểm"),
    (r"khớp thân bài", "khớp với thân bài"),
]

def clean_note(text, pid):
    out = text
    for old, new in NOTE_FIXES.get(pid, []):
        if old in out:
            out = out.replace(old, new)
            bump("note_hand_fix", f"{pid}: {new[:80]}")
    for pat, repl in NOTE_REGEX:
        flags = 0 if "VI(?!" in pat or "EN(?!" in pat else re.I
        new = re.sub(pat, repl, out, flags=flags)
        if new != out:
            bump("note_meta_clean", f"{pid}: {new[:80]}")
            out = new
    return out

# ---------------------------------------------------------------- idea/title
IDEA_PREFIX = re.compile(
    r"^(Lý do trực tiếp|Lý do bổ sung|Cơ chế|Hệ quả|Luận điểm chính|Diễn đạt lại đề|"
    r"Lập trường của bài|Khép lập luận|Cân trọng lượng|Minh họa|Cụ thể hóa|"
    r"Tổng hợp Position C|Tổng hợp hai phía|Kết luận [AB]|Lập trường [AB]|"
    r"Quan điểm ngược lại|Quan điểm đối lập|Quan điểm thứ nhất|Quan điểm thứ hai|"
    r"Intro|Kết|Thân bài \d|Xu hướng|Topic body\d|So sánh có kiểm soát|Ví dụ|"
    r"Quan điểm này|Tổng hợp vị trí tích hợp)\s*:\s*")
IDEA_META = re.compile(
    r"Position [ABC]|do người viết sở hữu|khớp thân bài|khớp body|báo trước|"
    r"\bintro\b|\bbody\b|\bslot\b|\broute\b|cụm (từ )?then chốt|Topic body|"
    r"^VI\b|^Primary\b|\boutweigh\b|ở primary\b|ở integrated\b|"
    r"giữ đủ phạm vi đề|đúng phạm vi|khôi phục firmly|Tổng hợp vị trí tích hợp|"
    r"\blargely\b|\bcompletely\b|^đề:|^luận điểm:|^kết luận\b|\bCSR\b", re.I)

def gist(vi):
    """First clause of the VI sentence; never cut mid-phrase. A long
    clause is shortened only at a comma boundary, otherwise kept whole."""
    s = re.sub(r"\s+", " ", (vi or "").strip()).rstrip(".")
    for sep in ("; ", " — ", ", vì ", ", nên ", ", trong khi ", ", nhưng ", ": "):
        if sep in s and len(s.split(sep)[0].split()) >= 6:
            s = s.split(sep)[0]
            break
    if len(s.split()) > 22 and "," in s:
        parts = s.split(", ")
        kept = parts[0]
        for part in parts[1:]:
            if len((kept + ", " + part).split()) > 22:
                break
            kept = kept + ", " + part
        if len(kept.split()) >= 6:
            s = kept
    return s.rstrip(",;: ")

def clean_idea(idea, vi, pid, title=""):
    """Idea must be a gist, not the full VI sentence, not a truncated
    prefix of it (check.js guard), and free of meta leaks. A gist taken
    from the start of the VI sentence keeps its function label so it is
    not a bare prefix."""
    out = (idea or "").strip().replace("Tổng hợp Position C", "Tổng hợp hai phía")
    core = IDEA_PREFIX.sub("", out)
    vi_norm = re.sub(r"\s+", " ", (vi or "").strip()).rstrip(".").lower()
    core_norm = re.sub(r"\s+", " ", core).rstrip(".").lower()
    label = (title or "").replace("Tổng hợp Position C", "Tổng hợp hai phía").strip() or "Ý chính"
    if IDEA_META.search(out) or not core:
        bump("idea_meta_rebuilt", f"{pid}: {label}: {gist(vi)[:60]}")
        return f"{label}: {gist(vi)}"
    if core_norm == vi_norm or (core_norm and vi_norm.startswith(core_norm)):
        bump("idea_full_vi_gisted", f"{pid}: {label}: {gist(vi)[:60]}")
        return f"{label}: {gist(vi)}"
    if out != core and len(core.split()) > 18:
        bump("idea_long_gisted", f"{pid}: {label}: {gist(vi)[:60]}")
        return f"{label}: {gist(vi)}"
    return out

def clean_title(title, pid):
    if title and "Position C" in title:
        bump("position_c_title", f"{pid}: {title} -> Tổng hợp hai phía")
        return title.replace("Tổng hợp Position C", "Tổng hợp hai phía")
    return title

# ------------------------------------------------------------- text applying
def apply_text_fixes(obj, fixes, pid, fields=None):
    """Recursively replace old->new in string values (skips source fields)."""
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            if k.startswith("source") or k in ("route", "slot", "section", "mark"):
                continue
            if isinstance(v, str):
                if fields and k not in fields:
                    continue
                nv = v
                for old, new in fixes:
                    if old != new and old in nv:
                        nv = nv.replace(old, new)
                if nv != v:
                    bump("named_text_fix", f"{pid}: {nv[:70]}")
                    obj[k] = nv
            else:
                apply_text_fixes(v, fixes, pid, fields)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, str):
                nv = v
                for old, new in fixes:
                    if old != new and old in nv:
                        nv = nv.replace(old, new)
                if nv != v:
                    bump("named_text_fix", f"{pid}: {nv[:70]}")
                    obj[i] = nv
            else:
                apply_text_fixes(v, fixes, pid, fields)

CLOZE_RETARGET = {
    ("de71", "intro1"): ("argue", "verb_pattern", ["argue", "contend", "maintain"],
                         "Động từ chính đi với mệnh đề that ngay sau chỗ trống."),
    ("de83", "b2s4"): ("base", "collocation_head", ["base"],
                       "Động từ đi với a purchase on need and price trong câu mẫu."),
    ("de83", "b1s4"): ("base", "collocation_head", ["base"],
                       "Động từ đi với a purchase on need and price trong câu mẫu."),
    ("de103", "b1s1"): ("provide", "collocation_head", ["provide", "offer"],
                        "Động từ kết hợp với valuable life experience trong câu mẫu."),
    # span "working" would cut inside the cue phrase "working from home"
    ("de87", "b2s1"): ("offers", "collocation_head", ["offers", "provides"],
                       "Động từ kết hợp với substantial flexibility trong câu mẫu."),
}

def relocate_cloze(stance, pid):
    for sl, t3 in zip(stance["slots"], stance["tab3_sentence_structure"]):
        t3["example_en"] = sl["en"]
        cloze = t3.get("cloze")
        if cloze and cloze.get("span"):
            text = cloze["span"].get("text", "")
            cur = cloze["span"].get("start", -1)
            forced = CLOZE_RETARGET.get((pid, sl["slot"]))
            if forced and text != forced[0] and forced[0] in sl["en"]:
                ntext, target, answers, hint = forced
                start = sl["en"].find(ntext)
                cloze["span"] = {"start": start, "end": start + len(ntext), "text": ntext}
                cloze["target"] = target
                cloze["answers"] = answers
                cloze["hintVi"] = hint
                bump("cloze_retargeted", f"{pid}/{sl['slot']}: {text} -> {ntext}")
                continue
            if sl["en"][cur:cur + len(text)] == text:
                continue
            start = sl["en"].find(text)
            if start >= 0:
                if cloze["span"].get("start") != start:
                    cloze["span"]["start"] = start
                    cloze["span"]["end"] = start + len(text)
                    bump("cloze_span_relocated", f"{pid}/{sl['slot']}: {text}")
            elif (pid, sl["slot"]) in CLOZE_RETARGET:
                ntext, target, answers, hint = CLOZE_RETARGET[(pid, sl["slot"])]
                start = sl["en"].find(ntext)
                cloze["span"] = {"start": start, "end": start + len(ntext), "text": ntext}
                cloze["target"] = target
                cloze["answers"] = answers
                cloze["hintVi"] = hint
                bump("cloze_retargeted", f"{pid}/{sl['slot']}: {text} -> {ntext}")
            else:
                bump("cloze_span_missing", f"{pid}/{sl['slot']}: {text!r} not in en")
                print(f"  CLOZE MISSING {pid}/{sl['slot']}: {text!r} :: {sl['en'][:110]}")


CUE_FALLBACK = [
    ("same penalties as adults", ["same penalties as adults"]),
    ("selective admission by academic ability", ["selective admission by academic ability"]),
    ("attainment range of an admitted class", ["attainment range"]),
    ("selective school can set mathematics work", ["selective school", "demanding level"]),
    ("base a purchase on need and price", ["clear criteria", "base a purchase on"]),
]

def cue_fallback(en):
    for needle, cues in CUE_FALLBACK:
        if needle in en:
            return cues
    return []

def repair_assembly_cues(stance, pid):
    """After an English sentence change, assembly chunks must still
    reconstruct it and cue words must occur in it."""
    for sl, t3 in zip(stance["slots"], stance["tab3_sentence_structure"]):
        t3["formula"] = sl["structure"]
        words = [w for w in sl.get("words", []) if w.lower() in sl["en"].lower()] or cue_fallback(sl["en"])
        if words != sl.get("words", []):
            bump("cue_words_fixed", f"{pid}/{sl['slot']}: {sl.get('words')} -> {words}")
            sl["words"] = words
        asm = t3.get("assembly")
        if not asm or isinstance(asm, list):
            continue
        joined = " ".join(ch["text"] for ch in asm["chunks"])
        norm = lambda x: re.sub(r"\s+", " ", x).strip().rstrip(".")
        if norm(joined) == norm(sl["en"]):
            continue
        text = sl["en"].strip().rstrip(".")
        parts = re.split(r"(?<=[,;])\s+", text)
        if len(parts) < 3:
            parts = re.split(r"\s+(?=(?:and|but|while|because|although|whereas|so that|rather than|instead of)\b)", text)
        while len(parts) < 3:  # validator requires 3-6 chunks
            i = max(range(len(parts)), key=lambda j: len(parts[j].split()))
            w = parts[i].split()
            if len(w) < 2:
                break
            mid = len(w) // 2
            parts[i:i + 1] = [" ".join(w[:mid]), " ".join(w[mid:])]
        while len(parts) > 6:
            i = min(range(len(parts) - 1),
                    key=lambda j: len(parts[j].split()) + len(parts[j + 1].split()))
            parts[i:i + 2] = [parts[i] + " " + parts[i + 1]]
        chunks = [{"id": f"c{i+1}", "role": "main_clause", "text": part}
                  for i, part in enumerate(parts) if part]
        t3["assembly"] = {
            "chunks": chunks,
            "precedence": [[chunks[i]["id"], chunks[i + 1]["id"]]
                           for i in range(len(chunks) - 1)],
            "movable": [], "equivalent": [],
        }
        bump("assembly_rebuilt", f"{pid}/{sl['slot']}: {len(chunks)} chunks")

# ------------------------------------------------------------------- tab4
SECTION_LABEL = {"intro": "Mở bài", "body1": "Thân bài 1", "body2": "Thân bài 2",
                 "conclusion": "Kết bài"}

def tab4_chain(stance):
    by_section = {}
    order = []
    for sl in stance["slots"]:
        sec = sl["section"]
        if sec not in by_section:
            by_section[sec] = []
            order.append(sec)
        g = gist(IDEA_PREFIX.sub("", sl["idea"])) if sl["idea"] else gist(sl["vi"])
        if g:
            by_section[sec].append(g[0].lower() + g[1:] if len(g) > 1 else g)
    lines = []
    for sec in order:
        label = SECTION_LABEL.get(sec, sec)
        chain = " → ".join(by_section[sec])
        if sec == "conclusion":
            lines.append(f"{label} khép lại lập trường ở mở bài: {chain}.")
        else:
            lines.append(f"{label}: {chain}.")
    return lines

# --------------------------------------------------------------------- main
def main():
    academic = json.loads((ROOT / "academic-v2.json").read_text(encoding="utf-8"))
    source = json.loads((ROOT / "2025.json").read_text(encoding="utf-8"))

    for p in academic["prompts"]:
        if p["year"] != 2025:
            continue
        pid = p["id"]
        fixes = TEXT_FIXES.get(pid, [])

        # title (de87) + named text fixes in slots/tab3/vocab/tab1 notes
        if fixes:
            apply_text_fixes(p, fixes, pid)
            if pid in source:
                apply_text_fixes(source[pid], fixes, pid)
                if "title" in source[pid]:
                    source[pid]["title"] = p["title"]

        # --- topic pair: condition translation, relation, gloss, vocab sync
        tp = p.get("topic_pair_correction") or {}
        if tp:
            if pid in COND_VI and not VI_CHARS.search(tp.get("near_synonym_conditions", "")):
                tp["near_synonym_conditions"] = COND_VI[pid]
                bump("pair_condition_translated", f"{pid}: {COND_VI[pid][:70]}")
            if pid == "de29" and tp.get("vi") == "tội phạm vị thành niên":
                tp["vi"] = "tội phạm ở người trẻ"
                bump("de29_gloss", "de29 youth crime vi -> tội phạm ở người trẻ")
            new_rel = normalise_relation(tp.get("relation"), tp.get("near_synonym_conditions"))
            if new_rel != tp.get("relation"):
                bump("pair_relation_fixed",
                     f"{pid}: {tp.get('relation')} -> {new_rel} ({tp.get('term')} / {tp.get('near_synonym')})")
                tp["relation"] = new_rel
            for v in p["tab2_vocabulary"]:
                if v["term"] == tp["term"] and v.get("near_synonym") == tp.get("near_synonym"):
                    if v.get("near_synonym_conditions") != tp["near_synonym_conditions"]:
                        v["near_synonym_conditions"] = tp["near_synonym_conditions"]
                        bump("vocab_condition_synced", f"{pid}: {v['term']}")

        # --- tab1 analysis/pitfalls/notes
        para = p["tab1_paraphrase"]
        for field in ("analysis", "pitfalls"):
            para[field] = [clean_note(t, pid) for t in para.get(field, [])]
        for alt in para.get("paraphrases", []):
            if alt.get("note"):
                alt["note"] = clean_note(alt["note"], pid)

        # --- stances: titles, ideas, position, tab4
        for key, stance in p["stances"].items():
            for sl in stance["slots"]:
                sl["title"] = clean_title(sl["title"], pid)
                sl["idea"] = clean_idea(sl["idea"], sl["vi"], pid, sl["title"])
            for t3 in stance["tab3_sentence_structure"]:
                if t3.get("function"):
                    t3["function"] = clean_title(t3["function"], pid)
            relocate_cloze(stance, pid)
            repair_assembly_cues(stance, pid)

            pos = (stance.get("position") or "").strip()
            intro2 = next((sl for sl in stance["slots"] if sl["slot"] == "intro2"), None)
            truncated = (
                not pos.endswith(".")
                or (pos and pos[0].islower())
                or re.search(r"Position [ABC]|\bstance\b|\bverdict\b|do người viết sở hữu|"
                             r"^Mở bài:|^Thân bài \d:|khớp (body|thân bài)|VI khôi phục", pos, re.I)
            )
            if truncated and intro2 and intro2["vi"].strip():
                stance["position"] = intro2["vi"].strip()
                bump("position_rebuilt", f"{pid}/{key}: {stance['position'][:80]}")

            new_chain = tab4_chain(stance)
            if new_chain != stance.get("tab4_argument_chain"):
                bump("tab4_regenerated", f"{pid}/{key}: {new_chain[0][:80] if new_chain else ''}")
                stance["tab4_argument_chain"] = new_chain

    # --- 2025.json records: title/idea cleanup (incl. alt routes)
    def walk_records(obj, pid):
        if isinstance(obj, dict):
            if "en" in obj and "idea" in obj:
                if obj.get("words"):
                    kept = [w for w in obj["words"] if w.lower() in obj["en"].lower()] or cue_fallback(obj["en"])
                    if kept != obj["words"]:
                        bump("cue_words_fixed", f"{pid}: {obj['words']} -> {kept}")
                        obj["words"] = kept
                if obj.get("title"):
                    obj["title"] = clean_title(obj["title"], pid)
                obj["idea"] = clean_idea(obj["idea"], obj.get("vi", ""), pid, obj.get("title", ""))
            for v in obj.values():
                walk_records(v, pid)
        elif isinstance(obj, list):
            for v in obj:
                walk_records(v, pid)
    for pid, topic in source.items():
        walk_records(topic, pid)

    (ROOT / "academic-v2.json").write_text(
        json.dumps(academic, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "2025.json").write_text(
        json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("round3_2025 counts:")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")
        if k in examples:
            print(f"    e.g. {examples[k]}")

if __name__ == "__main__":
    main()
