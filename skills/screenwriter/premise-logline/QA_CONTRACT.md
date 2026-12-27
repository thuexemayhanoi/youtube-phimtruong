# Screenwriter Premise Theme

**Bộ phận:** Screenwriter.

## Đầu vào
- Brief, nguồn/quyền và ID nhân vật.

## Quy trình
1. Tách yếu tố dân gian đã biết và chi tiết/thoại hư cấu; không sao chép kịch bản hiện đại.
2. Viết premise một câu: nhân vật, muốn gì, trở ngại, hậu quả, lựa chọn khó; dùng kết quả thể hiện chủ đề.
3. Đề xuất ba góc kể, chọn một có lý do và ghi nguồn, cờ fiction.

## Đầu ra
- Premise card, treatment một trang, nguồn và quyết định.

## QA và HOLD
- HOLD lựa chọn rỗng hoặc quyền/nhân vật chưa rõ.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill screenwriter--premise-logline` đọc [fixture](../../../qa/fixtures/screenwriter--premise-logline.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/jtydhr88/screenwriting-skills/tree/81110874ee98d4415f86efb8310e06b0e778e2d9
- https://github.com/AlterLab-IEU/AlterLab-FC-Skills/tree/9559c97a6b6fc90c0fbe5a20b7718716f7aee677

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
