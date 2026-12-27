---
name: keyframe-motion-package
description: "Gói keyframe chuyển động cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "Apache-2.0 (GordenSun) + MIT (AlterLab)"
---

# Gói keyframe chuyển động (keyframe-motion-package)

## Mục đích
Đóng gói chuyển động dự kiến thành keyframe + thông số để khi có công cụ motion thật thì sản xuất ngay, hiện tại giữ MOTION-HOLD.

## Đầu vào
- Shot plan + asset tĩnh đã PASS
- Beat chuyển động: ai làm gì, trong bao lâu
- Giới hạn MOTION-HOLD: chưa sinh chuyển động thật

## Đầu ra
- motion-package/: keyframe đầu/giữa/cuối + mô tả chuyển động từng khoảng
- Thông số timing/easing ở 24fps, độ dài shot
- Trạng thái MOTION-HOLD/KEYFRAME-READY ghi rõ từng shot

## Quy trình
1. Chia chuyển động thành 3 keyframe tối thiểu: bắt đầu, đỉnh hành động, kết thúc.
2. Mỗi khoảng keyframe mô tả: bộ phận nào di chuyển, hướng, quãng, tốc độ.
3. Gán easing: tăng tốc/giảm tốc theo trọng lượng (nước nặng chậm, chớp nhanh).
4. Tính frame ở 24fps cho từng khoảng; tổng khớp thời lượng shot.
5. Đánh dấu KEYFRAME-READY khi đủ keyframe+thông số; MOTION-HOLD khi chờ công cụ.
6. Không giả lập chuyển động thật bằng zoom/slideshow rồi gọi là motion.

## QA gate (/10, PASS ≥ 7)
- [ ] Đủ keyframe đầu/giữa/cuối mỗi hành động
- [ ] Timing tính theo frame 24fps cụ thể
- [ ] Easing hợp trọng lượng vật/chất
- [ ] Trạng thái HOLD/READY ghi trung thực
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu gói keyframe chuyển động: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Gói motion shot Sơn Tinh nâng núi: 3 keyframe (cúi-gồng-nâng), 72 frame/3s, easing chậm-nặng, trạng thái KEYFRAME-READY + MOTION-HOLD.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: Gorden-vfx (keyframe/easing kiểu After Effects) + AlterLab CDM animation-previz.
- License nguồn: Apache-2.0 (GordenSun) + MIT (AlterLab). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/vfx-supervisor--keyframe-motion-package.json).
- Chạy python scripts/skill_qa.py --skill vfx-supervisor--keyframe-motion-package. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
