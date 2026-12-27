---
name: divine-light-effects
description: "Hiệu ứng ánh sáng thần thánh cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "Apache-2.0 (GordenSun) + MIT (AustinZ21)"
---

# Hiệu ứng ánh sáng thần thánh (divine-light-effects)

## Mục đích
Tạo hào quang, tia sáng, quét sáng cho thần linh/sính lễ kỳ ảo mà không lóa, không che chi tiết đếm số.

## Đầu vào
- Nhân vật/vật thần thánh + khoảnh khắc xuất hiện
- Palette phe + màu sáng thần tương ứng
- Chi tiết cấm che: ngà/cựa/lọn, mặt nhân vật

## Đầu ra
- divine-spec.md: màu, cường độ, bán kính hào quang, nhịp thở sáng
- Thông số tia/quét sáng theo frame 24fps
- Quy tắc tiết chế: sáng nhấn, không thay thiết kế nhân vật

## Quy trình
1. Gán màu sáng theo phe: Sơn Tinh ấm vàng đất, Thủy Tinh lạnh bạc xanh.
2. Hào quang 2 lớp: quầng mềm quanh silhouette + lõi sáng nhỏ tại điểm nhấn.
3. Nhịp thở sáng chậm 2-3s/chu kỳ; bùng sáng chỉ ở khoảnh khắc cao trào, 6-12 frame.
4. Tia sáng hướng cố định theo nguồn (trời/đỉnh núi), không xoay tùy tiện.
5. Giữ vùng chi tiết đếm số và mặt nhân vật ngoài lõi sáng; sáng không được nuốt ngà/cựa/lọn.
6. Thử trên nền tối và sáng: lóa mất silhouette là giảm cường độ, không thêm lớp.

## QA gate (/10, PASS ≥ 7)
- [ ] Màu sáng đúng phe, nhất quán
- [ ] Nhịp/cường độ ghi frame cụ thể
- [ ] Không che mặt/chi tiết đếm số
- [ ] Không lóa trên cả nền sáng/tối
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu hiệu ứng ánh sáng thần thánh: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Hào quang Sơn Tinh: vàng ấm #E8C476, quầng mềm 15% khung, thở sáng 60 frame/chu kỳ, bùng 8 frame khi nâng núi.
- Kết quả: đạt 7/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: Gorden-vfx (quét sáng/glow trên ảnh tĩnh) + cinematic still-to-film (energy pulse).
- License nguồn: Apache-2.0 (GordenSun) + MIT (AustinZ21). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/vfx-supervisor--divine-light-effects.json).
- Chạy python scripts/skill_qa.py --skill vfx-supervisor--divine-light-effects. PASS fixture không phải PASS media thực.
