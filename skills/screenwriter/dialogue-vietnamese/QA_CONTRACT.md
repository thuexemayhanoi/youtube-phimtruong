# Screenwriter Dialogue Table Read

**Bộ phận:** Screenwriter.

## Đầu vào
- Scene approved, voice ID và giây dự kiến.

## Quy trình
1. Tag speaker, speech intent, preceding/following cue, emotion và pronunciation.
2. Dùng action/reaction thay exposition; phân bổ pause và kiểm trần sơ bộ 2,5 token cách trắng/giây nói, phải đo voice thật trước khóa.
3. Không ép tốc độ giọng; rút câu hoặc duyệt đổi thời lượng. Không tự gọi TTS trả phí.

## Đầu ra
- Dialogue CSV, timing risks, checklist cá tính.

## QA và HOLD
- HOLD timing âm, asset không đúng hoặc chưa có voice thực để lock cuối.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill screenwriter--dialogue-vietnamese` đọc [fixture](../../../qa/fixtures/screenwriter--dialogue-vietnamese.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/jtydhr88/screenwriting-skills/tree/81110874ee98d4415f86efb8310e06b0e778e2d9

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
