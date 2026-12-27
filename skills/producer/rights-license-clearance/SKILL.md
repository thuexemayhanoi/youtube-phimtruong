---
name: rights-license-clearance
description: Kiểm tra quyền và license của nguồn cảm hứng, asset, nhạc, font trước khi dùng.
department: producer
---

# rights-license-clearance

## Mục đích
Đảm bảo mọi thứ đưa vào phim đều có quyền dùng rõ ràng, tránh gỡ phim vì bản quyền.

## Đầu vào
- Danh sách nguồn/asset/nhạc/font dự kiến dùng
- License của từng nguồn (nếu có)
- Mục đích dùng: nội bộ/thương mại/YouTube

## Đầu ra
- Bảng clearance: mục, license, được/không được, điều kiện
- Danh sách mục bị cấm dùng và phương án thay thế

## Quy trình
1. Phân loại nguồn: MIT/mở, proprietary, không rõ license.
2. MIT: được adapt nguyên tắc, giữ ghi chú copyright/license khi phân phối.
3. Proprietary/không rõ: chỉ học kiến trúc ý tưởng, tự viết lại, không sao chép văn bản/hình ảnh.
4. Nhạc/font/ảnh stock: chỉ dùng khi có giấy phép ghi rõ phạm vi thương mại.
5. Không clone giọng/khuôn mặt người thật; nhân vật hư cấu hoặc đã có phép.
6. Ghi kết quả clearance vào manifest cạnh từng asset.
7. Mục chưa rõ quyền → HOLD, không đưa vào bản dựng.

## QA gate (thang 10, PASS ≥ 7)
Chấm 5 tiêu chí, mỗi tiêu chí 0–2 điểm; tổng < 7 thì sửa và chấm lại, không bàn giao.
1. Rõ ràng: đầu ra đọc được độc lập, không cần hỏi lại người làm.
2. Khả thi CPU: thực hiện được trong ràng buộc CPU/480–720p/24fps.
3. Nhất quán pilot: khớp Sơn Tinh–Thủy Tinh 45 phút và thư viện 800.
4. QA gate: có tiêu chí kiểm chứng cụ thể, đo được, ghi lại kết quả.
5. An toàn license: không sao chép văn bản nguồn; ghi rõ nguồn cảm hứng + license.
- Riêng skill này: mọi mục trong bản dựng có dòng clearance; mục proprietary không chứa văn bản sao chép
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
- Cảm hứng kiến trúc: Nghiên cứu license AlterLab/screenwriting/full-production/pro-cinematic (proprietary).
- License: Hỗn hợp: nguồn MIT adapt nguyên tắc; nguồn proprietary chỉ tham khảo kiến trúc, không sao chép.
- File này tự viết cho phim trường; không sao chép văn bản, bảng biểu hay hình ảnh của nguồn.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/producer--rights-license-clearance.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill producer--rights-license-clearance. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
