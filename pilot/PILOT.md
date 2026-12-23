# Language Lab fix — pilot 5 đề + guided

Branch: `fix/language-lab-academic-v2`. Không sửa file shared nào
(`2025.json`, `2026.json`, `handwriting.json`, `lab-topics.js`,
`language-lab.js`, `index.html` giữ nguyên). Sản phẩm pilot:
`pilot/pilot-data.json` (dữ liệu sửa, band 6.5–7.5) + file này.
Các file pilot khác trong thư mục (`README.md`, `ipa-pilot.csv`,
`TAB-LOGIC-SPEC.md`) là của luồng song song, không đụng vào.

Phạm vi: 2025 de21, de53, de69; 2026 de120, de151; guided 2026 de1
(positive/negative). Mỗi stance sửa đủ **primary route**
(intro1, intro2, body1, body2, conclusion) với
`en / vi / idea / words / title / structure`; `idea` là gist tiếng Việt
ngắn, khác `vi` (bản dịch) — sửa lỗi idea trùng vi. Alternative routes
chưa sửa trong pilot (xem Scaling).

Mỗi đề có đủ 4 tab:

- **Tab 1 Diễn đạt lại**: 2 paraphrase (EN/VI + ghi chú giữ phạm vi),
  phân tích yêu cầu đề, bẫy thường gặp.
- **Tab 2 Từ vựng**: 12 mục/đề, IPA BrE, POS, nghĩa Việt, gần nghĩa +
  điều kiện thay thế, ví dụ song ngữ, phân biệt `in_sentence`
  (cụm có trong câu mẫu) với `expansion` (gợi ý mở rộng), URL Cambridge
  cho từng mục.
- **Tab 3 Cấu trúc câu**: theo từng slot — chức năng (`function` = title)
  + công thức (`formula` = structure, khung câu cụ thể của slot đó).
- **Tab 4 Liên kết lập luận**: chuỗi lý do → cơ chế → hệ quả → minh họa
  theo từng stance, nêu quan hệ và từ nối/quy chiếu.

## Sửa chính theo findings (33 findings thuộc phạm vi pilot)

- **2025 de21 (P0×2)**: đề positive/negative effects nhưng intro2/conclusion
  cũ phán "largely positive / outweigh". Pilot bỏ verdict: intro2 báo trước
  hai mặt, Body 2 mở "On the positive side…", conclusion tóm tắt hai mặt.
  intro1 giữ "increasingly long hours" (bỏ "much longer than they used to"),
  words cue nguyên văn. IPA `extended opening hours`
  /ɪkˈstendɪd ˈəʊpənɪŋ aʊəz/; `longer trading hours` ghi rõ chỉ dùng bán lẻ.
- **2025 de53 (P0×2)**: hai mệnh đề (only way + should be stopped) nay được
  trả lời cả hai ở intro2 và conclusion của cả hai stance; largely_agree
  dừng growth ô nhiễm nặng + bác bỏ "only", largely_disagree không dừng
  growth nói chung + bác bỏ "only". "Some argue…" vô chủ trong body được
  thay bằng câu cân trọng lượng do người viết sở hữu / quy chiếu critics rõ.
  IPA `alleviate` /əˈliːvieɪt/ và điều kiện alleviate (giảm mức độ) vs
  reduce (giảm lượng). **Chưa thêm** stance completely agree/disagree —
  dữ liệu gốc chỉ có hai stance largely; thêm stance là quyết định sản phẩm,
  ghi nhận tại đây thay vì tự thêm.
- **2025 de69 (P0×1)**: largely_agree và largely_disagree cũ trùng kết luận.
  Nay phân biệt bằng sự kiện kích hoạt chế tài: largely_agree phạt cha mẹ
  khi con **tái phạm** và không chứng minh được giám sát hợp lý;
  largely_disagree chỉ phạt **lỗi riêng đã chứng minh** của cha mẹ;
  completely_disagree không phạt cha mẹ, chỉ hỗ trợ. Câu "counterproductive"
  trong nhượng bộ của largely_agree được giới hạn ở phạt tự động lần đầu kèm
  lý do giới hạn. IPA `responsibility` /rɪˌspɒnsəˈbɪləti/, lưu ý nghĩa pháp lý
  của parental responsibility.
- **2026 de120 (P0×1)**: largely_agree giữ **full cost** xuyên intro → body2
  → conclusion; income-linked repayment là trả đủ toàn bộ theo thu nhập,
  không còn "fair share". largely_disagree sửa VI conclusion khớp EN và
  "rather than society" dịch "chứ không phải cho xã hội". Topic pair sửa
  thành full cost ≠ tuition/course fees. IPA `university` /ˌjuːnɪˈvɜːsəti/,
  `tuition` /tjuˈɪʃən/.
- **2026 de151 (P0×1)**: view_a_stronger nay bảo vệ tù cho **mọi** người phạm
  luật kể cả minor offenders ở intro2, body2 và conclusion (rehabilitation
  chỉ bổ sung, không thay án); chuỗi body2 nối justice/prevention →
  consistency → predictability → public confidence, hết đứt đoạn.
  intro1 VI khôi phục minor offenders + community work. IPA
  `alternative` /ɔːlˈtɜːnətɪv/, `non-custodial` /ˌnɒnkʌˈstəʊdiəl/ (trong điều
  kiện gần nghĩa), phân biệt community service (án tòa) vs community work.
- **Guided 2026 de1**: positive viết lại Body 2 đủ 5 câu
  (luận điểm → lý do → minh họa → nhượng bộ có giới hạn → hệ quả), lợi ích
  mở rộng ngoài teams (học tập, hành chính, dịch vụ công); mọi slot có
  `words` nguyên văn + `structure` riêng, hết fallback pattern. Negative bỏ
  "Overall" ở topic sentence Body 2, cue đủ `fine motor skills`, intro2 nêu
  rõ "mainly a negative development" và đặt ngay sau intro1. VI intro1:
  pen = bút (không thu hẹp bút mực), brush = bút lông/cọ. IPA `hand`
  /hænd/, `handwriting` /ˈhændraɪtɪŋ/.

## Kiểm tra tự động trên pilot-data.json

- 6 đề, 13 stance, 173 slot, 72 mục từ vựng (12/đề), 12 paraphrase (2/đề).
- Mọi `words` cue xuất hiện nguyên văn trong `en` của slot; không slot nào
  thiếu en/vi/idea/words/title/structure; `idea` ≠ `vi` ở mọi slot.
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; mọi mục từ vựng có URL Cambridge.
- 7 cảnh báo còn lại đều là biến thể hình thái của mục `in_sentence`
  (seeking help, repeat offending, deterring crime, transcribing,
  responsible for…): cụm gốc có trong câu mẫu ở dạng biến đổi, đã ghi nhận
  thay vì đổi nhãn thành expansion.
- Chưa chạy `node check.js`/preview vì pilot chưa ghi vào dữ liệu shared;
  kiểm tra UI thuộc bước áp dụng sau khi Owner duyệt format pilot.

## Scaling lên 1.618 findings

Quy mô toàn kho (đếm từ dữ liệu): 270 đề, 619 stance, 2.775 route,
15.994 slot mọi route, 8.148 slot primary route. Findings: P0 20, P1 883,
P2 715; theo file: lab-topics.js 540, 2025.json 491, 2026.json 429,
language-lab.js 146, handwriting.json 8.

Đơn vị công việc rút từ pilot (6 đề / 13 stance / 173 slot / 72 vocab):

1. **Stance/P0 trước**: 20 P0 đều là đảo lập trường/trả lời sai yêu cầu đề.
   Sửa theo stance như pilot (intro2–body–conclusion nhất quán), không sửa
   từng câu rời. Đây là phần không tự động hóa được.
2. **Primary route cho 619 stance** ≈ 8.148 slot theo format pilot
   (idea tách khỏi vi, words nguyên văn, structure theo slot). Câu dùng
   chung giữa các stance/route phải dedupe theo hash câu và kiểm tra tương
   thích lập trường trước khi lan truyền bản sửa — pilot cho thấy cùng một
   câu body xuất hiện ở stance đối lập với quy chiếu khác nhau.
3. **Alternative routes** (phần còn lại của 15.994 slot): chỉ sửa sau khi
   primary xong và có quy tắc route nào giữ/xóa; nhiều route là biến thể
   gần trùng, cần quyết định sản phẩm trước khi tốn công biên tập.
4. **Tab 2**: 12 mục/đề × 270 = 3.240 mục nếu giữ độ sâu pilot — lớn hơn
   nhiều so với 540 cặp topic hiện tại. Cần Owner chốt độ sâu: giữ 12/đề,
   hay 1 cặp topic đã sửa IPA/điều kiện + mục in-sentence rút từ words cue.
   IPA nên đi theo lexicon dùng chung (xem `pilot/README.md` của luồng IPA)
   thay vì tra từng cụm.
5. **language-lab.js (146 findings)** là sửa code dùng chung một lần
   (fallback pattern, linking prev=null, blanking cue, regex title), không
   nhân theo đề; làm riêng một batch và test UI 390/1440px.
6. **Nhịp batch đề xuất**: 10 đề/batch cùng task type, validator như pilot
   (words nguyên văn, idea≠vi, vocab đủ số, IPA sạch ký hiệu eSpeak) chạy
   trước khi báo cáo; lấy mẫu ngữ nghĩa độc lập mỗi batch trước khi gọi là
   xong. Không merge/deploy khi chưa có Owner duyệt riêng.
