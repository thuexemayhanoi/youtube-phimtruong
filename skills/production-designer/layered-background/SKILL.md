---
name: layered-background
description: "Nền nhiều lớp cho parallax cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (AustinZ21) + Apache-2.0 (GordenSun)"
---

# Nền nhiều lớp cho parallax (layered-background)

## Mục đích
Tách nền thành lớp sâu độc lập để VFX tạo parallax/chuyển động máy quay giả lập trên ảnh tĩnh mà không rách hình.

## Đầu vào
- Set-spec địa điểm + ảnh nền đã duyệt
- Hướng/chiều sâu chuyển động máy dự kiến (pan/tilt nhỏ)
- Danh sách lớp cần tách: trời, xa, giữa, tiền cảnh

## Đầu ra
- Bộ lớp nền PNG theo thứ tự sâu + ghi chú lớp nào che lớp nào
- Thông số overscan: mỗi lớp rộng hơn khung 10-15% phía di chuyển
- Spec vùng an toàn: giới hạn pan/tilt trước khi lộ mép/rách

## Quy trình
1. Đọc set-spec, chốt 4 lớp chuẩn: trời-mây, núi/biển xa, làng/cây giữa, tiền cảnh.
2. Mỗi lớp vẽ dư overscan 10-15% theo hướng máy sẽ di chuyển.
3. Lớp sau phải hoàn chỉnh phía sau vật che, không để lỗ khi lớp trước trượt.
4. Gán tốc độ parallax tương đối từng lớp (xa chậm, gần nhanh) theo tỉ lệ ghi số.
5. Xuất PNG cùng kích thước khung, đặt tên theo địa điểm-lớp-version.
6. Chạy thử trượt lớp ở 480p24: lộ mép/rách là sửa lớp, không tăng chuyển động.

## QA gate (/10, PASS ≥ 7)
- [ ] Đủ 4 lớp, thứ tự sâu ghi rõ
- [ ] Overscan 10-15% đúng hướng di chuyển
- [ ] Không lỗ/rách khi trượt thử 480p
- [ ] Tỉ lệ parallax ghi số từng lớp
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu nền nhiều lớp cho parallax: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Nền làng chân núi 4 lớp (trời/núi/làng/cây đa), overscan 12% ngang, parallax 0.2/0.5/0.8/1.0, trượt thử không lộ mép.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: cinematic-skills still-to-film (depth-parallax, giới hạn pan ~10%) + Gorden-vfx (parallax 2D).
- License nguồn: MIT (AustinZ21) + Apache-2.0 (GordenSun). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/production-designer--layered-background.json).
- Chạy python scripts/skill_qa.py --skill production-designer--layered-background. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
