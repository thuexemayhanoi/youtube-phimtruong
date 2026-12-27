---
name: voice-dialogue-mix
description: Làm sạch, cân bằng và mix thoại/lời dẫn tiếng Việt rõ chữ cho pilot.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Mix thoại và lời dẫn (`voice-dialogue-mix`)

## Mục đích
Đảm bảo mọi câu thoại/lời dẫn nghe rõ trên loa điện thoại lẫn tai nghe, giữ đúng tên riêng và cảm xúc nhân vật.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Bản thu thoại/voiceover gốc + kịch bản thoại đã khóa
- Stem nhạc và SFX; EDL để biết vị trí từng câu
- Danh sách tên riêng: Sơn Tinh, Thủy Tinh, Tản Viên, Vua Hùng, Mỵ Nương

## Đầu ra
- Stem thoại đã làm sạch, cân mức theo từng nhân vật
- Bản mix nháp kèm báo cáo loudness/peak
- Danh sách câu thu lỗi, đọc sai tên riêng cần thu lại

## Quy trình
1. Nghe kiểm toàn bộ, đánh dấu câu rè, vỡ tiếng, đọc sai dấu/tên riêng.
2. Cắt khoảng lặng thừa và tiếng ồn miệng, giữ nhịp thở tự nhiên, không cắt cụt đuôi câu.
3. Cân mức thoại giữa các nhân vật, nén nhẹ để câu nhỏ vẫn rõ, tránh bóp méo giọng.
4. Ducking nhạc/SFX dưới thoại khoảng 6–10 dB tại câu quan trọng, hồi phục mượt sau câu.
5. Đo loudness tích hợp và true peak của bản mix nháp; ghi số đo, không đoán.
6. Nghe thử trên loa nhỏ/mono; câu nào không rõ thì sửa ở stem thoại trước, không tăng tổng thể.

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
- [ ] Thoại rõ chữ, đúng tên riêng tiếng Việt (0–2)
- [ ] Mức thoại đều giữa nhân vật (0–2)
- [ ] Nhạc/SFX không lấn thoại (0–2)
- [ ] Loudness/peak đo được, ghi rõ (0–2)
- [ ] Nghe tốt trên loa điện thoại (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: full-production.md (audio-edit/sound-designer) + alterlab.md (voice-designer, chỉ tham khảo); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/post-production--voice-dialogue-mix.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill post-production--voice-dialogue-mix. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
