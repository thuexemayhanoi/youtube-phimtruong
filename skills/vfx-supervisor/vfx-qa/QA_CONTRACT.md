# Vfx Temporal Continuity

**Bộ phận:** VFX Supervisor.

## Đầu vào
- Shot ranges, state samples, intended cuts and weather.

## Quy trình
1. Dùng half-open [start,end), không gaps/overlap, state endpoints cùng semantics.
2. Đo jump intensity giữa hai clip, fixture tolerance 0.2; cảnh thật có tiêu chuẩn riêng.
3. Ghi intentional cut và exception có bằng chứng; tránh lặp/flicker giả.

## Đầu ra
- Frame ledger, discontinuity list, exception notes.

## QA và HOLD
- Ranges liên tục, jump trong ngưỡng đã khai báo; test thật visual riêng.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill vfx-supervisor--vfx-qa` đọc [fixture](../../../qa/fixtures/vfx-supervisor--vfx-qa.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/GordenSun/Gorden-vfx-video/tree/160e343b8ca2a773f2a6fdbb74828b63865429fa

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
