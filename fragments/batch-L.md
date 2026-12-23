# Language Lab fix — batch L: 2026 de61–de80

Branch: `fix/language-lab-academic-v2`. Chỉ tạo `fragments/batch-L.json`
và file này; không sửa file shared nào (`2025.json`, `2026.json`,
`handwriting.json`, `lab-topics.js`, `language-lab.js`, `index.html`
giữ nguyên), không merge/deploy.

Phạm vi: 20 đề 2026 de61–de80, 44 stance, mỗi stance đủ **primary route**
(intro1, intro2, body1, body2, conclusion — 13 slot/stance, tổng 572 slot)
theo đúng pilot schema (`pilot/pilot-data.json`): mỗi slot có
`en / vi / idea / words / title / structure`; `idea` là gist tiếng Việt
ngắn, khác `vi`; `words` là cue nguyên văn trong `en`. Alternative routes
chưa sửa trong batch này. Không tự thêm/xóa stance ngoài dữ liệu gốc;
riêng de79 giữ stance key `default` cho tương thích ID nhưng label ghi rõ
là Positive, stance còn lại là `negative`.

Mỗi đề có đủ 4 tab:

- **Tab 1 Diễn đạt lại**: 2 paraphrase (EN/VI + ghi chú giữ phạm vi),
  phân tích yêu cầu đề, bẫy thường gặp.
- **Tab 2 Từ vựng**: 12 mục/đề (240 mục), IPA BrE, POS, nghĩa Việt,
  gần nghĩa + điều kiện thay thế, ví dụ song ngữ, phân biệt
  `in_sentence` (184 mục, cụm có nguyên văn trong câu mẫu của primary
  route) với `expansion` (56 mục), URL Cambridge cho từng mục.
- **Tab 3 Cấu trúc câu**: theo từng slot — chức năng (`function` = title)
  + công thức (`formula` = structure của slot đó, khung giữ từ nối/động từ
  và cue thật của câu, cụm danh từ rút thành `[NP]`).
- **Tab 4 Liên kết lập luận**: chuỗi nhượng bộ/phía đối lập, chuỗi luận
  điểm chính, liên kết intro2–body–conclusion theo từng stance.

## Điểm sửa đáng chú ý (theo findings audit de61–de80: 2 P0, 39 P1, 13 P2)

- **de65 (P0)**: largely_disagree gốc dựng mục tiêu giả "same immediate
  timetable" rồi bác bỏ, thực chất đồng ý hành động quốc tế ngay. Nay
  phản đối chính yêu cầu quốc tế ngay lập tức buộc mọi nước giảm
  (intro2, b2s1, conclusion nhất quán; kế hoạch quốc gia theo năng lực,
  phối hợp tự nguyện). intro1 khôi phục `must` + `such as gas and oil`;
  largely_agree intro2 đổi `should` thành `must`. Chuỗi leakage: S3–S5
  của body chứa S2 leakage nay minh họa dời sản xuất qua biên giới thay
  vì đứt sang delay/carbon budget.
- **de70 (P0)**: largely_disagree gốc nhượng bộ "fathers should be
  entitled" và kết luận "protect a basic period of leave" cho mọi người.
  Nay phản đối quyền phổ quát tự động xuyên intro2–body2–conclusion
  (thỏa thuận với từng chủ lao động); nhượng bộ chỉ thừa nhận nhu cầu
  chăm sóc. Bỏ straw man `long fully paid absences` ở cả hai stance —
  đề không nói độ dài/mức lương.
- **Superlative được bảo vệ/bác bỏ đúng đề**: de63 largely_agree bảo vệ
  `much stricter penalties are the most effective way` (không thu hẹp
  deliberate/immediate), de74 largely_agree bảo vệ annual test là
  `best way` (không hạ thành best first safeguard/brief assessment),
  de77 largely_agree bảo vệ tăng giá nhiên liệu là `best way` (không hạ
  thành starting point), de69 largely_agree bảo vệ `substantially higher`
  kèm quy mô ngân sách/trách nhiệm, de71 hai stance phán quyết outweigh
  vô điều kiện ở conclusion (điều kiện chỉ là caveat).
- **Discuss both views (de62, de66, de72, de73, de75)**: body 1 nêu tên
  quan điểm (`Supporters of free education / student contributions /
  studying the past / workplace social life / teaching at home…`), hết
  `this/second view` không tiền tố và ngược thứ tự intro. de66
  view_a_stronger adopt rõ view A (lịch sử ít hướng dẫn thực tiễn);
  de75 hai stronger stance bảo vệ view nói chung, điều kiện kỹ năng chỉ
  là caveat; de72 intro1 khôi phục `not only income but also`, integrated
  có synthesis rõ và VI khớp EN.
- **Thu hẹp phạm vi đã sửa**: de61 disagree phản đối kỳ vọng học hằng năm
  thay vì chỉ tính compulsory; de64 agree nêu qualification (trẻ quá tải)
  là extent và b2s1 gắn cha mẹ + thay thời gian học; de67 agree chứng
  minh chức năng lõi mượn/tra cứu đã bị thay và dịch vụ còn lại không cần
  thư viện chuyên biệt, VI b1s1 hết dịch ngược chủ thể; de78 intro1 khôi
  phục nhóm `without a natural ability`, agree giữ tiêu chí aptitude.
- **Paraphrase/VI/collocation**: de71 intro1 hết chép nguyên đề
  (`readily available … clear what they owe`); de63 `traffic-calming
  measures` thay `speed-calming infrastructure`, `tạm đình chỉ giấy phép
  lái xe` nhất quán, VI conclusion `răn đe hành vi cố ý`; de68 body2 hứa
  reward returning materials khớp deposit-return (không hứa costs);
  de76 `give English greater rewards than local languages receive`;
  de79 negative kết luận ưu tiên voluntary/agreed limits, không endorsing
  statutory cap; de62 bỏ khẳng định tuyệt đối `price never blocks`.
- **IPA topic pair (20/20 đề)**: sửa hệ eSpeak sang BrE từ điển trong
  Tab 2 (vd `classes for parents` /ˈklɑːsɪz fə ˈpeərənts/, `education`
  /ˌedʒʊˈkeɪʃn/, `activity` /ækˈtɪvəti/ và bỏ `bodily exercise`,
  `recycling` /riːˈsaɪklɪŋ/, `paternity` /pəˈtɜːnəti/, `executive`
  /ɪɡˈzekjətɪv/, `foreign` /ˈfɒrɪn/, `financial incentives`
  /faɪˈnænʃl ɪnˈsentɪvz/ kèm phân biệt incentives/rewards).

## Kiểm tra tự động trên batch-L.json

- 20 đề, 44 stance, 572 slot, 240 mục từ vựng (12/đề), 40 paraphrase
  (2/đề), tab3 đủ 13 mục/stance, tab4 đủ theo stance.
- Mọi `words` cue (2/slot, không chồng lấn nhau) xuất hiện nguyên văn
  trong `en` của slot, 0 cue lỗi; không slot nào thiếu
  en/vi/idea/words/title/structure; `idea` ≠ `vi` ở mọi slot
  (gốc: 572/572 slot idea trùng vi).
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; mọi mục từ vựng có URL Cambridge
  và điều kiện thay thế của gần nghĩa.
- 9 mục từ vựng có ví dụ chứa dạng biến đổi hình thái của term
  (vd `gain independence` → "gains independence", `deter offences` →
  "deter deliberate offences", `verify a fact` → "verify a simple fact")
  thay vì nguyên văn; đã ghi nhận tại đây thay vì đổi nhãn.
- Chưa chạy `node check.js`/preview vì batch chưa ghi vào dữ liệu
  shared; kiểm tra UI và lấy mẫu ngữ nghĩa độc lập thuộc bước áp dụng
  sau khi Owner duyệt. IPA là BrE biên tập kèm URL đầu mục Cambridge,
  chưa đối chiếu trực tiếp từng chuỗi trên trang từ điển trong batch này.
