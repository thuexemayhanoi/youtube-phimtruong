# Character Continuity Lock

**Bộ phận:** Production Designer.

## Đầu vào
- Character sheet, asset version, approved scene state.

## Quy trình
1. Lưu face/silhouette/height, tóc, palette, materials và identity ID làm anchor.
2. Tách fixed identity khỏi cảnh-state (ướt, bẩn, trang phục) có rationale, parent version và variant.
3. So sánh hai shot, chỉ đổi có đạo diễn duyệt và evidence.

## Đầu ra
- Identity sheet, variant ledger, mismatches.

## QA và HOLD
- HOLD đổi khuôn mặt/wardrobe hoặc vật liệu không giải thích, zero unjustified changes.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill production-designer--character-identity-sheet` đọc [fixture](../../../qa/fixtures/production-designer--character-identity-sheet.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/zhangzhangco/film-production-skills/tree/47b2a6a432235e716fa2aa0d08eefae76fdb34fd

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
