---
name: camera-movement-cpu
description: "Thiết kế chuyển động camera ảo rẻ CPU: pan/tilt/truck/parallax/zoom chậm với giới hạn rách hình."
---

# camera-movement-cpu (cinematographer)

## Mục đích
Cho cảm giác điện ảnh bằng chuyển động đo được, render CPU 480-720p 24fps không vỡ lớp.

## Đầu vào
- Shot list + plate/asset lớp và biên an toàn mỗi lớp
- Nhịp cảnh, điểm bắt đầu/kết thúc chuyển động
- Giới hạn thời gian render CPU cho cảnh

## Đầu ra
- Bảng movement: shot | loại | biên độ % khung | giây | easing | lớp nào chạy bao nhiêu
- Cờ shot vượt biên an toàn/rách hình + phương án giảm biên
- Ước lượng khung hình render và độ phân giải duyệt

## Quy trình
1. Phân biệt pan (xoay tại chỗ) với truck (dịch ngang) — hiệu ứng parallax khác nhau.
2. Giới hạn pan/tilt/orbit mô phỏng ≤10% khung mỗi shot trừ plate dư biên lớn.
3. Ghi biên độ bằng % khung và giây; easing vào/ra chậm, cấm giật đầu-cuối.
4. Lớp tiền cảnh chạy nhanh hơn hậu cảnh theo tỉ lệ cố định, ghi tỉ lệ.
5. Chuyển động phải theo hành động/cảm xúc: đẩy vào khi quyết định, rút ra khi hệ quả.
6. Duyệt movement ở 480p24 trước; chỉ nâng 720p/1080p khi đã khóa.

## Quy tắc riêng pilot
- Không gọi zoom tĩnh là motion nhân vật; nhân vật đứng yên ghi KEYFRAME-READY/MOTION-HOLD.
- Shot lũ: nước/sóng lớp động riêng, camera chỉ pan nhẹ để tránh rách plate.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Loại chuyển động gọi đúng tên | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Biên độ/giây/easing đo được | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Trong biên an toàn lớp | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Motivation cảm xúc rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Duyệt 480p24 trước khi nâng nét | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Pan quá tay làm rách mép plate.
- Camera chạy liên tục không lý do gây mệt.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng 22 moves/look-alike và giới hạn depth-parallax từ AustinZ21/cinematic-skills; giới hạn CPU viết độc lập, không dùng script/weights nguồn.
- License: MIT (AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE); lưu ý weights Depth Anything V2 Large của nguồn là non-commercial — không dùng.
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/cinematographer--camera-movement-cpu.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill cinematographer--camera-movement-cpu. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
