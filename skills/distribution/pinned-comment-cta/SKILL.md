---
name: pinned-comment-cta
description: Soạn bình luận ghim và lời kêu gọi tương tác lịch sự cho pilot.
version: 1.0.0
department: distribution
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Bình luận ghim và CTA (`pinned-comment-cta`)

## Mục đích
Mở cuộc trò chuyện quanh truyện Sơn Tinh–Thủy Tinh và hướng người xem tới nội dung liên quan đã duyệt.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Nội dung phim và điểm thảo luận hay: lễ vật, lựa chọn của Vua Hùng
- Liên kết/playlist đã duyệt nếu muốn giới thiệu
- Quy định kênh về trả lời bình luận và xử lý spam

## Đầu ra
- Bình luận ghim đề xuất kèm phương án dự phòng
- Kế hoạch trả lời bình luận những ngày đầu sau đăng
- Danh sách mẫu trả lời ngắn cho câu hỏi thường gặp

## Quy trình
1. Đặt một câu hỏi mở dễ trả lời, gắn với truyện: lễ vật nào khó nhất, ai xứng đáng hơn.
2. CTA nhẹ nhàng: xem tiếp, chia sẻ cho người thích truyện Việt; không xin like/subscribe dồn dập.
3. Chỉ chèn liên kết đã duyệt và thật sự liên quan; kiểm tra liên kết mở được.
4. Soạn sẵn trả lời cho câu hỏi về nguồn truyện, thời lượng, phụ đề, phần tiếp theo.
5. Ghim bình luận sau khi video công khai và đã được duyệt nội dung ghim.
6. Theo dõi bình luận spam/xúc phạm theo quy định kênh, không tranh cãi với người xem.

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
- [ ] Câu hỏi mở gắn đúng nội dung phim (0–2)
- [ ] CTA lịch sự, không spam xin tương tác (0–2)
- [ ] Liên kết đã duyệt và mở được (0–2)
- [ ] Có mẫu trả lời câu hỏi thường gặp (0–2)
- [ ] Kế hoạch theo dõi bình luận rõ ràng (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: full-production.md (yt-comment) + alterlab.md (community-manager, tham khảo); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/distribution--pinned-comment-cta.json).
- Chạy python scripts/skill_qa.py --skill distribution--pinned-comment-cta. PASS fixture không phải PASS media thực.
