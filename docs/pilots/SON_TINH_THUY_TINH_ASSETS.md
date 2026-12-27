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

**Trạng thái:** Lô 1 (27/12/2026) CH-001..014 + CO-001..006: 17 PASS, 3 HOLD (CH-012/013/014 sai số đặc điểm thần thoại), còn lại 100 QUEUED. Media trên Drive `youtube-phimtruong/vn-sttt`, manifest `docs/pilots/manifest-vn-sttt.json`, checkpoint `docs/checkpoints/vn-sttt-batch-01.md`. Chuyển động: MOTION-HOLD/KEYFRAME-READY.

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
| VN-STTT-CH-012 | Voi chín ngà (thần thoại) | HOLD | 6.8 | Drive vn-sttt/VN-STTT-CH-012.jpg; manifest docs/pilots/manifest-vn-sttt.json; SAI SỐ NGÀ: chỉ 7 ngà (3+1+3) thay vì 9, đã tạo lại 1 lần vẫn sai. Cần inpaint thêm 1 ngà mỗi bên hoặc lượt tạo mới ngoài quota lô. |
| VN-STTT-CH-013 | Gà chín cựa (thần thoại) | HOLD | 6.8 | Drive vn-sttt/VN-STTT-CH-013.jpg; manifest docs/pilots/manifest-vn-sttt.json; SAI SỐ CỰA: các view đếm 8/12/11 thay vì 9 (5+4), cựa chĩa ngang, đã tạo lại 1 lần vẫn sai. |
| VN-STTT-CH-014 | Ngựa chín hồng mao (thần thoại) | HOLD | 7.5 | Drive vn-sttt/VN-STTT-CH-014.jpg; manifest docs/pilots/manifest-vn-sttt.json; SAI SỐ LỌN BỜM: đếm 6-7 lọn thay vì 9 dù tổng 7.5, đã tạo lại 1 lần vẫn sai. |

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
| VN-STTT-PR-015 | Lồng đèn dầu | QUEUED | — | — |
| VN-STTT-PR-016 | Thuyền độc mộc | QUEUED | — | — |
| VN-STTT-PR-017 | Mái chèo | QUEUED | — | — |
| VN-STTT-PR-018 | Giỏ tre | QUEUED | — | — |
| VN-STTT-PR-019 | Gùi và dây thừng | QUEUED | — | — |
| VN-STTT-PR-020 | Cổng gỗ phòng thủ | QUEUED | — | — |

### Bối cảnh và môi trường (16)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-EN-001 | Văn Lang – toàn cảnh thung lũng | QUEUED | — | — |
| VN-STTT-EN-002 | Cổng thành gỗ | QUEUED | — | — |
| VN-STTT-EN-003 | Sân cung đình Vua Hùng | QUEUED | — | — |
| VN-STTT-EN-004 | Đại điện kén rể | QUEUED | — | — |
| VN-STTT-EN-005 | Gian nghỉ Mỵ Nương | QUEUED | — | — |
| VN-STTT-EN-006 | Sân lễ cưới | QUEUED | — | — |
| VN-STTT-EN-007 | Bến sông | QUEUED | — | — |
| VN-STTT-EN-008 | Làng nhà sàn | QUEUED | — | — |
| VN-STTT-EN-009 | Ruộng ven sông | QUEUED | — | — |
| VN-STTT-EN-010 | Rừng cổ | QUEUED | — | — |
| VN-STTT-EN-011 | Hang đá thần núi | QUEUED | — | — |
| VN-STTT-EN-012 | Đỉnh núi Tản Viên hư cấu | QUEUED | — | — |
| VN-STTT-EN-013 | Thủy cung thần thoại | QUEUED | — | — |
| VN-STTT-EN-014 | Mặt sông trước giông | QUEUED | — | — |
| VN-STTT-EN-015 | Thung lũng ngập lụt | QUEUED | — | — |
| VN-STTT-EN-016 | Thành trì trên núi giữa đại hồng thủy | QUEUED | — | — |

### Nhạc cụ (hình ảnh và âm sắc) (10)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-MI-001 | Trống đồng | QUEUED | — | — |
| VN-STTT-MI-002 | Trống da | QUEUED | — | — |
| VN-STTT-MI-003 | Cồng | QUEUED | — | — |
| VN-STTT-MI-004 | Chiêng | QUEUED | — | — |
| VN-STTT-MI-005 | Chuông đồng | QUEUED | — | — |
| VN-STTT-MI-006 | Mõ gỗ | QUEUED | — | — |
| VN-STTT-MI-007 | Phách gỗ | QUEUED | — | — |
| VN-STTT-MI-008 | Sáo tre | QUEUED | — | — |
| VN-STTT-MI-009 | Đàn môi | QUEUED | — | — |
| VN-STTT-MI-010 | Bộ gõ đá | QUEUED | — | — |

### Chuyển động và biểu cảm (16)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-MO-001 | Đi bộ trang nghiêm | QUEUED | — | — |
| VN-STTT-MO-002 | Chạy qua địa hình núi | QUEUED | — | — |
| VN-STTT-MO-003 | Chạy trên đường làng | QUEUED | — | — |
| VN-STTT-MO-004 | Cúi chào hành lễ | QUEUED | — | — |
| VN-STTT-MO-005 | Nói chuyện cận mặt | QUEUED | — | — |
| VN-STTT-MO-006 | Ngạc nhiên và sợ hãi | QUEUED | — | — |
| VN-STTT-MO-007 | Giận dữ | QUEUED | — | — |
| VN-STTT-MO-008 | Mỉm cười nhẹ | QUEUED | — | — |
| VN-STTT-MO-009 | Ra hiệu bằng tay | QUEUED | — | — |
| VN-STTT-MO-010 | Rút quyền trượng | QUEUED | — | — |
| VN-STTT-MO-011 | Triệu hồi đất đá (diễn xuất) | QUEUED | — | — |
| VN-STTT-MO-012 | Triệu hồi nước (diễn xuất) | QUEUED | — | — |
| VN-STTT-MO-013 | Né đòn và phản ứng phòng thủ | QUEUED | — | — |
| VN-STTT-MO-014 | Di chuyển qua nước nông | QUEUED | — | — |
| VN-STTT-MO-015 | Cưỡi ngựa thần thoại | QUEUED | — | — |
| VN-STTT-MO-016 | Bảo vệ dân làng và dìu người | QUEUED | — | — |

### Hiệu ứng hình ảnh (20)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-FX-001 | Mây giông kéo đến | QUEUED | — | — |
| VN-STTT-FX-002 | Sét trên bầu trời | QUEUED | — | — |
| VN-STTT-FX-003 | Mưa nhẹ | QUEUED | — | — |
| VN-STTT-FX-004 | Mưa xối xả | QUEUED | — | — |
| VN-STTT-FX-005 | Sương núi | QUEUED | — | — |
| VN-STTT-FX-006 | Gió cuốn lá | QUEUED | — | — |
| VN-STTT-FX-007 | Sóng sông dâng | QUEUED | — | — |
| VN-STTT-FX-008 | Nước cuộn xoáy | QUEUED | — | — |
| VN-STTT-FX-009 | Bọt và tia nước | QUEUED | — | — |
| VN-STTT-FX-010 | Sóng lớn đập bờ | QUEUED | — | — |
| VN-STTT-FX-011 | Nước tràn qua làng (mô phỏng) | QUEUED | — | — |
| VN-STTT-FX-012 | Dòng nước chảy quanh thành | QUEUED | — | — |
| VN-STTT-FX-013 | Bụi đất | QUEUED | — | — |
| VN-STTT-FX-014 | Đá vụn lăn | QUEUED | — | — |
| VN-STTT-FX-015 | Đất đá trồi lên | QUEUED | — | — |
| VN-STTT-FX-016 | Núi nâng cao (hiệu ứng thần thoại) | QUEUED | — | — |
| VN-STTT-FX-017 | Ánh sáng thần lực Sơn Tinh | QUEUED | — | — |
| VN-STTT-FX-018 | Ánh sáng thần lực Thủy Tinh | QUEUED | — | — |
| VN-STTT-FX-019 | Va chạm thần lực núi–nước | QUEUED | — | — |
| VN-STTT-FX-020 | Mây tan và ánh bình minh sau lũ | QUEUED | — | — |

### Camera và ánh sáng (8)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-CL-001 | Toàn cảnh thung lũng, ánh sáng bình minh | QUEUED | — | — |
| VN-STTT-CL-002 | Máy quay dolly cung đình | QUEUED | — | — |
| VN-STTT-CL-003 | Cận cảnh đối thoại, ánh sáng dịu | QUEUED | — | — |
| VN-STTT-CL-004 | Góc thấp nhân vật thần thoại | QUEUED | — | — |
| VN-STTT-CL-005 | Tracking chuyển động qua rừng | QUEUED | — | — |
| VN-STTT-CL-006 | Toàn cảnh đại chiến, ánh sáng giông | QUEUED | — | — |
| VN-STTT-CL-007 | Cận cảnh kỳ ảo, rim light | QUEUED | — | — |
| VN-STTT-CL-008 | Toàn cảnh kết thúc, ánh sáng hoàng hôn | QUEUED | — | — |

### Âm thanh môi trường và SFX (4)

| ID | Tài sản | Trạng thái | QA | Bằng chứng |
|---|---|---|---|---|
| VN-STTT-AU-001 | Mưa và sấm xa | QUEUED | — | — |
| VN-STTT-AU-002 | Sóng nước và dòng lũ | QUEUED | — | — |
| VN-STTT-AU-003 | Gió rừng núi | QUEUED | — | — |
| VN-STTT-AU-004 | Đất đá rung chuyển | QUEUED | — | — |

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
