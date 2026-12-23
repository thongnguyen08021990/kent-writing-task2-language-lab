# Language Lab fix — batch H: 2025 de106–de115 + guided handwriting 2026 de1

Schema pilot (`pilot/pilot-data.json`): mỗi đề tab1 (2 paraphrase + analysis + pitfalls), tab2 12 mục vocab IPA BrE + POS + nghĩa Việt + gần nghĩa kèm điều kiện thay thế + ví dụ song ngữ + `in_sentence`/`expansion` + URL Cambridge từng mục, mỗi stance primary route đầy đủ slot `en/vi/idea/words/title/structure`, tab3 theo slot, tab4 chuỗi lập luận. Chỉ ghi `fragments/batch-H.json` + file này; không sửa file shared, không merge/deploy.

## Phạm vi và số đếm

- 11 đề (2025 de106–de115 + guided 2026 de1), 20 stance, 262 slot primary/guided, 132 mục vocab (12/đề), 22 paraphrase (2/đề).
- 49/49 finding trong phạm vi được ghi `findings_coverage` (554–563 topic-card, 611–640, 642, 643, 673–677, 772, 773).
- Guided handwriting dùng lại bản pilot đã sửa (positive 13 slot, negative 15 slot theo thiết kế mẫu 6+6), cộng `extra_slot_patches` cho 2026.json de1 default (bỏ Overall, VI pen/brush, cue nguyên văn, expose stance positive).
- Alternative routes không viết lại toàn bộ theo pilot; chỉ finding chỉ đích danh alternative route được patch: 615 (de108 alt_s3) trong `extra_slot_patches`.
- Mẫu tương tự áp xuyên stance: `idea` trùng `vi` ở toàn bộ slot gốc → gist riêng mọi slot; cue cắt cụt/không nguyên văn/trùng lặp bị thay cue nguyên văn; mức độ largely/completely hiện rõ ở intro2 + conclusion; VI calque sửa theo nghĩa, không dịch từng chữ.

## Sửa chính theo đề

### de106 — Later parenthood (554, 611, 612)
Body 2 nay đủ hai vế society + family life (cha mẹ/ông bà lớn tuổi, smaller families, only child); conclusion khớp điểm đã triển khai, hết thêm hệ quả mới. `Faced with…` thay `By facing…`; IPA `later parenthood` /ˈleɪtə ˈpeərənthʊd/, alt danh từ `delayed parenthood`.

### de107 — Young people in large cities (555, 613, 614)
Intro1 giữ cities growing + problems growing, bỏ `serious` thêm vào; VI "nhà ở quá đắt so với thu nhập", "việc làm thiếu ổn định". Rent control → `well-designed rent stabilisation … without discouraging new building` (hedge + điều kiện); VI "hợp tác công–tư". Topic pair khớp wording thân bài.

### de108 — International relationships (556, 615, 616, 617, 642)
Ba stance phân biệt mức độ; bằng chứng phải so sánh (faster/more countries, lịch sử always mattered) chứ không chỉ chứng minh hợp tác tồn tại. Alternative alt_s3 patch: thể chế cần mutual trust, hết tự phá largely_agree. Cue nguyên văn toàn bộ. Thiếu completely_disagree ghi `stance_notes` là quyết định sản phẩm, không tự thêm.

### de109 — Elderly care (557, 618, 619)
Một nguyên nhân chính duy nhất (demanding working life; làm xa là biểu hiện cùng nguyên nhân, không lén nguyên nhân thứ hai). VI "thiếu chăm sóc", "không thể ở bên cha mẹ"; BrE `professional carers`; alt `care for older people` cùng loại danh từ.

### de110 — Outdoor space (558, 620, 621)
Mặt tích cực là lợi ích tự thân của thiếu outdoor space (bảo trì, nước tưới); lợi ích mật độ/nhà nhỏ gọn tách rõ ở b1s3, hết thay chủ thể phán xét. VI "phần lớn là một xu hướng tiêu cực"; cue `environmental footprints` đúng số; alt `open-air space` số ít.

### de111 — Work-life balance (559, 622, 623)
Hai nhóm problems (workload/kỳ vọng + overtime tài chính/caring/commute) và solutions khớp từng nhóm. VI "tuần làm việc dồn ca", "sắp xếp lịch phù hợp nhu cầu gia đình", "sức khỏe và đời sống của nhân viên". IPA balance /ˈbæləns/, and dạng yếu.

### de112 — Science education (560, 624, 625, 626)
Bốn stance phân biệt largely/completely ở intro2 + conclusion. Minh họa largely_disagree là cắt art post/lớp nhân văn đông (hại science-first), không còn ví dụ ủng hộ agree. VI "hệ thống giáo dục toàn diện", "công dân phát triển toàn diện"; teaching ≠ education.

### de113 — Prevention vs treatment (561, 627, 628, 629)
Intro1 giữ importance, bỏ funding priority và `some people argue` bịa; importance ≠ money được chứng minh bằng ví dụ programme rẻ/operation đắt. `evidence-based programmes` thay `well-supported`; conclusion largely_disagree có `largely prioritise`.

### de114 — University study (562, 630, 631)
Hai lý do (học tập tự chủ + khối lượng/đánh giá thưa/phản hồi muộn); solutions giữ cả schools và universities ở conclusion. VI thống nhất "học tập tự chủ (có hướng dẫn)", không phải "tự học". IPA demands /dɪˈmɑːndz/.

### de115 — Global food demand (563, 632, 633, 634)
Intro bỏ `rapid` và nhân hoá "the world is demanding". Minh họa WFP/FAO là biện pháp trữ ngũ cốc/tưới + kết quả tới thị trường, không chỉ nêu tổ chức tồn tại. Cue không trùng/cắt (`resilient global food system`, `global food demand`); IPA demand /dɪˈmɑːnd/.

### Guided 2026 de1 — Handwriting (635–640, 643, 673–677, 772, 773)
Positive Body 2 đủ 5 câu, lợi ích mở rộng ngoài teams; negative bỏ Overall ở Body 2, cue `fine motor skills`, intro2 nêu mainly negative; mọi slot có words/structure; VI pen = bút, brush = bút lông/cọ; IPA hand/handwriting /æ/. Extra patches áp cùng sửa cho 2026.json de1 default và yêu cầu expose stance positive khi merge.

## Kiểm tra tự động

Validator chạy trên `batch-H.json`: 11 đề, 20 stance, 262 slot, 132 vocab, 49 findings; mọi slot đủ en/vi/idea/words/title/structure, `idea` ≠ `vi`, mọi `words` cue nguyên văn trong `en`, tab3 khớp slot, tab4 không rỗng, IPA không chứa ɐ/ɛ, mọi vocab có URL Cambridge. Cảnh báo còn lại: 1 biến thể hình thái `transcribe`/`transcribing` trong guided (đã ghi nhận ở pilot). Chưa chạy preview/UI vì fragment chưa ghi vào dữ liệu shared; không merge/deploy khi chưa có Owner duyệt riêng.
