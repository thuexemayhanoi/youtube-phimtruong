# Studio Stage Gate

**Bộ phận:** Producer.

## Đầu vào
- Pinned Matrix/Bible revision, signed brief, predecessor artifacts.

## Quy trình
1. Tách development → preproduction → limited test → production → post → release.
2. Kiểm prerequisite evidence, owner, quyền ngân sách và phạm vi; pilot 120 riêng, 800 V1.
3. Chỉ chuyển gate đúng mức được duyệt, không nâng test thành full render.

## Đầu ra
- Gate decision, predecessor evidence, budget and scope.

## QA và HOLD
- HOLD predecessor thiếu, fps sai, pooled assets hoặc scope render vượt phép.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill producer--production-planning` đọc [fixture](../../../qa/fixtures/producer--production-planning.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/rghrmkr1993/pro-cinematic-studio/tree/78971efc32eaf62f8e0edb7e493e3691c09814c5
- https://github.com/alfaris/full-production-studio/tree/6eca872c56c04103634ba67d5599c50ac1b979b7

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
