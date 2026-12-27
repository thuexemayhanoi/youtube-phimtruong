# Công cụ chạy thật: shorts-trailer

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `reframe.py`

Cắt phim ngang thành Shorts 9:16 bám chủ thể, hoặc nền mờ; chọn đoạn tự đứng được. Dùng khi cần Shorts, teaser quảng bá phim dài.

**Đầu vào:** MP4; mốc giây; vị trí ngang của chủ thể.

1. Chọn đoạn có mở – căng – câu hỏi, 15–45 giây.
2. Khung đầu có người hoặc chuyển động ngay.
3. Khai `--x` theo chủ thể.
4. Kết ở câu hỏi, trỏ về phim dài.
5. Kiểm lại bằng `export-delivery-spec`.

Luật:

- Nguồn 480p phóng 2,7 lần sẽ mềm: làm bản dọc riêng từ plate gốc 2048 px.
- Không cắt lộ kết phim.

```bash
python3 skills/distribution/shorts-trailer/scripts/reframe.py film.mp4 --start 5 --end 25 --x 0:0.4,8:0.6 --out short.mp4
```

**Đầu ra:** MP4 720×1280, hệ số phóng.

**Nguồn:** yt-shorts (MIT) về đoạn tự đứng được, mã tự viết.
