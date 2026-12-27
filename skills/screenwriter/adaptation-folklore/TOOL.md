# Công cụ chạy thật: adaptation-folklore

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `legend_check.py`

Chuyển thể truyền thuyết Việt: giữ mô-típ cốt lõi, đánh dấu phần hư cấu, không biến hư cấu thành sử. Dùng khi làm Sơn Tinh – Thủy Tinh hoặc truyện dân gian khác.

**Đầu vào:** `scenes.json` có `origin`: legend | invented; `motifs.json` nếu là truyện khác.

1. Liệt kê mô-típ mà khán giả Việt chờ (kén rể, sính lễ chín ngà/chín cựa/chín hồng mao, nước dâng – đất cao, lũ hằng năm).
2. Gắn origin từng cảnh.
3. Hư cấu ở chỗ truyền thuyết im lặng: động cơ, tiếng nói Mỵ Nương.
4. Chạy công cụ; thiếu mô-típ hoặc hư cấu > 35% thì sửa.
5. Ghi câu “diễn giải nghệ thuật” trong mô tả phim.

Luật:

- Dị bản khác nhau về số lượng lễ vật: chọn một và dùng nhất quán.
- Không khẳng định trang phục, nhạc cụ là chứng cứ lịch sử.

```bash
python3 skills/screenwriter/adaptation-folklore/scripts/legend_check.py scenes.json
```

**Đầu ra:** mô-típ đạt/thiếu, % hư cấu.

**Nguồn:** tự phát triển.
