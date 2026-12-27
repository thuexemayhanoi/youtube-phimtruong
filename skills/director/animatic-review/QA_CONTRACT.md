# Cinema Animatic Timing

**Bộ phận:** Cinematographer.

## Đầu vào
- Scene frame counts, approved project profile.

## Quy trình
1. Khóa timeline integer [start,end), 2700s×24=64800 frame, không gap/chồng.
2. Chỉ lập một đoạn test 480–720 frame ở 480p/720p, wide + acted close + water/earth FX; chưa render hàng loạt.
3. Đo thời gian/RAM và xem playback nếu có actual clip; animatic plate không motion proof.

## Đầu ra
- animatic timeline và pilot test request.

## QA và HOLD
- Đúng 64800 frames, ranges contiguous; test chỉ 20–30s, motion remains HOLD.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill director--animatic-review` đọc [fixture](../../../qa/fixtures/director--animatic-review.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/AustinZ21/cinematic-skills/tree/0e5b3fe575740cd022d9ffdec7b7568684c885a5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
