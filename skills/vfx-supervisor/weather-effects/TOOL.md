# Công cụ chạy thật: weather-effects

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `atmosphere.py`

Phủ mưa nhiều lớp, sương trôi, chớp có giới hạn an toàn, hạt phim lên ảnh hoặc video. Dùng cho cảnh giông, núi sương, chuyển tông.

**Đầu vào:** Ảnh hoặc MP4; mức mưa, sương, gió, mốc chớp.

1. Chọn hướng gió khớp lau sậy, tóc, mây trong plate.
2. Mưa 0.3 nhẹ, 0.7 giông; sương đặt `--fog-y` ở chân núi.
3. Chớp: 1–2 lần mỗi shot, khớp tiếng sấm trễ 0,5–3 giây.
4. Xem khung lúc chớp để chắc không cháy mặt.

Luật:

- Tối đa 3 chớp mỗi giây.
- Mưa phải sáng theo nền; nền tối thì mưa tối.

```bash
python3 skills/vfx-supervisor/weather-effects/scripts/atmosphere.py plate.jpg --rain 0.7 --fog 0.35 --lightning 1.0 --out storm.mp4
```

**Đầu ra:** MP4, giây/khung, số chớp.

**Nguồn:** tự phát triển.
