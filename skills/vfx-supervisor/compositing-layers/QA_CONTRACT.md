# Vfx Shot Layer Plan

**Bộ phận:** VFX Supervisor.

## Đầu vào
- Camera shot, constraints, approved plate and FX assets.

## Quy trình
1. Chọn base plate, depth index unique, element list và alpha verified.
2. Xác định occlusion/contact shadow/depth; nếu alpha thất bại thì HOLD element và xác định fallback engine.
3. Handoff plan theo shot ID, không chạy script bên thứ ba hoặc render hàng loạt.

## Đầu ra
- Composite plan và alpha gates.

## QA và HOLD
- Known IDs, depth unique và ordered; layer cần alpha must verified.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill vfx-supervisor--compositing-layers` đọc [fixture](../../../qa/fixtures/vfx-supervisor--compositing-layers.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/GordenSun/Gorden-vfx-video/tree/160e343b8ca2a773f2a6fdbb74828b63865429fa
- https://github.com/zhangzhangco/film-production-skills/tree/47b2a6a432235e716fa2aa0d08eefae76fdb34fd

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
