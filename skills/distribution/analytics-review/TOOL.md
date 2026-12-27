# Công cụ chạy thật: analytics-review

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `retention.py`

Đọc giữ chân người xem sau khi đăng, tìm giây rơi mạnh và cảnh gây rơi. Dùng sau 2 và 7 ngày phát hành (đang HOLD tới khi có dữ liệu thật của phim).

**Đầu vào:** CSV giữ chân từ YouTube Studio; `scenes.json`.

1. Xuất CSV, chạy công cụ.
2. Dưới 60% sau 30 giây: sửa mở đầu của phim sau, thử thumbnail khác cho phim này.
3. Từng chỗ rơi: xem lại cảnh đó, ghi một giả thuyết.
4. Đổi một thứ mỗi lần, chờ đủ dữ liệu.

Luật:

- So với các video khác của chính kênh.
- Không suy luận từ vài chục lượt xem.

```bash
python3 skills/distribution/analytics-review/scripts/retention.py retention.csv --dur 2700 --scenes scenes.json
```

**Đầu ra:** % còn xem ở 30 giây, chỗ rơi theo cảnh.

**Nguồn:** yt-retention (MIT), mã tự viết.
