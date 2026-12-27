---
name: screenwriter
description: Dùng khi lập hoặc kiểm tra hồ sơ biên kịch – nhịp hồi và thoại cho pilot Sơn Tinh – Thủy Tinh.
---

# Biên kịch – nhịp hồi và thoại

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Chia phút cho dựng thế giới, thử thách, đối đầu và dư âm. Ghi lựa chọn làm đổi cục diện mỗi hồi.
2. Viết cảnh 26 giây bằng động từ nhìn thấy được. Tách mục tiêu, vật cản và bước ngoặt. Đọc thử câu thoại trong cửa sổ dub.
3. Giao beat và câu thoại cho đạo diễn. Sửa nếu bỏ lời kể khiến hành động không còn hiểu được.

Trả khối `screenwriter` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "acts": [
    8,
    12,
    16,
    9
  ],
  "goal": "Sơn Tinh mở lối cho dân lên cao",
  "obstacle": "Sóng chặn chân dốc",
  "turn": "Chàng dựng bậc đá thay vì chặn dòng",
  "line": "Theo dấu trượng, lên cao!"
}
```

Chạy `python3 qa/check.py plan.json screenwriter` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
