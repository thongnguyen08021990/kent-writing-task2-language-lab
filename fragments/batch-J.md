# Language Lab fix — batch J: 2026 de21–de40

Branch: `fix/language-lab-academic-v2`. Chỉ tạo `fragments/batch-J.json`
và file này; không sửa file shared nào (`2025.json`, `2026.json`,
`handwriting.json`, `lab-topics.js`, `language-lab.js`, `index.html`
giữ nguyên), không merge/deploy.

Phạm vi: 20 đề 2026 de21–de40, 46 stance, mỗi stance đủ **primary route**
(intro1, intro2, body1, body2, conclusion — 610 slot, gồm các slot
`partialfix_*_ill1` của de23/de24/de29) theo đúng pilot schema
(`pilot/pilot-data.json`): mỗi slot có
`en / vi / idea / words / title / structure`; `idea` là gist tiếng Việt
ngắn, khác `vi`; `words` là cue nguyên văn trong `en`. Alternative routes
chưa sửa trong batch này. Không tự thêm stance ngoài dữ liệu gốc
(vd de25/de26/de28/de30 chỉ hai stance largely, de32/de36/de39 chỉ
`default`).

Mỗi đề có đủ 4 tab:

- **Tab 1 Diễn đạt lại**: 2 paraphrase (EN/VI + ghi chú giữ phạm vi),
  phân tích yêu cầu đề, bẫy thường gặp.
- **Tab 2 Từ vựng**: 12 mục/đề (240 mục), IPA BrE, POS, nghĩa Việt,
  gần nghĩa + điều kiện thay thế, ví dụ song ngữ, phân biệt
  `in_sentence` (189 mục, cụm có nguyên văn trong câu mẫu của primary
  route) với `expansion` (51 mục), URL Cambridge cho từng mục.
- **Tab 3 Cấu trúc câu**: theo từng slot — chức năng (`function` = title)
  + công thức (`formula` = structure của slot đó, kèm từ nối/quy chiếu
  thật trong câu và cue).
- **Tab 4 Liên kết lập luận**: intro1→intro2, chuỗi Body 1, chuyển đoạn
  giữ quy chiếu stance, chuỗi Body 2, và câu khép kết bài, theo từng stance.

## Sửa chính theo findings (124 findings thuộc de21–de40; phần primary route)

- **P0 quy chiếu view (de31, de35, de40 view_a_stronger Body 1)**:
  "Supporters of this view…" (phía đối lập) → `the opposing view`;
  integrated/view_b ghi rõ `the first view` / `the second view`.
  Tương tự de23 (view_a Body 1 là view B) và de29 (view_a Body 1 là
  phía nguy hiểm). Kiểm tra: 0 slot còn "Supporters of this view".
- **de21**: VI b1s2/b2s2 dịch đúng `depending…or…` (bỏ "đóng gói",
  bỏ "trong khi"); VI intro2/conclusion của negative dịch lại khớp EN
  (giữ `depends on production and distribution`).
- **de22**: intro1 bỏ `has become the norm` và "gia đình hạt nhân";
  `increasingly live alone or in small family units`.
- **de23**: `e-book licences` cho tạp chí → `digital magazine
  subscriptions`; conclusion view_b_stronger ưu tiên cắt duplicate
  holdings ngay cả khi giảm hỗ trợ trực tiếp, phân biệt integrated.
- **de24**: view_a_stronger bỏ `only where` (intro2 + conclusion:
  benefits *usually* justify the cost); integrated `Hosting a major
  sporting event…`; view_b bỏ `debts` chưa triển khai ở thân bài.
- **de25**: largely_agree trả lời đúng `everyone should be vegetarian`
  (ngoại lệ duy nhất: rào cản y tế/tiếp cận thực sự), không còn
  "encouraged as the normal choice for most people" trùng largely_disagree.
- **de26**: largely_agree giữ `best way to ensure a happier society`
  (bỏ `best starting point`); largely_disagree bỏ strawman
  `Income equality alone…` → `Reducing the income gap alone…`;
  `ordinary wages` dịch "mức lương thường nhận".
- **de27**: `provide` thay `contribute` ở largely/completely_agree
  (intro, topic sentence, conclusion); intro1 `large companies…local
  communities` (bỏ "công ty tư nhân", bỏ `in which they operate`);
  completely_agree intro2 gộp một câu; `demonstrate corporate social
  responsibility` thay `enhance…`.
- **de28**: largely_agree Body 2 nêu `greater priority…than traditional
  academic subjects`; `qualifications` dịch "chứng chỉ/trình độ nghề".
- **de29**: intro1 khôi phục `Some scientists want…others think this is
  too dangerous`; view_b_stronger phản đối gửi *kể cả khi có* thỏa thuận
  quốc tế, phân biệt integrated (cho phép sau thỏa thuận + đánh giá rủi ro).
- **de30**: largely_agree giữ `bigger role in development overall`
  (intro2, Body 2, conclusion), không thu hẹp thành giai đoạn muộn;
  intro1 khôi phục nhượng bộ `Although family strongly influences…`.
- **de31**: `critics` → `opponents of equal access`; VI conclusion
  integrated khôi phục "chứ không phải giới tính"; view_b_stronger bổ
  sung luận chứng sustained performance under combat conditions thay vì
  chỉ giả định hạ chuẩn.
- **de32**: intro2/conclusion chỉ dùng nguyên nhân primary route
  (weak laboratory facilities + limited exposure to real scientific
  careers), bỏ `career guidance` của route khác; VI b1s2 bỏ ý thêm.
- **de33**: intro1 khôi phục `Some children…whereas others…only for
  recreation`; bỏ `also` không điểm tham chiếu ở topic sentence.
- **de34**: phân biệt alternative energy (solar/wind là ví dụ) với
  renewable xuyên intro/topic sentence; negative phán quyết rõ ở tốc độ
  hiện tại với chi phí grids/storage/backup, conclusion khớp intro2.
- **de35**: bỏ `also` dấu vết hoán đổi; view_b_stronger cho
  `realistic constraints should take priority` khi không có đường khả thi.
- **de36**: primary Body 1 bổ sung hệ quả xã hội (households/local
  businesses) khớp conclusion và câu hỏi individuals *and* society.
- **de37**: intro1 thu về đúng `healthy diet` (bỏ `primary`, bỏ mở rộng
  health nói chung); VI conclusion view_b `while` dịch "còn", không "dù".
- **de38**: intro1 `Some argue…` (bỏ `often`); largely_agree giữ cả
  individuals *and* society, heavy use là cơ chế chứ không thu hẹp mệnh đề.
- **de39**: conclusion chỉ dùng ý primary route (bỏ `skilled makers`);
  `informal meeting` dịch "cuộc gặp không trang trọng".
- **de40**: intro1 `funded mainly by governments or by individuals' own
  saving` (không either/or tuyệt đối); P0 quy chiếu như trên.
- **Toàn batch**: `idea` tách khỏi `vi` ở mọi slot (gốc 587/610 trùng);
  mọi `words` cue nguyên văn trong `en` (gốc 112 slot có cue không
  nguyên văn); `structure` theo từng slot thay mẫu chung.

## Kiểm tra tự động trên batch-J.json

- 20 đề, 46 stance, 610 slot, 240 mục từ vựng (12/đề), 40 paraphrase (2/đề).
- Mọi `words` cue xuất hiện nguyên văn trong `en` của slot; không slot
  nào thiếu en/vi/idea/words/title/structure; `idea` ≠ `vi` ở mọi slot.
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; mọi mục từ vựng có URL Cambridge;
  `in_sentence` chỉ gán khi cụm có nguyên văn trong primary route.
- Tab 3 đủ một mục/slot; Tab 4 đủ 6 mắt xích/stance.
- Chưa chạy `node check.js`/preview vì fragment chưa ghi vào dữ liệu
  shared; kiểm tra UI thuộc bước áp dụng sau khi Owner duyệt.
  Alternative routes và findings chỉ thuộc alternative route
  (vd plant-based de25, ill1 alternative) nằm ngoài phạm vi batch này.
