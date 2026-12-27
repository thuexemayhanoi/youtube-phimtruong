# Công cụ chạy thật: production-planning

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `plan_budget.py`

Lập kế hoạch sản xuất phim theo thời lượng: chia hồi, số shot, số khung hình, giờ render CPU, số ngày. Dùng khi bắt đầu một phim, đổi thời lượng, hoặc hỏi bao lâu thì xong.

**Đầu vào:** `scenes.json` (mã cảnh, hồi, giây); tốc độ render đo thật (giây/khung) từ một shot thử.

1. Đo giây/khung bằng một shot thử đúng profile; không đoán.
2. Chạy công cụ, đối chiếu tổng giây với mục tiêu (lệch ≤ 2%).
3. Nhân hệ số làm lại 1,5; chia theo giờ máy mỗi ngày.
4. Nếu quá 30 ngày: hạ LOW 480p, tăng tái dùng plate, giảm shot mô phỏng.
5. Ghi kế hoạch theo lô 20–30 ID, chuyển sang `checkpoint-manifest`.

Luật:

- 45 phút ở 24 fps = 64.800 khung.
- Không lập lịch cho kỹ thuật chưa PASS; để riêng thành rủi ro.

```bash
python3 skills/producer/production-planning/scripts/plan_budget.py scenes.json --sec-per-frame 0.03
```

**Đầu ra:** khung hình, số shot, giờ CPU, số ngày.

**Nguồn:** ý tưởng từ alterlab-cdm-production-manager (MIT), viết lại.
