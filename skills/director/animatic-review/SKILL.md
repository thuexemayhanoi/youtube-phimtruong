---
name: animatic-review
description: "Review animatic/keyframe sequence theo nhịp, độ rõ câu chuyện và khả thi sản xuất CPU."
---

# animatic-review (director)

## Mục đích
Quyết định giữ/cắt/gộp/tách shot trên animatic trước khi tốn công sản xuất asset chi tiết.

## Đầu vào
- Animatic hoặc chuỗi keyframe có timecode/thời lượng từng shot
- Shot list + beat sheet đối chiếu
- Voiceover/nhạc nháp nếu có (không bắt buộc)

## Đầu ra
- Bảng quyết định từng shot: keep/delete/merge/split/reorder/replace + lý do
- Nhịp cảnh: tổng giây, điểm lặng, điểm cao trào
- Danh sách sửa ưu tiên trước vòng sản xuất tiếp theo

## Quy trình
1. Xem liền một lượt không dừng, ghi chỗ khán giả sẽ lạc hoặc chán.
2. Đối chiếu từng shot với beat: shot không đổi thông tin/cảm xúc là ứng viên cắt/gộp.
3. Kiểm nhịp: shot thông tin mới giữ đủ lâu đọc ở 480p; shot lặp rút ngắn.
4. Tách shot chứa hai hành động lớn; gộp shot vụn cùng một hành động.
5. Đánh dấu shot đòi motion chưa có: hạ xuống keyframe + pan/parallax hoặc MOTION-HOLD.
6. Chốt quyết định và cập nhật shot list cùng ID, không tạo ID mới vô cớ.

## Quy tắc riêng pilot
- Animatic 480p là đủ để duyệt nhịp; không render 1080p cho vòng review.
- Không duyệt animatic chỉ bằng ảnh đẹp rời; phải xem theo thời gian thật 24fps.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Xem liền mạch, ghi điểm lạc/chán | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Mỗi shot đối chiếu beat | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Quyết định keep/cut/merge có lý do | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Shot motion bị hạ cấp trung thực | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Shot list cập nhật cùng ID | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Duyệt từng khung đẹp, bỏ nhịp tổng thể.
- Giữ shot vì đã tốn công làm dù không kể gì.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng storyboard-revision/animatic beat-grid từ SHIFT-R/director-agent và AustinZ21/cinematic-skills (still-to-film); viết lại độc lập, không dùng code/weights của nguồn.
- License: MIT (SHIFT-R/director-agent; AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/director--animatic-review.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill director--animatic-review. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
