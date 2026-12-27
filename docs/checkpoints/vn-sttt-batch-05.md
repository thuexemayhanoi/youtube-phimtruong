# Checkpoint Lô 5 — VN-STTT (27/12/2026)

Phạm vi: VN-STTT-MO-013..016 (gói keyframe chuyển động) + VN-STTT-FX-001..020 (plate hiệu ứng phân lớp) = 24 ID mới.
Kết quả: **24/24 PASS** (QA 8.33–9.17, mở xem từng ảnh, PASS ngay lần tạo đầu, không tạo lại). Ảnh photorealistic cinematic live-action CGI 16:9 2048×1152 JPG.
Media: Drive `youtube-phimtruong/vn-sttt` https://drive.google.com/drive/folders/1DySdokh0ByhJGE28mcLxG2mH2KBIhSRD — 26 file mới (24 JPG + 2 PNG alpha). Drive ID từng file trong manifest.
Manifest: `docs/pilots/manifest-vn-sttt.json`. Chi phí 0 ngoài hạn mức, không mua tín dụng.

## Bảng QA lô 5
| ID | Tài sản | QA | Trạng thái |
|---|---|---:|---|
| VN-STTT-MO-013 | Né đòn và phản ứng phòng thủ | 8.83 | PASS |
| VN-STTT-MO-014 | Di chuyển qua nước nông | 8.67 | PASS |
| VN-STTT-MO-015 | Cưỡi ngựa thần thoại | 8.83 | PASS |
| VN-STTT-MO-016 | Bảo vệ dân làng và dìu người | 8.67 | PASS |
| VN-STTT-FX-001 | Mây giông kéo đến | 8.83 | PASS |
| VN-STTT-FX-002 | Sét trên bầu trời | 8.83 | PASS |
| VN-STTT-FX-003 | Mưa nhẹ | 8.67 | PASS |
| VN-STTT-FX-004 | Mưa xối xả | 8.83 | PASS |
| VN-STTT-FX-005 | Sương núi | 9.17 | PASS |
| VN-STTT-FX-006 | Gió cuốn lá | 8.33 | PASS |
| VN-STTT-FX-007 | Sóng sông dâng | 8.83 | PASS |
| VN-STTT-FX-008 | Nước cuộn xoáy | 8.67 | PASS |
| VN-STTT-FX-009 | Bọt và tia nước | 8.83 | PASS |
| VN-STTT-FX-010 | Sóng lớn đập bờ | 8.83 | PASS |
| VN-STTT-FX-011 | Nước tràn qua làng | 8.83 | PASS |
| VN-STTT-FX-012 | Dòng nước chảy quanh thành | 8.83 | PASS |
| VN-STTT-FX-013 | Bụi đất | 9.0 | PASS |
| VN-STTT-FX-014 | Đá vụn lăn | 8.67 | PASS |
| VN-STTT-FX-015 | Đất đá trồi lên | 8.83 | PASS |
| VN-STTT-FX-016 | Núi nâng cao (thần thoại) | 9.17 | PASS |
| VN-STTT-FX-017 | Ánh sáng thần lực Sơn Tinh | 8.83 | PASS |
| VN-STTT-FX-018 | Ánh sáng thần lực Thủy Tinh | 8.67 | PASS |
| VN-STTT-FX-019 | Va chạm thần lực núi–nước | 8.5 | PASS |
| VN-STTT-FX-020 | Mây tan và bình minh sau lũ | 9.0 | PASS |

## Chuyển động MO-013..016 — KEYFRAME-READY, không PASS chuyển động
Triptych đầu/giữa/cuối cùng nhân vật theo ref CH master (Sơn Tinh né đòn/bảo vệ dân, Mỵ Nương lội nước nông, Sơn Tinh cưỡi ngựa ref CH-014 — ngựa gốc vẫn HOLD số lọn bờm, ghi trong motion_package MO-015) + `motion_package` đầy đủ (prompt, camera, ánh sáng, thời lượng 6–10s, 24fps đích). PASS chỉ ở mức gói keyframe; `motion_status=MOTION-HOLD`.

## Hiệu ứng FX-001..020 — plate phân lớp, không PASS sim/chuyển động
Plate tiền/trung/hậu cảnh + `layer_notes` (foreground/midground/background/parallax) + `motion_package` (prompt chuyển động hiệu ứng, camera, ánh sáng, thời lượng 5–12s, ghi chú sim cho engine). PASS ở mức plate tĩnh; sim/chuyển động hiệu ứng để engine phim trường xử lý, `motion_status=MOTION-HOLD/KEYFRAME-READY`.
Alpha tách nền thử bằng rembg u2net cục bộ + ghép nền magenta kiểm tra trực quan cho 7 hiệu ứng tách được về lý thuyết:
- Dùng được (đã tải Drive): FX-013 vệt bụi vàng (trong suốt 0.7034, đục 0.1175), FX-017 khối đá nứt phát sáng vàng đất (trong suốt 0.8631, đục 0.0615).
- Không tách sạch, đã loại file alpha và ghi `alpha_note` trong manifest: FX-002 sét quá mảnh, FX-005 sương toàn khung, FX-006 rembg tách nhầm nhà/cổng thay vì lá, FX-018/FX-019 glow không tách sạch khỏi cảnh — engine tạo lớp sét/sương/particle lá/glow riêng khi composite.
Giới hạn nhỏ ghi trong qa_note: FX-015/FX-017 ánh khe nứt hơi gợi dung nham, FX-006 vòng lá hơi đều, FX-008 phễu xoáy hơi kịch tính, MO-014 nước nông hơn bắp chân, MO-015 panel đầu đã ngồi yên trên ngựa.

## Tiến độ pilot sau lô 5
108/120 ID đã sản xuất: **105 PASS / 3 HOLD** (CH-012 voi chín ngà, CH-013 gà chín cựa, CH-014 ngựa chín hồng mao). Còn 12 QUEUED: CL-001..008, AU-001..004.
