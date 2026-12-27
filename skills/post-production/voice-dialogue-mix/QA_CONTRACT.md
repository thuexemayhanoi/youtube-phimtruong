# Post Audio Final Mix

**Bộ phận:** Post-production.

## Đầu vào
- Approved stems, licenses, voice script and final cut.

## Quy trình
1. Đặt thoại ưu tiên, duck SFX/nhạc nếu hợp, giữ stem/version. Chỉ nhạc gốc/được cấp quyền.
2. Chuẩn stereo 48 kHz, đo integrated loudness và true peak; mục tiêu dự án khoảng −14 LUFS, ≤−1 dBTP; kiểm clipping và sync.
3. Đọc metric và nghe review; không claim mix PASS khi chỉ có test tone hoặc chưa nghe.

## Đầu ra
- Mix, loudness report, listening status.

## QA và HOLD
- Fixture metadata đúng sample rate, channel, no clipping, provenance; test production nghe thật riêng.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill post-production--voice-dialogue-mix` đọc [fixture](../../../qa/fixtures/post-production--voice-dialogue-mix.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/Benitoow/cinema-skills/tree/b3d96caaf90729f086ce8bfa96654f40fd98e4e5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
