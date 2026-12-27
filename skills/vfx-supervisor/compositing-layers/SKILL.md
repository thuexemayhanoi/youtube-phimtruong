---
name: compositing-layers
description: "Ghép lớp compositing cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: vfx-supervisor
version: 1.0.0
license: "Apache-2.0 (GordenSun; giữ LICENSE+NOTICE)"
---

# Ghép lớp compositing (compositing-layers)

## Mục đích
Ghép nhân vật, nền, hiệu ứng thành khung hình cuối sạch viền, đúng sáng, đúng sâu.

## Đầu vào
- Lớp nền (layered-background) + asset alpha-cutout
- Hiệu ứng lớp: nước, mưa, hạt, hào quang
- Palette + hướng sáng cảnh

## Đầu ra
- comp-spec.md: thứ tự lớp từ sau ra trước + chế độ hòa trộn
- Thông số khớp sáng/màu từng lớp so với nền
- Phiếu kiểm viền/ám màu/độ sâu sau ghép

## Quy trình
1. Xếp lớp theo sâu: trời→xa→giữa→nhân vật→hiệu ứng tiền cảnh→mưa/hạt.
2. Khớp sáng: hướng + cường độ sáng asset theo nền, thêm bóng tiếp xúc dưới chân/vật.
3. Khớp màu: ám màu môi trường (mưa xanh xám, hoàng hôn ấm) lên mọi lớp.
4. Hiệu ứng tiền cảnh che một phần nhân vật để tạo sâu, nhưng không che mặt/dấu nhận diện.
5. Kiểm viền alpha sau ghép ở 100% 720p: quầng sáng là sửa cutout, không che bằng blur.
6. Xuất khung kiểm tra tĩnh trước; duyệt xong mới tính chuyện chuyển động.

## QA gate (/10, PASS ≥ 7)
- [ ] Thứ tự lớp đúng sâu, ghi rõ
- [ ] Sáng/màu khớp nền, có bóng tiếp xúc
- [ ] Không che mặt/dấu nhận diện
- [ ] Viền sạch ở 720p 100%
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu ghép lớp compositing: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Comp shot Thủy Tinh trước sóng: 7 lớp (trời/sóng xa/sóng giữa/Thủy Tinh/bọt/mưa/hạt), bóng tiếp xúc + ám xanh mưa.
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: Gorden-vfx vfxkit/comp (layer/compositing/effect stack).
- License nguồn: Apache-2.0 (GordenSun; giữ LICENSE+NOTICE). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- Xem [QA_CONTRACT.md](QA_CONTRACT.md), [fixture](../../../qa/fixtures/vfx-supervisor--compositing-layers.json).
- Chạy từ gốc repo: python scripts/skill_qa.py --skill vfx-supervisor--compositing-layers. Điểm contract khác QA nghệ thuật; không nâng trạng thái asset/motion.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
