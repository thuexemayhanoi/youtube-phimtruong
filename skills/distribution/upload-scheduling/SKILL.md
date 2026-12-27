---
name: upload-scheduling
description: Chuẩn bị gói tải lên/lên lịch YouTube có cổng duyệt của con người.
version: 1.0.0
department: distribution
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Tải lên và lên lịch (`upload-scheduling`)

## Mục đích
Đưa video lên kênh đúng metadata, đúng thời điểm đã duyệt, và tuyệt đối không tự đăng khi chưa được duyệt.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- File xuất chuẩn đã QC + checksum; thumbnail, SRT, mô tả/tag đã duyệt
- Khai báo: nhãn nội dung AI, made-for-kids, quyền nhạc/hình
- Lịch đăng đề xuất và người duyệt cuối cùng

## Đầu ra
- Gói upload hoàn chỉnh sẵn sàng trình duyệt (checklist từng trường)
- Video ở trạng thái riêng tư/không công khai chờ duyệt, hoặc lịch đã duyệt
- Biên bản: ai duyệt, duyệt lúc nào, đăng/lên lịch lúc nào

## Quy trình
1. Đối chiếu file tải lên với checksum bản QC, tránh nhầm phiên bản cũ.
2. Điền đủ trường: tiêu đề, mô tả, chapter, tag, thumbnail, phụ đề, playlist nếu có.
3. Khai báo trung thực nhãn AI và đối tượng trẻ em theo quyết định đã ghi, không tự đoán.
4. Tải lên ở trạng thái riêng tư/không công khai trước; xem lại bản trên nền tảng để bắt lỗi nén/phụ đề.
5. Chỉ chuyển công khai hoặc chốt lịch sau khi có duyệt rõ ràng của người phụ trách.
6. Ghi biên bản đăng và kiểm tra lại liên kết sau khi công khai; lỗi thì ẩn sửa, không đăng trùng.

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
- [ ] Đúng file/checksum, đủ metadata (0–2)
- [ ] Khai báo AI/đối tượng trung thực (0–2)
- [ ] Có duyệt rõ ràng trước khi công khai (0–2)
- [ ] Xem lại bản trên nền tảng trước giờ đăng (0–2)
- [ ] Biên bản đăng truy vết được (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: youtube-skill.md (upload có cổng duyệt, bỏ đường vendor) + full-production.md (distribution-lead); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/distribution--upload-scheduling.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill distribution--upload-scheduling. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.
