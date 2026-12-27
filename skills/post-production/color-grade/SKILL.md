---
name: color-grade
description: Chỉnh màu SDR Rec.709 nhất quán theo beat cho pilot 720p/24fps.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Chỉnh màu (`color-grade`)

## Mục đích
Thống nhất màu sắc giữa các asset/keyframe, giữ palette núi rừng–lũ–hòa giải và da/mặt nhân vật tự nhiên trên YouTube.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Bản dựng khóa + cut-list/EDL; keyframe/asset đã duyệt
- Color script/palette theo hồi nếu có; ảnh tham chiếu đã duyệt
- Thông số đích: SDR Rec.709, 720p (tối đa 1080p), 24fps

## Đầu ra
- Bản grade nháp 720p/24fps kèm ảnh trước/sau từng hồi
- Ghi chú look/LUT nội bộ và thông số đã dùng để tái lập
- Danh sách shot lệch màu cần sửa asset gốc thay vì ép grade

## Quy trình
1. Kiểm tra shot gốc: shot nào sai sáng/màu nặng thì báo sửa asset, không dùng grade che lỗi.
2. Cân bằng trắng/sáng cho từng shot về cùng chuẩn trước khi áp look cảm xúc.
3. Áp palette theo hồi: núi rừng xanh ấm, lũ xám lạnh, giao tranh tương phản cao, kết ấm lại.
4. So sánh shot kề nhau trong cùng cảnh để tránh nhảy màu khi cắt.
5. Kiểm tra trên proxy 720p và màn hình thường; tránh bão hòa quá mức làm mất chi tiết.
6. Ghi lại thông số/LUT nội bộ theo phiên bản để grade tiếp các đoạn sau nhất quán.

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
- [ ] Nhất quán màu giữa shot kề nhau (0–2)
- [ ] Palette đúng beat cảm xúc từng hồi (0–2)
- [ ] Da/mặt nhân vật tự nhiên (0–2)
- [ ] Đúng SDR Rec.709, không cháy sáng/mất chi tiết (0–2)
- [ ] Thông số tái lập được (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: cinema-skills.md (color-script) + full-production.md (colorist/color-grade); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/post-production--color-grade.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill post-production--color-grade. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
