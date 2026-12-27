# Director Scene Intent

**Bộ phận:** Director.

## Đầu vào
- Treatment, scene ID và asset version.

## Quy trình
1. Xác định mục tiêu, chướng ngại, dramatic function, hành động và biến chuyển trước/sau.
2. Đặt beat nhìn thấy được và đối chiếu Bible; ghi diễn giải nghệ thuật Văn Lang.
3. Bàn giao cue cho camera/diễn xuất; không giải quyết plot bằng footage tĩnh.

## Đầu ra
- scene_intent.json: goal, obstacle, state_in/out, beats, asset_ids, fiction flag.

## QA và HOLD
- Mục tiêu, trở ngại và beats có nội dung; state phải thay đổi; ID chưa HOLD.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill director--scene-breakdown` đọc [fixture](../../../qa/fixtures/director--scene-breakdown.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/SHIFT-R/director-agent/tree/dd015f22e03a68f4308b7e0f9524a1d6a63bcb11

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
