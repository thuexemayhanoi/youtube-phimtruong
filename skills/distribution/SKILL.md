---
name: distribution
description: Dùng khi lập hoặc kiểm tra hồ sơ phát hành – seo youtube và quảng bá cho pilot Sơn Tinh – Thủy Tinh.
---

# Phát hành – SEO YouTube và quảng bá

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Chọn một truy vấn tiếng Việt đúng cảnh, đặt tự nhiên trong tiêu đề. Hai dòng đầu nêu tình huống và tính chất chuyển thể.
2. Viết hook ngắn, phác thumbnail tương phản trượng và sóng. Thử hai phương án theo CTR và giữ chân khi có dữ liệu.
3. Lập bảng quyền hình, giọng, âm nhạc và phụ đề. Chỉ giao bản nháp nội bộ, không đăng hoặc mua quảng cáo.

Trả khối `distribution` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "title": "Sơn Tinh – Thủy Tinh | Lối lên núi (bản thử)",
  "query": "Sơn Tinh – Thủy Tinh",
  "description": "Trích đoạn dự kiến về cuộc sơ tán ở Văn Lang. Chuyển thể truyền thuyết.",
  "teaser": "Một nhát trượng có mở đường qua lũ?",
  "visibility": "draft",
  "rights": "pending"
}
```

Chạy `python3 qa/check.py plan.json distribution` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
