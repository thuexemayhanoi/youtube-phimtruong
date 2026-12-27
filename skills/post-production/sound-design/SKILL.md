---
name: sound-design
description: Thiết kế lớp SFX/ambience nguyên bản đồng bộ hình cho pilot.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Thiết kế âm thanh (`sound-design`)

## Mục đích
Dựng không gian âm thanh núi rừng, sông nước, lũ và giao tranh bằng âm thanh nguyên bản/tự tạo, nâng cảm xúc mà không lấn thoại.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Cut-list/EDL khóa; bản dựng proxy có timecode
- Bảng beat cảm xúc và điểm cần nhấn âm thanh
- Thư viện SFX/ambience nguyên bản của dự án (ghi nguồn từng file)

## Đầu ra
- Cue sheet: timecode, lớp âm thanh, nguồn file, mức ưu tiên
- Stem SFX/ambience riêng, sẵn sàng đưa vào mix
- Danh sách âm thanh còn thiếu và cách tự tạo/ghi âm thay thế

## Quy trình
1. Đọc EDL, đánh dấu điểm sync bắt buộc: sấm, nước dâng, voi/ngựa/gà xuất hiện, va chạm.
2. Chia lớp: ambience nền, Foley hành động, hiệu ứng nhấn, khoảng lặng có chủ đích.
3. Chỉ dùng âm thanh nguyên bản/tự ghi/tự tổng hợp; file nào không rõ quyền thì loại, không lấy từ thư viện lạ.
4. Đặt cue theo frame 24fps, kiểm tra sync trên proxy 480p trước khi render bản đẹp.
5. Giữ khoảng trống cho thoại: SFX lớn không trùng câu thoại then chốt.
6. Xuất stem riêng và cue sheet; ghi rõ file nào là bản tạm cần thay.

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
- [ ] Sync đúng điểm hình quan trọng (0–2)
- [ ] Lớp âm thanh có chiều sâu, không rối (0–2)
- [ ] 100% âm thanh nguyên bản, rõ nguồn (0–2)
- [ ] Không lấn thoại (0–2)
- [ ] Cue sheet truy vết được theo EDL (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: alterlab.md (sound-designer/sound-effects) + full-production.md (sound-designer); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/post-production--sound-design.json).
- Chạy python scripts/skill_qa.py --skill post-production--sound-design. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
