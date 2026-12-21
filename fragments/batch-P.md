# Language Lab fix — batch P: 2026 de141–de155

Sản phẩm: `fragments/batch-P.json` theo schema `pilot/pilot-data.json`
(meta + prompts[]; mỗi đề: task_type, tab1_paraphrase 2 paraphrase +
analysis + pitfalls, tab2_vocabulary 12 mục, stances{} với label/position,
slots primary route, tab3_sentence_structure, tab4_argument_chain).
Không sửa file shared nào (`2025.json`, `2026.json`, `handwriting.json`,
`lab-topics.js`, `language-lab.js`, `index.html` giữ nguyên), không
merge/deploy. Alternative routes chưa sửa (như pilot). Riêng de151 tái
dùng bản pilot đã sửa (gồm P0 view_a_stronger), chỉ chuẩn hoá term
vocab dạng biến đổi thành dạng nguyên văn trong câu (lawbreakers, minor
offenders, deterring crime, sanctions) và bổ sung tab4 cho đủ chuỗi.

## Phạm vi đã làm

- 15 đề (2026 de141–de155), 33 stance, 429 slot primary route
  (13 slot/stance: intro1, intro2, body1×5, body2×5, conclusion),
  180 mục từ vựng (12/đề), 30 paraphrase (2/đề).
- Mỗi slot đủ `en/vi/idea/words/title/structure`; `idea` là gist tiếng
  Việt ngắn khác `vi`; `words` 2 cue nguyên văn trong `en` (sửa cue cụt
  kiểu `genuinely depend on vehicle`, `root causes of criminal`,
  `a stable place to sleep` mất phủ định, dấu nháy cong ở de153);
  `structure`/`formula` là khung của chính câu đó.
- Tab 2: IPA BrE hệ từ điển (ə/æ/e, không còn ɛ/ɐ kiểu eSpeak), POS,
  nghĩa Việt, gần nghĩa + điều kiện thay thế, ví dụ song ngữ, phân biệt
  `in_sentence` (162 mục, term nguyên văn trong slot) với `expansion`
  (18 mục), URL Cambridge cho từng mục.
- Tab 4: chuỗi intro2→Body 1→Body 2→conclusion cho từng stance, gồm
  nút nối qua đoạn và quan hệ nhượng bộ/quy chiếu supporters.

## Sửa chính theo findings (52 findings thuộc phạm vi: P0×1, P1×38, P2×13)

- **P0 de151**: đã sửa ở pilot và tái dùng — view_a_stronger bảo vệ tù
  cho mọi lawbreaker kể cả minor offenders ở intro2, body2, conclusion;
  chuỗi body2 justice/prevention → consistency → predictability →
  public confidence.
- **Stance/logic**: de142 view_a bỏ "begin at home/first", bảo vệ
  *only* own country (khủng hoảng ngoài nước thuộc governments/
  international agencies); de144 view_b "may wish to limit" →
  governments should cap, view_a chống cap rõ, integrated giữ
  independent review/progressive taxation; de146 view_a có protected,
  limited funding với căn cứ bằng chứng/phương pháp, không trùng
  integrated; de148 completely_agree "a major purpose" → "the main
  purpose", largely_disagree bỏ "I reject" tuyệt đối; de150 view_a
  "can benefit" → "should generally follow"; de153 view_a intro2 khớp
  conclusion (governments normally organise, không chỉ where distance/
  resources prevent access); de141/de143/de154/de155 kết luận bỏ điều
  kiện né phán quyết (advantages/disadvantages outweigh, normally take
  priority, largely agree fund) — điều kiện quản trị chỉ là biện pháp
  kèm theo.
- **Paraphrase giữ phạm vi**: de142 khôi phục only + in great need
  wherever they live, VI bỏ "độc quyền"; de145 population growth thay
  rapid urban growth ở intro2/body1; de146 tránh alien life (thu hẹp
  thành sinh vật thông minh); de149 bỏ thu hẹp "harms urban life";
  de150 tránh the younger generation; de154 giữ everyone + car/TV/
  fridge, không rút thành household appliances; de155 bỏ public
  exhibitions, dùng large-scale public art.
- **Topic pair/IPA**: sửa IPA và điều kiện thay thế toàn bộ cặp gốc
  de141–de155 (vehicle-free days ≠ days without motor traffic;
  charitable aid; urban greenery ≠ green spaces; salary cap; rapid
  population growth; searching for life on other planets; negative
  news; increase sales động từ /ɪnˈkriːs/; car dependence; individual
  freedom; alternatives to prison/non-custodial; repeat offending;
  school transport = dịch vụ đưa đón, ≠ travel to school; universal
  ownership thay household/domestic appliances; large-scale public
  art thay public exhibitions).
- **VI khớp EN**: de142 b2s1 bỏ "Tuy nhiên" thừa; de144 integrated
  intro2/conclusion bỏ minh bạch/quy định không có trong EN; de146 S2
  dịch đúng testable question/technical methods (bỏ cảm biến/vật
  liệu); de152 intro2/body1/body2 dịch đúng gaps in support, poorly
  supported transition, planned handover (bỏ cải tạo chưa tốt/đào tạo
  nghề trong tù); de153 parents reason dịch đúng respond to needs/
  adjust routines; de155 S2 dịch đúng meeting point/local stories.
- **Câu/logic nhỏ**: de141 sửa zeugma deliveries/disabled travellers;
  de145 conclusion cắt câu thứ ba lặp protect quality of life; de149
  ví dụ bus ba điểm thêm điều kiện total journey time reasonable.
- **Chưa làm trong batch này**: alternative routes (gồm các finding
  route thay thế de141, de143, de144, de147, de154) giữ nguyên như
  pilot, chờ quyết định route; de148 không tự thêm stance
  completely_disagree (quyết định sản phẩm, ghi nhận tại đây).

## Kiểm tra tự động trên batch-P.json

- 15 đề, 33 stance, 429 slot, 180 vocab, 30 paraphrase; 0 lỗi
  validator: mọi slot đủ trường, `idea ≠ vi` ở mọi slot, mọi `words`
  cue (2/slot) xuất hiện nguyên văn trong `en`, IPA không chứa ɛ/ɐ,
  mọi mục vocab có ví dụ song ngữ + URL Cambridge, mục in_sentence có
  term nguyên văn trong slot và trong ví dụ, tab3 khớp số slot, tab4
  ≥5 nút/stance.
- Đọc lại intro2/body1/body2 topic sentence/conclusion của cả 33
  stance: verdict, quy chiếu supporters và mức độ (largely/completely/
  only/normally) khớp nhãn stance; các cụm lỗi cũ chỉ còn xuất hiện
  trong pitfalls/analysis dạng cảnh báo, không còn trong slot.
- Chưa chạy `node check.js`/preview vì batch chưa ghi vào dữ liệu
  shared; kiểm tra UI thuộc bước áp dụng sau khi Owner duyệt.
- Chưa kiểm chứng độc lập từng URL Cambridge có tồn tại (slug theo
  headword); IPA soạn theo hệ BrE từ điển, chưa tra máy từng mục trong
  batch này — cần lấy mẫu ngữ nghĩa/IPA độc lập trước khi merge, như
  pilot đã ghi.
