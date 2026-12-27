---
name: blocking-staging
description: "Bố trí vị trí, hướng di chuyển và quan hệ không gian nhân vật trong khung hình 2D nhiều lớp."
---

# blocking-staging (director)

## Mục đích
Khóa địa lý cảnh để mọi shot/keyframe cùng một không gian, tránh nhân vật nhảy vị trí vô cớ.

## Đầu vào
- Shot list + sơ đồ bối cảnh (núi, sông, làng, cung điện)
- Danh sách nhân vật/asset và kích thước tương đối
- Hướng sáng và trục hành động dự kiến

## Đầu ra
- Sơ đồ blocking dạng mô tả lưới 3x3 + lớp tiền/trung/hậu cảnh cho từng shot
- Bảng vị trí vào/ra khung, hướng nhìn, khoảng cách nhân vật
- Quy tắc trục 180° và điểm neo địa lý không đổi trong cảnh

## Quy trình
1. Chọn 1-2 điểm neo (đỉnh Tản Viên, khúc sông) cố định phía khung trong suốt cảnh.
2. Đặt nhân vật chính theo quan hệ quyền lực: cao/thấp, gần/xa, chiếm khung hay bị khung ép.
3. Vẽ đường di chuyển bằng mũi tên mô tả; mỗi nhân vật chỉ một hướng chủ đạo mỗi beat.
4. Kiểm che khuất: nhân vật quan trọng không bị lớp tiền cảnh nuốt ở 480p.
5. Ghi vị trí đầu/cuối shot để shot sau bắt đầu đúng chỗ shot trước kết thúc.
6. Thử lật ngang khung: nếu câu chuyện đổi nghĩa (núi/sông đổi phía) thì khóa hướng, cấm lật.

## Quy tắc riêng pilot
- Sơn Tinh phía núi (trái khung), Thủy Tinh phía nước (phải khung) giữ xuyên pilot trừ khi có shot chuyển trục rõ ràng.
- Sinh vật lớn (voi) đặt lớp trung cảnh, không che mặt nhân vật chính.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Điểm neo địa lý nhất quán | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Quan hệ vị trí kể đúng quyền lực | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Vào/ra khung và hướng nhìn khớp shot kề | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Không che khuất chủ thể ở 480p | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Trục hành động được khóa/ghi rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Đặt nhân vật đẹp từng shot nhưng địa lý cảnh vỡ.
- Quên vị trí cuối shot gây nhảy hình khi dựng.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng blocking/performance từ SHIFT-R/director-agent và zhangzhangco/film-production-skills (plan-camera-shots); viết lại độc lập.
- License: MIT (SHIFT-R/director-agent; zhangzhangco/film-production-skills) — giữ notice khi phân phối.
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/director--blocking-staging.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill director--blocking-staging. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.
