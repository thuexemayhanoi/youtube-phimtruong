---
name: prop-design
description: "Thiết kế đạo cụ cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (zhangzhangco)"
---

# Thiết kế đạo cụ (prop-design)

## Mục đích
Thiết kế đạo cụ kể chuyện: nhìn là hiểu công dụng, chủ nhân và mức quan trọng trong truyện.

## Đầu vào
- Danh sách đạo cụ theo kịch bản + cảnh xuất hiện
- Identity sheet chủ nhân đạo cụ
- Kích thước tương quan tay/người

## Đầu ra
- prop-spec.md: hình dáng, kích thước, chất liệu, dấu mòn, chủ nhân
- Prompt khóa đạo cụ + góc nhìn chuẩn (3/4, chính diện, chi tiết)
- Quy tắc trạng thái: nguyên/hỏng/mất, ai cầm ở cảnh nào

## Quy trình
1. Phân loại đạo cụ: biểu tượng (sính lễ), công cụ, bối cảnh — ưu tiên biểu tượng.
2. Chốt silhouette đơn giản, một chi tiết nhận diện duy nhất, tránh rối ở 480p.
3. Ghi kích thước tương quan (so với bàn tay/chiều cao nhân vật).
4. Thêm dấu mòn/cũ đúng tuổi truyện; đạo cụ thần thánh thì sạch và phát sáng nhẹ.
5. Viết prompt khóa + góc chuẩn để tái dùng xuyên cảnh.
6. Kiểm tra đạo cụ không lấn át nhân vật trong khung hình dự kiến.

## QA gate (/10, PASS ≥ 7)
- [ ] Silhouette + chi tiết nhận diện rõ ở 480p
- [ ] Kích thước tương quan ghi số cụ thể
- [ ] Có chủ nhân + trạng thái theo cảnh
- [ ] Không chi tiết sai thời/hiện đại
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu thiết kế đạo cụ: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Mâm sính lễ voi chín ngà (thu nhỏ biểu tượng): mâm tre Ø60cm, voi đá trắng, 9 ngà cong đều hai bên phải đếm đủ.
- Kết quả: đạt 7/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: film-production design-production-assets (spec đạo cụ tái dùng).
- License nguồn: MIT (zhangzhangco). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/production-designer--prop-design.json).
- Chạy python scripts/skill_qa.py --skill production-designer--prop-design. PASS fixture không phải PASS media thực.
