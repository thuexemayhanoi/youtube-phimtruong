# youtube-phimtruong

Kho tài sản và đạo cụ cho 4 phim trường AI, phục vụ sản xuất phim YouTube nguyên bản. V1 800 tài sản đã hoàn thành; từ 2026-12-28 mở rộng lên **8.000 tài sản** (mỗi phim trường +1.800, tổng 2.000/phim trường) theo [kế hoạch mở rộng](docs/EXPANSION_8000.md). Pilot VN 120 ID giữ riêng.

**Hướng dẫn bắt buộc cho agent:** [AGENTS.md](AGENTS.md).

## Phim trường và mục tiêu V1

| Mã | Phim trường | Phong cách chủ lực | Mục tiêu |
|---|---|---|---:|
| US | 🇺🇸 Mỹ | Khoa học viễn tưởng, hành động, siêu anh hùng nguyên bản | 200 |
| CN | 🇨🇳 Trung Quốc | Kiếm hiệp, tiên hiệp, cổ trang | 200 |
| KR | 🇰🇷 Hàn Quốc | Tâm lý, tình cảm, kinh dị | 200 |
| UK | 🇬🇧 Anh | Lịch sử, trinh thám, tài liệu điện ảnh | 200 |
| | **Tổng V1** | | **800** |

## Chủ đề điện ảnh chủ lực (đã chốt)

Mỗi phim trường phát triển một vũ trụ nguyên bản, ưu tiên tài sản phục vụ các kịch bản sau:

| Mã | Vũ trụ | Hướng nội dung |
|---|---|---|
| US | **Kỷ nguyên hậu Trái Đất** | Khai phá hành tinh, nền văn minh ngoài hành tinh, thành phố tương lai, robot và bí ẩn vũ trụ. |
| CN | **Thiên Hạ Kỳ Đàm** | Giang hồ và môn phái hư cấu, kiếm hiệp, bí cảnh, thần thú và hành trình tu luyện. |
| KR | **Thành phố lúc nửa đêm** | Kinh dị đô thị, chung cư bí ẩn, tình yêu, tâm lý và hiện tượng siêu nhiên. |
| UK | **Hồ sơ London bí ẩn** | Trinh thám, lâu đài cổ, vụ án hư cấu, kho báu thất lạc và bí mật thời Victoria. |

### Định hướng thử nghiệm sau V1

- Dự kiến 10 phim dài 8–12 phút cho mỗi vũ trụ (40 phim tổng cộng).
- Ưu tiên kịch bản nguyên bản, nhiều bối cảnh và nhân vật tái sử dụng từ 800 tài sản V1.
- Chỉ mở rộng lên nhiều tập khi có dữ liệu đánh giá chất lượng và tín hiệu khán giả. Chưa sản xuất hoặc render hàng loạt ở giai đoạn chốt chủ đề.

## Pilot điện ảnh Việt Nam – Sơn Tinh – Thủy Tinh

Phim thử nghiệm **45 phút**, phong cách phim chưởng/sử thi Việt Nam chân thực. Ưu tiên xây tài sản trước: **120 ID kế hoạch** (nhân vật, trang phục, đạo cụ, bối cảnh, nhạc cụ, chuyển động, VFX, camera/ánh sáng, âm thanh). QA mục tiêu 7–10/10.

- [Asset Bible và Master Matrix riêng của pilot](docs/pilots/SON_TINH_THUY_TINH_ASSETS.md).
- Dùng chung engine; đây là bộ pilot riêng, không làm thay đổi mục tiêu 800 tài sản của bốn phim trường chính. Không đếm trùng khi dùng lại tài sản.
- Ưu tiên thẩm mỹ điện ảnh người thật/CGI chân thực: môi trường có chiều sâu, vật liệu tự nhiên, diễn xuất nhất quán, camera, ánh sáng và VFX sống động. Thử ảnh/footage bằng công cụ AI nếu có quyền và hạn mức đã duyệt; phải kiểm thử chuyển động và âm thanh riêng.
- Chưa tạo tài sản hoặc render phim 45 phút.

## Master Matrix tài sản

**Motion V6** · [Hướng dẫn](motion_v6/README.md) · [Kiểm tra hình và tiếng](motion_v6/QA-REPORT.md) · [Checkpoint](docs/checkpoints/motion-v6.md).

**V5, kịch bản ra phim** · [Phim thử 15 giây](motion_v5/evidence/V5-HungDao-15s.mp4) · [So sánh V4 và V5](motion_v5/evidence/V4-vs-V5.mp4) · [Hướng dẫn chạy](motion_v5/README.md) · [Chấm điểm](motion_v5/QA-REPORT.md). Một lệnh, chạy trên CPU, không dịch vụ trả phí.

**V2 độc lập** · [Động cơ diễn xuất](motion_v2/README.md) · [Master Matrix V2](motion_v2/Matrix.md) · [Checkpoint](docs/checkpoints/motion-v2.md). Mục tiêu riêng 100 sinh hoạt, 150 chiến đấu, 100 giao tiếp, 80 nét mặt, 70 đặc biệt. Không cộng các mục này vào 800 hoặc 120 ID bên dưới.

Phân bổ V1 cho mỗi phim trường (đã hoàn thành 800).

| Nhóm tài sản | Mỗi phim trường | Tổng 4 phim trường |
|---|---:|---:|
| Nhân vật | 30 | 120 |
| Trang phục, phụ kiện | 30 | 120 |
| Bối cảnh, môi trường | 30 | 120 |
| Đạo cụ, phương tiện | 40 | 160 |
| Chuyển động, diễn xuất, biểu cảm | 40 | 160 |
| Camera, ánh sáng, hiệu ứng hình ảnh | 20 | 80 |
| Hiệu ứng âm thanh, ambience | 10 | 40 |
| **Tổng** | **200** | **800** |

## Tiêu chuẩn QA: 7–10/10

- **PASS:** 7/10 trở lên; ưu tiên 8–9/10, hướng tới 10/10 khi phù hợp.
- **HOLD:** dưới 7/10, lỗi kỹ thuật hoặc chưa đủ bằng chứng kiểm thử; sửa và kiểm lại trước khi công nhận.
- Tài sản hình ảnh/3D: kiểm tra hình dáng, vật liệu, ánh sáng, tỷ lệ, phong cách và khả năng render.
- Nhân vật/chuyển động: kiểm tra rig (nếu có), biến dạng, tính nhất quán, biểu cảm và chuyển động trong cảnh mẫu.
- Camera/ánh sáng/VFX: kiểm tra chức năng, bố cục, tính ổn định và khả năng áp dụng lại.
- Âm thanh: nghe kiểm tra nội dung, mức âm, nhiễu và lỗi lặp; dùng âm thanh nguyên bản hoặc có quyền sử dụng.
- Mỗi tài sản phải có mã ID duy nhất, đường dẫn, loại, phim trường, phiên bản, điểm QA và bằng chứng kiểm thử phù hợp. Không tính bản sao, placeholder hoặc mô tả chưa có tài sản thực.

## Quy chuẩn kỹ thuật (CPU-first)

- Môi trường render hiện không có GPU. Không bắt buộc CUDA/GPU, không dùng cấu hình 4K.
- **480p (854×480, 16:9):** preview/QA hoặc bản phim hoàn chỉnh nếu máy không đáp ứng 720p; ưu tiên chất lượng hình ảnh và chuyển động hơn độ phân giải.
- **720p (1280×720, 16:9):** mục tiêu mặc định khi CPU/RAM/thời gian đáp ứng.
- **1080p (1920×1080, 16:9):** mức tối đa, chỉ dùng khi đã kiểm thử ổn định. FPS mục tiêu 24; không upscale giả.
- Render theo cảnh/lô nhỏ, dùng cache/proxy và mã hóa FFmpeg bằng CPU. Không tự mua GPU hoặc dịch vụ trả phí.

## Quy trình sản xuất

1. Xây engine và chuẩn metadata dùng chung; mỗi phim trường có thư viện riêng.
2. Tạo Master Matrix với 800 ID trước khi sản xuất. Trạng thái: QUEUED / IN_PROGRESS / PASS / HOLD.
3. Làm theo lô 20–30 tài sản; tránh trùng ID và tránh làm lại tài sản đã PASS.
4. Kiểm thử thực tế từng tài sản, lưu preview hoặc bằng chứng QA, cập nhật Matrix và checkpoint sau mỗi lô.
5. Commit theo lô, không công nhận hoàn thành dựa trên số file hoặc điểm tự chấm không có bằng chứng.
6. Hoàn thành đủ 800 tài sản PASS trước khi đề xuất mở rộng V2. Chưa mặc định render phim dài hàng loạt.

Giữ nguyên sáng tạo riêng của từng phim trường; không sao chép nhân vật, thiết kế, cảnh phim hay tài sản có bản quyền. Không tự mua API, tín dụng hoặc dịch vụ trả phí khi chưa được chủ repo duyệt.

**Tiến độ ban đầu:** Đây là mục tiêu và tiêu chuẩn V1, chưa xác nhận tài sản thực tế đã được tạo.

## Agent Skills chuyên ngành điện ảnh
- 64 skill thuộc 8 bộ phận và 8 bộ định tuyến; [danh mục](docs/SKILL_REGISTRY.md), [tổ chức](docs/STUDIO_ORGANIZATION.md), [QA hợp đồng](qa/SKILL_CONTRACT_MATRIX.csv), [audit nguồn](docs/skill-research/PINNED_SOURCE_AUDIT.md).
- Không cần cài plugin; đọc AGENTS.md. QA contract offline, riêng media test CPU nhỏ; không render hàng loạt hoặc thay đổi tài sản sẵn có.

## Master Matrix mở rộng 8.000 (2026-12-28)

Mỗi phim trường thêm đúng 1.800 ID nối tiếp số V1, tổng 2.000/phim trường, 8.000 toàn hệ; pilot Sơn Tinh – Thủy Tinh 120 ID giữ riêng.

| Nhóm | Thêm mỗi phim trường | Dải ID |
|---|---:|---|
| Nhân vật (CH) | 260 | CH-031..290 |
| Trang phục/phụ kiện (CO) | 260 | CO-031..290 |
| Bối cảnh (EN) | 260 | EN-031..290 |
| Đạo cụ/phương tiện (PR) | 340 | PR-041..380 |
| Chuyển động/diễn xuất (MO) | 340 | MO-041..380 |
| Hiệu ứng hình ảnh (FX) | 160 | FX-021..180 |
| Camera/ánh sáng (CL) | 80 | CL-001..080 |
| Âm thanh/ambience (AU) | 100 | AU-011..110 |
| **Tổng thêm** | **1.800** | |

Tài sản mới lưu trực tiếp `assets/<studio>/` trên GitHub (WebP 1280×720, alpha nén, audio ngắn), không Google Drive. Chi tiết: [docs/EXPANSION_8000.md](docs/EXPANSION_8000.md).
