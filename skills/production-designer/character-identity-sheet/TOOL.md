# Công cụ chạy thật: character-identity-sheet

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `identity_lock.py`

Khóa nhận diện nhân vật (mặt, tóc, da, dáng, trang phục, dấu riêng) bằng mã băm và so màu da/tóc giữa ảnh chuẩn và shot. Dùng khi nhân vật đổi mặt, đổi tóc, hoặc thêm nhân vật.

**Đầu vào:** `bible.json`; ảnh chuẩn trong manifest.

1. Điền đủ trường, `lock`.
2. Mỗi lần dùng: `verify`; cần đổi thì tạo phiên bản mới, không sửa bản khóa.
3. Mỗi shot cận/trung: `compare` với hộp mặt của ảnh chuẩn và của shot.
4. Mở hai ảnh cạnh nhau, tự xác nhận khuôn mặt.

Luật:

- `compare` chỉ đo màu; hai người khác nhau cùng màu da vẫn qua được.

```bash
python3 skills/production-designer/character-identity-sheet/scripts/identity_lock.py verify bible.json
```

**Đầu ra:** trạng thái khóa, độ lệch màu.

**Nguồn:** design-production-assets (MIT) về identity anchor, mã tự viết.
