# AGENTS.md — Hướng dẫn sản xuất phim trường AI

## 1. Phạm vi và mục tiêu
- Đọc README.md, Asset Bible/Master Matrix và checkpoint mới nhất trước khi làm. Tiếp tục từ ID chưa đạt; không khởi động lại, không làm trùng tài sản.
- Mục tiêu hiện tại (cập nhật 2026-12-28, chủ repo duyệt): mở rộng từ 800 V1 lên **8.000 tài sản** — US/CN/KR/UK mỗi phim trường thêm đúng 1.800 ID (tổng 2.000/phim trường); QA 7–10/10. Kế hoạch: `docs/EXPANSION_8000.md`. Pilot Việt Nam **Sơn Tinh – Thủy Tinh, 45 phút**, có 120 ID riêng theo `docs/pilots/SON_TINH_THUY_TINH_ASSETS.md`, không tính trùng vào 800.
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
- Làm theo lô 20–30 ID; kiểm tra và cập nhật Matrix/checkpoint sau mỗi lô. Giữ nguyên PASS đã có, commit theo lô, không phân loại tài sản chưa có thành PASS. Không triển khai render hàng loạt phim dài; mở rộng 8.000 đã được chủ repo duyệt 2026-12-28 theo `docs/EXPANSION_8000.md`.
- Lưu mã nguồn, metadata, cấu hình, QA và checkpoint trên repo. **Tài sản mở rộng mới lưu trực tiếp `assets/<studio>/` trên GitHub, không lưu Google Drive** (tối ưu WebP 1280×720/alpha nén/audio ngắn). Media V1 cũ giữ nguyên. Không tự mua thêm quota.

## 5. Nguyên tắc báo cáo
- Nêu rõ kết quả thực tế, PASS/HOLD, phần còn thiếu, cấu hình render và lỗi cần sửa. Không báo cáo đã render, đã tạo đủ tài sản hay đạt điểm nếu chưa kiểm tra.

## 6. Phân công Muse — tạo ảnh, chuyển động và tài sản điện ảnh
- Khi Muse có quyền truy cập và chức năng phù hợp, dùng Muse như một nguồn sản xuất asset/footage AI chân thực cho từng ID trong Master Matrix, đặc biệt pilot Sơn Tinh – Thủy Tinh. Không tự mặc định Muse hỗ trợ video, 3D, kết nối repo hoặc Drive; xác minh khả năng thực tế và quota trước. Nếu thiếu chức năng, đánh HOLD phần đó, không báo cáo giả.
- **Ảnh nhân vật:** ưu tiên character sheet nhất quán Sơn Tinh, Thủy Tinh, Mỵ Nương, Vua Hùng; ảnh chân dung, toàn thân, chính diện, nghiêng, góc 3/4, biểu cảm, trang phục và màu sắc. Dùng bộ ảnh chuẩn làm tham chiếu cho mọi shot tiếp theo.
- **Bối cảnh, đạo cụ:** tạo ảnh chân thực 16:9 của núi, sông, thành quách, thung lũng, làng cổ, cung điện, trang phục, nhạc cụ, vật thể và VFX; tạo góc nhìn/biến thể hữu ích cho hậu kỳ. Đạo cụ riêng có nền trung tính hoặc alpha nếu hỗ trợ; không gọi ảnh phẳng là mô hình 3D/rig.
- **Chuyển động:** nếu Muse hỗ trợ video, tạo shot nguyên bản ngắn theo khả năng thực tế (gợi ý 5–10 giây/shot), có khung đầu/cuối, hành động, ánh mắt, chuyển động cơ thể, camera, ánh sáng và hiệu ứng vật lý. Ưu tiên cảnh thật sự chuyển động (nhân vật, nước, mây, vải, gió), không dùng pan/zoom giả hoặc lặp clip để kéo dài phim.
- Mỗi yêu cầu tạo shot gồm mã asset/shot, ảnh chuẩn nhân vật hoặc cảnh trước (nếu hỗ trợ), bối cảnh, hành động cụ thể, cỡ cảnh/góc máy, ánh sáng, bố cục, thời lượng, tỷ lệ 16:9 và tiêu chuẩn photorealistic cinematic. Cấm thay đổi khuôn mặt, trang phục, số ngón tay, màu vật liệu và hướng di chuyển giữa các shot liên tục.
- **Thời lượng/FPS:** phim đích ở 24 FPS; 45 phút tương ứng 64.800 khung hình khi xuất. Không yêu cầu Muse tạo 64.800 ảnh riêng lẻ. Nếu tốc độ khung hình đầu ra khác, ghi FPS gốc và chuẩn hóa timeline bằng công cụ hậu kỳ; kiểm tra nhịp chuyển động, không chỉ đổi metadata hoặc nhân khung để giả chất lượng. Với ảnh tĩnh, FPS không áp dụng.
- **Độ phân giải:** ưu tiên 720p, chấp nhận 480p cho phim hoàn chỉnh khi tài nguyên hạn chế; tối đa 1080p, không yêu cầu 4K. Ảnh master có thể giữ chất lượng gốc phù hợp, tạo proxy nhẹ phục vụ render CPU.
- Lưu đầu ra thực (PNG/JPG, MP4 hoặc định dạng phù hợp), prompt/thông số, mã phiên bản, nguồn/quyền, thời lượng/FPS/độ phân giải thật (nếu là video), đường dẫn và điểm QA. Nếu có Drive và quyền đã xác minh, lưu media nặng tại Drive, repo giữ manifest/checkpoint để agent khác tiếp tục. Không commit video mẫu của bên thứ ba làm tài sản.
- Làm lô nhỏ, kiểm tra nhất quán và chuyển động trước khi tạo thêm. Ghép thử một đoạn 20–30 giây từ nhiều shot khác nhau, QA từng shot và continuity toàn đoạn; dưới 7/10 thì HOLD. Không tự mua quota, không phát sinh phí ngoài hạn mức đã duyệt.

## 7. Định tuyến Agent Skills điện ảnh (bổ sung 2026-12-27, gộp mục trùng 28/12)
- Claude, Codex và agent khác đi cùng một đường: chọn skill theo đầu ra trong registry, đọc `SKILL.md`, xem trạng thái QA. Skill hoặc công cụ HOLD chỉ dùng để sửa và thử lại.
- Hệ thống 64 skill tự viết độc lập tại `skills/<department>/<skill>/SKILL.md`, dùng chung cho Claude/Codex/agent đọc repo. Danh mục: `docs/SKILL_REGISTRY.md`; tổ chức: `docs/STUDIO_ORGANIZATION.md`; QA: `qa/SKILL_MATRIX.csv (8 skill bộ phận) và qa/SKILL_MATRIX_64.csv (64 skill chi tiết)`; license nguồn: `docs/THIRD_PARTY_LICENSES.md`; tiến độ: `docs/PROGRESS.md`.
- Định tuyến theo bộ phận: producer (kế hoạch/quota/checkpoint/QA gate), screenwriter (kịch bản 45p), director (breakdown/shot/blocking), cinematographer (camera/ánh sáng), production-designer (nhân vật/trang phục/đạo cụ/bối cảnh/alpha), vfx-supervisor (keyframe/motion package/compositing), post-production (dựng/âm thanh/màu/SRT/xuất bản), distribution (SEO/thumbnail/lịch đăng chờ duyệt).
- Trước khi làm một đầu việc, đọc SKILL.md của bộ phận tương ứng và áp QA gate của skill đó (PASS ≥7/10, dưới 7 sửa hoặc HOLD, không PASS không bằng chứng).
- Không sao chép nội dung kho proprietary/không rõ phép; không chạy code/cài dependency nguồn khi chưa audit + pin commit; không mua API/tín dụng; không tự đăng nội dung khi chưa được duyệt.

## 8. QA thực thi và bảo toàn thư viện (bổ sung sau hội tụ)
- 64 skill hiện có ở skills/<department>/<skill>/SKILL.md, 8 router ở skills/<department>/SKILL.md. Các QA_CONTRACT.md là hướng dẫn/bài test hỗ trợ, **không tính thêm skill**. Không cài thêm bản trùng, không ghi đè native skills.
- Mỗi skill chi tiết có fixture; đọc QA_CONTRACT.md, chạy python scripts/skill_qa.py --skill department--skill-name. Có thể kiểm handoff JSON bằng --input path/to/handoff.json. Toàn bộ chạy offline; --media chỉ test chart CPU 2 giây và audio silence, không render phim hàng loạt.
- Đọc qa/SKILL_CONTRACT_MATRIX.csv (64 skill; QA hợp đồng 8/10 với đối chứng lỗi) và qa/evidence/skill-qa.json, không đánh đồng với QA hình/chuyển động/nghe. Bảo lưu qa/SKILL_MATRIX.csv và qa/SKILL_MATRIX_64.csv cho checkpoint trước.
- Phạm vi 800 ID V1 = bốn phim trường ×200, pilot VN-STTT có 120 ID RIÊNG, không cộng/gộp vào 800. Asset PASS tĩnh, 2 ID CH-012/014 HOLD và keyframe/animatic không phải real motion PASS.
- [Audit 10 nguồn ghim commit](docs/skill-research/PINNED_SOURCE_AUDIT.md) xác định license và dependencies; không chạy installer hay script không tin cậy, không mua dịch vụ, không tự đăng YouTube.

## 9. Công cụ chạy thật (bổ sung 27/12/2026)
- 40 skill có thêm `TOOL.md` và `scripts/`: đọc `SKILL.md` để biết làm gì, đọc `TOOL.md` khi cần tạo hoặc đo đầu ra thật. Danh sách và trạng thái: cuối `docs/SKILL_REGISTRY.md`. Công cụ HOLD chỉ dùng thử, không lấy kết quả làm PASS.
- Chạy từ gốc repo. Mã thoát: 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Dùng nhiều nhất: `asset_audit.py`, `shot_check.py`, `film_qa.py`, `gate.py`.
- **Trước khi nhận việc:** `git fetch`, rồi `python3 skills/producer/checkpoint-manifest/scripts/checkpoint.py claim --agent <tên> --batch <lô> --ids <ID…>` và push `qa/BOARD.json`. Ngày 27/12 hai phiên đã làm trùng cả lô skill vì thiếu bước này.
- Sửa công cụ: `python3 qa/prepare_media.py -h` để dựng thư mục media thử từ `assets/`, rồi chạy `qa/run_tool_tests.py --media <thư mục>`. Không sửa `skills/_vendor/`. Phần dùng chung ở `skills/_shared/studio.py`.

## 10. Mở rộng 8.000 tài sản (2026-12-28)
- Thêm đúng 7.200 ID: US/CN/KR/UK mỗi studio +1.800; pilot VN-STTT 120 ID giữ riêng, không tính vào 8.000.
- Hệ ID nối tiếp số V1, chống trùng: CH-031..290, CO-031..290, EN-031..290, PR-041..380, MO-041..380, FX-021..180, CL-001..080, AU-011..110 (tiền tố studio tương ứng).
- Phân bổ mỗi studio: CH 260, CO 260, EN 260, PR 340, MO 340, FX 160, CL 80, AU 100 = 1.800.
- Manifest kế hoạch: `docs/studios/manifest-<studio>-expansion.json` (7.200 tên nguyên bản, kiểm tra tự động 0 trùng ID/tên với 800 V1).
- Sản xuất lô 20–30, QA ảnh tĩnh riêng với QA chuyển động; keyframe không phải real-motion PASS (MOTION-HOLD/KEYFRAME-READY). QA ≥7, ưu tiên 8–9, dưới 7 sửa 1 lần hoặc HOLD.
- File thực tài sản mới vào `assets/<studio>/` trên GitHub kèm manifest + bằng chứng QA, commit/push sau mỗi lô đạt QA; đồng bộ trước push, không force-push. Không lưu tài sản mới trên Google Drive. Không mua API/credit, không render phim dài hàng loạt.
- Trước khi nhận lô: claim `qa/BOARD.json` theo mục 9 để tránh trùng phiên.

## 11. Pilot photoreal V3 trên nhánh upgrade-photoreal-cinematic-v3

Đọc docs/v3/CHECKPOINT.json, MASTER_MATRIX.csv, QA_REPORT.csv và RENDER_GUIDE.md trước khi tiếp tục, nếu đã có. Nhánh thử kế thừa V2.1. Giữ nguyên V1/V2, phân biệt ảnh gốc, mô hình diễn xuất, điểm kỹ thuật và duyệt sản xuất. Ưu tiên sửa diễn viên, xem lại MP4 theo shot và ghi bằng chứng trước/sau. Không chuyển HOLD thành PASS chỉ bằng chỉ số tự động. Không can thiệp lô Muse, mua credit, merge main hay dựng bản 45 phút.

## 12. Motion V5: kịch bản ra phim (bổ sung 29/12/2026, nhánh upgrade-motion-v5-neural-cinematic)
- **Ưu tiên công nghệ nội bộ (chủ repo yêu cầu 29/12/2026):** phát triển công nghệ nội bộ, mã nguồn mở và tài sản tái sử dụng. Không mặc định đề xuất API video trả phí, thuê GPU hoặc mua credit. Tận dụng tài nguyên và các gói AI hiện có. Khi gặp giới hạn kỹ thuật, tự nghiên cứu giải pháp thay thế và thử thật trước khi đề xuất phát sinh chi phí.
- Một lệnh: `python3 studio.py --script <kịch bản .txt/.json/.xlsx> --auto`. Hướng dẫn ở `motion_v5/README.md`, điểm và lỗi còn lại ở `motion_v5/QA-REPORT.md`, giấy phép ở `motion_v5/SOURCES.md`. Đọc cả ba trước khi sửa engine.
- Khẩu hình tiếng Việt, cận mặt, nửa người và cảnh đi từ phía sau: dùng V5, không tự viết lại và không quay về mô hình 3D của V2–V4. V4 vẫn là nguồn dáng đi người thật cho V5; V1–V4 giữ nguyên.
- Thêm diễn viên bằng `motion_v5/cast/add_actor.py` từ ảnh đã có. Ảnh tốt nhất là góc ba phần tư, sáng một bên, thấy rõ mặt; không quay mặt quá 6 độ về phía máy hoặc 18 độ ra xa so với ảnh gốc, quá mức đó râu và má bị nhân đôi.
- Cảnh quay lưng bước đi cần ảnh nhìn từ sau lưng của đúng diễn viên (`cast/make_back.py`); engine cắt ảnh đó thành áo và đầu cho người đang bước. Bảng nhân vật mới nên có sẵn góc này: toàn thân từ đỉnh đầu tới giày, đứng thẳng, hai tay buông, cùng trang phục và khăn mũ với ảnh cận.
- Máy 8 GB chỉ chạy được **một** việc nặng mỗi lúc. Vẽ cảnh đi mà có việc khác chen vào sẽ bị hệ điều hành tắt.
- Trước khi báo đạt: mở phim xem từng cảnh, soi khung phóng to ở mắt, môi, râu, viền tóc, gấu áo, bàn chân, và cho một người hoặc agent không tham gia làm phim chấm độc lập. Số đo tự động chỉ báo lỗi kỹ thuật, không thay cho xem.
- Không chạy hàng loạt, không dựng phim dài khi chủ repo chưa duyệt.

## 13. Motion V6
- Lệnh V5 giữ nguyên. Đọc `motion_v6/README.md`, `motion_v6/QA-REPORT.md` và `motion_v6/SOURCES.md` khi dùng V6. Tách kết quả bản xem trước khỏi bản có FastWan.
- Duyệt chuyển động theo từng cảnh trong `motion_v5/LENH-V6-CHUYEN-DONG-QA8.md`. CI không chấm diễn xuất. Bảo lưu các lô mở rộng đã có trên main.
