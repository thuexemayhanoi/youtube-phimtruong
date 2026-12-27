---
name: lens-focal-choice
description: "Chọn tiêu cự camera ảo tương đương (góc nhìn) theo không gian, nén lớp và cảm xúc cảnh."
---

# lens-focal-choice (cinematographer)

## Mục đích
Dịch lựa chọn ống kính quay thật thành góc nhìn/parallax khả thi cho asset 2D nhiều lớp.

## Đầu vào
- Shot list, blocking, độ sâu lớp bối cảnh
- Ý định không gian: rộng thoáng hay nén chật
- Asset nền có đủ độ phân giải cho góc rộng/cận

## Đầu ra
- Bảng tiêu cự tương đương từng shot (24/35/50/85mm quy ước) + lý do
- Giới hạn méo hình và độ nén lớp chấp nhận được
- Phương án thay khi asset không đủ nét/rộng

## Quy trình
1. Quy ước: 24mm lập địa lý rộng, 35mm kể chuyện tự nhiên, 50mm trung tính, 85mm nén/cô lập.
2. Góc rộng chỉ khi nền đủ chi tiết ở 720p; nền yếu thì thu hẹp khung.
3. Tiêu cự dài nén núi-nước gần nhau cho cảm giác đối đầu không lối thoát.
4. Không đổi tiêu cự giữa shot kề cùng hành động trừ khi cố ý gây sốc, ghi lý do.
5. Kiểm méo mặt ở cận cảnh góc rộng: cấm trừ hiệu ứng hài/sợ có chủ đích.
6. Ghi tiêu cự vào shot list để post/parallax dùng cùng giả định.

## Quy tắc riêng pilot
- Zoom số trên asset 480p không phải đổi tiêu cự thật; ghi rõ crop và giới hạn nét.
- Đại cảnh Tản Viên 24mm cần plate rộng; thiếu plate thì ghép panorama, không kéo giãn hình.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Tiêu cự quy ước rõ từng shot | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Lý do không gian/cảm xúc khớp | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Nền đủ nét cho góc chọn | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Không đổi tiêu cự vô cớ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Crop/zoom ghi trung thực | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Ghi 'lens đẹp' không đo được.
- Góc rộng trên nền mờ vỡ hình.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng lens/look-alike pairs từ AustinZ21/cinematic-skills và Benitoow/cinema-skills (cột lens); dịch sang camera ảo độc lập.
- License: MIT (AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE; Benitoow/cinema-skills).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/cinematographer--lens-focal-choice.json).
- Chạy python scripts/skill_qa.py --skill cinematographer--lens-focal-choice. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
