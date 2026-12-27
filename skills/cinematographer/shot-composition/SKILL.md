---
name: shot-composition
description: "Bố cục khung hình 16:9 cho asset nhiều lớp: điểm nhìn, cân bằng, khoảng trống và lớp sâu."
---

# shot-composition (cinematographer)

## Mục đích
Tạo khung hình đọc rõ chủ thể ở 480-720p, đẹp ở 1080p, không phụ thuộc chi tiết nhỏ.

## Đầu vào
- Shot list + blocking + asset lớp tiền/trung/hậu
- Tỉ lệ khung đích và vùng an toàn phụ đề
- Motif/điểm neo cần thấy trong khung

## Đầu ra
- Mô tả bố cục từng shot: chủ thể ở đâu, lớp nào, khoảng trống hướng nào
- Quy tắc bố cục cảnh (đường chéo núi, ngang mặt nước...)
- Cờ khung rối/che chủ thể kèm cách sửa

## Quy trình
1. Đặt chủ thể theo lưới ba phần nhưng phá lưới có lý do khi cần bất ổn.
2. Chừa khoảng trống phía hướng nhìn/di chuyển; nhân vật không đâm vào mép khung.
3. Tách chủ thể khỏi nền bằng tương phản sáng/màu, kiểm ở kích thước 480p thu nhỏ.
4. Dùng lớp tiền cảnh làm khung trong khung chỉ khi không che hành động.
5. Đường dẫn mắt: sông, sườn núi, hàng người dẫn về chủ thể chính.
6. Kiểm vùng phụ đề dưới khung không chứa chi tiết kể chuyện bắt buộc.

## Quy tắc riêng pilot
- Chi tiết chín ngà/cựa phải nằm ngoài vùng phụ đề và đủ lớn đếm được.
- Bố cục lũ: mặt nước là đường ngang chủ đạo, núi là đường chéo phá vỡ.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Chủ thể đọc rõ ở 480p | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Khoảng trống hướng nhìn đúng | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Tách nền bằng tương phản | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Đường dẫn mắt có chủ đích | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Vùng phụ đề an toàn | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Nhồi mọi asset vào một khung cho 'đầy'.
- Chủ thể dính mép hoặc bị lớp trước che.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng composition/cheat-sheet từ AustinZ21/cinematic-skills (shot-director); quy tắc lớp 2D viết độc lập.
- License: MIT (AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/cinematographer--shot-composition.json).
- Chạy python scripts/skill_qa.py --skill cinematographer--shot-composition. PASS fixture không phải PASS media thực.
