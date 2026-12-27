# Công cụ chạy thật: scene-outline

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `scene_check.py`

Viết và sửa từng cảnh sao cho có mục tiêu, trở lực và giá trị đổi chiều. Dùng khi cảnh “không xảy ra gì”, chỉ kể lể, hoặc cần cắt gọn.

**Đầu vào:** `scenes.json` với goal, obstacle, value_in, value_out.

1. Ghi giá trị đầu cảnh và cuối cảnh; giống nhau thì bỏ hoặc gộp.
2. Ai muốn gì ngay lúc này, ai cản, bằng cách nào.
3. Vào muộn, ra sớm: cắt chào hỏi, cắt đoạn sau bước ngoặt.
4. Đổi lời giải thích thành hành động với đạo cụ.
5. Hỏi: xóa cảnh này phim mất gì? Không mất gì thì xóa.

Luật:

- Mỗi cảnh một bước ngoặt.
- Hai cảnh liền nhau không kết thúc cùng một cảm giác.

```bash
python3 skills/screenwriter/scene-outline/scripts/scene_check.py scenes.json
```

**Đầu ra:** số cảnh có đổi giá trị.

**Nguồn:** screenwriting-skills (MIT) và scene-breakdown của cinema-skills (MIT), viết lại.
