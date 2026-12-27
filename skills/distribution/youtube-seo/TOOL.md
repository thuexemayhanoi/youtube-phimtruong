# Công cụ chạy thật: youtube-seo

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `yt_meta.py`

Viết và kiểm tiêu đề, mô tả, chương, thẻ, nhãn AI cho YouTube. Dùng khi chuẩn bị đăng phim hoặc video khó được tìm thấy.

**Đầu vào:** Phim đã xong; cụm từ người xem thật sự gõ; `upload.json`.

1. Tìm cụm từ bằng gợi ý tìm kiếm YouTube, chọn một cụm cụ thể nhất phim trả lời được.
2. Viết 5–10 tiêu đề, giữ 1 chính và 2 dự phòng để thử A/B.
3. Hai dòng đầu mô tả nói phim cho người xem điều gì.
4. Chương đặt theo nội dung, đầu ở 0:00.
5. Chạy công cụ; để private, chủ kênh tự công khai.

Luật:

- Không hứa thứ phim không có.
- Bật nhãn nội dung AI cho hình ảnh/giọng chân thực.
- Không tự đăng, không tự đổi tiêu đề/mô tả video đang có trên kênh.

```bash
python3 skills/distribution/youtube-seo/scripts/yt_meta.py upload.json --dur 2700 --txt mo_ta.txt
```

**Đầu ra:** lỗi giới hạn, file mô tả.

**Nguồn:** youtube-skill (MIT) và yt-seo của full-production-studio (MIT), viết lại, mã tự viết.
