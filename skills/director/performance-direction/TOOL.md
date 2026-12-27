# Công cụ chạy thật: performance-direction

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `acting_check.py`

Chỉ đạo diễn xuất bằng hành vi: mắt, hơi thở, tay, khoảng cách, vị trí. Dùng khi nhân vật đơ, prompt chỉ ghi “buồn/giận”, hoặc cần thiết kế di chuyển trong cảnh.

**Đầu vào:** `shots.json` có `action`, `cast`.

1. Xác định nhân vật muốn gì ở người đối diện trong shot này.
2. Viết 2–4 hành vi theo thứ tự thời gian: kích thích → hơi thở → mắt → tay/thân → lời.
3. Cận mặt: bắt buộc nêu mắt, miệng hoặc hơi thở.
4. Đổi quyền lực bằng độ cao, khoảng cách, ai quay lưng.
5. Chạy công cụ.

Luật:

- Mắt đổi trước, đầu theo sau, thân sau cùng.
- Dưới 1 hành động mỗi giây; giữ một khoảng lặng sau câu nặng nhất.

```bash
python3 skills/director/performance-direction/scripts/acting_check.py shots.json
```

**Đầu ra:** shot thiếu hành vi hoặc quá dày.

**Nguồn:** director-agent (MIT): [diễn xuất và vị trí](../../_vendor/director-agent/references/blocking-and-performance.md).
