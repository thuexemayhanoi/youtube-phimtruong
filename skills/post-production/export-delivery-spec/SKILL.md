---
name: export-delivery-spec
description: Khóa thông số xuất bản CPU-first và QC trước bàn giao pilot.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Xuất bản và bàn giao (`export-delivery-spec`)

## Mục đích
Xuất đúng một bản chuẩn xem/phát hành nhẹ cho CPU, tránh render thừa và đảm bảo file bàn giao kiểm chứng được.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Bản dựng/mix/grade/phụ đề đã khóa và qua QA từng khâu
- Thông số đích đã duyệt: độ phân giải, fps, codec, loudness, phụ đề
- Danh sách đích đến: xem nội bộ, YouTube (sau duyệt), lưu trữ

## Đầu ra
- File xuất chuẩn kèm báo cáo QC (thông số thực đo)
- Checksum/dung lượng/thời lượng để đối chiếu khi bàn giao
- Danh sách lỗi QC và quyết định sửa hay chấp nhận có ghi lý do

## Quy trình
1. Khóa preset: 720p/24fps H.264 cho bản chính, 480p cho bản xem nháp; chỉ lên 1080p khi được duyệt riêng.
2. Xuất thử đoạn ngắn đại diện (có lũ, thoại, nhạc) để kiểm tra chất lượng trước khi xuất toàn bộ 45 phút.
3. Không render hàng loạt nhiều biến thể; mỗi lần xuất phải có mục đích và người duyệt rõ ràng.
4. QC file xuất: độ phân giải, fps, thời lượng, loudness, peak, phụ đề đi kèm, không khung đen/âm thanh câm bất thường.
5. Đặt tên file theo quy ước dự án kèm ngày/phiên bản; tính checksum và ghi vào biên bản bàn giao.
6. Chỉ bàn giao khi QC đạt; file lỗi thì sửa ở khâu gốc, không vá bằng cách xuất lại mù quáng.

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
- [ ] Đúng preset 720p/24fps (hoặc bản đã duyệt) (0–2)
- [ ] Hình/tiếng/phụ đề QC đạt, có số đo (0–2)
- [ ] Không render thừa/hàng loạt (0–2)
- [ ] Tên file, checksum, phiên bản rõ ràng (0–2)
- [ ] Biên bản bàn giao truy vết được (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: cinema-skills.md (export-checklist) + full-production.md (distribution-lead); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/post-production--export-delivery-spec.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill post-production--export-delivery-spec. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
