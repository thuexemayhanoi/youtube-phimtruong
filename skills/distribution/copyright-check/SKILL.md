---
name: copyright-check
description: Rà soát quyền hình, nhạc, âm thanh, font và khai báo trước khi đăng.
version: 1.0.0
department: distribution
license: MIT (nội dung tự viết; xem mục Nguồn)
---

# Kiểm tra bản quyền (`copyright-check`)

## Mục đích
Đảm bảo mọi thành phần của pilot dùng được hợp pháp và có hồ sơ nguồn gốc, tránh khiếu nại bản quyền sau khi công khai.

## Ràng buộc chung
- CPU-first: dựng/xuất proxy 480–720p, bản chính tối đa 1080p khi được duyệt riêng, khóa 24fps.
- Áp dụng cho pilot Sơn Tinh–Thủy Tinh 45 phút và thư viện 800 tài sản; luôn gắn asset ID khi nhắc tới hình/âm thanh.
- Không render hàng loạt, không mua API/dịch vụ trả phí, không tự đăng/tự sửa nội dung đã đăng khi chưa được duyệt.
- Nhạc và âm thanh phải nguyên bản của dự án hoặc có hồ sơ quyền rõ ràng; không rõ quyền thì không dùng.

## Đầu vào
- Danh sách asset đã dùng (ID trong thư viện 800) và nguồn từng asset
- Hồ sơ nhạc/SFX nguyên bản; font chữ trên thumbnail/phụ đề
- Khai báo dự kiến: nhãn AI, đối tượng, nội dung bên thứ ba nếu có

## Đầu ra
- Bảng rà soát quyền từng thành phần: đạt / cần thay / cần giấy phép
- Danh sách thành phần bị loại và phương án thay bằng asset nguyên bản
- Hồ sơ lưu kèm gói upload để trả lời khiếu nại nếu phát sinh

## Quy trình
1. Liệt kê mọi thành phần nghe/nhìn thấy trong bản khóa, không chỉ phần nổi bật.
2. Đối chiếu từng asset/nhạc/SFX/font với hồ sơ nguồn và điều kiện sử dụng.
3. Thành phần không rõ quyền thì thay bằng bản nguyên bản của dự án, không chờ bị khiếu nại mới sửa.
4. Kiểm tra không dùng hình/nhạc/logo của bên khác ngoài phạm vi được phép.
5. Rà khai báo trên nền tảng khớp thực tế sản xuất: nhãn AI, đối tượng người xem.
6. Chỉ trình duyệt đăng khi bảng rà soát không còn mục 'chưa rõ'; lưu hồ sơ theo phiên bản video.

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
- [ ] Liệt kê đủ thành phần trong bản khóa (0–2)
- [ ] Mỗi thành phần có nguồn/quyền rõ ràng (0–2)
- [ ] Mục chưa rõ đã thay hoặc có giấy phép (0–2)
- [ ] Khai báo nền tảng trung thực (0–2)
- [ ] Hồ sơ lưu truy vết theo phiên bản (0–2)
Tổng ≥ 7/10 mới PASS và bàn giao; dưới 7 phải sửa đúng tiêu chí mất điểm rồi chấm lại, ghi điểm và bằng chứng vào hồ sơ QA.
Không tự nới tiêu chí để qua cổng; trường hợp ngoại lệ phải có người duyệt ghi rõ lý do.

## Nguồn và license
- Ý tưởng tham khảo: youtube-skill.md (quyền nội dung/khai báo) + alterlab.md (digital-ethics, tham khảo); viết lại độc lập.
- License: MIT (nguồn tham khảo); nội dung skill tự viết.
- Skill này viết độc lập bằng tiếng Việt cho phimtruong, không sao chép nguyên văn tài liệu nguồn; khi dùng lại ý tưởng từ nguồn MIT phải giữ ghi nhận nguồn như trên.
- Asset/nhạc/font dùng trong sản phẩm vẫn phải tự kiểm tra quyền riêng, license của skill không thay thế quyền của asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/distribution--copyright-check.json).
- Chạy python scripts/skill_qa.py --skill distribution--copyright-check. PASS fixture không phải PASS media thực.
