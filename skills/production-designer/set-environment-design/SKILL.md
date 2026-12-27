---
name: set-environment-design
description: "Thiết kế bối cảnh cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (zhangzhangco; AustinZ21 + NOTICE)"
---

# Thiết kế bối cảnh (set-environment-design)

## Mục đích
Dựng không gian cảnh có địa lý rõ ràng để khán giả luôn biết ai ở đâu, núi hay biển, trước hay sau lũ.

## Đầu vào
- Kịch bản/beat cảnh + địa điểm truyện
- Danh sách asset nền sẵn có trong thư viện 800
- Hướng sáng + thời điểm trong ngày

## Đầu ra
- set-spec.md: mặt bằng, lớp sâu, điểm neo thị giác, lối vào/ra nhân vật
- Prompt nền khóa theo địa điểm + biến thể trước/sau biến cố
- Bản đồ continuity: hướng núi-biển cố định toàn phim

## Quy trình
1. Chốt địa lý tổng: núi Tản Viên một phía, biển/mưa phía đối diện — không đảo trục.
2. Chia bối cảnh 3 lớp sâu: tiền cảnh, sân diễn, hậu cảnh; mỗi lớp một vai trò.
3. Đặt 1-2 điểm neo (đỉnh núi, cây đa, cổng làng) lặp lại để khán giả định vị.
4. Thiết kế biến thể trạng thái: khô, mưa, ngập, rút nước — cùng góc, khác mực nước.
5. Ghi hướng sáng + palette theo thời điểm; khóa prompt nền theo địa điểm.
6. Đối chiếu với layered-background để tách lớp dùng cho parallax.

## QA gate (/10, PASS ≥ 7)
- [ ] Địa lý/trục núi-biển nhất quán
- [ ] 3 lớp sâu rõ, sân diễn trống cho nhân vật
- [ ] Điểm neo lặp lại nhận diện được
- [ ] Biến thể ngập nước cùng góc máy
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu thiết kế bối cảnh: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Bối cảnh làng chân núi: trục biển trái-núi phải, cây đa neo tiền cảnh, 3 mực nước (khô/ngập mắt cá/ngập mái).
- Kết quả: đạt 8/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: film-production design-production-assets + cinematic-skills still-to-film (matching geography/palette).
- License nguồn: MIT (zhangzhangco; AustinZ21 + NOTICE). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/production-designer--set-environment-design.json).
- Chạy python scripts/skill_qa.py --skill production-designer--set-environment-design. PASS fixture không phải PASS media thực.

## Công cụ chạy thật (bổ sung)
- Có script CPU và cách dùng ở [TOOL.md](TOOL.md); đọc khi cần tạo hoặc đo đầu ra thật.
