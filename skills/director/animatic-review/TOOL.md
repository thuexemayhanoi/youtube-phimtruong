# Công cụ chạy thật: animatic-review

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `animatic.py`

Dựng animatic 24 fps từ plate để thử nhịp, thứ tự và chỗ cắt trước khi tốn công render. Dùng khi có shot list và muốn xem phim thô.

**Đầu vào:** `shots.json`; thư mục ảnh plate.

1. Chạy LOW; thiếu plate thì thêm `--allow-missing` để có khung xám.
2. Xem trọn một lượt không dừng, ghi giây bị chán hoặc rối.
3. Sửa shot list, dựng lại; tối đa 3 vòng.
4. Chốt nhịp rồi mới làm chuyển động thật.

Luật:

- Luôn có nhãn ANIMATIC; không bao giờ tính là chuyển động đạt.

```bash
python3 skills/director/animatic-review/scripts/animatic.py shots.json --media media/ --out animatic.mp4
```

**Đầu ra:** MP4 480p và số plate thiếu.

**Nguồn:** still-to-film (MIT) về dựng thô trước, mã tự viết.
