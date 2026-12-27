---
name: camera-grammar
description: "Ngôn ngữ camera ảo: cỡ cảnh, góc, trục và ý nghĩa kể chuyện của từng lựa chọn khung hình."
---

# camera-grammar (cinematographer)

## Mục đích
Chuẩn hóa cách gọi và lý do chọn shot để director/cinematographer/post hiểu cùng một thứ.

## Đầu vào
- Beat + ý định cảm xúc của cảnh
- Blocking và điểm neo địa lý
- Asset/bối cảnh khả dụng theo lớp

## Đầu ra
- Bảng grammar cảnh: beat | cỡ | góc | lý do kể chuyện | điều cấm
- Từ điển shot dùng trong pilot (toàn/trung/cận/insert/POV...)
- Cờ shot vi phạm grammar đã khóa

## Quy trình
1. Định nghĩa cỡ cảnh theo phần thân nhân vật thấy được, không theo cảm tính.
2. Gán ý nghĩa mặc định: góc thấp tăng quyền lực, góc cao làm nhỏ bé, ngang tầm là trung tính.
3. Mỗi beat chọn grammar trước, chọn chuyển động sau.
4. Khóa trục và phía khung cho địa điểm lặp lại; đổi trục phải có shot cầu nối.
5. Ghi điều cấm theo cảnh (vd không cận mặt khi cần thấy quy mô lũ).
6. Rà shot list tìm shot chọn cỡ/góc không có lý do, yêu cầu sửa hoặc ghi ngoại lệ.

## Quy tắc riêng pilot
- Ở 480p, cận cảnh phải thật cận; trung cảnh xa dễ mất biểu cảm.
- POV chỉ dùng khi asset góc nhìn tồn tại; không hứa POV chưa vẽ.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Cỡ/góc định nghĩa đo được | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Lý do kể chuyện từng lựa chọn | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Trục/phía khung khóa nhất quán | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Điều cấm theo cảnh rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Shot vô lý do bị cờ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Dùng thuật ngữ quay thật không dịch sang camera ảo.
- Đổi góc liên tục làm mất địa lý.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng foundations/shot language từ AustinZ21/cinematic-skills (shot-director) và SHIFT-R/director-agent (cinematography); viết lại độc lập.
- License: MIT (AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE; SHIFT-R/director-agent).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/cinematographer--camera-grammar.json).
- Chạy python scripts/skill_qa.py --skill cinematographer--camera-grammar. PASS fixture không phải PASS media thực.
