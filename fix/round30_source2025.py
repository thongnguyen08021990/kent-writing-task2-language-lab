#!/usr/bin/env python3
"""Round-30 SOURCE-2025 fixes. Owns ONLY 2025.json (+ this script).
No commit/push, no overlay/JS edits; integrator syncs from source.

(1) intro1 near-verbatim vs question: scanned all 115 topics
(116 unique intro1; de32 has two). Detector: token SequenceMatcher
vs question minus generic task instruction, plus longest verbatim
token run. Rewrite set = similarity >= 0.65 OR run >= 10 OR the
Round-24 flagged list (de46 excluded: tab1 overlay). 55 topics,
every stance copy. Each rewrite restructures voice/order/
nominalisation, preserving task, scope and attribution, with
EN+VI+idea+words+structure consistent (idea = paraphrase label +
VI; words are verbatim EN cues in EN order; structure blanks
single content nouns only, avoiding masked participles/
complementisers/subjects per check.js collapse rules).

(2) idea/function contradictions: example marker on non-example
titles (de3/de108 Ly do, Cu the hoa x6, de38 He qua) stripped in
EN+VI+structure so title/idea/function agree; de28 b2s2 'On the
positive side' after a mixed-effects head is specification, not
a direct reason -> Cu the hoa (title+idea); de37 Tong hop on a
justification -> Can trong luong; non-integrated Tong hop that is
a recommendation (de60/de71/de112/de113, incl. de112 both) ->
Khuyen nghi; de54 integrated b1s5 idea described the wrong
example (food festival) -> design-firm idea; de64 idea softened
'only' to 'begin at home' -> restored 'only'; corpus idea-prefix
vs title scan found one more (de16 Co che prefix on Ly do bo
sung) -> prefix aligned.

(3) Minors: de16 largely_agree intro2 'firmly/undoubtedly' with
no degree -> largely degree stated; de38 false claim that
training/publicity only influence drivers already on the road ->
training can reach people before they drive, but cannot remove
the exposure risk; de52 completely_disagree intro2 (+conclusion)
forecast mitigation absent from primary body2 -> forecast
aligned to services/opportunities in the primary routes;
de112 Tong hop -> Khuyen nghi (above).

(E) Words-cue fragments: named de41 trade-routes cut, de34 stem,
de46 allowing/whether, de45 lets, de52 route-label fragment,
plus corpus severed-pattern scan (trailing stem/lets/rather/
become/negotiate/designed/only/not-only/challenging/superseded/
shared, allowing/whether + NP with no predicate, whole-sentence
cues de36/de112, long cues cut before their complement de13/
de20/de27/de35/de39/de94, de80/de81/de17/de4). Each replaced
with clean verbatim cue(s) in EN order, non-overlapping.
Constrained: complete predicate/NP cues left alone.

Idempotent: exact-value sets and substring strips are stable;
detectors printed before/after (intro similarity max/mean over
rewritten set and corpus, idea-prefix mismatches, example-marker
mismatches, severed-cue count, cue missing/order/overlap in
touched records).
"""
import collections
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "2025.json").read_text(encoding="utf-8"))
counts = collections.Counter()
changes = []
aux_changed = set()
warnings = []
DRY = "--dry-run" in sys.argv


def records(de=None):
    for d, topic in DATA.items():
        if de and d != de:
            continue
        for st, sv in topic["stances"].items():
            for sec, val in sv.items():
                if sec in ("route_labels", "route_guidance"):
                    continue
                if sec in ("intro", "conclusion"):
                    for slot, rec in val.items():
                        yield f"{d}/{st}/{sec}/{slot}", rec
                else:
                    for rt, slots in val.items():
                        for slot, rec in slots.items():
                            yield f"{d}/{st}/{sec}/{rt}/{slot}", rec


def set_field(path, rec, field, new):
    if rec[field] != new:
        rec[field] = new
        counts[field] += 1
        if field in ("en", "vi", "title", "label"):
            changes.append((path, field))
        else:
            aux_changed.add((path, field))


def set_record(de, st, sec, rt, slot, **fields):
    sv = DATA[de]["stances"][st]
    rec = sv[sec][slot] if rt == "-" else sv[sec][rt][slot]
    path = f"{de}/{st}/{sec}/{slot}" if rt == "-" \
        else f"{de}/{st}/{sec}/{rt}/{slot}"
    for field, new in fields.items():
        set_field(path, rec, field, new)


# ------------------------------------------------------------ intro1
# de: (en, vi, words, structure-blank substrings)
INTRO = {
 "de3": ("It is argued that practical, job-focused training "
   "deserves a larger share of public funding than university "
   "study does.",
   "Có ý kiến cho rằng đào tạo thực tiễn, hướng tới việc làm xứng "
   "đáng nhận phần ngân sách công lớn hơn so với học đại học.",
   ["job-focused training", "larger share of public funding"],
   ["share", "study"]),
 "de5": ("Households in many countries now own a widening array "
   "of appliances, from rice cookers and microwave ovens to "
   "televisions.",
   "Hộ gia đình ở nhiều nước nay sở hữu ngày càng nhiều loại "
   "thiết bị, từ nồi cơm điện và lò vi sóng tới tivi.",
   ["widening array of appliances", "rice cookers"],
   ["Households", "appliances", "televisions"]),
 "de8": ("It is sometimes argued that parents ought to "
   "prioritise children's study time over physical activity.",
   "Đôi khi có ý kiến cho rằng cha mẹ nên ưu tiên thời gian học "
   "của trẻ hơn hoạt động thể chất.",
   ["prioritise children's study time", "physical activity"],
   ["parents", "time", "activity"]),
 "de13": ("Public money, it is suggested, should be used for "
   "artworks in shared spaces, such as paintings and statues, "
   "so that urban areas become pleasanter places to live.",
   "Có ý kiến đề xuất tiền công nên được dùng cho tác phẩm nghệ "
   "thuật ở không gian chung, chẳng hạn tranh và tượng, để khu "
   "vực đô thị trở thành nơi sống dễ chịu hơn.",
   ["artworks in shared spaces", "pleasanter places to live"],
   ["money", "artworks", "areas"]),
 "de14": ("Some cities are turning parks and other open land "
   "into community gardens where residents grow fruit and "
   "vegetables for themselves.",
   "Một số thành phố đang biến công viên và đất trống khác thành "
   "vườn cộng đồng nơi cư dân tự trồng rau quả.",
   ["community gardens", "grow fruit and vegetables"],
   ["cities", "parks", "gardens"]),
 "de16": ("Between finishing school and beginning a degree, "
   "some young people take a job while others travel; the former "
   "option is said to prepare them better for adult life.",
   "Giữa lúc học xong phổ thông và bắt đầu học đại học, một số "
   "người trẻ đi làm trong khi số khác đi du lịch; lựa chọn đầu "
   "được cho là chuẩn bị tốt hơn cho đời sống trưởng thành.",
   ["finishing school", "prepare them better for adult life"],
   ["school", "degree", "job"]),
 "de20": ("A leader's most valuable asset, it is claimed, is "
   "intelligence.",
   "Tài sản quý giá nhất của một nhà lãnh đạo, theo một quan "
   "điểm, là trí tuệ.",
   ["most valuable asset", "intelligence"],
   ["leader's", "asset", "intelligence"]),
 "de27": ("Most people rely heavily on news, yet negative "
   "stories dominate coverage, which raises questions about its "
   "importance, the reasons for that emphasis, and whether more "
   "positive reporting is needed.",
   "Hầu hết mọi người phụ thuộc nhiều vào tin tức, nhưng tin "
   "tiêu cực chiếm ưu thế trong nội dung đưa tin, đặt ra câu hỏi "
   "về tầm quan trọng của nó, lý do cho sự nhấn mạnh ấy, và liệu "
   "có cần đưa tin tích cực nhiều hơn hay không.",
   ["rely heavily on news", "negative stories dominate coverage"],
   ["people", "news", "stories"]),
 "de28": ("Long absences from family, for employment or other "
   "reasons, are becoming more common, and both their causes "
   "and their effects on those involved deserve examination.",
   "Việc xa gia đình trong thời gian dài, vì việc làm hoặc lý do "
   "khác, đang trở nên phổ biến hơn, và cả nguyên nhân lẫn tác "
   "động của nó lên những người liên quan đều cần được xem xét.",
   ["Long absences from family", "deserve examination"],
   ["absences", "family", "employment"]),
 "de33": ("Traditional guidance from older generations on how "
   "to live, think and behave is, some argue, of little use in "
   "preparing the young for contemporary life.",
   "Sự hướng dẫn truyền thống từ thế hệ lớn tuổi về cách sống, "
   "cách nghĩ và cách ứng xử, theo một số người, ít hữu ích trong "
   "việc chuẩn bị cho người trẻ bước vào đời sống hiện đại.",
   ["Traditional guidance", "preparing the young"],
   ["guidance", "generations", "life"]),
 "de34": ("Prison is the usual response to offending in many "
   "countries, although better schooling is presented by some "
   "as a more effective route to lower crime.",
   "Nhà tù là cách ứng phó thường thấy với hành vi phạm tội ở "
   "nhiều nước, dù giáo dục tốt hơn được một số người xem là con "
   "đường hiệu quả hơn để giảm tội phạm.",
   ["usual response to offending", "more effective route"],
   ["Prison", "response", "crime"]),
 "de35": ("Attempts by tourists in recent years to protect "
   "local culture and environments sit uneasily with the claim "
   "that genuinely responsible tourism is impossible.",
   "Những nỗ lực của du khách trong những năm gần đây nhằm bảo "
   "vệ văn hóa và môi trường địa phương khó dung hòa với khẳng "
   "định rằng du lịch thực sự có trách nhiệm là không thể.",
   ["protect local culture", "genuinely responsible tourism"],
   ["tourists", "culture", "tourism"]),
 "de36": ("Print newspapers and television bulletins are "
   "losing audiences to online sources of world news.",
   "Báo in và bản tin truyền hình đang mất khán giả vào tay các "
   "nguồn tin thế giới trực tuyến.",
   ["losing audiences", "online sources of world news"],
   ["newspapers", "bulletins", "audiences"]),
 "de37": ("Serious offending by teenagers, it is argued, "
   "should attract exactly the penalties imposed on adults.",
   "Hành vi phạm tội nghiêm trọng của thanh thiếu niên, theo một "
   "quan điểm, nên chịu đúng mức phạt áp dụng cho người trưởng "
   "thành.",
   ["Serious offending by teenagers", "penalties imposed on adults"],
   ["teenagers", "penalties", "adults"]),
 "de38": ("Raising the age at which people may legally drive "
   "cars or motorbikes is presented as the single most "
   "effective road-safety measure.",
   "Nâng độ tuổi được phép lái ô tô hoặc xe máy hợp pháp được xem "
   "là biện pháp an toàn giao thông hiệu quả nhất.",
   ["legally drive cars or motorbikes",
    "single most effective road-safety measure"],
   ["age", "cars", "measure"]),
 "de39": ("For safety on public roads, some specialists would "
   "require cyclists to pass a test first.",
   "Vì an toàn trên đường công cộng, một số chuyên gia muốn yêu "
   "cầu người đi xe đạp phải vượt qua bài kiểm tra trước.",
   ["safety on public roads", "pass a test first"],
   ["safety", "roads", "cyclists"]),
 "de40": ("Free town libraries are defended by some and "
   "dismissed by others as an unnecessary expense in the "
   "internet age, when information is available online.",
   "Thư viện thị trấn miễn phí được một số người ủng hộ và bị "
   "người khác xem là khoản chi không cần thiết trong thời đại "
   "internet, khi thông tin có sẵn trực tuyến.",
   ["Free town libraries", "unnecessary expense"],
   ["libraries", "expense", "information"]),
 "de42": ("Artistic creation is open to everyone, some "
   "maintain, whereas others regard ability in art as an inborn "
   "gift possessed by only a minority.",
   "Sáng tạo nghệ thuật mở ra cho mọi người, một số người khẳng "
   "định, trong khi người khác xem khả năng nghệ thuật là món "
   "quà bẩm sinh chỉ thiểu số có được.",
   ["Artistic creation", "inborn gift"],
   ["creation", "ability", "gift"]),
 "de44": ("Sport is either an important social institution or "
   "merely a pastime for some, depending on the viewpoint taken.",
   "Thể thao hoặc là một thiết chế xã hội quan trọng hoặc chỉ là "
   "thú tiêu khiển đối với một số người, tùy quan điểm được chọn.",
   ["important social institution", "merely a pastime"],
   ["Sport", "institution", "pastime"]),
 "de47": ("Staging an international sporting event can "
   "benefit the host nation, although harmful consequences are "
   "also possible.",
   "Đăng cai một sự kiện thể thao quốc tế có thể mang lại "
   "lợi ích cho nước chủ nhà, dù hậu quả có hại cũng có thể xảy ra.",
   ["Staging an international sporting event",
    "harmful consequences"],
   ["event", "nation", "consequences"]),
 "de48": ("Responsibility for diet and health may lie with "
   "individuals, or governments may be expected to make healthy "
   "food and ways of living accessible to all citizens.",
   "Trách nhiệm về chế độ ăn và sức khoẻ có thể thuộc về cá "
   "nhân, hoặc chính phủ có thể được kỳ vọng làm cho thực phẩm "
   "lành mạnh và lối sống lành mạnh đến được với mọi công dân.",
   ["Responsibility for diet and health",
    "accessible to all citizens"],
   ["Responsibility", "diet", "governments"]),
 "de50": ("Electronic storage has made printed books "
   "redundant, some argue, while others still attach importance "
   "to them in the digital age.",
   "Lưu trữ điện tử đã khiến sách in trở nên thừa, một số người "
   "lập luận, trong khi người khác vẫn coi trọng chúng trong "
   "thời đại số.",
   ["Electronic storage", "printed books redundant"],
   ["storage", "books", "importance"]),
 "de52": ("Smartphones, tablets and similar devices have "
   "spread rapidly as communication technology has developed, "
   "leading some to conclude that the drawbacks exceed the "
   "benefits.",
   "Điện thoại thông minh, máy tính bảng và thiết bị tương tự đã "
   "lan rộng nhanh chóng khi công nghệ truyền thông phát triển, "
   "khiến một số người kết luận rằng bất lợi vượt quá lợi ích.",
   ["spread rapidly", "drawbacks exceed the benefits"],
   ["Smartphones", "devices", "technology"]),
 "de53": ("Ending global poverty is possible only through "
   "economic growth, it is claimed, whereas critics would halt "
   "growth because of the environmental harm it causes.",
   "Chấm dứt nghèo đói toàn cầu chỉ có thể nhờ tăng trưởng kinh "
   "tế, theo một khẳng định, trong khi những người phê phán muốn "
   "dừng tăng trưởng vì tổn hại môi trường mà nó gây ra.",
   ["Ending global poverty", "environmental harm"],
   ["poverty", "growth", "critics"]),
 "de54": ("Closer commercial and cultural ties between "
   "nations bring many benefits, some argue, but they may also "
   "erode national identity.",
   "Quan hệ thương mại và văn hoá gần gũi hơn giữa các quốc gia "
   "mang lại nhiều lợi ích, một số người lập luận, nhưng cũng có "
   "thể làm xói mòn bản sắc dân tộc.",
   ["commercial and cultural ties", "erode national identity"],
   ["ties", "nations", "benefits"]),
}
INTRO.update({
 "de57": ("Environmental problems, it is argued, should be "
   "tackled by an international body rather than by individual "
   "national governments.",
   "Các vấn đề môi trường, theo một quan điểm, nên được xử lý "
   "bởi một cơ quan quốc tế thay vì từng chính phủ quốc gia.",
   ["Environmental problems", "international body"],
   ["problems", "body", "governments"]),
 "de58": ("More positive stories, it is argued, should "
   "feature in news reporting.",
   "Những câu chuyện tích cực hơn, theo một quan điểm, nên xuất "
   "hiện trong nội dung đưa tin.",
   ["positive stories", "feature in news reporting"],
   ["stories", "news"]),
 "de59": ("Film and video, some maintain, reveal past ways of "
   "life better than written records do.",
   "Phim và video, một số người khẳng định, cho thấy cách sống "
   "trong quá khứ tốt hơn tài liệu viết.",
   ["past ways of life", "written records"],
   ["Film", "video", "records"]),
 "de60": ("Compulsory foreign-language study is opposed by "
   "some on the grounds that aptitude for languages is "
   "unevenly distributed among pupils.",
   "Việc học ngoại ngữ bắt buộc bị một số người phản đối với lý "
   "do năng khiếu ngôn ngữ phân bố không đều giữa học sinh.",
   ["Compulsory foreign-language study", "aptitude for languages"],
   ["study", "aptitude", "pupils"]),
 "de63": ("Children's behaviour may be shaped more by "
   "television content than by viewing time, or the reverse "
   "may be true.",
   "Hành vi của trẻ có thể bị định hình bởi nội dung truyền "
   "hình nhiều hơn thời gian xem, hoặc ngược lại mới đúng.",
   ["television content", "viewing time"],
   ["behaviour", "content", "time"]),
 "de69": ("Parents, it is argued, should face penalties for "
   "offences committed by their children because responsibility "
   "for the children's conduct lies with them.",
   "Cha mẹ, theo một quan điểm, nên chịu hình phạt vì hành vi "
   "phạm tội của con cái vì trách nhiệm về hành vi của trẻ thuộc "
   "về họ.",
   ["face penalties", "responsibility for the children's conduct"],
   ["Parents", "penalties", "offences"]),
 "de70": ("Because shelter is a basic human need, free "
   "housing should be provided by the state to everyone unable "
   "to pay for it, some argue.",
   "Vì chỗ ở là nhu cầu cơ bản của con người, nhà ở miễn phí nên "
   "được nhà nước cung cấp cho mọi người không đủ khả năng chi "
   "trả, một số người lập luận.",
   ["basic human need", "free housing"],
   ["shelter", "state"]),
 "de71": ("The fuel consumption and pollution associated with "
   "long-haul flights lead some to favour discouraging "
   "discretionary air travel over restricting car use.",
   "Mức tiêu thụ nhiên liệu và ô nhiễm gắn với chuyến bay đường "
   "dài khiến một số người ủng hộ việc làm cho đi lại hàng không "
   "không thiết yếu kém hấp dẫn hơn thay vì hạn chế sử dụng ô tô.",
   ["fuel consumption", "discretionary air travel"],
   ["consumption", "pollution", "flights"]),
 "de73": ("Imitation is a strong human tendency, as the "
   "popularity of consumer goods and fashion demonstrates.",
   "Bắt chước là một xu hướng mạnh của con người, như sự phổ "
   "biến của hàng tiêu dùng và thời trang cho thấy.",
   ["strong human tendency", "popularity of consumer goods"],
   ["Imitation", "tendency", "popularity"]),
 "de77": ("Urban housing shortages can have serious effects, "
   "and government intervention alone, it is argued, can "
   "resolve them.",
   "Tình trạng thiếu nhà ở đô thị có thể gây tác động nghiêm "
   "trọng, và chỉ can thiệp của chính phủ, theo một quan điểm, "
   "mới giải quyết được.",
   ["Urban housing shortages", "government intervention alone"],
   ["shortages", "effects", "intervention"]),
 "de78": ("Widespread use of computers and mobile phones is "
   "said to be eroding people's capacity for face-to-face "
   "communication.",
   "Việc sử dụng rộng rãi máy tính và điện thoại di động được "
   "cho là đang làm xói mòn khả năng giao tiếp trực tiếp của con "
   "người.",
   ["Widespread use of computers", "face-to-face communication"],
   ["computers", "phones", "capacity"]),
 "de79": ("Cars are displacing bicycles in some cities while "
   "cycling gains ground over driving in others, a contrast "
   "whose causes and relative merits need to be assessed.",
   "Ô tô đang thay thế xe đạp ở một số thành phố trong khi đạp "
   "xe giành ưu thế trước lái xe ở nơi khác, một sự tương phản "
   "mà nguyên nhân và giá trị tương đối cần được đánh giá.",
   ["displacing bicycles", "cycling gains ground"],
   ["Cars", "bicycles", "cities"]),
 "de80": ("Fresh water should be available for unrestricted "
   "personal use, some argue, whereas others favour strict "
   "government control over how it is used.",
   "Nước ngọt nên có sẵn cho việc sử dụng cá nhân không hạn chế, "
   "một số người lập luận, trong khi người khác ủng hộ chính phủ "
   "kiểm soát nghiêm cách sử dụng.",
   ["unrestricted personal use", "strict government control"],
   ["water", "use", "control"]),
 "de81": ("Subsidies for fruit and vegetables would make "
   "healthy eating cheaper, some argue, while others prefer "
   "taxing unhealthy food instead.",
   "Trợ giá trái cây và rau quả sẽ làm cho việc ăn uống lành "
   "mạnh rẻ hơn, một số người lập luận, trong khi người khác "
   "thích đánh thuế thực phẩm không lành mạnh thay vào đó.",
   ["Subsidies for fruit and vegetables", "taxing unhealthy food"],
   ["Subsidies", "fruit", "vegetables"]),
 "de84": ("Personal-finance skills such as saving and "
   "budgeting should, it is argued, be taught to every school "
   "pupil.",
   "Kỹ năng tài chính cá nhân như tiết kiệm và lập ngân sách "
   "nên, theo một quan điểm, được dạy cho mọi học sinh.",
   ["Personal-finance skills", "saving and budgeting"],
   ["skills", "pupil"]),
 "de88": ("By 2050, some forecast, teachers and students will "
   "no longer meet for in-person classroom teaching.",
   "Vào năm 2050, một số người dự báo, giáo viên và học sinh sẽ "
   "không còn gặp nhau để dạy học trực tiếp trên lớp.",
   ["no longer meet", "in-person classroom teaching"],
   ["teachers", "students", "classroom"]),
 "de89": ("Extra spending on public transport is favoured by "
   "some, while others regard road building as the best "
   "response to congestion.",
   "Chi thêm cho giao thông công cộng được một số người ủng hộ, "
   "trong khi người khác xem xây đường là cách ứng phó tốt nhất "
   "với ùn tắc.",
   ["Extra spending on public transport", "response to congestion"],
   ["transport", "congestion"]),
 "de90": ("Because health matters greatly to everyone, some "
   "oppose profit-driven provision of medical care; whether "
   "private healthcare's benefits exceed its drawbacks is the "
   "issue.",
   "Vì sức khoẻ rất quan trọng với mọi người, một số người phản "
   "đối việc cung cấp dịch vụ y tế vì lợi nhuận; vấn đề là lợi "
   "ích của y tế tư nhân có vượt quá bất lợi của nó hay không.",
   ["profit-driven provision of medical care",
    "benefits exceed its drawbacks"],
   ["health", "provision", "care"]),
 "de91": ("Removing most cars from city centres would cut "
   "pollution and raise quality of life, it is argued.",
   "Loại bỏ phần lớn ô tô khỏi trung tâm thành phố sẽ cắt giảm "
   "ô nhiễm và nâng cao chất lượng sống, theo một quan điểm.",
   ["city centres", "quality of life"],
   ["cars", "centres", "pollution"]),
 "de93": ("Spending on space-exploration technology is hard "
   "to justify, some argue, when the same funds could be used "
   "more beneficially elsewhere.",
   "Chi tiêu cho công nghệ khám phá không gian khó biện minh, "
   "một số người lập luận, khi cùng số tiền đó có thể được dùng "
   "có lợi hơn ở nơi khác.",
   ["space-exploration technology", "hard to justify"],
   ["technology", "funds"]),
 "de94": ("Elite athletes receive large sums in preparation "
   "for events such as the World Cup and the Olympics in some "
   "countries, although critics would redirect that money "
   "towards children's early participation in sport.",
   "Vận động viên ưu tú nhận khoản tiền lớn để chuẩn bị cho các "
   "sự kiện như World Cup và Olympic ở một số nước, dù những "
   "người phê phán muốn chuyển số tiền đó sang việc trẻ em tham "
   "gia thể thao từ sớm.",
   ["Elite athletes", "early participation in sport"],
   ["athletes", "sums", "events"]),
 "de97": ("Schooling should continue for everyone until they "
   "turn eighteen, it is argued.",
   "Việc học ở trường nên tiếp tục với mọi người cho tới khi họ "
   "đủ mười tám tuổi, theo một quan điểm.",
   ["Schooling should continue", "turn eighteen"],
   ["everyone", "eighteen"]),
 "de98": ("Musicians, painters and writers remain highly "
   "valued despite advances in science and technology, raising "
   "the question of what art reveals about life that those "
   "fields cannot.",
   "Nhạc sĩ, họa sĩ và nhà văn vẫn được trân trọng cao dù khoa "
   "học và công nghệ tiến bộ, đặt ra câu hỏi nghệ thuật cho thấy "
   "điều gì về cuộc sống mà các lĩnh vực ấy không thể.",
   ["remain highly valued", "what art reveals about life"],
   ["Musicians", "painters", "writers"]),
 "de101": ("Effort varies among people in study and work, and "
   "both the reasons for that variation and whether hard work "
   "is invariably beneficial need to be considered.",
   "Mức nỗ lực khác nhau giữa mọi người trong học tập và công "
   "việc, và cả lý do cho sự khác nhau ấy lẫn việc làm việc chăm "
   "có luôn có lợi hay không đều cần được xem xét.",
   ["Effort varies", "invariably beneficial"],
   ["Effort", "people", "study"]),
 "de102": ("Advertising can benefit the economy, some argue, "
   "but others emphasise social harm arising when people feel "
   "dissatisfied with themselves and their possessions.",
   "Quảng cáo có thể mang lại lợi ích cho nền kinh tế, một số "
   "người lập luận, nhưng người khác nhấn mạnh tổn hại xã hội "
   "nảy sinh khi con người cảm thấy bất mãn với bản thân và tài "
   "sản của mình.",
   ["benefit the economy", "social harm"],
   ["economy", "harm"]),
 "de104": ("Large employers commonly rely on interviews when "
   "selecting staff, although their reliability as a basis for "
   "hiring decisions is questioned by some.",
   "Nhà tuyển dụng lớn thường dựa vào phỏng vấn khi chọn nhân "
   "viên, dù độ tin cậy của chúng làm cơ sở cho quyết định tuyển "
   "dụng bị một số người đặt câu hỏi.",
   ["rely on interviews", "hiring decisions"],
   ["employers", "interviews", "staff"]),
 "de105": ("Online access to artworks and historical objects "
   "makes public galleries and museums unnecessary, some claim.",
   "Khả năng xem trực tuyến tác phẩm nghệ thuật và hiện vật lịch "
   "sử khiến phòng trưng bày và bảo tàng công cộng trở nên không "
   "cần thiết, một số người khẳng định.",
   ["Online access to artworks", "historical objects"],
   ["access", "artworks", "objects"]),
 "de108": ("Good relations between countries matter more "
   "than ever as problems with planet-wide effects multiply.",
   "Quan hệ tốt giữa các quốc gia quan trọng hơn bao giờ hết "
   "khi các vấn đề có tác động toàn hành tinh ngày càng nhiều.",
   ["Good relations between countries", "planet-wide effects"],
   ["relations", "countries", "problems"]),
 "de110": ("Growing urban populations increasingly live in "
   "homes offering little or no outdoor space.",
   "Dân số đô thị ngày càng tăng sống trong những ngôi nhà có "
   "ít hoặc không có không gian ngoài trời.",
   ["urban populations", "little or no outdoor space"],
   ["populations", "homes", "space"]),
 "de111": ("A balance between work and the rest of life is "
   "widely valued but rarely achieved, and the obstacles to "
   "achieving it, together with possible remedies, need to be "
   "examined.",
   "Sự cân bằng giữa công việc và phần còn lại của đời sống được "
   "coi trọng rộng rãi nhưng hiếm khi đạt được, và những trở "
   "ngại để đạt được nó, cùng các giải pháp khả thi, cần được "
   "xem xét.",
   ["balance between work and the rest of life",
    "possible remedies"],
   ["balance", "work", "life"]),
})


def intro_rewrites():
    for de, (en, vi, words, blanks) in INTRO.items():
        structure = en
        for b in blanks:
            assert b in structure, (de, b, en)
            structure = structure.replace(b, "[nội dung]", 1)
        assert "[nội dung] [nội dung]" not in structure, de
        for w in words:
            assert w.lower() in en.lower(), (de, w)
        idea = "Diễn đạt lại đề: " + vi.rstrip(".")
        for st in DATA[de]["stances"]:
            set_record(de, st, "intro", "-", "intro1",
                       en=en, vi=vi, idea=idea, words=words,
                       structure=structure)


# ------------------------------------------- idea/function + minors
def strip_example_marker():
    """Example marker on a non-example title: strip marker so
    EN/VI/structure match title+idea (de3, de108, Cu the hoa x6,
    de38 He qua). Minh hoa records untouched."""
    for path, rec in records():
        if rec["title"].startswith("Minh họa"):
            continue
        en = rec["en"]
        new = en
        for old, repl in [(", for instance,", ""),
                          (", for example,", ""),
                          ("For example, ", "")]:
            if old in new:
                new = new.replace(old, repl, 1)
                new = new[0].upper() + new[1:]
                break
        if new != en:
            set_field(path, rec, "en", new)
            vi = rec["vi"]
            for old in ("Chẳng hạn, ", "Ví dụ, "):
                if vi.startswith(old):
                    vi = vi[len(old):]
                    vi = vi[0].upper() + vi[1:]
                    break
            set_field(path, rec, "vi", vi)
            idea = rec["idea"]
            idea = idea.replace(": Ví dụ, ", ": ").replace(
                ": Chẳng hạn, ", ": ")
            if ": " in idea:
                head, tail = idea.split(": ", 1)
                idea = head + ": " + tail[:1].upper() + tail[1:]
            set_field(path, rec, "idea", idea)
            st = rec["structure"]
            for old, repl in [(", for instance,", ""),
                              (", for example,", ""),
                              ("For example, ", "")]:
                if old in st:
                    st = st.replace(old, repl, 1)
                    st = st[0].upper() + st[1:]
                    break
            set_field(path, rec, "structure", st)
            # words cues must stay verbatim; drop marker cues
            set_field(path, rec, "words",
                      [w for w in rec["words"]
                       if w.lower() in new.lower()])


def retitle_by_en(de, en, old_title, new_title, idea_prefix=True):
    for path, rec in records(de):
        if rec["en"] == en and rec["title"] in (old_title, new_title):
            set_field(path, rec, "title", new_title)
            if idea_prefix:
                if rec["idea"].startswith(old_title + ":"):
                    set_field(path, rec, "idea",
                              new_title + rec["idea"][len(old_title):])
                elif rec["idea"].startswith(new_title + ":"):
                    pass
                else:
                    set_field(path, rec, "idea",
                              new_title + ": " + rec["idea"])


def idea_function():
    strip_example_marker()
    # de28 specification: 'On the positive side' specifying the
    # mixed-effects head is not a direct reason.
    retitle_by_en(
        "de28",
        "On the positive side, individuals can develop "
        "independence, broaden their horizons, and pursue better "
        "economic opportunities.",
        "Lý do trực tiếp", "Cụ thể hóa")
    # de37 Tong hop on a justification -> weighing.
    retitle_by_en(
        "de37",
        "From this perspective, the same penalties as adults are "
        "justified for all serious crimes committed by young "
        "people, and any education or rehabilitative support in "
        "custody should not reduce the penalty itself.",
        "Tổng hợp hai phía", "Cân trọng lượng")
    # Non-integrated Tong hop that recommends -> Khuyen nghi.
    for de, en in [
        ("de60", "Language education can offer benefits beyond "
         "fluency, but goals, methods and support should reflect "
         "learners' differing needs."),
        ("de71", "A comprehensive environmental strategy should "
         "address both transport sectors rather than singling "
         "out one."),
        ("de112", "Governments should therefore fund science "
         "generously while protecting a basic level for every "
         "other subject."),
        ("de112", "A comprehensive education system can "
         "therefore prioritise science funding without "
         "abandoning a balanced curriculum."),
        ("de113", "Public money should therefore protect "
         "treatment while treating health promotion as the more "
         "important long-term goal."),
    ]:
        retitle_by_en(de, en, "Tổng hợp hai phía", "Khuyến nghị")
    # de54 integrated b1s5: idea described the wrong example.
    for path, rec in records("de54"):
        if rec["en"].startswith(
                "For example, a local design firm"):
            set_field(path, rec, "idea",
                      "Minh họa: Một công ty thiết kế địa phương "
                      "hợp tác với nhà sản xuất nước ngoài kết hợp "
                      "hiểu biết về vật liệu địa phương với công "
                      "nghệ từ nước ngoài, qua đó có thêm khách "
                      "hàng mới và kỹ năng mới")
    # de64: idea softened 'only' to 'begin at home'.
    for path, rec in records("de64"):
        if "bắt đầu từ nhà" in rec["idea"]:
            set_field(path, rec, "idea",
                      "Luận điểm chính: Người ủng hộ từ thiện chỉ "
                      "trong nước cho rằng tổ chức từ thiện chỉ nên "
                      "giúp người trong nước mình, không gửi viện "
                      "trợ ra nước ngoài")
    # Corpus idea-prefix vs title: de16 Co che prefix.
    for path, rec in records("de16"):
        if rec["idea"].startswith("Cơ chế:") and \
                rec["title"] == "Lý do bổ sung":
            set_field(path, rec, "idea",
                      "Lý do bổ sung:" + rec["idea"][len("Cơ chế:"):])


def minors():
    # de16 largely_agree intro2: firmly/no degree -> largely.
    set_record(
        "de16", "largely_agree", "intro", "-", "intro2",
        en="Although travel can broaden perspectives, I largely "
           "agree that work experience is more useful for adult "
           "life, because it builds career readiness and personal "
           "responsibility in ways a trip usually does not.",
        vi="Dù du lịch có thể mở rộng tầm nhìn, tôi phần lớn đồng "
           "ý rằng kinh nghiệm làm việc hữu ích hơn cho đời sống "
           "trưởng thành, vì nó xây dựng sự sẵn sàng nghề nghiệp "
           "và trách nhiệm cá nhân theo cách một chuyến đi thường "
           "không làm được.",
        idea="Lập trường của bài: Dù du lịch có thể mở rộng tầm "
             "nhìn, tôi phần lớn đồng ý rằng kinh nghiệm làm việc "
             "hữu ích hơn cho đời sống trưởng thành, vì nó xây "
             "dựng sự sẵn sàng nghề nghiệp và trách nhiệm cá nhân "
             "theo cách một chuyến đi thường không làm được",
        words=["largely agree", "career readiness"],
        structure="Although [nội dung] can broaden perspectives, "
                  "I largely agree that work experience is more "
                  "useful for [nội dung] life, because it builds "
                  "career readiness and personal responsibility "
                  "in ways a trip usually does not.")
    # de38 false claim: training only reaches drivers on the road.
    for path, rec in records("de38"):
        if rec["en"].startswith("Training and publicity can only"):
            set_field(path, rec, "en",
                      "Training and publicity can reach people "
                      "before they drive, but they cannot remove "
                      "the risk created when the youngest "
                      "teenagers drive independently, whereas a "
                      "higher age delays that exposure altogether.")
            set_field(path, rec, "vi",
                      "Đào tạo và tuyên truyền có thể tiếp cận mọi "
                      "người trước khi họ lái xe, nhưng không thể "
                      "loại bỏ rủi ro phát sinh khi thiếu niên nhỏ "
                      "tuổi nhất tự lái, trong khi tuổi cao hơn trì "
                      "hoãn hoàn toàn việc tiếp xúc rủi ro đó.")
            set_field(path, rec, "idea",
                      "Lý do trực tiếp: Đào tạo và tuyên truyền có "
                      "thể tiếp cận mọi người trước khi họ lái xe, "
                      "nhưng không thể loại bỏ rủi ro khi thiếu "
                      "niên nhỏ tuổi nhất tự lái, trong khi tuổi "
                      "cao hơn trì hoãn hoàn toàn việc tiếp xúc "
                      "rủi ro đó")
            set_field(path, rec, "words",
                      ["before they drive",
                       "delays that exposure altogether"])
            set_field(path, rec, "structure",
                      "Training and publicity can reach people "
                      "before they drive, but they cannot remove "
                      "the risk created when the youngest "
                      "[nội dung] drive independently, whereas a "
                      "higher age delays that exposure altogether.")
    # de52 completely_disagree: forecast mitigation not in
    # primary body2 -> align forecast (+conclusion) to services
    # and opportunities developed in the primary routes.
    set_record(
        "de52", "completely_disagree", "intro", "-", "intro2",
        en="I completely disagree that the disadvantages "
           "outweigh the advantages, because communication "
           "technology expands access to essential services and "
           "creates economic opportunities for people who would "
           "otherwise be excluded.",
        vi="Tôi hoàn toàn không đồng ý rằng tác hại lớn hơn lợi "
           "ích, vì công nghệ truyền thông mở rộng khả năng tiếp "
           "cận các dịch vụ thiết yếu và tạo cơ hội kinh tế cho "
           "những người vốn sẽ bị loại trừ.",
        idea="Lập trường của bài: Tôi hoàn toàn không đồng ý rằng "
             "tác hại lớn hơn lợi ích, vì công nghệ truyền thông "
             "mở rộng khả năng tiếp cận các dịch vụ thiết yếu và "
             "tạo cơ hội kinh tế cho những người vốn sẽ bị loại trừ",
        words=["essential services", "economic opportunities"],
        structure="I completely disagree that the disadvantages "
                  "outweigh the advantages, because [nội dung] "
                  "expands access to essential services and "
                  "creates economic opportunities for people who "
                  "would otherwise be excluded.")
    set_record(
        "de52", "completely_disagree", "conclusion", "-",
        "conclusion",
        en="I reject the view that communication technology does "
           "more harm than good because access to essential "
           "services and income-earning opportunities creates "
           "substantial benefits for people whom physical "
           "infrastructure often leaves out. I completely "
           "disagree that the disadvantages of communication "
           "technology outweigh its advantages.",
        vi="Tôi phản đối đánh giá rằng công nghệ truyền thông có "
           "hại nhiều hơn lợi, vì khả năng tiếp cận dịch vụ thiết "
           "yếu và cơ hội kiếm thu nhập mang lại lợi ích lớn cho "
           "những người thường bị hạ tầng vật chất bỏ lại. Tôi "
           "hoàn toàn không đồng ý rằng bất lợi của công nghệ "
           "truyền thông lớn hơn lợi ích của nó.",
        idea="Khép lập luận: Tôi phản đối đánh giá rằng công nghệ "
             "truyền thông có hại nhiều hơn lợi, vì khả năng tiếp "
             "cận dịch vụ thiết yếu và cơ hội kiếm thu nhập mang "
             "lại lợi ích lớn cho những người thường bị hạ tầng "
             "vật chất bỏ lại. Tôi hoàn toàn không đồng ý rằng bất "
             "lợi của công nghệ truyền thông lớn hơn lợi ích của nó",
        words=["essential services", "income-earning opportunities"],
        structure="I reject the view that [nội dung] does more "
                  "harm than good because access to essential "
                  "services and income-earning opportunities "
                  "creates substantial benefits for people whom "
                  "physical infrastructure often leaves out. I "
                  "completely disagree that the disadvantages of "
                  "[nội dung] outweigh its advantages.")
    # de52 route-label fragment.
    labs = DATA["de52"]["stances"]["completely_agree"][
        "route_labels"]["body2"]
    old = "Thay thế 2 — mỗi lần trả lời tin nhắn"
    new = ("Thay thế 2 — mỗi lần trả lời tin nhắn, người dùng "
           "phải nhớ lại mình đang làm tới đâu")
    if labs.get("g7_full_development") in (old, new):
        if labs["g7_full_development"] != new:
            labs["g7_full_development"] = new
            counts["label"] += 1
            changes.append(
                ("de52/completely_agree/route_labels/body2/"
                 "g7_full_development", "label"))


# ------------------------------------------------------- words cues
CUE_MAP = {
 # named
 "can help researchers identify where its objects came from "
 "and how trade routes": ["identify where its objects came from "
                          "and how trade routes changed"],
 # integrator: the split cue above ends in stranded 'from'
 # (truncated/severed guard); merge copies already split.
 "identify where its objects came from":
     ["identify where its objects came from and how trade "
      "routes changed"],
 "Many crimes stem": ["stem from poverty", "lack of opportunity"],
 "allowing criminals": ["allowing criminals to target victims"],
 "whether crime-prevention tools":
     ["crime-prevention tools and legal safeguards",
      "can keep pace with the new forms of online offending"],
 "Regular accompaniment lets":
     ["Regular accompaniment", "notice changes in a child’s mood"],
 # corpus severed scan
 "allowing visitors": ["allowing visitors to experiment with "
                       "exhibits"],
 "making fruits": ["making fruits and vegetables cheaper"],
 "making heavy discretionary consumption":
     ["making heavy discretionary consumption more expensive"],
 "receive less": ["need for sports and social space"],
 "whether sponsors provide resources":
     ["whether sponsors provide resources without gaining control"],
 "route gives businesses outside the main sightseeing district":
     ["outside the main sightseeing district",
      "benefit from cultural activity"],
 "better able to anticipate emerging trends before those "
 "changes become": ["anticipate emerging trends",
                    "become obvious to competitors"],
 "Timely information allows people to adapt their behaviour "
 "rather": ["Timely information", "adapt their behaviour"],
 "disconnect limits how far an individual can claim that the "
 "entire journey": ["demanding environmental standard"],
 "Protected intersections reduce the number of points where "
 "turning vehicles": ["Protected intersections",
                      "cross one another"],
 "Well-run team activities give children repeated "
 "opportunities to negotiate": ["Well-run team activities",
                                "negotiate roles"],
 "Online platforms allow a misleading headline to be copied "
 "widely before journalists or public agencies have verified "
 "the underlying claim": ["misleading headline",
                         "verified the underlying claim"],
 "Providing technical support alongside purchases turns "
 "capital spending into reliable learning opportunities":
     ["technical support alongside purchases",
      "reliable learning opportunities"],
 "Courses designed": ["designed around industry standards"],
 "Assessments designed": ["designed around one rapid written "
                         "format"],
 "literacy programmes designed":
     ["literacy programmes designed around adult learners' "
      "practical needs"],
 "advantages outweigh the disadvantages only":
     ["advantages outweigh the disadvantages"],
 "focus only": ["focus only on endangered species"],
 "Demand therefore depends not only":
     ["depends not only on the number of people"],
 "adjustment keeps practice challenging":
     ["keeps practice challenging enough"],
 "already been superseded": ["already been superseded by a coup"],
 "cold storage shared": ["cold storage shared by small farms"],
 "shared": ["can be shared"],
 "remain better informed without becoming unnecessarily "
 "hopeless": ["remain better informed"],
 "Daily group activities require children to negotiate":
     ["Daily group activities", "negotiate roles"],
 "Workplaces still require people to negotiate":
     ["negotiate disagreements", "explain decisions"],
}


def cue_fixes():
    for path, rec in records():
        if any(w in CUE_MAP for w in rec["words"]) or any(
                w != o and w.lower() in o.lower()
                for w in rec["words"] for o in rec["words"]):
            new = []
            for w in rec["words"]:
                new.extend(CUE_MAP.get(w, [w]))
            # de-dupe preserving order, keep verbatim + EN order
            seen, dedup = set(), []
            for w in new:
                if w not in seen and w.lower() in rec["en"].lower():
                    seen.add(w)
                    dedup.append(w)
            # integrator: drop a cue wholly contained in another
            # (de41 merged cue contains 'how trade routes changed')
            dedup = [w for w in dedup if not any(
                w != other and w.lower() in other.lower()
                for other in dedup)]
            dedup.sort(key=lambda w: rec["en"].lower().find(
                w.lower()))
            if dedup:
                set_field(path, rec, "words", dedup)


# --------------------------------------------------------- detectors
GENERIC = [r"To what extent do you agree or disagree\?",
           r"Do you agree or disagree( with this statement)?\?",
           r"Discuss both (these )?views and give your "
           r"(own )?opinion\.?",
           r"Give reasons for your answer[^.]*\.?"]


def toks(s):
    return re.findall(r"[a-z0-9']+",
                      s.lower().replace("’", "'"))


def intro_sim():
    rows = []
    for de, topic in DATA.items():
        q = topic["question"]
        for p in GENERIC:
            q = re.sub(p, "", q, flags=re.I)
        b = toks(q)
        ens = {sv["intro"]["intro1"]["en"]
               for sv in topic["stances"].values()}
        for en in ens:
            a = toks(en)
            sim = difflib.SequenceMatcher(None, a, b).ratio()
            best = 0
            for i in range(len(a)):
                for j in range(len(b)):
                    k = 0
                    while i + k < len(a) and j + k < len(b) \
                            and a[i + k] == b[j + k]:
                        k += 1
                    best = max(best, k)
            rows.append((de, sim, best))
    return rows


KNOWN = {"Minh họa", "Lý do trực tiếp", "Hệ quả",
         "Luận điểm chính", "Cơ chế", "Diễn đạt lại đề",
         "Khép lập luận", "Lập trường của bài", "Lý do bổ sung",
         "Tổng hợp hai phía", "Khía cạnh bổ sung",
         "Giới hạn/điều kiện", "Ý nghĩa rộng hơn", "So sánh",
         "Cụ thể hóa", "Cân trọng lượng",
         "Nêu lập trường / báo trước", "Nối về đề bài",
         "Bằng chứng", "Làm rõ ý", "Khuyến nghị",
         "Hệ quả bổ sung", "Minh họa có giới hạn",
         "Luận điểm bổ sung", "So sánh có kiểm soát"}


def idea_detectors():
    prefix_mismatch = marker_mismatch = 0
    for path, rec in records():
        idea = rec["idea"]
        if ":" in idea[:70]:
            pref = idea.split(":", 1)[0].strip()
            if pref in KNOWN and pref.split(" (")[0] != \
                    rec["title"].split(" (")[0]:
                prefix_mismatch += 1
        if not rec["title"].startswith("Minh họa") and (
                rec["en"].lower().startswith(
                    ("for example", "for instance"))
                or ", for instance," in rec["en"].lower()
                or ", for example," in rec["en"].lower()):
            marker_mismatch += 1
    return prefix_mismatch, marker_mismatch


SEVERED_END = {"stem", "stems", "lets", "rather", "become",
               "negotiate", "designed", "challenging",
               "superseded"}
SEVERED_EXACT = set(CUE_MAP)


def cue_detectors():
    severed = missing = order = overlap = 0
    for path, rec in records():
        en = rec["en"].lower()
        pos = []
        for w in rec["words"]:
            t = toks(w)
            if w in SEVERED_EXACT or (t and t[-1] in SEVERED_END) \
                    or (t and t[0] in ("allowing", "whether")
                        and len(t) <= 3) \
                    or w.lower().rstrip(".") == \
                    rec["en"].lower().rstrip("."):
                severed += 1
            i = en.find(w.lower())
            if i < 0:
                missing += 1
            else:
                pos.append((i, i + len(w)))
        if pos != sorted(pos):
            order += 1
        sp = sorted(pos)
        overlap += sum(1 for a, b in zip(sp, sp[1:])
                       if b[0] < a[1])
    return severed, missing, order, overlap


def main():
    before_intro = intro_sim()
    before_idea = idea_detectors()
    before_cue = cue_detectors()
    intro_rewrites()
    idea_function()
    minors()
    cue_fixes()
    after_intro = intro_sim()
    after_idea = idea_detectors()
    after_cue = cue_detectors()
    if not DRY:
        (ROOT / "2025.json").write_text(
            json.dumps(DATA, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    print("DRY-RUN" if DRY else "WROTE 2025.json")
    print("counts", dict(counts))
    print("sync slots (en/vi/title/label):", len(changes))
    for path, field in changes:
        print(" ", field, path)
    print("aux slots (idea/words/structure):", len(aux_changed),
          dict(collections.Counter(f for _, f in aux_changed)))
    for name, rows in (("before", before_intro),
                       ("after", after_intro)):
        sims = [r[1] for r in rows]
        sel = [r for r in rows if r[0] in INTRO]
        print(f"intro {name}: topics={len(rows)} "
              f"max={max(sims):.3f} "
              f">=0.65:{sum(s >= 0.65 for s in sims)} "
              f"run>=10:{sum(r[2] >= 10 for r in rows)} | "
              f"rewritten-set max={max(r[1] for r in sel):.3f} "
              f"mean={sum(r[1] for r in sel) / len(sel):.3f} "
              f"maxrun={max(r[2] for r in sel)}")
    print("idea prefix/marker mismatch before", before_idea,
          "after", after_idea)
    print("cue severed/missing/order/overlap before", before_cue,
          "after", after_cue)
    for w in warnings:
        print("WARN", w)


if __name__ == "__main__":
    main()
