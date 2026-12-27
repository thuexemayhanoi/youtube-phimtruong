---
name: costume-design
description: "Thiết kế trang phục cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (AlterLab Cem İpek; zhangzhangco)"
---

# Thiết kế trang phục (costume-design)

## Mục đích
Thiết kế trang phục đúng thời, đúng vai, đọc được ở 480p và không che dấu nhận diện nhân vật.

## Đầu vào
- Identity sheet nhân vật
- Bối cảnh cảnh: lễ hội, ra trận, ngập nước, cung điện
- Bảng màu/material-palette của phim

## Đầu ra
- costume-spec.md: lớp áo, chất liệu, màu, phụ kiện, tình trạng theo cảnh
- Prompt trang phục khóa theo nhân vật + trạng thái (khô/ướt/rách)
- Ghi chú cấm: chi tiết sai thời, logo, chữ hiện đại

## Quy trình
1. Xác định địa vị + nghề + thời đại trước khi chọn kiểu dáng.
2. Thiết kế theo lớp: trong/ngoài/phụ kiện; mỗi lớp một chất liệu đọc rõ ở 720p.
3. Chọn 2-3 màu chủ đạo tương phản nền cảnh chính của nhân vật.
4. Dựng trạng thái biến đổi: khô→ướt sũng (Thủy Tinh), lễ→chiến (Sơn Tinh).
5. Kiểm tra trang phục không che 5 dấu nhận diện trên identity sheet.
6. Ghi prompt khóa + version; không tự đổi màu/kiểu giữa các cảnh.

## QA gate (/10, PASS ≥ 7)
- [ ] Đúng thời/vai, không chi tiết hiện đại
- [ ] Đọc rõ silhouette ở 480p
- [ ] Màu tách khỏi nền cảnh chính
- [ ] Trạng thái ướt/khô có quy tắc rõ
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu thiết kế trang phục: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Trang phục Thủy Tinh: áo choàng xanh biển sẫm, vảy sóng bạc, trạng thái ướt sũng sẫm hơn 30% + viền bọt trắng.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: AlterLab CDM/GenAI (khung prompt ảnh, bỏ nền tảng trả phí) + film-production design-production-assets.
- License nguồn: MIT (AlterLab Cem İpek; zhangzhangco). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/production-designer--costume-design.json).
- Chạy python scripts/skill_qa.py --skill production-designer--costume-design. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
