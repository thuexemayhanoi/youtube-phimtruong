# Checkpoint Lô 4 — VN-STTT (27/12/2026)

Phạm vi: VN-STTT-MI-001..010 (nhạc cụ: ảnh master + alpha + âm sắc tổng hợp) + VN-STTT-MO-001..012 (gói keyframe chuyển động) = 22 ID mới.
Kết quả: **22/22 PASS** (QA ảnh 8.5–9.17, mở xem từng ảnh; MI-008 tạo lại 1 lần vì bản đầu thiếu 1 lỗ bấm sáo). Ảnh photorealistic cinematic live-action CGI 16:9 2048×1152 JPG.
Media: Drive `youtube-phimtruong/vn-sttt` https://drive.google.com/drive/folders/1DySdokh0ByhJGE28mcLxG2mH2KBIhSRD — 42 file mới (22 JPG + 10 PNG alpha + 10 WAV). Drive ID từng file trong manifest.
Manifest: `docs/pilots/manifest-vn-sttt.json`. Chi phí 0 ngoài hạn mức, không mua tín dụng.

## Bảng QA lô 4
| ID | Tài sản | QA | Trạng thái |
|---|---|---:|---|
| VN-STTT-MI-001 | Trống đồng | 9.17 | PASS |
| VN-STTT-MI-002 | Trống da | 8.83 | PASS |
| VN-STTT-MI-003 | Cồng | 9.0 | PASS |
| VN-STTT-MI-004 | Chiêng | 8.83 | PASS |
| VN-STTT-MI-005 | Chuông đồng | 9.17 | PASS |
| VN-STTT-MI-006 | Mõ gỗ | 8.83 | PASS |
| VN-STTT-MI-007 | Phách gỗ | 9.0 | PASS |
| VN-STTT-MI-008 | Sáo tre | 8.5 | PASS |
| VN-STTT-MI-009 | Đàn môi | 8.67 | PASS |
| VN-STTT-MI-010 | Bộ gõ đá | 8.83 | PASS |
| VN-STTT-MO-001 | Đi bộ trang nghiêm | 8.83 | PASS |
| VN-STTT-MO-002 | Chạy qua địa hình núi | 8.83 | PASS |
| VN-STTT-MO-003 | Chạy trên đường làng | 8.83 | PASS |
| VN-STTT-MO-004 | Cúi chào hành lễ | 9.0 | PASS |
| VN-STTT-MO-005 | Nói chuyện cận mặt | 8.83 | PASS |
| VN-STTT-MO-006 | Ngạc nhiên và sợ hãi | 8.83 | PASS |
| VN-STTT-MO-007 | Giận dữ | 8.83 | PASS |
| VN-STTT-MO-008 | Mỉm cười nhẹ | 8.67 | PASS |
| VN-STTT-MO-009 | Ra hiệu bằng tay | 9.0 | PASS |
| VN-STTT-MO-010 | Rút quyền trượng | 8.67 | PASS |
| VN-STTT-MO-011 | Triệu hồi đất đá (diễn xuất) | 8.67 | PASS |
| VN-STTT-MO-012 | Triệu hồi nước (diễn xuất) | 8.83 | PASS |

## Nhạc cụ MI-001..010
Ảnh prop sheet đa góc nền trung tính + alpha tách nền rembg u2net cục bộ (CPU, venv `~/workspace/phimtruong/.venv-alpha`), kiểm chứng kênh alpha bằng PIL, ghép nền magenta kiểm tra trực quan MI-001/MI-008: mép sạch.
Âm sắc: WAV 44.1kHz/16-bit mono 4–5s **tổng hợp nguyên bản bằng numpy** (`synth_timbre.py`, không sample, không sao chép nhạc có bản quyền) — là timbre tham chiếu cho engine, **không phải bản ghi nhạc cụ thật**. QA audio gián tiếp: ffprobe (định dạng/thời lượng), ffmpeg volumedetect (peak −1.0 dBFS mọi file, không clip), FFT/waveform stats (tần số trội đúng thiết kế, DC offset ~0). Giới hạn: không nghe trực tiếp được trong môi trường này nên không chấm cảm nhận âm thanh; cần nghe kiểm tra khi dựng phim.

| ID | Trong suốt | Đục | Drive ID alpha |
|---|---:|---:|---|
| VN-STTT-MI-001 | 0.6026 | 0.379 | 11SNDRlYQ3jrS9jYm1heZ2nRhx3xlREVI |
| VN-STTT-MI-002 | 0.4061 | 0.5545 | 1qRw1JsH_fSVCcti33PjrkVQp3Lzcu0h3 |
| VN-STTT-MI-003 | 0.5293 | 0.3257 | 11aN97rd6Bq2Q8BN-GRKra5zhlBsL5Rlk |
| VN-STTT-MI-004 | 0.4893 | 0.3211 | 1L77fYqyoFDQn2pLkrq3HtjPykhyxaN3m |
| VN-STTT-MI-005 | 0.5911 | 0.2306 | 1iP5axftYuvYjTUItzKE6WOW3HtKVcCF9 |
| VN-STTT-MI-006 | 0.7516 | 0.2209 | 1ZikXcH25Td3GcKekZB7wVWx9iygkGcs8 |
| VN-STTT-MI-007 | 0.583 | 0.3666 | 1bGO1qLDT0esECuY1GwbTqGJPOU6r8G7A |
| VN-STTT-MI-008 | 0.7681 | 0.1964 | 1FUv6MKvzCapda_vfUqzZ2vjOtTpbaWSb |
| VN-STTT-MI-009 | 0.874 | 0.1085 | 10H8H2evb5tee8LzUbguOX2D3a5PoB8vy |
| VN-STTT-MI-010 | 0.6264 | 0.0636 | 1evVay-vrdEWd3ytShspba96eHEoD333Q |

| ID | WAV | Tần số trội (Hz) | Mean volume | Drive ID WAV |
|---|---:|---:|---:|---|
| VN-STTT-MI-001 | 4.5s | 82.0 | -19.1 dB | 1Pa3NtJcTr-U8YWzinlsRgsG6bTRsnsmS |
| VN-STTT-MI-002 | 4.0s | 98.8 | -19.4 dB | 1WF7X5sIuVzuUG1c8qt9Q6-Sra1UMiG9Q |
| VN-STTT-MI-003 | 5.0s | 220.0 | -13.9 dB | 1XmPrQTmEqs8IevxQOlyMd6BWn_xuPW6W |
| VN-STTT-MI-004 | 5.0s | 147.0 | -20.6 dB | 1ouNQUfIzqOxqLpAJ9Lh2VJNYSlInf6oo |
| VN-STTT-MI-005 | 5.0s | 330.0 | -16.0 dB | 10ET4p6mnX5GQoel0P21FoFO6XYDHtWdz |
| VN-STTT-MI-006 | 4.0s | 620.0 | -22.8 dB | 13Dd074VgTH5GGBiTX_nA-l4TGl9EWWV1 |
| VN-STTT-MI-007 | 4.0s | 1451.8 | -27.6 dB | 1qvy63Ym9lYlTH2kXs1p1PKKlNZA_o8ik |
| VN-STTT-MI-008 | 5.0s | 659.4 | -7.3 dB | 1SyDYAflEqGqpl0QQKTTOH1KPto8IHuoX |
| VN-STTT-MI-009 | 4.5s | 490.0 | -21.2 dB | 1TzQZzAU7BrRQoMUx9KhJTPhjrXB0JU15 |
| VN-STTT-MI-010 | 5.0s | 659.2 | -15.1 dB | 1qZdO9jxd_P8-1uZPFS_Rw56C9LYt2QWD |

## Chuyển động MO-001..012 — KEYFRAME-READY, không PASS chuyển động
Mỗi ID 1 ảnh triptych keyframe đầu/giữa/cuối cùng nhân vật (dùng CH master/PR làm reference: Sơn Tinh MO-002/009/010/011, Thủy Tinh MO-007/012, Mỵ Nương MO-006/008, Vua Hùng MO-005, lễ quan MO-001, sứ giả MO-004, dân làng MO-003) + `motion_package` đầy đủ trong manifest (prompt chuyển động, camera, ánh sáng, thời lượng shot 6–10s, 24fps đích). PASS chỉ ở mức gói keyframe QA ≥7; `motion_status=MOTION-HOLD` cho cả 12 ID. Video chuyển động thật không khả dụng cho tài khoản/khu vực của Tu; không pan/zoom thay thế; rigging/compositing/render chuyển engine phim trường xử lý sau.

## Tiến độ pilot sau lô 4
84/120 ID đã sản xuất: **81 PASS / 3 HOLD** (CH-012 voi chín ngà, CH-013 gà chín cựa, CH-014 ngựa chín hồng mao). Còn 36 QUEUED: MO-013..016, FX-001..020, CL-001..008, AU-001..004.
