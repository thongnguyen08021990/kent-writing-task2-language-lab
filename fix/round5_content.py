#!/usr/bin/env python3
"""Round-5 sampled-content + corpus fixes. Idempotent. No commit.

Covers: unnamed Supporters frames (this/first/second/opposing/bare) named
by view content; mass transit -> public transport; overwhelmingly
positive inside a largely stance; free tuition narrowing free education
(2026 de62 only, where the question says free education); truncated
idea gists (list/verdict continuation cut off); sampled items for
2026 de42/de12/de62/de82/de142/de102/de122/de22 and 2025
de52/de112/de72/de54/de92/de12/de70/de102/de86/de32 (+2026 de112/de152
alt VI). Touches academic-v2.json, 2025.json, 2026.json, handwriting.json.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["academic-v2.json", "2025.json", "2026.json", "handwriting.json"]
counts = {}


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


# clause prefix -> (named EN subject, named VI subject)
CLAUSE_NAMES = {
 "teaching international news as a school subject is a waste": ("Critics of teaching international news as a school subject", "Người phản đối việc dạy tin tức quốc tế thành môn học"),
 "making international news a separate subject at school is a waste": ("Critics of making international news a separate school subject", "Người phản đối việc đưa tin tức quốc tế thành môn riêng ở trường"),
 "making international news a compulsory subject at school is a waste": ("Critics of making international news a compulsory school subject", "Người phản đối việc đưa tin tức quốc tế thành môn bắt buộc ở trường"),
 "learning international news can bring": ("Supporters of teaching international news", "Người ủng hộ việc dạy tin tức quốc tế"),
 "corporate sponsorship can undermine": ("Critics of corporate sponsorship in sport", "Người phê phán tài trợ doanh nghiệp trong thể thao"),
 "corporate sponsorship brings substantial": ("Supporters of corporate sponsorship in sport", "Người ủng hộ tài trợ doanh nghiệp trong thể thao"),
 "people who work hard deserve": ("Supporters of low taxes on high earners", "Người ủng hộ thuế thấp đối với người thu nhập cao"),
 "alternative punishments are often": ("Supporters of alternative punishments", "Người ủng hộ hình phạt thay thế"),
 "prison serves essential functions": ("Supporters of imprisonment", "Người ủng hộ hình phạt tù"),
 "serious crimes committed by young people": ("Supporters of adult-level penalties for serious youth crime", "Người ủng hộ mức phạt như người lớn cho tội nghiêm trọng của người trẻ"),
 "younger drivers are statistically": ("Supporters of raising the driving age", "Người ủng hộ nâng độ tuổi lái xe"),
 "a test can check basic knowledge": ("Supporters of a cycling test", "Người ủng hộ bài kiểm tra đi xe đạp"),
 "the Internet has widened access": ("Those who see libraries as less necessary in the internet age", "Người cho rằng thư viện kém cần thiết hơn trong thời Internet"),
 "wider online access reduces the need": ("Those who see libraries as less necessary in the internet age", "Người cho rằng thư viện kém cần thiết hơn trong thời Internet"),
 "advanced computers reduce the need": ("Those who see libraries as less necessary in the computer age", "Người cho rằng thư viện kém cần thiết hơn trong thời máy tính"),
 "free public libraries remain essential": ("Supporters of free public libraries", "Người ủng hộ thư viện công cộng miễn phí"),
 "libraries remain valuable": ("Supporters of public libraries", "Người ủng hộ thư viện công cộng"),
 "the primary purpose of museums should be educational": ("Supporters of an educational purpose for museums", "Người ủng hộ mục đích giáo dục của bảo tàng"),
 "museums should be engaging experiences": ("Supporters of engaging, audience-focused museums", "Người ủng hộ bảo tàng hấp dẫn, hướng tới công chúng"),
 "visits to museums should be engaging": ("Supporters of engaging, audience-focused museums", "Người ủng hộ bảo tàng hấp dẫn, hướng tới công chúng"),
 "exceptional artistic ability is an innate gift": ("Those who see artistic ability as innate", "Người cho rằng khả năng nghệ thuật là bẩm sinh"),
 "artistic ability can be developed": ("Those who see artistic ability as developable", "Người cho rằng khả năng nghệ thuật có thể rèn luyện"),
 "vertical cities are more sustainable": ("Supporters of vertical cities", "Người ủng hộ thành phố phát triển theo chiều cao"),
 "low-rise layouts offer": ("Supporters of low-rise layouts", "Người ủng hộ bố cục thấp tầng"),
 "sport is essentially a pastime": ("Those who see sport as mainly entertainment", "Người coi thể thao chủ yếu là giải trí"),
 "sport has an important role": ("Those who see sport as socially important", "Người coi thể thao có vai trò xã hội quan trọng"),
 "parents should remain primarily responsible for transporting": ("Supporters of parental responsibility for school transport", "Người ủng hộ cha mẹ chịu trách nhiệm chính đưa con đến trường"),
 "government-organised transport can reduce": ("Supporters of government-organised school transport", "Người ủng hộ đưa đón học sinh do nhà nước tổ chức"),
 "government-funded school transport can improve": ("Supporters of government-funded school transport", "Người ủng hộ đưa đón học sinh do nhà nước tài trợ"),
 "technology has enabled new and more sophisticated forms of crime": ("Those who stress technology-enabled crime", "Người nhấn mạnh tội phạm nhờ công nghệ"),
 "technology can strengthen prevention": ("Those who stress technology in crime prevention", "Người nhấn mạnh vai trò công nghệ trong phòng chống tội phạm"),
 "the costs of hosting major sporting events": ("Critics of hosting major sporting events", "Người phê phán việc đăng cai sự kiện thể thao lớn"),
 "hosting major events like the Olympics": ("Supporters of hosting major sporting events", "Người ủng hộ đăng cai sự kiện thể thao lớn"),
 "hosting a major event can bring": ("Supporters of hosting major events", "Người ủng hộ đăng cai sự kiện lớn"),
 "a major sporting event can benefit": ("Supporters of hosting major sporting events", "Người ủng hộ đăng cai sự kiện thể thao lớn"),
 "the state has both the power": ("Supporters of state responsibility for public health", "Người ủng hộ trách nhiệm của nhà nước về sức khỏe cộng đồng"),
 "individuals should take primary responsibility for diet": ("Supporters of individual responsibility for health", "Người ủng hộ trách nhiệm cá nhân về sức khỏe"),
 "mixed-ability classrooms are generally better": ("Supporters of mixed-ability classrooms", "Người ủng hộ lớp học đa năng lực"),
 "selecting students by academic ability": ("Supporters of selecting students by ability", "Người ủng hộ phân nhóm học sinh theo năng lực"),
 "printed books remain valuable": ("Supporters of printed books", "Người ủng hộ sách in"),
 "printed books remain useful": ("Supporters of printed books", "Người ủng hộ sách in"),
 "electronic books offer": ("Supporters of electronic books", "Người ủng hộ sách điện tử"),
 "increasing global contact threatens": ("Those who fear for national identity", "Người lo ngại cho bản sắc dân tộc"),
 "increased business and cultural contact is largely positive": ("Supporters of increasing business and cultural contact", "Người ủng hộ tăng tiếp xúc thương mại và văn hóa"),
 "each nation should retain its own legal system": ("Supporters of national legal systems", "Người ủng hộ hệ thống pháp luật riêng của mỗi quốc gia"),
 "a single global legal system could": ("Supporters of a single global legal system", "Người ủng hộ một hệ thống pháp luật toàn cầu duy nhất"),
 "scientific research delivers the most direct": ("Supporters of prioritising scientific research", "Người ủng hộ ưu tiên nghiên cứu khoa học"),
 "investing in science education drives": ("Supporters of prioritising science education", "Người ủng hộ ưu tiên giáo dục khoa học"),
 "international organisations are uniquely positioned": ("Supporters of international organisations", "Người ủng hộ các tổ chức quốc tế"),
 "films and video records make historical": ("Those who value film and video for history", "Người coi trọng phim và video đối với lịch sử"),
 "prolonged unhappiness at work can": ("Those who stress the harm of unhappy work", "Người nhấn mạnh tác hại của công việc không hạnh phúc"),
 "a widely used international language could": ("Supporters of a common international language", "Người ủng hộ một ngôn ngữ quốc tế chung"),
 "excessive television viewing damages": ("Those who stress the harm of excessive television viewing", "Người nhấn mạnh tác hại của việc xem tivi quá nhiều"),
 "excessive screen time damages": ("Those who stress the harm of excessive screen time", "Người nhấn mạnh tác hại của thời gian màn hình quá nhiều"),
 "the content children watch has a more direct": ("Those who stress television content over viewing time", "Người nhấn mạnh nội dung tivi hơn thời lượng xem"),
 "the content children watch matters more": ("Those who stress television content over viewing time", "Người nhấn mạnh nội dung tivi hơn thời lượng xem"),
 "the amount of time children spend watching television": ("Those who stress viewing time over content", "Người nhấn mạnh thời lượng xem hơn nội dung"),
 "charity organisations should extend aid wherever": ("Supporters of aid wherever need is greatest", "Người ủng hộ viện trợ nơi nhu cầu lớn nhất"),
 "charities should help only people in their own country": ("Supporters of domestic-only charity", "Người ủng hộ từ thiện chỉ trong nước"),
 "work provides not only income": ("Those who stress the non-financial value of work", "Người nhấn mạnh giá trị phi tài chính của công việc"),
 "university is not the best route": ("Those who stress alternatives to university", "Người nhấn mạnh các lựa chọn thay thế đại học"),
 "a university education provides essential": ("Supporters of university education", "Người ủng hộ giáo dục đại học"),
 "limited conservation resources should focus": ("Supporters of focusing conservation on endangered species", "Người ủng hộ tập trung bảo tồn vào loài nguy cấp"),
 "all wild animals deserve": ("Supporters of protecting all wild animals", "Người ủng hộ bảo vệ mọi động vật hoang dã"),
 "parents have a fundamental duty": ("Those who stress parental responsibility for children's behaviour", "Người nhấn mạnh trách nhiệm của cha mẹ về hành vi của con"),
 "housing is a fundamental human right": ("Those who see housing as a fundamental right", "Người coi nhà ở là quyền cơ bản"),
 "a flight can create substantial emissions": ("Those who stress aviation emissions", "Người nhấn mạnh phát thải hàng không"),
 "imitation is a fundamental human trait": ("Those who stress imitation in human behaviour", "Người nhấn mạnh bắt chước trong hành vi con người"),
 "smaller classes offer significant": ("Supporters of smaller classes", "Người ủng hộ lớp học nhỏ hơn"),
 "class size matters less": ("Those who stress teaching quality over class size", "Người nhấn mạnh chất lượng giảng dạy hơn sĩ số lớp"),
 "the housing crisis in major cities": ("Supporters of government intervention in housing", "Người ủng hộ nhà nước can thiệp vào nhà ở"),
 "governments must strictly control fresh water": ("Supporters of strict government control of water use", "Người ủng hộ nhà nước kiểm soát chặt việc dùng nước"),
 "taxing unhealthy food is a more effective": ("Supporters of taxing unhealthy food", "Người ủng hộ đánh thuế thực phẩm không lành mạnh"),
 "making fruits and vegetables cheaper": ("Supporters of cheaper fruit and vegetables", "Người ủng hộ giảm giá trái cây và rau củ"),
 "parents are the earliest and most influential teachers": ("Those who see parents as the main teachers of environmental values", "Người coi cha mẹ là người dạy giá trị môi trường chính"),
 "schools should lead because they can teach recycling": ("Those who see schools as leading on recycling education", "Người coi nhà trường dẫn dắt giáo dục tái chế"),
 "many consumers consciously ignore advertisements": ("Those who stress consumers' resistance to advertising", "Người nhấn mạnh khả năng kháng quảng cáo của người tiêu dùng"),
 "free university education promotes equal opportunity": ("Supporters of free university education", "Người ủng hộ giáo dục đại học miễn phí"),
 "free education can widen opportunity": ("Supporters of free education", "Người ủng hộ giáo dục miễn phí"),
 "university students can reasonably pay": ("Supporters of student contributions", "Người ủng hộ sinh viên đóng góp một phần"),
 "expanding road capacity can relieve": ("Supporters of expanding road capacity", "Người ủng hộ mở rộng năng lực đường bộ"),
 "greater investment in public transport is a more effective": ("Supporters of greater public-transport investment", "Người ủng hộ đầu tư nhiều hơn cho giao thông công cộng"),
 "keeping all students in school until 18": ("Supporters of keeping students in school until 18", "Người ủng hộ giữ học sinh ở trường đến 18 tuổi"),
 "advertising also creates serious social harms": ("Critics of advertising's social effects", "Người phê phán tác động xã hội của quảng cáo"),
 "advertising plays a vital role": ("Those who stress advertising's economic role", "Người nhấn mạnh vai trò kinh tế của quảng cáo"),
 "advertising can play an important role": ("Those who stress advertising's economic role", "Người nhấn mạnh vai trò kinh tế của quảng cáo"),
 "interviews remain a valuable recruitment tool": ("Supporters of job interviews", "Người ủng hộ phỏng vấn tuyển dụng"),
 "digital technology now provides easy": ("Those who stress digital access to cultural heritage", "Người nhấn mạnh tiếp cận số tới di sản văn hóa"),
 "job satisfaction matters because": ("Those who prioritise job satisfaction", "Người ưu tiên sự hài lòng trong công việc"),
 "having a permanent job is important": ("Those who prioritise job security", "Người ưu tiên sự ổn định việc làm"),
 "sending messages could produce": ("Supporters of sending messages into space", "Người ủng hộ gửi thông điệp vào vũ trụ"),
 "actively announcing Earth": ("Critics of announcing Earth's presence", "Người phản đối việc công bố sự hiện diện của Trái Đất"),
 "women should have equal access": ("Supporters of equal access to police and military roles", "Người ủng hộ tiếp cận bình đẳng vào lực lượng cảnh sát và quân đội"),
 "some roles impose extreme physical demands": ("Critics of equal access to physically demanding roles", "Người phản đối tiếp cận bình đẳng vào vai trò đòi hỏi thể lực cao"),
 "young people should have room to pursue careers": ("Supporters of career choice based on interest", "Người ủng hộ chọn nghề theo sở thích"),
 "career plans need to be realistic": ("Supporters of realistic career plans", "Người ủng hộ kế hoạch nghề nghiệp thực tế"),
 "career plans also need to be realistic": ("Supporters of realistic career plans", "Người ủng hộ kế hoạch nghề nghiệp thực tế"),
 "government support for retirees is necessary": ("Supporters of government support for retirees", "Người ủng hộ nhà nước hỗ trợ người nghỉ hưu"),
 "individuals should also save for retirement": ("Supporters of individual retirement saving", "Người ủng hộ cá nhân tự tiết kiệm hưu trí"),
 "individuals should save for retirement": ("Supporters of individual retirement saving", "Người ủng hộ cá nhân tự tiết kiệm hưu trí"),
 "dangerous sports can justify restrictions": ("Supporters of restricting dangerous sports", "Người ủng hộ hạn chế thể thao nguy hiểm"),
 "adults should normally be free to choose risky sports": ("Supporters of free choice in risky sports", "Người ủng hộ tự do lựa chọn thể thao mạo hiểm"),
 "robots can support human development": ("Supporters of robot adoption", "Người ủng hộ ứng dụng robot"),
 "rapid robot adoption can harm society": ("Critics of rapid robot adoption", "Người phê phán ứng dụng robot quá nhanh"),
 "hard work and determination are major drivers": ("Those who stress hard work in success", "Người nhấn mạnh chăm chỉ trong thành công"),
 "money, appearance and social background": ("Those who stress background advantages in success", "Người nhấn mạnh lợi thế xuất thân trong thành công"),
 "climate change creates serious business risks": ("Those who stress climate risks to business", "Người nhấn mạnh rủi ro khí hậu đối với doanh nghiệp"),
 "climate change also creates new markets": ("Those who stress climate-related business opportunities", "Người nhấn mạnh cơ hội kinh doanh từ biến đổi khí hậu"),
 "species loss is a major environmental problem": ("Those who prioritise species loss", "Người ưu tiên vấn đề mất loài"),
 "broader environmental pressures such as climate change": ("Those who prioritise broader environmental pressures", "Người ưu tiên các áp lực môi trường rộng hơn"),
 "climate change, pollution and habitat destruction affect": ("Those who prioritise broader environmental pressures", "Người ưu tiên các áp lực môi trường rộng hơn"),
 "international cooperation is also crucial for world business": ("Those who stress cooperation for world business", "Người nhấn mạnh hợp tác cho kinh doanh toàn cầu"),
 "environmental protection is a central benefit": ("Those who stress cooperation for environmental protection", "Người nhấn mạnh hợp tác bảo vệ môi trường"),
 "unrestricted growth can damage the environment": ("Critics of unrestricted growth", "Người phê phán tăng trưởng không giới hạn"),
 "economic growth can reduce hunger": ("Supporters of economic growth", "Người ủng hộ tăng trưởng kinh tế"),
 "domestic production matters because": ("Supporters of domestic film and television production", "Người ủng hộ sản xuất phim và truyền hình trong nước"),
 "foreign films and television programmes are valuable": ("Supporters of foreign film and television", "Người ủng hộ phim và truyền hình nước ngoài"),
 "global sameness can weaken local economies": ("Critics of global sameness", "Người phê phán sự đồng nhất toàn cầu"),
 "similar shops and products can benefit consumers": ("Supporters of global retail competition", "Người ủng hộ cạnh tranh bán lẻ toàn cầu"),
 "education should also help individuals pursue personal ambitions": ("Those who stress personal ambitions in education", "Người nhấn mạnh tham vọng cá nhân trong giáo dục"),
 "education should prepare people to contribute to society": ("Those who stress social contribution in education", "Người nhấn mạnh đóng góp xã hội trong giáo dục"),
 "very high salaries can be justified": ("Supporters of very high salaries", "Người ủng hộ lương rất cao"),
 "governments should cap extreme salaries": ("Supporters of capping extreme salaries", "Người ủng hộ giới hạn lương cực cao"),
 "governments may wish to limit extreme pay": ("Supporters of limiting extreme pay", "Người ủng hộ giới hạn lương cực cao"),
 "searching for life beyond Earth": ("Supporters of searching for life beyond Earth", "Người ủng hộ tìm kiếm sự sống ngoài Trái Đất"),
 "public spending should prioritise urgent Earth-based problems": ("Supporters of prioritising Earth-based problems", "Người ủng hộ ưu tiên vấn đề trên Trái Đất"),
 "following social traditions can benefit": ("Supporters of following social traditions", "Người ủng hộ tuân theo truyền thống xã hội"),
 "young people need freedom to behave as individuals": ("Supporters of individual freedom for young people", "Người ủng hộ tự do cá nhân cho người trẻ"),
 "a certain prison sentence deters offending": ("Supporters of fixed prison sentences", "Người ủng hộ án tù cố định"),
 "that genetics, living conditions and medical care": ("Those who stress genetics and living conditions in lifespan", "Người nhấn mạnh di truyền và điều kiện sống đối với tuổi thọ"),
 "homes with little or no outdoor space": ("Supporters of compact urban homes", "Người ủng hộ nhà đô thị nhỏ gọn"),
 "investment in healthy lifestyles can reduce": ("Supporters of investment in healthy lifestyles", "Người ủng hộ đầu tư vào lối sống lành mạnh"),
 "history can seem of limited practical value": ("Those who question the practical value of history", "Người đặt câu hỏi về giá trị thực tiễn của lịch sử"),
 "studying history remains valuable": ("Supporters of studying history", "Người ủng hộ học lịch sử"),
 "work can provide a valuable social network": ("Those who value workplace social networks", "Người coi trọng mạng lưới xã hội nơi làm việc"),
 "a social life outside work is important": ("Those who value a social life outside work", "Người coi trọng đời sống xã hội ngoài công việc"),
 "adults can learn many practical skills independently": ("Supporters of independent adult learning", "Người ủng hộ người lớn tự học"),
 "a teacher is better for complex": ("Those who stress teachers for complex skills", "Người nhấn mạnh vai trò giáo viên với kỹ năng phức tạp"),
 "funding elite sports facilities can benefit": ("Supporters of funding elite sports facilities", "Người ủng hộ tài trợ cơ sở thể thao đỉnh cao"),
 "facilities for ordinary people generate": ("Supporters of sports facilities for ordinary people", "Người ủng hộ cơ sở thể thao cho người dân thường"),
 "facilities for ordinary people benefit": ("Supporters of sports facilities for ordinary people", "Người ủng hộ cơ sở thể thao cho người dân thường"),
 "governments carry major responsibility because transport": ("Those who stress government responsibility for transport pollution", "Người nhấn mạnh trách nhiệm của chính phủ về ô nhiễm giao thông"),
 "individuals also influence transport pollution": ("Those who stress individual responsibility for transport pollution", "Người nhấn mạnh trách nhiệm cá nhân về ô nhiễm giao thông"),
 "access to water for daily living": ("Supporters of household choice in water use", "Người ủng hộ lựa chọn hộ gia đình trong việc dùng nước"),
 "household choice and voluntary conservation": ("Supporters of household choice in water use", "Người ủng hộ lựa chọn hộ gia đình trong việc dùng nước"),
 "parents as early and influential guides": ("Those who see parents as the main teachers of environmental values", "Người coi cha mẹ là người dạy giá trị môi trường chính"),
 "genetics, living conditions and medical care": ("Those who stress genetics and living conditions in lifespan", "Người nhấn mạnh di truyền và điều kiện sống đối với tuổi thọ"),
 "prison can deter crime": ("Supporters of imprisonment", "Người ủng hộ hình phạt tù"),
 "films": ("Those who value film and video for history", "Người coi trọng phim và video đối với lịch sử"),
}


# Exact fragment replacements (EN + VI), applied to learner-facing fields
# only (not analysis/pitfalls/notes, which may quote the flawed form).
REPLACEMENTS = [
 # mass transit (BrE bank)
 ("easier to serve by mass transit", "easier to serve with public transport"),
 ("serve by mass transit", "serve with public transport"),
 ("dễ phục vụ bằng vận tải công cộng", "dễ phục vụ bằng giao thông công cộng"),
 # overwhelmingly positive inside largely_disagree (2025 de52 alt routes)
 ("However, I largely disagree with this view because mobile communication technology has transformed society in overwhelmingly positive ways.",
  "However, I largely disagree that the disadvantages outweigh the benefits, because mobile communication technology bridges distance and makes useful information more accessible."),
 # excessive-use narrowing (2025 de52 completely_agree)
 ("Excessive smartphone use can reduce", "Mobile communication technology can reduce"),
 ("Việc sử dụng điện thoại thông minh quá mức có thể làm giảm", "Công nghệ truyền thông di động có thể làm giảm"),
 ("excessive use can undermine their relationships", "mobile communication technology can undermine their relationships"),
 ("việc sử dụng quá mức có thể làm suy yếu các mối quan hệ", "công nghệ truyền thông di động có thể làm suy yếu các mối quan hệ"),
 # charity begin at home -> domestic-only view (2026 de142, 2025 de64)
 ("charity should begin at home, addressing the pressing needs of one's own community first",
  "charities should help only people in their own country, addressing the pressing needs of their own community rather than sending aid abroad"),
 ("I believe that charity should begin at home, addressing the pressing needs of one's own community first.",
  "I believe charities should help only people in their own country, because pressing local needs remain unmet and donors can hold domestic organisations to account more directly."),
 ("từ thiện nên bắt đầu từ nhà, giải quyết trước những nhu cầu cấp bách của cộng đồng mình",
  "tổ chức từ thiện chỉ nên giúp người trong nước mình, giải quyết nhu cầu cấp thiết của cộng đồng mình thay vì gửi viện trợ ra nước ngoài"),
 ("Tôi cho rằng từ thiện nên bắt đầu từ nhà, giải quyết trước những nhu cầu cấp bách của cộng đồng mình.",
  "Tôi cho rằng tổ chức từ thiện nên chỉ giúp người trong nước mình, vì nhu cầu cấp bách tại chỗ vẫn chưa được đáp ứng và nhà tài trợ có thể buộc tổ chức trong nước giải trình trực tiếp hơn."),
 ("charity should begin at home", "charities should help only people in their own country"),
 # celebrity obsession narrowing (2025 de72)
 ("While celebrity obsession can have negative effects,", "While uncritical admiration of media personalities and sports stars can have negative effects,"),
 ("celebrity obsession", "uncritical admiration of media personalities and sports stars"),
 ("Trong khi sự ám ảnh người nổi tiếng có thể gây tác động tiêu cực,", "Trong khi ngưỡng mộ thiếu phê phán các nhân vật truyền thông và ngôi sao thể thao có thể gây tác động tiêu cực,"),
 ("ám ảnh người nổi tiếng", "ngưỡng mộ thiếu phê phán người nổi tiếng"),
 # de54 intro exchange/benefits/erodes -> contact/positive/loss
 ("Whether growing business and cultural exchange between nations brings more benefits or erodes national identities remains a subject of debate.",
  "Whether increasing business and cultural contact between countries has many positive effects or can lead to a loss of national identity remains a subject of debate."),
 ("Việc trao đổi thương mại và văn hóa ngày càng tăng giữa các quốc gia mang lại nhiều lợi ích hơn hay làm xói mòn bản sắc dân tộc vẫn là chủ đề tranh luận.",
  "Việc tăng cường tiếp xúc thương mại và văn hoá giữa các quốc gia có nhiều tác động tích cực hay có thể dẫn đến mất bản sắc dân tộc vẫn là chủ đề tranh luận."),
 ("Countries should embrace international business and cultural exchange for their economic and social benefits",
  "Countries should embrace increasing business and cultural contact for its economic and social benefits"),
 ("Các quốc gia nên tận dụng lợi ích kinh tế và xã hội từ kinh doanh quốc tế và giao lưu văn hóa,",
  "Các quốc gia nên đón nhận tiếp xúc thương mại và văn hóa ngày càng tăng vì lợi ích kinh tế và xã hội của nó,"),
 ("International exchange should be welcomed for its economic and social gains,",
  "Increasing business and cultural contact should be welcomed for its economic and social gains,"),
 ("Trao đổi quốc tế nên được đón nhận vì lợi ích kinh tế và xã hội,",
  "Tiếp xúc thương mại và văn hóa ngày càng tăng nên được đón nhận vì lợi ích kinh tế và xã hội,"),
 ("Cross-border exchange promotes", "Cross-border contact promotes"),
 ("Trao đổi xuyên biên giới thúc đẩy", "Tiếp xúc xuyên biên giới thúc đẩy"),
 ("business and cultural exchange also drives", "business and cultural contact also drives"),
 ("giao lưu thương mại và văn hóa cũng thúc đẩy", "tiếp xúc thương mại và văn hóa cũng thúc đẩy"),
 ("protecting those channels allows cultural exchange without requiring isolation",
  "protecting those channels allows business and cultural contact without requiring isolation"),
 # de92 paraphrase causal attribution (As ... shutting)
 ("As more people buy goods online, numerous neighbourhood shops are shutting; the question is whether this overall change is positive or negative.",
  "More people are buying goods online while numerous neighbourhood shops are shutting; the question is whether this overall change is positive or negative."),
 ("Khi ngày càng nhiều người mua hàng trực tuyến, nhiều cửa hàng khu dân cư đóng cửa; câu hỏi là thay đổi tổng thể này tích cực hay tiêu cực.",
  "Ngày càng nhiều người mua hàng trực tuyến trong khi nhiều cửa hàng khu dân cư đóng cửa; câu hỏi là thay đổi tổng thể này tích cực hay tiêu cực."),
 # de70 everyone narrowed to citizens
 ("governments should provide free housing to all citizens who cannot afford accommodation",
  "governments should provide free housing for everyone who cannot afford it"),
 # de102 may -> vital overstatement
 ("advertising plays a vital role in stimulating economic growth and sustaining modern market economies",
  "advertising can play an important role in stimulating economic growth and sustaining modern market economies"),
 ("quảng cáo đóng vai trò thiết yếu trong việc kích thích tăng trưởng kinh tế và duy trì nền kinh tế thị trường hiện đại",
  "quảng cáo có thể đóng vai trò quan trọng trong việc kích thích tăng trưởng kinh tế và duy trì nền kinh tế thị trường hiện đại"),
 ("its role in stimulating economic growth and sustaining modern market economies remains vital",
  "its possible role in stimulating economic growth and sustaining modern market economies remains important"),
 ("vai trò của nó trong việc kích thích tăng trưởng kinh tế và duy trì nền kinh tế thị trường hiện đại vẫn thiết yếu",
  "vai trò có thể có của nó trong việc kích thích tăng trưởng kinh tế và duy trì nền kinh tế thị trường hiện đại vẫn quan trọng"),
 # de12 (2026) not justified strengthened / inherently-simply narrowing
 ("Spending on technology for exploring space cannot be justified when",
  "Spending on technology for exploring space is not justified when"),
 ("Chi tiêu cho công nghệ khám phá vũ trụ không thể biện minh khi",
  "Chi tiêu cho công nghệ khám phá vũ trụ không chính đáng khi"),
 ("spending on space-exploration technology is inherently unjustified simply because other needs exist",
  "spending on space-exploration technology is unjustified because other needs exist"),
 ("chi tiêu cho công nghệ khám phá vũ trụ vốn không chính đáng chỉ vì tồn tại những nhu cầu khác",
  "chi tiêu cho công nghệ khám phá vũ trụ không chính đáng vì tồn tại những nhu cầu khác"),
 # de86 completely_agree condition weakening
 ("I support paying full university tuition because it can widen access and strengthen the workforce, provided that the policy includes adequate funding and teaching capacity.",
  "I support paying full university tuition because it can widen access and strengthen the workforce, and the policy should include adequate funding and teaching capacity."),
 ("Tôi ủng hộ việc chi trả toàn bộ học phí đại học vì chính sách này có thể mở rộng cơ hội học tập và tăng cường nguồn nhân lực, với điều kiện có đủ kinh phí và năng lực giảng dạy.",
  "Tôi ủng hộ việc chi trả toàn bộ học phí đại học vì chính sách này có thể mở rộng cơ hội học tập và tăng cường nguồn nhân lực, đồng thời chính sách cần có đủ kinh phí và năng lực giảng dạy."),
 ("Publicly funded tuition can help develop a skilled workforce when university places are aligned with genuine labour-market needs.",
  "Publicly funded tuition can help develop a skilled workforce because university places can be aligned with genuine labour-market needs."),
 # de42 conclusion VI truncated worth investigating
 ("cho họ điều đáng tìm.", "cho họ điều đáng tìm hiểu."),
 # alt VI stray However (2026 de142 view_b alternative)
 ("Tuy nhiên, tôi tin các tổ chức từ thiện nên mở rộng viện trợ",
  "Tôi tin các tổ chức từ thiện nên mở rộng viện trợ"),
]

# Cloze hint corrections keyed by (example substring, span text)
HINT_FIXES = [
 ("tracing a family line meant", "tracing",
  "Danh động từ làm chủ ngữ của meant, chỉ việc truy tìm dòng họ."),
 ("communication and understanding of society", "understanding",
  "Danh từ làm tân ngữ của develop, song song với critical thinking/communication."),
 ("without immediately changing housing", "changing",
  "Danh động từ sau giới từ without: thay đổi chỗ ở."),
 ("strengthen understanding between generations", "understanding",
  "Danh từ làm tân ngữ của strengthen, chỉ sự hiểu biết lẫn nhau."),
 ("Understanding how policies", "Understanding",
  "Danh động từ làm chủ ngữ, chỉ việc hiểu cách chính sách hình thành."),
 ("when budgets tighten", "budgets",
  "Danh từ số nhiều làm chủ ngữ của tighten, chỉ ngân sách."),
 ("A flight added solely", "added",
  "Phân từ quá khứ bổ nghĩa cho flight: chuyến bay được thêm vào."),
 ("improving driver training", "improving",
  "Dạng V-ing song song trong chuỗi ba hành động sau By."),
 ("discourages people from improving", "improving",
  "Danh động từ sau giới từ from trong cấu trúc discourage somebody from doing something."),
 ("Land, building materials", "building",
  "Danh từ bổ nghĩa đứng trước materials: vật liệu xây dựng."),
 ("building more roads is", "building",
  "Danh động từ làm chủ ngữ, chỉ việc xây thêm đường."),
 ("preventing intended benefits from reaching", "from",
  "Giới từ đi sau prevent trong cấu trúc ngăn điều gì xảy ra."),
 ("meeting everyday costs", "meeting",
  "Danh động từ song song với spending/saving: chi trả các chi phí hằng ngày."),
 ("meeting ongoing housing obligations", "meeting",
  "Danh động từ làm chủ ngữ: việc đáp ứng các nghĩa vụ nhà ở thường xuyên."),
 ("Changing personal priorities", "Changing",
  "Tính từ dạng phân từ bổ nghĩa cho priorities: những ưu tiên đang thay đổi."),
 ("across changing situations", "changing",
  "Tính từ dạng phân từ bổ nghĩa cho situations: những hoàn cảnh đang thay đổi."),
 ("uncertain and slow to materialise", "slow",
  "Tính từ đi với to materialise: chậm trở thành hiện thực."),
]

# Meta near-synonym conditions -> genuine usage conditions
CONDITION_FIXES = [
 ("Rent-free chỉ miễn tiền thuê, vẫn có thể trả tiện ích/dịch vụ; free housing trong đề là cung cấp không thu tiền nhà ở.",
  "Rent-free chỉ miễn tiền thuê, vẫn có thể phải trả tiện ích/dịch vụ; free housing là nhà ở được cung cấp không thu tiền."),
 ("Unjustified gọn hơn; not justified giữ nguyên văn đề.",
  "Unjustified là tính từ gọn hơn; not justified nhấn mạnh việc chi tiêu không có cơ sở biện minh."),
 ("Demanding conditions không có nguyên văn trong câu gốc; extreme limits mới là cụm từ then chốt đúng.",
  "Demanding conditions chỉ điều kiện khắc nghiệt nói chung; extreme limits nhấn mạnh giới hạn cực đoan về trọng lượng, năng lượng và sửa chữa."),
 ("Cụm dài rõ phạm vi mọi người; universal là điểm tranh luận về trợ cấp người giàu.",
  "Free university education for all rõ phạm vi mọi sinh viên; universal free tuition nhấn mạnh miễn học phí đồng loạt, kể cả người có thể tự trả."),
 ("Course fees có thể gồm phí khoá học cụ thể; tuition fees là phí giảng dạy đại học nói chung, không gồm ăn ở.",
  "Course fees có thể gồm các khoản phí của một khoá học cụ thể; tuition fees là học phí giảng dạy, không gồm chi phí ăn ở."),
]

SKIP_KEYS = {"analysis", "pitfalls", "note", "question", "source_url",
             "source_name", "source_urls", "ipa_br", "near_synonym_ipa_br"}


def apply_replacements(s):
    s = re.sub(r"(vì vậy ){2,}", "vì vậy ", s)
    s = re.sub(r"đáng tìm(?: hiểu)+", "đáng tìm hiểu", s)
    for a, b in REPLACEMENTS:
        if a in s:
            s = s.replace(a, b)
            bump("replacements")
    return s


SUPPORTERS_RE = re.compile(
    r"^Supporters (?:of (?:this|the first|the second|the opposing) view )?"
    r"(argue|emphasise|favour|regard) (?:that )?(.*)$", re.S)
VI_FRAME_RE = re.compile(
    r"^(Những người|Người|những người|người) ủng hộ "
    r"(?:quan điểm (?:này|thứ nhất|thứ hai|đầu tiên|đối lập|ngược lại) )?"
    r"cho rằng ")
VI_FRAME_MID_RE = re.compile(
    r"(Những người|Người|những người|người) ủng hộ "
    r"(?:quan điểm (?:này|thứ nhất|thứ hai|đầu tiên|đối lập|ngược lại) )?"
    r"cho rằng ")


def clause_name(clause):
    for prefix, names in CLAUSE_NAMES.items():
        if clause.startswith(prefix):
            return names
    return None


def fix_supporters_en(s):
    m = SUPPORTERS_RE.match(s.strip())
    if not m:
        return s
    verb, clause = m.group(1), m.group(2)
    names = clause_name(clause)
    if not names:
        bump("supporters_unmapped")
        return s
    bump("supporters_named")
    if verb == "argue":
        return f"{names[0]} argue that {clause}"
    return f"{names[0]} {verb} {clause}"


def fix_supporters_vi(s, en_clause=None):
    # VI frame at start or after a label prefix; name from EN clause if known
    if not en_clause:
        return s
    names = clause_name(en_clause)
    if not names:
        return s
    def repl(m):
        bump("supporters_vi_named")
        name = names[1]
        if m.group(1)[0].islower():
            name = name[0].lower() + name[1:]
        return f"{name} cho rằng "
    return VI_FRAME_MID_RE.sub(repl, s, count=1)


SPAN_TEXT_MAP = {"vital": "important", "celebrity obsession": "uncritical admiration",
                 "obsession": "admiration"}


def fix_cloze(entry):
    c = entry.get("cloze")
    if not c:
        return
    ex = entry.get("example_en", "")
    for sub, span_text, hint in HINT_FIXES:
        if sub in ex and c["span"]["text"] == span_text and c.get("hintVi") != hint:
            c["hintVi"] = hint
            bump("hint_fixes")
    span = c["span"]
    if ex[span["start"]:span["end"]] == span["text"]:
        return
    text = SPAN_TEXT_MAP.get(span["text"], span["text"])
    occ = [m.start() for m in re.finditer(re.escape(text), ex)]
    if not occ:
        bump("cloze_span_unfound")
        return
    start = min(occ, key=lambda i: abs(i - span["start"]))
    span.update(start=start, end=start + len(text), text=text)
    c["answers"] = [text if a == span_text_old else a
                    for a in c.get("answers", [])
                    for span_text_old in [span["text"]]] if False else c.get("answers", [])
    bump("cloze_span_shifted")


def extend_gist(rec):
    idea, vi = rec.get("idea", ""), rec.get("vi", "").strip()
    if not idea or not vi:
        return
    m = re.match(r"^([^:]{0,45}:\s*)(.*)$", idea, re.S)
    prefix, core = (m.group(1), m.group(2)) if m and ":" in idea[:50] else ("", idea)
    core = core.strip().rstrip(".")
    if not vi.lower().startswith(core.lower()) or len(vi) <= len(core) + 3:
        return
    nxt = vi[len(core):]
    list_cut = re.match(r"^,\s+[^,;]{0,45}\s+và\s", nxt)
    verdict_cut = re.search(r"(tôi xem|tôi cho rằng|tôi tin|tôi coi|miễn là|"
                            r"với điều kiện|; vì vậy|; do đó|, còn\s|, nhưng\s)", nxt)
    if not (list_cut or verdict_cut):
        return
    if not prefix:
        return  # avoid idea == vi
    rec["idea"] = prefix + vi.rstrip(".")
    bump("gist_extended")


def process_record(rec):
    old_en = rec.get("en", "")
    clause = None
    m = SUPPORTERS_RE.match(old_en.strip())
    if m:
        clause = m.group(2)
    rec["en"] = fix_supporters_en(apply_replacements(old_en))
    if clause:
        # clause may itself have been replaced (vital/begin-at-home)
        m2 = SUPPORTERS_RE.match(apply_replacements(old_en).strip())
        if m2:
            clause = m2.group(2)
    rec["vi"] = fix_supporters_vi(apply_replacements(rec.get("vi", "")), clause)
    if "idea" in rec:
        rec["idea"] = fix_supporters_vi(apply_replacements(rec["idea"]), clause)
    names = clause_name(clause) if clause else None
    for field in ("words",):
        if isinstance(rec.get(field), list):
            out = []
            for w in rec[field]:
                w = apply_replacements(w)
                if names and w.strip().lower() in (
                        "opposing view", "first view", "second view",
                        "this view", "supporters argue", "supporters of this view",
                        "supporters of the first view", "supporters of the second view",
                        "supporters of the opposing view"):
                    w = names[0]
                    bump("cue_named")
                out.append(w)
            rec[field] = out
    if "structure" in rec:
        s = apply_replacements(rec["structure"])
        if names:
            for frag in ("Supporters of the opposing view", "Supporters of the first view",
                         "Supporters of the second view", "Supporters of this view",
                         "opposing view", "first view", "second view", "this view",
                         "Supporters argue"):
                if frag in s:
                    s = s.replace(frag, names[0])
                    bump("structure_named")
        rec["structure"] = s
    extend_gist(rec)


def process_tab3(entry):
    old = entry.get("example_en", "")
    entry["example_en"] = fix_supporters_en(apply_replacements(old))
    if "formula" in entry:
        entry["formula"] = apply_replacements(entry["formula"])
    assemblies = entry.get("assembly")
    parts = assemblies if isinstance(assemblies, list) else [assemblies] if assemblies else []
    m = SUPPORTERS_RE.match(apply_replacements(old).strip())
    names = clause_name(m.group(2)) if m else None
    for asm in parts:
        if not isinstance(asm, dict):
            continue
        for chunk in asm.get("chunks", []):
            t = apply_replacements(chunk["text"])
            if names and re.match(r"^Supporters( of .+ view)?$", t.strip()):
                t = names[0]
                bump("chunk_named")
            chunk["text"] = t
        for g in asm.get("movable", []) or []:
            for var in (g.get("variants") or {}).values():
                for k in var:
                    var[k] = apply_replacements(var[k])
    fix_cloze(entry)


def walk(x, key=None):
    if isinstance(x, dict):
        if "en" in x and "vi" in x and "idea" in x:
            process_record(x)
            for k, v in x.items():
                if k not in ("en", "vi", "idea", "words", "structure"):
                    x[k] = walk(v, k)
            return x
        if "example_en" in x and ("assembly" in x or "cloze" in x):
            process_tab3(x)
            return x
        return {k: walk(v, k) for k, v in x.items()}
    if isinstance(x, list):
        return [walk(v, key) for v in x]
    if isinstance(x, str):
        if key in SKIP_KEYS:
            return x
        if key == "near_synonym_conditions":
            for a, b in CONDITION_FIXES:
                if x == a:
                    bump("condition_fixes")
                    return b
            return x
        s = apply_replacements(x)
        s = fix_supporters_en(s)
        # tab4 / label VI frames without EN clause context: leave for
        # record-level handling; generic lower-case frame in tab4 chains
        return s
    return x



def subtree_replace(x, pairs, key=None):
    if isinstance(x, dict):
        return {k: subtree_replace(v, pairs, k) for k, v in x.items()}
    if isinstance(x, list):
        return [subtree_replace(v, pairs, key) for v in x]
    if isinstance(x, str) and key not in SKIP_KEYS and key != "term":
        for a, b in pairs:
            if a in x:
                x = x.replace(a, b)
                bump("targeted_replace")
    return x


def academic_prompt(data, year, pid):
    return next(p for p in data["prompts"] if p["year"] == year and p["id"] == pid)


def fix_tab4_frames(data):
    for p in data["prompts"]:
        for st in p["stances"].values():
            names = []
            for s in st["slots"]:
                m = re.match(r"^(.+?) argue that ", s["en"])
                # named subjects created by this script / pre-existing named
                if m and not s["en"].startswith("Supporters of"):
                    pass
            # derive VI names from slot vi frames already named: tab4 frame
            # fragments match idea cores; replace frame with slot's VI subject
            subjects = []
            for s in st["slots"]:
                vm = re.match(r"^(.+?) cho rằng ", s["vi"])
                if vm and "ủng hộ quan điểm" not in vm.group(1) and re.search(
                        r"(ủng hộ|phản đối|phê phán|coi trọng|nhấn mạnh|ưu tiên|lo ngại|đặt câu hỏi)",
                        vm.group(1)):
                    subjects.append(vm.group(1))
            chain = st.get("tab4_argument_chain") or []
            for i, line in enumerate(chain):
                if VI_FRAME_MID_RE.search(line) and subjects:
                    # pick subject whose clause keywords appear later in line
                    subj = subjects[0]
                    def repl(m, subj=subj):
                        bump("tab4_frame_named")
                        name = subj
                        if m.group(1)[0].islower():
                            name = name[0].lower() + name[1:]
                        return f"{name} cho rằng "
                    chain[i] = VI_FRAME_MID_RE.sub(repl, line, count=1)
                    subjects = subjects[1:] or subjects


def merge_chunks(asm, pairs):
    chunks = asm["chunks"]
    changed = True
    while changed:
        changed = False
        for i in range(len(chunks) - 1):
            if (chunks[i]["text"], chunks[i + 1]["text"]) in pairs:
                old_ids = [chunks[i]["id"], chunks[i + 1]["id"]]
                chunks[i] = {"id": chunks[i]["id"], "role": "part",
                             "text": chunks[i]["text"] + " " + chunks[i + 1]["text"]}
                del chunks[i + 1]
                # renumber + remap
                idmap = {}
                for j, c in enumerate(chunks):
                    idmap[c["id"]] = f"c{j + 1}"
                # merged-away id maps to merged chunk
                idmap[old_ids[1]] = idmap[old_ids[0]]
                for c in chunks:
                    c["id"] = idmap[c["id"]]
                asm["precedence"] = [[idmap[a], idmap[b]] for a, b in asm.get("precedence", [])
                                     if idmap[a] != idmap[b]]
                for g in asm.get("movable", []) or []:
                    g["ids"] = [idmap[i] for i in g["ids"]]
                    if g.get("variants"):
                        g["variants"] = {idmap[k]: v for k, v in g["variants"].items()}
                asm["equivalent"] = [[idmap[i] for i in grp]
                                     for grp in asm.get("equivalent", []) or []]
                bump("chunk_merged")
                changed = True
                break


def targeted(academic, y2025, y2026):
    # 2026 de62 free education (not free tuition)
    pairs = [("free tuition at all levels", "free education at all levels"),
             ("free tuition at every level", "free education at every level"),
             ("Free tuition at all levels", "Free education at all levels"),
             ("miễn học phí mọi cấp kể cả đại học", "giáo dục miễn phí mọi cấp kể cả đại học"),
             ("miễn học phí mọi cấp", "giáo dục miễn phí mọi cấp"),
             ("miễn học phí ở mọi bậc, kể cả đại học", "giáo dục miễn phí ở mọi bậc, kể cả đại học"),
             ("cam kết miễn học phí ở mọi bậc", "cam kết giáo dục miễn phí ở mọi bậc"),
             ("Miễn học phí ở mọi bậc, kể cả đại học", "Giáo dục miễn phí ở mọi bậc, kể cả đại học")]
    p = academic_prompt(academic, 2026, "de62")
    p.update(subtree_replace(p, pairs))
    if "de62" in y2026:
        y2026["de62"].update(subtree_replace(y2026["de62"], pairs))

    # 2026 de42 movable: in-the-past scope + trailing-and conclusion
    p = academic_prompt(academic, 2026, "de42")
    for st in p["stances"].values():
        for t in st["tab3_sentence_structure"]:
            if t["slot"] in ("b1s2", "conclusion"):
                parts = t["assembly"] if isinstance(t["assembly"], list) else [t["assembly"]]
                for asm in parts:
                    if asm and asm.get("movable"):
                        asm["movable"] = []
                        bump("movable_removed_de42")
    # 2026 de12 fragment chunks
    p = academic_prompt(academic, 2026, "de12")
    pairs12 = {("urgent social", "needs"), ("urgent", "needs"),
               ("A proposal to extend a water", "supply,"),
               ("Space missions impose extreme", "limits")}
    for st in p["stances"].values():
        for t in st["tab3_sentence_structure"]:
            parts = t["assembly"] if isinstance(t["assembly"], list) else [t["assembly"]]
            for asm in parts:
                if asm:
                    merge_chunks(asm, pairs12)
    # 2026 de82 alt local-service cross-role in largely_agree concession
    alt = (y2026["de82"]["stances"]["largely_agree"]["body1"]
           ["editorial_2026_alternative"])
    new_alt = {
     "b1_six_a_branch": ("New residents may still drive across the city if affordable homes are far from their workplaces.",
       "Cư dân mới vẫn có thể lái xe qua thành phố nếu nhà giá phải chăng nằm xa nơi làm việc.",
       "Nhà xa nơi làm khiến cư dân mới vẫn lái xe", ["affordable homes", "workplaces"]),
     "b1_six_a_detail": ("Extra car journeys then add to peak-hour traffic before bus or rail capacity can be expanded.",
       "Các chuyến ô tô thêm vào khi đó làm tăng lưu lượng giờ cao điểm trước khi năng lực xe buýt hay đường sắt được mở rộng.",
       "Chuyến ô tô thêm làm tăng lưu lượng giờ cao điểm", ["peak-hour traffic"]),
     "b1_six_a_result": ("Congestion can therefore worsen even though homes and jobs are nominally in the same city.",
       "Ùn tắc vì vậy có thể tệ hơn dù nhà ở và việc làm danh nghĩa cùng trong một thành phố.",
       "Ùn tắc tệ hơn dù nhà và việc cùng thành phố", ["Congestion can therefore worsen"]),
    }
    for slot, (en, vi, idea, words) in new_alt.items():
        rec = alt[slot]
        rec.update(en=en, vi=vi, idea=f"{rec['title']}: {idea}", words=words,
                   structure=f"[{rec['title'].lower()}] — cụm then chốt: {words[0]}.")
        bump("de82_alt_local_fixed")
    # alt VI alignment where primary VI verified (2026 de102/de112/de152)
    for pid in ("de102", "de112", "de152"):
        prim = {}
        for st in y2026[pid]["stances"].values():
            for sec, routes in st.items():
                if isinstance(routes, dict) and "primary" in routes:
                    for s in routes["primary"].values():
                        if isinstance(s, dict) and "en" in s:
                            prim.setdefault(s["en"], s["vi"])
        for st in y2026[pid]["stances"].values():
            for sec, routes in st.items():
                if isinstance(routes, dict):
                    for r, slots in routes.items():
                        if r != "primary" and isinstance(slots, dict):
                            for s in slots.values():
                                if (isinstance(s, dict) and s.get("en") in prim
                                        and s.get("vi") != prim[s["en"]]):
                                    s["vi"] = prim[s["en"]]
                                    bump(f"alt_vi_aligned_{pid}")
    # 2026 de122 potentially label
    p = academic_prompt(academic, 2026, "de122")
    p["stances"]["positive"]["label"] = "Có thể tích cực nếu tài trợ cải tiến dùng chung"
    p["stances"]["negative"]["label"] = "Chủ yếu tiêu cực ở điều kiện hiện tại"
    # 2025 de32 stance labels
    p = academic_prompt(academic, 2025, "de32")
    labels32 = {
      "largely_agree": "Đồng ý phần lớn: quảng bá quá mức hại tính liêm chính",
      "largely_disagree": "Không đồng ý phần lớn: tài trợ doanh nghiệp hỗ trợ thể thao",
      "completely_agree": "Đồng ý hoàn toàn: quảng bá qua thể thao gây hại",
      "completely_disagree": "Không đồng ý hoàn toàn: tài trợ doanh nghiệp có lợi cho thể thao"}
    for k, v in labels32.items():
        p["stances"][k]["label"] = v
    # concession/opposing slot titles de32
    for sk, slot, title in [("largely_agree", "b1s1", "Luận điểm chính (nhượng bộ)"),
                            ("largely_disagree", "b1s1", "Luận điểm chính (quan điểm đối lập)")]:
        for s in p["stances"][sk]["slots"]:
            if s["slot"] == slot:
                s["title"] = title
        for t in p["stances"][sk]["tab3_sentence_structure"]:
            if t["slot"] == slot:
                t["function"] = title
    # 2025 de54 alt labels s5 result not limit/condition
    for st in y2025["de54"]["stances"].values():
        for sec in ("body1", "body2"):
            for r, slots in st[sec].items():
                if r == "primary":
                    continue
                for k, s in slots.items():
                    if k.endswith("_s5") and s.get("title") == "Giới hạn/điều kiện":
                        s["title"] = "Hệ quả"
                        if s.get("idea", "").startswith("Giới hạn/điều kiện:"):
                            s["idea"] = "Hệ quả:" + s["idea"].split(":", 1)[1]
                        bump("de54_alt_label_fixed")
    # 2025 de102 integrated order: synthesis after illustration
    body2 = y2025["de102"]["stances"]["integrated"]["body2"]["primary"]
    if list(body2).index("b2_synthesis_c") < list(body2).index("b2s5"):
        items = [(k, body2[k]) for k in body2 if k != "b2_synthesis_c"]
        items.append(("b2_synthesis_c", body2["b2_synthesis_c"]))
        # keep synthesis last in body2 (before conclusion handled elsewhere)
        body2.clear(); body2.update(items)
        bump("de102_order_fixed")
    p = academic_prompt(academic, 2025, "de102")
    st = p["stances"]["integrated"]
    for field in ("slots", "tab3_sentence_structure"):
        lst = st[field]
        syn = [x for x in lst if x["slot"] == "b2_synthesis_c"]
        if syn:
            lst.remove(syn[0])
            idx = next(i for i, x in enumerate(lst) if x["slot"] == "conclusion")
            lst.insert(idx, syn[0])
    chain = st.get("tab4_argument_chain") or []
    for i, line in enumerate(chain):
        if "điểm cần phân biệt" in line and "→" in line:
            segs = line.split(" → ")
            syn = [s for s in segs if "điểm cần phân biệt" in s]
            if syn and segs.index(syn[0]) < len(segs) - 1:
                segs.remove(syn[0]); segs.append(syn[0].rstrip(".") + ".")
                chain[i] = " → ".join(segs)
                bump("de102_tab4_order_fixed")
    # 2025 de112 cross-route roles: labels + route guidance data
    guidance = {
      "largely_agree": "Thân bài 1 dùng route khoa học (primary) rồi thân bài 2 dùng route cân bằng/bảo vệ môn khác; route balance ở thân bài 1 là nhượng bộ mở đầu và chỉ dùng khi thân bài 2 dùng route science. Không trộn balance + primary thân bài 2 (trùng cân bằng, thiếu lập luận khoa học).",
      "largely_disagree": "Thân bài 1 dùng route cân bằng (primary) rồi thân bài 2 giữ tài trợ khoa học ở mức chi phí thực; route science ở thân bài 1 là quan điểm đối lập và chỉ dùng khi thân bài 2 dùng route balance. Không trộn science + primary thân bài 2 (trùng phía khoa học).",
      "completely_agree": "Cả hai thân bài đều ủng hộ phần ngân sách lớn hơn cho khoa học; route labs_2 nhấn chi phí nguồn lực, không dùng route balance của lập trường khác.",
      "completely_disagree": "Cả hai thân bài đều bác bỏ phần ngân sách lớn hơn cho khoa học; route creative_2 nhấn giá trị môn ngoài khoa học, không dùng route science của lập trường khác."}
    p = academic_prompt(academic, 2025, "de112")
    for sk, text in guidance.items():
        p["stances"][sk]["route_guidance"] = text
        y2025["de112"]["stances"][sk]["route_guidance"] = text
    title_map = {("largely_agree", "body1", "g7_n15_balance_1"): "Luận điểm chính (nhượng bộ)",
                 ("largely_agree", "body1", "g7_n15_balance_2"): "Luận điểm chính (nhượng bộ)",
                 ("largely_agree", "body2", "g7_n15_science_1"): "Luận điểm chính (lập luận chính)",
                 ("largely_agree", "body2", "g7_n15_science_2"): "Luận điểm chính (lập luận chính)",
                 ("largely_disagree", "body1", "g7_n15_science_1"): "Luận điểm chính (quan điểm đối lập)",
                 ("largely_disagree", "body1", "g7_n15_science_2"): "Luận điểm chính (quan điểm đối lập)",
                 ("largely_disagree", "body2", "g7_n15_balance_1"): "Luận điểm chính (lập luận chính)",
                 ("largely_disagree", "body2", "g7_n15_balance_2"): "Luận điểm chính (lập luận chính)"}
    for (sk, sec, route), title in title_map.items():
        slots = y2025["de112"]["stances"][sk][sec][route]
        first = next(iter(slots.values()))
        first["title"] = title
        bump("de112_route_labelled")


def main():
    data = {fn: json.loads((ROOT / fn).read_text(encoding="utf-8")) for fn in FILES}
    for fn in FILES:
        data[fn] = walk(data[fn])
    targeted(data["academic-v2.json"], data["2025.json"], data["2026.json"])
    # sync tab3 formula/example with slot structure/en after edits
    for p in data["academic-v2.json"]["prompts"]:
        for st in p["stances"].values():
            slots = {s["slot"]: s for s in st["slots"]}
            for t in st["tab3_sentence_structure"]:
                slot = slots.get(t["slot"])
                if slot:
                    if t.get("formula") != slot["structure"]:
                        t["formula"] = slot["structure"]; bump("tab3_formula_synced")
                    if t.get("example_en") != slot["en"]:
                        t["example_en"] = slot["en"]; bump("tab3_example_synced")
                        fix_cloze(t)
    fix_tab4_frames(data["academic-v2.json"])
    def repair_cues(x):
        if isinstance(x, dict):
            if "en" in x and isinstance(x.get("words"), list):
                out = []
                for w in x["words"]:
                    w = apply_replacements(w)
                    if "cultural contact" in x["en"]:
                        w = w.replace("cultural exchange", "cultural contact")
                    w = w.replace("channels allows cultural contact",
                                  "business and cultural contact")
                    if "bridges distance" in x["en"]:
                        w = w.replace("positive ways", "bridges distance")
                        w = w.replace("transformed society", "more accessible")
                    if "transformed society in many positive ways" in x["en"]:
                        w = w.replace("bridges distance", "positive ways")
                        w = w.replace("more accessible", "transformed society")
                    if "Direct cultural exchange" in x["en"]:
                        w = w.replace("Direct cultural contact", "Direct cultural exchange")
                    w = w.replace("embrace international business",
                                  "embrace increasing business and cultural contact")
                    w = w.replace("international business", "business and cultural contact")
                    if not re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", x["en"], re.I):
                        m = re.match(r"^(.+?) argue that ", x["en"])
                        if m:
                            w = m.group(1); bump("cue_repaired")
                    out.append(w)
                x["words"] = out
            for v in x.values():
                repair_cues(v)
        elif isinstance(x, list):
            for v in x:
                repair_cues(v)
    for fn in FILES:
        repair_cues(data[fn])
    # rebuild assemblies whose chunks no longer reconstruct the sentence
    for p in data["academic-v2.json"]["prompts"]:
        for st in p["stances"].values():
            for t in st["tab3_sentence_structure"]:
                sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", t["example_en"])
                parts = t["assembly"] if isinstance(t["assembly"], list) else [t["assembly"]] if t["assembly"] else []
                for asm, sent in zip(parts, sentences):
                    if not isinstance(asm, dict):
                        continue
                    joined = " ".join(c["text"] for c in asm["chunks"])
                    if joined == sent.rstrip(".") or joined == sent:
                        if len(asm["chunks"]) >= 3:
                            continue
                    words = sent.rstrip(".").split()
                    n = max(3, min(5, len(asm["chunks"]) or 3))
                    groups = [[] for _ in range(n)]
                    for i, w in enumerate(words):
                        groups[min(n - 1, i * n // max(1, len(words)))].append(w)
                    asm["chunks"] = [{"id": f"c{i+1}", "role": "part",
                                      "text": " ".join(g)} for i, g in enumerate(groups) if g]
                    asm["precedence"] = [[f"c{i+1}", f"c{i+2}"]
                                         for i in range(len(asm["chunks"]) - 1)]
                    asm["movable"] = []
                    asm["equivalent"] = []
                    bump("assembly_rebuilt")
    for fn in FILES:
        indent = 1 if fn == "academic-v2.json" else 2
        (ROOT / fn).write_text(json.dumps(data[fn], ensure_ascii=False, indent=indent) + "\n",
                               encoding="utf-8")
    # regenerate formula frames / assembly roles from edited sentences
    import subprocess, sys
    subprocess.run([sys.executable, str(ROOT / "fix" / "round3b_frames.py")],
                   check=True, capture_output=True, text=True)
    print("round5 done", json.dumps(counts, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
