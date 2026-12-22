# KENT English · IELTS Writing Task 2 Language Lab

Bản công khai phục vụ phản biện học thuật trước khi phát hành. [Đọc nhiệm vụ audit](AUDIT.md).

## Mở bản xem thử

Chạy trong thư mục repo với Node.js 20+ và Python 3, không cần cài thư viện.

```sh
node check.js
python -m http.server 8765 --bind 127.0.0.1
```

Mở http://127.0.0.1:8765/ và chọn năm, đề, lập trường, nhánh Body 1 và Body 2. Sao chép phần sau dấu # để người khác mở cùng lựa chọn. Ghi riêng tab và đoạn đang xem. Dừng máy chủ bằng Ctrl+C.

| Năm | Đề | Lập trường theo đề | Nhánh Body 1 và Body 2 cộng lại |
|---|---:|---:|---:|
|2025|115|289|1442|
|2026|155|339|1380|

- `lab-topics.js` lưu mỗi mã năm-đề theo thứ tự cụm chính, IPA, nghĩa Việt, cụm gần nghĩa, IPA của cụm gần nghĩa. IPA đã được kiểm chứng theo từ điển (Cambridge UK / Oxford BrE; xem `ipa-sources.csv` và `ipa-verification-evidence.csv`), không còn là bản eSpeak NG chưa kiểm chứng.
- `language-lab.js` là mã hiển thị bốn tab, gồm cụm bổ sung, mẫu theo chức năng câu, quy tắc chọn và bài ghép câu.
- `2025.json` và `2026.json` trích dữ liệu học thuật từ ứng dụng theo đề → stances → lập trường → intro, body1, body2, conclusion. Trong thân bài chọn mã nhánh rồi mã câu. Xem cả en, vi, idea, words, title, structure.
- `handwriting.json` bổ sung hai lượt Guided thực tế của 2026 de1. Chọn guided-positive hoặc guided-negative. Hai mẫu này nằm ngoài số đếm ở bảng; stance `positive` của de1 nằm trong `2026.json` (stance `default` là hướng chủ yếu tiêu cực).
- `index.html` mô phỏng lựa chọn với dữ liệu đã xuất. Mỗi nhánh có một bộ câu đại diện. Các biến thể kết đoạn, mọi tổ hợp lựa chọn, tài khoản, tiến độ và tích hợp LMS nằm ngoài phạm vi bản xem thử. Đối chiếu dữ liệu nguồn trong repo khi có nghi ngờ về cách ghép nhánh.
- `academic-v2.json` là lớp overlay bốn tab (paraphrase, từ vựng, cấu trúc câu gồm cloze/assembly, liên kết lập luận) cho 270 đề / 630 lập trường; xem `integration-guide.md`.
- `node check.js` kiểm tra số lượng và cấu trúc cơ bản. Chất lượng học thuật cần người đọc thẩm định.

Chỉ dùng dữ liệu học thuật công khai ở đây khi báo lỗi. Không đính kèm thông tin đăng nhập, bản ghi hay bài làm của học viên.
