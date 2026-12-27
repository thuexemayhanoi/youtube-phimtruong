# Screenwriter Scene Continuity

**Bộ phận:** Screenwriter.

## Đầu vào
- Beat sheet, ID nhân vật/phục trang/bối cảnh, scene constraints.

## Quy trình
1. Ghi scene ID, beat ID, INT/EXT, thời điểm, cast, mong muốn, resistance, visible turn và thời lượng.
2. Định nghĩa entry/exit state (trang phục, đạo cụ, kiến thức, vị trí, thời tiết). Chỉ chuyển khi khớp hoặc có time-skip ghi rõ.
3. Liệt kê asset cần; kết thúc có thay đổi; route camera đến đạo diễn.

## Đầu ra
- Scene ledger, danh sách continuity mismatch.

## QA và HOLD
- HOLD asset chưa có, mismatch hoặc state change chưa giải thích.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill screenwriter--script-continuity-check` đọc [fixture](../../../qa/fixtures/screenwriter--script-continuity-check.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/jtydhr88/screenwriting-skills/tree/81110874ee98d4415f86efb8310e06b0e778e2d9
- https://github.com/AlterLab-IEU/AlterLab-FC-Skills/tree/9559c97a6b6fc90c0fbe5a20b7718716f7aee677

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
