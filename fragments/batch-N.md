# Language Lab batch N — 2026 de101–de120

Sản phẩm: `fragments/batch-N.json` theo đúng pilot schema
(`pilot/pilot-data.json`): `meta + prompts[]`, mỗi đề đủ Tab 1
Diễn đạt lại (2 paraphrase EN/VI + ghi chú phạm vi, phân tích, bẫy),
Tab 2 Từ vựng (12 mục/đề: IPA BrE, POS, nghĩa Việt, gần nghĩa +
điều kiện thay thế, ví dụ song ngữ, `in_sentence`/`expansion`, URL
Cambridge), mỗi stance đủ primary route 13 slot
(intro1, intro2, body1×5, body2×5, conclusion) với
`en/vi/idea/words/title/structure`, Tab 3 theo từng slot
(function/formula/example) và Tab 4 chuỗi lập luận.
Không sửa file shared nào; không merge/deploy.

Phạm vi đếm được: 20 đề, 41 stance, 533 slot, 240 mục từ vựng,
40 paraphrase. `de120` lấy nguyên bản pilot đã sửa (full cost giữ
xuyên intro→body→conclusion, không lùi thành fair share).

## Sửa chính theo findings/audit của batch

- **de101** causes+solutions: intro1 nêu đủ hai câu hỏi; VI b1s2/b2s2/
  conclusion viết lại khớp EN (bỏ vé liên thông/trợ cấp có mục tiêu
  không có trong EN); cue cắt mảnh `share the running` bỏ.
- **de102** bỏ attribution "It is often argued", giữ banned = cấm hẳn;
  VI intro2/b2/conclusion khớp EN; cue `reject a blanket/ban pressure`
  thay bằng cụm nguyên văn. Chỉ có stance largely_disagree trong dữ
  liệu gốc — chưa có route đồng ý lệnh cấm, ghi nhận thay vì tự thêm.
- **de103** giữ phân biệt main benefit (view A) vs main interest
  (view B); "Supporters of this view" thay bằng gọi tên quan điểm
  môi trường/kinh doanh ở mọi stance.
- **de104** view A bảo vệ chi nhiều hơn cho elite trực tiếp (bỏ điều
  kiện public provision adequate rồi bỏ ở kết bài); view B phần lớn
  hơn cho ordinary; integrated phân bổ theo rào cản, không mặc định
  một phía nhận phần lớn hơn. Topic pair không thu hẹp sports
  facilities thành exercise facilities.
- **de105** mainly negative phán xu hướng nói chung, bỏ điều kiện
  when driven by insecurity; VI khớp EN. Chỉ có route negative
  (default) — thiếu route positive trong dữ liệu gốc.
- **de106** hai stance khác nhau ở gánh nặng chứng minh: largely_agree
  mặc định hoàn trả trừ chuyển giao tự nguyện có hồ sơ;
  largely_disagree không mặc định theo xuất xứ, chỉ trả khi chứng
  minh lấy không đồng thuận. Bỏ mệnh đề dựng sẵn "automatic return
  of every object" mà cả hai cùng phản đối.
- **de107** positive bảo vệ chính việc sống không tiếp xúc trực tiếp
  là mainly positive, không đổi thành option/ability; face-to-face
  phân biệt physical contact (hiện diện, không phải chạm).
- **de108** largely_disagree so sánh hiệu quả tổng thể, không thu hẹp
  serious current threats; completely_agree bỏ giáo dục trong tù làm
  bằng chứng, thay bằng giáo dục/đào tạo nghề trong cộng đồng;
  largely_agree bỏ "firmly believe" quá mức largely.
- **de109** advantages outweigh vô điều kiện, bỏ "provided
  public-interest research remains protected"; giữ pay for + conduct
  và rather than governments; VI khớp EN.
- **de110** key `default` giữ nguyên để tích hợp nhưng label ghi rõ
  Positive; cue thuật toán nguyên văn, không thay social media bằng
  social networking platforms sai ngữ pháp; VI bỏ "chưa từng có".
- **de111** view B đặt trách nhiệm chính lên cá nhân vì nhu cầu đi
  lại/tiêu dùng/giao hàng tạo khí thải, không chỉ nơi lựa chọn sạch
  đã sẵn có; gọi tên quan điểm chính phủ/cá nhân; vehicle emissions
  không đổi thành exhaust fumes.
- **de112** why + problems đủ hai vế; VI b2 viết lại khớp EN (bỏ văn
  hóa vứt bỏ/khai thác tài nguyên/thiết bị điện tử thêm vào).
- **de113** largely_agree bảo vệ di dời large companies, factories
  and employees về countryside giải quyết phần lớn áp lực, không thu
  hẹp suitable employers/some workers với điều kiện lý tưởng; bỏ
  Whether-debate chép đề.
- **de114** công bằng chốt một nguyên tắc: quy tắc nhất quán + dịch
  vụ thiết yếu theo nhu cầu (bỏ need or merit); sửa collocation
  economic opportunities are applied fairly.
- **de115** mainly positive vô điều kiện với cả hai căn cứ sinh kế +
  hiểu biết (bỏ when/or/provided); international travel không đổi
  overseas (loại biên giới đất liền). Chỉ có route positive
  (default) — thiếu route negative.
- **de116** superlative được xếp hạng thật: largely_agree giúp người
  là quan trọng nhất, largely_disagree an toàn/tự do/người phụ thuộc
  quan trọng hơn; bỏ once commitments are secure / in every situation.
- **de117** best way được so sánh với biện pháp khác ở cả bốn stance;
  giữ cars or motorbikes ở intro1/intro2/conclusion; largely_agree
  bỏ best first safeguard/điều kiện licensing; completely_disagree
  b1s1 có lý do (nguy cơ mọi tuổi, tuổi không đo kinh nghiệm).
- **de118** view A horizontal / view B vertical / integrated hỗn hợp
  phân biệt rõ, A/B không điều kiện hóa where land/infrastructure
  allows; VI b2s1 view B bỏ "Tuy nhiên" không có trong EN; cue
  low-rise layouts offer more cắt mảnh đã thay.
- **de119** negative/positive phán quy mô mega-city hơn 20 triệu dân
  nói chung, bỏ điều kiện housing/transport keep pace ở cả hai;
  giữ ngưỡng 20 triệu, không đổi very large cities.
- **de120** bản pilot: full cost ≠ tuition/course fees, rather than
  society dịch "chứ không phải cho xã hội", IPA university/tuition BrE.

## Kiểm tra tự động trên batch-N.json

- 20 đề / 41 stance / 533 slot / 240 vocab (12/đề) / 40 paraphrase.
- Mọi slot đủ en/vi/idea/words/title/structure; `idea` ≠ `vi` ở mọi
  slot; cả hai `words` cue xuất hiện nguyên văn trong `en`.
- Tab 3 đủ 13 mục/stance khớp slot; Tab 4 có chuỗi cho mọi stance.
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; mọi mục vocab có URL Cambridge
  (headword của cụm; IPA cụm ghép theo thành phần BrE).
- Schema keys khớp pilot-data.json ở cấp prompt/stance/slot/vocab/meta.
- Chưa chạy `node check.js`/preview vì fragment chưa ghi vào dữ liệu
  shared; kiểm tra UI thuộc bước áp dụng sau khi Owner duyệt.

## Còn mở / quyết định sản phẩm

- Alternative routes chưa sửa (ngoài primary route), như pilot.
- Stance còn thiếu trong dữ liệu gốc: de102 agree (cấm thi đấu),
  de105 positive, de115 negative — thêm stance là quyết định sản
  phẩm, không tự thêm trong batch này.
- de110 key `default` = positive: đổi key thành `positive` cần quyết
  định tích hợp để không vỡ lựa chọn đã lưu.
- Cần lấy mẫu ngữ nghĩa độc lập trước khi gọi batch là xong/merge;
  không merge/deploy khi chưa có Owner duyệt riêng.
