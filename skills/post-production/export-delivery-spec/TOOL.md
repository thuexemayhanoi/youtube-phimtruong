# Công cụ chạy thật: export-delivery-spec

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `film_qa.py`

QA máy trước khi giao: chuẩn file, khung đen, đứng hình, lặng, loudness, chớp, contact sheet. Dùng cho mọi file sắp giao hoặc đăng.

**Đầu vào:** MP4 cuối; thời lượng mong đợi.

1. Chạy với `--expect` và `--sheet`.
2. Sửa hết LỖI; từng LƯU Ý ghi “có chủ ý” hoặc sửa.
3. Mở contact sheet, rồi xem trọn phim có tiếng.
4. Đưa điểm vào `qa-gate-review`.

Luật:

- yuv420p bắt buộc; yuv444p không chạy trên nhiều điện thoại.
- Đạt máy chưa phải PASS.

```bash
python3 skills/post-production/export-delivery-spec/scripts/film_qa.py film.mp4 --expect 26 --sheet sheet.jpg
```

**Đầu ra:** báo cáo lỗi, ảnh tổng hợp.

**Nguồn:** dùng flash_check.py và contact_sheet.py của cinematic-skills (MIT, nguyên bản); phần còn lại tự viết.
