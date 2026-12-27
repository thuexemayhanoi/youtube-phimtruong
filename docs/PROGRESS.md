# Checkpoint skill

1. Đọc README, AGENTS, Bible và Matrix. Ưu tiên manifest lô 6 (118 PASS, CH-012 và CH-014 HOLD) so với ghi chú lô 1 cuối Bible. 120 ID pilot tách khỏi mục tiêu 800.
2. Quét 10 kho, 312 SKILL.md. Viết 8 quy trình và hồ sơ pilot. Chờ QA.
3. QA hồ sơ pilot trên CPU. 8/8 PASS theo 80 kiểm tra trong qa/SKILL_MATRIX.csv. Mỗi mục 1 điểm gồm frontmatter cơ bản, đường dẫn registry, JSON mẫu, chấp nhận kế hoạch, chặn khối rỗng và 5 biến thể lỗi. Ngưỡng 7/10, lỗi hợp đồng bắt buộc luôn HOLD. Điểm chỉ đo các ca này, chưa thử tự động khám phá skill trong Claude/Codex hay đánh giá chất lượng nghệ thuật.
4. Tái lập từ gốc kho bằng `python3 qa/check.py qa/pilot.json` và `python3 -B qa/test_skills.py | diff -u qa/SKILL_MATRIX.csv -`. Chưa render, chưa kiểm lại media Drive, motion/sim vẫn HOLD. Bước sau là duyệt nội dung cảnh và kiểm tra chuyển động thật.

---

<!-- Bổ sung lớp 64 skill chi tiết 2026-12-27 -->

# PROGRESS — tích hợp Agent Skills điện ảnh

- Nguồn khảo sát: 10 repo, 266 skill/module, chỉ đọc, không chạy code/cài dependency.
- Skill xây dựng: 64/80 tối đa, 8 bộ phận × 8, tự viết độc lập tiếng Việt.
- QA smoke test pilot Sơn Tinh–Thủy Tinh: 64/64 PASS (≥7), điểm 7–10, trung bình 8.49; bằng chứng `qa/SKILL_MATRIX.csv`.
- Ràng buộc: CPU-first, 480–720p tối đa 1080p, 24fps, thư viện 800, pilot 45p, không render hàng loạt, không mua API.
- Không sửa manifest/checkpoint tài sản đang sản xuất; chỉ thêm `skills/`, `docs/` quản trị, `qa/SKILL_MATRIX.csv`, mục định tuyến trong `AGENTS.md`.
- Việc còn lại: audit+pin SHA trước khi vendor code nguồn; duyệt lại skill điểm 7 khi có asset/render thật; chuyển động thật vẫn MOTION-HOLD.

## Lô hội tụ kiểm thử độc lập — 27/12/2026
Trong lúc 5 nhóm chuyên môn nghiên cứu độc lập, main đã thay đổi từ 4cce578 thành 09de0ed, bổ sung 64 skill chi tiết và 8 bộ định tuyến. Để không vượt giới hạn 80 hoặc tạo bản trùng, lead giữ toàn bộ 64 skill và 8 router hiện có, ghép 32 hướng dẫn/fixture độc lập vào đúng skill tương ứng (QA_CONTRACT.md, không tự thêm SKILL.md) và viết thêm 32 contract cho phần chưa được kiểm. Không ghi đè tài sản hoặc workflow cũ; không đổi manifest, Bible, Matrix hay checkpoint tài sản.

- 10/10 nguồn đã kiểm tra ở commit cố định, nguồn/rủi ro ở [bản audit](skill-research/PINNED_SOURCE_AUDIT.md). Không chạy code upstream, không cài phụ thuộc, không phát sinh phí.
- 64/64 contract offline đạt 8/10 (2 điểm dành cho áp dụng live, không tự chấm khi chưa có media). 64 fixture hợp lệ; 373 test thiếu trường và 155 biến thể ngữ nghĩa sai đều bị chặn (528 đối chứng lỗi). 8/8 router cũ tái chạy thành công.
- Test CPU FFmpeg chart + silence 2 giây, 854×480 / 24 FPS / decode 48 frame / audio 48kHz. Kiểm ảnh xuất frame. Bằng chứng [JSON](../qa/evidence/skill-qa.json), [matrix](../qa/SKILL_CONTRACT_MATRIX.csv), [ảnh chart](../qa/evidence/cpu-test-frame.png).
- Motion/rig/sim real footage vẫn HOLD; VN-STTT 118 PASS theo scope manifest, 2 HOLD CH-012/014; 120 pilot riêng ngoài 800 V1. Không render phim 45 phút.
- Cách chạy: python scripts/skill_qa.py --media --write-report; python3 qa/check.py qa/pilot.json; python3 -B qa/test_skills.py | diff -u qa/SKILL_MATRIX.csv -.
