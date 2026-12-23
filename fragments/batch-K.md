# Language Lab fix — batch K: 2026 de41–de60

Branch: `fix/language-lab-academic-v2`. Chỉ tạo `fragments/batch-K.json`
và file này; không sửa file shared nào (`2025.json`, `2026.json`,
`handwriting.json`, `lab-topics.js`, `language-lab.js`, `index.html`
giữ nguyên), không merge/deploy.

Phạm vi: 20 đề 2026 de41–de60, 40 stance, mỗi stance đủ **primary route**
(intro1, intro2, body1, body2, conclusion — 13 slot/stance, tổng 520 slot)
theo đúng pilot schema (`pilot/pilot-data.json`): mỗi slot có
`en / vi / idea / words / title / structure`; `idea` là gist tiếng Việt
ngắn, khác `vi`; `words` là cue nguyên văn trong `en`. Alternative routes
chưa sửa trong batch này. Không tự thêm stance ngoài dữ liệu gốc
(vd de60 chỉ có `largely_disagree`, de49/de53 chỉ hai stance largely).

Mỗi đề có đủ 4 tab:

- **Tab 1 Diễn đạt lại**: 2 paraphrase (EN/VI + ghi chú giữ phạm vi),
  phân tích yêu cầu đề, bẫy thường gặp.
- **Tab 2 Từ vựng**: 12 mục/đề (240 mục), IPA BrE, POS, nghĩa Việt,
  gần nghĩa + điều kiện thay thế, ví dụ song ngữ, phân biệt
  `in_sentence` (203 mục, cụm có nguyên văn trong câu mẫu của primary
  route) với `expansion` (37 mục), URL Cambridge cho từng mục.
- **Tab 3 Cấu trúc câu**: theo từng slot — chức năng (`function` = title)
  + công thức (`formula` = structure của slot đó).
- **Tab 4 Liên kết lập luận**: chuỗi Body 1, chuỗi Body 2, liên kết hai
  body theo lập trường, và câu khép kết bài, theo từng stance.

## Điểm sửa đáng chú ý

- **de50 + de59 (P0 audit)**: Body 1 viết "Supporters of this view…"
  trong khi đó là phía đối lập (view_a_stronger) hoặc phía thứ nhất
  (integrated) — nay ghi rõ `the opposing view` / `the first view` ở cả
  ba stance của hai đề, hết quy chiếu mơ hồ.
- **de44**: intro1 gốc thêm "completely uninfluenced" làm khẳng định
  mạnh hơn đề ("not influenced"); đã bỏ `completely`.
- **de46**: intro1 gốc bỏ "many people" thành khẳng định phổ quát;
  khôi phục "Many people, it is argued, would rather remain unemployed
  than do a job they do not enjoy" + VI tương ứng.
- **de49/de50**: intro1 khôi phục cả hai tính chất `dangerous or
  extreme` (gốc chỉ còn extreme), giữ ví dụ skydiving/rock climbing.
- **de56**: VI intro1 gốc dịch "most" thành "nhiều hơn"; sửa thành
  "phần lớn kinh phí…", và cả bốn stance giữ đúng ngưỡng đa số
  (largely_agree theo quy tắc so sánh chi phí thiếu hụt, completely_*
  không tự mâu thuẫn ở kết bài).
- **Hai phần (de41, de42, de43, de47, de48, de52, de55)**: intro2,
  hai body và conclusion trả lời đủ cả hai vế (nguyên nhân + đánh giá,
  bất lợi + giải pháp chính phủ, tầm quan trọng + tính chất của
  ambition); de52/de54 giữ phán quyết outweigh rõ ràng kèm điều kiện.
- **Discuss both views (de45, de50, de58, de59)**: hai body hai phía,
  ý kiến riêng ở intro2/conclusion; integrated phân vai theo điều kiện
  (quy mô thư viện theo nhu cầu, cấm khi rủi ro không giảm được, số cho
  tra cứu/in cho đọc sâu, robot kèm giám sát và hỗ trợ chuyển việc).
- **de60**: trả lời cả hai mệnh đề — nhượng bộ tuyệt chủng tự nhiên
  nhưng bác bỏ "no reason", nhấn tốc độ do con người và tính khả thi
  của quần thể tự duy trì, không hứa bảo vệ mọi loài vô hạn.

## Kiểm tra tự động trên batch-K.json

- 20 đề, 40 stance, 520 slot, 240 mục từ vựng (12/đề), 40 paraphrase
  (2/đề), tab3 đủ 13 mục/stance.
- Mọi `words` cue xuất hiện nguyên văn trong `en` của slot (0 cue lỗi;
  cue gốc dạng nguyên thể đã đổi sang dạng biến đổi thật trong câu, vd
  `reach the customer` → `reaches the customer`); không slot nào thiếu
  en/vi/idea/words/title/structure; `idea` ≠ `vi` ở mọi slot
  (gốc: 519/520 slot idea trùng vi).
- IPA không chứa ký hiệu eSpeak ɐ/ɛ; mọi mục từ vựng có URL Cambridge.
- 11 mục từ vựng có ví dụ chứa dạng biến đổi hình thái của term
  (vd `public library` → "public libraries", `convert into` →
  "converted into", `laboratory` → "laboratories") thay vì nguyên văn;
  đã ghi nhận tại đây thay vì đổi nhãn.
- Chưa chạy `node check.js`/preview vì batch chưa ghi vào dữ liệu
  shared; kiểm tra UI và lấy mẫu ngữ nghĩa độc lập thuộc bước áp dụng
  sau khi Owner duyệt. IPA là BrE biên tập kèm URL đầu mục Cambridge,
  chưa đối chiếu trực tiếp từng chuỗi trên trang từ điển trong batch này.
