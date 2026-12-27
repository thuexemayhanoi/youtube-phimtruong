---
name: production-designer
description: Dùng khi lập hoặc kiểm tra hồ sơ mỹ thuật – khóa nhận diện cho pilot Sơn Tinh – Thủy Tinh.
---

# Mỹ thuật – khóa nhận diện

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Tra ID và phiên bản mặt, lễ phục, trượng và thung lũng. Loại ID HOLD. Dùng ảnh chính diện, nghiêng và ba phần tư.
2. Ghi tay cầm, vệt ướt, màu vải và chiều cao tương đối ở đầu và cuối cảnh. Đối chiếu đường chân trời với plate.
3. Giao bảng khóa cho VFX, ghi thiếu góc ảnh là HOLD. Không suy ra rig từ alpha.

Trả khối `production-designer` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "locks": {
    "CH-001": "v1",
    "CO-001": "v1",
    "PR-001": "v1",
    "EN-001": "v1"
  },
  "hand": [
    "right",
    "right"
  ],
  "fabric": "vải thô sẫm, gấu áo ướt"
}
```

Chạy `python3 qa/check.py plan.json production-designer` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
