---
name: weather-effects
description: "Hiệu ứng thời tiết cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "Apache-2.0 (GordenSun) + MIT (AlterLab)"
---

# Hiệu ứng thời tiết (weather-effects)

## Mục đích
Tạo mưa, gió, mây, sấm sét bằng lớp hạt/ánh sáng CPU, đồng bộ cường độ với cao trào truyện.

## Đầu vào
- Beat cảnh + mức bão theo thang 1-5
- Hướng gió cố định của cảnh (từ biển vào núi)
- Palette + hướng sáng nền

## Đầu ra
- weather-spec.md: loại thời tiết, cường độ, hướng, mật độ hạt
- Thông số mưa/gió/mây/sấm dùng lại, theo thang cường độ
- Quy tắc đồng bộ: mưa-gió-sấm cùng tăng theo beat

## Quy trình
1. Chốt thang bão 1-5 cho toàn phim, mỗi mức ghi mật độ mưa + tốc độ gió + tần suất sấm.
2. Mưa: vệt nghiêng theo hướng gió cố định, 2 lớp xa/gần khác tốc độ.
3. Gió thể hiện qua cây/lớp tiền cảnh lay + hạt lá/bụi, không chỉ mưa.
4. Sấm: chớp sáng 2-3 frame + sáng nền tăng ngắn, tránh nhấp nháy gây khó chịu.
5. Mây: lớp trôi chậm che đỉnh núi theo cường độ, không che nhân vật chính.
6. Thử 480p24: mưa không thành nhiễu trắng, nhân vật vẫn đọc rõ silhouette.

## QA gate (/10, PASS ≥ 7)
- [ ] Thang bão 1-5 định lượng mật độ/tốc độ
- [ ] Hướng gió nhất quán toàn cảnh
- [ ] Sấm 2-3 frame, không nhấp nháy gắt
- [ ] Nhân vật đọc rõ qua mưa ở 480p
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu hiệu ứng thời tiết: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Bão mức 4 cảnh Thủy Tinh tấn công: mưa nghiêng 20° từ biển, 2 lớp mưa, sấm mỗi 4-6s chớp 2 frame, mây che 60% đỉnh núi.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: Gorden-vfx (hạt/particles, chỉnh màu) + AlterLab GenAI motion-designer (khung, bỏ trả phí).
- License nguồn: Apache-2.0 (GordenSun) + MIT (AlterLab). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/vfx-supervisor--weather-effects.json).
- Chạy python scripts/skill_qa.py --skill vfx-supervisor--weather-effects. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
