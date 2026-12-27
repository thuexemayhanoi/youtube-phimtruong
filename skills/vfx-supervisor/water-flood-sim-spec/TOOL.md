# Công cụ chạy thật: water-flood-sim-spec

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `flow_water.py`

Làm sông, biển, lũ trong ảnh chảy thật mà giữ nguyên chất ảnh (flow-map hai pha). Dùng khi nước đứng im trong plate.

**Đầu vào:** Plate; `water.json`: vùng nước, đường chân trời, hướng, tốc độ.

1. Vẽ đa giác vùng nước; khoét thuyền, đá, lau sậy bằng `hole`.
2. Hướng chảy theo góc: 0 sang phải, 90 xuống dưới, 180 sang trái.
3. Xem khung 0, 1, 2 giây; chỗ bờ bị kéo thì thu đa giác.
4. Ghép vào `layered-background --water` hoặc phủ mưa.

Luật:

- speed 0.02–0.06 sông thường, 0.08–0.12 lũ; trên 0.2 trông như tua nhanh.
- Không tạo được sóng vỗ, nước dâng, bắn tung: việc đó cần mô phỏng.

```bash
python3 skills/vfx-supervisor/water-flood-sim-spec/scripts/flow_water.py plate.jpg water.json --out water.mp4
```

**Đầu ra:** MP4; đo nước không giật nhịp, bờ đứng yên.

**Nguồn:** kỹ thuật flow-map phổ thông, tự viết.
