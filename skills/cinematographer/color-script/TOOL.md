# Công cụ chạy thật: color-script

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `color_script.py`

Kịch bản màu cho cả phim: bảng màu theo cảnh, dải màu tổng thể, đo plate lệch màu. Dùng khi định tông phim hoặc plate mới “không cùng phim”.

**Đầu vào:** `scenes.json` có `palette` 3–5 mã màu, `emotion`.

1. Một câu ý tưởng màu (vd: đất ấm chống nước lạnh).
2. Gán màu chủ, màu nhấn theo cảm xúc cảnh.
3. Vẽ dải màu, nhìn xem đường đi màu có theo truyện.
4. Đo plate so với cảnh; lệch thì chỉnh màu hoặc tạo lại.

Luật:

- Màu mở phim phải trở lại, đã biến đổi, ở cuối phim.
- Da người phải tin được trong mọi bảng màu.

```bash
python3 skills/cinematographer/color-script/scripts/color_script.py scenes.json --png color_script.png
```

**Đầu ra:** dải màu, ΔE của plate.

**Nguồn:** color-script của cinema-skills (MIT), viết lại, mã tự viết.
