# Checkpoint Lô 1 — VN-STTT (27/12/2026)

Phạm vi: VN-STTT-CH-001..014 (nhân vật/sinh vật) + VN-STTT-CO-001..006 (trang phục) = 20 ID.
Kết quả: **17 PASS / 3 HOLD**. Ảnh master photorealistic cinematic 16:9 (2048×1152 JPG), character sheet 3 góc / ghost mannequin + cận chất liệu, nền phim trường trung tính (công cụ ảnh không có alpha thật — đã ghi rõ trong manifest).
Media: Google Drive `youtube-phimtruong/vn-sttt` — https://drive.google.com/drive/folders/1DySdokh0ByhJGE28mcLxG2mH2KBIhSRD (20 file, gồm cả bản HOLD).
Manifest: `docs/pilots/manifest-vn-sttt.json` (điểm QA từng trục, prompt tóm tắt, Drive file ID, motion_package nhân vật chính).
Chi phí: 0 ngoài hạn mức hiện có. Không mua tín dụng.

## HOLD (sai đặc điểm định danh, đã tạo lại 1 lần/ID vẫn sai)
- VN-STTT-CH-012 Voi chín ngà — 6.8 — chỉ 7 ngà thay vì 9. Cần inpaint thêm 1 ngà mỗi bên hoặc lượt tạo mới.
- VN-STTT-CH-013 Gà chín cựa — 6.8 — đếm 8/12/11 cựa giữa các view thay vì 9 (5+4), cựa chĩa ngang.
- VN-STTT-CH-014 Ngựa chín hồng mao — 7.5 — chỉ 6–7 lọn bờm thay vì 9 (HOLD dù tổng ≥7).

## Chuyển động
MOTION-HOLD/KEYFRAME-READY: tạo video chuyển động thật hiện không khả dụng cho tài khoản/khu vực của Tu (đã kiểm chứng); không dùng pan/zoom thay thế, không PASS chuyển động bằng ảnh tĩnh. Manifest đã có motion_package (keyframe đầu/giữa/cuối, prompt chuyển động, camera, ánh sáng, thời lượng) cho Sơn Tinh, Thủy Tinh, Mỵ Nương, Vua Hùng để engine phim trường xử lý rigging/compositing/render sau. Lô bổ sung kế tiếp: ảnh đa góc/biểu cảm/tư thế hành động chi tiết, tách nền nếu công cụ hỗ trợ, bối cảnh phân lớp tiền/trung/hậu cảnh.

## Tiến độ pilot
17/120 PASS, 3 HOLD, 100 QUEUED. Lô tiếp theo theo autopilot: CO-007..012 + PR-001..014 (20 ID), kèm lô bổ sung keyframe nhân vật chính.
