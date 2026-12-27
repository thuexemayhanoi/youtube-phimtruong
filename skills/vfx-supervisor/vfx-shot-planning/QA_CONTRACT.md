# Vfx Cpu Preflight

**Bộ phận:** VFX Supervisor.

## Đầu vào
- Shot profile, fps, duration, CPU RAM/layer count.

## Quy trình
1. Chọn 480p/720p CPU; 1080p chỉ khi benchmark chứng minh. Không GPU bắt buộc/4K.
2. Tính base RGBA buffers 4×W×H×layers, không bao gồm decoder/cache; thêm measured headroom thực.
3. Đo benchmark, log projection và HOLD khi chưa có proof. Không render 45 phút.

## Đầu ra
- Config limits, memory estimate, benchmark checklist.

## QA và HOLD
- 24 fps, legal profile, positive layers, budget base; no GPU.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill vfx-supervisor--vfx-shot-planning` đọc [fixture](../../../qa/fixtures/vfx-supervisor--vfx-shot-planning.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/GordenSun/Gorden-vfx-video/tree/160e343b8ca2a773f2a6fdbb74828b63865429fa

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
