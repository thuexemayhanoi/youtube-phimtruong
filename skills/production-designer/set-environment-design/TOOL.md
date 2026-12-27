# Công cụ chạy thật: set-environment-design

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `set_coverage.py`

Quản lý bối cảnh: cảnh nào dùng set nào, thiếu góc toàn/trung/cận hay giờ sáng nào, tái dùng được bao nhiêu. Dùng khi lên danh sách plate cần làm thêm.

**Đầu vào:** `scenes.json`; `sets.json` khai góc quay nếu có.

1. Chạy công cụ lấy danh sách set và giờ sáng.
2. Set dùng nhiều giờ sáng: làm plate riêng, giữ nguyên hình khối và vị trí núi/sông.
3. Set ≥ 100 giây phim phải đủ toàn, trung, cận.
4. Chia lớp trước/giữa/sau để dùng thị sai và ghép.

Luật:

- Sơ đồ vị trí núi, sông, cổng thành cố định cho cả phim.
- Ưu tiên tái dùng trước khi tạo mới.

```bash
python3 skills/production-designer/set-environment-design/scripts/set_coverage.py scenes.json
```

**Đầu ra:** set đã dùng/chưa dùng, góc thiếu.

**Nguồn:** tự phát triển.
