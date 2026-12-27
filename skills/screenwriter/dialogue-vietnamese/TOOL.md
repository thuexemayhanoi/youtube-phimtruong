# Công cụ chạy thật: dialogue-vietnamese

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `dialogue_check.py`

Viết và gọt lời thoại tiếng Việt cho phim cổ trang, thần thoại: ngắn, có ẩn ý, không từ hiện đại, vừa hơi đọc. Dùng khi lời thoại sáo, dài, giống nhau, hoặc lẫn từ đời nay.

**Đầu vào:** Kịch bản `.fountain`.

1. Mỗi câu là một nước đi: xin, dọa, né, thử.
2. Che tên vẫn phải đoán được ai nói: chọn độ dài câu và cách xưng hô riêng.
3. Bỏ câu người nghe đã biết.
4. Đọc to; quá 32 âm tiết thì ngắt.
5. Chạy công cụ; thời lượng nói phải vừa shot.

Luật:

- Xưng hô: ta/ngươi, thưa ngài, cha/con; không “ok, hệ thống, phút giây”.
- Không nói thẳng “ta rất giận”; để tay buông chuỗi ngọc.

```bash
python3 skills/screenwriter/dialogue-vietnamese/scripts/dialogue_check.py phim.fountain
```

**Đầu ra:** giây nói, âm tiết trung bình mỗi nhân vật.

**Nguồn:** sw-dialogue (MIT) về hành động dưới lời; danh sách từ tiếng Việt tự biên soạn.
