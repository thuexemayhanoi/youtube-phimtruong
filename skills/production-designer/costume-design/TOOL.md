# Công cụ chạy thật: costume-design

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `wardrobe_matrix.py`

Ma trận nhân vật × cảnh × trang phục/đạo cụ; phát hiện thiếu đồ, đổi đồ vô cớ. Dùng khi lập dàn cảnh hoặc chuẩn bị tạo shot.

**Đầu vào:** `scenes.json`; `costume_map.json` (đồ thuộc ai).

1. Chạy công cụ, xuất CSV.
2. Mỗi lần ĐỔI phải có lý do trong truyện (lễ, chiến, di tản, ướt, rách).
3. Đồ bẩn/ướt/rách là phiên bản mới có ID riêng.

Luật:

- Vật liệu tự nhiên: sợi thô, gỗ, tre, đồng; không bóng nhựa.
- Hoa văn “lấy cảm hứng Đông Sơn”, không khẳng định phục dựng.

```bash
python3 skills/production-designer/costume-design/scripts/wardrobe_matrix.py scenes.json --map costume_map.json --csv wardrobe.csv
```

**Đầu ra:** ma trận trang phục, lần đổi.

**Nguồn:** scene-breakdown (MIT) về bóc tách, mã tự viết.
