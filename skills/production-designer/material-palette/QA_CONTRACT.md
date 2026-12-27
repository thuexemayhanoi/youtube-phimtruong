# Production Design Materials

**Bộ phận:** Production Designer.

## Đầu vào
- Scene plan, cultural source, asset Bible, scale reference.

## Quy trình
1. Chọn màu/vật liệu gỗ, tre, đá, đồng, vải phù hợp thẩm mỹ.
2. Gắn đơn vị scale nhất quán mét, actor reference, đạo cụ và layer môi trường.
3. Ghi historical claim có nguồn; yếu tố hư cấu ghi interpretation; không thêm đồ hiện đại ngoài brief.

## Đầu ra
- Material/color palette, scale sheet, cultural provenance.

## QA và HOLD
- Mọi scale có đơn vị, cultural claims rõ nguồn, vật liệu ngoài palette có exception.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill production-designer--material-palette` đọc [fixture](../../../qa/fixtures/production-designer--material-palette.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/zhangzhangco/film-production-skills/tree/47b2a6a432235e716fa2aa0d08eefae76fdb34fd

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
