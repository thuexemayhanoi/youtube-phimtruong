# Công cụ chạy thật: particle-effects-cpu

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `rockfall.py`

Đá lăn trên sườn dốc có vật lý, bụi và rung máy, vân đá lấy từ chính plate. Dùng cho cảnh Sơn Tinh dời núi, lở đất (đang HOLD về độ chân thực).

**Đầu vào:** Plate; đường sườn dốc; vùng đá mẫu `--tex`.

1. Kẻ `--slope` theo mép đất thật.
2. Chọn `--tex` vùng toàn đá; công cụ cảnh báo khi lẫn trời hoặc bóng đen.
3. Đặt `--height-m` đúng tỷ lệ để đá rơi không như đồ chơi.
4. Xem từng khung lúc va chạm.

Luật:

- Đá lớn ≤ 0.06 chiều cao khung; gần hơn sẽ lộ CGI.
- Chỉ thử trên plate đã có bụi và đá vỡ (`VN-STTT-FX-015`, `CN-FX-015`). Trên nền đá trống đá vẫn trông như dán vào.
- `--gain` chỉnh sáng đá theo nền, `--haze` phủ sương theo độ xa.
- Thêm `sfx quake` cùng thời điểm rung.

```bash
python3 skills/vfx-supervisor/particle-effects-cpu/scripts/rockfall.py plate.jpg --slope 0,0.72,0.45,1.05 --tex 0.02,0.8,0.2,0.16 --out rock.mp4
```

**Đầu ra:** MP4, số va chạm, độ lún.

**Nguồn:** tự phát triển.
