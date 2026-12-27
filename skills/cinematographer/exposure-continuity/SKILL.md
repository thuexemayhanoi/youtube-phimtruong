---
name: exposure-continuity
description: "Kiểm soát phơi sáng/độ sáng liên tục giữa shot, cảnh và asset tái dùng ở SDR."
---

# exposure-continuity (cinematographer)

## Mục đích
Tránh nhảy sáng gây giật khi dựng, giữ mặt chủ thể và chi tiết quan trọng trong vùng đọc được.

## Đầu vào
- Chuỗi keyframe/animatic hoặc asset theo shot
- Color script + lighting design của cảnh
- Mức sáng tham chiếu cảnh trước/sau

## Đầu ra
- Bảng sáng từng shot: mức tổng thể, mặt chủ thể, điểm trắng/đen
- Cờ nhảy sáng > ngưỡng giữa shot kề + cách cân
- Ghi chú grade cân sáng cho post, không sửa gốc tùy tiện

## Quy trình
1. Đo cảm nhận theo thang 1-5 cho nền, chủ thể, điểm nhấn; ghi cùng một chuẩn mọi shot.
2. Shot kề nhau lệch >1 bậc tổng thể phải có nguyên nhân (mây, đuốc, vào hang).
3. Giữ mặt nhân vật chính trong vùng sáng đọc được trừ shot giấu mặt có chủ đích.
4. Điểm trắng bọt nước/chớp không cháy mất chi tiết ở 720p.
5. Asset tái dùng từ cảnh sáng sang cảnh tối phải có ghi chú hạ sáng/grade.
6. Kiểm trên nền xám trung tính và kích thước nhỏ trước khi PASS.

## Quy tắc riêng pilot
- Không nâng sáng toàn cục làm xám đen đêm; giữ đen có chủ đích.
- Duyệt sáng ở bản 480p nén gần YouTube, không chỉ file gốc đẹp.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Thang sáng nhất quán | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Nhảy sáng có nguyên nhân | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Mặt chủ thể trong vùng đọc | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Điểm trắng không cháy chi tiết | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Ghi chú grade cho post rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Cân sáng từng shot đẹp riêng, dựng vào giật.
- Cháy bọt nước thành mảng trắng vô nghĩa.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng finishing/QA sáng từ AustinZ21/cinematic-skills và continuity từ SHIFT-R/director-agent; thang đo viết độc lập.
- License: MIT (AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE; SHIFT-R/director-agent).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/cinematographer--exposure-continuity.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill cinematographer--exposure-continuity. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.
