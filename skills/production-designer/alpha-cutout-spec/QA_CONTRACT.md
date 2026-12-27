# Asset Provenance And Alpha

**Bộ phận:** Production Designer.

## Đầu vào
- Asset manifest, rights record, optional actual RGBA PNG.

## Quy trình
1. Đọc source, rights, status và version; giữ asset gốc.
2. Nếu alpha có thật, kiểm PNG RGBA, fraction nonopaque/opaque, viền và composite test; nếu chỉ manifest, ghi metadata-only.
3. Không tái dùng FX alpha bị từ chối; đường fallback engine độc lập.

## Đầu ra
- Rights and alpha ledger, scope evidence, HOLD.

## QA và HOLD
- Không chứng nhận pixel remote khi chưa mở file; cần alpha_verified, transparency và opaque hợp lý.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill production-designer--alpha-cutout-spec` đọc [fixture](../../../qa/fixtures/production-designer--alpha-cutout-spec.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/zhangzhangco/film-production-skills/tree/47b2a6a432235e716fa2aa0d08eefae76fdb34fd
- https://github.com/GordenSun/Gorden-vfx-video/tree/160e343b8ca2a773f2a6fdbb74828b63865429fa

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
