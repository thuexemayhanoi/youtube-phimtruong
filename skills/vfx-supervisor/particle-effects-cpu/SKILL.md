---
name: particle-effects-cpu
description: "Hiệu ứng hạt trên CPU cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "Apache-2.0 (GordenSun)"
---

# Hiệu ứng hạt trên CPU (particle-effects-cpu)

## Mục đích
Thiết kế hạt (bọt, bụi, lá, tia lửa, đom đóm thần) đẹp mà CPU 720p24 vẫn chạy được, có ngân sách hạt rõ ràng.

## Đầu vào
- Loại hạt theo beat + vùng phát hạt
- Ngân sách CPU: số hạt tối đa/frame cho 480p và 720p
- Palette + hướng gió/lực của cảnh

## Đầu ra
- particle-spec.md: số hạt, tuổi thọ, tốc độ, kích thước, độ mờ
- Ngân sách hạt từng shot + cách giảm khi quá tải
- Preset hạt dùng lại: bọt sóng, bụi núi, lá gió, tia thần

## Quy trình
1. Định ngân sách cứng: vd ≤800 hạt/frame ở 480p, ≤1500 ở 720p cho pilot.
2. Mỗi loại hạt chốt: điểm phát, hướng, tốc độ, tuổi thọ frame, co/mờ dần.
3. Hạt theo lực cảnh: gió biển, trọng lực, xoáy nước — không bay ngẫu nhiên vô hướng.
4. Ưu tiên hạt lớn ít số lượng đọc rõ ở 480p hơn hạt nhỏ dày đặc.
5. Giảm tải theo thứ tự: bớt hạt nền trước, giữ hạt điểm va/nhấn kể chuyện.
6. Thử render đoạn ngắn CPU: giật/quá thời gian là cắt hạt, không tăng độ phân giải.

## QA gate (/10, PASS ≥ 7)
- [ ] Ngân sách hạt/frame ghi số, không vượt
- [ ] Hạt có lực/hướng hợp cảnh
- [ ] Đọc rõ ở 480p, không thành nhiễu
- [ ] Có thứ tự cắt giảm khi quá tải
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu hiệu ứng hạt trên cpu: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Preset bọt sóng: 600 hạt/frame 480p, tuổi 18-30 frame, phát ở mép sóng, gió biển 20°, mờ dần cuối tuổi.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: Gorden-vfx (particles + mô phỏng vật lý numpy/scipy).
- License nguồn: Apache-2.0 (GordenSun). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/vfx-supervisor--particle-effects-cpu.json).
- Chạy python scripts/skill_qa.py --skill vfx-supervisor--particle-effects-cpu. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
