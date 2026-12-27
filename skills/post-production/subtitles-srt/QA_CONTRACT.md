# Post Dialogue Caption Qc

**Bộ phận:** Post-production.

## Đầu vào
- Dialogue approved, cut/export final và audio.

## Quy trình
1. Xuất cues đánh số liên tục, timestamp ms, text rõ, UTF-8.
2. Kiểm nonempty, positive durations, no overlap, <= runtime; đọc Việt có dấu.
3. Nghe/so transcript thực để khóa sync; chỉ metadata thì HOLD sync cuối.

## Đầu ra
- SRT, mismatch log, sync status.

## QA và HOLD
- Reject overlap, blank, out-of-range, negative timestamp.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill post-production--subtitles-srt` đọc [fixture](../../../qa/fixtures/post-production--subtitles-srt.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/Benitoow/cinema-skills/tree/b3d96caaf90729f086ce8bfa96654f40fd98e4e5
- https://github.com/social-media-skills/youtube-skill/tree/0ea92bf1ecd0096ac1bcfcb8afad5a0d25aa7748

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
