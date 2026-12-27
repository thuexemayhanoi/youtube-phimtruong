---
name: music-original
description: Sáng tác/bố trí nhạc nền nguyên bản theo beat cảm xúc của pilot.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Nhạc nguyên bản (`music-original`)

## Mục đích
Tạo nhạc nền riêng cho Sơn Tinh–Thủy Tinh, khớp nhịp kể và không vướng bản quyền nhạc có sẵn hay nhạc AI dịch vụ trả phí.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Beat sheet cảm xúc theo hồi; EDL/cut-list khóa
- Định hướng âm sắc: nhạc cụ dân tộc gợi ý, tốc độ, điểm vào/ra nhạc
- Stem thoại/SFX để tránh chồng tần số và điểm nhấn

## Đầu ra
- Bản nhạc nguyên bản theo cue (stem riêng từng cue)
- Cue sheet nhạc: timecode, cảm xúc, nhạc cụ, điểm ducking
- Hồ sơ nguồn gốc: người/tác giả, ngày tạo, quyền sử dụng của dự án

## Quy trình
1. Chia cue theo hồi: mở núi rừng, kén rể, thách cưới, lũ dâng, giao tranh, hòa giải.
2. Viết motif chính ngắn, dễ nhớ, biến tấu theo nhân vật thay vì đổi bài liên tục.
3. Bố trí điểm vào/ra nhạc trùng điểm cắt trong EDL, chừa khoảng lặng cho thoại và SFX lớn.
4. Chỉ dùng sáng tác nguyên bản của dự án; không dùng nhạc thư viện không rõ quyền, không mua API nhạc.
5. Xuất stem nhạc riêng, mức vừa phải để khâu mix còn dư địa ducking.
6. Nghe cùng thoại: cue nào gây mệt hoặc lấn chữ thì rút nhạc cụ, không tăng âm lượng thoại bù.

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
- [ ] Motif nhất quán, hợp thần thoại Việt (0–2)
- [ ] Vào/ra khớp EDL và beat cảm xúc (0–2)
- [ ] Nguyên bản 100%, hồ sơ quyền rõ (0–2)
- [ ] Không lấn thoại/SFX chính (0–2)
- [ ] Stem sạch, sẵn sàng mix (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: alterlab.md (soundtrack-composer, chỉ khung cue; loại Suno) + full-production.md (sound-designer); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/post-production--music-original.json).
- Chạy python scripts/skill_qa.py --skill post-production--music-original. PASS fixture không phải PASS media thực.
