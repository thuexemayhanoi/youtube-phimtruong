# Công cụ chạy thật: vfx-shot-planning

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `vfx_check.py`

Bóc tách VFX: hiệu ứng nào làm bằng skill nào, tốn bao nhiêu CPU, cái nào bộ công cụ hiện chưa làm được. Dùng trước khi hứa một shot nhiều kỹ xảo.

**Đầu vào:** `shots.json` hoặc `scenes.json` có `vfx`.

1. Chạy công cụ, xuất CSV.
2. Mục CHƯA CÓ: chọn footage có quyền, mô phỏng 3D, hoặc viết lại shot.
3. Làm thử hiệu ứng khó nhất trước.

Luật:

- Mỗi hiệu ứng tương tác với cảnh ít nhất một điểm: ánh sáng, bóng, gió, nước bắn.
- Hiệu ứng phục vụ câu chuyện; bỏ được thì bỏ.

```bash
python3 skills/vfx-supervisor/vfx-shot-planning/scripts/vfx_check.py scenes.json --csv vfx.csv
```

**Đầu ra:** danh sách kỹ thuật, phút CPU, mục bị chặn.

**Nguồn:** alterlab-cdm-vfx-pipeline (MIT) về bảng VFX, mã tự viết.
