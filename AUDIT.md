# Nhiệm vụ audit độc lập

Bạn là biên tập viên IELTS Writing Task 2 có chuyên môn ngữ âm Anh–Anh và giảng dạy người Việt. Rà cả 270 đề của hai năm theo [hướng dẫn mở repo](README.md). Báo cáo trước khi sửa. Không deploy, không truy cập hệ thống thật. Ghi mã commit đang rà.

## Phương pháp

1. Lập bảng kiểm theo năm, mã đề, lập trường, đoạn, mã nhánh và tab. Đọc đề trước khi đọc ví dụ. Viết ngắn gọn đề yêu cầu trả lời mấy ý, bên nào được bảo vệ, đoạn nào nhượng bộ. Không mặc định Body 1 luôn ủng hộ.
2. Đối chiếu từng lập trường với mở bài và kết bài. Duyệt từng nhánh của cả hai thân bài. Khi đổi hướng, kiểm tra ví dụ, ý Việt, cấu trúc, liên kết có còn theo hướng cũ không. Kiểm riêng hai mẫu guided của đề viết tay. Ghi rõ chỗ chỉ kiểm bằng chương trình và chỗ đã đọc thủ công.
3. Mở giao diện ở 390 và 1440 px. Thử tên dài, đổi nhánh, đổi đoạn, chuyển tab, ghép câu sai rồi làm lại. Kiểm chữ Việt, ký hiệu IPA, xuống dòng, cuộn, thứ tự thao tác và khả năng thấy phần đang chọn.

## Tiêu chí bốn tab

- **Diễn đạt lại** — Giữ chủ thể, lượng từ, mức độ chắc chắn, phạm vi và cả hai vế của đề. Phân biệt ý kiến của tác giả với phát biểu đề bài. Đánh dấu cách viết lại làm thay đổi nhiệm vụ.
- **Từ vựng** — Kiểm cả 540 chuỗi IPA trong lab-topics.js và các mục bổ sung trong language-lab.js. Đối chiếu âm, trọng âm, dạng yếu, số nhiều và từ loại với nguồn phát âm Anh–Anh đáng tin cậy. Ghi đường dẫn nguồn cho từng sửa đổi IPA. Chấp nhận biến thể hợp lệ. Với từng cặp, thử thay vào câu cụ thể, xét sắc thái, ngữ pháp, collocation và nghĩa Việt. Nếu chỉ gần nghĩa trong một ngữ cảnh, nêu điều kiện. Phân biệt cụm trong câu với gợi ý viết lại.
- **Cấu trúc câu** — Kiểm từng chức năng từ luận điểm đến kết đoạn. Chỗ trống có dạy đúng cấu trúc không, cụm gợi ý có bị cắt dở không, bài ghép có loại oan trật tự đúng không? Đối chiếu câu Anh với ý và bản dịch Việt.
- **Liên kết lập luận** — Theo dấu lý do → cơ chế → hệ quả → ví dụ khi phù hợp. Kiểm từ nối, đại từ quy chiếu, quan hệ nhân quả, nhượng bộ và phản biện. Nêu rõ chỗ lặp ý hoặc suy luận thiếu căn cứ.

## Kết quả cần gửi

Tạo nhánh riêng trên fork và gửi pull request với REPORT.md, findings.csv và coverage.csv. Nếu chỉ gửi báo cáo, dùng cùng định dạng. Không chỉnh trực tiếp main. Ghi rõ phần chưa kiểm hoặc chưa đủ bằng chứng.

- REPORT.md tổng hợp số đề, lập trường, nhánh và cặp IPA đã kiểm theo năm. Nhóm nguyên nhân chung, ưu tiên lỗi ảnh hưởng nhiều đề.
- coverage.csv gồm year,topic,stance,section,route,tab,method,status. Dùng status là pass, issue hoặc unchecked.
- findings.csv theo mẫu bên dưới. Mỗi dòng một lỗi, trích đúng đoạn ngắn, đường dẫn trường hoặc dòng mã, cách tái hiện, lý do, bản sửa cụ thể và cách kiểm tra lại. Với lỗi chung, liệt kê các mã bị ảnh hưởng. Không suy rộng từ vài mẫu.

```csv
priority,year,topic,stance,section,route,slot,tab,file_path,original,reason,proposed_fix,source,retest
```

P0 khi sai yêu cầu đề, đảo lập trường hoặc không mở được nội dung. P1 khi sai IPA, nghĩa, ngữ pháp, ví dụ hoặc logic. P2 cho độ tự nhiên và trình bày. Đánh dấu nghi vấn riêng khi có nhiều cách diễn đạt đúng.
