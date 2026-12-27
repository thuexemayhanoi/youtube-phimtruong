# Công cụ chạy thật: lighting-design

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `light_measure.py`

Thiết kế và đo ánh sáng: hướng sáng chính, tương phản, nhiệt màu, cháy/bết; so hai shot. Dùng khi ghép cảnh lệch sáng hoặc kiểm plate mới.

**Đầu vào:** Khung hình hoặc plate.

1. Nêu nguồn sáng có lý do trong cảnh (nắng, đuốc, chớp).
2. Ghi `key_light` cho từng shot.
3. Đo ảnh; so các shot cùng cảnh bằng `--match`.
4. Lệch nhẹ: `color-grade --match`. Sai bên sáng: tạo lại hoặc lật khung nếu không có chữ/đạo cụ bên tay.

Luật:

- So `--match` chỉ có nghĩa trong cùng một cảnh.
- Ảnh ngược sáng: số đo hướng phản ánh vùng sáng nhất, phải nhìn lại bằng mắt.

```bash
python3 skills/cinematographer/lighting-design/scripts/light_measure.py a.jpg b.jpg --match
```

**Đầu ra:** hướng sáng, stop tương phản, độ ấm.

**Nguồn:** tự phát triển.
