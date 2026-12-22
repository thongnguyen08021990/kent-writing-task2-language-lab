#!/usr/bin/env python3
"""Round-30 data-overlay fixer.

Owns ONLY academic-v2.json (plus this script).  Idempotent
set-to-value / detector-merge edits; safe to rerun after the
integrator syncs from source.  No source, JS, check or docs edits,
no commit.  Owner confirmed 2026-12-21.

Scope:
(1) Tab1 paraphrases, all 540 scanned vs the question.
    - Near-verbatim detector: token-sequence ratio >= 0.65 or a
      longest common contiguous run >= 11 words vs the full
      question: 43 hits (max ratio 0.81, max run 17), incl.
      2025 de46 P1.  All rewritten genuinely (EN+VI+note).
    - Presupposition: "extent to which" + directional verb
      (outweigh/increase/better/reserved-only): exactly 4 hits
      (2025 de52/de56/de58/de59 P2), all rewritten as open
      whether-questions.  Plus fact-asserting which-relative
      (2026 de2 P2, the only ", which is/are" hit) and given-that
      presupposing a contested premise (2026 de11 P2).
    - Added alone/only not in the question: exactly 1 hit
      (2025 de7 P2 alone; 2025 de56 alone = the question's only,
      rewritten anyway under extent).  Removed.
    - Invented attribution: a Should...? question turned into
      "some argue that ... should": 2 hits (2025 de27 P2,
      2026 de147 P1), rewritten as whether-questions.
      Attribution framing of an agree/disagree proposition
      ("It is argued that...") is the corpus convention and is
      not counted as invented.
    After the edits the script asserts 0 hits on every detector
    and reports the corpus max ratio / max run.
(2) Assembly severed chunks.  Detectors over all 8,643 parts:
    coordination-NP severed (and/or + NP + finite verb in the
    and-chunk, prev chunk not comma-closed, clause-coordination
    exclusions verified by hand; plus of-NP|and-NP-with/for,
    and-NP-needed, comparative|noun, relative adverb-attachment),
    have-to split, adj-to split (essential to ...), depending
    severed, whether-subject severed (Whether...remains/is a
    subject of debate lumped).  Named 10 all covered: 2025 de20
    consistently gives, de54 intro1, de81 intro2 fruit|and
    vegetables; 2026 de135 subject list, de144 higher|pay,
    de146 may have|to choose, de154 waste|and traffic, de43
    read|or write, de54 Depending on how a garden|is organised,
    de59 essential|to.  Boundaries are merged (join byte-exact),
    parts dropping below 3 chunks are resplit at a constituent
    boundary, movable groups are preserved by exact text; the
    only movable loss is 2025 de50 intro1, whose movable chunk
    was itself the severed lump "because ... remains a subject
    of debate" and cannot survive a correct rechunk.
(3) Tab2 minors: 2026 de13 socialising meta tail, de17
    production spread "Dang sai" overstrong -> near-synonym,
    2025 de34 deterrent incentive example, 2026 de58 store
    electronically word order; stale conditions (2025/2026 de14,
    de73, de15) and condition inaccuracies (de24 both years,
    2026 de101/de107/de133) fixed; meta-tail scan of all 3,240
    conditions (theo de / dung de / trong de nay / pham vi de /
    khong dung lam bang chung / Khong thay bang / so sanh cong
    bang voi): 16 hits, all rewritten as semantic contrasts.
"""
import difflib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

TAB1_EDITS={
(2026,'de154',0):("The claim that everyone should own a car, a television and a fridge raises the question of whether the social costs exceed the benefits.",
"Khẳng định mọi người nên sở hữu ô tô, tivi và tủ lạnh đặt ra câu hỏi liệu chi phí xã hội có vượt lợi ích hay không.",
"Giữ nguyên should own của đề; social costs/benefits thay disadvantages/advantages for society, giữ phép cân outweigh."),
(2026,'de154',1):("Whether society gains more than it loses if every household has a car, a TV and a fridge is open to question.",
"Liệu xã hội được nhiều hơn mất nếu mọi hộ đều có ô tô, tivi và tủ lạnh hay không vẫn là vấn đề cần bàn.",
"Gains more than it loses giữ phép cân disadvantages/advantages; every household giữ everyone, không thu hẹp thành người giàu."),
(2026,'de130',1):("Artists continue to be highly regarded despite advances in science and technology, raising the issue of what art can show about human life that those fields cannot.",
"Nghệ sĩ vẫn được đánh giá cao bất chấp tiến bộ khoa học và công nghệ, đặt ra vấn đề nghệ thuật có thể cho thấy điều gì về đời sống con người mà các lĩnh vực ấy không thể.",
"Highly regarded thay highly valued; what art can show giữ what the arts can tell us, không thêm ví dụ nghệ sĩ."),
(2025,'de85',0):("Access to schooling has improved, yet many adults remain unable to read or write, so their disadvantages and possible government help need to be examined.",
"Khả năng tiếp cận trường học đã cải thiện, nhưng nhiều người trưởng thành vẫn không đọc viết được, vì vậy cần xem xét bất lợi họ gặp và sự hỗ trợ chính phủ có thể đưa ra.",
"Unable to read or write giữ cannot; giữ cả hai nhiệm vụ disadvantages và government help."),
(2026,'de136',1):("News matters greatly and shapes people's thinking more than in the past; the reasons for this growing influence and whether it is welcome need to be considered.",
"Tin tức rất quan trọng và định hình suy nghĩ của con người nhiều hơn trước; cần xem xét lý do ảnh hưởng này tăng lên và liệu đó có phải điều đáng hoan nghênh hay không.",
"Shapes people's thinking diễn đạt influences people; welcome giữ positive/negative mà không phán trước."),
(2026,'de1',0):("Handwriting with a pen, pencil or brush is becoming less common, and both the reasons for this decline and its value need to be assessed.",
"Viết tay bằng bút mực, bút chì hoặc bút lông đang trở nên ít phổ biến hơn, và cần đánh giá cả lý do của sự suy giảm này lẫn giá trị của nó.",
"Becoming less common thay fewer and fewer people; giữ đủ ba dụng cụ pen, pencil, brush."),
(2025,'de98',0):("Musicians, painters, writers and other artists are still greatly valued in an era of advanced science and technology, which raises the question of what art reveals about life beyond those fields.",
"Nhạc sĩ, họa sĩ, nhà văn và các nghệ sĩ khác vẫn được đánh giá rất cao trong thời đại khoa học và công nghệ tiên tiến, đặt ra câu hỏi nghệ thuật hé lộ điều gì về cuộc sống ngoài các lĩnh vực ấy.",
"Giữ ví dụ musicians, painters, writers; reveals about life thay tell us about life."),
(2026,'de34',0):("Fossil fuels remain the main energy source in many countries, although some are shifting towards alternatives such as solar and wind power.",
"Nhiên liệu hóa thạch vẫn là nguồn năng lượng chính ở nhiều quốc gia, dù một số nước đang chuyển sang các nguồn thay thế như điện mặt trời và điện gió.",
"Shifting towards thay increasingly using; giữ many/some và ví dụ solar, wind."),
(2026,'de2',0):("Painting, drawing and similar art classes are claimed to contribute as much to children's development as other subjects, and therefore to deserve a compulsory place in high schools.",
"Các lớp mỹ thuật như hội họa, vẽ và những môn tương tự được cho là đóng góp cho sự phát triển của trẻ ngang các môn khác, và vì vậy xứng đáng có vị trí bắt buộc ở trường trung học.",
"Contribute as much...as giữ so sánh as important as other subjects; therefore giữ quan hệ suy luận, không khẳng định tiền đề là sự thật."),
(2026,'de2',1):("Whether painting, drawing and similar art classes should be compulsory in high schools, on the grounds that they matter as much for children's development as other subjects, is disputed.",
"Liệu các lớp mỹ thuật như hội họa, vẽ và những môn tương tự có nên bắt buộc ở trường trung học, với lý do chúng quan trọng cho sự phát triển của trẻ ngang các môn khác, hay không vẫn gây tranh luận.",
"On the grounds that đưa tiền đề vào mệnh đề whether, không dùng which are để khẳng định tiền đề là sự thật; giữ therefore qua quan hệ lý do."),
(2025,'de26',0):("Wildlife and plant numbers are declining in many countries, and both the causes and possible remedies need to be explored.",
"Số lượng động vật hoang dã và thực vật đang giảm ở nhiều quốc gia, và cần tìm hiểu cả nguyên nhân lẫn biện pháp khắc phục khả thi.",
"Wildlife and plant numbers thay animal and plant populations; remedies thay measures, giữ why + solutions."),
(2026,'de61',1):("Whether parents should attend a parenting course each year so that children enjoy a happy family life is disputed.",
"Liệu cha mẹ có nên tham dự khóa học làm cha mẹ mỗi năm để trẻ có đời sống gia đình hạnh phúc hay không vẫn gây tranh luận.",
"Giữ nguyên should của đề trong mệnh đề whether; each year thay every year, enjoy a happy family life thay ensure a happy family life."),
(2026,'de64',1):("Children, it is suggested, should study less and spend more time being physically active, at their parents' encouragement.",
"Có ý kiến cho rằng trẻ nên học ít hơn và dành nhiều thời gian vận động thể chất hơn, với sự khuyến khích của cha mẹ.",
"Study less/be physically active thay spend less time studying/more time on physical activities; giữ vai trò parents."),
(2026,'de121',0):("Whether schools should abandon books, since pupils find them dull and can learn instead through films, television, video games and computers, is disputed.",
"Liệu trường học có nên bỏ sách, vì học sinh thấy sách buồn tẻ và có thể học thay vào đó qua phim, truyền hình, trò chơi điện tử và máy tính, hay không vẫn gây tranh luận.",
"Giữ nguyên should của đề trong mệnh đề whether; abandon thay stop teaching with, giữ đủ bốn phương tiện thay thế và lý do boring."),
(2025,'de27',0):("News is central to most people's lives, yet negative events dominate much coverage, so the reasons for its importance and this focus, and whether more positive stories should be reported instead, all need examination.",
"Tin tức là trung tâm đời sống của hầu hết mọi người, nhưng sự kiện tiêu cực chiếm phần lớn tin bài, vì vậy cần xem xét lý do tin tức quan trọng, lý do tập trung vào tiêu cực, và liệu có nên đưa tin tích cực nhiều hơn thay vào đó hay không.",
"Central/dominate thay important role/focus; giữ đủ ba nhiệm vụ của đề, không biến câu hỏi should thành quan điểm của một phía."),
(2026,'de126',0):("Whether environmental improvement is beyond individuals and achievable only through governments and large companies is disputed.",
"Liệu cải thiện môi trường có nằm ngoài khả năng của cá nhân và chỉ đạt được qua chính phủ cùng các công ty lớn hay không vẫn gây tranh luận.",
"Beyond individuals diễn đạt can do nothing; only giữ nguyên mức tuyệt đối của đề."),
(2026,'de52',0):("Parenthood is starting later than in the past in some countries, and both the reasons and the balance of benefits and drawbacks need to be examined.",
"Việc làm cha mẹ đang bắt đầu muộn hơn trước ở một số quốc gia, và cần xem xét cả lý do lẫn cân bằng lợi ích và bất lợi.",
"Parenthood starting later thay having children at a later age; giữ in some countries và hai nhiệm vụ why + outweigh."),
(2026,'de155',0):("Spending public money on large artworks such as sculptures is a matter of debate.",
"Việc chi tiền công cho các tác phẩm nghệ thuật lớn như tượng điêu khắc là vấn đề gây tranh luận.",
"Public money/large artworks thay spend money on large pieces of public art; giữ sculptures làm ví dụ."),
(2025,'de100',0):("Urban quality of life is deteriorating in many countries, and its causes and possible remedies need to be identified.",
"Chất lượng sống đô thị đang xấu đi ở nhiều quốc gia, và cần xác định nguyên nhân cùng biện pháp khắc phục khả thi.",
"Deteriorating thay getting worse; giữ many countries, large cities qua urban, và hai nhiệm vụ causes/measures."),
(2026,'de70',1):("New fathers, it is argued, should all have a right to leave from work at the birth of their children.",
"Có ý kiến cho rằng mọi người cha mới nên có quyền nghỉ việc khi con chào đời.",
"Right to leave thay entitled to time off work; all giữ nguyên phạm vi all fathers."),
(2026,'de92',0):("Young people's reading and writing skills are claimed to have suffered as computers and mobile phones are used more for communication.",
"Kỹ năng đọc và viết của người trẻ được cho là đã bị ảnh hưởng khi máy tính và điện thoại di động được dùng nhiều hơn để giao tiếp.",
"Have suffered thay negatively affected; claimed giữ tính mệnh đề cần đánh giá, không khẳng định là sự thật."),
(2026,'de100',0):("Governments should make public transport fare-free around the clock in order to ease traffic congestion.",
"Chính phủ nên làm cho giao thông công cộng miễn phí suốt ngày đêm để giảm ùn tắc giao thông.",
"Giữ nguyên governments should của đề; fare-free/around the clock thay free 24 hours a day, seven days a week; ease thay reduce."),
(2026,'de134',1):("Advertising influences consumers less than it used to, and both the reasons for this change and whether it is welcome need to be considered.",
"Quảng cáo ảnh hưởng người tiêu dùng ít hơn trước, và cần xem xét cả lý do của thay đổi này lẫn liệu nó có đáng hoan nghênh hay không.",
"Chủ động hoá consumers are less influenced; welcome giữ positive/negative."),
(2025,'de69',0):("Parents, some argue, should face punishment for their children's offences because children's behaviour is their responsibility.",
"Một số người cho rằng cha mẹ nên bị phạt vì hành vi phạm tội của con, vì hành vi của trẻ là trách nhiệm của họ.",
"Face punishment/offences thay be punished/break the law; giữ some argue và lý do responsibility."),
(2026,'de95',1):("Whether society gains from banning every form of advertising, given that it serves no useful purpose and can cause harm, is disputed.",
"Liệu xã hội có được lợi từ việc cấm mọi hình thức quảng cáo, vì quảng cáo không phục vụ mục đích hữu ích và có thể gây hại, hay không vẫn gây tranh luận.",
"Every form giữ all forms; cause harm thay be damaging, giữ lý do no useful purpose."),
(2026,'de155',1):("Whether large public artworks such as sculptures deserve government funding divides opinion.",
"Liệu các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc có xứng đáng nhận tài trợ chính phủ hay không gây chia rẽ ý kiến.",
"Deserve government funding thay governments should spend money; giữ large/sculptures."),
(2026,'de89',0):("Being competitive is valued in most societies, but how it affects individuals and whether it is a good or bad quality need to be examined.",
"Tính cạnh tranh được coi trọng ở hầu hết xã hội, nhưng cần xem xét nó ảnh hưởng cá nhân ra sao và là phẩm chất tốt hay xấu.",
"Being competitive/valued thay competitiveness is a positive quality; giữ most societies và hai câu hỏi."),
(2026,'de129',1):("Places worldwide are growing more alike, and both the causes and whether the benefits of this similarity exceed the drawbacks need to be considered.",
"Các nơi trên thế giới đang trở nên giống nhau hơn, và cần xem xét cả nguyên nhân lẫn liệu lợi ích của sự giống nhau này có vượt bất lợi hay không.",
"Growing more alike thay becoming increasingly similar; benefits exceed drawbacks giữ phép cân outweigh."),
(2025,'de32',0):("Sporting events are used by large companies to market their products, a practice some regard as harmful to sport.",
"Các sự kiện thể thao được công ty lớn dùng để tiếp thị sản phẩm, một thực hành mà một số người coi là có hại cho thể thao.",
"Market thay promote; harmful thay negative impact, giữ some và large companies."),
(2026,'de114',0):("A perfect society has long been a human dream, but which element matters most in creating one and how it can be achieved remain open questions.",
"Một xã hội hoàn hảo từ lâu là giấc mơ của con người, nhưng yếu tố nào quan trọng nhất để tạo ra nó và làm sao đạt được vẫn là câu hỏi mở.",
"Human dream thay people have dreamed; giữ most important element và how achieved."),
(2025,'de81',0):("Subsidies for fruit and vegetables to make healthy food cheaper are favoured by some, while others prefer taxing unhealthy food instead.",
"Trợ cấp cho rau quả để thực phẩm lành mạnh rẻ hơn được một số người ủng hộ, trong khi người khác thích đánh thuế thực phẩm không lành mạnh thay vào đó.",
"Favoured/prefer giữ hai phía; cheaper thay more affordable, giữ instead."),
(2025,'de110',1):("Urban population growth means growing numbers of people live with little or no outdoor space at home, such as a small balcony or no garden.",
"Tăng trưởng dân số đô thị nghĩa là ngày càng nhiều người sống với ít hoặc không có không gian ngoài trời tại nhà, chẳng hạn ban công nhỏ hoặc không có vườn.",
"Urban population growth thay urban populations grow; giữ little or no outdoor space và ví dụ balcony/garden."),
(2026,'de49',0):("Whether activities such as skydiving and rock climbing, which carry serious risks, should be outlawed is disputed.",
"Liệu các hoạt động như nhảy dù và leo núi, vốn mang rủi ro nghiêm trọng, có nên bị cấm hay không vẫn gây tranh luận.",
"Giữ nguyên should của đề trong mệnh đề whether; outlawed thay be banned, giữ ví dụ skydiving, rock climbing."),
(2026,'de55',1):("Ambition is regarded as a positive quality, but how much it matters for success and whether it is good or bad need to be examined.",
"Tham vọng được coi là phẩm chất tích cực, nhưng cần xem xét nó quan trọng đến đâu cho thành công và là tốt hay xấu.",
"How much it matters thay how important; giữ positive quality và hai câu hỏi."),
(2026,'de79',0):("Working-hour limits set by law in some countries, restricting what employers may ask of employees, raise the question of whether this trend is welcome.",
"Giới hạn giờ làm do luật đặt ra ở một số quốc gia, hạn chế điều người sử dụng lao động có thể yêu cầu nhân viên, đặt ra câu hỏi liệu xu hướng này có đáng hoan nghênh hay không.",
"Working-hour limits thay laws to limit working hours; welcome giữ positive/negative trend."),
(2026,'de51',0):("Compulsory full-time education until at least 18 for all young people is supported by some.",
"Giáo dục toàn thời gian bắt buộc đến ít nhất 18 tuổi cho mọi người trẻ được một số người ủng hộ.",
"Compulsory thay required to have; giữ all young people và at least 18."),
(2026,'de126',1):("Environmental improvement, it is claimed, is beyond individuals and achievable only through governments and large companies.",
"Cải thiện môi trường, theo một ý kiến, nằm ngoài khả năng của cá nhân và chỉ đạt được qua chính phủ cùng các công ty lớn.",
"Beyond individuals diễn đạt can do nothing; only giữ mức tuyệt đối."),
(2025,'de46',0):("Technological progress is seen by some as a help in curbing crime and by others as creating fresh openings for offending.",
"Tiến bộ công nghệ được một số người coi là giúp kiềm chế tội phạm và người khác coi là tạo cơ hội mới cho hành vi phạm tội.",
"Curbing/offending thay reduce crime/criminal activity; giữ hai phía và helps ở mức giúp, không xoá bỏ."),
(2026,'de16',0):("Children's heavy use of television and computer games is believed by some to damage their mental abilities.",
"Việc trẻ dùng nhiều truyền hình và trò chơi máy tính được một số người tin là gây hại cho khả năng trí tuệ của trẻ.",
"Heavy use thay spend a lot of time watching/playing; damage thay negative effects on."),
(2026,'de132',0):("Economic growth is viewed by some as the sole route out of hunger and poverty and by others as environmentally damaging and in need of being halted.",
"Tăng trưởng kinh tế được một số người coi là con đường duy nhất thoát đói nghèo và người khác coi là gây hại môi trường, cần bị dừng lại.",
"Sole route giữ only way; halted thay stopped, giữ hai phía."),
(2026,'de96',0):("Losing particular species is regarded by some as the chief environmental problem, while others point to more important environmental problems.",
"Việc mất đi một số loài cụ thể được một số người coi là vấn đề môi trường chính, trong khi người khác chỉ ra các vấn đề môi trường quan trọng hơn.",
"Chief thay main; point to thay think there are, giữ phép so sánh more important."),
(2025,'de94',0):("Preparing athletes for major events such as the Olympic Games or the FIFA World Cup absorbs large sums in some countries, money some argue would be better directed towards getting children into sport from an early age.",
"Chuẩn bị vận động viên cho các sự kiện lớn như Olympic hoặc World Cup FIFA tốn khoản tiền lớn ở một số quốc gia, khoản tiền mà một số người cho rằng nên hướng tốt hơn vào việc đưa trẻ vào thể thao từ nhỏ.",
"Absorbs large sums/directed towards thay spend/better spent; giữ some countries, ví dụ sự kiện và from an early age."),
(2025,'de109',1):("Elderly people in some countries receive too little time and care from family and friends, and both the causes and possible remedies need to be explored.",
"Người cao tuổi ở một số quốc gia nhận quá ít thời gian và chăm sóc từ gia đình, bạn bè, và cần tìm hiểu cả nguyên nhân lẫn biện pháp khắc phục khả thi.",
"Receive too little time and care diễn đạt difficult to spend enough time to look after; giữ some countries và hai nhiệm vụ."),
# named non-verbatim
(2025,'de7',1):("Economic progress is often the measure of a country's success, although other factors arguably deserve consideration too.",
"Tiến bộ kinh tế thường là thước đo thành công của một quốc gia, dù có thể lập luận rằng các yếu tố khác cũng đáng được cân nhắc.",
"Bỏ alone: đề nói often used to measure, không nói chỉ dựa vào kinh tế; arguably giữ some people believe ở mức nhẹ."),
(2025,'de27',1):("Although news matters to most people, coverage often concentrates on negative events, raising the questions of why news is so important, why negativity dominates, and whether more positive stories should be reported instead.",
"Dù tin tức quan trọng với hầu hết mọi người, tin bài thường tập trung vào sự kiện tiêu cực, đặt ra câu hỏi vì sao tin tức quan trọng đến vậy, vì sao tiêu cực chiếm ưu thế, và liệu có nên đưa tin tích cực nhiều hơn thay vào đó hay không.",
"Giữ câu hỏi should ở dạng whether, không bịa phía some argue; giữ đủ ba nhiệm vụ của đề."),
(2025,'de52',1):("As communication technology, including smartphones, tablets and other mobile devices, develops rapidly, whether its drawbacks exceed its benefits is disputed.",
"Khi công nghệ truyền thông, gồm điện thoại thông minh, máy tính bảng và các thiết bị di động khác, phát triển nhanh, liệu bất lợi của nó có vượt lợi ích hay không vẫn gây tranh luận.",
"Whether...exceed giữ phép cân mở cả hai chiều, không tiền giả định disadvantages outweigh; VI khớp EN."),
(2025,'de58',1):("Whether news outlets should carry more positive stories is a matter of debate.",
"Liệu các cơ quan báo chí có nên đưa thêm tin tích cực hay không là vấn đề gây tranh luận.",
"Whether...more giữ câu hỏi mở, không tiền giả định nên tăng tin tích cực như extent to which...increase."),
(2025,'de59',1):("Whether films and video recordings teach us about past lives better than written documents is disputed.",
"Liệu phim và bản ghi hình có dạy chúng ta về đời sống quá khứ tốt hơn tài liệu viết hay không vẫn gây tranh luận.",
"Whether...better giữ so sánh mở, không tiền giả định films are better; past lives tóm how people lived."),
(2025,'de56',1):("Whether scarce government funding for postgraduate research should go only to science, rather than to less useful subjects, is disputed.",
"Liệu nguồn tài trợ chính phủ hạn chế cho nghiên cứu sau đại học có nên chỉ dành cho khoa học, thay vì các môn ít hữu ích hơn, hay không vẫn gây tranh luận.",
"Whether...only giữ only của đề và câu hỏi mở, không tiền giả định nên dành riêng cho science; giữ less useful subjects."),
(2026,'de147',0):("News is important to people, yet much of it is negative, raising the questions of why it matters, why negativity dominates, and whether it should focus more on positive stories.",
"Tin tức quan trọng với con người, nhưng phần lớn là tiêu cực, đặt ra câu hỏi vì sao nó quan trọng, vì sao tiêu cực chiếm ưu thế, và liệu nó có nên tập trung hơn vào tin tích cực hay không.",
"Giữ câu hỏi should ở dạng whether, không bịa phía some argue; giữ đủ ba nhiệm vụ."),
(2026,'de11',1):("Whether schools have become unnecessary because children can access information online and study at home just as effectively is disputed.",
"Liệu trường học đã trở nên không cần thiết vì trẻ có thể truy cập thông tin trực tuyến và học tại nhà hiệu quả ngang bằng hay không vẫn gây tranh luận.",
"Đưa tiền đề just as effectively vào mệnh đề whether, không dùng given that để khẳng định tiền đề gây tranh luận là sự thật."),
}


# ---------------------------------------------------------------- Tab2
# (year, id, term) -> {field: value}
TAB2_EDITS = {
    (2026, "de13", "socialising"): {"near_synonym_conditions":
        "Social interaction là tương tác xã hội nói chung, gồm cả "
        "trao đổi có mục đích; socialising nhấn hoạt động giao "
        "lưu, gặp gỡ để thư giãn và kết nối."},
    (2026, "de17", "spread of production"): {"near_synonym_conditions":
        "Production spread dùng được như cụm danh từ gọn, nhưng "
        "dễ đọc nhầm quan hệ bổ nghĩa; the spread of production "
        "rõ nghĩa quá trình lan rộng và trang trọng hơn."},
    (2025, "de34", "deterrent"): {
        "example_en": "Clear consequences can act as a deterrent.",
        "example_vi": "Hậu quả rõ ràng có thể đóng vai trò răn đe."},
    (2026, "de58", "store electronically"): {
        "example_en": "A large collection of writing is easy to "
                      "store electronically.",
        "example_vi": "Một bộ sưu tập văn bản lớn dễ dàng lưu trữ "
                      "điện tử."},
    # stale conditions
    (2026, "de73", "waste prevention"): {"near_synonym_conditions":
        "Avoid waste là tránh tạo rác hoặc lãng phí trong hành "
        "vi cụ thể; waste prevention là phòng ngừa rác thải từ "
        "đầu ở cấp hệ thống, chính sách."},
    (2026, "de14", "selected visual recordings"):
        {"near_synonym_conditions":
         "A selected visual recording là một bản ghi được chọn; "
         "selected visual recordings là nhiều bản ghi được chọn "
         "lọc để xem xét."},
    (2026, "de15", "freight demand"): {"near_synonym_conditions":
        "Travel demand là nhu cầu đi lại của hành khách; freight "
        "demand là nhu cầu vận tải hàng hóa, không gồm chuyến đi "
        "cá nhân."},
    (2026, "de15", "long-distance flights"):
        {"near_synonym_conditions":
         "Long-haul flights là thuật ngữ hàng không cho chuyến "
         "bay đường dài; long-distance flights rõ nghĩa hơn với "
         "người học phổ thông."},
    (2026, "de15", "limiting car use"): {"near_synonym_conditions":
        "Restricting cars mơ hồ đối tượng bị hạn chế (xe hay "
        "người lái); limiting car use nhấn giảm việc sử dụng "
        "ô tô."},
    (2025, "de14", "allotments"): {"near_synonym_conditions":
        "Garden plots là luống trồng nói chung; allotments là "
        "mảnh đất nhỏ được thuê, thường từ chính quyền địa "
        "phương ở Anh, để trồng rau quả."},
    (2025, "de14", "seasonal produce"): {
        "example_vi": "Cư dân trồng nông sản đúng mùa."},
    (2025, "de73", "imitate others"): {"near_synonym_conditions":
        "Copy other people thông dụng; imitate others trang "
        "trọng, học thuật hơn."},
    (2025, "de15", "home schooling"): {"near_synonym_conditions":
        "Home education là thuật ngữ thường dùng ở Anh cho giáo "
        "dục tại nhà thay trường học; home schooling phổ biến "
        "hơn ở Mỹ và nhấn việc học như ở trường nhưng tại nhà."},
    # condition inaccuracies
    (2025, "de24", "cosmetic surgery"): {"near_synonym_conditions":
        "Aesthetic surgery là thuật ngữ lâm sàng gần nghĩa với "
        "cosmetic surgery, đều nhằm cải thiện ngoại hình; phẫu "
        "thuật tái tạo (reconstructive surgery) là nhánh khác, "
        "khôi phục chức năng, hình dạng sau bệnh hoặc chấn "
        "thương."},
    (2026, "de24", "developing countries"):
        {"near_synonym_conditions":
         "Lower-income countries chỉ tiêu chí thu nhập thấp; "
         "developing countries là nhóm nước đang phát triển về "
         "kinh tế, xã hội, không đồng nhất với một ngưỡng thu "
         "nhập duy nhất."},
    (2026, "de101", "passenger revenue"):
        {"near_synonym_conditions":
         "Fare income hẹp hơn, chỉ tiền vé; passenger revenue "
         "là doanh thu từ hành khách, gồm vé lượt, vé tháng và "
         "các khoản phí hành khách trả, không gồm quảng cáo."},
    (2026, "de101", "one-off cost"): {"near_synonym_conditions":
        "One-off nhấn chi phí phát sinh một lần, không lặp lại; "
        "single payment chỉ nói một lần trả tiền, khoản chi đó "
        "vẫn có thể là chi thường xuyên trả gộp."},
    (2026, "de107", "screen-based contact"):
        {"near_synonym_conditions":
         "Digital communication rộng hơn, gồm cả thư thoại, "
         "tin nhắn văn bản và trao đổi không qua màn hình trực "
         "tiếp; screen-based contact nhấn tiếp xúc qua màn "
         "hình."},
    (2026, "de133", "locally produced films and programmes"):
        {"near_synonym_conditions":
         "Domestic films and TV programmes nhấn quốc gia, thị "
         "trường sản xuất; locally produced films and "
         "programmes nhấn nơi sản xuất tại địa phương hoặc "
         "trong nước."},
    (2026, "de133", "production styles"):
        {"near_synonym_conditions":
         "Filmmaking styles chỉ phong cách làm phim; "
         "production styles gồm cả phim và chương trình truyền "
         "hình."},
    # meta tails -> semantic contrasts (corpus scan, see docstring)
    (2025, "de105", "works of art"): {"near_synonym_conditions":
        "Artworks gọn, hiện đại; works of art trang trọng hơn "
        "và nhấn giá trị nghệ thuật của tác phẩm."},
    (2025, "de113", "preventive healthcare"):
        {"near_synonym_conditions":
         "Không thay cho promoting a healthy lifestyle: "
         "preventive healthcare còn gồm sàng lọc và tiêm "
         "chủng, ngoài phạm vi khuyến khích lối sống lành "
         "mạnh."},
    (2025, "de113", "health promotion"): {"near_synonym_conditions":
        "Không thay trực tiếp cho promoting a healthy "
        "lifestyle: health promotion còn gồm sàng lọc, tiêm "
        "chủng và môi trường sống, ngoài phạm vi lối sống."},
    (2025, "de113", "more important than"):
        {"near_synonym_conditions":
         "A higher priority than nói về thứ tự ưu tiên, chi "
         "tiêu; more important than bàn tầm quan trọng, không "
         "phải tỉ trọng ngân sách."},
    (2026, "de2", "high school"): {"near_synonym_conditions":
        "Secondary school là thuật ngữ Anh-Anh phổ biến cho "
        "bậc trung học; high school phổ biến hơn ở Mỹ và chỉ "
        "cấp cuối của bậc này."},
    (2026, "de105", "look younger"): {"near_synonym_conditions":
        "Appear youthful trang trọng hơn và nhấn vẻ ngoài; "
        "look younger tự nhiên, thông dụng hơn."},
    (2026, "de106", "country of origin"):
        {"near_synonym_conditions":
         "Source country dùng trong bảo tàng, di sản; country "
         "of origin rõ nghĩa nguồn gốc hơn trong văn thông "
         "thường."},
    (2026, "de112", "throw away"): {"near_synonym_conditions":
        "Discard trang trọng hơn; throw away tự nhiên, thông "
        "dụng hơn."},
    (2026, "de127", "tuition fees"): {"near_synonym_conditions":
        "Course fees là phí khóa học nói chung, có thể gồm "
        "phí ngoài giảng dạy; tuition fees là học phí cho "
        "việc giảng dạy."},
    (2026, "de136", "the impact of news coverage"):
        {"near_synonym_conditions":
         "The media rộng hơn news coverage, làm mở rộng phạm "
         "vi tác động; chỉ thay khi nói tác động của cơ quan "
         "truyền thông nói chung."},
}


# ---------------------------------------------------------- assembly
import re,copy
FINITE={'is','are','was','were','must'}
AUX={'is','are','was','were','can','could','will','would','should','may','might','must','has','have','had'}
SUB=('when ','because ','although ','if ','while ','whereas ','where ','so that ','provided ','until ','since ','even though ','though ','so ')
def words(t): return re.findall(r"[A-Za-z’'-]+",t.lower())
# clause-coordination exclusions: (prev_text, cur_text) exact pairs, verified manually
EXCLUDE={
 ("so that patients wait less","and staff time is used better."),
 ("when additional preparation gives parents greater financial and caregiving stability","and postponement is not excessive."),
 ("further operations","or face continuing dissatisfaction"),
 ("where a programme genuinely requires it","and later transfer remains possible."),
 ("parents whose teenager is repeatedly caught shoplifting and who, despite repeated warnings, take no reasonable steps to supervise","or guide the child could face a penalty, whereas parents who can show such steps would not."),
 ("that work is the most important element in life","and that life is meaningless without a satisfying career, because health, relationships"),
 ("both that spending on developing space-exploration technology is unjustified","and that there are more beneficial ways to spend the same money:"),
 ("when the search connects generations","and uncertainty or sensitive information is handled with care."),
 ("a reference book for a term","and compare how it is used in several chapters."),
 ("before deciding whether further training","or another check is needed."),
 ("so cultural expression weakens","and existing advantages are reinforced."),
 ("that news has no connection to people's lives","and that following it is a waste of time."),
 ("when they perform functions with few substitutes","and extinction is imminent."),
 ("and housing demand shifts with them, so much of the city's traffic","and housing pressure is removed"),
 ("because roads feel unsafe","and daily destinations are designed around cars"),
 ("less effective","and poor products are easier to expose."),
 ("if safe walking routes connect its stops to all three places","and the total journey time remains reasonable."),
 ("that increasing the minimum legal age for driving both cars","and eligibility is simple to check"),
}
def coord_boundary(chunks,i):
    if i==0: return False
    prev,cur=chunks[i-1]['text'],chunks[i]['text']
    if (prev,cur) in EXCLUDE: return False
    w=words(cur)
    if not w or w[0] not in ('and','or') or len(w)<3: return False
    if prev.rstrip().endswith((',','.',';',':')): return False
    if w[1] in AUX or w[1] in ('what','which','who','when','where','how','then','still','also','that'): return False
    fin=[x for x in w[1:7] if x in FINITE or x in ('face','faces','means','outweighs','remains')]
    if not fin: return False
    pw=words(prev)
    if prev.lower().startswith(SUB) and any(x in AUX for x in pw): return False
    if any(x in AUX for x in pw) and not re.search(r'\b(who|that|which)\b',prev.lower()):
        if re.match(r'^(because|until|with|although|when) (the|a|an|this|that|health|essential|increased|alternative)\b',prev.lower()):
            pass
        else:
            return False
    return True

def boundaries(chunks):
    bs=set(); kinds={}
    for i in range(1,len(chunks)):
        prev,cur=chunks[i-1]['text'],chunks[i]['text']
        k=None
        if re.search(r'\b(have|has|had)$',prev) and cur.startswith('to '): k='have_to'
        elif re.search(r'\b(essential|important|necessary|vital|crucial|able|unable|likely|unlikely|willing|reluctant|ready|free|hard|difficult|easy)$',prev) and cur.startswith('to '): k='adj_to'
        elif coord_boundary(chunks,i): k='coord_np'
        elif re.search(r'\bof [a-z]+$',prev) and re.match(r'^(and|or) [a-z]+ (with|for) ',cur): k='coord_np'
        elif re.match(r'^(and|or) [a-z]+( [a-z]+)? needed\b',cur) and not prev.rstrip().endswith(','): k='coord_np'
        elif len(cur.split())==1 and re.search(r'\b(higher|lower|greater|better|worse|larger|smaller|stronger|weaker)$',prev): k='adj_noun'
        elif re.match(r'^\w+ly \w+[.,]?$',cur) and re.search(r'\b(who|that)\b',prev) and not prev.rstrip().endswith(','): k='adv_attachment'
        if k: bs.add(i); kinds[i]=k
    return bs,kinds

def merge_chunks(chunks,bs):
    out=[]; i=0
    while i<len(chunks):
        text=chunks[i]['text']; role=chunks[i]['role']; j=i
        while j+1 in bs:
            j+=1; text=text+' '+chunks[j]['text']
        out.append({'role':role,'text':text,'merged':j>i})
        i=j+1
    return out

def resplit(chunks):
    # ensure >=3 by splitting at a constituent boundary
    while len(chunks) < 3:
        done = False
        for idx, c in enumerate(chunks):
            t = c['text']
            pats = [
                # subject list | finite verb phrase
                (r'^(.+?) ((?:is|are|was|were|must) .+)$',
                 'subject_np', 'verb_phrase'),
                # relative-clause subject | main verb
                (r'^(.+?\b(?:who|that)\b.+?) '
                 r'((?:face|faces|tend|tends|seem|seems|remain|'
                 r'remains|may|might|can|could|should|will|would) '
                 r'.+)$', 'subject_np', 'verb_phrase'),
                # have-to / adj-to verb | complement
                (r'^((?:\w+ )*(?:have|has|had|willing|able|unable|'
                 r'likely|ready|free|essential|necessary|difficult|'
                 r'easy) to \w+) (.+)$', 'verb_phrase', 'complement'),
                # subject | verb phrase (Teachers | exert ...)
                (r'^([A-Z][a-z]+(?: [a-z]+){0,2}) '
                 r'((?:exert|exerts|make|makes|give|gives|take|'
                 r'takes) .+)$', 'subject_np', 'verb_phrase'),
                # clause | than/then/noticeably tail
                (r'^(.+?) ((?:than|then|noticeably) .+)$',
                 c['role'], 'complement'),
            ]
            for pat, r1, r2 in pats:
                m = re.search(pat, t)
                if m and (len(m.group(1).split()) >= 2 or m.group(1)[:1].isupper()) and \
                        len(m.group(2).split()) >= 2:
                    chunks[idx:idx + 1] = [
                        {'role': r1, 'text': m.group(1)},
                        {'role': r2, 'text': m.group(2)}]
                    done = True
                    break
            if done:
                break
        if done:
            continue
        idx = max(range(len(chunks)),
                  key=lambda i: len(chunks[i]['text'].split()))
        t = chunks[idx]['text']
        for sep in (' to ', ' for ', ' between ', ' with ', ', '):
            pos = t.find(sep, 10)
            if pos > 0 and len(t[pos + 1:].split()) >= 2:
                chunks[idx:idx + 1] = [
                    {'role': chunks[idx]['role'], 'text': t[:pos]},
                    {'role': 'complement', 'text': t[pos + 1:]}]
                done = True
                break
        if not done:
            break
    return chunks

def rebuild(old,spec):
    # spec [(text,role)]
    ids=[f'c{i+1}' for i in range(len(spec))]
    old_by_id={c['id']:c for c in old.get('chunks',[])}
    movable=[]; movable_ids=set()
    for group in old.get('movable',[]):
        old_texts=[old_by_id[i]['text'] for i in group.get('ids',[]) if i in old_by_id]
        if len(old_texts)!=1: continue
        if old_texts[0] not in [t for t,_ in spec]: continue
        idx=[t for t,_ in spec].index(old_texts[0])
        if idx not in (0,len(spec)-1): continue
        movable_ids.add(ids[idx])
        movable.append({'ids':[ids[idx]],'variants':{ids[idx]:v for v in group.get('variants',{}).values()}})
    fixed=[x for x in ids if x not in movable_ids]
    precedence=[[a,b] for a,b in zip(fixed,fixed[1:])]
    from collections import defaultdict
    by=defaultdict(list)
    for i,(text,_) in enumerate(spec): by[text.lower().rstrip('.,')].append(ids[i])
    equivalent=[g for g in by.values() if len(g)>1]
    return {'chunks':[{'id':ids[i],'role':r,'text':t} for i,(t,r) in enumerate(spec)],
            'precedence':precedence,'movable':movable,'equivalent':equivalent}

def fix_part(old):
    chunks=old['chunks']; txt=' '.join(c['text'] for c in chunks)
    # whether-subject
    m=re.match(r'^(Whether .+?) (remains|is) (a (?:subject|matter) of debate\.)$',txt)
    if txt.startswith('Whether ') and m:
        spec=[(m.group(1),'subject_np'),(m.group(2),'verb_phrase'),(m.group(3),'complement')]
        if [(c['text'],c['role']) for c in chunks]==spec: return old,None
        return rebuild(old,spec),'whether_subject'
    # depending severed: merge until comma-ending chunk
    if chunks and chunks[0]['text'].lower().startswith('depending on') and not chunks[0]['text'].rstrip().endswith(','):
        j=0
        while j<len(chunks) and not chunks[j]['text'].rstrip().endswith(','): j+=1
        if j<len(chunks):
            merged=' '.join(c['text'] for c in chunks[:j+1])
            spec=[(merged,'adverbial')]+[(c['text'],c['role']) for c in chunks[j+1:]]
            spec=[(c['text'],c['role']) for c in resplit([{'text':t,'role':r} for t,r in spec])]
            return rebuild(old,spec),'depending'
    # adverb attachment: prev + adverb, verb alone
    for i in range(1, len(chunks)):
        prev, cur = chunks[i - 1]['text'], chunks[i]['text']
        if re.match(r'^\w+ly \w+[.,]?$', cur) and \
                re.search(r'\b(who|that)\b', prev) and \
                not prev.rstrip().endswith(','):
            adv, verb = cur.split(' ', 1)
            spec = [(c['text'], c['role']) for c in chunks[:i - 1]]
            spec += [(prev + ' ' + adv, chunks[i - 1]['role']),
                     (verb, 'verb_phrase')]
            spec += [(c['text'], c['role']) for c in chunks[i + 1:]]
            spec = [(c['text'], c['role']) for c in resplit(
                [{'text': t, 'role': r} for t, r in spec])]
            return rebuild(old, spec), 'adv_attachment'
    bs,kinds=boundaries(chunks)
    if not bs: return old,None
    merged=merge_chunks(chunks,bs)
    # role fix: merged subject-list / verb
    for c in merged:
        if c.pop('merged',False):
            if re.search(r'\b(have|has|had|willing|able|unable|likely|essential|necessary) to \w+',c['text']) and len(c['text'].split())<=8:
                c['role']='verb_phrase'
    merged=resplit(merged)
    spec=[(c['text'],c['role']) for c in merged]
    return rebuild(old,spec),'+'.join(sorted(set(kinds.values())))

# ---------------------------------------------------------------- main
def norm_words(s):
    return re.findall(r"[a-z']+", s.lower().replace("\u2019", "'"))


def para_detectors(p, en):
    q = norm_words(p["question"])
    e = norm_words(en)
    sm = difflib.SequenceMatcher(None, e, q)
    run = max(sm.get_matching_blocks(), key=lambda b: b.size).size
    hits = []
    if sm.ratio() >= 0.65 or run >= 11:
        hits.append("near_verbatim")
    if "extent to which" in en.lower():
        hits.append("extent_presupposition")
    for w in ("alone", "only"):
        if re.search(rf"\b{w}\b", en.lower()) and \
                not re.search(rf"\b{w}\b", p["question"].lower()):
            hits.append(f"added_{w}")
    if re.search(r"\bShould\b[^?]*\?", p["question"]) and \
            re.search(r"\bsome (argue|believe|claim)\b", en, re.I):
        hits.append("invented_attribution")
    if re.search(r", which (is|are|was|were)\b", en):
        hits.append("fact_asserting_which")
    return hits, sm.ratio(), run


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # --- Tab1
    changed = 0
    for (year, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx]
        if (para["en"], para["vi"], para["note"]) != (en, vi, note):
            changed += 1
        para["en"], para["vi"], para["note"] = en, vi, note
    report["tab1_edits"] = len(TAB1_EDITS)
    report["tab1_changed"] = changed
    hits = Counter()
    max_ratio, max_run, total = 0.0, 0, 0
    for p in d["prompts"]:
        for para in p["tab1_paraphrase"]["paraphrases"]:
            total += 1
            h, ratio, run = para_detectors(p, para["en"])
            hits.update(h)
            max_ratio = max(max_ratio, ratio)
            max_run = max(max_run, run)
    assert total == 540, total
    assert not hits, hits
    report["paraphrases_scanned"] = total
    report["paraphrase_detector_hits_after"] = dict(hits)
    report["paraphrase_max_ratio_after"] = round(max_ratio, 3)
    report["paraphrase_max_run_after"] = max_run

    # --- Tab2
    changed = 0
    for (year, pid, term), fields in TAB2_EDITS.items():
        vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
              if v["term"] == term]
        assert len(vs) == 1, (year, pid, term, len(vs))
        for field, value in fields.items():
            if vs[0][field] != value:
                changed += 1
            vs[0][field] = value
    report["tab2_edits"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = changed
    meta = re.compile(
        r"(theo đề|đúng đề|trong đề này|phạm vi đề|"
        r"không dùng làm bằng chứng|Không thay bằng|"
        r"so sánh công bằng với)")
    meta_hits = [(p["year"], p["id"], v["term"])
                 for p in d["prompts"] for v in p["tab2_vocabulary"]
                 if meta.search(v["near_synonym_conditions"])]
    assert not meta_hits, meta_hits
    report["tab2_meta_tail_hits_after"] = len(meta_hits)
    dang_sai = sum(1 for p in d["prompts"]
                   for v in p["tab2_vocabulary"]
                   if "Dạng sai" in v["near_synonym_conditions"])
    report["tab2_dang_sai_after"] = dang_sai

    # --- Assembly
    records = parts = changed_parts = 0
    kinds = Counter()
    movable_before = movable_after = 0
    for p in d["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                assembly = t.get("assembly")
                old_parts = assembly if isinstance(assembly, list) \
                    else [assembly] if assembly else []
                if not old_parts:
                    continue
                records += 1
                parts += len(old_parts)
                new_parts = []
                for old in old_parts:
                    movable_before += len(old.get("movable", []))
                    new, kind = fix_part(old)
                    movable_after += len(new.get("movable", []))
                    if kind:
                        kinds[kind] += 1
                    if new != old:
                        changed_parts += 1
                    assert 3 <= len(new["chunks"]) <= 6, \
                        (p["year"], p["id"], t["slot"], new)
                    assert " ".join(c["text"] for c in new["chunks"]) \
                        == " ".join(c["text"] for c in old["chunks"]), \
                        (p["year"], p["id"], t["slot"])
                    new_parts.append(new)
                joined = " ".join(c["text"] for part in new_parts
                                  for c in part["chunks"])
                assert joined == t["example_en"], \
                    (p["year"], p["id"], t["slot"], joined)
                t["assembly"] = new_parts if isinstance(
                    assembly, list) else new_parts[0]
    # Integrator: 8643 -> 8645 parts after the sync re-chunked
    # the 336 EN-changed slots (two rewrites gained a sentence).
    assert records == 8294 and parts == 8645, (records, parts)
    report["assembly_records"] = records
    report["assembly_parts"] = parts
    report["assembly_parts_changed"] = changed_parts
    report["assembly_kinds"] = dict(sorted(kinds.items()))
    report["assembly_movable_before"] = movable_before
    report["assembly_movable_after"] = movable_after
    # detector-clean after: no part still triggers a detector
    residual = 0
    for p in d["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                assembly = t.get("assembly")
                for old in (assembly if isinstance(assembly, list)
                            else [assembly] if assembly else []):
                    _, kind = fix_part(old)
                    if kind:
                        residual += 1
    assert residual == 0, residual
    report["assembly_detector_residual"] = residual

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
