# Language Lab batch I — 2026 de1–de20

Sản phẩm duy nhất: `fragments/batch-I.json` + file này. Không sửa file shared
(`2026.json`, `lab-topics.js`, `handwriting.json`, code tab). Schema theo pilot
`pilot/pilot-data.json`: tab1 paraphrase, tab2 vocabulary, slot
`en/vi/idea/words/title/structure`, tab4 argument chain. Khác pilot ở chỗ
batch này là **slot_patches** (chỉ slot thuộc findings + lỗi tương tự quét
được ở mọi stance/route), không viết lại toàn bộ 1.121 slot.

## Phạm vi và số lượng (đếm từ file output)

- 20 đề (2026 de1–de20), 47 stance gốc + 1 stance positive bổ sung cho de1.
- Tab 1: 2 paraphrase/đề (EN/VI + note giữ phạm vi), analysis, pitfalls.
- Tab 2: 12 mục/đề = 240 mục; IPA BrE, POS, nghĩa Việt, gần nghĩa + điều kiện
  thay thế, ví dụ song ngữ, `in_sentence`/`expansion`, URL Cambridge từng mục.
  Hai mục đầu mỗi đề là cặp topic-card đã sửa IPA/điều kiện theo findings
  vocab (20 findings topic-pair).
- Slot patches: 234 patch trên mọi stance/route liên quan, gồm patch ngữ
  nghĩa theo findings, bản sao lỗi tương tự ở stance/route đối lập, và 84 slot
  cue `words` không nguyên văn quét được toàn kho de1–de20 (85 cue; phần lớn
  sai hoa/thường đầu câu, 9 cue findings + các cue dạng từ tương tự).
- Tab 4: chuỗi intro1→intro2→body1→body2→conclusion cho cả 47 stance (dùng
  bản đã patch ở intro2/b1s1/b2s1/conclusion) + `route_chains` liệt kê chuỗi
  title của mọi route body1/body2.

## Findings trong phạm vi

93 findings (P0×3, P1×63, P2×27): 20 topic-pair vocab → tab2; 3 guided de1 →
đã sửa trong pilot (Body 2 positive 5 câu, intro2 negative mainly negative,
structure/words guided), batch này bổ sung stance `positive` đầy đủ 13 slot
cho 2026.json để người học không chỉ thấy hướng negative; 70 findings còn lại
đều có slot patch tương ứng (kiểm tra tự động đối chiếu topic/stance/slot).

P0 đã sửa: de6 completely_disagree intro2 VI khác hẳn EN (dịch lại đúng EN,
bỏ trợ cấp); de15 largely_disagree intro2 + conclusion nêu disagree tường
minh. Các sửa lập trường/phạm vi chính: de2 other subjects + nhượng bộ khóa
ngắn; de5 most/only + ví dụ toàn cầu có thành phần địa phương; de7 age group
toàn bài + so sánh cùng tiêu chí; de8 permanent job + first/second view;
de9 so sánh trung bình/tổng thể; de10 greater than families; de11 just as
effectively + schools no longer necessary for many + completely children
generally; de12 developing technology/more beneficial + largely tường minh;
de13 more people/socialising + safeguards là giới hạn phụ cả hai phía;
de14 so sánh records số nhiều; de15 long-distance/tourist, bỏ freight;
de16 Admittedly nhượng bộ; de17 more important than ever có mốc lịch sử;
de18 constructive peer pressure; de19 positive effects vs loss + VI khớp EN;
de20 more people xu hướng, locally = địa phương, bỏ farmers' markets treo.

## Validate (script độc lập, không chạy code repo)

- 20/20 đề đúng thứ tự; tab1 = 2 paraphrase/đề; tab2 = 12/đề.
- Mọi patch: đủ en/vi/idea/words/title/structure; `idea ≠ vi`; mọi cue
  `words` nguyên văn trong `en`; khóa patch tồn tại trong 2026.json; không
  trùng khóa.
- IPA không chứa ɐ/ɛ; mọi mục vocab có URL Cambridge; term xuất hiện trong
  example_en; gần nghĩa đều có điều kiện.
- Tab4 phủ đủ 47 stance và mọi route body1/body2.
- Kết quả: 0 lỗi. (Một finding de6 ghi route=`intro2` trong CSV; patch thật
  ở intro/intro2 cue `place too much pressure on public budgets` — đã phủ.)

## Tồn dư / giới hạn — không tuyên bố đã sửa

- `idea = vi` ở slot **không** patch: 1.079/1.121 slot gốc trùng; batch này
  chỉ sửa idea trong 234 patch. Sửa toàn bộ cần viết lại gist cho ~887 slot
  còn lại — ngoài phạm vi "slot patches".
- `structure` gốc là mẫu chung theo title ở nhiều slot không patch; 48/234
  patch cue-only giữ structure gốc vì chỉ sửa cue. Tab 3 slot-specific đầy đủ
  cần overlay riêng như TAB-LOGIC-SPEC.
- Tab4 là chuỗi theo stance (primary route cho b1s1/b2s1) + route_chains theo
  title; chưa viết chuỗi ngữ nghĩa riêng cho từng tổ hợp route body1×body2.
- IPA composed từ dạng từ điển Cambridge của từ đầu/cụm; cụm không có mục từ
  điển riêng (vd fine motor skills) là IPA ghép theo quy tắc BrE, URL trỏ mục
  từ chính — chưa tra trực tiếp từng trang trong batch này.
- Đề de10 in sẵn thiếu vế so sánh ("more influence" hơn ai); paraphrase khôi
  phục families từ thân bài gốc và ghi rõ trong note, cần Owner/dev xác nhận
  đề gốc.
- Chưa merge/deploy/áp vào dữ liệu shared; cần Owner duyệt và lấy mẫu ngữ
  nghĩa độc lập trước khi áp.
