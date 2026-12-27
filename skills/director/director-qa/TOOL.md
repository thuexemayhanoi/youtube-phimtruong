# Công cụ chạy thật: director-qa

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `take_review.py`

Duyệt take có lý do: chọn, loại, làm lại; mỗi shot đúng một take. Dùng khi có nhiều bản tạo từ Muse/engine cần chọn.

**Đầu vào:** `reviews.json`; `shots.json`.

1. Mở từng take, xem ở tốc độ thường rồi từng khung quanh mặt và tay.
2. Chấm identity, motion, continuity, composition, technical.
3. Loại hoặc làm lại phải có mã lý do; sửa một biến mỗi lần.
4. Chạy công cụ; shot chưa có take thì vào danh sách mở.

Luật:

- Trục dưới 7 không được chọn.
- Hỏng cùng lỗi 3 lần: đổi cách làm (cắt shot, đổi góc), đừng thử lại y hệt.

```bash
python3 skills/director/director-qa/scripts/take_review.py reviews.json --shots shots.json
```

**Đầu ra:** take được chọn, shot còn mở.

**Nguồn:** review-and-assemble (MIT); [duyệt đạo diễn](../../_vendor/director-agent/references/director-review.md); [soát shot](../../_vendor/cinematic-skills/references/review.md).
