# Lệnh cho Muse — 35 món phim 1: Đức Thánh Trần – Hưng Đạo Đại Vương

Chủ repo duyệt ngày 29/12/2026: chỉ 35 ID dưới đây. **6.965 ID còn lại vẫn PAUSED**, chờ chủ repo xem và chốt khuôn mặt, trang phục.
Nguyên tắc: dễ làm trước, xong đợt nào tải lên Drive đợt đó, khó làm sau.

## Việc trước tiên
1. Làm xong UK 1.800. Tách nền từng khung trong 3 khung riêng rồi ghép lại, không tách cả tấm một lần.
2. Tách nền lại 40 mã KR và 112 mã CN. Danh sách: `docs/checkpoints/kr1800-github-confirm.md`, `docs/checkpoints/cn1800-github-confirm.md`. Giữ nguyên ảnh gốc, chỉ thay file `-alpha`.

## Thứ tự 35 món
| Đợt | Độ khó | Số món | ID (tiền tố VN-WC-) | Nội dung |
|---|---|---:|---|---|
| 1 | Dễ | 8 | EN-0001..0003, PR-0001..0005 | Đại điện triều nghị, phủ đệ Kiếp Bạc cách điệu, sông nước sử thi; vật kỷ niệm, thư tín, đồ nghi lễ, phụ kiện cá nhân, đồ gia đình/triều đình |
| 2 | Vừa | 6 | CT-0001..0006 | Thường phục, chiến giáp, lễ phục, áo khoác đi đường, phụ kiện đầu và đai, phục trang bối cảnh. Đặt trên ma-nơ-canh, chưa cần khuôn mặt |
| 3 | Khó | 5 | CH-0001..0005 | CH-0001 làm trước, 3 phương án khuôn mặt khác nhau, rồi **DỪNG chờ chủ repo chọn**. Chọn xong mới làm CH-0002..0005 theo đúng khuôn mặt và trang phục đợt 2 đã chốt |
| 4 | Khó | 4 | FX-0001..0004 | Ánh sáng hero reveal, gió áo choàng, sương/bụi, chuyển cảnh. Clip chuyển động thật |
| 5 | Khó | 12 | AU-0001..0002, VO-0001..0010 | Âm thanh môi trường, bước chân/vải; 10 hồ sơ giọng nói |

Đợt 1 và 2 làm liền nhau, không cần chờ duyệt. Trong lúc chờ chọn khuôn mặt, làm trước FX-0001, FX-0003, FX-0004 và đợt 5. FX-0002 (gió áo choàng) làm sau khi chốt nhân vật.

## Mỹ thuật
- Người thật, điện ảnh sử thi, không hoạt hình, không giống game. Bảng màu: đen đồng, đỏ son, ánh vàng; uy nghi, trầm tĩnh.
- Bối cảnh Trần, thế kỷ 13: áo giao lĩnh hoặc viên lĩnh, vải lụa, gỗ, đồng, sơn son. Không dùng áo dài khăn đóng đời Nguyễn, trang phục nhà Thanh, giáp samurai. Là tạo hình hư cấu, không ghi là tư liệu lịch sử thật.
- Trần Quốc Tuấn: khuôn mặt hư cấu, trang nghiêm; không giống diễn viên hay người thật nào.
- Không chữ, logo, watermark. Tay đủ ngón. Trang phục, giáp, đai giống hệt nhau ở mọi góc.

## File
- Ảnh: WebP 1280x720. CH, CT, PR có thêm `-alpha.webp`; mỗi khung phải còn đủ vật thể.
- FX: MP4 1280x720, 24 FPS, 5–10 giây, kèm ảnh khung đầu WebP. Quay trên nền đen thuần để ghép, vì Canva không xuất được video nền trong suốt. FX-0002 dùng nền phẳng một màu.
- AU: WAV 48 kHz, 10–15 giây, tự tạo, đúng tiếng như tên. Nghe lại trước khi chấm; chưa nghe thì ghi "chưa nghe".
- VO: hồ sơ JSON (tuổi, vùng giọng, âm sắc, nhịp, 3 câu đọc thử). Mẫu WAV chỉ thêm khi có giọng được phép dùng; không nhái giọng người thật. Chưa có mẫu thì ghi HOLD.
- CH-0001: 3 phương án đặt tên `VN-WC-CH-0001-A/B/C.webp`; chỉ bản được chọn mới thành file chính thức.

## Canva Pro
- Dùng Image to Video để tạo chuyển động cho đợt 4 từ ảnh đã đạt: 5, 7, 10 hoặc 15 giây. Tốn lượt AI hằng tháng, nên thử 1 clip 5 giây trước.
- Animate, pan hoặc zoom ảnh tĩnh không được tính là chuyển động đạt; ghi MOTION-HOLD.
- Hết lượt hoặc không kết nối được Canva thì ghi HOLD và báo, không mua thêm, không dùng nhạc hay hình mẫu có sẵn. Kiểm điều khoản sử dụng thương mại trước khi ghi PASS quyền.

## Bàn giao sau mỗi đợt
- Zip dưới 6,5 MB, tên `vn-daiviet-p01-dot-1.zip`..., tải lên Drive `youtube-phimtruong/vn-daiviet-tam` (riêng tư), kèm `SHA256SUMS.txt` cho từng zip và từng file.
- Đường dẫn trong zip: `assets/vn-daiviet/`. Không trùng tên file cũ.
- Tự mở xem từng món, chấm điểm từng trục, dưới 7 thì sửa một lần hoặc HOLD. Ghi "CHỜ FILE"; Claude kiểm mã và đẩy lên GitHub.
- Mỗi đợt gửi chủ repo ảnh ghép có ghi mã và báo tối đa 5 dòng.
