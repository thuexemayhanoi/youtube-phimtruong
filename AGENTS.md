# AGENTS.md — Hướng dẫn sản xuất phim trường AI

## 1. Phạm vi và mục tiêu
- Đọc README.md, Asset Bible/Master Matrix và checkpoint mới nhất trước khi làm. Tiếp tục từ ID chưa đạt; không khởi động lại, không làm trùng tài sản.
- Giữ mục tiêu V1: 800 tài sản, 4 phim trường (US/CN/KR/UK), 200 mỗi phim trường; QA 7–10/10. Pilot Việt Nam **Sơn Tinh – Thủy Tinh, 45 phút**, có 120 ID riêng theo `docs/pilots/SON_TINH_THUY_TINH_ASSETS.md`, không tính trùng vào 800.
- Hiện ưu tiên xây tài sản và thử nghiệm engine, chưa tự render phim dài hàng loạt.

## 2. Chuẩn điện ảnh chân thực (Photorealistic Cinematic)
- Riêng pilot Việt Nam, đích đến là phim người thật/CGI chân thực, cổ trang sử thi Việt Nam, có chiều sâu không gian và cảm giác điện ảnh. Không mặc định phong cách hoạt hình, low-poly, nhân vật robot hoặc hình ảnh game.
- Tham chiếu thẩm mỹ: toàn cảnh thung lũng, núi đá, sông, nhà sàn, làng mạc và thành quách có chiều sâu; cảnh sinh hoạt, hành động, thiên tai có chuyển động và tương tác vật lý. Sáng tạo thiết kế/cảnh quay riêng; không chép lại cảnh phim, nhạc hay tài sản có bản quyền.
- Ưu tiên vật liệu tự nhiên (gỗ, tre, đất, đá, đồng, vải), tỷ lệ người/vật đúng, da và trang phục không bóng nhựa; ánh sáng và bóng đổ hợp lý, nhất quán màu sắc; bối cảnh Văn Lang là diễn giải nghệ thuật, không khẳng định chi tiết hư cấu là sự thật lịch sử.
- Xây bộ nhận diện nhân vật trước: mặt, chiều cao/tỷ lệ, tóc, phục trang, góc chính diện/3-4/nghiêng và mã phiên bản. Giữ nhận diện, trang phục, vị trí đạo cụ và hướng ánh sáng xuyên các shot liên tiếp.
- Chuyển động là tiêu chí bắt buộc đối với cảnh phim: ánh mắt, chớp mắt, biểu cảm, nói, tay/chân, quần áo, tóc, tiếp xúc mặt đất và vật thể; camera chuyển động có chủ đích. Không lấy ảnh tĩnh chỉ pan/zoom hoặc lặp clip làm bằng chứng hoàn thành cảnh diễn xuất.
- Đạo diễn bố cục: toàn cảnh giới thiệu địa điểm, trung cảnh hành động, cận cảnh cảm xúc; giữ trục nhìn, hướng di chuyển, nhịp cắt phù hợp. Dùng dolly/tracking/camera tĩnh tùy shot, không lạm dụng rung hay zoom.
- Nước, mưa, gió, khói, lửa, bụi, sương và đá có quy mô, hướng, độ sâu, ánh sáng, va chạm phù hợp; có thể dùng lớp VFX nhẹ, compositing và background plates để giảm tải CPU. Không hạ tiêu chuẩn chân thực chỉ để đạt độ phân giải cao.
- Âm thanh: thoại, âm nền môi trường, Foley/SFX đồng bộ chuyển động; nhạc nền nguyên bản hoặc nguồn hợp lệ theo quyền sử dụng, không tái tạo giai điệu/đoạn nhạc có bản quyền. Không dùng chất lượng ảnh để thay cho QA chuyển động/âm thanh.

## 3. Render CPU-first — 480p được phép
| Profile | Kích thước 16:9 | FPS | Mục đích |
|---|---|---:|---|
| LOW | 854×480 | 24 | Preview, QA và bản phim hoàn chỉnh nếu máy không chịu được 720p |
| STANDARD | 1280×720 | 24 | Mục tiêu mặc định khi CPU/RAM/thời gian cho phép |
| HIGH | 1920×1080 | 24 | Tùy chọn tối đa nếu đã kiểm thử ổn định |

- **Chất lượng điện ảnh và chuyển động > độ phân giải.** Được xuất 480p thật nếu 720p quá nặng; 480p đẹp, tự nhiên tốt hơn 4K giả. Không yêu cầu 4K, không upscale giả, không bắt buộc GPU/CUDA.
- Ưu tiên render theo shot, proxy 480p, cache, tái sử dụng cảnh và ánh sáng; LOD ở hậu cảnh, texture atlas, instancing, bake ánh sáng phù hợp, hạn chế mô phỏng vật lý nặng. Cân bằng chất lượng và thời gian, không làm hình ảnh trông như game vì tối ưu.
- Có thể kết hợp footage AI nguyên bản (nếu có quyền/hạn mức đã duyệt), cảnh 3D CPU, compositing và dựng hậu kỳ bằng FFmpeg. Không giả định AI video/GPU bên ngoài đang khả dụng; không tự mua API, credit, GPU hay dịch vụ trả phí. Không gửi ảnh cá nhân ra dịch vụ khi chưa được phép.
- Khi test, đo thời gian render/giây, RAM đỉnh và lỗi hình ảnh; chọn profile đáp ứng chất lượng và tài nguyên. Ghi độ phân giải thực, fps, thời gian và công cụ. Không báo cáo PASS nếu chưa mở video xem.

## 4. QA và checkpoint
- Mỗi ID có manifest: mã, phim trường, loại, phiên bản, nguồn/quyền, đường dẫn thực, chi phí, trạng thái, điểm và bằng chứng QA. Chỉ tính tài sản thực được kiểm thử. CONCEPT không đồng nghĩa tài sản animation hoàn chỉnh.
- Kiểm tra riêng các trục: chân thực/giải phẫu, vật liệu/bối cảnh, camera, ánh sáng, chuyển động/diễn xuất, VFX, nhất quán, âm thanh nếu có và khả năng chạy CPU. Mục tiêu từ 7/10, ưu tiên 8–9; lỗi nghiêm trọng (đổi mặt, lỗi tay/chân, nhấp nháy, trượt chân, sai continuity, mất âm thanh) hoặc trục áp dụng dưới 7 đều HOLD cho đến khi sửa và kiểm lại. Không tự gán điểm khi chưa có bằng chứng.
- Trước khi sản xuất phim 45 phút, dựng bản test nguyên bản 20–30 giây gồm vài shot: toàn cảnh môi trường, nhân vật chuyển động/cận mặt và hiệu ứng nước/đất; có chuyển cảnh, âm thanh, continuity. Kiểm thử 480p trước để xác minh pipeline nếu tài nguyên hạn chế, thử 720p khi khả thi; chỉ mở rộng sau QA.
- Làm theo lô 20–30 ID; kiểm tra và cập nhật Matrix/checkpoint sau mỗi lô. Giữ nguyên PASS đã có, commit theo lô, không phân loại tài sản chưa có thành PASS. Không tự mở rộng 8.000 tài sản hay triển khai render hàng loạt phim dài trước khi được duyệt.
- Lưu mã nguồn, metadata, cấu hình, QA và checkpoint trên repo; media nặng lưu Drive khi có quyền/kết nối, ghi đường dẫn thật trong manifest. Không tự mua thêm quota.

## 5. Nguyên tắc báo cáo
- Nêu rõ kết quả thực tế, PASS/HOLD, phần còn thiếu, cấu hình render và lỗi cần sửa. Không báo cáo đã render, đã tạo đủ tài sản hay đạt điểm nếu chưa kiểm tra.
