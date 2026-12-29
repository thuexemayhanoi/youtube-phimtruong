# KR1800 — Claude xác nhận file thật trên GitHub

- 2026-12-29: batch 001–072, 1.800 ID, 2.660 file tại `assets/kr-expansion/` (1.700 WebP, 860 alpha, 100 OGG). SHA-256 từng file khớp 2.660/2.660 với SHA256SUMS.txt trên Drive, vỏ 72 zip khớp, WebP mở được 1280x720, OGG mở được bằng ffprobe (Vorbis).
- Dải ID đủ mọi số: KR-CH-031..290, KR-CO-031..290, KR-EN-031..290, KR-PR-041..380, KR-MO-041..380, KR-FX-021..180, KR-CL-001..080, KR-AU-011..110.
- Không có file trùng nội dung trong lô.
- Bản tách nền (-alpha) mất gần hết vật thể ở khung 1 hoặc khung 2, nên làm lại 40 mã (đo tự động, dưới 2% điểm ảnh của khung còn hiện): KR-CO-259, KR-PR-044, KR-PR-046, KR-PR-052, KR-PR-056, KR-PR-058, KR-PR-059, KR-PR-070, KR-PR-080, KR-PR-129, KR-PR-146, KR-PR-149, KR-PR-159, KR-PR-175, KR-PR-176, KR-PR-178, KR-PR-179, KR-PR-184, KR-PR-208, KR-PR-218, KR-PR-223, KR-PR-230, KR-PR-231, KR-PR-242, KR-PR-272, KR-PR-280, KR-PR-281, KR-PR-290, KR-PR-296, KR-PR-306, KR-PR-314, KR-PR-321, KR-PR-333, KR-PR-336, KR-PR-339, KR-PR-353, KR-PR-360, KR-PR-363, KR-PR-372, KR-PR-374. Ảnh gốc không cần làm lại. Cách sửa: tách nền từng khung riêng rồi ghép lại.
- 2026-12-29 (chiều): đã thay 40/40 mã tách nền làm lại (`alpha-redo-part1..4.zip`). Danh sách làm lại ở trên đã xong.
- Điểm QA nội dung là của Muse, Claude chưa chấm lại. Chuyển động vẫn MOTION-HOLD/KEYFRAME-READY. Zip Drive chưa xóa.
- Muse: đổi các ID trên từ CHỜ FILE sang đã có file trong manifest.
