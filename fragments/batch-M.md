# Language Lab fix — batch M: 2026 de81–de100

Branch: `fix/language-lab-academic-v2`. Chỉ tạo `fragments/batch-M.json`
và file này; không sửa file shared nào (`2025.json`, `2026.json`,
`handwriting.json`, `lab-topics.js`, `language-lab.js`, `index.html`
giữ nguyên), không merge/deploy.

Phạm vi: 20 đề 2026 de81–de100, 43 stance, mỗi stance đủ **primary route**
(intro1, intro2, body1, body2, conclusion — 13 slot/stance, tổng 559 slot)
theo đúng pilot schema (`pilot/pilot-data.json`): mỗi slot có
`en / vi / idea / words / title / structure`; `idea` là gist tiếng Việt
ngắn, khác `vi` (bản dịch); `words` gồm 2 cue nguyên văn trong `en`;
`structure` là khung câu riêng của slot. Alternative routes chưa sửa
trong batch này (findings thuộc alternative route — de82 b2 alternative,
de85/de88 câu thứ sáu, de89 handle customers — vẫn mở ở tầng route đó).
Không tự thêm/xóa stance ngoài dữ liệu gốc theo tiền lệ pilot de53:
de85, de88, de95 chỉ có `largely_disagree`, de89 chỉ có `default`
(mainly positive) — phía đối lập chưa có route, cần Owner quyết định
thêm stance hay ghi nhãn single-position trên UI; ghi rõ trong
`task_type` và `meta.note` thay vì tự thêm.

Mỗi đề có đủ 4 tab:

- **Tab 1 Diễn đạt lại**: 2 paraphrase/đề (40 paraphrase, EN/VI + ghi chú
  giữ phạm vi), phân tích yêu cầu đề, bẫy thường gặp.
- **Tab 2 Từ vựng**: 12 mục/đề (240 mục), IPA BrE, POS, nghĩa Việt,
  gần nghĩa + điều kiện thay thế, ví dụ song ngữ, phân biệt
  `in_sentence` (218 mục, cụm có nguyên văn trong câu mẫu của primary
  route) với `expansion` (22 mục), URL Cambridge cho từng mục.
- **Tab 3 Cấu trúc câu**: theo từng slot — chức năng (`function` = title)
  + công thức (`formula` = structure của slot đó).
- **Tab 4 Liên kết lập luận**: 5 chuỗi/stance — intro2→body1, chuỗi
  luận điểm→lý do→minh họa→cụ thể hóa→hệ quả của từng body,
  intro2→body2, và conclusion khép đúng mức lập trường.

## Điểm sửa đáng chú ý (theo findings audit de81–de100: 50 P1, 22 P2, không P0)

- **Mệnh đề mạnh được bảo vệ/bác bỏ đúng đề**: de82 largely_agree bảo vệ
  sống ở thành phố là `the best way` (điều kiện quy hoạch là giới hạn của
  largely, bỏ `best long-term starting point`); de83 largely_agree chứng
  minh priority bằng trách nhiệm gìn giữ + không gian/ngân sách hữu hạn,
  bỏ thu hẹp `publicly funded museums`; de100 largely_agree bảo vệ miễn
  vé khả dụng 24/7 toàn mạng, mức largely nằm ở tần suất đêm thấp hơn
  nơi nhu cầu ít, hết mâu thuẫn `essential overnight routes` với
  conclusion suốt ngày đêm; de95 intro1 khôi phục `Society would benefit`
  + hai lý do, bỏ mẫu whether-debate; de100 intro1 khôi phục mệnh đề
  `Governments should provide…`.
- **Stance phân biệt được**: de87 agree = giới hạn **pháp lý** có mục
  tiêu, disagree = không luật mới, dựa chuẩn biên tập + luật hiện hành
  (intro2, b1s1 nhượng bộ, b2s1, conclusion cùng phân biệt công cụ);
  de97 completely_agree bỏ `On balance` + nhượng bộ lợi ích ở
  conclusion, completely_disagree bỏ điều kiện `when used responsibly`
  — bốn mức largely/completely × agree/disagree khác nhau ở nhượng bộ;
  de90 largely_disagree nhượng bộ chỉ duy trì nếp lớp, dạy chuẩn mực là
  vai trò gia đình (hết mờ lập trường); de81 view_b_stronger body2 phán
  `often matter more` thay vì `also strongly shape`.
- **Discuss both views gọi tên view**: de96 `Supporters of the first/
  second view` theo đúng thứ tự đoạn từng stance, hết `this view` không
  tiền lệ; de94 sửa lỗi phạm trù `visits to museums should be engaging
  experiences` (bảo tàng là nơi, không phải trải nghiệm).
- **VI dịch lại khớp EN**: de84 toàn bộ slot lệch (intro2, conclusion,
  b1s1/b2s1, b1s2/b2s2 ở cả ba stance — bỏ cognitive/physical
  development, exercise, study thêm vào; khôi phục sleep/social
  practice, copying mechanism); de92 conclusion (`thúc đẩy`, sustained
  work = công việc bền bỉ); de94 b2s1 bỏ `Tuy nhiên` không có trong EN;
  de98 intro2/b2s1/conclusion (fast food không dịch thành thực phẩm chế
  biến kỹ, khôi phục nhu cầu cơ sở món địa phương); de100 b1s1/b1s2/b2s1
  (khôi phục tuyến đêm, chuyến trọn vẹn ca muộn); de87 graphic details
  dịch `chi tiết gây sốc hoặc chi tiết về cách thức thực hiện tội phạm`.
- **Paraphrase giữ phạm vi**: de84 `amount of time they spend watching
  television` thay `screen time they consume`, topic pair đổi thành
  television viewing time; de86 khôi phục mỏ neo so sánh `more
  opportunities than problems`; de89 intro1 `regarded as a positive
  quality` + hiện cả hai câu hỏi; de92 bỏ `It is often argued` +
  `damaged`, giữ `young people` (không đổi younger generation); de98
  `negative effect` là nhận định của đề, bỏ `is said to harm`; de99
  `presented as evidence`, bỏ `clearly`.
- **Chuỗi lập luận**: de91 b2s2 thay liệt kê lặp nguyên văn bằng câu lý
  do (dàn nhu cầu đồng thời giảm thiếu hụt, hai hướng bổ trợ nhau);
  de99 kết quả `same observation` thay `same recommendation` không tiền
  lệ; de93 `block the means of access` thay `close the route`.
- **Từ vựng/IPA**: topic pair cả 20 đề sửa IPA BrE theo findings
  (sustained effort /səˈsteɪnd ˈefət/, traffic congestion
  /ˈtræfɪk kənˈdʒestʃən/, national heritage /ˈnæʃnəl ˈherɪtɪdʒ/,
  climate adaptation /ˈklaɪmət ˌædæpˈteɪʃn/, business opportunities
  /ˈbɪznəs ˌɒpəˈtjuːnətiz/, classroom behaviour /ˈklɑːsruːm bɪˈheɪvjə/,
  urban overcrowding /ˈɜːbən ˌəʊvəˈkraʊdɪŋ/, museum exhibits
  /mjuˈziːəm ɪɡˈzɪbɪts/, an advertising ban /ən ˈædvətaɪzɪŋ bæn/,
  digital communication /ˈdɪdʒɪtəl kəˌmjuːnɪˈkeɪʃn/, traditional foods
  /trəˈdɪʃənl fuːdz/, free public transport /friː ˈpʌblɪk ˈtrænspɔːt/…),
  mỗi mục kèm điều kiện thay thế gần nghĩa (traffic jams ≠ congestion,
  cultural legacy hẹp hơn national heritage, commercial prospects ≠
  business opportunities, disappearance chỉ khi tuyệt chủng, cuisine ≠
  foods, private information hẹp hơn personal data, screen time rộng
  hơn television viewing time, public transit là cách nói Mỹ — dùng
  public transport/mass transit đã bỏ khỏi de82).

## Kiểm tra tự động trên batch-M.json

- 20 đề, 43 stance, 559 slot, 240 mục từ vựng (12/đề), 40 paraphrase
  (2/đề); mọi stance đủ 13 slot + 13 mục tab 3 + 5 chuỗi tab 4.
- Mọi slot đủ `en/vi/idea/words/title/structure`; `words` đúng 2 cue,
  xuất hiện nguyên văn (kể cả hoa/thường) trong `en`; `idea` ≠ `vi` ở
  mọi slot (360 gist/khung riêng cho 360 câu duy nhất, câu dùng chung
  giữa stance giữ cùng gist/khung).
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; mọi mục từ vựng có URL Cambridge;
  `in_sentence` đều có nguyên văn trong primary route của đề (0 cảnh
  báo biến thể hình thái); ví dụ song ngữ đều chứa term.
- Tự lấy mẫu ngữ nghĩa: đọc toàn bộ de87 largely_disagree, de97
  completely_agree/completely_disagree, de100 largely_agree và đầu đoạn
  mọi stance de84/de97/de99 — intro2, body, conclusion nhất quán mức
  lập trường, block dùng chung đổi phía đúng thứ tự. Chưa chạy
  `node check.js`/preview vì batch chưa ghi vào dữ liệu shared; kiểm tra
  UI thuộc bước áp dụng sau khi Owner duyệt format.
