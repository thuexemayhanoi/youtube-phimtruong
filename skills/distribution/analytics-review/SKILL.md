---
name: analytics-review
description: Đọc analytics sau đăng để rút bài học cho video truyện tiếp theo.
version: 1.0.0
department: distribution
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Đọc số liệu (`analytics-review`)

## Mục đích
Biến số liệu CTR, thời gian xem và retention thành quyết định cụ thể, tránh sửa video theo cảm tính hay số liệu quá sớm.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Số liệu kênh sau đăng: CTR, lượt xem, thời gian xem, retention theo mốc
- Metadata đã đăng: tiêu đề/thumbnail/mô tả và thời điểm đăng
- Mốc so sánh: video truyện trước của kênh nếu có

## Đầu ra
- Báo cáo ngắn: điều gì tốt, điều gì yếu, bằng chứng số liệu
- Đề xuất 1–3 thay đổi cho video sau (không sửa ồ ạt video đang chạy)
- Danh sách giả thuyết cần kiểm chứng ở video tiếp theo

## Quy trình
1. Chờ đủ dữ liệu tối thiểu vài ngày trước khi kết luận; ghi rõ khoảng thời gian đọc số liệu.
2. Đọc CTR cùng tiêu đề/thumbnail, đọc retention cùng chapter để tìm đoạn người xem rời đi.
3. Đối chiếu đoạn tụt retention với EDL: đoạn đó dài, thiếu thoại hay chuyển cảnh khó hiểu.
4. Phân biệt vấn đề đóng gói (ít người bấm) với vấn đề nội dung (bấm rồi bỏ sớm).
5. Đề xuất thay đổi nhỏ, đo được cho video sau; thay thumbnail/tiêu đề video đang chạy phải được duyệt.
6. Lưu báo cáo kèm số liệu gốc để lần sau so sánh cùng chuẩn.

## Lưu ý vận hành và bàn giao
- Làm việc trên bản sao/phiên bản mới, giữ nguyên đầu vào đã khóa để đối chiếu khi có tranh cãi.
- Ghi lại quyết định quan trọng kèm timecode hoặc asset ID, tránh ghi chú chung chung không truy vết được.
- Gặp thiếu dữ liệu thì báo rõ thiếu gì và ảnh hưởng ra sao, không tự bịa nội dung, số liệu hay quyền sử dụng.
- Ưu tiên sửa ở khâu gốc (asset, thoại, EDL) thay vì vá ở khâu cuối khiến lỗi lặp lại ở bản sau.
- Bàn giao kèm: đầu ra chính, điểm QA, bằng chứng kiểm tra và danh sách việc còn tồn đọng nếu có.
- Người nhận bàn giao xác nhận đã mở/kiểm tra được file trước khi khâu này coi như hoàn thành.
- Mọi thay đổi sau khi đã PASS phải tăng phiên bản và chấm QA lại phần bị ảnh hưởng.

## QA gate (thang 10, PASS ≥ 7)
Chấm mỗi tiêu chí 0–2 điểm (0 = thiếu/sai, 1 = đạt một phần, 2 = đạt đầy đủ có bằng chứng):
- [ ] Đọc số liệu đủ thời gian, ghi rõ khoảng đo (0–2)
- [ ] Liên kết CTR↔đóng gói, retention↔nội dung (0–2)
- [ ] Tìm được đoạn tụt cụ thể theo timecode (0–2)
- [ ] Đề xuất ít, đo được, có giả thuyết (0–2)
- [ ] Không tự sửa video đang chạy khi chưa duyệt (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: youtube-skill.md (đọc kết quả sau đăng) + full-production.md (yt-retention/yt-audit); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/distribution--analytics-review.json).
- Chạy python scripts/skill_qa.py --skill distribution--analytics-review. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
