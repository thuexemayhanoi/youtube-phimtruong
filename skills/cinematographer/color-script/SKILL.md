---
name: color-script
description: "Xây color script pilot: palette, tương phản và bão hòa theo hồi/beat, chuẩn SDR Rec.709."
---

# color-script (cinematographer)

## Mục đích
Khóa hành trình màu núi–nước để 120 asset pilot và thư viện 800 cùng một hệ màu kể chuyện.

## Đầu vào
- Beat sheet toàn phim/hồi và cảm xúc từng đoạn
- Asset mẫu PASS đại diện bối cảnh/nhân vật
- Đích phát hành YouTube SDR Rec.709

## Đầu ra
- Bảng color script: đoạn | màu chủ đạo | màu nhấn | tương phản | bão hòa | ý nghĩa
- Swatch mô tả bằng tên màu + mã hex tham chiếu
- Quy tắc màu nhân vật/motif không đổi xuyên phim

## Quy trình
1. Chia phim thành đoạn cảm xúc, mỗi đoạn 1 màu chủ đạo + 1 màu nhấn tối đa.
2. Hành trình mặc định pilot: xanh núi ấm → xám lũ lạnh → vàng lễ hội → xanh dịu sau lũ.
3. Giữ màu nhận diện nhân vật ổn định; đổi màu môi trường, không đổi màu trang phục khóa.
4. Kiểm cặp màu chủ đạo/nhấn đọc được khi thu nhỏ và trên màn hình rẻ.
5. Ghi hex tham chiếu cho họa sĩ/grade, nhưng duyệt bằng mắt trên asset mẫu thật.
6. Cờ asset lệch palette nặng vào danh sách sửa/grade lại.

## Quy tắc riêng pilot
- Không grade HDR cho pilot; khóa SDR Rec.709, tránh màu neon vỡ trên YouTube.
- Màu nước lũ là xanh xám đục, không xanh ngọc du lịch.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Palette theo đoạn cảm xúc rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Màu nhân vật khóa ổn định | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Hex + asset mẫu đối chiếu | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Đọc được ở màn hình nhỏ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Asset lệch palette bị cờ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Mỗi cảnh một palette đẹp riêng, phim vỡ hệ màu.
- Màu nhấn nhiều đến mức không còn nhấn.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng color-script từ Benitoow/cinema-skills; hành trình màu Sơn Tinh–Thủy Tinh viết độc lập.
- License: MIT (Benitoow/cinema-skills) — giữ copyright/permission notice.
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/cinematographer--color-script.json).
- Chạy python scripts/skill_qa.py --skill cinematographer--color-script. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
