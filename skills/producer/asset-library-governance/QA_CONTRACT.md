# Production Asset Coverage

**Bộ phận:** Production Designer.

## Đầu vào
- Approved scene beats, master matrix and asset manifest.

## Quy trình
1. Lập mapping character/costume/prop/environment cho mỗi scene theo ID/version.
2. Kiểm status, rights, scope; không thay thế ID HOLD bằng bản khác khi chưa có duyệt.
3. 800 V1 riêng, 120 VN riêng; không đếm asset reused hai lần.

## Đầu ra
- Asset binding ledger và gap/HOLD.

## QA và HOLD
- ID unique và có thực, PASS phù hợp scope, rights ghi rõ.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill producer--asset-library-governance` đọc [fixture](../../../qa/fixtures/producer--asset-library-governance.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/zhangzhangco/film-production-skills/tree/47b2a6a432235e716fa2aa0d08eefae76fdb34fd

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
