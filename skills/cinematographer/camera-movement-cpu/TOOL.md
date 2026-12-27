# Công cụ chạy thật: camera-movement-cpu

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `camera_path.py`

Thiết kế đường máy 3D có gia tốc êm: dolly, truck, pan, tilt, crane, orbit, dolly zoom, cầm tay; xuất khóa JSON. Dùng khi máy giật, quá nhanh, hoặc cần camera cho Blender/Three.js/parallax.

**Đầu vào:** Loại chuyển động, quãng (mét/độ), thời gian, vị trí chủ thể.

1. Chọn chuyển động từ shot list.
2. Chạy công cụ; vượt tốc độ thì kéo dài shot, đừng nới giới hạn.
3. Nhập JSON: trục x phải, y lên, z tới.
4. Xem 3 khung đầu/giữa/cuối trước khi render trọn.

Luật:

- Bắt đầu và kết thúc bằng vận tốc gần 0.
- Dolly zoom: tiêu cự đổi tỷ lệ với khoảng cách để chủ thể giữ cỡ.

```bash
python3 skills/cinematographer/camera-movement-cpu/scripts/camera_path.py --move dolly_in --dur 5 --dist 3 --out cam.json
```

**Đầu ra:** khóa từng khung, tốc độ đỉnh.

**Nguồn:** mã tự viết; tham khảo [từ điển chuyển động](../../_vendor/cinematic-skills/references/moves.md) và [cách ra lệnh máy](../../_vendor/cinematic-skills/references/instructions.md) (MIT).
