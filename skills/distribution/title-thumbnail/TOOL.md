# Công cụ chạy thật: title-thumbnail

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `thumbnail.py`

Dựng thumbnail 1280×720 từ khung phim thật, chữ Việt đủ dấu, tự kiểm đọc được ở cỡ điện thoại. Dùng khi cần ảnh bìa hoặc CTR thấp.

**Đầu vào:** Khung phim nét; 2–5 chữ; tiêu đề.

1. Chọn khung có một gương mặt hoặc một vật chính.
2. Chữ bổ sung cho tiêu đề, không lặp.
3. Làm 2–3 ý tưởng khác nhau, không phải ba bản cắt.
4. Nhìn bản xem thử 168 px; không đọc được thì bớt chữ.

Luật:

- Khung phải có trong phim.
- Góc dưới phải để trống cho nhãn thời lượng.

```bash
python3 skills/distribution/title-thumbnail/scripts/thumbnail.py frame.jpg --text 'ĐẾN MUỘN' --out thumb.jpg --preview xem.png
```

**Đầu ra:** JPG < 2 MB, cỡ chữ trên điện thoại.

**Nguồn:** nguyên tắc từ youtube-skill (MIT), mã tự viết; font Inter (OFL).
