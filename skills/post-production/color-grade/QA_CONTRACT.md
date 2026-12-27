# Post Color Continuity

**Bộ phận:** Post-production.

## Đầu vào
- Approved plates, emotional beats, sample patches.

## Quy trình
1. So đối chứng frame đầu/giữa/cuối và palette/skin/lighting; ghi intentional changes.
2. Dùng patch metrics cho technical triage; tolerance RGB 8 ở fixture, cảnh thực có judgement riêng.
3. HOLD grade khi chưa xem hình thực; không apply LUT phá palette.

## Đầu ra
- Grade plan, reference comparison and mismatch.

## QA và HOLD
- RGB mode, profile chuẩn; reject lệch quá ngưỡng trên matched patch.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill post-production--color-grade` đọc [fixture](../../../qa/fixtures/post-production--color-grade.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/Benitoow/cinema-skills/tree/b3d96caaf90729f086ce8bfa96654f40fd98e4e5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
