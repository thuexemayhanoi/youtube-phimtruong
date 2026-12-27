---
name: cut-list-edl
description: Lập cut-list/EDL kiểm toán được ở 24fps cho bản dựng pilot.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Danh sách cắt và EDL (`cut-list-edl`)

## Mục đích
Chuẩn hóa mọi quyết định cắt thành bảng in/out truy vết được, để dựng lại, mix, làm phụ đề và QC dùng chung một nguồn sự thật.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Timeline picture-lock nháp hoặc beat sheet + danh sách shot/asset ID
- Frame rate khai báo 24fps; timecode bắt đầu 00:00:00:00
- Ghi chú transition, thoại và nhạc tại từng điểm cắt

## Đầu ra
- Cut-list Markdown/CSV: số thứ tự, asset ID, in/out, thời lượng, transition, ghi chú
- EDL văn bản (kiểu CMX3600 rút gọn) tương ứng 1-1 với cut-list
- Báo cáo tổng thời lượng so với mục tiêu 45 phút và các điểm lệch

## Quy trình
1. Chốt quy ước timecode HH:MM:SS:FF ở 24fps, không trộn frame rate khác.
2. Trích từng đoạn từ timeline: asset ID, in/out theo frame, thời lượng tính bằng frame rồi đổi giây.
3. Kiểm tra không chồng lấp/khoảng trống ngoài ý muốn; transition ghi rõ loại và độ dài frame.
4. Cộng tổng thời lượng, so mục tiêu từng hồi; lệch quá 2% thì báo đạo diễn, không tự cắt beat.
5. Xuất EDL, đối chiếu ngược từng dòng EDL với cut-list trước khi bàn giao.
6. Lưu phiên bản có ngày/giờ; bản cũ giữ nguyên để truy vết, không ghi đè âm thầm.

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
- [ ] Timecode 24fps nhất quán, không lỗi frame (0–2)
- [ ] Khớp 1-1 cut-list ↔ EDL ↔ timeline (0–2)
- [ ] Asset ID truy vết được trong thư viện 800 (0–2)
- [ ] Tổng thời lượng đúng mục tiêu (0–2)
- [ ] Transition/ghi chú đủ cho mix và phụ đề (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: cinema-skills.md (cut-list/EDL) + full-production.md (edl-edit); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/post-production--cut-list-edl.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill post-production--cut-list-edl. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.
