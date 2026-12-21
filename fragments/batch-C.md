# Language Lab fix — batch C: 2025 de31–de45

Schema pilot (`pilot/pilot-data.json`) mở rộng cho slot patches: mỗi đề có
tab 1 (2 paraphrase EN/VI + ghi chú giữ phạm vi, analysis, pitfalls), tab 2
12 mục vocab (IPA BrE, POS, nghĩa Việt, gần nghĩa + điều kiện thay thế, ví dụ
song ngữ, `in_sentence`/`expansion`, URL Cambridge từng mục), topic-card patch,
`slot_patches` (mỗi patch đủ `en/vi/idea/words/title/structure` + tab 3
`function/formula/example_en`), `tab4_chains` theo từng stance (primary route,
route đầu tiên nếu không có primary) và `tab4_route_sequences` cho mọi route
thân bài. Chỉ ghi `fragments/batch-C.json` + file này; không sửa file shared,
không merge/deploy.

## Phạm vi và số đếm

- 15 đề (de31–de45), 44 stance, 232 route thân bài, 180 mục vocab (12/đề),
  30 paraphrase (2/đề), 15 topic-card patch.
- Findings trong phạm vi: 78 (52 P1, 26 P2, 0 P0) theo
  `~/workspace/audit-language-lab/out/findings.csv`; `finding_coverage` trong
  JSON ánh xạ từng finding (ref 1–78 theo thứ tự lọc de31–de45) tới patch/tab
  xử lý: 78/78 có nơi xử lý.
- 103 định nghĩa slot patch, áp dụng tới 150 vị trí slot. Patch mặc định
  `scope=identical`: câu gốc giống hệt ở stance/route khác được sửa cùng lúc
  (mẫu tương tự xuyên stance/route). `scope=single` chỉ khi cùng câu đúng ở
  stance khác nhưng sai ở stance đích (vd câu nhượng bộ trong largely_agree
  giữ nguyên, bản trong largely_disagree/completely mới sửa) — lý do ghi trong
  từng patch.
- Quét tương tự toàn bộ 1.356 slot của 15 đề: intro1 dùng chung sai phạm vi
  (de32 sponsoring, de33 values/no longer, de35 unrealistic, de40
  invest/unnecessary expense), mức độ largely/completely thiếu ở
  intro2/conclusion, `firmly believe` trong stance largely, VI lệch mức độ
  (de32, de41, de42), VI `thành phố dọc` (de43, 12 vị trí → 0 sau patch),
  `vital role` (de44 → 0), `formal test` (de39 → 0), `juvenile` ở intro de37
  (→ 0). Sau khi áp patch vào bản sao dữ liệu và quét lại: mọi intro2/conclusion
  của stance largely/completely đều có dấu mức độ tương ứng.
- Slot không có finding/lỗi tương tự giữ nguyên dữ liệu gốc; fragment này
  không viết lại toàn bộ 1.356 slot. Hệ quả còn tồn ở slot chưa patch:
  `idea` trùng `vi`, `words` rỗng/không nguyên văn và `structure` nhãn chung
  vẫn còn ở dữ liệu gốc (đo trên phạm vi: idea=vi 1.355/1.356, words rỗng
  543, cue không nguyên văn 150/1.394) — cần batch chuẩn hóa riêng nếu Owner
  muốn áp chuẩn pilot cho mọi slot, không tự suy diễn trong fragment này.

## Sửa chính theo đề

- **de31** (causes/solutions): bỏ `alarming`, intro2 báo trước cả habitat
  destruction lẫn direct exploitation, conclusion bỏ international
  cooperation chưa triển khai, ví dụ Body 2 đổi sang tuần tra khu bảo tồn
  khớp cơ chế luật/khu bảo tồn. Topic card: extinction IPA + VI đủ "của các loài".
- **de32**: intro1 khôi phục use events to promote (không thu hẹp sponsoring)
  ở mọi stance; largely_disagree intro2/conclusion thêm largely; VI
  largely_agree khôi phục "phần lớn đồng ý"; ví dụ branding → ví dụ mất niềm
  tin (lan sang 3 vị trí giống hệt); completely_agree bỏ điều kiện when,
  conclusion bổ sung branding; completely_disagree bỏ nhượng bộ safeguards.
- **de33**: intro1 khôi phục ideas/not useful/younger generations;
  largely_disagree thay firmly bằng largely disagree ở intro + conclusion;
  VI b2s1 bỏ "có trách nhiệm" thêm vào; ví dụ ethical_work đổi sang giữ cam
  kết, VI plan around sửa thành phối hợp kế hoạch. Không có completely_agree:
  ghi nhận là quyết định sản phẩm, không tự thêm stance (tiền lệ pilot de53).
- **de34**: intro1 khôi phục in many countries/most common ở mọi stance;
  largely_agree thống nhất largely (EN/VI/conclusion); nhượng bộ
  largely_disagree bỏ "more effectively than prison" (bản largely_agree giữ);
  ví dụ Body 2 largely_disagree khớp bảo vệ cộng đồng; completely_agree/
  disagree conclusion bỏ thu hẹp; bỏ nhượng bộ rehabilitation trong
  completely_disagree.
- **de35**: intro1 khôi phục impossible + both culture/environment;
  largely_agree trả lời impossible to be fully responsible (intro +
  conclusion); largely_disagree thêm largely + định nghĩa responsibility ≠
  zero impact; ví dụ overcrowding thay ví dụ nhà ở; bỏ overclaim preserve
  traditions. Không có completely_agree: ghi nhận như de33.
- **de36**: intro1 bỏ in recent years, khôi phục news about the world;
  intro2 bỏ reduced media literacy không được triển khai; VI định kiến →
  niềm tin sẵn có.
- **de37**: intro1 bỏ juvenile offenders; agree khôi phục punished in the
  same way as adults (intro + conclusion, bỏ most severe cases); ví dụ Body 2
  khớp bảo vệ cộng đồng; disagree bỏ largely ở intro + Body 2 cho khớp nhãn.
- **de38**: intro1 khôi phục car or motorbike; largely_agree/completely_agree
  bảo vệ best way nói chung (bỏ among very young drivers); thân bài nhượng bộ
  largely_agree hết khẳng định biện pháp rộng cứu nhiều mạng hơn; Body 2
  completely_agree thay luận điểm dễ kiểm tra tuổi bằng cơ chế bảo vệ người
  khác; largely_disagree/completely_disagree bổ sung dấu mức độ ở conclusion.
- **de39**: intro1 bỏ formal; thân bài nhượng bộ largely_agree hết "instead
  of testing" (bản largely_disagree giữ); ví dụ đổi sang yêu cầu thi tạo
  luyện tập; completely_agree bỏ basic/accessible + điều kiện proportionate,
  title `evaluation` → `Cân trọng lượng`; conclusion bổ sung dấu mức độ.
- **de40**: intro1 khôi phục establish free libraries/waste of money/lý do
  Internet; integrated đưa tiêu chí khoảng trống tiếp cận lên intro và luận
  điểm cả hai thân bài, synthesis không còn đứng một mình cuối Body 2; hệ quả
  Body 1 view_a đổi sang chi phí cơ hội để ví dụ e-book khớp phía đối lập.
- **de41**: intro1 bỏ primarily phía entertainment ở mọi stance; Body 2
  view_a giữ lợi ích ở khung giải trí/quay lại (bản view_b/integrated giữ);
  VI view_b khôi phục firmly.
- **de42**: intro1 khôi phục anyone can create art; Body 2 view_a thay
  should have opportunities bằng mệnh đề khả năng; câu phân hóa gắn trực tiếp
  vào năng khiếu (lan sang 3 stance); VI khôi phục firmly/dedication.
- **de43**: VI thành phố dọc → đô thị phát triển theo chiều cao ở mọi vị trí;
  route alt sửa cơ chế trước hệ quả (khi áp dụng cần sắp slot cơ chế này
  trước slot hệ quả cũ trong route `g7_10_alt`); ví dụ ngoại ô thêm hedge
  some; conclusion bỏ điều kiện where land allows / infrastructure chưa cân.
- **de44**: intro1 khôi phục important + for some people; view_b trả lời
  nguyên mệnh đề nothing more than (intro, Body 2, conclusion), hệ quả tiền
  công trong view_b đổi về tiêu chí vai trò xã hội (bản giống hệt ở
  view_a/integrated là lập luận phía đối lập nên giữ); integrated bỏ chính
  sách hỗ trợ công, tổng hợp ở vai trò xã hội + giải trí.
- **de45**: view_b bỏ normally + public support (hết thành integrated) ở
  intro + conclusion; hedge overclaim transport decides who gets an education;
  topic card school transport = đưa đón học sinh, không phải việc đi tới trường.

## Kiểm tra

Validator chạy trong lúc dựng (không ghi file phụ vào fragments):

- JSON hợp lệ; 15 đề, tab2 đúng 12/đề, mọi mục vocab + topic card có URL
  Cambridge, IPA không chứa ký hiệu eSpeak ɐ/ɛ, mục `in_sentence` có term
  nguyên văn trong ví dụ.
- Mọi patch: `idea ≠ vi`, `words` không rỗng và nguyên văn trong `en` đã sửa,
  tab3 khớp en/structure, mọi vị trí `applies_to` tồn tại trong dữ liệu gốc,
  không hai patch mâu thuẫn tại cùng vị trí.
- Tab 4 phủ đủ 44 stance và đủ 232 route thân bài (đối chiếu tập route gốc).
- Finding coverage 78/78; quét lại sau patch như mục Phạm vi ở trên.
- Chưa chạy `node check.js`/preview vì fragment chưa ghi vào dữ liệu shared;
  kiểm tra UI thuộc bước áp dụng sau khi Owner duyệt.
