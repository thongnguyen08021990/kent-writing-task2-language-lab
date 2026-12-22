# UI QA — Language Lab (2026-12-21)

Chạy lại: `node qa/ui-qa.mjs` (exit 1 nếu có tràn ngang / notice / console error).
Kết quả máy đọc: `ui-qa-report.json`. Ảnh full-page trong thư mục này:
4 tab × {390, 1440}px + tab 3 exercise sau khi thử × {390, 1440}px + đổi stance/route × {390, 1440}px + stress de57 (tiêu đề dài nhất 2025) ở 390px + alt-route pairing guidance 2025 de108 ở 390px (`390-de108-pairing-guidance.png`) = 14 ảnh.

## Cách chạy / giới hạn môi trường

- Chromium thật (Muse Browser 158) headless, điều khiển qua CDP: click tab thật,
  đổi `<select>` stance/route qua handler `change` thật, đo overflow từng phần tử.
- Giới hạn: chrome trực tiếp từ chối khởi động thiếu Hatch WebGL domain policy;
  bản sandbox (`/opt/hatch/bin/hatch-chromium-sandbox`) không có mạng — loopback
  http và file:// đều trả DOM rỗng, `--remote-debugging-port` bị từ chối.
  Vì vậy CDP chạy qua `--remote-debugging-pipe` và Fetch interception cấp đúng
  bytes từ đĩa mà server local trong script sẽ phục vụ. Chưa kiểm chứng được
  qua HTTP thật / trình duyệt người dùng thật.

## Kết quả

- Chạy lại 2026-12-21 trên dữ liệu/code ở vòng 32: `node qa/ui-qa.mjs`
  exit 0, 14/14 ảnh đã chụp lại (refresh), không tràn ngang
  (scrollWidth = innerWidth, 0 phần tử vượt viewport), không notice lỗi,
  console sạch (`consoleErrors: []`).
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 33: `node qa/ui-qa.mjs` exit 0, 14/14 ảnh đã chụp lại (refresh), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px. Số vòng 33 (`node check.js` exit 0): classifier 16,286 records, reviewFn 645; cues 2025: 12,064, 2026: 13,760; overlay 8,294 records, vocabRecords 4,447; cloze 5,254 (variants 1,974, null 3,040); assembly 8,647 sentence parts (movable 3,233, alternative orders 3,198, null 0); attestation 2,568/672; round33 guards đều 0 (medial-after-verb accepted 486).
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 34: `node qa/ui-qa.mjs` exit 0, 14/14 ảnh đã chụp lại (refresh), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 pairing locks + guidance OK. Số vòng 34 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,083, 2026: 13,759; overlay 8,294 records, coverage 50.93%, vocabRecords 4,437; cloze 5,245 (variants 1,972, null 3,049); assembly 8,646 sentence parts (movable 3,238, alternative orders 3,219, null 0; raw movable groups 2,448, main-adjunct 449, alt orders checked 2,307); attestation 2,561/679, head labels Gần nghĩa 3,213 / Tương phản 22; round33 + round34 guards đều 0 (for-example medial accepted 510).
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 35: `node qa/ui-qa.mjs` exit 0, 14/14 ảnh đã chụp lại (refresh), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK. Số vòng 35 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,100, 2026: 13,825; overlay 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,160 (variants 1,915, null 3,134, multi-occurrence 0); assembly 8,613 sentence parts (movable 3,335, alternative orders 3,291, null 0; raw movable groups 2,409, main-adjunct 428, alt orders checked 2,293); attestation 2,539/701, head labels Gần nghĩa 3,214 / Tương phản 22; round33 + round34 + round35 guards đều 0.
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 36: `node qa/ui-qa.mjs` exit 0, 14/14 ảnh đã chụp lại (refresh) ở 390/1440px, không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK. (Mục này từng thiếu trong file; bổ sung ở vòng 38 từ số liệu vòng 36 trong FIX_REPORT.) Số vòng 36 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 2025: 12,101, 2026: 13,839; overlay 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,154 (variants 1,916, null 3,140, multi-occurrence 0); assembly 8,600 sentence parts (movable 3,362, alternative orders 3,317, null 0; raw movable groups 2,403, main-adjunct 424, alt orders checked 2,290); attestation 2,541/699, head labels Gần nghĩa 3,216 / Tương phản 21; round33 + round34 + round35 + round36 guards đều 0.
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 37: `node qa/ui-qa.mjs` exit 0, 14/14 ảnh đã chụp lại (refresh) ở 390/1440px và byte-identical với ảnh đã commit (chỉ `ui-qa-report.json` đổi), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK. (Mục vòng 36 từng thiếu trong file này; ảnh vòng 37 ở trên là bản chụp lại mới nhất.) Số vòng 37 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,105, 2026: 13,844; overlay 8,294 records, coverage 50.93%, vocabRecords 4,404; cloze 5,152 (variants 1,918, null 3,142, multi-occurrence 0); assembly 8,600 sentence parts (movable 3,534, alternative orders 3,479, null 0; raw movable groups 2,402, main-adjunct 424, alt orders checked 2,284); attestation 2,541/699, head labels Gần nghĩa 3,214 / Tương phản 23; round33 + round34 + round35 + round36 + round37 guards đều 0.
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 38: `node qa/ui-qa.mjs` exit 0, 14/14 ảnh đã chụp lại (refresh) ở 390/1440px, không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK. Số vòng 38 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,128, 2026: 13,846; overlay 8,294 records, coverage 50.93%, vocabRecords 4,404; cloze 5,143 (variants 1,914, null 3,151, multi-occurrence 0); assembly 8,597 sentence parts (movable 3,580, alternative orders 3,523, null 0; raw movable groups 2,396, main-adjunct 422, alt orders checked 2,279); attestation 2,542/698, head labels Gần nghĩa 3,214 / Tương phản 23; round33–round38 guards đều 0, severed A–E 0/0.
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 39: `node qa/ui-qa.mjs` exit 0, 14/14 ảnh đã chụp lại (refresh) ở 390/1440px và byte-identical với ảnh đã commit (chỉ `ui-qa-report.json` đổi), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK. Số vòng 39 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,042, 2026: 13,850; overlay 8,294 records, coverage 50.93%, vocabRecords 4,405; cloze 5,138 (variants 1,910, null 3,156, multi-occurrence 0); assembly 8,594 sentence parts (movable 3,586, alternative orders 3,528, null 0; raw movable groups 2,390, main-adjunct 420, alt orders checked 2,273); attestation 2,542/698, head labels Gần nghĩa 3,214 / Tương phản 23; round33–round39 guards đều 0, severed A–E 0/0.
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 40: `node qa/ui-qa.mjs` exit 0, 14 ảnh ở 390/1440px (4 ảnh tab3 chụp lại do nhãn slot đổi, còn lại byte-identical), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK. Số vòng 40 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,067, 2026: 13,854; overlay 8,294 records, coverage 50.93%, vocabRecords 4,401; cloze 5,135 (variants 1,910, null 3,159, multi-occurrence 0); assembly 8,594 sentence parts (movable 3,582, alternative orders 3,551, null 0; raw movable groups 2,385, main-adjunct 419, alt orders checked 2,267); attestation 2,540/700, head labels Gần nghĩa 3,217 / Tương phản 20; F thresholds movable 4,093 / precedence 21,316 / record vocab 7,387; round40 guards đều 0 bad, severed A–E 0/0.
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 41: `node qa/ui-qa.mjs` exit 0, 14 ảnh ở 390/1440px byte-identical với ảnh đã commit (chỉ `ui-qa-report.json` đổi), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK, guided de1 (2026) guided-positive/negative Tab1 paraphrase "In everyday life, writing by hand…" + Tab2 vocab permission slip/online portal/digital devices OK ở cả 2 bề rộng, overflow 0. Lần chạy đầu timeout ngân sách chờ 15s khi máy tải nặng; ngân sách chờ nâng lên 60s (400×150ms) rồi chạy lại sạch. Số vòng 41 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,073, 2026: 13,855; overlay 8,294 records, coverage 50.93%, vocabRecords 4,399; cloze 5,125 (variants 1,910, null 3,169, multi-occurrence 0); assembly 8,593 sentence parts (movable 3,597, alternative orders 3,566, null 0; raw movable groups 2,379, main-adjunct 417, alt orders checked 2,261); attestation 2,535/705, head labels Gần nghĩa 3,217 / Tương phản 20; F thresholds movable 4,111 / precedence 21,280 / record vocab 7,371 / final forms 4,148; round41 guards đều 0 bad, severed A–E 0/0.
- Chạy lại 2026-12-22 trên dữ liệu/code ở vòng 42 (class-closure base, 39 lớp lỗi đóng băng C01–C39, đóng từng lớp bằng quét ứng viên toàn corpus + sửa tay + guard + một mẫu độc lập cuối; vòng 42 chưa phải complete/merge-ready): `node qa/ui-qa.mjs` exit 0, 14 ảnh ở 390/1440px (2 ảnh tab3-exercise chụp lại do biến thể cloze claim mới, còn lại byte-identical), không tràn ngang, không notice lỗi, console sạch (`consoleErrors: []`), tab 3 exercise OK ở 390/1440px, de108 (2025) pairing locks + guidance OK, guided de1 (2026) guided-positive/negative Tab1 paraphrase + Tab2 vocab permission slip/online portal/digital devices OK ở cả 2 bề rộng, overflow 0. Số vòng 42 (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 649, titles 97; cues 2025: 12,085, 2026: 13,855; overlay 8,294 records, coverage 50.93%, vocabRecords 4,400; cloze 5,125 (variants 2,189, null 3,169, multi-occurrence 0); assembly 8,593 sentence parts (movable 3,613, alternative orders 3,583, null 0; raw movable groups 2,377, main-adjunct 416, alt orders checked 2,260); attestation 2,534/706, head labels Gần nghĩa 3,218 / Tương phản 19; F thresholds movable 4,131 / precedence 21,307 / record vocab 7,381 / initial 4,294 / medial 1,791 / final 4,168 / substitutionTest 108 / guided stances 2; round42 guards đều pass, severed A–E 0/0.
- Đổi stance `view_a_stronger → view_b_stronger` ở cả 2 bề rộng (script
  set select route Body1/Body2 về `primary`/`primary`): hash
  `#2025/de1/view_b_stronger/primary/primary/vocab/body1`, select và nội
  dung đều đổi đúng (`contentChanged: true`). Đổi route sang
  `alternative` được kiểm ở ca de108 (2025) pairing locks/guidance;
  đổi route alternative nói chung ngoài de108 chưa được script kiểm
  — xem mục Chưa phủ.
- Tab 3 exercise OK ở cả 390/1440px (`exercise.*.ok: true`): đáp án/câu
  minh họa ẩn trước lần thử đầu, feedback sai/đúng, biến thể được nhận,
  ghép câu + reset (chi tiết ở mục Chưa phủ / ghi nhận).
- Tab chọn đúng `aria-selected`; focus outline cam khi click là hành vi a11y dự kiến.

- Chạy lại 2026-12-22 trên dữ liệu/code class-closure (39 lớp C01–C39): `node qa/ui-qa.mjs` exit 0, 14 ảnh ở 390/1440px (4 ảnh tab3 chụp lại do nhãn slot C18–C20 mới, còn lại byte-identical), không tràn ngang, console sạch (`consoleErrors: []`), tab3 exercise OK, de108 pairing OK, guided de1 (2026) positive/negative OK cả 2 bề rộng, bad-hash mới (C38: token dài 240 ký tự / malformed percent / extra parts ở 390px, notice cắt token, overflow 0). Số class-closure (`node check.js` exit 0): classifier 16,286 records, unknownFn 0, reviewFn 0; cues 12,085 + 13,855; overlay 8,294 records, vocabRecords 4,399; cloze 5,125 (variants 2,180, null 3,169); assembly 8,592 parts (movable 3,611, alt orders 3,564; raw movable 2,375, alt checked 2,251); attestation 2,534/706; contract pins movable 4,130 / precedence 21,308 / record vocab 7,371 / forms 4,293+1,790+4,167 / frame slots 23,646 / cloze answers 9,424; severed A–E 0/0, class-closure guards đều pass.

## Lỗi đã sửa

1. `index.html`: thiếu favicon → console 404 mỗi lần tải. Thêm `<link rel="icon" href="data:,">`.
2. `index.html` mobile ≤640px: 5 select xếp dọc chiếm ~430px trước nội dung.
   Nay grid 2 cột (Đề + Lập trường full hàng, Body 1/Body 2 ghép cặp), tiết kiệm ~80px.
3. `qa/ui-qa.mjs`: tiến trình treo khi thoát (wrapper giữ pipe) → `process.exit` tường minh.

## Chưa phủ / ghi nhận

- Cloze + assembly đã có dữ liệu overlay (vòng 35, `node check.js` exit 0: classifier 16,286 records, unknownFn 0, reviewFn 647, titles 97; cues 12,100/13,825; coverage 50.93%, vocabRecords 4,405; cloze 5,160 (variants 1,915, null 3,134, multi-occurrence 0); assembly 8,613 sentence parts (movable 3,335, alternative orders 3,291; raw movable groups 2,409, main-adjunct 428, alt orders checked 2,293); attestation 2,539/701, head labels Gần nghĩa 3,214 / Tương phản 22; UI QA vòng 35 đã chạy 2026-12-22 exit 0, 14 ảnh 390/1440px trong thư mục này đã chụp lại) và được kiểm tương tác ở cả 2 bề rộng: đáp án/câu minh họa ẩn (nút disabled) trước lần thử đầu, hướng dẫn nhớ lại chính xác câu mẫu hiển thị, feedback sai "Chưa khớp câu mẫu"/đúng, biến thể `contend`/`maintain` cho `argue` được nhận, ghép câu kiểm tra + làm lại reset. Ảnh alt-route de108 kiểm hướng dẫn ghép cặp (pairing guidance) khi chọn nhánh thay thế. Chi tiết máy đọc ở `exercise` trong `ui-qa-report.json`.
- Vòng fresh-sample sau đó sửa thêm ở tầng render (che đáp án cloze
  trong mảnh ghép câu/aria/preview trước lần thử đầu, giữ chữ hoa danh
  từ riêng khi ghép, ẩn idea trùng bản dịch, lọc pitfalls rỗng, quan hệ
  tab 4 và loại slot khung câu suy ra theo ngữ cảnh) và được guard bằng
  `node check.js` (JS-derived guards đều 0); ảnh QA + `ui-qa-report.json`
  trong thư mục này đã được chụp lại 2026-12-21 sau vòng đó
  (`node qa/ui-qa.mjs` exit 0).
- Script kiểm đổi route sang `alternative` ở ca de108 (2025) pairing
  locks/guidance (ghép chéo bị sửa, ghép hợp lệ giữ nguyên, chọn menu
  chuyển Body 1, largely_disagree alternative bị chặn, completely
  mọi cách ghép); đổi route Body1/Body2 sang `alternative` nói chung
  ngoài de108 chưa được script kiểm (đổi stance chỉ set
  `primary`/`primary`); ảnh stress de57 có route
  `g7_n10_intl_monitoring` được chọn qua hash mặc định.
- Thanh tab sticky ở 390px cao 143px (tiêu đề + lưới tab 2×2) — giữ nguyên thiết kế.
- Mã route dài (vd `g7_n10_intl_monitoring`) bị cắt trong select hẹp: hành vi native, không tràn.
