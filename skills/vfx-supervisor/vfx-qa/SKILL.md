---
name: vfx-qa
description: "Kiểm định chất lượng VFX cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "MIT (AustinZ21; zhangzhangco)"
---

# Kiểm định chất lượng VFX (vfx-qa)

## Mục đích
Chấm mọi shot/hiệu ứng VFX theo thang /10 thống nhất, quyết PASS/HOLD và ghi bằng chứng kiểm chứng được.

## Đầu vào
- Shot/comp/hiệu ứng cần duyệt + spec tương ứng
- Khung hình kiểm tra ở độ phân giải đích 480-720p
- Checklist: viền, sáng, màu, đếm số, timing, CPU

## Đầu ra
- qa-report.md: điểm /10 từng tiêu chí + tổng, PASS/HOLD
- Danh sách lỗi kèm vị trí frame/vùng hình cụ thể
- Việc sửa bắt buộc trước khi duyệt lại

## Quy trình
1. Duyệt ở kích thước hiển thị thật 480/720p, không chỉ phóng to 200%.
2. Chấm 5 tiêu chí mỗi 2 điểm: sạch viền, khớp sáng-màu, đúng spec/đếm số, timing 24fps, khả thi CPU.
3. Lỗi cứng (sai số ngà/cựa/lọn, lộ mép, che mặt) trừ thẳng và HOLD bất kể tổng điểm.
4. Ghi bằng chứng: frame số, vùng hình, số đếm thực tế — không ghi cảm tính.
5. Tổng ≥7 và không lỗi cứng mới PASS; dưới 7 ghi việc sửa cụ thể, duyệt lại từ đầu.
6. Lưu điểm vào manifest/checkpoint thư viện 800 để truy vết version.

## QA gate (/10, PASS ≥ 7)
- [ ] 5 tiêu chí chấm đủ, mỗi tiêu chí có bằng chứng
- [ ] Lỗi cứng tự động HOLD
- [ ] PASS chỉ khi ≥7 và không lỗi cứng
- [ ] Việc sửa cụ thể, duyệt lại được
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu kiểm định chất lượng vfx: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: QA comp Thủy Tinh: viền 2, sáng-màu 1.5, spec 2, timing 1.5, CPU 1 = 8/10 PASS; voi 7/9 ngà lỗi cứng HOLD dù tổng 7.
- Kết quả: đạt 9/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: cinematic still-to-film QA (flash/contact-sheet) + film-production review-and-assemble.
- License nguồn: MIT (AustinZ21; zhangzhangco). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/vfx-supervisor--vfx-qa.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill vfx-supervisor--vfx-qa. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.
