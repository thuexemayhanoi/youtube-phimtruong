---
name: lighting-design
description: "Thiết kế ánh sáng theo cảnh cho asset tĩnh/keyframe: hướng, độ tương phản, thời điểm và cảm xúc."
---

# lighting-design (cinematographer)

## Mục đích
Khóa sơ đồ sáng để asset vẽ/ghép nhiều đợt vẫn cùng một thế giới, kể cảm xúc bằng sáng-tối.

## Đầu vào
- Beat/cảm xúc cảnh, thời điểm trong ngày theo kịch bản
- Bối cảnh + palette color script
- Asset nhân vật và hướng sáng hiện tại của chúng

## Đầu ra
- Sơ đồ sáng: nguồn chính/phụ, hướng, độ cứng, tỉ lệ tương phản
- Bảng sáng theo shot/beat và điểm đổi sáng
- Yêu cầu sửa asset lệch hướng sáng

## Quy trình
1. Chọn một nguồn chính duy nhất mỗi cảnh (mặt trời, đuốc, sáng phản chiếu mặt nước).
2. Ghi hướng sáng bằng vị trí khung (trái-trên, phải-thấp) để họa sĩ/ghép lớp làm theo.
3. Đặt tương phản theo cảm xúc: lễ hội sáng đều, đối đầu tương phản cao, lũ xám lạnh.
4. Đổi sáng phải có nguyên nhân thấy được: mây che, đuốc tắt, nước dâng phản sáng.
5. Kiểm mặt nhân vật chính không chìm tối ở 480p trừ khi cố ý giấu.
6. Đối chiếu asset tái dùng: asset sáng trái đặt vào cảnh sáng phải phải lật/ghi sửa.

## Quy tắc riêng pilot
- Không hứa relight phức tạp trên asset phẳng; ưu tiên chọn asset đúng sáng hoặc overlay gradient nhẹ.
- Sáng mặt nước lũ là sáng lạnh từ dưới lên, dùng tiết chế để không thành phim kinh dị.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Một nguồn chính rõ hướng | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Tương phản khớp cảm xúc | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Đổi sáng có nguyên nhân | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Mặt chủ thể đọc được | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Asset lệch sáng bị cờ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Mỗi shot một hướng sáng khác nhau vô cớ.
- Tối nghệ thuật đến mức mất hành động.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng cinematography/light từ SHIFT-R/director-agent và AustinZ21/cinematic-skills; sơ đồ sáng asset 2D viết độc lập.
- License: MIT (SHIFT-R/director-agent; AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/cinematographer--lighting-design.json).
- Chạy python scripts/skill_qa.py --skill cinematographer--lighting-design. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
