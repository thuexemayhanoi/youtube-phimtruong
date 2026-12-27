---
name: edit-assembly
description: Ráp shot/keyframe thành bản dựng nháp có nhịp kể rõ ràng cho pilot.
version: 1.0.0
department: post-production
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Dựng ráp bản phim (`edit-assembly`)

## Mục đích
Biến danh sách shot đã duyệt thành timeline xem được, giữ đúng mạch truyện Sơn Tinh–Thủy Tinh và để lộ sớm chỗ thiếu hình/thoại.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Kịch bản/beat sheet đã khóa; shot list kèm asset ID trong thư viện 800 tài sản
- Voiceover nháp hoặc bản đọc tạm; nhạc/SFX nguyên bản nếu có
- Ghi chú đạo diễn: must-get shot, điểm nhấn, thời lượng mục tiêu

## Đầu ra
- Timeline dựng nháp 480p/24fps (proxy) + file dự án/EDL tham chiếu
- Danh sách shot thiếu/hỏng và đề xuất thay thế bằng asset sẵn có
- Bản xuất xem nội bộ kèm timecode để góp ý

## Quy trình
1. Đọc beat sheet, đánh dấu hook mở đầu, cao trào lũ và kết hòa giải trước khi chạm timeline.
2. Xếp shot theo thứ tự kể, mỗi shot gắn asset ID; shot chưa có hình dùng thẻ placeholder ghi rõ ID còn thiếu.
3. Cắt theo nhịp thoại/hành động: ưu tiên J/L cut nhẹ, tránh cắt giữa câu thoại quan trọng.
4. Xem toàn bộ ở 480p proxy, ghi timecode chỗ lê thê, nhảy cảnh hoặc mất continuity.
5. Rút/ giãn từng đoạn theo ngân sách thời lượng 45 phút của pilot, không thêm cảnh ngoài kịch bản.
6. Khóa picture-lock nháp, xuất bản xem nội bộ và bàn giao cut-list cho khâu EDL/mix/màu.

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
- [ ] Mạch truyện rõ, không mất beat bắt buộc (0–2)
- [ ] Nhịp cắt và continuity hình/thoại (0–2)
- [ ] Đủ asset ID, placeholder minh bạch (0–2)
- [ ] Đúng thời lượng mục tiêu từng hồi (0–2)
- [ ] Proxy nhẹ, xem lại được trên CPU (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: full-production.md (editor/cutting-rhythm) + cinema-skills.md (cut-list); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/post-production--edit-assembly.json).
- Chạy python scripts/skill_qa.py --skill post-production--edit-assembly. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
