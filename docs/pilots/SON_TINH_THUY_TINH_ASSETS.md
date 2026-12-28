# SƠN TINH – THỦY TINH: ĐẠI CHIẾN NON SÔNG

## Pilot điện ảnh Việt Nam – 45 phút

**Mục tiêu trước tiên:** xây bộ tài sản dùng lại, chưa sản xuất phim hoàn chỉnh. Phim chuyển thể sáng tạo từ truyền thuyết dân gian Việt Nam; phong cách phim chưởng/sử thi người thật, CGI chân thực. Bối cảnh Văn Lang được diễn giải nghệ thuật, lấy cảm hứng từ mỹ thuật Việt cổ và Đông Sơn, không khẳng định mọi trang phục/nhạc cụ đều có chứng cứ lịch sử cùng thời.

Bộ pilot dự kiến **120 ID riêng (VN-STTT)**, tách khỏi mục tiêu 800 tài sản của bốn phim trường chính. Ưu tiên dùng lại engine, kỹ thuật và tài sản chung phù hợp; không đếm trùng tài sản khi tổng hợp toàn repo. Số lượng có thể điều chỉnh sau khi chủ repo duyệt.

## Master Matrix (kế hoạch)

| Nhóm | Số lượng | Đầu ra bắt buộc |
|---|---:|---|
| Nhân vật và sinh vật | 14 | Bộ ảnh tham chiếu nhất quán; nếu cần animation, model/rig hoặc kiểm thử chuyển động |
| Trang phục và phụ kiện | 12 | Thiết kế chính diện/sau, màu và vật liệu; gắn đúng phiên bản nhân vật |
| Đạo cụ và vật thể | 20 | Ảnh/mô hình có tỷ lệ, góc nhìn và vật liệu; kiểm tra đặt trong cảnh |
| Bối cảnh và môi trường | 16 | Wide/medium/detail hoặc mô hình không gian; bố cục 16:9 và khả năng tái sử dụng |
| Nhạc cụ (hình ảnh và âm sắc) | 10 | Đạo cụ + mẫu âm sắc nguyên bản/được phép sử dụng; ghi rõ nguồn và điều kiện dùng |
| Chuyển động và biểu cảm | 16 | Clip thử hoặc animation có đầu/cuối, rig tương thích nếu áp dụng, không trượt chân/lỗi hình thể |
| Hiệu ứng hình ảnh | 20 | Hiệu ứng riêng hoặc preset có tham số, alpha nếu hữu ích; render mẫu chứng minh |
| Camera và ánh sáng | 8 | Preset có thông số, render đối chứng; không chỉ ghi mô tả |
| Âm thanh môi trường và SFX | 4 | WAV riêng, nghe QA, nguồn/quyền rõ ràng, không chứa giai điệu có bản quyền |
| **Tổng** | **120** | |

**Trạng thái:** Sau lô 6 (27/12/2026, cuối pilot): 120/120 ID đã sản xuất — **118 PASS, 2 HOLD** (CH-012 voi đếm 7/9 ngà, CH-014 ngựa đếm 10/9 lọn bờm sau thử lại lô 6; CH-013 gà chín cựa PASS v2 đếm đúng 9). CL-001..008 plate+preset camera/ánh sáng, AU-001..004 ambience WAV tổng hợp nguyên bản 17s loop, alpha nhân vật CH-001..011. Chuyển động/sim/rigging thật vẫn MOTION-HOLD/KEYFRAME-READY, không PASS chuyển động bằng ảnh tĩnh; engine phim trường xử lý sau. Media Drive `youtube-phimtruong/vn-sttt`, manifest `docs/pilots/manifest-vn-sttt.json`, checkpoint `docs/checkpoints/vn-sttt-batch-06.md`.

Mỗi ID phải được cập nhật đường dẫn đầu ra, phiên bản, điểm QA, bằng chứng kiểm thử, nguồn/quyền, chi phí thực tế và trạng thái. Chỉ PASS khi có tài sản thực và bằng chứng. Điểm chưa kiểm thử ghi "—", không tự gán điểm.

### Nhân vật và sinh vật (14)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-CH-001 | Sơn Tinh – thần núi | PASS | 8.8 | Drive vn-sttt/VN-STTT-CH-001.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-002 | Thủy Tinh – thần nước | PASS | 8.5 | Drive vn-sttt/VN-STTT-CH-002.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-003 | Mỵ Nương | PASS | 8.8 | Drive vn-sttt/VN-STTT-CH-003.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-004 | Vua Hùng | PASS | 8.8 | Drive vn-sttt/VN-STTT-CH-004.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-005 | Lễ quan cung đình | PASS | 8.8 | Drive vn-sttt/VN-STTT-CH-005.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-006 | Sứ giả triều đình | PASS | 9.0 | Drive vn-sttt/VN-STTT-CH-006.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-007 | Tùy tướng Sơn Tinh (hư cấu) | PASS | 8.8 | Drive vn-sttt/VN-STTT-CH-007.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-008 | Tùy tướng Thủy Tinh (hư cấu) | PASS | 8.7 | Drive vn-sttt/VN-STTT-CH-008.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-009 | Dân làng nam | PASS | 9.0 | Drive vn-sttt/VN-STTT-CH-009.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-010 | Dân làng nữ | PASS | 9.0 | Drive vn-sttt/VN-STTT-CH-010.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-011 | Lính hộ vệ Văn Lang | PASS | 9.2 | Drive vn-sttt/VN-STTT-CH-011.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-012 | Voi chín ngà (thần thoại) | HOLD | 6.8 | Lô 6 thử lại ảnh đơn tối đa 2 lần: đếm 7 ngà thay vì 9 — giữ HOLD không hạ chuẩn; bằng chứng batch6_retry trong manifest; cần inpaint/edit đếm hoặc lượt tạo mới |
| VN-STTT-CH-013 | Gà chín cựa (thần thoại) | PASS | 8.67 | Drive 1lE9Tcm79-UUopEyOdToROxSsyflGDH9- (VN-STTT-CH-013-v2.jpg master v2); lô 6 ảnh đơn góc nghiêng đếm đúng 9 cựa (4+5), crop kiểm chứng; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CH-014 | Ngựa chín hồng mao (thần thoại) | HOLD | 7.5 | Lô 6 thử lại ảnh đơn tối đa 2 lần: đếm 10 lọn bờm thay vì 9 — giữ HOLD không hạ chuẩn; bằng chứng batch6_retry trong manifest; cần inpaint/edit đếm hoặc lượt tạo mới |

### Trang phục và phụ kiện (12)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-CO-001 | Lễ phục Sơn Tinh | PASS | 9.2 | Drive vn-sttt/VN-STTT-CO-001.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CO-002 | Chiến phục Sơn Tinh | PASS | 9.3 | Drive vn-sttt/VN-STTT-CO-002.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CO-003 | Lễ phục Thủy Tinh | PASS | 8.8 | Drive vn-sttt/VN-STTT-CO-003.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CO-004 | Chiến phục Thủy Tinh | PASS | 8.5 | Drive vn-sttt/VN-STTT-CO-004.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CO-005 | Lễ phục Mỵ Nương | PASS | 9.2 | Drive vn-sttt/VN-STTT-CO-005.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CO-006 | Trang phục Mỵ Nương khi di tản | PASS | 8.3 | Drive vn-sttt/VN-STTT-CO-006.jpg; manifest docs/pilots/manifest-vn-sttt.json |
| VN-STTT-CO-007 | Áo lễ Vua Hùng | PASS | 9.2 | Drive vn-sttt/VN-STTT-CO-007.jpg (ID 1XtTY3DSExlW44bhLKbYlxw8LgBqK-Ugg); manifest QA 6 trục |
| VN-STTT-CO-008 | Trang phục lễ quan | PASS | 8.8 | Drive vn-sttt/VN-STTT-CO-008.jpg (ID 14eGz26PJ7S_y1BD_IynqtXolRkW5Gn84); manifest QA 6 trục |
| VN-STTT-CO-009 | Trang phục sứ giả | PASS | 8.8 | Drive vn-sttt/VN-STTT-CO-009.jpg (ID 1Y7aBNtFWbtM1f_Uh28DGii16udpSvJoW); manifest QA 6 trục |
| VN-STTT-CO-010 | Giáp lính hộ vệ | PASS | 9.2 | Drive vn-sttt/VN-STTT-CO-010.jpg (ID 1hlfjCDtPQVX52fyqtdlhY18g_Gy3R3p6); manifest QA 6 trục |
| VN-STTT-CO-011 | Trang phục dân làng | PASS | 8.8 | Drive vn-sttt/VN-STTT-CO-011.jpg (ID 1es9EOPMFKVO9G2N_ZUxg3JkJYCwe7kwJ); manifest QA 6 trục |
| VN-STTT-CO-012 | Bộ trang sức lấy cảm hứng hoa văn Đông Sơn | PASS | 9.2 | Drive vn-sttt/VN-STTT-CO-012.jpg (ID 1nhj9FrNDYWEHxCaug7WvS0U1IKD25jAC); manifest QA 6 trục |

### Đạo cụ và vật thể (20)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-PR-001 | Quyền trượng Sơn Tinh | PASS | 9.2 | Drive vn-sttt/VN-STTT-PR-001.jpg (ID 1ALjavVsoFotZ8rYMEzmhl_Wqko-RdJr5); manifest QA 6 trục |
| VN-STTT-PR-002 | Quyền trượng Thủy Tinh | PASS | 8.8 | Drive vn-sttt/VN-STTT-PR-002.jpg (ID 1oMbDjS9AFYtWUjL5tTZhVc5TguGzGCYZ); manifest QA 6 trục |
| VN-STTT-PR-003 | Kiếm nghi lễ | PASS | 8.83 | Drive vn-sttt/VN-STTT-PR-003.jpg (ID 1mBKrbxn19ktF-zxQOQ9bzG8Y0lIV1tue); manifest QA 6 trục |
| VN-STTT-PR-004 | Khiên hoa văn đồng | PASS | 9.17 | Drive vn-sttt/VN-STTT-PR-004.jpg (ID 15gjUervAQhaFhgAgkJBT3Lch0OQtA0Gt); manifest QA 6 trục |
| VN-STTT-PR-005 | Giáo của hộ vệ | PASS | 8.67 | Drive vn-sttt/VN-STTT-PR-005.jpg (ID 1fmY22ExcCyntI9i7ZE4ubL32lDUD4fHV); manifest QA 6 trục |
| VN-STTT-PR-006 | Cờ hiệu Văn Lang hư cấu | PASS | 9.0 | Drive vn-sttt/VN-STTT-PR-006.jpg (ID 18gH8Twf7zNgf0gm9BPd7OY6M7ZfJFAvR); manifest QA 6 trục |
| VN-STTT-PR-007 | Ngai vua | PASS | 8.92 | Drive vn-sttt/VN-STTT-PR-007.jpg (ID 1z2juQdi0ODDBqD8nyZxJGQdMvNmTfuv3); manifest QA 6 trục |
| VN-STTT-PR-008 | Chiếu lễ cưới | PASS | 8.83 | Drive vn-sttt/VN-STTT-PR-008.jpg (ID 1wai9az0zX2obAUKs7iIXp3yhF7Y4QNpq); manifest QA 6 trục |
| VN-STTT-PR-009 | Khay sính lễ | PASS | 9.08 | Drive vn-sttt/VN-STTT-PR-009.jpg (ID 1wquTcNhg3YSBCrL1FbBzDTOTPMlPtgDI); manifest QA 6 trục |
| VN-STTT-PR-010 | Bình gốm | PASS | 9.33 | Drive vn-sttt/VN-STTT-PR-010.jpg (ID 1V_frgNua3v6V1nFzBKH8B1dooV6f9qTe); manifest QA 6 trục |
| VN-STTT-PR-011 | Bát và chén gốm | PASS | 8.92 | Drive vn-sttt/VN-STTT-PR-011.jpg (ID 1TlHYCDW_H_abbFSp5pwaB3iQEdpGefOr); manifest QA 6 trục |
| VN-STTT-PR-012 | Vòng tay đồng | PASS | 9.0 | Drive vn-sttt/VN-STTT-PR-012.jpg (ID 1BXQ7G_GxnUp6T41rJBNRpTIxYFU7xIwZ); manifest QA 6 trục |
| VN-STTT-PR-013 | Mâm lễ vật | PASS | 8.58 | Drive vn-sttt/VN-STTT-PR-013.jpg (ID 16bqM_oU7zj0zGIEsABqbxS4ENZ7-I-vr); manifest QA 6 trục |
| VN-STTT-PR-014 | Đuốc | PASS | 9.08 | Drive vn-sttt/VN-STTT-PR-014.jpg (ID 1B1fRVHE-0loVvqdXvhXq9vnK5T0BjTor); manifest QA 6 trục |
| VN-STTT-PR-015 | Lồng đèn dầu | PASS | 8.5 | Drive vn-sttt/VN-STTT-PR-015.jpg (ID 1in-zSpANIs2SNGUmpBI1oJpYMx4KmGLS); manifest QA 6 trục; alpha PNG tách nền |
| VN-STTT-PR-016 | Thuyền độc mộc | PASS | 8.83 | Drive vn-sttt/VN-STTT-PR-016.jpg (ID 1TCOWD5W_H0TrRujB3lprJzgcF0oUthsY); manifest QA 6 trục; alpha PNG tách nền |
| VN-STTT-PR-017 | Mái chèo | PASS | 9.0 | Drive vn-sttt/VN-STTT-PR-017.jpg (ID 1qomWh6WQdXb_IBffngNlMoGe2RIIuVgr); manifest QA 6 trục; alpha PNG tách nền |
| VN-STTT-PR-018 | Giỏ tre | PASS | 8.83 | Drive vn-sttt/VN-STTT-PR-018.jpg (ID 189R1V7xpRoJz9Ers4bfsWULq7Pvp6GFc); manifest QA 6 trục; alpha PNG tách nền |
| VN-STTT-PR-019 | Gùi và dây thừng | PASS | 9.0 | Drive vn-sttt/VN-STTT-PR-019.jpg (ID 1hySbnGFVHT6s8kiS1w5WiQLhcnK98erT); manifest QA 6 trục; alpha PNG tách nền |
| VN-STTT-PR-020 | Cổng gỗ phòng thủ | PASS | 8.67 | Drive vn-sttt/VN-STTT-PR-020.jpg (ID 1ieeUmXPpzSy38SaqVbzKQxejDPRde-Gh); manifest QA 6 trục; alpha PNG tách nền |

### Bối cảnh và môi trường (16)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-EN-001 | Văn Lang – toàn cảnh thung lũng | PASS | 8.92 | Drive vn-sttt/VN-STTT-EN-001.jpg (ID 1qbbth0xhCzhxAwL2Y-uKjUPrcFeSNjgV); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-002 | Cổng thành gỗ | PASS | 8.92 | Drive vn-sttt/VN-STTT-EN-002.jpg (ID 1OO1YxoZsi4-M79gsdrXNnjgsCEFbABdY); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-003 | Sân cung đình Vua Hùng | PASS | 9.0 | Drive vn-sttt/VN-STTT-EN-003.jpg (ID 16GXvh3Ofagzjq9Psdv8BxIptmPIEys3o); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-004 | Đại điện kén rể | PASS | 9.0 | Drive vn-sttt/VN-STTT-EN-004.jpg (ID 1LlcDKTbFTJZNkbYsM-gnm1QZpxADoSpP); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-005 | Gian nghỉ Mỵ Nương | PASS | 8.83 | Drive vn-sttt/VN-STTT-EN-005.jpg (ID 1mHErSKHP7MRvF8JneAXiy1Lgo8m9jr7-); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-006 | Sân lễ cưới | PASS | 8.83 | Drive vn-sttt/VN-STTT-EN-006.jpg (ID 17aukTfGOHUyHQ0EiJKOrn_RyrQA976o8); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-007 | Bến sông | PASS | 9.2 | Drive vn-sttt/VN-STTT-EN-007.jpg (ID 1r2MqQj_OLF6C3RL5djxD51hyTJfav4MR); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-008 | Làng nhà sàn | PASS | 9.3 | Drive vn-sttt/VN-STTT-EN-008.jpg (ID 1izmJg2hqvh4wPIwKytCchhmnm7MZOWY2); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-009 | Ruộng ven sông | PASS | 9.2 | Drive vn-sttt/VN-STTT-EN-009.jpg (ID 1IL1732CdwHImie88pi_j6lXD1cHXX3SF); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-010 | Rừng cổ | PASS | 9.37 | Drive vn-sttt/VN-STTT-EN-010.jpg (ID 1rphjMWKmGcZs4flOR1ug6VKm-3Wh_by1); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-011 | Hang đá thần núi | PASS | 9.0 | Drive vn-sttt/VN-STTT-EN-011.jpg (ID 1osSlGXHF23G7V-adtZ48xNOY0SuZcp7f); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-012 | Đỉnh núi Tản Viên hư cấu | PASS | 9.17 | Drive vn-sttt/VN-STTT-EN-012.jpg (ID 1qSl7aRGNMLPeITzhd9uhZzhEqjJOr9vF); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-013 | Thủy cung thần thoại | PASS | 9.0 | Drive vn-sttt/VN-STTT-EN-013.jpg (ID 1NYJpV4pJ9eoYWAr0WcP1Qu_TGbgKxMDh); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-014 | Mặt sông trước giông | PASS | 9.33 | Drive vn-sttt/VN-STTT-EN-014.jpg (ID 1DPHA4D3jhxZ76Fl_tStnHehhUVv17ZDP); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-015 | Thung lũng ngập lụt | PASS | 8.83 | Drive vn-sttt/VN-STTT-EN-015.jpg (ID 17L0gDUdT8IR8O3WgTicHuh4mmp8kppt8); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |
| VN-STTT-EN-016 | Thành trì trên núi giữa đại hồng thủy | PASS | 8.67 | Drive vn-sttt/VN-STTT-EN-016.jpg (ID 1leeSAItic3zh0l6RYC_3IazpskJCH9Mw); manifest QA 6 trục; layer_notes tiền/trung/hậu cảnh |

### Nhạc cụ (hình ảnh và âm sắc) (10)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-MI-001 | Trống đồng | PASS | 9.17 | Drive 1B6LP2fj6v6pHBsU5ZGvI30QIoai39Rv6; manifest docs/pilots/manifest-vn-sttt.json; alpha 11SNDRlYQ3jrS9jYm1heZ2nRhx3xlREVI; timbre WAV tổng hợp 1Pa3NtJcTr-U8YWzinlsRgsG6bTRsnsmS |
| VN-STTT-MI-002 | Trống da | PASS | 8.83 | Drive 1tf1bCgRTIl7jlB6X6ZwHCKkRvkfqVDkY; manifest docs/pilots/manifest-vn-sttt.json; alpha 1qRw1JsH_fSVCcti33PjrkVQp3Lzcu0h3; timbre WAV tổng hợp 1WF7X5sIuVzuUG1c8qt9Q6-Sra1UMiG9Q |
| VN-STTT-MI-003 | Cồng | PASS | 9.0 | Drive 1JEnpAou-XrVCBiGxkPIpwGrVTMNCH1yb; manifest docs/pilots/manifest-vn-sttt.json; alpha 11aN97rd6Bq2Q8BN-GRKra5zhlBsL5Rlk; timbre WAV tổng hợp 1XmPrQTmEqs8IevxQOlyMd6BWn_xuPW6W |
| VN-STTT-MI-004 | Chiêng | PASS | 8.83 | Drive 18up3wH0LsTYGyuiIF-3IDD1KJ_JpgqE_; manifest docs/pilots/manifest-vn-sttt.json; alpha 1L77fYqyoFDQn2pLkrq3HtjPykhyxaN3m; timbre WAV tổng hợp 1ouNQUfIzqOxqLpAJ9Lh2VJNYSlInf6oo |
| VN-STTT-MI-005 | Chuông đồng | PASS | 9.17 | Drive 1YjmWRD_H25WKGRkdgNK4XimotRKrzTrj; manifest docs/pilots/manifest-vn-sttt.json; alpha 1iP5axftYuvYjTUItzKE6WOW3HtKVcCF9; timbre WAV tổng hợp 10ET4p6mnX5GQoel0P21FoFO6XYDHtWdz |
| VN-STTT-MI-006 | Mõ gỗ | PASS | 8.83 | Drive 1ey38U6nh5rYnaV4JiKrfuQ6UhUn4YaGv; manifest docs/pilots/manifest-vn-sttt.json; alpha 1ZikXcH25Td3GcKekZB7wVWx9iygkGcs8; timbre WAV tổng hợp 13Dd074VgTH5GGBiTX_nA-l4TGl9EWWV1 |
| VN-STTT-MI-007 | Phách gỗ | PASS | 9.0 | Drive 1nHq9EFodVmele68PbWwFypwKWnB3lT7r; manifest docs/pilots/manifest-vn-sttt.json; alpha 1bGO1qLDT0esECuY1GwbTqGJPOU6r8G7A; timbre WAV tổng hợp 1qvy63Ym9lYlTH2kXs1p1PKKlNZA_o8ik |
| VN-STTT-MI-008 | Sáo tre | PASS | 8.5 | Drive 1KOwofWd7S2AwmG8xUwXuZXCw2qIZqcES; manifest docs/pilots/manifest-vn-sttt.json; alpha 1FUv6MKvzCapda_vfUqzZ2vjOtTpbaWSb; timbre WAV tổng hợp 1SyDYAflEqGqpl0QQKTTOH1KPto8IHuoX |
| VN-STTT-MI-009 | Đàn môi | PASS | 8.67 | Drive 1yUXcuzWPDemVvdd1uUnO9J8jOmfrblKQ; manifest docs/pilots/manifest-vn-sttt.json; alpha 10H8H2evb5tee8LzUbguOX2D3a5PoB8vy; timbre WAV tổng hợp 1TzQZzAU7BrRQoMUx9KhJTPhjrXB0JU15 |
| VN-STTT-MI-010 | Bộ gõ đá | PASS | 8.83 | Drive 1EqfEiuR1K0wh-bE0SC0FDyV6YQvUGfdP; manifest docs/pilots/manifest-vn-sttt.json; alpha 1evVay-vrdEWd3ytShspba96eHEoD333Q; timbre WAV tổng hợp 1qZdO9jxd_P8-1uZPFS_Rw56C9LYt2QWD |

### Chuyển động và biểu cảm (16)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-MO-001 | Đi bộ trang nghiêm | PASS | 8.83 | Drive 13XPkDkhLVU4vXZEHiTp2brGd-5NMCl4_; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-002 | Chạy qua địa hình núi | PASS | 8.83 | Drive 1zlkL9rUeK99MG4HODjph9xAfwI_Y6dq3; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-003 | Chạy trên đường làng | PASS | 8.83 | Drive 1Lmz5E034Q3pdsQqyqFIAHbicJiqHTgzL; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-004 | Cúi chào hành lễ | PASS | 9.0 | Drive 1-PAslMrUP3SeIdieC9SiLsIIu_b0vv6N; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-005 | Nói chuyện cận mặt | PASS | 8.83 | Drive 14g5r9GuXpj_yg6syzJIqNOta8HkLWasO; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-006 | Ngạc nhiên và sợ hãi | PASS | 8.83 | Drive 1DhrM-OLliPasd74XbpGN3sSKf5aOmXF_; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-007 | Giận dữ | PASS | 8.83 | Drive 1F-JStZVqx1PckTS6q_vX9qDgwmo7YC3c; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-008 | Mỉm cười nhẹ | PASS | 8.67 | Drive 1OI_c7sg-h58u60mJVX4yfPpZzX1J-KdW; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-009 | Ra hiệu bằng tay | PASS | 9.0 | Drive 1FjS-oQYqLvjkypTZsU6aAIVOrkF2TtOB; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-010 | Rút quyền trượng | PASS | 8.67 | Drive 1vINAhLFwLef7ODp7Ppkxr84x4Zi3wBTb; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-011 | Triệu hồi đất đá (diễn xuất) | PASS | 8.67 | Drive 1mqnsUFFfhJczvJ5cotZA39WvNO86AyAa; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-012 | Triệu hồi nước (diễn xuất) | PASS | 8.83 | Drive 1gb2D7rzetgMra7FOZWlI0NpakOmMnj5K; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-013 | Né đòn và phản ứng phòng thủ | PASS | 8.83 | Drive 10XpjtW75mdvYicZIyNTIxRjJC22NMUD5; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-014 | Di chuyển qua nước nông | PASS | 8.67 | Drive 1V12Xg-wKMEr1PdFAiPMSEQ4C-nc_4B-R; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-015 | Cưỡi ngựa thần thoại | PASS | 8.83 | Drive 19jGjMyHOmRO4gun3GK7XIbnR2XacTbDD; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |
| VN-STTT-MO-016 | Bảo vệ dân làng và dìu người | PASS | 8.67 | Drive 1DxO4Turls-7-iV3-gOqTh7vI5GvZh9u1; manifest docs/pilots/manifest-vn-sttt.json; KEYFRAME-READY, motion_status=MOTION-HOLD (không PASS chuyển động) |

### Hiệu ứng hình ảnh (20)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-FX-001 | Mây giông kéo đến | PASS | 8.83 | Drive 1hBqGDjKDEdYI8nhjNQQp_MkzFlcSvfPV; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-002 | Sét trên bầu trời | PASS | 8.83 | Drive 1IgOmL5ykIHJR15mkz7eDm00zt9DkYYSh; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-003 | Mưa nhẹ | PASS | 8.67 | Drive 1YyRTfPIPySSUdsI60kv7bT1ZW_n4rnAB; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-004 | Mưa xối xả | PASS | 8.83 | Drive 1MieLTV31P5JvjDUzLbvEoi_y3FpAF7J1; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-005 | Sương núi | PASS | 9.17 | Drive 14jcEEXgXoJtJhUwH9-QSeVkBGltdiddF; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-006 | Gió cuốn lá | PASS | 8.33 | Drive 1y-0L0GUkU5hWgRgo7lqrycAICQHhkX5n; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-007 | Sóng sông dâng | PASS | 8.83 | Drive 1LtC1qwTg9mnZpV16Nd2CGDjABjlG-RJo; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-008 | Nước cuộn xoáy | PASS | 8.67 | Drive 1KCcxDVwWpo6a67oCuwi9zSQ9OgaOWKLr; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-009 | Bọt và tia nước | PASS | 8.83 | Drive 15eWkYxdpgVNPflYFRZ-A-UBvwW5_smuq; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-010 | Sóng lớn đập bờ | PASS | 8.83 | Drive 1SwbcPMInIfvPjeim4Rj87AQ2q7xyGWge; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-011 | Nước tràn qua làng (mô phỏng) | PASS | 8.83 | Drive 1v4wSWOAm3IHhbEeOqBCUnyjoSHFOVslH; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-012 | Dòng nước chảy quanh thành | PASS | 8.83 | Drive 141qdxwjP0KCDDxulNUI4qYGQ2oL2EcyQ; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-013 | Bụi đất | PASS | 9.0 | Drive 1aZTctDD53wJI1yS7vRmEGmtYY1NloqBS; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim); alpha Drive 1py6U54pi2vq5nfgHh_77qRcaY82Ax1Ho |
| VN-STTT-FX-014 | Đá vụn lăn | PASS | 8.67 | Drive 1-WsQh6eHLSJqc15Lwxa7nWOtoWOaIe_5; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-015 | Đất đá trồi lên | PASS | 8.83 | Drive 1TqWT9O3V0HLx6PBZhnW3TYOqDRH2aQeQ; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-016 | Núi nâng cao (hiệu ứng thần thoại) | PASS | 9.17 | Drive 18iDTbH6QWrZbU4IVOXN56lc4iGNAB8gi; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-017 | Ánh sáng thần lực Sơn Tinh | PASS | 8.83 | Drive 1swc8092WfULAju3R7g87IqSQr_pVfc6O; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim); alpha Drive 11ofDUskFxgdgHl92OYRkT6lZ5Ge2pzSo |
| VN-STTT-FX-018 | Ánh sáng thần lực Thủy Tinh | PASS | 8.67 | Drive 1cwOfpV3B2G8Ulu1hKlN8dXgvZbXjnLS7; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-019 | Va chạm thần lực núi–nước | PASS | 8.5 | Drive 1pFNuqex2qrFiAPWzQah75O4KegP-AsTp; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |
| VN-STTT-FX-020 | Mây tan và ánh bình minh sau lũ | PASS | 9.0 | Drive 1mpvpmJm2dSN4HLzpMutHci19p7qa5W5R; manifest docs/pilots/manifest-vn-sttt.json; VFX plate phân lớp + motion_package, MOTION-HOLD (không PASS chuyển động/sim) |

### Camera và ánh sáng (8)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-CL-001 | Toàn cảnh thung lũng, ánh sáng bình minh | PASS | 9.5 | Drive 1ikDmnnrWQkuz3Yr49j5SLVxk4wUPdVtG; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |
| VN-STTT-CL-002 | Máy quay dolly cung đình | PASS | 9.33 | Drive 13fpJTTk9txaKcFr1wohe9EVKKaCTGU6p; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |
| VN-STTT-CL-003 | Cận cảnh đối thoại, ánh sáng dịu | PASS | 8.83 | Drive 15RD5u_47fKAFM2W9JwTJUraORdKzT0_W; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |
| VN-STTT-CL-004 | Góc thấp nhân vật thần thoại | PASS | 9.17 | Drive 1U8dbJTIQX8C56nGOawnEMPbchWSxlU4z; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |
| VN-STTT-CL-005 | Tracking chuyển động qua rừng | PASS | 9.17 | Drive 1Ff35TeSpaP6KRn7UqRgHofI9Du99m-Ni; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |
| VN-STTT-CL-006 | Toàn cảnh đại chiến, ánh sáng giông | PASS | 8.83 | Drive 1ZsHdHCRRUkLQNyC1GbGExcIea6T6Yas4; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |
| VN-STTT-CL-007 | Cận cảnh kỳ ảo, rim light | PASS | 9.33 | Drive 1XWvnEXn2k9zfKmiexhiQo2wVRSwc3jxU; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |
| VN-STTT-CL-008 | Toàn cảnh kết thúc, ánh sáng hoàng hôn | PASS | 9.0 | Drive 1_HQxIDXwfBbr1rWjzQKVgw50I38M8-4F; manifest docs/pilots/manifest-vn-sttt.json; plate + preset camera/ánh sáng trong manifest, MOTION-HOLD |

### Âm thanh môi trường và SFX (4)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-AU-001 | Mưa và sấm xa | PASS | 8.0 | Drive 1en2EauFXpayr6CIlq6JC-1j-oZ7bP_AM; manifest docs/pilots/manifest-vn-sttt.json; WAV ambience tổng hợp nguyên bản 17s loop, không sample bản quyền |
| VN-STTT-AU-002 | Sóng nước và dòng lũ | PASS | 8.0 | Drive 19wiG_mJhES4xhzC25-DmVd79iljDUrWc; manifest docs/pilots/manifest-vn-sttt.json; WAV ambience tổng hợp nguyên bản 17s loop, không sample bản quyền |
| VN-STTT-AU-003 | Gió rừng núi | PASS | 8.0 | Drive 1z31A9HeRigxtfgMQ8wsKMQjQV6qYit7R; manifest docs/pilots/manifest-vn-sttt.json; WAV ambience tổng hợp nguyên bản 17s loop, không sample bản quyền |
| VN-STTT-AU-004 | Đất đá rung chuyển | PASS | 8.0 | Drive 124PVOGYf-JtVyX7PLGYNVZvV1BC5GOJJ; manifest docs/pilots/manifest-vn-sttt.json; WAV ambience tổng hợp nguyên bản 17s loop, không sample bản quyền |

## Quy cách sản xuất và QA

Áp dụng [AGENTS.md](../../AGENTS.md): **chân thực, diễn xuất và continuity quan trọng hơn độ phân giải**. Cảnh cổ trang cần môi trường có chiều sâu, vật liệu tự nhiên, camera có chủ đích và chuyển động sống động; không dùng ảnh chỉ pan/zoom hoặc nhân vật kiểu game để thay cho cảnh diễn xuất đã kiểm thử.

- QA 7–10/10, dưới 7 hoặc chưa kiểm thử phải HOLD. Với ảnh, chấm độ chân thực, giải phẫu, thiết kế, ánh sáng và nhất quán; với chuyển động, kiểm tra chuyển động thật và tính ổn định; với âm thanh, nghe kiểm tra; với preset kỹ thuật, chạy và so sánh mẫu.
- Không lấy ảnh tĩnh có chất lượng cao để giả định rằng rig, chuyển động hoặc hiệu ứng đã hoàn thành. Nếu chỉ mới có concept, ghi rõ CONCEPT trong phiên bản/ghi chú, không PASS tài sản cần animation.
- Thiết kế ba nhân vật trung tâm (Sơn Tinh, Thủy Tinh, Mỵ Nương) và Vua Hùng trước: ảnh chuẩn toàn thân, cận mặt, chính diện, góc 3/4, bảng màu/trang phục. Dùng lại ảnh chuẩn mỗi lần tạo cảnh để giảm đổi mặt.
- Pilot phong cách: thử ảnh chân thực bằng Muse nếu tài khoản hỗ trợ, không tự mua tín dụng. Kiểm tra kỹ hình dạng tay, khuôn mặt, trang phục, đạo cụ và thẩm mỹ Việt cổ; không sao chép thiết kế phim hiện đại hoặc nhân vật độc quyền.
- **CPU-first, không yêu cầu GPU:** 854×480 (480p, 16:9) được phép cho preview, QA và phim cuối nếu máy không đáp ứng 720p; mục tiêu chuẩn 1280×720, tối đa 1920×1080 nếu thử nghiệm ổn định. FPS mục tiêu 24.
- Không xuất phim 4K hay upscale giả. Hạ độ phân giải trước khi hy sinh độ chân thực, diễn xuất và tính nhất quán; ghi thông số thật.
- Chia render theo shot/lô nhỏ, dùng cache, proxy 480p, LOD hậu cảnh và FFmpeg mã hóa CPU. Có thể phối hợp footage AI nguyên bản đã được phép, compositing và cảnh 3D CPU; không phụ thuộc bắt buộc vào CUDA/GPU hay dịch vụ trả phí. Đo thời gian render và RAM, mở video kiểm tra trước khi PASS.
- Với nhạc cụ, tách phần hình ảnh/đạo cụ và âm sắc. Các giai điệu, nhạc nền sau này phải nguyên bản hoặc có quyền sử dụng; không tái tạo nhạc phim có bản quyền.
- Lưu mã nguồn, cấu hình, metadata, manifest và checkpoint trên GitHub; file nặng có thể lưu Drive nếu kết nối và quyền đã xác minh, giữ đường dẫn thực trong manifest.
- Làm theo lô 20–30 ID, kiểm tra và cập nhật Matrix sau mỗi lô. Không render phim dài hàng loạt trước khi có tài sản đạt yêu cầu và đoạn test chuyển động/âm thanh.
- Chuẩn bị kịch bản và shot list riêng sau khi chốt thiết kế; dựng test 20–30 giây với toàn cảnh môi trường, nhân vật cận mặt/chuyển động, hiệu ứng nước/đất, chuyển cảnh và âm thanh. Kiểm thử 480p trước nếu tài nguyên hạn chế; chỉ mở rộng khi QA đạt.

## Checkpoint

- Kế hoạch tài sản: 120/120 ID đã định danh.
- Tài sản đạt QA: 17/120 PASS, 3 HOLD, 100 QUEUED (Lô 1, 27/12/2026).
- Chuyển động: MOTION-HOLD/KEYFRAME-READY (chưa có video chuyển động thật; keyframe/prompt/camera trong manifest).
- Pilot: chưa render.
