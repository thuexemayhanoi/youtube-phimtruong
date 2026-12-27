# Bàn giao pilot

Nhà sản xuất giữ bản tích hợp duy nhất và duyệt merge. Theo thứ tự trong [registry](SKILL_REGISTRY.md), biên kịch nhận thời lượng, đạo diễn nhận beat, quay phim và mỹ thuật làm song song theo shot, VFX nhận cả hai, hậu kỳ nhận frame tiếp xúc, phát hành nhận bản dựng đã duyệt hoặc chỉ lập nháp. Mỗi agent trả riêng khối JSON của mình và ghi chú. Không sửa chung manifest.

Sao chép qa/pilot.json thành plan.json ngoài vùng commit. Đây là đề xuất mới 26 giây, cắt thẳng ở frame 144 và 408, kết thúc trước 624. Không thay animatic 5 shot. Mốc toàn cục tính từ 0 ở 24 fps. ID rút gọn có tiền tố VN-STTT-. Hai giá trị hand ứng với trước/sau khi hạ trượng. Các mảng camera theo thứ tự shot.

Chạy `python3 qa/check.py plan.json` với Python 3.9+ từ gốc kho. Bộ kiểm tra chỉ dành cho bài tập này. Đổi cấu trúc cảnh cần cập nhật test riêng. Khi thay shot, kiểm lại các bộ phận sau. Chưa đủ quyền, bằng chứng media hoặc QA sáng tạo thì HOLD sản xuất dù kiểm tra hồ sơ thành công.

---

<!-- Bổ sung lớp 64 skill chi tiết 2026-12-27 -->

# STUDIO_ORGANIZATION — 8 bộ phận phim trường

| # | Bộ phận | Đầu vào chính | Đầu ra chính | Skill |
|---:|---|---|---|---:|
| 1 | Producer | Brief, quota, thư viện 800 | Kế hoạch, checkpoint, QA gate | 8 |
| 2 | Screenwriter | Truyền thuyết, premise | Kịch bản 45p, beat sheet | 8 |
| 3 | Director | Kịch bản | Shot list, blocking, animatic | 8 |
| 4 | Cinematographer | Shot list | Camera/lighting preset, plate spec | 8 |
| 5 | Production Designer | Nhân vật/bối cảnh | Identity sheet, trang phục, đạo cụ, alpha | 8 |
| 6 | VFX Supervisor | Keyframe/plate | Motion package, compositing spec | 8 |
| 7 | Post-production | Shot, audio | EDL, mix, màu, SRT, bản xuất | 8 |
| 8 | Distribution | Bản phim, metadata | SEO, thumbnail, lịch đăng chờ duyệt | 8 |

Nguyên tắc: một đầu mối tích hợp; mỗi agent một nhóm file tránh xung đột; checkpoint mỗi lô; CPU-first 480–720p (tối đa 1080p), 24fps; không render hàng loạt khi tích hợp skill; không mua API/tín dụng; chuyển động thật chưa có thì MOTION-HOLD/KEYFRAME-READY, không PASS bằng ảnh tĩnh.

## Gate bằng chứng theo 8 bộ phận
Producer khóa phạm vi và budget, Screenwriter khóa beat/scene, Director khóa shot/cut, Cinematographer khóa camera/ánh sáng, Production Designer khóa phiên bản asset, VFX Supervisor khóa layer/timing/motion test, Post-production khóa timeline/audio/SRT/encode, Distribution chuẩn bị gói phát hành. Lead hợp nhất đầu ra độc lập theo một Matrix và checkpoint, không chỉnh tài sản cùng lúc.

**Định tuyến thực thi:** mỗi skill hiện có QA_CONTRACT.md; chạy fixture tương ứng trước khi dùng và kiểm handoff JSON với --input khi phù hợp. [Matrix QA mới](../qa/SKILL_CONTRACT_MATRIX.csv) chỉ kiểm hợp đồng dữ liệu/logic; không kết luận phim đạt nghệ thuật. QA asset thực và quyền phát hành là các gate riêng.

## Cửa kiểm bằng công cụ (bổ sung 27/12/2026)

| Trước khi bàn giao | Chạy |
|---|---|
| Dàn cảnh | `beats_check.py`, `scene_check.py`, `legend_check.py` |
| Shot list | `shot_check.py`, `acting_check.py`, `continuity_check.py` |
| Lô ảnh tài sản | `image_qa.py`, `asset_audit.py`, `rights_check.py` |
| Shot kỹ xảo | mở xem từng shot, `light_measure.py` |
| File phim | `film_qa.py`, rồi `gate.py` |
| Gói đăng | `yt_meta.py`, để private, chủ kênh tự công khai |

Nhiều agent cùng làm: trước khi nhận lô chạy `checkpoint.py claim` và push `qa/BOARD.json`, để hai agent không làm trùng một việc.
