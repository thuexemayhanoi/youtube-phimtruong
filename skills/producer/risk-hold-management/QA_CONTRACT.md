# Producer Production Readiness

**Bộ phận:** Producer.

## Đầu vào
- Brief, manifest, QA scope, version và dependency.

## Quy trình
1. Ghi từng dependency ID/version/owner/capability/next action và đường dẫn bằng chứng.
2. Tách ảnh, alpha, plate, keyframe, rig, motion và sim. Không dùng PASS tĩnh làm motion PASS.
3. Lập task theo một owner, checkpoint; HOLD ID thiếu hoặc bị chặn, không tự thay bằng asset khác.

## Đầu ra
- Danh sách dependency, blocker register và checkpoint; không xuất bản.

## QA và HOLD
- CH-012, CH-014 HOLD; MO/FX motion HOLD. Kiểm version thật rồi mới dùng asset.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill producer--risk-hold-management` đọc [fixture](../../../qa/fixtures/producer--risk-hold-management.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/AlterLab-IEU/AlterLab-FC-Skills/tree/9559c97a6b6fc90c0fbe5a20b7718716f7aee677

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
