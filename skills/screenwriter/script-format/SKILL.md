---
name: script-format
description: Định dạng kịch bản chuẩn để đọc, bấm giờ và breakdown sản xuất được.
department: screenwriter
---

# script-format

## Mục đích
Một định dạng duy nhất cho mọi kịch bản phim trường, máy và người đều đọc được.

## Đầu vào
- Outline + thoại đã duyệt
- Quy ước tên nhân vật/bối cảnh
- Chuẩn xuất bản (Fountain/markdown)

## Đầu ra
- Kịch bản định dạng chuẩn, có số cảnh
- Bảng thống kê: cảnh, trang, thời lượng ước tính
- File nguồn sửa được (không khóa PDF)

## Quy trình
1. Slugline thống nhất: NỘI/NGOẠI – ĐỊA ĐIỂM – THỜI GIAN.
2. Tên nhân vật viết hoa khi xuất hiện lần đầu và trên đầu thoại.
3. Mô tả hành động thì hiện tại, chỉ viết cái thấy/nghe được.
4. Đánh số cảnh liên tục, không đổi số sau khi đã breakdown (thêm 12A nếu chèn).
5. Ước tính thời lượng theo trang/cảnh, ghi ở cuối mỗi cảnh.
6. Xuất bản đọc + giữ file nguồn Fountain/markdown trong repo.

## QA gate (thang 10, PASS ≥ 7)
Chấm 5 tiêu chí, mỗi tiêu chí 0–2 điểm; tổng < 7 thì sửa và chấm lại, không bàn giao.
1. Rõ ràng: đầu ra đọc được độc lập, không cần hỏi lại người làm.
2. Khả thi CPU: thực hiện được trong ràng buộc CPU/480–720p/24fps.
3. Nhất quán pilot: khớp Sơn Tinh–Thủy Tinh 45 phút và thư viện 800.
4. QA gate: có tiêu chí kiểm chứng cụ thể, đo được, ghi lại kết quả.
5. An toàn license: không sao chép văn bản nguồn; ghi rõ nguồn cảm hứng + license.
- Riêng skill này: slugline/số cảnh nhất quán 100%; breakdown tự động được từ file nguồn
- Ghi điểm + bằng chứng vào file QA của đợt; HOLD ghi rõ lý do và điều kiện gỡ.

## Ràng buộc phim trường (bắt buộc)
- CPU-first: mọi bước chạy được trên CPU thường; không giả định GPU/render farm.
- Độ phân giải làm việc 480–720p, xuất tối đa 1080p; 24fps cho mọi shot/animatic.
- Pilot chuẩn: Sơn Tinh–Thủy Tinh, phim 45 phút; thư viện asset mục tiêu 800 mục.
- Không render hàng loạt: chỉ render mẫu có kiểm soát, duyệt từng batch nhỏ.
- Không mua API/dịch vụ trả phí; chỉ dùng công cụ miễn phí/đã có sẵn.
- Motion HOLD: chưa có chuyển động thật thì ghi HOLD/KEYFRAME-READY, không giả lập motion bằng zoom/slideshow rồi gọi là video.

## Khi nào dùng / không dùng
- Dùng khi đầu việc thuộc đúng phạm vi mô tả ở frontmatter và đã có đầu vào tối thiểu.
- Không dùng để thay quyết định của bộ phận khác; cần ý kiến chéo thì ghi yêu cầu vào checkpoint.
- Thiếu đầu vào cốt lõi: dừng, ghi rõ thiếu gì, không tự bịa số liệu hay nội dung.

## Ví dụ áp dụng cho pilot
- Bối cảnh: Sơn Tinh–Thủy Tinh, phim 45 phút, thư viện 800 asset, làm việc 720p/24fps trên CPU.
- Áp dụng quy trình trên cho một đầu việc nhỏ trước (một batch, một cảnh hoặc một bảng),
  chấm QA, đạt ≥7 mới nhân rộng cho toàn bộ pilot.
- Đầu ra mẫu của lần áp dụng đầu tiên lưu kèm file QA để làm chuẩn đối chiếu.

## Lỗi thường gặp
- Làm xong mới chấm QA: sửa tốn gấp đôi; chấm ngay từng batch/cảnh nhỏ.
- Ghi trạng thái theo cảm tính ("gần xong") thay vì bằng chứng đo được.
- Vượt ràng buộc lặng lẽ: render lớn, mua API, giả lập motion — đều phải HOLD và báo cáo.
- Sao chép văn bản/bảng biểu từ nguồn cảm hứng thay vì tự viết lại theo nguyên tắc.
- Không cập nhật manifest/checkpoint khiến bộ phận sau làm trùng hoặc làm sai phiên bản.

## Bàn giao & lưu trữ
- Bàn giao kèm: đầu ra, điểm QA 5 tiêu chí, danh sách HOLD còn mở, việc tiếp theo đề xuất.
- Lưu file nguồn sửa được trong repo; media nặng lưu kho Drive, manifest ghi đường dẫn.
- Đặt tên file kèm ngày và phiên bản (vd `2026-12-27_v1`) để truy vết được.

## Điều kiện dừng
- Đầu vào mâu thuẫn hoặc thiếu dữ kiện cốt lõi mà không tự kiểm chứng được.
- Vi phạm ràng buộc phim trường hoặc license mà không có phương án thay thế.
- Khi dừng: ghi lý do, tác động, và điều kiện để tiếp tục vào checkpoint gần nhất.

## Nguồn cảm hứng & license
- Cảm hứng kiến trúc: screenwriting (sw-format-adaptation: spec/Fountain) + film-production (structure-screenplay, stable ID).
- License: MIT — adapt nguyên tắc format/ID ổn định; quy ước cụ thể tự quy định.
- File này tự viết cho phim trường; không sao chép văn bản, bảng biểu hay hình ảnh của nguồn.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/screenwriter--script-format.json).
- Chạy python scripts/skill_qa.py --skill screenwriter--script-format. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
