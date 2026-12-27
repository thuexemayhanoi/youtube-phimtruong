---
name: youtube-seo
description: Nghiên cứu cụm tìm kiếm và định vị SEO trung thực cho video pilot.
version: 1.0.0
department: distribution
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# SEO YouTube (`youtube-seo`)

## Mục đích
Giúp người xem tìm thấy phim qua cụm từ họ thật sự gõ, mà không hứa hẹn quá nội dung hay dùng thủ thuật spam.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Nội dung video đã khóa: tóm tắt, transcript/phụ đề, đối tượng xem
- Danh sách cụm từ ứng viên tiếng Việt quanh Sơn Tinh–Thủy Tinh
- Quy định kênh: ngôn ngữ, nhãn nội dung AI, đối tượng trẻ em hay không

## Đầu ra
- Bảng cụm tìm kiếm ưu tiên kèm ý định người xem
- Khuyến nghị cụm chính/phụ cho tiêu đề, mô tả, tag
- Danh sách cụm bị loại vì sai nội dung hoặc gây hiểu lầm

## Quy trình
1. Liệt kê cụm từ từ chính nội dung phim trước: tên truyện, nhân vật, lễ vật, bài học.
2. Phân loại ý định: xem phim, học truyện, kể cho trẻ, tìm bản hoạt hình.
3. Chọn 1 cụm chính và 2–3 cụm phụ khớp thật với video; không nhồi từ khóa.
4. Kiểm tra tiêu đề/mô tả/tag dùng cụm đã chọn một cách tự nhiên, đọc như câu người viết.
5. Loại cụm giật gân sai sự thật, cụm thương hiệu của kênh khác và cụm không liên quan.
6. Ghi lại lý do chọn để sau này đối chiếu analytics, không đổi SEO theo cảm tính.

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
- [ ] Cụm từ khớp nội dung thật, không clickbait (0–2)
- [ ] Ý định tìm kiếm rõ cho từng cụm (0–2)
- [ ] Dùng tự nhiên trong tiêu đề/mô tả/tag (0–2)
- [ ] Không spam/nhồi từ khóa (0–2)
- [ ] Có lý do chọn để đối chiếu analytics (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: youtube-skill.md (search phrase/SEO) + full-production.md (yt-seo); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/distribution--youtube-seo.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill distribution--youtube-seo. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
