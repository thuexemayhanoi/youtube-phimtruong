# Cinema Camera Language

**Bộ phận:** Cinematographer.

## Đầu vào
- Beat, blocking, preset, profile.

## Quy trình
1. Chọn cỡ cảnh, lens mm/projection, một chuyển động chính có lý do.
2. Định nghĩa start/end camera, start/end lens, rotation và hold; phân biệt dolly/zoom/pan/locked.
3. Chuyển động camera không chứng minh diễn xuất. Đo shot proof thực nếu có.

## Đầu ra
- camera_plan.json với geometry, frame profile, move rationale.

## QA và HOLD
- Profile 480/720/1080p, fps24, lens dương, hold<frames, semantics chuyển động đúng.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill cinematographer--camera-movement-cpu` đọc [fixture](../../../qa/fixtures/cinematographer--camera-movement-cpu.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/AustinZ21/cinematic-skills/tree/0e5b3fe575740cd022d9ffdec7b7568684c885a5
- https://github.com/SHIFT-R/director-agent/tree/dd015f22e03a68f4308b7e0f9524a1d6a63bcb11

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
