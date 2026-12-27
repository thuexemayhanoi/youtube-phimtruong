# Checkpoint skill

1. Đọc README, AGENTS, Bible và Matrix. Ưu tiên manifest lô 6 (118 PASS, CH-012 và CH-014 HOLD) so với ghi chú lô 1 cuối Bible. 120 ID pilot tách khỏi mục tiêu 800.
2. Quét 10 kho, 312 SKILL.md. Viết 8 quy trình và hồ sơ pilot. Chờ QA.
3. QA hồ sơ pilot trên CPU. 8/8 PASS theo 80 kiểm tra trong qa/SKILL_MATRIX.csv. Mỗi mục 1 điểm gồm frontmatter cơ bản, đường dẫn registry, JSON mẫu, chấp nhận kế hoạch, chặn khối rỗng và 5 biến thể lỗi. Ngưỡng 7/10, lỗi hợp đồng bắt buộc luôn HOLD. Điểm chỉ đo các ca này, chưa thử tự động khám phá skill trong Claude/Codex hay đánh giá chất lượng nghệ thuật.
4. Tái lập từ gốc kho bằng `python3 qa/check.py qa/pilot.json` và `python3 -B qa/test_skills.py | diff -u qa/SKILL_MATRIX.csv -`. Chưa render, chưa kiểm lại media Drive, motion/sim vẫn HOLD. Bước sau là duyệt nội dung cảnh và kiểm tra chuyển động thật.
