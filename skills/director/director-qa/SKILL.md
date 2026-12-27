---
name: director-qa
description: "Cổng QA đạo diễn cuối cảnh/hồi: chấm chất lượng kể chuyện tách khỏi khả thi sản xuất."
---

# director-qa (director)

## Mục đích
Cho điểm minh bạch /10 và quyết định PASS/HOLD trước khi chuyển khâu, tránh duyệt cảm tính.

## Đầu vào
- Breakdown, shot list, blocking, performance, animatic đã review
- Báo cáo continuity và danh sách asset HOLD
- Tiêu chí hồi/phim: thông điệp, nhịp, motif

## Đầu ra
- Phiếu điểm 2 trục: chất lượng đạo diễn /10 và khả thi sản xuất /10
- Danh sách điều kiện sửa bắt buộc nếu HOLD
- Chữ ký duyệt phạm vi: cảnh nào PASS, cảnh nào chưa

## Quy trình
1. Chấm trục kể chuyện: rõ xung đột, cảm xúc, motif, nhịp, kết cảnh có hệ quả.
2. Chấm trục khả thi riêng: asset sẵn, độ phức tạp, motion đòi hỏi, thời gian CPU ước lượng.
3. Không bù điểm: kể hay nhưng không làm nổi vẫn HOLD kèm phương án hạ cấp.
4. Mỗi điểm trừ phải chỉ vào ID shot/beat cụ thể, cấm nhận xét chung chung.
5. HOLD phải kèm việc sửa đo được và người/khâu chịu trách nhiệm.
6. Lưu phiếu QA cùng phiên bản tài liệu đã chấm để truy vết.

## Quy tắc riêng pilot
- PASS đạo diễn khi trục kể chuyện ≥7/10 và không lỗi nặng continuity.
- Asset HOLD chín chi tiết chặn PASS cảnh lễ vật dù các trục khác cao.

## Ràng buộc chung (bắt buộc)
- CPU-first: ưu tiên văn bản, bảng, keyframe và ghép lớp nhẹ; không render hàng loạt khi chưa duyệt animatic/keyframe.
- Độ phân giải duyệt 480p, chính 720p, trần 1080p; 24fps. Nâng nét chỉ sau khi khóa nhịp/bố cục.
- Pilot Sơn Tinh–Thủy Tinh 45 phút, thư viện asset mục tiêu 800; mọi quyết định phải tái dùng được, ghi ID asset/shot.
- Không mua API, không gọi dịch vụ tạo hình/video trả phí trong skill này; cần công cụ ngoài phải xin duyệt riêng.
- Trung thực chuyển động: chưa có motion thật thì ghi KEYFRAME-READY hoặc MOTION-HOLD, không gọi pan/zoom là diễn xuất.

## QA gate (/10, PASS ≥ 7)

| Tiêu chí | Điểm | Cách kiểm |
|---|---:|---|
| Hai trục điểm tách bạch | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Điểm trừ gắn ID cụ thể | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Không bù điểm giữa hai trục | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| HOLD kèm việc sửa đo được | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |
| Phiếu QA truy vết phiên bản | 0-2 | Đối chiếu đầu ra với đầu vào và ID liên quan |

- Tổng 10 điểm; PASS khi ≥7 và không có tiêu chí nào 0 điểm ở trục an toàn/liên tục.
- Dưới 7: ghi việc sửa cụ thể theo ID, sửa rồi chấm lại; không tự hạ chuẩn để qua cổng.

## Lỗi thường gặp
- Một điểm tổng che giấu khả thi kém.
- HOLD không nói sửa gì để đạt.

## Bàn giao
- Ghi phiên bản tài liệu, ID cảnh/shot/asset liên quan và trạng thái PASS/HOLD khi chuyển khâu.
- Việc chưa quyết ghi OPEN QUESTION kèm người quyết, không tự điền giả định thành sự thật.
- Đầu ra lưu cùng manifest/checkpoint của batch, không để rời trong chat.

## Nguồn cảm hứng & license
- Cảm hứng director-review/quality-checklist và tách directorial quality vs feasibility từ SHIFT-R/director-agent; thang điểm viết độc lập.
- License: MIT (SHIFT-R/director-agent) — giữ copyright/permission notice.
- File này viết độc lập, không sao chép văn bản/code của nguồn; chỉ học cấu trúc khái niệm qua bản research nội bộ.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/director--director-qa.json).
- Chạy python scripts/skill_qa.py --skill director--director-qa. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
