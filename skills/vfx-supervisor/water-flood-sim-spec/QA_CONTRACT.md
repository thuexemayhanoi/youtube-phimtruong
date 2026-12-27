# Vfx Physics Timing

**Bộ phận:** VFX Supervisor.

## Đầu vào
- Effect intent, m/s, initial conditions, ground proxy, seed.

## Quy trình
1. Precompute trajectories fixed dt=1/24, record seed and bounds; xác định nước/lũ/hạt theo hướng vật lý.
2. Kiểm không xuyên ground, sampled values finite, acceleration đúng công thức fixture, monotonic water khi kịch bản yêu cầu.
3. Giữ khả năng CPU; chưa có render thật thì motion HOLD.

## Đầu ra
- Sampled trajectory, seed, bounds, effect spec.

## QA và HOLD
- Height nonnegative, rising water monotonic; analytic acceleration −9.81 m/s² fixture. Không chứng nhận thị giác.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill vfx-supervisor--water-flood-sim-spec` đọc [fixture](../../../qa/fixtures/vfx-supervisor--water-flood-sim-spec.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/GordenSun/Gorden-vfx-video/tree/160e343b8ca2a773f2a6fdbb74828b63865429fa

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
