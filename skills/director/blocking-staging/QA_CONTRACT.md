# Director Blocking Performance

**Bộ phận:** Director.

## Đầu vào
- Shot duration, character sheet, môi trường, đạo cụ.

## Quy trình
1. Đặt marks theo mét và trục cảnh, ghi eyeline, tiếp xúc nền và đạo cụ.
2. Chia action có start/end, marks và tương tác; nối mark giữa action và giữ actor/version.
3. Chỉ đánh PASS blocking plan; acting footage cần motion thật, không thay bằng pan/zoom ảnh.

## Đầu ra
- blocking.json với frame ranges, mark, actor, eyeline và evidence kind.

## QA và HOLD
- Ranges liên tục, pose nối chính xác, motion-required còn HOLD nếu chỉ plan.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill director--blocking-staging` đọc [fixture](../../../qa/fixtures/director--blocking-staging.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/SHIFT-R/director-agent/tree/dd015f22e03a68f4308b7e0f9524a1d6a63bcb11

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
