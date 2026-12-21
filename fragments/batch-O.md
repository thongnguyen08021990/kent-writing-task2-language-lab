# Language Lab fix — batch O: 2026 de121–de140

Sản phẩm: `fragments/batch-O.json` theo schema `pilot/pilot-data.json`
(meta + prompts[]; mỗi đề: task_type, tab1_paraphrase 2 paraphrase +
analysis + pitfalls, tab2_vocabulary 12 mục, stances{} với label/position,
slots primary route, tab3_sentence_structure, tab4_argument_chain).
Không sửa file shared nào (`2025.json`, `2026.json`, `handwriting.json`,
`lab-topics.js`, `language-lab.js`, `index.html` giữ nguyên), không
merge/deploy. Alternative routes chưa sửa (như pilot).

## Phạm vi đã làm

- 20 đề (2026 de121–de140), 42 stance, 546 slot primary route
  (13 slot/stance: intro1, intro2, body1×5, body2×5, conclusion),
  240 mục từ vựng (12/đề), 40 paraphrase (2/đề).
- Mỗi slot đủ `en/vi/idea/words/title/structure`; `idea` là gist tiếng
  Việt ngắn khác `vi`; `words` cue nguyên văn trong `en` (đã lọc cue
  không verbatim, sửa dấu nháy cong, bỏ cue cụt kết thúc bằng giới từ);
  `structure`/`formula` là khung của chính câu đó với cue đặt trong
  ngoặc vuông để thay thế.
- Tab 2: IPA BrE hệ từ điển (ə/æ/e, không còn ɛ/ɐ kiểu eSpeak), POS,
  nghĩa Việt, gần nghĩa + điều kiện thay thế, ví dụ song ngữ, phân biệt
  `in_sentence` (cụm có trong câu mẫu, ví dụ lấy từ chính slot đó) với
  `expansion` (gợi ý mở rộng, ví dụ riêng), URL Cambridge cho từng mục.
  22/240 mục là expansion (chủ yếu cặp topic gốc không xuất hiện nguyên
  văn trong câu mẫu); còn lại in_sentence.
- Tab 4: chuỗi intro1→intro2→Body 1→Body 2→conclusion cho từng stance,
  gồm nút nối qua đoạn (intro2→b1s1, cuối Body 1→đầu Body 2).

## Sửa chính theo findings (65 findings thuộc phạm vi: P1×44, P2×21; không P0)

- **Topic pair/IPA**: sửa IPA toàn bộ cặp gốc (de121 materials/resources,
  de122 recreational, de123 societal, de126 individual/efforts, de129
  landscapes→thay bằng the same shops and products, de130 artistic/
  creative, de131 preventive/prevention, de132 development/progress,
  de133 domestic/locally produced + khôi phục TV programmes, de134
  advertising/impact, de135 online university courses thay distance
  learning, de136 the influence of news thay media influence, de138
  international/current affairs, de139 parental, de140 ambitions;
  de124 bicycle use ≠ cycling ghi rõ đổi cấu trúc; de127 tuition
  /tjuˈɪʃn/). Mọi cặp đều ghi điều kiện không thay trực tiếp.
- **Paraphrase giữ phạm vi**: de123 bỏ "many/can erode", de126 giữ
  "can do nothing + only", de129 "increasingly alike" thay
  "differences disappearing", de130 khôi phục "artists remain highly
  valued", de136 khôi phục "crucial role + influences more".
- **Stance/logic**: de127 completely_disagree bỏ hứa targeted grants
  không triển khai; de128 largely_agree kết luận gắn điều kiện lợi ích
  ngăn ngừa vượt displacement; de130 làm mềm khẳng định tuyệt đối
  "cannot replicate/express"; de131 completely_agree bỏ nhượng bộ
  essential care; de132/133/137/140 "Supporters of this view" → nêu rõ
  view; de134 coi paid recommendations là advertising (ảnh hưởng dịch
  chuyển, không biến mất); de135 positive nói rõ live discussion/
  supervised practice nằm trong khóa online; de137 "similar" → "the
  same"; de138 bỏ "compulsory" (đề chỉ nói as a subject), slot thời
  khóa biểu đổi title Hệ quả → Minh họa; de139 conclusion restate
  mainly negative; de140 view_b bỏ "also", view_a nêu priority.
- **VI khớp EN**: de122 counterfactual + conclusion positive, de124
  conclusion (secure parking), de125 intro2/b1s1–s2/b2s1–s2 + conclusion
  view_b, de127 "toàn dân" → "cho mọi sinh viên", de128 surveillance,
  de129 giá tương tự có điều kiện, de131 well-supported, de132
  predictable wage, de133 intro1/S2/conclusion view_a, de137/138 VI
  đồng bộ the same/separate subject.
- **Collocation/cue**: de124 "Cycling use rises" → "Bicycle use rises",
  cue verbatim toàn batch.

## Kiểm tra tự động trên batch-O.json

- 20 đề, 42 stance, 546 slot, 240 vocab, 40 paraphrase; 0 lỗi validator:
  mọi slot đủ trường, `idea ≠ vi` ở mọi slot, mọi `words` cue xuất hiện
  nguyên văn trong `en`, IPA không chứa ɛ/ɐ, mọi mục vocab có ví dụ
  song ngữ + URL Cambridge, mục in_sentence có term trong ví dụ.
- Chưa chạy `node check.js`/preview vì batch chưa ghi vào dữ liệu
  shared; kiểm tra UI thuộc bước áp dụng sau khi Owner duyệt.
- Chưa kiểm chứng độc lập từng URL Cambridge có tồn tại (slug theo
  headword); IPA soạn theo hệ BrE từ điển, chưa tra máy từng mục trong
  batch này — cần lấy mẫu ngữ nghĩa/IPA độc lập trước khi merge, như
  pilot đã ghi.
