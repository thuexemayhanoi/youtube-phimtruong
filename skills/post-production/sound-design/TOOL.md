# Công cụ chạy thật: sound-design

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `sfx_synth.py`

Tổng hợp SFX/Foley nguyên bản: trống đồng, sấm, bước chân, sông, gió, đồng va, địa chấn. Dùng khi cần âm thanh sạch bản quyền (đang HOLD tới khi có người nghe duyệt).

**Đầu vào:** Danh sách điểm âm theo giây phim.

1. Lập bảng: giây, âm, lớp (nền/điểm/Foley), gần hay xa.
2. Tạo mỗi âm 2–3 `--seed`, chọn bản hợp.
3. Nghe bằng tai nghe trước khi dùng.
4. Đưa vào `voice-dialogue-mix` đúng bus.

Luật:

- Mỗi địa điểm một nền âm riêng, không để im tuyệt đối trừ khi có chủ ý.
- Im lặng 0,5–1 giây trước tiếng lớn.

```bash
python3 skills/post-production/sound-design/scripts/sfx_synth.py drum --out drum.wav
```

**Đầu ra:** WAV 48 kHz, tỷ lệ năng lượng đúng dải.

**Nguồn:** alterlab-cdm-sound-designer (MIT) về bảng âm; bộ tổng hợp tự viết.
