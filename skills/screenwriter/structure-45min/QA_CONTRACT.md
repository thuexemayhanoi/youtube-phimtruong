# Screenwriter Beat Sheet

**Bộ phận:** Screenwriter.

## Đầu vào
- Premise, brief, runtime và scene constraints.

## Quy trình
1. Chia beat stable ID, lý do, hành động chuyển và hậu quả causal, giây/frame; phân bổ thoại/hành động/im lặng.
2. Pilot gợi ý 7 beat 300/360/420/420/480/420/300 s, từ giới thiệu, thử thách, quyết định, lũ đến giải cứu.
3. Cân chỉnh theo câu chuyện, không kéo dài giả; khóa đúng 64800 frame, chuyển sang scene cards.

## Đầu ra
- Beat CSV, tổng thời lượng và blocker.

## QA và HOLD
- Mọi duration >0 và tổng đúng 2700 s/24fps, ID độc nhất.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill screenwriter--structure-45min` đọc [fixture](../../../qa/fixtures/screenwriter--structure-45min.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/jtydhr88/screenwriting-skills/tree/81110874ee98d4415f86efb8310e06b0e778e2d9

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
