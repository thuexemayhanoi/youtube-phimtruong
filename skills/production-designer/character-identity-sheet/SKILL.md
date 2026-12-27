---
name: character-identity-sheet
description: "Bảng danh tính nhân vật cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (zhangzhangco; giữ copyright+license notice)"
---

# Bảng danh tính nhân vật (character-identity-sheet)

## Mục đích
Khóa ngoại hình nhân vật thành một hồ sơ duy nhất để mọi cảnh, mọi studio vẽ cùng một người, không trôi mặt/tuổi/trang phục.

## Đầu vào
- Brief nhân vật + vai trong truyện (vd Sơn Tinh, Thủy Tinh, Mỵ Nương)
- Asset/ảnh tham chiếu đã duyệt trong thư viện, ID asset
- Phong cách phim: thời Hùng Vương, chất liệu, mức cách điệu

## Đầu ra
- identity-sheet.md: mã nhân vật, tuổi biểu kiến, dáng, mặt, tóc, dấu nhận diện
- Bảng do/don't + prompt khóa danh tính dùng lại nguyên văn
- Danh sách biến thể được phép (cảm xúc, ướt/khô, gần/xa)

## Quy trình
1. Đọc brief, tách sự thật truyện khỏi suy diễn thiết kế; ghi nguồn từng chi tiết.
2. Chốt 5 dấu nhận diện bất biến (vd búi tóc, khăn, hình xăm, dáng vai) — ít nhưng nhìn xa vẫn nhận ra.
3. Mô tả mặt theo tỉ lệ + đặc điểm phân biệt, tránh tính từ mơ hồ kiểu 'đẹp, oai'.
4. Liệt kê biến thể cảm xúc/trạng thái được phép và giới hạn không được vượt.
5. Viết prompt khóa 40-60 từ, đóng băng; thay đổi phải tăng version và ghi lý do.
6. Đối chiếu sheet với asset pilot đã PASS; lệch dấu nào sửa sheet hoặc đánh HOLD asset.

## QA gate (/10, PASS ≥ 7)
- [ ] Đủ 5 dấu bất biến, mỗi dấu kiểm chứng được trên ảnh
- [ ] Prompt khóa dùng lại được không cần sửa
- [ ] Không mâu thuẫn với brief/truyện
- [ ] Biến thể không phá danh tính
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu bảng danh tính nhân vật: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Sheet Sơn Tinh: 5 dấu (búi tóc cao, khăn nâu, vai rộng, da rám nắng, vòng cổ hạt gỗ) + prompt khóa 48 từ + 4 biến thể cảm xúc.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: film-production-skills: design-production-assets (khung spec danh tính ổn định).
- License nguồn: MIT (zhangzhangco; giữ copyright+license notice). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/production-designer--character-identity-sheet.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill production-designer--character-identity-sheet. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
