# Kế hoạch mở rộng 800 → 8.000 tài sản

Chủ repo duyệt 2026-12-28. Thêm đúng **7.200 ID**: US/CN/KR/UK mỗi phim trường +1.800 (tổng 2.000/phim trường). Pilot Sơn Tinh – Thủy Tinh 120 ID giữ riêng, không tính vào 8.000.

## Hệ ID (nối tiếp V1, chống trùng)

| Nhóm | Thêm/studio | Dải ID |
|---|---:|---|
| CH Nhân vật | 260 | `<ST>-CH-031..290` |
| CO Trang phục/phụ kiện | 260 | `<ST>-CO-031..290` |
| EN Bối cảnh | 260 | `<ST>-EN-031..290` |
| PR Đạo cụ/phương tiện | 340 | `<ST>-PR-041..380` |
| MO Chuyển động/diễn xuất | 340 | `<ST>-MO-041..380` |
| FX Hiệu ứng hình ảnh | 160 | `<ST>-FX-021..180` |
| CL Camera/ánh sáng | 80 | `<ST>-CL-001..080` |
| AU Âm thanh/ambience | 100 | `<ST>-AU-011..110` |
| **Tổng** | **1.800** | |

Manifest kế hoạch từng studio: `docs/studios/manifest-<studio>-expansion.json` — 7.200 tên tài sản nguyên bản theo vũ trụ từng studio (US Kỷ nguyên hậu Trái Đất, CN Thiên Hạ Kỳ Đàm, KR Thành phố lúc nửa đêm, UK Hồ sơ London bí ẩn). Kiểm tra tự động khi lập kế hoạch: 7.200 ID duy nhất, 7.200 tên duy nhất, 0 trùng tên với 800 V1.

## Chuẩn sản xuất

- Photorealistic cinematic người thật/CGI chân thực, thiết kế nguyên bản, không sao chép IP.
- Lô 20–30 ID, claim `qa/BOARD.json` trước khi nhận lô, kiểm tra từng ID chống trùng.
- QA tối thiểu 7/10, ưu tiên 8–9; dưới 7 sửa tối đa 1 lần hoặc HOLD kèm lý do. Mở xem từng ảnh trước khi chấm.
- QA ảnh tĩnh tách riêng QA chuyển động thực: MO/FX là keyframe triptych/plate + motion_package, trạng thái MOTION-HOLD/KEYFRAME-READY, không công nhận chuyển động khi mới có keyframe.
- Nhân vật/trang phục/đạo cụ đa góc + biểu cảm, alpha khi tách được; bối cảnh/FX phân lớp tiền/trung/hậu cảnh; AU tổng hợp nguyên bản.

## Lưu trữ (thay đổi so với V1)

- Tài sản **mới** lưu trực tiếp `assets/<studio>/` trên GitHub kèm manifest + bằng chứng QA. **Không lưu tài sản mới trên Google Drive.** Media V1 cũ giữ nguyên vị trí.
- Tối ưu dung lượng: ảnh WebP 1280×720 chất lượng cao (QA trên bản gốc 2048×1152 trước khi nén, ghi thông số), alpha WebP/PNG nén, audio OGG/WAV ngắn ghi rõ định dạng.
- Commit + push sau mỗi lô 20–30 đạt QA; đồng bộ trạng thái repo trước push, không force-push. Thẻ phê duyệt hết hạn: stage lô, tiếp tục lô sau, thử push lại ở lô kế tiếp, ghi rõ lô chưa push trong checkpoint.

## Giới hạn

Không mua API/credit, không render phim dài hàng loạt, dùng hạn mức hiện có. Chuyển động thật/rigging/compositing/render do engine xử lý sau từ keyframe/motion_package.
