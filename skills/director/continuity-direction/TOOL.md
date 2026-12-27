# Công cụ chạy thật: continuity-direction

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `continuity_check.py`

Soát liên tục giữa các shot: trục 180°, hướng nhìn, trang phục, đạo cụ, hướng sáng. Dùng trước khi tạo shot và khi duyệt bản dựng.

**Đầu vào:** `shots.json`, `scenes.json`.

1. Khóa trục và hướng nhìn của từng nhân vật khi vào cảnh.
2. Ghi trạng thái đạo cụ dạng `nguyên>vỡ`; shot sau bắt đầu từ trạng thái cuối.
3. Chạy công cụ; nhảy trục có chủ ý thì thêm `axis_reset: true` và shot trung gian.
4. Khi có khung thật: đo thêm bằng `lighting-design --match` và `character-identity-sheet compare`.

Luật:

- Lỗi đổi mặt, đổi đồ, đổi bên sáng là lỗi chặn.
- Sửa shot sai, không sửa shot chuẩn.

```bash
python3 skills/director/continuity-direction/scripts/continuity_check.py shots.json --scenes scenes.json
```

**Đầu ra:** lỗi nối theo từng cặp shot.

**Nguồn:** director-agent (MIT): [luật liên tục](../../_vendor/director-agent/references/continuity-rules.md), [nhiều shot](../../_vendor/director-agent/references/multi-shot-continuity.md).
