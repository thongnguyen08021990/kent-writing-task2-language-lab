# UI QA — Language Lab (2026-12-21)

Chạy lại: `node qa/ui-qa.mjs` (exit 1 nếu có tràn ngang / notice / console error).
Kết quả máy đọc: `ui-qa-report.json`. Ảnh full-page trong thư mục này:
4 tab × {390, 1440}px + tab 3 exercise sau khi thử × {390, 1440}px + đổi stance/route × {390, 1440}px + stress de57 (tiêu đề dài nhất 2025) ở 390px.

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

- 13/13 ảnh: không tràn ngang (scrollWidth = innerWidth, 0 phần tử vượt viewport),
  không notice lỗi, console sạch sau fix favicon.
- Đổi stance `view_a_stronger → view_b_stronger` + route Body1/Body2
  `primary → alternative` ở cả 2 bề rộng: hash, select và nội dung đều đổi đúng.
- Tab chọn đúng `aria-selected`; focus outline cam khi click là hành vi a11y dự kiến.

## Lỗi đã sửa

1. `index.html`: thiếu favicon → console 404 mỗi lần tải. Thêm `<link rel="icon" href="data:,">`.
2. `index.html` mobile ≤640px: 5 select xếp dọc chiếm ~430px trước nội dung.
   Nay grid 2 cột (Đề + Lập trường full hàng, Body 1/Body 2 ghép cặp), tiết kiệm ~80px.
3. `qa/ui-qa.mjs`: tiến trình treo khi thoát (wrapper giữ pipe) → `process.exit` tường minh.

## Chưa phủ / ghi nhận

- Cloze + assembly đã có dữ liệu overlay (`check.js`: clozeCount 5.388,
  assemblyCount 8.224 phần câu) và được kiểm tương tác ở cả 2 bề rộng:
  đáp án/câu minh họa ẩn (nút disabled) trước lần thử đầu, hướng dẫn nhớ lại
  chính xác câu mẫu hiển thị, feedback sai "Chưa khớp câu mẫu"/đúng,
  biến thể `contend`/`maintain` cho `argue` được nhận, ghép câu kiểm tra +
  làm lại reset.
  Chi tiết máy đọc ở `exercise` trong `ui-qa-report.json`.
- Thanh tab sticky ở 390px cao 143px (tiêu đề + lưới tab 2×2) — giữ nguyên thiết kế.
- Mã route dài (vd `g7_n10_intl_monitoring`) bị cắt trong select hẹp: hành vi native, không tràn.
