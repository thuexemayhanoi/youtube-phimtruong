---
name: subtitles-srt
description: Tạo phụ đề SRT tiếng Việt đúng chính tả, đúng nhịp đọc cho pilot.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Phụ đề SRT (`subtitles-srt`)

## Mục đích
Cho người xem tắt tiếng vẫn hiểu truyện, đồng thời làm nguồn transcript sạch cho mô tả/chapter khi phân phối.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Kịch bản thoại đã khóa hoặc transcript từ voiceover gốc
- EDL/bản dựng khóa để lấy timecode từng câu
- Bảng tên riêng và thuật ngữ: Sơn Tinh, Thủy Tinh, lễ vật, voi chín ngà…

## Đầu ra
- File .srt tiếng Việt, UTF-8, khớp bản dựng khóa
- Bản kiểm tra: dòng quá dài, chồng thời gian, câu thiếu
- Transcript sạch dùng lại cho mô tả/chapter (không kèm timecode)

## Quy trình
1. Ưu tiên lấy chữ từ kịch bản/voiceover gốc thay vì nhận diện giọng nói, để đúng dấu và tên riêng.
2. Chia câu theo ý: tối đa 2 dòng, mỗi dòng khoảng 42 ký tự, đọc kịp trong thời gian hiển thị.
3. Gán timecode theo EDL ở 24fps; phụ đề vào cùng lúc hoặc sớm hơn thoại một nhịp rất ngắn.
4. Kiểm tra không chồng lấp, không câu nào ngắn hơn khoảng 0,8 giây trừ tiếng kêu ngắn.
5. Soát chính tả tiếng Việt toàn bộ, đặc biệt tên riêng và số lễ vật chín.
6. Xuất SRT, mở thử cùng proxy để kiểm tra hiển thị và độ trễ thực tế.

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
- [ ] Đúng chính tả/dấu/tên riêng (0–2)
- [ ] Nhịp đọc thoải mái, dòng không quá dài (0–2)
- [ ] Timecode khớp thoại, không chồng lấp (0–2)
- [ ] Đủ câu, không sót thoại quan trọng (0–2)
- [ ] File UTF-8 mở được, hiển thị đúng (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: alterlab.md (subtitle-loc) + youtube-skill.md (captions SRT) + full-production.md (captions); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/post-production--subtitles-srt.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill post-production--subtitles-srt. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
