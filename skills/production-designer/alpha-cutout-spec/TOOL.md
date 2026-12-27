# Công cụ chạy thật: alpha-cutout-spec

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `image_qa.py`

Kiểm kỹ thuật ảnh tài sản hàng loạt: kích thước, tỷ lệ, độ nét, cháy/bết, viền alpha. Dùng ngay sau khi nhận một lô ảnh, trước khi chấm thẩm mỹ.

**Đầu vào:** Ảnh JPG/PNG.

1. Chạy trên cả lô; loại ảnh LỖI.
2. Mở từng ảnh còn lại: tay, ngón, mắt, chữ lạ, số lượng (ngà, cựa, hồng mao).
3. Đếm chi tiết thần thoại bằng ảnh cắt cận.
4. Ghi điểm 6 trục vào manifest.

Luật:

- Đạt máy chưa phải PASS.
- Không upscale ảnh nhỏ để qua cửa.

```bash
python3 skills/production-designer/alpha-cutout-spec/scripts/image_qa.py lo/*.jpg
```

**Đầu ra:** kích thước, nét, cháy, alpha từng ảnh.

**Nguồn:** tự phát triển.
