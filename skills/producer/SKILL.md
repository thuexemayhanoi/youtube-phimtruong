---
name: producer
description: Dùng khi lập hoặc kiểm tra hồ sơ nhà sản xuất – ngân sách và lịch cho pilot Sơn Tinh – Thủy Tinh.
---

# Nhà sản xuất – ngân sách và lịch

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Đổi phút sang frame. Tách 4 kho V1 khỏi pilot, đối chiếu số ID và HOLD trong manifest.
2. Ước tính giờ CPU từ giây đo được mỗi shot, ghi RAM đỉnh. Thiếu phép đo thì để trống, không ngoại suy từ animatic.
3. Giao giới hạn thời gian cho biên kịch. Chặn vượt chi phí hoặc yêu cầu GPU.

Trả khối `producer` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "minutes": 45,
  "fps": 24,
  "frames": 64800,
  "studios": {
    "US": 200,
    "CN": 200,
    "KR": 200,
    "UK": 200
  },
  "cost": 0,
  "device": "cpu"
}
```

Chạy `python3 qa/check.py plan.json producer` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
