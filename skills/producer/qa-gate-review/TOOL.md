# Công cụ chạy thật: qa-gate-review

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `gate.py`

Cổng quyết định GO/HOLD trước khi mở rộng: đoạn thử 20–30 giây, từng cảnh, phát hành. Dùng khi hỏi đã đủ điều kiện làm phim dài hay đăng chưa.

**Đầu vào:** `gate.json`: stage và điểm từng trục kèm bằng chứng, người đã xem.

1. Chọn stage: `test-30s`, `scene`, `release`.
2. Mỗi trục ghi điểm, đường dẫn bằng chứng, `viewed_by`.
3. Chạy cổng. HOLD: sửa đúng trục hỏng rồi chấm lại.
4. GO chỉ có giá trị cho stage đó.

Luật:

- Trục thiếu bằng chứng tính là chưa kiểm.
- Không lấy điểm trung bình để che một trục dưới 7.

```bash
python3 skills/producer/qa-gate-review/scripts/gate.py gate.json
```

**Đầu ra:** GO hoặc HOLD và trục hỏng.

**Nguồn:** luật từ AGENTS.md mục 4.
