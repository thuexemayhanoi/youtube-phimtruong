# Checkpoint Lô 3 — VN-STTT (27/12/2026)

Phạm vi: VN-STTT-PR-015..020 (đạo cụ) + VN-STTT-EN-001..016 (bối cảnh) = 22 ID mới; kèm alpha tách nền PR-001..020.
Kết quả: **22/22 PASS** (QA 8.5–9.37, mở xem từng ảnh, PASS ngay lần tạo đầu, không tạo lại). Ảnh photorealistic cinematic live-action CGI 16:9 2048×1152 JPG. Đạo cụ đa góc nền trung tính; bối cảnh không nhân vật chính, phân lớp tiền/trung/hậu cảnh + layer_notes/parallax trong manifest cho engine tách lớp.
Media: Drive `youtube-phimtruong/vn-sttt` https://drive.google.com/drive/folders/1DySdokh0ByhJGE28mcLxG2mH2KBIhSRD — 42 file mới (22 JPG + 20 PNG alpha). Drive ID từng file trong manifest.
Manifest: `docs/pilots/manifest-vn-sttt.json`. Chi phí 0 ngoài hạn mức, không mua tín dụng.

## Bảng QA lô 3
| ID | Tài sản | QA | Trạng thái |
|---|---|---:|---|
| VN-STTT-PR-015 | Lồng đèn dầu | 8.5 | PASS |
| VN-STTT-PR-016 | Thuyền độc mộc | 8.83 | PASS |
| VN-STTT-PR-017 | Mái chèo | 9.0 | PASS |
| VN-STTT-PR-018 | Giỏ tre | 8.83 | PASS |
| VN-STTT-PR-019 | Gùi và dây thừng | 9.0 | PASS |
| VN-STTT-PR-020 | Cổng gỗ phòng thủ | 8.67 | PASS |
| VN-STTT-EN-001 | Văn Lang toàn cảnh thung lũng | 8.92 | PASS |
| VN-STTT-EN-002 | Cổng thành gỗ | 8.92 | PASS |
| VN-STTT-EN-003 | Sân cung đình Vua Hùng | 9.0 | PASS |
| VN-STTT-EN-004 | Đại điện kén rể | 9.0 | PASS |
| VN-STTT-EN-005 | Gian nghỉ Mỵ Nương | 8.83 | PASS |
| VN-STTT-EN-006 | Sân lễ cưới | 8.83 | PASS |
| VN-STTT-EN-007 | Bến sông | 9.2 | PASS |
| VN-STTT-EN-008 | Làng nhà sàn | 9.3 | PASS |
| VN-STTT-EN-009 | Ruộng ven sông | 9.2 | PASS |
| VN-STTT-EN-010 | Rừng cổ | 9.37 | PASS |
| VN-STTT-EN-011 | Hang đá thần núi | 9.0 | PASS |
| VN-STTT-EN-012 | Đỉnh núi Tản Viên hư cấu | 9.17 | PASS |
| VN-STTT-EN-013 | Thủy cung thần thoại | 9.0 | PASS |
| VN-STTT-EN-014 | Mặt sông trước giông | 9.33 | PASS |
| VN-STTT-EN-015 | Thung lũng ngập lụt | 8.83 | PASS |
| VN-STTT-EN-016 | Thành trì trên núi giữa đại hồng thủy | 8.67 | PASS |

## Alpha tách nền (PR-001..020)
Canva connector không nhận file local (xác minh lô 2) nên tách nền cục bộ bằng rembg (model u2net, CPU, venv `~/workspace/phimtruong/.venv-alpha`, không chi phí) từ master nền trung tính. Flood-fill theo màu nền đã thử và loại bỏ vì nền vignette/bóng đổ. Kết quả: 20/20 PNG RGBA 2048×1152, kênh alpha kiểm chứng bằng PIL (tỷ lệ trong suốt/đục dưới đây), kiểm tra trực quan ghép nền magenta cho PR-001: mép sạch. File `alpha/VN-STTT-PR-0XX-alpha.png` trên Drive + local.

| ID | Trong suốt | Đục | Drive ID alpha |
|---|---:|---:|---|
| VN-STTT-PR-001 | 0.6627 | 0.3021 | 1vzQFnVspEOg0nLhcWH3-SlSj65gKOGIF |
| VN-STTT-PR-002 | 0.6918 | 0.2667 | 1wVz-F4HkJBqQBdPSA0VinPnhqxwxWfUt |
| VN-STTT-PR-003 | 0.7409 | 0.1281 | 14upQCQpUINbpxxnkQRX49zWAF6fC8kL0 |
| VN-STTT-PR-004 | 0.6118 | 0.3656 | 1g0c9f1q8nWH3OhfVLrDNTxWRE3mt8upp |
| VN-STTT-PR-005 | 0.8412 | 0.0566 | 17ZMrY_uk83VMaDC8Ca6j22i_lQngBlIB |
| VN-STTT-PR-006 | 0.6229 | 0.2604 | 1gOwTzVLCXQ6SmyuDu1uw3VQaRaVaPH3Z |
| VN-STTT-PR-007 | 0.556 | 0.2308 | 1GNu9ejMmTFCc7AV6pRoq_75S0SsPIKdA |
| VN-STTT-PR-008 | 0.6744 | 0.3029 | 15IICSBlpBBvFN7MoFM2MjQQr3aSiLaH9 |
| VN-STTT-PR-009 | 0.7049 | 0.217 | 1guvJidSBUHv8PkPiUJkwMLMHj0u7Tqtr |
| VN-STTT-PR-010 | 0.7062 | 0.2713 | 1kXM-KPEhJjWdq2R7QYN1B9DuuPA2WGwl |
| VN-STTT-PR-011 | 0.5281 | 0.3774 | 1pqtvHDJOAPEzJdALU5o_liRVPLpusvZg |
| VN-STTT-PR-012 | 0.6862 | 0.1855 | 1Tbxxm2Ybz6cBPCKDanyJUSJArBfgBHN4 |
| VN-STTT-PR-013 | 0.5966 | 0.2588 | 1y7IXHu_3izrDdjzD88JSCJQ-XIcv_lqN |
| VN-STTT-PR-014 | 0.683 | 0.2406 | 1qyUZx4E0sCUOFP5wknclzXo2z64rzLmJ |
| VN-STTT-PR-015 | 0.779 | 0.1972 | 1FsBj9MdyKGV3rhJwn6Ra7ScCn2bCOI5F |
| VN-STTT-PR-016 | 0.7717 | 0.2041 | 1gfAdhV9pLwVVN18JxSICrrnhGuTp80wE |
| VN-STTT-PR-017 | 0.6973 | 0.2585 | 1XcQB1MfOj4AYlQQws3f13EmM-FBojaYW |
| VN-STTT-PR-018 | 0.5437 | 0.3044 | 1AXARzlu8SQ40MnbdH-UGuTRDzmM5DZOV |
| VN-STTT-PR-019 | 0.5896 | 0.3864 | 1gl2fLH_pFHbqhAyYxv0fi2lmY3_WH1LW |
| VN-STTT-PR-020 | 0.3943 | 0.1393 | 1xDauiDU5YMV9ZaAFOFhI4LFhQLkhgU-B |

## Chuyển động
MOTION-HOLD/KEYFRAME-READY: video chuyển động thật không khả dụng cho tài khoản/khu vực của Tu; không pan/zoom thay thế, không PASS chuyển động bằng ảnh tĩnh. Bối cảnh phân lớp + alpha đạo cụ là gói cho engine phim trường compositing/rigging/render sau.

## Tiến độ pilot sau lô 3
62/120 ID đã sản xuất: **59 PASS / 3 HOLD** (CH-012 voi chín ngà, CH-013 gà chín cựa, CH-014 ngựa chín hồng mao). Còn 58 QUEUED: MI-001..010, MO-001..016, FX-001..020, CL-001..008, AU-001..004.
