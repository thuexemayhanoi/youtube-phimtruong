---
name: scene-breakdown
description: "Phá một cảnh Sơn Tinh–Thủy Tinh thành beat, asset, rủi ro và thứ tự sản xuất khả thi CPU."
---

# scene-breakdown (director)

## Mục đích
Biến đoạn kịch bản/beat sheet thành bản breakdown dùng được ngay cho thư viện asset, không bịa thêm tình tiết.

## Đầu vào
- Đoạn kịch bản hoặc beat sheet có ID cảnh (vd SC012)
- Danh mục asset hiện có trong thư viện 800 (ID, trạng thái PASS/HOLD)
- Giới hạn thời lượng cảnh trong tổng 45 phút

## Đầu ra
- Bảng breakdown: beat | hành động | nhân vật | bối cảnh | asset cần | hiệu ứng | độ phức tạp 1-3
- Danh sách asset thiếu/HOLD và thứ tự sản xuất đề xuất
- Cờ rủi ro: đám đông, nước/lũ, sinh vật chín chi tiết, chuyển cảnh khó

## Quy trình
1. Đọc cảnh, gạch chân sự kiện bắt buộc; tách sự kiện nguồn khỏi suy diễn/gợi ý.
2. Chia cảnh thành beat 5-15 giây, mỗi beat một thay đổi rõ (ai muốn gì, cản trở gì).
3. Gán ID ổn định SCxxx_Bxx; không đổi ID khi sửa nội dung, chỉ thêm hậu tố phiên bản.
4. Map từng beat vào asset ID có sẵn; asset chưa có ghi MISSING, asset lỗi ghi HOLD kèm lý do.
5. Chấm độ phức tạp theo số lớp hình, số nhân vật, chuyển động nước/gió, chi tiết đếm được.
6. Đề xuất thứ tự sản xuất: asset dùng lại nhiều cảnh trước, asset đặc thù sau.
7. Xuất bảng + tổng thời lượng; kiểm tổng beat khớp thời lượng cảnh ±10%.

## Quy tắc riêng pilot
- Lễ vật chín ngà/chín cựa/chín hồng mao là chi tiết đếm được: luôn ghi số lượng yêu cầu vào breakdown.
- Cảnh lũ: tách lớp nước, mưa, cây đổ, nhân vật thành beat riêng để ghép keyframe, không đòi một shot toàn năng.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Đủ beat, không sót sự kiện bắt buộc | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| ID ổn định, map asset đúng trạng thái | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Thời lượng cộng khớp cảnh | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Rủi ro/HOLD nêu rõ, có thứ tự ưu tiên | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Không bịa tình tiết/thoại ngoài nguồn | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Gộp hai cao trào vào một beat khiến không dựng nổi.
- Quên ghi asset HOLD nên khâu sau tưởng đã có hình.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng cấu trúc breakdown từ Benitoow/cinema-skills (scene-breakdown) và SHIFT-R/director-agent (phân loại bằng chứng); viết lại độc lập cho phimtruong.
- License: MIT (Benitoow/cinema-skills; SHIFT-R/director-agent) — giữ copyright/permission notice khi phân phối bản phái sinh.
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/director--scene-breakdown.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill director--scene-breakdown. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.
