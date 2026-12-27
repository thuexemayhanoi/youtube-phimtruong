---
name: visual-storytelling
description: "Kể chuyện bằng hình: motif thị giác, ẩn dụ, nhịp hình và thông tin không lời cho pilot 45 phút."
---

# visual-storytelling (director)

## Mục đích
Đảm bảo khán giả hiểu xung đột núi–nước ngay cả khi tắt tiếng, bằng motif lặp có biến đổi.

## Đầu vào
- Beat sheet toàn phim hoặc một hồi
- Color script + danh mục bối cảnh/asset motif
- Thông điệp cảnh: khán giả phải hiểu/cảm gì sau cảnh

## Đầu ra
- Bản đồ motif: hình ảnh lặp, lần xuất hiện, biến đổi ý nghĩa
- Danh sách shot kể chuyện không lời (insert, phản ứng, hệ quả)
- Kiểm tra tắt tiếng: 3 câu tóm tắt khán giả rút ra được

## Quy trình
1. Chọn tối đa 3 motif chính (núi cao dần, mực nước, lễ vật chín) — nhiều hơn sẽ loãng.
2. Mỗi motif xuất hiện ít nhất 3 lần: lập, biến đổi, trả bài ở cao trào/kết.
3. Ưu tiên cho thấy hệ quả (ruộng ngập, dân dời nhà) thay vì chỉ hai thần đánh nhau.
4. Thiết kế tương phản hình: tĩnh/động, khô/ướt, cao/thấp theo từng hồi.
5. Viết kiểm tra tắt tiếng; nếu không hiểu ai thắng/thua vì sao, thêm shot hệ quả.
6. Ghi motif vào shot list để không bị cắt như shot trang trí.

## Quy tắc riêng pilot
- Motif mực nước phải đọc được ở 480p: vạch nước trên cột nhà/cây, không chỉ sóng nhỏ.
- Không dùng biểu tượng cần chú thích dài; hình phải tự kể.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Motif ≤3, có lập-biến-trả | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Hệ quả thấy được, không chỉ đối đầu | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Kiểm tra tắt tiếng đạt | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Tương phản hình theo hồi rõ | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Motif được bảo vệ trong shot list | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Trang trí đẹp nhưng không mang thông tin.
- Motif xuất hiện một lần rồi biến mất.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng phân tích kịch tính/hình ảnh từ SHIFT-R/director-agent và AustinZ21/cinematic-skills (cheat-sheet cảm xúc); viết lại độc lập.
- License: MIT (SHIFT-R/director-agent; AustinZ21/cinematic-skills + credit Adrian Punk theo NOTICE).
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/director--visual-storytelling.json).
- Chạy python scripts/skill_qa.py --skill director--visual-storytelling. PASS fixture không phải PASS media thực.
