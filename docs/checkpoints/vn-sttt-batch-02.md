# Checkpoint Lô 2 — VN-STTT (27/12/2026)

Phạm vi: VN-STTT-CO-007..012 (trang phục) + VN-STTT-PR-001..014 (đạo cụ) = 20 ID mới, cộng 4 gói bổ sung expression/action sheet CH-001..004-EXPR.
Kết quả: **20/20 PASS** (QA 8.58–9.33, đã mở xem từng ảnh, không cần tạo lại) và **4/4 KEYFRAME-READY** (QA 9.1–9.3, giữ đúng mặt/trang phục master lô 1). Ảnh master photorealistic cinematic 16:9 (2048×1152 JPG): trang phục ghost mannequin + cận chất liệu; đạo cụ đa góc chính diện/3-4/cận chi tiết trên nền trung tính đồng nhất.
Media: Google Drive `youtube-phimtruong/vn-sttt` — https://drive.google.com/drive/folders/1DySdokh0ByhJGE28mcLxG2mH2KBIhSRD (24 file mới; tổng 44 file gồm lô 1). Drive file ID từng tài sản trong manifest.
Manifest: `docs/pilots/manifest-vn-sttt.json` (QA từng trục, prompt tóm tắt, Drive ID, supplements, motion_package quyền trượng PR-001/PR-002).
Chi phí: 0 ngoài hạn mức hiện có. Không mua tín dụng.

## Bảng QA lô 2
| ID | Tài sản | QA | Trạng thái |
|---|---|---:|---|
| VN-STTT-CO-007 | Áo lễ Vua Hùng | 9.2 | PASS |
| VN-STTT-CO-008 | Trang phục lễ quan | 8.8 | PASS |
| VN-STTT-CO-009 | Trang phục sứ giả | 8.8 | PASS |
| VN-STTT-CO-010 | Giáp lính hộ vệ | 9.2 | PASS |
| VN-STTT-CO-011 | Trang phục dân làng | 8.8 | PASS |
| VN-STTT-CO-012 | Bộ trang sức Đông Sơn | 9.2 | PASS |
| VN-STTT-PR-001 | Quyền trượng Sơn Tinh | 9.2 | PASS |
| VN-STTT-PR-002 | Quyền trượng Thủy Tinh | 8.8 | PASS |
| VN-STTT-PR-003 | Kiếm nghi lễ | 8.83 | PASS |
| VN-STTT-PR-004 | Khiên hoa văn đồng | 9.17 | PASS |
| VN-STTT-PR-005 | Giáo của hộ vệ | 8.67 | PASS |
| VN-STTT-PR-006 | Cờ hiệu Văn Lang hư cấu | 9.0 | PASS |
| VN-STTT-PR-007 | Ngai vua | 8.92 | PASS |
| VN-STTT-PR-008 | Chiếu lễ cưới | 8.83 | PASS |
| VN-STTT-PR-009 | Khay sính lễ | 9.08 | PASS |
| VN-STTT-PR-010 | Bình gốm | 9.33 | PASS |
| VN-STTT-PR-011 | Bát và chén gốm | 8.92 | PASS |
| VN-STTT-PR-012 | Vòng tay đồng | 9.0 | PASS |
| VN-STTT-PR-013 | Mâm lễ vật | 8.58 | PASS |
| VN-STTT-PR-014 | Đuốc | 9.08 | PASS |

## Gói bổ sung keyframe (không tính ID PASS mới, không PASS motion)
| ID | Gói | QA | Trạng thái |
|---|---|---:|---|
| VN-STTT-CH-001-EXPR | Sơn Tinh — Expression/Action Sheet | 9.2 | KEYFRAME-READY |
| VN-STTT-CH-002-EXPR | Thủy Tinh — Expression/Action Sheet | 9.3 | KEYFRAME-READY |
| VN-STTT-CH-003-EXPR | Mỵ Nương — Expression/Action Sheet | 9.1 | KEYFRAME-READY |
| VN-STTT-CH-004-EXPR | Vua Hùng — Expression/Action Sheet | 9.3 | KEYFRAME-READY |

## Canva / alpha
Canva Pro đã kết nối và được Tu cho phép dùng. Tuy nhiên connector Canva không tải trực tiếp file local: remove-background/separate-image-layers cần media đã có sẵn trong Canva, còn upload-asset-from-url chỉ nhận URL HTTPS đã công khai; không tự công khai file Drive/local để lấy URL. Vì vậy lô 2 chưa có bản tách nền alpha thật, giữ master nền trung tính và ghi rõ trong manifest (canva_note). Muốn alpha qua Canva cần đưa asset vào Canva qua URL công khai hoặc trình chỉnh sửa Canva.

## Chuyển động
MOTION-HOLD/KEYFRAME-READY: tạo video chuyển động thật vẫn không khả dụng cho tài khoản/khu vực của Tu; không pan/zoom thay thế, không PASS chuyển động bằng ảnh tĩnh. Expression/action sheet + motion_package là gói keyframe cho engine phim trường xử lý rigging/compositing/render sau.

## Tiến độ pilot sau lô 2
40/120 ID đã sản xuất: **37 PASS / 3 HOLD** (CH-012 voi chín ngà, CH-013 gà chín cựa, CH-014 ngựa chín hồng mao — sai số lượng đặc điểm định danh, chờ inpaint/lượt tạo mới). Còn 80 ID QUEUED: PR-015..020, EN-001..016, MI-001..010, MO-001..016, FX-001..020, CL-001..008, AU-001..004.
