---
name: performance-direction
description: "Chỉ đạo diễn xuất cho nhân vật asset/keyframe: mục tiêu, hành động, nhịp cảm xúc từng beat."
---

# performance-direction (director)

## Mục đích
Biến cảm xúc trừu tượng thành hành động/gương mặt/tư thế vẽ và ghép được, giữ nhất quán tính cách.

## Đầu vào
- Beat + thoại/voiceover dự kiến (nếu có)
- Hồ sơ nhân vật: tính cách, thói quen cử chỉ, trang phục khóa
- Asset nhân vật PASS và các pose/biểu cảm sẵn có

## Đầu ra
- Bảng performance: beat | mục tiêu nhân vật | hành động thấy được | biểu cảm | nhịp (giữ/đổi)
- Ghi chú pose cần bổ sung vào thư viện asset
- Đường cong cảm xúc cảnh (điểm bắt đầu, đỉnh, điểm rơi)

## Quy trình
1. Viết mục tiêu bằng động từ: thuyết phục, thách thức, che giấu; cấm ghi chỉ 'buồn/vui'.
2. Chọn 1 hành động chính + 1 chi tiết phụ mỗi beat (nắm tay, quay đi, ngẩng đầu).
3. Đặt điểm đổi cảm xúc trùng điểm đổi beat; giữ biểu cảm ít nhất 1 giây để đọc được ở 24fps.
4. Đối chiếu pose sẵn có; pose thiếu ghi yêu cầu asset mới, không hứa chuyển động chưa có.
5. Kiểm tính cách: Sơn Tinh điềm tĩnh, Thủy Tinh bốc đồng — hành động không đảo ngược vô cớ.
6. Ghi trạng thái cảm xúc cuối cảnh làm đầu vào cảnh sau.

## Quy tắc riêng pilot
- Không yêu cầu lip-sync/đi bộ phức tạp khi chưa có motion thật; ghi KEYFRAME-READY hoặc MOTION-HOLD.
- Mỵ Nương không chỉ 'đứng nhìn': mỗi cảnh có ít nhất một lựa chọn/hành động thấy được.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Mục tiêu bằng động từ rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Hành động/biểu cảm vẽ-ghép được | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Nhịp đổi cảm xúc khớp beat | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Pose thiếu được ghi thành yêu cầu asset | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Nhất quán tính cách xuyên cảnh | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Chỉ đạo bằng tính từ cảm xúc, họa sĩ không vẽ nổi.
- Đòi biểu cảm đổi mỗi giây khiến keyframe loạn.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng blocking-and-performance từ SHIFT-R/director-agent; nội dung diễn xuất viết độc lập cho nhân vật truyền thuyết.
- License: MIT (SHIFT-R/director-agent) — giữ copyright/permission notice.
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/director--performance-direction.json).
- Chạy python scripts/skill_qa.py --skill director--performance-direction. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
