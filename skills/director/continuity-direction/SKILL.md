---
name: continuity-direction
description: "Audit tính liên tục đạo diễn: địa lý, đạo cụ, trang phục, trạng thái nhân vật giữa shot và cảnh."
---

# continuity-direction (director)

## Mục đích
Phát hiện lỗi nhảy hình trước khi sản xuất/dựng, với báo cáo sửa được theo ID shot.

## Đầu vào
- Shot list/keyframe/animatic của cảnh hoặc hồi
- Hồ sơ nhân vật, asset ID, color script
- Báo cáo continuity kỳ trước (nếu có)

## Đầu ra
- Bảng lỗi: shot | loại lỗi | mức nặng | cách sửa | chủ sở hữu khâu
- Danh sách trạng thái khóa đầu/cuối mỗi cảnh
- Kết luận PASS/HOLD cho từng cảnh

## Quy trình
1. Lập bảng trạng thái theo shot: vị trí, trang phục, đạo cụ cầm tay, vết thương/ướt-khô, hướng nhìn.
2. So shot kề nhau trước, rồi so đầu-cuối cảnh, cuối cùng so giữa các cảnh cùng địa điểm.
3. Phân loại lỗi: phá câu chuyện (nặng), gây chú ý (vừa), chỉ chuyên gia thấy (nhẹ).
4. Đề xuất sửa rẻ nhất: đổi thứ tự shot, cắt insert, lật khung có kiểm soát, hoặc sửa asset.
5. Không tự sửa asset trong skill này; ghi yêu cầu cho bộ phận phụ trách kèm ID.
6. Chốt trạng thái khóa để cảnh sau kế thừa đúng.

## Quy tắc riêng pilot
- Nhân vật vừa lội lũ phải ướt ở shot sau; khô ngay là lỗi nặng.
- Số ngà/cựa/bờm đổi giữa shot là lỗi nặng, không phải lỗi nhẹ.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Bảng trạng thái đủ các trục chính | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| So kề + đầu-cuối + liên cảnh | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Mức nặng phân loại đúng | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Cách sửa rẻ, có chủ sở hữu | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Trạng thái khóa bàn giao rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Chỉ soi từng shot riêng lẻ, bỏ lỗi giữa shot.
- Báo lỗi không kèm cách sửa khả thi.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng continuity-rules/multi-shot audit từ SHIFT-R/director-agent; quy trình audit viết độc lập.
- License: MIT (SHIFT-R/director-agent) — giữ notice khi phân phối bản phái sinh.
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/director--continuity-direction.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill director--continuity-direction. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
