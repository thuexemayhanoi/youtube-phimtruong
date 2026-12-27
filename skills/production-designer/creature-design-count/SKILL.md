---
name: creature-design-count
description: "Thiết kế sinh vật đếm số cho phim trường AI, pilot Sơn Tinh–Thủy Tinh, CPU-first 480-720p 24fps"
department: production-designer
version: 1.0.0
license: "MIT (zhangzhangco)"
---

# Thiết kế sinh vật đếm số (creature-design-count)

## Mục đích
Thiết kế sinh vật kỳ ảo mà chi tiết số lượng trong truyện (chín ngà, chín cựa, chín hồng mao) đếm được, đúng và không nhập nhằng.

## Đầu vào
- Mô tả truyện nguyên văn + số lượng bắt buộc
- Asset sinh vật hiện có + trạng thái PASS/HOLD
- Góc nhìn dự kiến trong cảnh

## Đầu ra
- creature-spec.md: số lượng, cách bố trí, cách đếm trên ảnh
- Prompt có chỉ dẫn đếm + bố cục tách từng chi tiết
- Phiếu đếm QA: đánh dấu từng ngà/cựa/lọn trên ảnh duyệt

## Quy trình
1. Trích số bắt buộc từ truyện, ghi thành ràng buộc cứng, không 'khoảng chín'.
2. Thiết kế bố trí đối xứng/tách rời để từng chi tiết không che nhau ở góc 3/4.
3. Viết prompt nêu rõ tổng số + bố trí (vd 4 ngà trái, 4 phải, 1 giữa trán).
4. Sinh/duyệt từng con một; đếm bằng đánh dấu trên ảnh, hai người đếm độc lập.
5. Sai số = HOLD ngay, ghi số đếm thực tế, không sửa bằng lời.
6. Chỉ PASS khi đếm đúng ở kích thước hiển thị 720p, không phóng to mới thấy.

## QA gate (/10, PASS ≥ 7)
- [ ] Đếm đúng tuyệt đối: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao
- [ ] Từng chi tiết tách rời, không che nhau
- [ ] Phiếu đếm có đánh dấu từng chi tiết
- [ ] Sai số bị HOLD, không PASS nể
- Chấm /10 theo các tiêu chí trên; ≥7 PASS, <7 sửa rồi duyệt lại; lỗi cứng (sai số đếm, lộ mép, che dấu nhận diện) HOLD bất kể điểm.

## Ràng buộc chung (bắt buộc)
- CPU-first: làm việc ở 480-720p, tối đa 1080p, 24fps; thử nhỏ trước, không render hàng loạt.
- Không dùng API/dịch vụ trả phí; không tải weights/code lạ khi chưa duyệt license + bảo mật.
- Pilot Sơn Tinh–Thủy Tinh; thư viện mục tiêu 800 asset, tái dùng asset PASS trước khi làm mới.
- Sinh vật đếm số phải đếm: voi 9 ngà, gà 9 cựa, ngựa 9 lọn hồng mao — sai là HOLD.
- Chuyển động thật chưa có: giữ MOTION-HOLD, chỉ đóng gói keyframe/thông số (KEYFRAME-READY).
- Mọi đầu ra ghi ID asset + version để vào manifest/checkpoint, truy vết được.

## Lỗi thường gặp & cách sửa
- Mô tả cảm tính, không đo được ở khâu thiết kế sinh vật đếm số: quay lại ghi số/màu/kích thước/frame cụ thể.
- Làm mới thay vì tái dùng asset PASS trong thư viện 800: tra manifest trước, chỉ làm mới khi thiếu thật.
- Đẩy độ phân giải/hạt/lớp để che lỗi: hạ về 480p kiểm tra bản chất, sửa spec rồi mới nâng 720p.
- Quên trạng thái MOTION-HOLD mà hứa chuyển động thật: ghi rõ KEYFRAME-READY hay MOTION-HOLD trong bàn giao.
- Đổi version không ghi lý do: mọi thay đổi prompt/spec phải tăng version + một dòng lý do.

## Bàn giao & truy vết
- Bàn giao kèm: file spec, ID asset liên quan, version, điểm QA /10 và trạng thái PASS/HOLD.
- Ghi vào manifest/checkpoint của thư viện 800 ngay khi PASS; HOLD ghi số liệu lỗi cụ thể.
- Bộ phận nhận kiểm tra đầu vào theo mục Đầu vào của skill này trước khi bắt đầu việc của họ.


## Smoke test pilot
- Việc nhỏ: Đếm lại pilot: gà 9 cựa PASS; voi đếm 7/9 HOLD; ngựa đếm 10/9 HOLD — phiếu đếm khớp trạng thái thư viện.
- Kết quả: đạt 9/10, PASS (chi tiết: qa/designer-vfx.md).

## Nguồn + license
- Tham khảo khung ý tưởng, viết lại độc lập, không copy nguyên văn: film-production design-production-assets (khóa ràng buộc sinh vật pilot).
- License nguồn: MIT (zhangzhangco). Giữ ghi công/license khi phân phối; kiểm tra lại LICENSE gốc trước khi vendor code/asset.

## Kiểm thử hợp đồng thực thi (bổ sung)
- [QA_CONTRACT.md](QA_CONTRACT.md) và [fixture](../../../qa/fixtures/production-designer--creature-design-count.json).
- Chạy python scripts/skill_qa.py --skill production-designer--creature-design-count. PASS fixture không phải PASS media thực.
