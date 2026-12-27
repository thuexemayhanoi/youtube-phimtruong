# Post Export Qc

**Bộ phận:** Post-production.

## Đầu vào
- Master/approved test, expected timeline and render profile.

## Quy trình
1. Chọn 24FPS, 480–720p CPU, 1080p tối đa; H.264 yuv420p + AAC 48k stereo nếu output online.
2. ffprobe kiểm expected frames, duration, streams, decode hết file test; so sample visual và audio riêng.
3. Chỉ render test chart 2s khi cần preflight; không xuất hàng loạt.

## Đầu ra
- Technical report, decoder log, scope và visual/audio HOLD.

## QA và HOLD
- Exact 48 frames cho 2s fixture; dimensions, codecs, profile, sample rate.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill post-production--export-delivery-spec` đọc [fixture](../../../qa/fixtures/post-production--export-delivery-spec.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/Benitoow/cinema-skills/tree/b3d96caaf90729f086ce8bfa96654f40fd98e4e5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
