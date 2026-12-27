---
name: cinematographer
description: Dùng khi lập hoặc kiểm tra hồ sơ quay phim – ống kính và ánh sáng cho pilot Sơn Tinh – Thủy Tinh.
---

# Quay phim – ống kính và ánh sáng

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Chọn tiêu cự tương đương full frame theo độ sâu từng shot. Khóa nét vào tay rồi chuyển sang mắt khi cắt cận.
2. Vẽ hướng sáng chính theo bờ sông, ghi nguồn phản xạ và đường tracking. So bóng trên mặt với trượng ở hai đầu cắt.
3. Giao sơ đồ sáng cho VFX. Thử proxy 480p trước, 720p mặc định, 1080p cần số đo ổn định.

Trả khối `cinematographer` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "size": [
    854,
    480
  ],
  "lens_mm": [
    24,
    40,
    85
  ],
  "key": [
    "left",
    "left",
    "left"
  ],
  "moves": [
    "static",
    "track",
    "static"
  ]
}
```

Chạy `python3 qa/check.py plan.json cinematographer` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
