# Skills phim trường

64 skill, 8 bộ phận × 8. Xem `docs/SKILL_REGISTRY.md` và mục 7 `AGENTS.md` để định tuyến.

## Kiểm thử hợp đồng thực thi
64 skill chi tiết đã có QA_CONTRACT.md và fixture riêng; 8 router giữ nguyên. Claude/Codex đọc trực tiếp từ repo (không cần installer). Danh mục [registry](../docs/SKILL_REGISTRY.md); [QA Matrix](../qa/SKILL_CONTRACT_MATRIX.csv). Chạy từ gốc repo: python scripts/skill_qa.py --skill department--skill-name; dùng --input path/to/handoff.json để kiểm đầu ra riêng. Không coi PASS contract là PASS phim, motion hay quyền phát hành.
