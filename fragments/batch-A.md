# Language Lab fix batch A — 2025 de1–de15

15 đề, 38 stance, 30 paraphrase (2/đề), 180 mục tab 2 (12/đề: 158
`in_sentence`, 22 `expansion`), 260 slot patches, phủ 149/149 findings trong
phạm vi (92 P1 + 57 P2, không P0; 13 topic-pair qua `topic_pair_correction`
+ tab 2; 136 finding tại slot đều có patch tại đúng key). Schema theo pilot:
tab 1 (2 paraphrase EN/VI + note giữ phạm vi, analysis, pitfalls), tab 2
(IPA BrE, POS, nghĩa Việt, gần nghĩa + điều kiện thay thế, ví dụ song ngữ,
`in_sentence`/`expansion`, URL Cambridge từng mục), `slot_patches` (key chuẩn
`2025/deX/stance/section/route/slot` + year/topic/stance/section/route/slot,
giữ nguyên ID, đủ `en/vi/idea/words/title/structure/function` + note lý do),
tab 4 `tab4_argument_chains` theo từng stance (chuỗi intro → body 1 → body 2 →
conclusion sau sửa). Band 6.5–7.5. Không sửa file shared nào; chỉ ghi
`fragments/batch-A.json` + file này.

Quy tắc patch: mọi slot có finding đều được vá; cùng một câu lỗi được vá ở
**mọi occurrence** qua mọi stance/route (kiểm chứng: 0 occurrence của câu bị
flag còn chưa vá); câu dùng chung nhưng khác vai lập luận được vá riêng theo
stance (22 patch stance-specific, 2 slot-specific); quét tương tự toàn phạm
vi vá thêm mọi cue `words` không nguyên văn (67 patch cue-only, còn lại 0 slot
cue lỗi) và các điểm sụp extent intro2/conclusion/topic sentence tương ứng.

## Sửa chính theo đề (findings, patches)

- **de1** (15, 15): bỏ `compulsory` ngoài đề ở integrated/view_b intro2 +
  conclusion; VI view_b bỏ "lợi ích đáng kể" thêm vào, integrated khôi phục
  "tôi ủng hộ", view_a khôi phục `firmly` và conclusion nói rõ môn học riêng;
  ví dụ so sánh báo thêm cơ chế kiểm chứng số liệu, cue nguyên văn; idea tách
  khỏi vi ở cả 6 slot quá tải. Pair: international news /ˌɪntəˈnæʃnəl njuːz/,
  global current affairs chỉ liên quan, không thay vị trí môn học.
- **de2** (12, 21): tách minh chứng hide-and-seek (hợp tác) khỏi skipping
  (phối hợp), `practising confidence` → `building confidence`, VI become
  familiar with + bỏ "luôn" thêm vào (kể cả câu adaptive practice tương tự);
  intro1 `often argued` → some people; largely_disagree nêu rõ extent,
  completely bỏ `on balance`. Pair: traditional /trəˈdɪʃnəl/, long-established
  chỉ tuổi đời.
- **de3** (16, 37): intro1 khôi phục skills/for practical work, bỏ some argue;
  `redirect funding away/redirected` → spend more on vocational than university
  ở intro2/conclusion/body topic mọi stance liên quan (completely_agree bỏ
  `nevertheless` vô căn cứ), completely_disagree conclusion không còn cửa chi
  thêm có điều kiện; học nghề điện sáu tháng → vài năm có giám sát; VI afford;
  `compared to four-year` → than lengthy; `They` → Universities. Pair:
  vocational /vəʊˈkeɪʃnəl ˈtreɪnɪŋ/, job-specific hẹp hơn.
- **de4** (9, 25): intro1 khôi phục advertise themselves, bỏ benefits>drawbacks;
  ví dụ branding đứt mạch → ép endorse mất niềm tin; VI visibility; view_b
  conclusion nêu disadvantages outweigh, view_a nêu outweighs risks (không đọc
  thành integrated), VI firmly/quyền sở hữu lập trường tích hợp. Pair:
  financial backing /faɪˈnænʃl ˈbækɪŋ fə spɔːt/, backing mất quyền quảng bá.
- **de5** (6, 6): intro1 giữ people/household goods + ví dụ đề; phone →
  washing machine/fridge; availability → buying a wider range, largely
  positive khớp intro/body2/conclusion; b2s3 retitle Cơ chế. Pair: domestic
  products bị loại (mơ hồ hàng trong nước), alt goods for the home.
- **de6** (5, 8): bỏ rapid/pressing; body1 primary nêu rõ nguyên nhân thứ hai
  (bao bì không tái chế được), intro2/conclusion báo trước hai nguyên nhân +
  hai giải pháp; hệ quả đại dương có cơ chế/hedge; kitchen door → at home.
  Pair: domestic rubbish bị loại, alt waste from homes.
- **de7** (6, 10): bỏ equal consideration/growth/output/GDP, thống nhất
  economic progress ở intro/body/conclusion; cue intro2/conclusion nguyên văn;
  bỏ community well-being chưa triển khai; nurses → technicians ở technical
  college. Pair: national success /ˈnæʃnəl səkˈses/, achievements là thành tựu
  cụ thể.
- **de8** (14, 15): intro1 giữ more time studying than physical activities;
  phân biệt extent: largely_disagree = không học nhiều hơn thường xuyên, ngoại
  lệ tăng nhẹ tạm thời trước thi (intro2/body topic mọi route/conclusion),
  completely_disagree = vận động at least equal, often more; sửa relative
  clause movement skills; study habits thêm cơ chế checking evidence/solving
  problems. Pair: physical activity /ˈfɪzɪkl ækˈtɪvəti/, exercise hẹp hơn,
  bodily exercise bị loại.
- **de9** (14, 17): intro1 khôi phục all/as little as possible; largely_agree
  = gần như toàn bộ, ngoại lệ khí hậu hẹp (intro2/body1 nhượng bộ/conclusion),
  largely_disagree = nhập khẩu đáng kể thường xuyên (local → domestic); ví dụ
  gián đoạn vận tải đảo đúng chiều duy trì lương thực thiết yếu; lack the
  climate → unsuitable climates. Pair: locally ≠ domestically.
- **de10** (11, 27): intro1 khôi phục tiền đề + in addition, bỏ widely;
  hospitals không còn strawman thay thế (môn bổ sung không chiếm clinical
  training); compulsory electives → unrelated additional courses; VI advanced
  research skills; hệ quả funding/partnerships → kỹ năng sinh viên; largely
  nêu rõ extent, completely conclusion restate encourage. Pair: curriculum
  /kəˈrɪkjələm/ là cấu trúc chương trình, không phải range of subjects.
- **de11** (8, 12): intro1 some people/keep all/state; high taxation vá riêng
  theo stance (agree: any compulsory tax/quyền sở hữu; disagree: nhượng bộ
  thuế suất công bằng, không bãi bỏ); some argue → khẳng định của người viết ở
  agree, quan điểm đối lập có giới hạn ở disagree; playground → dịch vụ địa
  phương tự nguyện kèm giới hạn quốc phòng/y tế toàn dân; conclusion disagree
  bỏ nhượng bộ mới. Pair (không finding): earnings hẹp hơn income.
- **de12** (14, 27): some advertising → main commercial purpose ở largely_agree
  body topic mọi route, nhượng bộ giới hạn ở largely_disagree; intro2 đặt lại
  often sau main purpose, VI khớp EN; cue firmly believe sao chép → cue nguyên
  văn; completely giữ mainly ở body topic + conclusion; smartphone thêm
  advertisements + marker. Pair: increase sales động từ /ɪnˈkriːs seɪlz/.
- **de13** (12, 20): intro1 khôi phục towns and cities; phân biệt largely:
  agree chi ngay trong capped share song song ngân sách thiết yếu (intro2/
  body1/conclusion), disagree defer đến khi thiết yếu đủ; mental well-being →
  mood/attachment; Paris/Florence → council-funded mural; completely bỏ
  can/when/when-unmet làm yếu extent. Pair (không finding): public art
  /ˈpʌblɪk ɑːt/, art in public spaces hẹp vị trí.
- **de14** (4, 11): food security/clearly → access to fresh food, bỏ clearly ở
  intro2/body topic/conclusion; ví dụ paths/seating (chuyển đổi một phần) →
  chia sẻ dụng cụ/thu hoạch ở vườn đã chuyển đổi; green space open for general
  public use. Pair: community /kəˈmjuːnəti/, shared neighbourhood thêm nghĩa.
- **de15** (3, 9): safer environment giới hạn for some children ở intro2/body
  topic/conclusion, bỏ clearly; ví dụ music practice → trẻ bị bắt nạt học bình
  tĩnh + tốc độ cá nhân hóa. Pair: home education /ˌedʒʊˈkeɪʃn/ rộng hơn home
  schooling.

## Kiểm tra tự động

- JSON parse được; 15 đề × (2 paraphrase, 12 vocab), 38 stance có tab 4.
- 260 patch: key không trùng, đủ en/vi/idea/words/title/structure/function,
  mọi `words` cue nguyên văn trong `en` đã vá, `idea` ≠ `vi` ở mọi patch.
- Findings 149/149 phủ (13 topic-pair + 136 slot); 0 occurrence của câu bị
  flag còn chưa vá; 0 slot còn cue `words` không nguyên văn trong de1–de15.
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; mọi vocab có URL Cambridge, ví dụ chứa
  term nguyên văn, `in_sentence` đối chiếu có trong corpus/patch.

## Giới hạn còn lại (ngoài phạm vi patch)

- Slot không lỗi giữ nguyên dữ liệu gốc: `idea` = `vi`, `structure` mô tả
  chung theo title và `words` rỗng vẫn còn ở các slot đó — đây là lớp overlay
  hệ thống (TAB-LOGIC-SPEC), không vá hàng loạt trong batch này; mọi slot đã
  vá đều có idea/structure/words riêng.
- IPA cụm ghép từ headword Cambridge/Oxford BrE; URL trỏ headword chính của
  cụm khi cụm không phải mục từ riêng. Chưa chạy preview/UI (fragment chưa ghi
  vào dữ liệu shared); cần mẫu semantic độc lập trước merge như các bank trước.
