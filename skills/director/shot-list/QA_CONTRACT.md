# Director Coverage Routing

**Bộ phận:** Director.

## Đầu vào
- Beat IDs, renderer capacity, shot IDs, frame budget.

## Quy trình
1. Map mỗi beat to wide establish/medium action/close reaction theo chức năng.
2. Chia shot dài thành child segments cùng shot parent, không lỗ/chồng frame; kiểm renderer limit thật.
3. Camera handoff gồm scale, function, reason và shot count.

## Đầu ra
- coverage.json, child intervals, camera handoff.

## QA và HOLD
- Beat đầy đủ, IDs độc nhất, segment partition và giới hạn frame.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill director--shot-list` đọc [fixture](../../../qa/fixtures/director--shot-list.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/SHIFT-R/director-agent/tree/dd015f22e03a68f4308b7e0f9524a1d6a63bcb11
- https://github.com/AustinZ21/cinematic-skills/tree/0e5b3fe575740cd022d9ffdec7b7568684c885a5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
