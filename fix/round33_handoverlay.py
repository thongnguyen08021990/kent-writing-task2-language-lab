#!/usr/bin/env python3
"""Round-33 HAND-EDIT overlay fixer (tab2 + docs only).

Owns ONLY academic-v2.json (tab2_vocabulary + 3 exact assembly
records) and docs (FIX_REPORT.md, remaining-issues.md,
integration-guide.md, qa/README.md), plus this script.
No source/JS/check edits, no commit/push.

Rule: scans only nominate candidates; every final change below
is a hand-written exact replacement.  No systemic rewriting.

Scope:
(1) Tab2 round-27 C sample (.r27c/report.md, seed 2703):
    2 blocking (2025 de1 embed transitivity/subject mismatch;
    2026 de40 populations age POS clause-as-NP) and all 94
    minors, hand-fixed item by item.  de112#8 also aligns the
    sibling de112#9 gloss (tu duy phan bien).
(2) Corpus candidate scans, hand-reviewed (scratch
    ~/workspace/.r33hov/): POS clause-as-NP 7 candidates ->
    only de40 true (others: near synonym is the clause, term
    is a correct NP); plural-POS 20 -> 0 true; example
    pronoun-subject 28 -> 13 antecedent-absent hand fixes
    (dummy-it / it-is-argued / This-is-mainly left);
    modal dropped in example_vi 12 -> 10 extra hand fixes
    (2 already in the 94); near-synonym clause under the
    "Gan nghia" head 9 -> 6 extra contrast-head conditions
    (3 in the 94); learner-meta condition 14 -> 5 extra
    rewrites; condition-vs-gloss 12 -> 1 true (de141 gloss
    over-specific).  False positives left untouched.
(3) Assembly chunk candidates from reader D (.r27d): only
    records fixable in overlay data are hand-rechunked --
    2026 de99 intro1 (as-evidence complement split so the
    as-clause derivation cannot front it), 2025 de23 b2s4 and
    2026 de119 b2s1 (however fixed initial: final/medial
    however changes scope / doubles even so).  Rejected
    natural medial overall/however/on-balance, slot chips
    and render punctuation are JS/checker logic, not data.
(4) Docs: FIX_REPORT "No push" contradicted the pushed
    cffbdca (rounds 7-32, PR #1 branch); historical sections
    labelled then-current / at-that-round instead of
    "current"; counts stay labelled round-32 until the
    integrator refreshes them after sync + check.

Idempotent set-to-value / exact-string replacements.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------- Tab2
# (year, id, old_term, {field: value}); matched by old or new term.
TAB2_EDITS = [
 # --- blocking (2)
 (2025,'de1','embed within existing subjects',{
  'term':'embed major international events within existing subjects',
  'ipa_br':'/ɪmˈbed ˈmeɪdʒə ˌɪntəˈnæʃənəl ɪˈvents wɪˈðɪn ɪɡˈzɪstɪŋ ˈsʌbdʒɪkts/',
  'vi':'lồng ghép các sự kiện quốc tế quan trọng vào các môn hiện có',
  'near_synonym_conditions':'Integrate into lessons là đưa vào bài học cụ thể; embed … within subjects là cài nội dung vào cấu trúc môn học, chủ ngữ là trường/giáo viên, tân ngữ là nội dung được lồng ghép.',
  'example_en':'Schools can embed major international events within existing subjects, rather than teaching them as a separate subject.',
  'example_vi':'Nhà trường có thể lồng ghép các sự kiện quốc tế quan trọng vào các môn hiện có thay vì dạy chúng thành một môn riêng.'}),
 (2026,'de40','populations age',{
  'pos':'clause',
  'near_synonym_conditions':'Tương phản — không thay thế: ageing populations là cụm danh từ (dân số đang già đi); populations age là mệnh đề (chủ ngữ + động từ), dùng sau as/when.'}),
 # --- 2025 minors (34)
 (2025,'de7','life expectancy',{
  'near_synonym_conditions':'Lifespan là độ dài đời sống (có thể là tối đa, thực tế hoặc trung bình tùy ngữ cảnh); life expectancy là chỉ số thống kê về số năm sống kỳ vọng trung bình.'}),
 (2025,'de24','largely negative trend',{
  'example_en':'The growth of cosmetic surgery can be a largely negative trend when it normalises repeated operations.',
  'example_vi':'Sự gia tăng phẫu thuật thẩm mỹ có thể là xu hướng phần lớn tiêu cực khi nó bình thường hóa việc mổ lặp lại.'}),
 (2025,'de38','minimum driving age',{
  'near_synonym_conditions':'Lowest legal age for driving nói rõ đây là tuổi hợp pháp thấp nhất được phép lái xe; minimum driving age là cụm chuẩn, gọn hơn.'}),
 (2025,'de38','graduated licensing',{
  'example_en':'Graduated licensing limits how much unsupervised driving novices may do at first.',
  'example_vi':'Cấp bằng lái theo giai đoạn giới hạn mức lái xe không có người giám sát mà người mới được phép thực hiện lúc đầu.'}),
 (2025,'de38','traffic exposure',{
  'vi':'mức độ tham gia giao thông và đối mặt rủi ro trên đường',
  'example_vi':'Trì hoãn việc lái xe làm giảm mức độ tham gia giao thông và đối mặt rủi ro trên đường.'}),
 (2025,'de39','cycling proficiency',{
  'example_vi':'Kỹ năng đi xe đạp gồm ra hiệu và chọn vị trí đúng trên đường.'}),
 (2025,'de39','right of way',{
  'example_vi':'Bài kiểm tra có thể gồm quy tắc quyền ưu tiên đi trước tại các nút giao.'}),
 (2025,'de49','mutual respect',{
  'example_en':'Pupils with different strengths can learn mutual respect.',
  'example_vi':'Học sinh có thế mạnh khác nhau có thể học cách tôn trọng lẫn nhau.'}),
 (2025,'de49','demanding',{
  'example_en':'A mixed-ability class can be demanding for teachers.',
  'example_vi':'Lớp học gồm học sinh có năng lực khác nhau có thể đòi hỏi cao đối với giáo viên.'}),
 (2025,'de49','peer',{
  'vi':'bạn cùng trang lứa/vị thế',
  'example_vi':'Một học sinh có thể học từ bạn cùng trang lứa có thế mạnh khác với mình.'}),
 (2025,'de50','electronic storage',{
  'near_synonym_conditions':'Không thay trực tiếp khi cần nhấn thiết bị lưu trữ: digital storage nhấn dữ liệu ở dạng số; electronic storage nhấn việc lưu trữ bằng thiết bị điện tử và khớp cách nói stored electronically.'}),
 (2025,'de50','distraction',{
  'example_en':'A printed page removes the digital distraction of notifications.',
  'example_vi':'Trang sách in loại bỏ sự xao nhãng số do các thông báo gây ra.'}),
 (2025,'de52','disadvantage',{
  'example_en':'One disadvantage of communication technology may outweigh its advantages for some users.',
  'example_vi':'Một bất lợi của công nghệ truyền thông có thể vượt những lợi ích của nó đối với một số người dùng.'}),
 (2025,'de52','notification',{
  'example_en':'A notification every few minutes undermines sustained concentration.',
  'example_vi':'Thông báo vài phút một lần làm suy yếu sự tập trung bền bỉ.'}),
 (2025,'de53','public revenue',{
  'vi':'nguồn thu công (thuế, phí nhà nước thu)',
  'example_vi':'Nguồn thu công tài trợ trường học, bệnh viện và đường sá.'}),
 (2025,'de58','hold accountable',{
  'term':'hold officials accountable',
  'ipa_br':'/həʊld əˈfɪʃəlz əˈkaʊntəbəl/',
  'vi':'buộc quan chức chịu trách nhiệm giải trình',
  'example_en':'Reporting can hold officials accountable when they mislead the public.',
  'example_vi':'Đưa tin có thể buộc các quan chức phải chịu trách nhiệm giải trình khi họ gây hiểu lầm cho công chúng.'}),
 (2025,'de61','unemployment',{
  'near_synonym_conditions':'Joblessness chỉ trạng thái không có việc làm; unemployment là thuật ngữ chuẩn cho tình trạng/tỷ lệ thất nghiệp, và cũng dùng được trong a period of unemployment.'}),
 (2025,'de61','sustainable hours',{
  'vi':'giờ làm duy trì được lâu dài mà không quá tải',
  'near_synonym_conditions':'Manageable working hours nói rõ giờ làm vừa sức; sustainable ở đây là duy trì được lâu dài, không phải bền vững môi trường.',
  'example_vi':'Cô ấy tìm một công việc có giờ làm duy trì được lâu dài mà không quá tải.'}),
 (2025,'de71','non-essential flights',{
  'example_vi':'Các chuyến bay không thiết yếu nên bị hạn chế bằng chính sách và giá vé.'}),
 (2025,'de71','air travel',{
  'example_vi':'Việc đi lại bằng đường hàng không không thiết yếu nên bị hạn chế.'}),
 (2025,'de71','rail substitute',{
  'example_en':'For long-distance routes, a rail substitute for flying may not exist.',
  'example_vi':'Với các tuyến đường dài, lựa chọn thay thế chuyến bay bằng đường sắt có thể không tồn tại.'}),
 (2025,'de80','voluntary conservation',{
  'vi':'bảo tồn và tiết kiệm nước tự nguyện',
  'example_vi':'Bảo tồn và tiết kiệm nước tự nguyện hiệu quả nhất khi thông tin rõ ràng.'}),
 (2025,'de80','household allowance',{
  'example_en':'A household allowance of low-priced basic water keeps drinking water affordable.',
  'example_vi':'Định mức nước cơ bản giá thấp cho hộ gia đình giữ nước uống ở giá phải chăng.'}),
 (2025,'de85','read or write',{
  'example_en':'Some adults cannot read or write with confidence.',
  'example_vi':'Một số người lớn chưa đọc và viết được một cách tự tin.'}),
 (2025,'de85','self-esteem',{
  'vi':'lòng tự trọng',
  'near_synonym_conditions':'Self-confidence là tự tin vào khả năng của mình; self-esteem là lòng tự trọng, cảm nhận về giá trị bản thân.',
  'example_vi':'Thất bại lặp lại có thể làm tổn thương lòng tự trọng.'}),
 (2025,'de94','elite sport',{
  'near_synonym_conditions':'Top-level competitive sport nhấn thi đấu ở cấp cao nhất; elite sport gồm cả quá trình tập luyện và chuẩn bị của vận động viên đỉnh cao.'}),
 (2025,'de94','funding priority',{
  'example_en':"Children's sport should be a funding priority.",
  'example_vi':'Thể thao trẻ em nên là ưu tiên tài trợ.'}),
 (2025,'de94','barriers to participation',{
  'pos':'noun phrase [pl.]'}),
 (2025,'de96','routine tasks',{
  'vi':'công việc lặp lại theo quy trình quen thuộc',
  'example_vi':'AI thực hiện các công việc lặp lại theo quy trình quen thuộc một cách hiệu quả.'}),
 (2025,'de98','artistic expression',{
  'near_synonym_conditions':'Creative expression rộng hơn, gồm mọi hình thức sáng tạo; artistic expression gắn riêng với nghệ thuật.'}),
 (2025,'de98','symphonies',{
  'example_vi':'Các bản giao hưởng của Beethoven vẫn lay động người nghe.'}),
 (2025,'de98','ethical dilemmas',{
  'example_vi':'Văn học hư cấu khám phá các tình thế đạo đức khó xử.'}),
 (2025,'de112','humanities',{
  'example_vi':'Khoa học nhân văn dạy tư duy phản biện về xã hội.'}),
 # sibling gloss aligned with de112#8 (same minor)
 (2025,'de112','critical thinking',{
  'vi':'tư duy phản biện',
  'example_vi':'Tư duy phản biện cần trong mọi nghề.'}),
 (2025,'de112','comprehensive education system',{
  'near_synonym_conditions':'Tương phản — không thay thế trực tiếp: broad education system nhấn phạm vi rộng; comprehensive education system nhấn hệ thống đầy đủ, bao quát mọi mặt.'}),
]

TAB2_EDITS += [
 # --- 2026 minors (60)
 (2026,'de1','routine paperwork',{
  'example_vi':'Viết tay suy giảm chủ yếu vì thiết bị số nhanh hơn cho giao tiếp, học tập và thủ tục giấy tờ thường ngày.'}),
 (2026,'de7','purchasing power',{
  'example_en':'Age group helps explain what people look for and where they start shopping, while household obligations and purchasing power often determine what they buy and how they buy it.',
  'example_vi':'Nhóm tuổi giúp giải thích mọi người tìm gì và bắt đầu mua sắm ở đâu, trong khi nghĩa vụ hộ gia đình và sức mua thường quyết định họ mua gì và mua như thế nào.'}),
 (2026,'de7','preferred shopping channels',{
  'example_en':'Preferred shopping channels differ between teenagers, who often buy online, and older shoppers, who more often buy in physical shops.',
  'example_vi':'Kênh mua sắm ưa thích khác nhau giữa thiếu niên, những người thường mua trực tuyến, và người mua lớn tuổi, những người thường mua tại cửa hàng trực tiếp hơn.'}),
 (2026,'de11','conventional attendance',{
  'vi':'việc đến trường trực tiếp theo hình thức truyền thống',
  'near_synonym_conditions':'School attendance là cụm thông thường cho việc đi học; conventional attendance nhấn hình thức đến trường trực tiếp truyền thống, khác học trực tuyến tại nhà.',
  'example_en':'Conventional attendance at a physical school gives children daily contact with teachers and friends.',
  'example_vi':'Việc đến trường trực tiếp theo hình thức truyền thống cho trẻ tiếp xúc hằng ngày với giáo viên và bạn bè.'}),
 (2026,'de19','sharing cultural traditions',{
  'near_synonym_conditions':'Cultural exchange là danh từ chỉ sự trao đổi văn hóa hai chiều; sharing cultural traditions là cụm danh động từ, làm chủ ngữ được và nhấn việc chia sẻ truyền thống.'}),
 (2026,'de19','business contact',{
  'example_en':'Business contact can open export markets and create jobs, but it may also standardise local shops.',
  'example_vi':'Tiếp xúc thương mại có thể mở thị trường xuất khẩu và tạo việc làm, nhưng cũng có thể chuẩn hóa các cửa hàng địa phương.'}),
 (2026,'de19','sustainable demand',{
  'vi':'nhu cầu duy trì được lâu dài',
  'near_synonym_conditions':'Lasting demand nhấn nhu cầu kéo dài theo thời gian; sustainable demand nhấn nhu cầu duy trì được lâu dài, không phải nhu cầu thân thiện với môi trường.',
  'example_vi':'Nhà sản xuất nhỏ có thể dùng hội chợ thương mại quốc tế để tìm nhu cầu duy trì được lâu dài cho sản phẩm địa phương đặc trưng.'}),
 (2026,'de20','locally produced food',{
  'near_synonym_conditions':'Domestic food là thực phẩm trong nước nói chung; locally produced food là thực phẩm sản xuất tại địa phương gần nơi tiêu thụ.'}),
 (2026,'de20','cost disadvantage',{
  'example_vi':'Thực phẩm địa phương trở nên hấp dẫn hơn khi chính sách thu hẹp bất lợi về chi phí và làm nguồn gốc sản phẩm rõ ràng hơn với người mua.'}),
 (2026,'de26','well-being',{
  'vi':'trạng thái khỏe mạnh và hạnh phúc',
  'example_vi':'Trạng thái khỏe mạnh và hạnh phúc phụ thuộc vào sức khỏe và các mối quan hệ.'}),
 (2026,'de26','low-income households',{
  'example_en':'A higher minimum wage helps low-income households meet basic costs.',
  'example_vi':'Mức lương tối thiểu cao hơn giúp các hộ thu nhập thấp trang trải chi phí cơ bản.'}),
 (2026,'de26','ordinary wages',{
  'vi':'mức lương thông thường',
  'example_vi':'Mức lương thông thường có thể đủ trả tiền thuê nhà.'}),
 (2026,'de30','outside influences',{
  'vi':'ảnh hưởng từ bên ngoài gia đình',
  'example_en':'Outside influences, such as peers and teachers, become more important as children grow older.',
  'example_vi':'Ảnh hưởng từ bên ngoài gia đình, như bạn cùng trang lứa và giáo viên, trở nên quan trọng hơn khi trẻ lớn lên.'}),
 (2026,'de30','cumulative effect',{
  'example_vi':'Bạn cùng trang lứa tạo ra tác động tích lũy theo thời gian.'}),
 (2026,'de31','physical demands',{
  'example_vi':'Một số vai trò đặt ra yêu cầu thể chất cực kỳ cao.'}),
 (2026,'de31','sustained performance',{
  'example_en':'Short fitness tests measure sustained performance poorly because they cannot show who keeps working effectively over a long shift.',
  'example_vi':'Các bài kiểm tra thể lực ngắn đo khả năng duy trì hiệu quả kém, vì chúng không cho thấy ai vẫn làm việc hiệu quả trong ca dài.'}),
 (2026,'de37','accessible',{
  'example_en':'Healthy food should be accessible to low-income families.',
  'example_vi':'Thực phẩm lành mạnh nên dễ tiếp cận đối với các gia đình thu nhập thấp.'}),
 (2026,'de40','occupational savings',{
  'example_en':'Workers can supplement state support through occupational savings.',
  'example_vi':'Người lao động có thể bổ sung hỗ trợ của nhà nước bằng tiết kiệm hưu trí qua nghề nghiệp.'}),
 (2026,'de40','public floor',{
  'vi':'mức thu nhập tối thiểu do nhà nước bảo đảm',
  'near_synonym_conditions':'Minimum public income nói rõ mức thu nhập tối thiểu; public floor là cách nói ẩn dụ trong chính sách cho mức sàn đó.',
  'example_en':'A public floor, a state-guaranteed minimum income, protects access to essentials in retirement.',
  'example_vi':'Mức thu nhập tối thiểu do nhà nước bảo đảm bảo vệ khả năng tiếp cận nhu yếu phẩm khi nghỉ hưu.'}),
 (2026,'de41','in season',{
  'near_synonym':'grown in season locally',
  'near_synonym_conditions':'In season là đang vào mùa; thêm locally mới rõ là vào mùa tại địa phương, không phải mùa ở nơi nhập khẩu.'}),
 (2026,'de70','business capacity',{
  'vi':'năng lực vận hành của doanh nghiệp (nhân sự, ngân sách, tổ chức)',
  'example_vi':'Thiết kế chế độ nghỉ phép phải tính đến năng lực vận hành của doanh nghiệp.'}),
 (2026,'de70','very small employers',{
  'vi':'người sử dụng lao động quy mô rất nhỏ',
  'example_vi':'Việc nhân viên vắng mặt có thể khó để người sử dụng lao động quy mô rất nhỏ xoay xở.'}),
 (2026,'de77','affordable alternatives',{
  'example_en':'Higher fuel prices work only if affordable alternatives, such as reliable buses, are available.',
  'example_vi':'Giá nhiên liệu cao hơn chỉ hiệu quả nếu có lựa chọn thay thế giá phải chăng, như xe buýt đáng tin cậy.'}),
 (2026,'de77','recurring consumption',{
  'example_en':'Fuel prices affect recurring consumption, such as daily commuting.',
  'example_vi':'Giá nhiên liệu ảnh hưởng đến tiêu dùng lặp lại, như việc đi làm hằng ngày.'}),
 (2026,'de79','temporary peaks',{
  'example_vi':'Tính linh hoạt có thể đáp ứng những cao điểm nhu cầu tạm thời có thật.'}),
 (2026,'de80','essential expenses',{
  'example_en':'People must cover essential expenses before they can save.',
  'example_vi':'Mọi người phải trang trải chi phí thiết yếu trước khi có thể tiết kiệm.'}),
 (2026,'de80','working conditions',{
  'example_vi':'Điều kiện làm việc ảnh hưởng đến việc người lao động có thể gắn bó lâu dài với công việc nào.'}),
 (2026,'de80','reliable income',{
  'example_en':'Financial security depends on a reliable income.',
  'example_vi':'An ninh tài chính phụ thuộc vào thu nhập ổn định.'}),
 (2026,'de82','public transport',{
  'near_synonym_conditions':'Public transit là cách nói phổ biến ở Mỹ; public transport là cụm chuẩn trong tiếng Anh Anh.'}),
 (2026,'de86','premises',{
  'example_en':'The firm had to repair and clean its premises after the flood.',
  'example_vi':'Công ty phải sửa chữa và dọn dẹp mặt bằng kinh doanh sau trận lũ.'}),
 (2026,'de86','owe wages',{
  'near_synonym_conditions':'Tương phản — không thay thế: owe wages là còn nợ lương chưa trả; pay wages là trả lương. Wages là lương theo giờ/tuần, salaries là lương tháng.'}),
 (2026,'de86','storage units',{
  'example_en':'Raised storage units keep goods above floor level during floods.',
  'example_vi':'Các khoang lưu trữ đặt trên cao giữ hàng hóa cao hơn mặt sàn khi có lũ.'}),
 (2026,'de86','recurring costs',{
  'example_en':'Lower recurring costs help a small firm survive periods of weak demand.',
  'example_vi':'Chi phí định kỳ thấp hơn giúp doanh nghiệp nhỏ trụ qua giai đoạn nhu cầu yếu.'}),
 (2026,'de95','all forms of advertising',{
  'near_synonym_conditions':'Advertising in every form nhấn không có ngoại lệ; all forms of advertising gọn hơn và hợp văn phong trang trọng.',
  'example_en':'A ban on all forms of advertising would also remove useful product information.',
  'example_vi':'Lệnh cấm mọi hình thức quảng cáo cũng sẽ loại bỏ thông tin sản phẩm hữu ích.'}),
 (2026,'de95','status-based appeals',{
  'vi':'thông điệp quảng cáo đánh vào mong muốn địa vị',
  'example_vi':'Thông điệp quảng cáo đánh vào mong muốn địa vị khai thác mong muốn hòa nhập của trẻ.'}),
 (2026,'de95','targeted restrictions',{
  'example_en':'Targeted restrictions can stop advertisers from obscuring total prices.',
  'example_vi':'Hạn chế có chọn lọc có thể ngăn nhà quảng cáo che giấu tổng giá.'}),
 (2026,'de99','waterproof jacket',{
  'example_vi':'Người đi làm mua cùng một áo khoác chống nước một cách độc lập với nhau.'}),
 (2026,'de99','social approval',{
  'example_en':'Social media posts can confer social approval on similar items.',
  'example_vi':'Bài đăng trên mạng xã hội có thể tạo sự công nhận của nhóm cho những món đồ tương tự.'}),
 (2026,'de100','free public transport',{
  'example_vi':'Giao thông công cộng miễn phí có thể giảm việc dùng ô tô.'}),
 (2026,'de104','physically active',{
  'vi':'có vận động thể chất, năng động về thể chất',
  'example_vi':'Nhiều công dân hơn có thể vận động thể chất thường xuyên.'}),
 (2026,'de104','public funds',{
  'example_en':'The larger share of public funds should go to facilities for ordinary people.',
  'example_vi':'Phần lớn hơn của ngân sách công nên dành cho cơ sở vật chất phục vụ người dân bình thường.'}),
 (2026,'de104','training centre',{
  'example_en':'A national training centre provides equipment for elite athletes.',
  'example_vi':'Trung tâm huấn luyện quốc gia cung cấp thiết bị cho vận động viên đỉnh cao.'}),
 (2026,'de107','community ties',{
  'example_en':'Living entirely online can weaken community ties.',
  'example_vi':'Sống hoàn toàn trực tuyến có thể làm suy yếu gắn kết cộng đồng.'}),
 (2026,'de107','rigid schedules',{
  'example_en':'People limited by rigid schedules benefit from being able to shop and work online.',
  'example_vi':'Người bị hạn chế bởi lịch trình cứng nhắc được lợi khi có thể mua sắm và làm việc trực tuyến.'}),
 (2026,'de107','long commute',{
  'example_en':'Workers avoid a long commute when they can work from home.',
  'example_vi':'Người lao động tránh quãng đi làm xa khi có thể làm việc tại nhà.'}),
 (2026,'de107','screen-based contact',{
  'near_synonym_conditions':'Digital communication rộng hơn, gồm tin nhắn văn bản và thư thoại; screen-based contact nhấn tiếp xúc trực tiếp qua màn hình.'}),
 (2026,'de114','accessible appeals',{
  'vi':'thủ tục kháng nghị dễ tiếp cận',
  'near_synonym_conditions':'Right to complain là quyền phàn nàn; accessible appeals là thủ tục yêu cầu xem xét lại quyết định mà người dân dễ tiếp cận được.',
  'example_en':'Accessible appeals support fairness by letting citizens challenge official decisions.',
  'example_vi':'Thủ tục kháng nghị dễ tiếp cận hỗ trợ công bằng bằng cách cho phép công dân yêu cầu xem xét lại quyết định của cơ quan nhà nước.'}),
 (2026,'de114','enforceable',{
  'example_en':'Lawmakers must make the principle of equal treatment enforceable.',
  'example_vi':'Nhà lập pháp phải làm cho nguyên tắc đối xử bình đẳng có thể thực thi được.'}),
 (2026,'de126','personal efforts',{
  'near_synonym_conditions':'Individual action là hành động cá nhân nói chung; personal efforts nhấn những nỗ lực cụ thể của từng người, thường ở dạng số nhiều.'}),
 (2026,'de126','lower-impact transport',{
  'example_vi':'Con người có thể giảm rác và năng lượng, chọn phương tiện ít tác động môi trường hơn, ủng hộ chính sách môi trường và ưu tiên doanh nghiệp có thực hành tốt hơn.'}),
 (2026,'de129','standardised urban development',{
  'example_vi':'Các địa điểm trở nên giống nhau hơn vì doanh nghiệp toàn cầu, truyền thông đại chúng và phát triển đô thị chuẩn hóa lan truyền cùng sản phẩm, kiến trúc và thói quen tiêu dùng.'}),
 (2026,'de129','chain outlets',{
  'example_vi':'Cửa hàng thuộc chuỗi có thể bán rẻ hơn khu chợ đặc trưng bằng cách bán hàng tương tự với giá thấp hơn.'}),
 (2026,'de133','locally produced films and programmes',{
  'vi':'phim và chương trình sản xuất trong nước',
  'near_synonym_conditions':'Domestic films and TV programmes nhấn thị trường/quốc gia sản xuất; locally produced films and programmes nhấn nơi sản xuất là trong nước, không phải nhập khẩu.'}),
 (2026,'de134','the impact of advertising',{
  'near_synonym_conditions':'Advertising influence nhấn ảnh hưởng lên lựa chọn của người mua; the impact of advertising là tác động nói chung của quảng cáo. Cả hai đều dùng được khi nói ảnh hưởng/tác động suy giảm.'}),
 (2026,'de138','secondary-school students',{
  'near_synonym_conditions':'Tương phản — không thay thế: secondary education là bậc học trung học, không phải học sinh; secondary-school students là học sinh trung học.'}),
 (2026,'de138','source-checking',{
  'pos':'noun [U]'}),
 (2026,'de139','selective schools',{
  'example_vi':'Chi phí học tập cao, trường tuyển chọn và sự so sánh rõ rệt trên mạng xã hội có thể khiến thành tích có vẻ là con đường chính tới sự ổn định và địa vị.'}),
 (2026,'de139','published score',{
  'vi':'mức điểm được công bố',
  'near_synonym_conditions':'Entry requirement gồm mọi điều kiện đầu vào; published score chỉ là mức điểm được công bố, chưa chắc là điểm chuẩn cắt.'}),
 (2026,'de146','searching for life on other planets',{
  'example_vi':'Chính phủ nên chi tiền tìm kiếm sự sống trên các hành tinh khác.'}),
 (2026,'de146','underfunded',{
  'example_en':'Services meeting basic needs remain underfunded.',
  'example_vi':'Các dịch vụ đáp ứng nhu cầu cơ bản vẫn thiếu kinh phí.'}),
]

TAB2_EDITS += [
 # --- scan extras: pronoun subject, antecedent absent (13)
 (2025,'de44','nothing more than',{
  'example_en':'For some people, sport is nothing more than a leisure activity.',
  'example_vi':'Đối với một số người, thể thao chỉ là một hoạt động giải trí.'}),
 (2025,'de62','communication barriers',{
  'example_en':'A shared auxiliary language could reduce some communication barriers.',
  'example_vi':'Một ngôn ngữ phụ trợ dùng chung có thể giảm một số rào cản giao tiếp.'}),
 (2025,'de96','lower-paid work',{
  'example_en':'Displaced workers may accept lower-paid work.',
  'example_vi':'Người lao động bị thay thế có thể chấp nhận công việc lương thấp hơn.'}),
 (2026,'de29','security risk',{
  'example_en':'Sending messages to intelligent life may create an unknown security risk.',
  'example_vi':'Gửi thông điệp tới sự sống thông minh có thể tạo ra rủi ro an ninh chưa biết.'}),
 (2026,'de32','diagnose faults',{
  'example_en':'Engineers diagnose faults before production begins.',
  'example_vi':'Kỹ sư chẩn đoán lỗi trước khi sản xuất bắt đầu.'}),
 (2026,'de62','better-qualified workforce',{
  'example_en':'Free education can produce a better-qualified workforce for society.',
  'example_vi':'Giáo dục miễn phí có thể tạo ra lực lượng lao động có trình độ cao hơn cho xã hội.'}),
 (2026,'de83','surviving example',{
  'example_en':'The tapestry is the only surviving example of the craft.',
  'example_vi':'Tấm thảm thêu là mẫu còn tồn tại duy nhất của nghề thủ công đó.'}),
 (2026,'de105','look younger',{
  'example_en':'Many people spend heavily on their complexion because they want to look younger.',
  'example_vi':'Nhiều người chi mạnh cho làn da vì họ muốn trông trẻ hơn.'}),
 (2026,'de110','trust in journalism',{
  'example_en':'Unverified online news has reduced trust in journalism.',
  'example_vi':'Tin tức trực tuyến chưa được kiểm chứng đã làm giảm niềm tin vào báo chí.'}),
 (2026,'de112','household spending',{
  'example_en':'Throwing away repairable items can increase household spending.',
  'example_vi':'Vứt bỏ đồ còn sửa được có thể làm tăng chi tiêu hộ gia đình.'}),
 (2026,'de112','single new part',{
  'example_en':'The washing machine would work again with a single new part.',
  'example_vi':'Máy giặt sẽ chạy lại được chỉ với một linh kiện mới duy nhất.'}),
 (2026,'de146','fundamental scientific questions',{
  'example_en':'The search for life on other planets addresses fundamental scientific questions.',
  'example_vi':'Việc tìm kiếm sự sống trên các hành tinh khác giải quyết những câu hỏi khoa học nền tảng.'}),
 (2026,'de148','non-essential purchases',{
  'example_en':'Advertising stimulates demand for non-essential purchases.',
  'example_vi':'Quảng cáo kích thích nhu cầu mua sắm không thiết yếu.'}),
 # --- scan extras: modal dropped in example_vi (10)
 (2025,'de67','food chain',{
  'example_vi':'Một loài tưởng như không quan trọng có thể góp phần vào chuỗi thức ăn.'}),
 (2026,'de11','peer activities',{
  'example_vi':'Hoạt động cùng bạn đồng trang lứa dạy trẻ những quy tắc mà không sách giáo khoa nào có thể giải thích trọn vẹn.'}),
 (2026,'de71','high interest charges',{
  'example_vi':'Nợ dai dẳng có thể mang theo phí lãi cao.'}),
 (2026,'de74','targeted checks',{
  'example_vi':'Kiểm tra có mục tiêu xử lý những rủi ro mà bài kiểm tra theo lịch có thể bỏ sót.'}),
 (2026,'de87','accountability',{
  'example_vi':'Trách nhiệm giải trình đòi hỏi hồ sơ mà nhà báo có thể kiểm tra.'}),
 (2026,'de96','particular species',{
  'example_vi':'Việc mất một số loài nhất định có thể ảnh hưởng đến hệ sinh thái.'}),
 (2026,'de96','keystone species',{
  'example_vi':'Việc loại bỏ loài then chốt có thể làm thay đổi lưới thức ăn.'}),
 (2026,'de98','habitual substitution',{
  'example_vi':'Việc thay thế thành thói quen có thể làm mai một nếp sinh hoạt chung của gia đình.'}),
 (2026,'de100','car dependence',{
  'example_vi':'Dịch vụ miễn phí có thể giảm sự phụ thuộc vào ô tô.'}),
 (2026,'de110','timely updates',{
  'example_vi':'Mọi người có thể nhận cập nhật kịp thời.'}),
 # --- scan extras: near clause under "Gan nghia" head (6)
 (2026,'de84','programme content',{
  'near_synonym_conditions':'Tương phản — không thay thế: what children watch là mệnh đề mô tả nội dung trẻ xem; programme content là cụm danh từ trang trọng cho nội dung chương trình.'}),
 (2026,'de84','viewing duration',{
  'near_synonym_conditions':'Tương phản — không thay thế: how long children watch là mệnh đề; viewing duration là cụm danh từ chỉ thời lượng xem, làm chủ ngữ so sánh được.'}),
 (2026,'de145','quality of life',{
  'near_synonym_conditions':'Tương phản — không thay thế: how well people live là mệnh đề, không đứng ở vị trí danh từ; quality of life là cụm danh từ (maintain quality of life).'}),
 (2026,'de145','service frequency',{
  'near_synonym_conditions':'Tương phản — không thay thế: how often services run là mệnh đề giải thích; service frequency là cụm danh từ dùng trong quy hoạch giao thông.'}),
 (2026,'de146','opportunity cost',{
  'near_synonym_conditions':'Tương phản — không thay thế: what must be given up là mệnh đề giải thích dễ hiểu; opportunity cost là thuật ngữ kinh tế cho lựa chọn bị bỏ qua.'}),
 (2026,'de154','universal ownership',{
  'near_synonym_conditions':'Tương phản — không thay thế: everyone owning là mệnh đề rút gọn; universal ownership là cụm danh từ chỉ sở hữu phổ quát ở quy mô toàn xã hội.'}),
 # --- scan extras: learner-meta condition (5)
 (2025,'de71','long-distance flights',{
  'near_synonym_conditions':'Long-haul flights là thuật ngữ hàng không cho chuyến bay chặng dài; long-distance flights nói rõ khoảng cách, trung tính hơn.'}),
 (2025,'de109','elderly people',{
  'near_synonym_conditions':'Older people trung tính và lịch sự hơn; elderly people có thể gợi sự yếu đuối, nên dùng thận trọng.'}),
 (2026,'de3','health problems',{
  'near_synonym_conditions':'Health issues nhẹ và mơ hồ hơn; health problems nói thẳng vấn đề sức khỏe, serious health problems là vấn đề nghiêm trọng.'}),
 (2026,'de65','international community',{
  'near_synonym_conditions':'World community cũng chỉ cộng đồng các quốc gia trên thế giới; international community là cụm chuẩn, trang trọng hơn trong văn chính sách.'}),
 (2026,'de141','public transport',{
  'near_synonym_conditions':'Public transit là cách nói phổ biến ở Mỹ; public transport là cụm chuẩn trong tiếng Anh Anh.'}),
 # --- scan extra: condition-vs-gloss, gloss over-specific (1)
 (2026,'de141','vehicle-free days',{
  'vi':'ngày không xe cá nhân: cấm phương tiện cá nhân vào trung tâm',
  'example_vi':'Một số thành phố nay tổ chức ngày không phương tiện cá nhân, vào ngày đó xe cá nhân bị cấm vào trung tâm thành phố.'}),
]


# ------------------------------------------------------ Assembly
# Exact records only (reader D candidates fixable in data).
# (year, id, stance, slot, assembly) -- hand-written chunks.
ASSEMBLY_EDITS = [
 # D#45: as-evidence is a complement of "is presented", not a
 # frontable as-clause.  Split verb+complement head from the
 # that-clause so no as-chunk exists for derivation to front.
 (2026,'de99','completely_agree','intro1',{
  'chunks':[
   {'id':'c1','role':'subject_np',
    'text':'The popularity of fashion and consumer goods'},
   {'id':'c2','role':'verb_phrase',
    'text':'is presented as evidence'},
   {'id':'c3','role':'that_clause',
    'text':'that human beings tend to copy one another.'}],
  'precedence':[['c1','c2'],['c2','c3']],
  'movable':[],'equivalent':[]}),
 # D#49: however final would sit before "even so" (double
 # contrast, wrong scope).  However fixed initial here.
 (2025,'de23','default','b2s4',{
  'chunks':[
   {'id':'c1','role':'linker','text':'However,'},
   {'id':'c2','role':'subject_np',
    'text':'fertility and some pregnancy risks'},
   {'id':'c3','role':'complement','text':'change with age,'},
   {'id':'c4','role':'main_clause',
    'text':'so postponement can reduce the time available to '
           'have the desired number of children;'},
   {'id':'c5','role':'main_clause',
    'text':'even so, for couples who do not delay too long, '
           'the stability gained can outweigh this drawback.'}],
  'precedence':[['c1','c2'],['c2','c3'],['c3','c4'],['c4','c5']],
  'movable':[],'equivalent':[]}),
 # D#53: however movable landed inside the than-clause
 # ("faster than authorities, however, can expand them").
 # Rechunk the than-clause whole; however fixed initial.
 (2026,'de119','negative','b2s1',{
  'chunks':[
   {'id':'c1','role':'linker','text':'However,'},
   {'id':'c2','role':'subject_np','text':'growth at this scale'},
   {'id':'c3','role':'verb_phrase',
    'text':'often overwhelms housing, transport and '
           'environmental systems'},
   {'id':'c4','role':'complement',
    'text':'faster than authorities can expand them.'}],
  'precedence':[['c1','c2'],['c2','c3'],['c3','c4']],
  'movable':[],'equivalent':[]}),
]

# ---------------------------------------------------------- Docs
# Exact string replacements; historical labels, push truth.
DOC_EDITS = {
 'FIX_REPORT.md': [
  ("No push, no deploy, no merge to main.",
   "Rounds 7–32 were pushed to the PR #1 branch as `cffbdca`; "
   "no merge to main, no deploy. Round-33 hand-overlay edits "
   "(`fix/round33_handoverlay.py`, tab2 + docs) are working-tree "
   "changes until the integrator commits/pushes them and "
   "refreshes the counts below."),
  ("## Current status (round-32 counts, refresh, 2026-12-21)",
   "## Status at round 32 (counts refresh, 2026-12-21)"),
  ("- Sections below are the chronological record; where an older section gives then-current counts, the current status above supersedes it.",
   "- Round 33 (hand overlay, tab2 + docs): round-27 C tab2 "
   "sample 2 blocking + 94 minors hand-fixed, plus hand-reviewed "
   "scan extras (pronoun-subject, modal-in-VI, near-clause head, "
   "meta condition) and 3 exact assembly rechunks from reader D; "
   "no attestation change; term changes only 2025 de1 gaining its "
   "object and de58 hold officials accountable. Counts in this section are the round-32 counts; the "
   "integrator refreshes them after sync + `node check.js`.\n"
   "- Sections below are the chronological record; where an older "
   "section gives then-current counts, the round-32 status above "
   "supersedes it."),
  ("| Records total (current, check.js classifier) | 16,276 |",
   "| Records total (merge-time, check.js classifier; round-32: 16,286) | 16,276 |"),
  ("(current: 289/339, branches 1,440/1,380)",
   "(after the missing-stance round: 289/339, branches 1,440/1,380)"),
  ("- UI QA at 390/1440 px was re-run 2026-12-21 on the current\n  data/code",
   "- UI QA at 390/1440 px was re-run 2026-12-21 on the round-32\n  data/code"),
  ("- Nothing was pushed, merged or deployed. Merge/deploy needs separate\n  Owner approval.",
   "- The branch was pushed as `cffbdca` (rounds 7–32, PR #1); "
   "nothing was merged or deployed. Merge/deploy needs separate\n"
   "  Owner approval."),
  ("current split is 1,618 / 0",
   "split after the completion round is 1,618 / 0"),
  ("Nothing pushed/deployed/merged.",
   "Nothing was pushed at that stage (the branch was later "
   "pushed as `cffbdca`); nothing merged/deployed."),
  ("below closed the rest — current 1,618 / 0).",
   "below closed the rest — 1,618 / 0 after that round)."),
  ("were added later — current output in Current status):",
   "were added later — round-32 output in the status section above):"),
  ("Resolution now **1,618 Fixed / 0 Pending / 0 Rejected**.",
   "Resolution after that round: **1,618 Fixed / 0 Pending / 0 Rejected**."),
  ("that round: cloze 5,272, assembly movable 3,523; current counts in\n  Current status above)",
   "that round: cloze 5,272, assembly movable 3,523; round-32 counts in\n  the status section above)"),
  ("Movable overlay records 2,552 at that round (current movable\n  sentence parts 2,547, alternative orders 2,545).",
   "Movable overlay records 2,552 at that round (a later count in "
   "that sequence: movable\n  sentence parts 2,547, alternative "
   "orders 2,545; round-32: movable 3,202, alternative orders 3,137)."),
  ("semantic sample remains the release gate. Nothing pushed/merged/\ndeployed.",
   "semantic sample remains the release gate. Nothing was pushed "
   "at that stage (later pushed as `cffbdca`); nothing merged/deployed."),
  ("JS-derived guards all 0 (output in Current status).",
   "JS-derived guards all 0 (round-32 output in the status section above)."),
  ("independent semantic sample. Nothing pushed/merged/deployed.",
   "independent semantic sample. Nothing was pushed at that stage "
   "(later pushed as `cffbdca`); nothing merged/deployed."),
 ],
 'remaining-issues.md': [
  ("renderer converts them into overlay records. Current `node check.js`\ncounts over 8,294 overlay records:",
   "renderer converts them into overlay records. Round-32 `node check.js`\ncounts over 8,294 overlay records (integrator refreshes after round 33):"),
  ("- UI QA at 390/1440 px was re-run 2026-12-21 on the current data/code",
   "- UI QA at 390/1440 px was re-run 2026-12-21 on the round-32 data/code"),
 ],
 'integration-guide.md': [
  ("Branch `fix/language-lab-academic-v2`, base commit `db5ccee`.\nNothing here is deployed; publish/deploy needs separate Owner approval.",
   "Branch `fix/language-lab-academic-v2`, base commit `db5ccee`; "
   "rounds 7–32 pushed to the PR #1 branch as `cffbdca`.\n"
   "Nothing here is deployed; publish/deploy needs separate Owner approval."),
  ("Current counts (round 32, `node check.js` exit 0):",
   "Counts at round 32 (`node check.js` exit 0; integrator "
   "refreshes after round 33):"),
  ("## Re-running the merge / canonical pipeline (rounds 7–32)",
   "## Re-running the merge / canonical pipeline (rounds 7–33)"),
  ("then rounds 7–32 in numeric order",
   "then rounds 7–33 in numeric order"),
  ("`fix/round32_source2026.py`, `fix/round32_sync.py`, `fix/round32_overlay.py`), with `node check.js` exit 0 as the gate after each round.",
   "`fix/round32_source2026.py`, `fix/round32_sync.py`, "
   "`fix/round32_overlay.py`), then the round-33 hand overlay "
   "(`fix/round33_handoverlay.py`, hand-written exact replacements "
   "only: tab2 + docs + 3 exact assembly records), with "
   "`node check.js` exit 0 as the gate after each round."),
  ("# then rounds 7..32 in order, node check.js after each",
   "# then rounds 7..33 in order, node check.js after each"),
 ],
 'qa/README.md': [
  ("- Chạy lại 2026-12-21 trên dữ liệu/code hiện tại:",
   "- Chạy lại 2026-12-21 trên dữ liệu/code ở vòng 32:"),
 ],
}

# ---------------------------------------------------------- main
def exact_term_in(term, text):
    return re.search(
        r"(?<![A-Za-z’'])" + re.escape(term)
        + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) is not None

def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # Tab2 hand edits (exact records, set-to-value)
    changed = 0
    for year, pid, old_term, fields in TAB2_EDITS:
        new_term = fields.get('term', old_term)
        vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
              if v["term"] in (old_term, new_term)]
        assert len(vs) == 1, (year, pid, old_term, len(vs))
        for field, value in fields.items():
            if vs[0][field] != value:
                changed += 1
            vs[0][field] = value
    # 2 blocking + 94 minors + 1 sibling gloss + 35 scan extras
    assert len(TAB2_EDITS) == 132, len(TAB2_EDITS)
    report["tab2_edits"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = changed
    missing = [(p["year"], p["id"], v["term"])
               for p in d["prompts"]
               for v in p["tab2_vocabulary"]
               if not exact_term_in(v["term"], v["example_en"])]
    assert not missing, missing
    report["tab2_example_exact_term_missing"] = len(missing)
    att = Counter(v["usage_kind"] for p in d["prompts"]
                  for v in p["tab2_vocabulary"])
    report["tab2_attestation_after"] = dict(att)
    assert att == Counter({'in_sentence': 2568,
                           'expansion': 672}), att

    # Assembly exact rechunks
    for year, pid, stance, slot, assembly in ASSEMBLY_EDITS:
        recs = [t for t in prompts[(year, pid)]["stances"]
                [stance]["tab3_sentence_structure"]
                if t["slot"] == slot]
        assert len(recs) == 1, (year, pid, stance, slot)
        joined = " ".join(c["text"] for c in assembly["chunks"])
        assert joined == recs[0]["example_en"], (
            year, pid, slot, joined, recs[0]["example_en"])
        assert 3 <= len(assembly["chunks"]) <= 6
        recs[0]["assembly"] = assembly
    report["assembly_records_rechunked"] = len(ASSEMBLY_EDITS)

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")

    # Docs exact replacements (idempotent)
    docs = {}
    for name, reps in DOC_EDITS.items():
        p = ROOT / name
        t = p.read_text(encoding="utf-8")
        n = 0
        for old, new in reps:
            if old in t:
                n += t.count(old)
                t = t.replace(old, new)
            else:
                assert new in t, (name, old[:60])
        p.write_text(t, encoding="utf-8")
        docs[name] = n
    report["docs_replacements"] = docs
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
