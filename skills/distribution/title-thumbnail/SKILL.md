---
name: title-thumbnail
description: Viết tiêu đề và thiết kế thumbnail trung thực, đọc rõ trên điện thoại.
version: 1.0.0
department: distribution
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Tiêu đề và thumbnail (`title-thumbnail`)

## Mục đích
Tạo cặp tiêu đề–thumbnail khiến người xem hiểu ngay đây là phim Sơn Tinh–Thủy Tinh và muốn bấm xem, không lừa nội dung.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Cụm SEO chính; tóm tắt phim và khoảnh khắc mạnh nhất
- Keyframe/asset đã duyệt trong thư viện 800 (ưu tiên mặt nhân vật rõ)
- Quy định kênh: số chữ trên thumbnail, phong cách màu/chữ

## Đầu ra
- 3–5 phương án tiêu đề kèm lý do chọn
- Thumbnail 1280×720 từ keyframe thật của phim + bản xem thử cỡ điện thoại
- Phương án dự phòng để thử nghiệm sau khi có số liệu

## Quy trình
1. Viết tiêu đề chứa cụm chính ở đầu, ngắn gọn, nêu rõ đây là phim/hoạt hình kể truyện.
2. Thumbnail chỉ dùng hình thật trong phim: nhân vật chính lớn, tương phản cao, tối đa 3–4 chữ lớn.
3. Tiêu đề và thumbnail bổ sung nhau, không lặp nguyên văn cùng một câu.
4. Thu nhỏ xem thử cỡ feed/điện thoại: chữ và mặt nhân vật còn đọc/nhận ra không.
5. Loại phương án hứa cảnh không có trong phim hoặc dùng mặt nhân vật không xuất hiện.
6. Trình phương án để duyệt; chưa duyệt thì không đăng, không tự thay thumbnail đang chạy.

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
- [ ] Tiêu đề rõ, chứa cụm chính, không clickbait (0–2)
- [ ] Thumbnail đọc rõ ở cỡ điện thoại (0–2)
- [ ] Hình thật trong phim, nhân vật nhận diện được (0–2)
- [ ] Tiêu đề–thumbnail bổ sung nhau (0–2)
- [ ] Có phương án dự phòng và lý do chọn (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: youtube-skill.md (titles/thumbnails) + full-production.md (packaging-lead/yt-package); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/distribution--title-thumbnail.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill distribution--title-thumbnail. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
