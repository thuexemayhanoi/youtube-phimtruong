---
name: material-palette
description: "Bảng chất liệu và màu cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (AlterLab; AustinZ21)"
---

# Bảng chất liệu và màu (material-palette)

## Mục đích
Khóa hệ màu-chất liệu toàn phim để núi, biển, người, thần phân biệt được bằng mắt và nhất quán xuyên 800 asset.

## Đầu vào
- Danh sách phe/không gian: Sơn Tinh-núi, Thủy Tinh-biển, làng người, cung vua
- Asset mẫu đã PASS để lấy màu chuẩn
- Điều kiện sáng chính: ngày, mưa, hoàng hôn

## Đầu ra
- palette.md: mã màu chủ đạo/phụ/cấm cho từng phe
- Bảng chất liệu: bề mặt, độ bóng, cách phản ứng khi ướt
- Quy tắc tương phản tối thiểu ở 480-720p

## Quy trình
1. Gán mỗi phe một họ màu không chồng lấn: núi nâu-xanh lá, biển xanh sẫm-bạc.
2. Chốt 3 màu chủ đạo + 2 màu nhấn mỗi phe, kèm mã hex lấy từ asset PASS.
3. Định nghĩa chất liệu bằng hành vi sáng: mờ, bóng ướt, phát sáng thần thánh.
4. Viết quy tắc biến đổi khi mưa/ngập: sẫm hơn, bóng hơn, mất bão hòa.
5. Kiểm tra cặp màu phe đối đầu còn tách nhau khi giảm xuống 480p, mờ mưa.
6. Đóng băng palette theo version; asset mới lệch palette phải sửa hoặc HOLD.

## QA gate (/10, PASS ≥ 7)
- [ ] Mỗi phe một họ màu, không chồng lấn
- [ ] Mã hex cụ thể, lấy từ asset thật
- [ ] Quy tắc ướt/mưa định lượng được
- [ ] Tương phản đạt ở 480p
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu bảng chất liệu và màu: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Palette 4 phe: núi #5A4632/#3E5C3A, biển #123B4F/#C0C8CC, làng #C8A165, cung #8C2F2F/#D4AF37 + quy tắc ướt sẫm 30%.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: AlterLab VCD color-theorist (palette) + cinematic-skills (matching palette giữa stills).
- License nguồn: MIT (AlterLab; AustinZ21). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/production-designer--material-palette.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill production-designer--material-palette. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.
