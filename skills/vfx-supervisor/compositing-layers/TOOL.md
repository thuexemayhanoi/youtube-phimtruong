# Công cụ chạy thật: compositing-layers

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `composite.py`

Ghép nhân vật alpha vào bối cảnh: khớp sáng và màu, viền sạch, light wrap, bóng tiếp đất, hạt. Dùng khi nhân vật trông như dán lên nền.

**Đầu vào:** PNG alpha; plate nền.

1. Cắt đúng một dáng bằng `--crop`.
2. Đặt `--foot` ở mặt đất thật, `--height` theo người/vật trong cảnh.
3. Sáng tự dò sai thì ép `--light left|right`.
4. Phóng 200% xem tóc, viền áo, bàn chân.

Luật:

- Ánh sáng trên người phải cùng bên với nguồn sáng nền; ngược thì chọn dáng khác.
- Người đứng sau cỏ/đá cần lớp tiền cảnh che chân.

```bash
python3 skills/vfx-supervisor/compositing-layers/scripts/composite.py nv-alpha.png nen.jpg --crop 820,0,400,1150 --foot 0.36,0.93 --height 0.42 --out ghep.png
```

**Đầu ra:** PNG ghép, ΔE trước/sau.

**Nguồn:** quy trình comp phổ thông, tự viết.
