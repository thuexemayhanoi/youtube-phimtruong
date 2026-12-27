---
name: water-flood-sim-spec
description: "Đặc tả mô phỏng nước lũ cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "MIT (AustinZ21) + Apache-2.0 (GordenSun)"
---

# Đặc tả mô phỏng nước lũ (water-flood-sim-spec)

## Mục đích
Đặc tả nước dâng/ngập thuyết phục bằng lớp 2D + hạt CPU, không cần mô phỏng chất lỏng 3D nặng.

## Đầu vào
- Set-spec + mực nước theo beat (dâng tới đâu, bao lâu)
- Lớp nền địa điểm + vùng ngập dự kiến
- Thời lượng shot, 24fps

## Đầu ra
- water-spec.md: mực nước theo thời gian, tốc độ dâng, màu/bọt
- Thông số lớp sóng/bọt/hạt nước dùng lại nhiều shot
- Keyframe mực nước: đầu, giữa, đỉnh, rút

## Quy trình
1. Chốt đường cong mực nước theo beat: dâng chậm, đỉnh, rút — ghi giây và độ cao tương quan (mắt cá/mái nhà).
2. Chia nước 3 lớp: mặt nước chính, sóng lăn, bọt mép tiếp xúc vật.
3. Màu nước theo palette biển, sẫm dần khi sâu; bọt trắng chỉ ở mép va chạm.
4. Hạt bắn tóe chỉ tại điểm va (chân núi, thân cây), giới hạn số hạt cho CPU.
5. Keyframe 4 mốc mực nước; nội suy mượt, không nhảy bậc giữa frame.
6. Chạy thử 480p24 đoạn ngắn: nước xuyên vật/lộ mép là sửa mask, không tăng hạt.

## QA gate (/10, PASS ≥ 7)
- [ ] Đường cong mực nước ghi giây+độ cao
- [ ] 3 lớp nước tách vai trò rõ
- [ ] Bọt chỉ ở mép va chạm, đúng palette
- [ ] Thử 480p không xuyên vật/lộ mép
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu đặc tả mô phỏng nước lũ: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Spec nước dâng làng: 0-3s mắt cá, 3-6s ngang hông, đỉnh 8s chạm mái thấp, rút 12s; 3 lớp + bọt mép.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: cinematic-skills still-to-film (water mask/flow) + Gorden-vfx (mô phỏng quỹ đạo scipy).
- License nguồn: MIT (AustinZ21) + Apache-2.0 (GordenSun). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/vfx-supervisor--water-flood-sim-spec.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill vfx-supervisor--water-flood-sim-spec. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
