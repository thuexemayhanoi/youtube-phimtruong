# Công cụ chạy thật: script-format

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `fountain_parse.py`

Viết và phân tích kịch bản tiếng Việt dạng Fountain (NỘI/NGOẠI, hành động, lời thoại) thành dữ liệu cảnh. Dùng khi nhận kịch bản thô hoặc chuyển kịch bản sang shot list.

**Đầu vào:** File `.fountain` UTF-8.

1. Tiêu đề cảnh: `NGOẠI. BẾN SÔNG - CHIỀU`.
2. Hành động ở thì hiện tại, chỉ viết thứ thấy và nghe được, mỗi đoạn ≤ 320 ký tự.
3. Tên nhân vật VIẾT HOA một dòng, lời thoại dòng dưới, cách đoạn bằng dòng trống.
4. Chạy công cụ, xuất JSON cho đạo diễn.

Luật:

- Không viết “cảm thấy”, “nhớ lại”: đổi thành hành vi quay được.
- Không ghi góc máy trong kịch bản; đó là việc của `shot-list`.

```bash
python3 skills/screenwriter/script-format/scripts/fountain_parse.py phim.fountain --out scenes_text.json
```

**Đầu ra:** cảnh, lời thoại, danh sách nhân vật.

**Nguồn:** structure-screenplay (MIT) gợi ý ID ổn định, mã tự viết.
