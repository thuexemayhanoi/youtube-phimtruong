# Công cụ chạy thật: edit-assembly

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `assemble.py`

Dựng phim từ EDL JSON có lý do cho từng chỗ cắt, xuất 24 fps. Dùng khi ghép shot thành cảnh, cảnh thành hồi.

**Đầu vào:** Clip MP4; `edl.json`; file mix nếu có.

1. Ghi `why` cho từng clip.
2. `--check` trước, rồi dựng.
3. Cắt thẳng là mặc định; hoà hình chỉ khi thời gian hoặc nơi chốn đổi.
4. Tiếng cảnh sau vào sớm 6–12 khung hoặc tiếng cảnh trước kéo dài.
5. Dựng theo cảnh, rồi nối cảnh; phim 45 phút không dựng một lần.

Luật:

- Cắt trên hành động hoặc ánh mắt.
- Dài ngắn xen kẽ; càng gần cao trào shot càng ngắn.

```bash
python3 skills/post-production/edit-assembly/scripts/assemble.py edl.json --out rough.mp4
```

**Đầu ra:** MP4, thời lượng khớp EDL.

**Nguồn:** cut-list của cinema-skills và ý EDL có lý do từ video-agent (đều MIT), mã tự viết.
