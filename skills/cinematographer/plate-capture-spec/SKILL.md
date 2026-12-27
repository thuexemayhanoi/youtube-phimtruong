---
name: plate-capture-spec
description: "Đặc tả plate/bối cảnh lớp cho ghép hình: kích thước, biên dư, lớp tách, alpha và đặt tên."
---

# plate-capture-spec (cinematographer)

## Mục đích
Chuẩn hóa đầu vào plate để parallax/keyframe ghép được trên CPU, không rách mép, không thiếu lớp.

## Đầu vào
- Shot list + movement biên độ dự kiến
- Bối cảnh cần: núi, sông, làng, cung điện, trời/mây
- Asset hiện có và độ phân giải gốc

## Đầu ra
- Spec plate từng shot: kích thước px, biên dư %, lớp tách, alpha, tên file/ID
- Checklist nghiệm thu plate trước khi ghép
- Danh sách plate thiếu/HOLD và phương án giảm movement

## Quy trình
1. Tính kích thước plate = khung đích + biên dư theo biên độ pan/truck lớn nhất.
2. Tách tối thiểu 3 lớp khi có parallax: tiền, trung, hậu/trời; lớp nào cũng có alpha sạch.
3. Đặt tên theo ID shot + lớp + phiên bản; không dùng tên 'final2'.
4. Kiểm viền alpha ở nền sáng và tối; viền trắng/xám là lỗi nghiệm thu.
5. Ghi hướng sáng/palette plate khớp lighting/color script của cảnh.
6. Plate thiếu biên thì giảm movement hoặc ghép panorama; cấm kéo giãn méo hình.

## Quy tắc riêng pilot
- Khung duyệt 854x480, khung chính 1280x720, trần 1920x1080; plate dư biên tính trên khung chính.
- Không upscale plate 480p lên giả 1080p rồi ghi là HD; ghi độ phân giải gốc trung thực.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Kích thước/biên dư tính từ movement | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Lớp tách + alpha sạch | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Tên/ID/phiên bản chuẩn | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Sáng/palette khớp cảnh | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Thiếu plate có phương án trung thực | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Plate đúng khung, pan là rách mép.
- Alpha bẩn lộ viền khi ghép nền khác.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng plate/depth workflow từ AustinZ21/cinematic-skills (still-to-film) ở mức khái niệm; spec CPU-first viết độc lập, không dùng script/weights nguồn.
- License: MIT (AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE); không dùng Depth Anything V2 Large (non-commercial theo NOTICE nguồn).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/cinematographer--plate-capture-spec.json).
- Chạy python scripts/skill_qa.py --skill cinematographer--plate-capture-spec. PASS fixture không phải PASS media thực.
