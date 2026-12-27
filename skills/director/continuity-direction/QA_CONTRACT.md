# Director Shot Continuity

**Bộ phận:** Director.

## Đầu vào
- Ordered cut list, asset versions, scene/lighting state.

## Quy trình
1. Lập opening/closing state từng shot gồm actor/version, costume, prop holder/location, hướng di chuyển, eyeline, giờ, ánh sáng, âm thanh.
2. So shot liền kề; ghi motivated changes và neutral re-establish axis nếu cần; không tự sửa asset.
3. Bàn giao mismatch list cho đạo diễn; HOLD thay đổi không giải thích.

## Đầu ra
- continuity.json và exception ledger.

## QA và HOLD
- Cảnh liên tục phải khớp state và camera side; chuyển intentional có evidence riêng.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill director--continuity-direction` đọc [fixture](../../../qa/fixtures/director--continuity-direction.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/SHIFT-R/director-agent/tree/dd015f22e03a68f4308b7e0f9524a1d6a63bcb11

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
