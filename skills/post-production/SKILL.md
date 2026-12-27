---
name: post-production
description: Dùng khi lập hoặc kiểm tra hồ sơ hậu kỳ – dựng, lồng tiếng và màu cho pilot Sơn Tinh – Thủy Tinh.
---

# Hậu kỳ – dựng, lồng tiếng và màu

Đọc AGENTS.md và docs/STUDIO_ORGANIZATION.md từ gốc kho. Nhận bản sao qa/pilot.json cùng ghi chú từ bộ phận trước.

1. Dựng theo khoảng frame nửa mở. Đặt Foley đúng va chạm, hạ ambience khi thoại và nghe phụ âm cuối.
2. Cân da giữa các góc, kiểm tra waveform và clipping. Khi có media, dùng ffprobe đo FPS, thời lượng hai luồng, xem và nghe toàn đoạn.
3. Giao timecode và lỗi cho sản xuất. Thiếu tiếng, lệch môi hoặc nhấp nháy thì giữ HOLD.

Trả khối `post-production` theo mẫu sau kèm ghi chú riêng về nguồn, rủi ro và người nhận.

```json
{
  "cuts": [
    0,
    144,
    408,
    624
  ],
  "audio": [
    "AU-002",
    "AU-004"
  ],
  "dub": [
    318,
    390
  ],
  "impact": 296,
  "grade": "giữ da ấm dưới trời giông xanh"
}
```

Chạy `python3 qa/check.py plan.json post-production` từ gốc kho. Nếu lỗi, sửa khối và kiểm lại. Kết quả chỉ kiểm tra cấu trúc và ràng buộc của cảnh mẫu.
