# Công cụ chạy thật: lens-focal-choice

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `lens_calc.py`

Tính ống kính, khoảng cách đặt máy, vùng nét cho từng cỡ cảnh. Dùng khi chọn tiêu cự, mặt bị méo, nền quá nét/mờ, hoặc đặt máy ảo.

**Đầu vào:** Cỡ cảnh, tiêu cự, khẩu độ; chiều sâu bối cảnh nếu có.

1. Chọn cỡ cảnh trước, tiêu cự sau.
2. Chạy công cụ lấy khoảng cách và vùng nét.
3. Đặt máy 3D hoặc ghi vào yêu cầu tạo ảnh.
4. Khóa một bộ 3 tiêu cự cho cả phim (gợi ý 28/50/85).

Luật:

- Cận mặt ≥ 50 mm.
- Cùng một đoạn thoại: hai chiều máy dùng cùng tiêu cự và khoảng cách.

```bash
python3 skills/cinematographer/lens-focal-choice/scripts/lens_calc.py --size CU --lens 85 --f 2.8
```

**Đầu ra:** góc nhìn, khoảng cách, vùng nét.

**Nguồn:** công thức quang học phổ thông, tự viết.
