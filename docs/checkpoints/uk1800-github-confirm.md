# UK1800 — Claude xác nhận file thật trên GitHub

- 2026-12-29: batch 001–020, 499 ID, 998 file tại `assets/uk-expansion/`: UK-CH-031..290 (trừ UK-CH-091), UK-CO-031..270. SHA-256 từng file khớp, WebP mở được 1280x720, không trùng nội dung.
- UK-CH-091 đã bổ sung 29/12 (gói `uk-ch-091-bo-sung.zip`).
- Bản tách nền: 337 mã dùng bản `alpha-fix`; 125 mã (batch 016–020) dùng bản trong zip gốc; 37 mã giữ bản tách nền ban đầu vì bản `alpha-fix` làm mất áo hoặc chi tiết ở khung 3: UK-CH-043, UK-CH-046, UK-CH-059, UK-CH-089, UK-CH-153, UK-CH-177, UK-CH-178, UK-CH-183, UK-CH-184, UK-CH-213, UK-CH-236, UK-CH-264, UK-CH-266, UK-CO-040, UK-CO-042, UK-CO-048, UK-CO-049, UK-CO-050, UK-CO-053, UK-CO-059, UK-CO-060, UK-CO-061, UK-CO-066, UK-CO-067, UK-CO-079, UK-CO-082, UK-CO-088, UK-CO-094, UK-CO-100, UK-CO-111, UK-CO-113, UK-CO-120, UK-CO-123, UK-CO-131, UK-CO-133, UK-CO-138, UK-CO-144.
- Mã của các gói `alpha-fix` chưa có trong SHA256SUMS.txt trên Drive; đã đối chiếu với tệp mã nằm trong từng zip.
- 2026-12-29 (chiều): batch 021–035, thêm 375 ID, 490 file: UK-CO-271..290, UK-EN-031..290, UK-PR-041..135. SHA-256 khớp, WebP 1280x720. **Tổng UK mở rộng: 875/1.800 ID, 1.490 file.**
- Gói `alpha-fix-uk37-cn2`: đã thay 36/37 mã UK ở danh sách trên và CN-CH-283, CN-CH-288. UK-CH-089 giữ bản cũ vì bản mới lem mép áo.
- **Quy tắc tách nền từ đây:** với CO và PR, khung 3 là cận chất liệu, KHÔNG tách nền, giữ nguyên hình như gói `alpha-fix-uk37-cn2`. Ở batch 021–035, nhiều mã UK-CO-271..290 và UK-PR-041..135 vẫn bị mất chi tiết ở khung 3; Muse cần xuất lại file `-alpha` theo quy tắc này. Khung 1–2 còn thiếu vật thể: UK-PR-093 (mất quai đèn), UK-PR-107 (mất thư), UK-PR-117 (mất lưỡi dao). Ảnh gốc không lỗi.
- Còn lại 925 ID: UK-PR-136..380, MO, FX, CL, AU. Điểm QA là của Muse, Claude chưa chấm lại.
- 2026-12-29 (20h): batch 036–073, thêm 925 ID, 1.170 file: UK-PR-136..380, UK-MO-041..380, UK-FX-021..180, UK-CL-001..080, UK-AU-011..110. SHA-256 từng file và vỏ zip khớp, WebP mở được 1280x720, OGG mở được bằng ffprobe. **Tổng UK mở rộng: 1.800/1.800 ID, 2.660 file — ĐỦ.**
- UK-CH-091: giữ bản đang có trên repo, không thay bằng bản khác nằm trong batch 073.
- Tách nền UK-PR-136..380: ảnh gốc không lỗi, nhưng khung 3 (cận chất liệu) vẫn bị tách mất phần lớn, trái quy tắc ở trên; nặng nhất: UK-PR-147, UK-PR-188, UK-PR-199, UK-PR-205, UK-PR-253, UK-PR-297, UK-PR-315, UK-PR-322, UK-PR-354, UK-PR-365, UK-PR-379. Khung 1–2: UK-PR-147 mất quai đèn.
- Nên xem lại: UK-FX-044 lộ máy quay phim ở mép trái, UK-CL-051 đèn màu hiện đại trên hải đăng. Mới xem 32/925 ảnh mới bằng mắt, 100 âm thanh chưa ai nghe.
