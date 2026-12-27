# Công cụ chạy thật: subtitles-srt

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `srt_tool.py`

Tạo và kiểm phụ đề tiếng Việt SRT: tối đa 2 dòng × 42 ký tự, ≤ 20 ký tự/giây. Dùng khi xuất phụ đề hoặc phụ đề chạy quá nhanh.

**Đầu vào:** `lines.json` (start, end, text) lấy từ mốc thật của file giọng.

1. Lấy mốc từ WAV thật, không ước theo số chữ.
2. `make`, rồi sửa chỗ ngắt vô nghĩa.
3. `check` với `--dur`.
4. Tải lên dạng file rời; chỉ in cứng cho Shorts.

Luật:

- Ngắt ở dấu câu hoặc giữa cụm nghĩa, không tách họ tên.
- Phụ đề giữ chữ gốc của kịch bản.

```bash
python3 skills/post-production/subtitles-srt/scripts/srt_tool.py make lines.json --out phim.srt
```

**Đầu ra:** SRT, tốc độ đọc cao nhất.

**Nguồn:** chuẩn trình bày từ alterlab-cdm-subtitle-loc (MIT), mã tự viết.
