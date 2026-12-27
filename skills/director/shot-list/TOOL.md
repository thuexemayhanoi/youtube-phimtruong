# Công cụ chạy thật: shot-list

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `shot_check.py`

Chuyển cảnh thành shot list thi công được: cỡ cảnh, ống kính, một chuyển động máy, khung đầu/cuối, lý do cắt. Dùng khi lên storyboard, trước khi tạo ảnh/video hoặc render.

**Đầu vào:** Cảnh đã duyệt; manifest tài sản; `shots.json`.

1. Mỗi nhịp truyện ít nhất một shot; shot nào khán giả không biết thêm gì thì bỏ.
2. Toàn cảnh đặt địa lý trước, trung cảnh cho hành động, cận cảnh cho cảm xúc.
3. Chọn chuyển động theo điều người xem cần cảm, không theo độ đẹp.
4. Ghi đủ: action, start, end, holds, cut_cue, plate, cast, costumes, vfx, audio.
5. Chạy công cụ cho tới khi 0 lỗi.

Luật:

- Một chuyển động chính mỗi shot; phân vân thì để máy tĩnh.
- Không viết “hoành tráng, điện ảnh”: viết thứ nhìn thấy được.
- Khung đầu tiên của phim phải là khung đẹp, không đen.

```bash
python3 skills/director/shot-list/scripts/shot_check.py shots.json
```

**Đầu ra:** số shot, tổng giây, phân bố chuyển động.

**Nguồn:** cinematic-skills (MIT): [bước 6 lớp](../../_vendor/cinematic-skills/references/foundations.md), [chọn theo cảm xúc](../../_vendor/cinematic-skills/references/cheat-sheets.md), [thời gian và không gian](../../_vendor/cinematic-skills/references/time-and-space.md); shot-list của cinema-skills (MIT).
