# Công cụ chạy thật: color-grade

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `grade.py`

Chỉnh màu bằng LUT .cube: khớp shot trước, tạo tông sau, kiểm cháy/bết và thẻ bt709. Dùng khi các shot lệch màu hoặc cần tông bình minh, giông, thủy cung.

**Đầu vào:** MP4 hoặc khung hình; look: neutral, dawn, storm, court, water, after.

1. Chọn shot chuẩn của cảnh.
2. `--match` các shot còn lại về shot chuẩn.
3. Áp một look cho cả cảnh, `--strength` 0.6–1.0.
4. Xem khung có da người trước/sau.

Luật:

- Đúng trước, đẹp sau.
- Không khớp shot của hai cảnh khác giờ sáng.
- Da ngả lục hoặc tím thì giảm strength.

```bash
python3 skills/post-production/color-grade/scripts/grade.py --in /duong/dan/shot.mp4 --look storm --out shot_g.mp4
```

**Đầu ra:** MP4 bt709, LUT, % cháy/bết.

**Nguồn:** thứ tự khớp → look từ colorist của full-production-studio (MIT), mã tự viết.
