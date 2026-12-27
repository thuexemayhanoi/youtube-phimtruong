# Checkpoint Lô 6 (cuối pilot) — VN-STTT (27/12/2026)

Phạm vi: VN-STTT-CL-001..008 (plate + preset camera/ánh sáng) + VN-STTT-AU-001..004 (ambience/SFX tổng hợp) = 12 ID cuối, thử lại 3 thần thú HOLD, alpha nhân vật CH-001..011.
Kết quả: **12/12 ID mới PASS**; thần thú: CH-013 PASS v2 (đếm đúng 9 cựa), CH-012/CH-014 giữ HOLD.
Media: Drive `youtube-phimtruong/vn-sttt` https://drive.google.com/drive/folders/1DySdokh0ByhJGE28mcLxG2mH2KBIhSRD — 24 file mới (8 JPG CL + 4 WAV AU + 1 JPG CH-013-v2 + 11 PNG alpha). Drive ID từng file trong manifest.
Manifest: `docs/pilots/manifest-vn-sttt.json`. Chi phí 0 ngoài hạn mức, không mua tín dụng.

## Bảng QA lô 6
| ID | Tài sản | QA | Trạng thái |
|---|---|---:|---|
| VN-STTT-CL-001 | Toàn cảnh thung lũng bình minh | 9.5 | PASS |
| VN-STTT-CL-002 | Dolly cung đình sân/đại điện Vua Hùng | 9.33 | PASS |
| VN-STTT-CL-003 | Cận cảnh đối thoại Mỵ Nương và Vua Hùng | 8.83 | PASS |
| VN-STTT-CL-004 | Góc thấp Sơn Tinh uy nghi | 9.17 | PASS |
| VN-STTT-CL-005 | Tracking qua rừng cổ (camera/lighting plate) | 9.17 | PASS |
| VN-STTT-CL-006 | Toàn cảnh đại chiến ánh sáng giông Sơn Tinh vs Thủy Tinh | 8.83 | PASS |
| VN-STTT-CL-007 | Cận cảnh kỳ ảo rim light Thủy Tinh | 9.33 | PASS |
| VN-STTT-CL-008 | Toàn cảnh kết thúc hoàng hôn thung lũng/làng sau lũ | 9.0 | PASS |
| VN-STTT-AU-001 | Mưa và sấm xa | 8.0 | PASS |
| VN-STTT-AU-002 | Sóng nước và dòng lũ | 8.0 | PASS |
| VN-STTT-AU-003 | Gió rừng núi | 8.0 | PASS |
| VN-STTT-AU-004 | Đất đá rung chuyển | 8.0 | PASS |

CL: plate photorealistic 2048×1152 dùng ref EN/CH/FX đã PASS + `camera_lighting_preset` trong manifest (tiêu cự 24–85mm, khẩu f/1.8–f/8, chuyển động camera, hướng/chất sáng, màu, thời lượng 5–10s, 24fps, profile CPU 480/720/1080max). PASS ở mức plate+preset, không PASS chuyển động.
AU: WAV 44.1kHz mono 17.0s loop (crossfade 1s), tổng hợp numpy nguyên bản (mưa lọc + sấm trầm; sóng vỗ nhịp 4.5s; gió gust + lá; rung địa chấn <55Hz + crack đá), QA ffprobe/peak/RMS/phổ/seam trong manifest, không sample bản quyền, không phải bản ghi thật, chưa nghe kiểm tra bằng tai — engine cân level khi mix.

## Thần thú thử lại (ảnh đơn góc nghiêng, tối đa 2 lần/ID, crop đếm)
| ID | Lần 1 | Lần 2 | Kết luận |
|---|---|---|---|
| VN-STTT-CH-012 Voi chín ngà | 5 ngà | 7 ngà | HOLD (thiếu 2) |
| VN-STTT-CH-013 Gà chín cựa | 9 cựa (4+5) | — | **PASS v2**, QA 8.67 |
| VN-STTT-CH-014 Ngựa chín hồng mao | 10 lọn | 10 lọn | HOLD (thừa 1) |
Không hạ chuẩn. Cứu HOLD cần inpaint/edit có đếm (thêm 2 ngà cho voi v2b, xóa 1 lọn ngựa) hoặc lượt tạo mới ngoài quota lô.

## Alpha nhân vật
rembg u2net cục bộ CH-001..011: PNG RGBA 2048×1152, kênh A kiểm chứng PIL (trong suốt 0.38–0.53, đục 0.43–0.57), ghép magenta CH-001/CH-003 mép sạch. Alpha là cả sheet đa góc, engine cắt từng view khi composite. Ghi supplements trong manifest, trạng thái KEYFRAME-READY.

## Tổng kết pilot 120 ID
120/120 ID đã sản xuất: **118 PASS / 2 HOLD**, 0 QUEUED. Motion/sim/rigging/compositing/render: MOTION-HOLD/KEYFRAME-READY toàn bộ — keyframe triptych MO-001..016, plate FX/CL phân lớp, alpha PR/MI/CH, preset camera/ánh sáng, motion_package từng shot và ambience/timbre tổng hợp đã sẵn cho engine phim trường. Không PASS chuyển động bằng ảnh tĩnh.

## Đề xuất đoạn test 20–30s (trước phim 45 phút)
Shot list 24fps, render thử 480p rồi 720p: (1) CL-001/EN-001 toàn cảnh thung lũng bình minh 5s + AU-003 gió; (2) CH-001 Sơn Tinh cận/trung, MO-001 đi trang nghiêm keyframe, CL-004 góc thấp 5s; (3) FX-001 mây giông + AU-001 mưa sấm, CL-007 rim light Thủy Tinh 5s; (4) FX-007 sóng dâng + MO-012 triệu hồi nước vs MO-011 triệu hồi đất, CL-006 đại chiến 8s + AU-002/AU-004; (5) FX-020/CL-008 hoàng hôn sau lũ 5s. QA từng shot + continuity (mặt/trang phục/hướng sáng), dưới 7/10 HOLD sửa trước khi mở rộng.
