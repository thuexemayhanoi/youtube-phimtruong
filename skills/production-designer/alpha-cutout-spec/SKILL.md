---
name: alpha-cutout-spec
description: "Đặc tả cắt alpha cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (AlterLab); Canva theo điều khoản dịch vụ"
---

# Đặc tả cắt alpha (alpha-cutout-spec)

## Mục đích
Chuẩn hóa cắt nền trong suốt cho nhân vật/đạo cụ/sinh vật để ghép cảnh sạch viền ở mọi nền.

## Đầu vào
- Ảnh nguồn asset + ID trong thư viện
- Nền đích dự kiến: sáng, tối, nước, mưa
- Mức chi tiết viền: tóc, lông, tua rua, bọt nước

## Đầu ra
- File PNG alpha + ghi chú viền (feather, khử ám màu)
- Phiếu kiểm viền trên nền trắng/đen/xanh biển
- Quyết định PASS/HOLD + lý do nếu viền hỏng

## Quy trình
1. Chọn ảnh nguồn nét nhất; ảnh mờ viền thì HOLD từ đầu, không cố cắt.
2. Cắt theo silhouette, giữ chi tiết mảnh (lọn bờm ngựa, cựa gà) không đứt.
3. Khử ám màu nền cũ ở viền (decontaminate), feather 1-2px ở 720p.
4. Đặt thử lên 3 nền: trắng, đen, xanh biển sẫm; soi quầng sáng/viền răng cưa.
5. Kiểm vùng trong suốt giả: giữa chân, dưới cánh, kẽ ngà phải trong thật.
6. Xuất PNG alpha, ghi kích thước + version; không xuất JPG cho asset ghép.

## QA gate (/10, PASS ≥ 7)
- [ ] Viền sạch trên cả 3 nền thử
- [ ] Chi tiết mảnh không đứt/mất
- [ ] Vùng kẽ trong suốt thật, không sót nền
- [ ] PNG alpha đúng kích thước/version
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu đặc tả cắt alpha: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Spec cắt alpha ngựa chín hồng mao: giữ 9 lọn bờm tách rời, feather 1.5px, thử 3 nền, kẽ chân trong suốt.
- Kết quả: đạt 7/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: AlterLab VCD photo-editor (compositing ảnh) + Canva background-removal được Tu cho phép.
- License nguồn: MIT (AlterLab); Canva theo điều khoản dịch vụ. Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/production-designer--alpha-cutout-spec.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill production-designer--alpha-cutout-spec. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
