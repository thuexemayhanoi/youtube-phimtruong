---
name: shot-list
description: "Lập shot list từ beat đã duyệt: cỡ cảnh, góc, chuyển động, thời lượng, must-get và phương án cắt giảm."
---

# shot-list (director)

## Mục đích
Chuyển beat thành danh sách shot quay/ghép được bằng asset tĩnh + keyframe, ưu tiên rõ khi thiếu thời gian.

## Đầu vào
- Breakdown cảnh đã duyệt (beat, asset ID, thời lượng)
- Bảng asset PASS/HOLD và bối cảnh khả dụng
- Tỉ lệ khung hình đích và nhịp dựng dự kiến

## Đầu ra
- Bảng shot: ID | beat | cỡ cảnh | góc | chuyển động camera ảo | hành động | giây | asset | ghi chú
- Nhóm must-get / nên có / cắt được khi hết giờ
- Phương án rẻ thay shot đắt (đại cảnh lũ, đám đông, bay trên mây)

## Quy trình
1. Mỗi beat chọn 1 shot chính kể rõ hành động; chỉ thêm shot phụ khi cần phản ứng hoặc chi tiết.
2. Xen kẽ cỡ cảnh có chủ đích: toàn cảnh lập địa lý, trung cảnh hành động, cận cảnh cảm xúc/chi tiết đếm.
3. Ghi chuyển động camera ảo bằng động từ đo được (pan trái 10% khung trong 4s), tránh 'camera đẹp'.
4. Cộng thời lượng shot, đối chiếu thời lượng cảnh; cắt shot 'cắt được' trước, không cắt must-get.
5. Đánh dấu shot phụ thuộc asset HOLD là BLOCKED, kèm shot thay thế dùng asset PASS.
6. Kiểm hướng nhìn/hướng di chuyển nhất quán giữa các shot kề nhau.

## Quy tắc riêng pilot
- Shot chi tiết lễ vật phải đủ lớn để đếm ngà/cựa/bờm ở 720p; không dùng toàn cảnh cho chi tiết chín.
- Đại cảnh lũ ưu tiên 2-3 lớp parallax thay vì một khung chứa mọi thứ.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Mỗi beat có shot chính rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Cỡ/góc/chuyển động ghi đo được | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Tổng giây khớp cảnh | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Must-get và phương án cắt rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Shot BLOCKED có thay thế khả thi | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Liệt kê shot đẹp nhưng không phục vụ beat.
- Tổng thời lượng phình gấp đôi cảnh mà không cảnh báo.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng bảng shot/must-get từ Benitoow/cinema-skills (shot-list) và ngôn ngữ shot của AustinZ21/cinematic-skills; viết lại độc lập.
- License: MIT (Benitoow/cinema-skills; AustinZ21/cinematic-skills, kèm credit Adrian Punk theo NOTICE của repo nguồn).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/director--shot-list.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill director--shot-list. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
