---
name: vfx-shot-planning
description: "Lập kế hoạch shot VFX cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "MIT (AlterLab) + Apache-2.0 (GordenSun)"
---

# Lập kế hoạch shot VFX (vfx-shot-planning)

## Mục đích
Biến beat kịch bản thành danh sách shot VFX khả thi trên CPU: mỗi shot rõ hiệu ứng, asset, độ khó và đường lui.

## Đầu vào
- Beat/scene kịch bản + shot list đạo diễn
- Thư viện asset 800: asset nào sẵn, asset nào thiếu
- Giới hạn: CPU-first, 480-720p, 24fps, MOTION-HOLD

## Đầu ra
- vfx-plan.md: từng shot gồm hiệu ứng, asset, lớp, độ khó 1-3
- Danh sách shot cắt/giảm nếu quá tải CPU kèm phương án thay
- Thứ tự ưu tiên: shot kể chuyện trước, trang trí sau

## Quy trình
1. Đọc beat, đánh dấu khoảnh khắc bắt buộc có VFX để truyện hiểu được.
2. Phân loại hiệu ứng: nước, thời tiết, hạt, ánh sáng thần, compositing.
3. Gán asset sẵn có cho từng shot; thiếu asset ghi rõ cần sản xuất, không giả định có.
4. Chấm độ khó CPU 1-3 theo lớp/hạt/thời lượng; shot khó 3 phải có phương án giảm.
5. Xếp thứ tự làm: pilot 1 shot đại diện mỗi loại hiệu ứng trước.
6. Khóa kế hoạch theo version; thêm shot mới phải cắt shot cũ tương đương.

## QA gate (/10, PASS ≥ 7)
- [ ] Mỗi shot có hiệu ứng+asset+độ khó rõ
- [ ] Shot khó có phương án giảm cụ thể
- [ ] Ưu tiên theo kể chuyện, không trang trí
- [ ] Khả thi CPU 720p24, không API trả phí
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu lập kế hoạch shot vfx: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Kế hoạch 6 shot pilot: nước dâng, mưa bão, sấm sét, hào quang Sơn Tinh, bọt sóng, parallax núi — mỗi shot độ khó + đường lui.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: AlterLab CDM vfx-pipeline + Gorden-vfx vfx-video (layer/keyframe).
- License nguồn: MIT (AlterLab) + Apache-2.0 (GordenSun). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/vfx-supervisor--vfx-shot-planning.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill vfx-supervisor--vfx-shot-planning. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
