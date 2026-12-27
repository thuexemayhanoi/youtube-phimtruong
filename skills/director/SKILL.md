---
name: director
description: Dùng khi lập hoặc kiểm tra hồ sơ đạo diễn – phân cảnh cho pilot Sơn Tinh – Thủy Tinh.
---

# Đạo diễn – phân cảnh

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Vẽ trục giữa người cứu và dân làng. Dùng toàn cảnh định vị, trung cảnh tiếp xúc và cận phản ứng.
2. Ghi điểm nhìn, hướng ra khung, hành động đầu và cuối mỗi shot. Cắt theo ánh mắt sau cú hạ trượng.
3. Giao mã shot cho quay phim và mỹ thuật. Nếu đảo hướng phải thêm cảnh trung tính và cập nhật kế hoạch.

Trả khối `director` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "shots": [
    "S01",
    "S02",
    "S03"
  ],
  "sizes": [
    "wide",
    "medium",
    "close"
  ],
  "axis": [
    "right",
    "right",
    "right"
  ],
  "actions": [
    "Sóng lấn bờ trái",
    "Sơn Tinh bước tới và hạ trượng",
    "Mắt chàng dõi theo người cuối qua dốc"
  ]
}
```

Chạy `python3 qa/check.py plan.json director` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
