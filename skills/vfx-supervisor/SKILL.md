---
name: vfx-supervisor
description: Dùng khi lập hoặc kiểm tra hồ sơ kỹ xảo – chuyển động và va chạm cho pilot Sơn Tinh – Thủy Tinh.
---

# Kỹ xảo – chuyển động và va chạm

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Tách sóng sau người, mặt nạ chân, đất nâng và bụi trước ống kính. Khóa chân trụ theo mặt đất.
2. Ghi frame tiếp xúc trước đá văng, chiều dòng, bóng tiếp xúc và mã cache CPU theo shot. Kiểm tra xuyên vật và trượt chân từng frame.
3. Giao mốc va chạm cho Foley. Giữ motion HOLD tới khi xem chuyển động thật.

Trả khối `vfx-supervisor` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "layers": [
    "FX-007",
    "FX-015",
    "MO-001"
  ],
  "contact": 296,
  "debris": 300,
  "motion": "HOLD",
  "cache": "S02-v1"
}
```

Chạy `python3 qa/check.py plan.json vfx-supervisor` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
