---
name: shorts-trailer
description: Cắt Shorts/trailer dọc 9:16 từ phim chính để giới thiệu pilot.
version: 1.0.0
department: distribution
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Shorts và trailer (`shorts-trailer`)

## Mục đích
Tạo đoạn ngắn dọc giới thiệu phim dài, giữ một khoảnh khắc mạnh và dẫn người xem về video chính sau khi được duyệt.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Bản phim chính đã khóa + EDL/transcript để chọn đoạn
- Khoảnh khắc ứng viên: thách cưới, lũ dâng, giao tranh
- Quy định kênh: độ dài Shorts, phụ đề cháy hay rời, CTA

## Đầu ra
- Bản Shorts/trailer 9:16, 480–720p, 24fps kèm phụ đề
- Tiêu đề/mô tả ngắn cho Shorts và liên kết video chính (khi đã duyệt)
- Danh sách đoạn đã dùng để tránh cắt trùng nhiều Shorts giống nhau

## Quy trình
1. Chọn một khoảnh khắc duy nhất có đầu–cuối rõ trong dưới 60 giây, mở đầu vào thẳng điểm tò mò.
2. Reframe 9:16 giữ mặt nhân vật và hành động chính; không kéo giãn hình làm méo nhân vật.
3. Phụ đề chữ lớn, ít chữ mỗi dòng, đúng chính tả tên riêng.
4. Kết bằng câu dẫn về phim đầy đủ, không hứa nội dung Shorts không có.
5. Xuất 720p/24fps tối đa cho bản dọc; kiểm tra an toàn vùng chữ trên điện thoại.
6. Trình duyệt trước khi đăng; không cắt hàng loạt Shorts na ná nhau gây spam kênh.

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
- [ ] Một khoảnh khắc rõ, hook ngay đầu (0–2)
- [ ] Reframe 9:16 không méo, giữ nhân vật (0–2)
- [ ] Phụ đề đọc rõ trên điện thoại (0–2)
- [ ] CTA trung thực về phim chính (0–2)
- [ ] Không trùng lặp/spam nhiều bản giống nhau (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: full-production.md (yt-shorts/reframe-social) + youtube-skill.md (Shorts); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/distribution--shorts-trailer.json).
- Chạy python scripts/skill_qa.py --skill distribution--shorts-trailer. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
