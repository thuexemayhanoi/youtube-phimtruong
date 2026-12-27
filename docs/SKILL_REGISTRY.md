# Điều phối skill tiền kỳ

Chọn theo đầu ra. Mỗi hàng chỉ có một người ghi. Đọc [quy trình](STUDIO_ORGANIZATION.md) trước khi giao việc.

| Skill | Đầu ra |
|---|---|
| [producer](../skills/producer/SKILL.md) | Nhà sản xuất – ngân sách và lịch |
| [screenwriter](../skills/screenwriter/SKILL.md) | Biên kịch – nhịp hồi và thoại |
| [director](../skills/director/SKILL.md) | Đạo diễn – phân cảnh |
| [cinematographer](../skills/cinematographer/SKILL.md) | Quay phim – ống kính và ánh sáng |
| [production-designer](../skills/production-designer/SKILL.md) | Mỹ thuật – khóa nhận diện |
| [vfx-supervisor](../skills/vfx-supervisor/SKILL.md) | Kỹ xảo – chuyển động và va chạm |
| [post-production](../skills/post-production/SKILL.md) | Hậu kỳ – dựng, lồng tiếng và màu |
| [distribution](../skills/distribution/SKILL.md) | Phát hành – SEO YouTube và quảng bá |

---

<!-- Bổ sung lớp 64 skill chi tiết 2026-12-27 -->

# SKILL_REGISTRY — 64 skill, 8 bộ phận

Khảo sát 266 skill/module từ 10 repo nguồn; chọn lọc, loại trùng/lỗi thời/paid-locked, tự viết độc lập 64 skill (≤80). QA smoke test pilot Sơn Tinh–Thủy Tinh: 64/64 PASS, điểm 7–10, trung bình 8.49. Chi tiết: `qa/SKILL_MATRIX.csv`.


## Producer – Nhà sản xuất (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| asset-library-governance | 9 | `skills/producer/asset-library-governance/SKILL.md` |
| budget-quota-guard | 9 | `skills/producer/budget-quota-guard/SKILL.md` |
| checkpoint-manifest | 8 | `skills/producer/checkpoint-manifest/SKILL.md` |
| production-planning | 9 | `skills/producer/production-planning/SKILL.md` |
| qa-gate-review | 9 | `skills/producer/qa-gate-review/SKILL.md` |
| rights-license-clearance | 10 | `skills/producer/rights-license-clearance/SKILL.md` |
| risk-hold-management | 10 | `skills/producer/risk-hold-management/SKILL.md` |
| schedule-batching | 8 | `skills/producer/schedule-batching/SKILL.md` |

## Screenwriter – Biên kịch (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| adaptation-folklore | 9 | `skills/screenwriter/adaptation-folklore/SKILL.md` |
| character-arc | 8 | `skills/screenwriter/character-arc/SKILL.md` |
| dialogue-vietnamese | 8 | `skills/screenwriter/dialogue-vietnamese/SKILL.md` |
| premise-logline | 9 | `skills/screenwriter/premise-logline/SKILL.md` |
| scene-outline | 8 | `skills/screenwriter/scene-outline/SKILL.md` |
| script-continuity-check | 9 | `skills/screenwriter/script-continuity-check/SKILL.md` |
| script-format | 9 | `skills/screenwriter/script-format/SKILL.md` |
| structure-45min | 9 | `skills/screenwriter/structure-45min/SKILL.md` |

## Director – Đạo diễn (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| animatic-review | 8 | `skills/director/animatic-review/SKILL.md` |
| blocking-staging | 9 | `skills/director/blocking-staging/SKILL.md` |
| continuity-direction | 9 | `skills/director/continuity-direction/SKILL.md` |
| director-qa | 9 | `skills/director/director-qa/SKILL.md` |
| performance-direction | 9 | `skills/director/performance-direction/SKILL.md` |
| scene-breakdown | 9 | `skills/director/scene-breakdown/SKILL.md` |
| shot-list | 9 | `skills/director/shot-list/SKILL.md` |
| visual-storytelling | 8 | `skills/director/visual-storytelling/SKILL.md` |

## Cinematographer – Quay phim/camera/ánh sáng (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| camera-grammar | 9 | `skills/cinematographer/camera-grammar/SKILL.md` |
| camera-movement-cpu | 9 | `skills/cinematographer/camera-movement-cpu/SKILL.md` |
| color-script | 8 | `skills/cinematographer/color-script/SKILL.md` |
| exposure-continuity | 9 | `skills/cinematographer/exposure-continuity/SKILL.md` |
| lens-focal-choice | 9 | `skills/cinematographer/lens-focal-choice/SKILL.md` |
| lighting-design | 9 | `skills/cinematographer/lighting-design/SKILL.md` |
| plate-capture-spec | 8 | `skills/cinematographer/plate-capture-spec/SKILL.md` |
| shot-composition | 8 | `skills/cinematographer/shot-composition/SKILL.md` |

## Production Designer – Mỹ thuật (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| alpha-cutout-spec | 7 | `skills/production-designer/alpha-cutout-spec/SKILL.md` |
| character-identity-sheet | 8 | `skills/production-designer/character-identity-sheet/SKILL.md` |
| costume-design | 8 | `skills/production-designer/costume-design/SKILL.md` |
| creature-design-count | 9 | `skills/production-designer/creature-design-count/SKILL.md` |
| layered-background | 8 | `skills/production-designer/layered-background/SKILL.md` |
| material-palette | 8 | `skills/production-designer/material-palette/SKILL.md` |
| prop-design | 7 | `skills/production-designer/prop-design/SKILL.md` |
| set-environment-design | 8 | `skills/production-designer/set-environment-design/SKILL.md` |

## VFX Supervisor – Kỹ xảo/chuyển động (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| compositing-layers | 8 | `skills/vfx-supervisor/compositing-layers/SKILL.md` |
| divine-light-effects | 7 | `skills/vfx-supervisor/divine-light-effects/SKILL.md` |
| keyframe-motion-package | 8 | `skills/vfx-supervisor/keyframe-motion-package/SKILL.md` |
| particle-effects-cpu | 8 | `skills/vfx-supervisor/particle-effects-cpu/SKILL.md` |
| vfx-qa | 9 | `skills/vfx-supervisor/vfx-qa/SKILL.md` |
| vfx-shot-planning | 8 | `skills/vfx-supervisor/vfx-shot-planning/SKILL.md` |
| water-flood-sim-spec | 8 | `skills/vfx-supervisor/water-flood-sim-spec/SKILL.md` |
| weather-effects | 8 | `skills/vfx-supervisor/weather-effects/SKILL.md` |

## Post-production – Hậu kỳ (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| color-grade | 8.5 | `skills/post-production/color-grade/SKILL.md` |
| cut-list-edl | 9.0 | `skills/post-production/cut-list-edl/SKILL.md` |
| edit-assembly | 8.5 | `skills/post-production/edit-assembly/SKILL.md` |
| export-delivery-spec | 9.0 | `skills/post-production/export-delivery-spec/SKILL.md` |
| music-original | 8.0 | `skills/post-production/music-original/SKILL.md` |
| sound-design | 8.5 | `skills/post-production/sound-design/SKILL.md` |
| subtitles-srt | 9.0 | `skills/post-production/subtitles-srt/SKILL.md` |
| voice-dialogue-mix | 8.5 | `skills/post-production/voice-dialogue-mix/SKILL.md` |

## Distribution – Phát hành/SEO (8)

| Skill | QA | Đường dẫn |
|---|---:|---|
| analytics-review | 8.0 | `skills/distribution/analytics-review/SKILL.md` |
| copyright-check | 8.5 | `skills/distribution/copyright-check/SKILL.md` |
| description-tags | 8.5 | `skills/distribution/description-tags/SKILL.md` |
| pinned-comment-cta | 8.5 | `skills/distribution/pinned-comment-cta/SKILL.md` |
| shorts-trailer | 8.0 | `skills/distribution/shorts-trailer/SKILL.md` |
| title-thumbnail | 8.5 | `skills/distribution/title-thumbnail/SKILL.md` |
| upload-scheduling | 9.0 | `skills/distribution/upload-scheduling/SKILL.md` |
| youtube-seo | 8.5 | `skills/distribution/youtube-seo/SKILL.md` |

## Lớp QA thực thi độc lập (không thêm skill trùng)
64 skill chi tiết × 1 fixture, 8 router. **Không mở thêm 32 thư mục SKILL.md trùng.** 32 hợp đồng chuyên sâu từ nghiên cứu đã gộp vào skill hiện có, 32 hợp đồng còn lại tự kiểm thử. Mỗi skill đã có QA_CONTRACT.md và liên kết fixture cụ thể.

- [QA Matrix thực thi 64 skill](../qa/SKILL_CONTRACT_MATRIX.csv): 64/64 PASS, điểm 8/10 phạm vi contract. Đây là điểm có bằng chứng chạy thực tế trên fixture; điểm khảo sát ban đầu phía trên và qa/SKILL_MATRIX_64.csv được giữ nguyên như lịch sử checkpoint, không đồng nghĩa QA nghệ thuật.
- [QA evidence](../qa/evidence/skill-qa.json): 64 positive, 373 missing-field rejected, 155 wrong-value rejected, test chart CPU 48 frames.
- [Audit 10 nguồn ghim commit, license/dependency](skill-research/PINNED_SOURCE_AUDIT.md).
- Chạy python scripts/skill_qa.py --skill department--skill-name. Có thể kiểm JSON đầu ra riêng với --input path/to/handoff.json; fixture/hợp đồng hiện dành cho pilot, khi đổi project phải cập nhật giới hạn qua Producer.
- 2 điểm còn lại dành cho thử nghiệm live/creative review. Motion, diễn xuất, bản phim master vẫn HOLD, không đánh giá từ chart hoặc metadata.
