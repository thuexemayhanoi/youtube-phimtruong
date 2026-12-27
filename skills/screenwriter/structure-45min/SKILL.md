---
name: structure-45min
description: Dựng cấu trúc 45 phút cho pilot: hồi, điểm ngoặt, nhịp cảnh.
department: screenwriter
---

# structure-45min

## Mục đích
Khung xương thời gian để kịch bản không lê thê đầu, hụt hơi cuối.

## Đầu vào
- Logline + premise đã duyệt
- Danh sách sự kiện truyện nguồn
- Giới hạn sản xuất (asset, bối cảnh sẵn có)

## Đầu ra
- Beat sheet theo phút (0–45)
- Điểm ngoặt chính và cao trào
- Cảnh cắt được nếu thiếu thời lượng

## Quy trình
1. Chia 45 phút thành 3 hồi tỉ lệ khoảng 10/25/10.
2. Đặt biến cố khởi đầu trước phút 5, cao trào quanh phút 38–42.
3. Mỗi beat ghi: mục tiêu cảnh, thay đổi giá trị, thời lượng ước tính.
4. Xen kẽ cảnh hành động và cảnh cảm xúc, tránh 3 cảnh nói liên tiếp.
5. Đánh dấu cảnh tùy chọn cắt được mà không gãy mạch.
6. Cộng thời lượng, sai lệch quá ±2 phút thì cân chỉnh ngay trên beat sheet.

## QA gate (thang 10, PASS ≥ 7)
Chấm 5 tiêu chí, mỗi tiêu chí 0–2 điểm; tổng < 7 thì sửa và chấm lại, không bàn giao.
1. Rõ ràng: đầu ra đọc được độc lập, không cần hỏi lại người làm.
2. Khả thi CPU: thực hiện được trong ràng buộc CPU/480–720p/24fps.
3. Nhất quán pilot: khớp Sơn Tinh–Thủy Tinh 45 phút và thư viện 800.
4. QA gate: có tiêu chí kiểm chứng cụ thể, đo được, ghi lại kết quả.
5. An toàn license: không sao chép văn bản nguồn; ghi rõ nguồn cảm hứng + license.
- Riêng skill này: tổng beat = 45±2 phút, điểm ngoặt đặt đúng vị trí, có cảnh cắt dự phòng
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
- Cảm hứng kiến trúc: screenwriting (sw-story-structure, sw-truby-anatomy đối trọng beat-sheet).
- License: MIT phần nguyên tác — adapt nguyên tắc cấu trúc; không sao chép bảng beat của sách nguồn.
- File này tự viết cho phim trường; không sao chép văn bản, bảng biểu hay hình ảnh của nguồn.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/screenwriter--structure-45min.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill screenwriter--structure-45min. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
