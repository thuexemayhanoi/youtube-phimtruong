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

---

## Công cụ chạy thật (bổ sung 27/12/2026)

41 script CPU gắn vào 40 skill sẵn có, không thêm skill mới: tổng vẫn 64 skill và 8 bộ định tuyến. Cách dùng nằm ở `TOOL.md` cạnh `SKILL.md`. Điểm: [`qa/TOOL_MATRIX.csv`](../qa/TOOL_MATRIX.csv); lệnh và kết quả thô: [`qa/evidence/tools/tool_tests.json`](../qa/evidence/tools/tool_tests.json).

PASS nghĩa là công cụ chạy đúng, có bằng chứng; không có nghĩa phim hay chuyển động đã đạt.

| Skill | Công cụ | Dùng để | Trạng thái |
|---|---|---|---|
| [cinematographer/camera-movement-cpu](../skills/cinematographer/camera-movement-cpu/TOOL.md) | `camera_path.py` | Thiết kế đường máy 3D có gia tốc êm | PASS |
| [cinematographer/color-script](../skills/cinematographer/color-script/TOOL.md) | `color_script.py` | Kịch bản màu cho cả phim | PASS |
| [cinematographer/lens-focal-choice](../skills/cinematographer/lens-focal-choice/TOOL.md) | `lens_calc.py` | Tính ống kính, khoảng cách đặt máy, vùng nét cho từng cỡ cảnh | PASS |
| [cinematographer/lighting-design](../skills/cinematographer/lighting-design/TOOL.md) | `light_measure.py` | Thiết kế và đo ánh sáng | PASS |
| [director/animatic-review](../skills/director/animatic-review/TOOL.md) | `animatic.py` | Dựng animatic 24 fps từ plate để thử nhịp, thứ tự và chỗ cắt trước khi tốn công render | PASS |
| [director/continuity-direction](../skills/director/continuity-direction/TOOL.md) | `continuity_check.py` | Soát liên tục giữa các shot | PASS |
| [director/director-qa](../skills/director/director-qa/TOOL.md) | `take_review.py` | Duyệt take có lý do | PASS |
| [director/performance-direction](../skills/director/performance-direction/TOOL.md) | `acting_check.py` | Chỉ đạo diễn xuất bằng hành vi | PASS |
| [director/shot-list](../skills/director/shot-list/TOOL.md) | `shot_check.py` | Chuyển cảnh thành shot list thi công được | PASS |
| [distribution/analytics-review](../skills/distribution/analytics-review/TOOL.md) | `retention.py` | Đọc giữ chân người xem sau khi đăng, tìm giây rơi mạnh và cảnh gây rơi | HOLD: chưa có dữ liệu giữ chân thật vì phim chưa phát hành |
| [distribution/shorts-trailer](../skills/distribution/shorts-trailer/TOOL.md) | `reframe.py` | Cắt phim ngang thành Shorts 9 | PASS |
| [distribution/title-thumbnail](../skills/distribution/title-thumbnail/TOOL.md) | `thumbnail.py` | Dựng thumbnail 1280×720 từ khung phim thật, chữ Việt đủ dấu, tự kiểm đọc được ở cỡ điện thoại | PASS |
| [distribution/youtube-seo](../skills/distribution/youtube-seo/TOOL.md) | `yt_meta.py` | Viết và kiểm tiêu đề, mô tả, chương, thẻ, nhãn AI cho YouTube | PASS |
| [post-production/color-grade](../skills/post-production/color-grade/TOOL.md) | `grade.py` | Chỉnh màu bằng LUT  | PASS |
| [post-production/edit-assembly](../skills/post-production/edit-assembly/TOOL.md) | `assemble.py` | Dựng phim từ EDL JSON có lý do cho từng chỗ cắt, xuất 24 fps | PASS |
| [post-production/export-delivery-spec](../skills/post-production/export-delivery-spec/TOOL.md) | `film_qa.py` | QA máy trước khi giao | PASS |
| [post-production/sound-design](../skills/post-production/sound-design/TOOL.md) | `sfx_synth.py` | Tổng hợp SFX/Foley nguyên bản | HOLD: 7 âm đúng dải phổ nhưng CHƯA có người nghe duyệt |
| [post-production/subtitles-srt](../skills/post-production/subtitles-srt/TOOL.md) | `srt_tool.py` | Tạo và kiểm phụ đề tiếng Việt SRT | PASS |
| [post-production/voice-dialogue-mix](../skills/post-production/voice-dialogue-mix/TOOL.md) | `voice_check.py` | Làm và kiểm lời thoại, lời dẫn tiếng Việt | PASS |
| [post-production/voice-dialogue-mix](../skills/post-production/voice-dialogue-mix/TOOL.md) | `mix_master.py` | Trộn lời, nhạc, SFX, nền; tự hạ nhạc dưới lời; master −14 LUFS, đỉnh thật ≤ −1 dBTP | PASS |
| [post-production/voice-dialogue-mix](../skills/post-production/voice-dialogue-mix/TOOL.md) | `vieneu_rust.py` | Đọc lời thoại tiếng Việt có cảm xúc trên CPU | PASS cho giận, gấp gáp (chủ repo nghe duyệt 31/12/2026); cảm xúc khác HOLD |
| [producer/asset-library-governance](../skills/producer/asset-library-governance/TOOL.md) | `asset_audit.py` | Kiểm toán kho tài sản | PASS |
| [producer/checkpoint-manifest](../skills/producer/checkpoint-manifest/TOOL.md) | `checkpoint.py` | Giữ chỗ lô việc, bàn giao và tiếp tục giữa Claude, Codex, Muse mà không giẫm chân nhau | PASS |
| [producer/production-planning](../skills/producer/production-planning/TOOL.md) | `plan_budget.py` | Lập kế hoạch sản xuất phim theo thời lượng | PASS |
| [producer/qa-gate-review](../skills/producer/qa-gate-review/TOOL.md) | `gate.py` | Cổng quyết định GO/HOLD trước khi mở rộng | PASS |
| [producer/rights-license-clearance](../skills/producer/rights-license-clearance/TOOL.md) | `rights_check.py` | Sổ quyền sử dụng | PASS |
| [production-designer/alpha-cutout-spec](../skills/production-designer/alpha-cutout-spec/TOOL.md) | `image_qa.py` | Kiểm kỹ thuật ảnh tài sản hàng loạt | PASS |
| [production-designer/character-identity-sheet](../skills/production-designer/character-identity-sheet/TOOL.md) | `identity_lock.py` | Khóa nhận diện nhân vật (mặt, tóc, da, dáng, trang phục, dấu riêng) bằng mã băm và so màu da/tóc giữa ảnh chuẩn và shot | PASS |
| [production-designer/costume-design](../skills/production-designer/costume-design/TOOL.md) | `wardrobe_matrix.py` | Ma trận nhân vật × cảnh × trang phục/đạo cụ; phát hiện thiếu đồ, đổi đồ vô cớ | PASS |
| [production-designer/layered-background](../skills/production-designer/layered-background/TOOL.md) | `parallax.py` | Biến plate tĩnh thành shot 2 | PASS |
| [production-designer/set-environment-design](../skills/production-designer/set-environment-design/TOOL.md) | `set_coverage.py` | Quản lý bối cảnh | PASS |
| [screenwriter/adaptation-folklore](../skills/screenwriter/adaptation-folklore/TOOL.md) | `legend_check.py` | Chuyển thể truyền thuyết Việt | PASS |
| [screenwriter/dialogue-vietnamese](../skills/screenwriter/dialogue-vietnamese/TOOL.md) | `dialogue_check.py` | Viết và gọt lời thoại tiếng Việt cho phim cổ trang, thần thoại | PASS |
| [screenwriter/scene-outline](../skills/screenwriter/scene-outline/TOOL.md) | `scene_check.py` | Viết và sửa từng cảnh sao cho có mục tiêu, trở lực và giá trị đổi chiều | PASS |
| [screenwriter/script-format](../skills/screenwriter/script-format/TOOL.md) | `fountain_parse.py` | Viết và phân tích kịch bản tiếng Việt dạng Fountain (NỘI/NGOẠI, hành động, lời thoại) thành dữ liệu cảnh | PASS |
| [screenwriter/structure-45min](../skills/screenwriter/structure-45min/TOOL.md) | `beats_check.py` | Dựng và soát cấu trúc ba hồi cho phim 10–60 phút | PASS |
| [vfx-supervisor/compositing-layers](../skills/vfx-supervisor/compositing-layers/TOOL.md) | `composite.py` | Ghép nhân vật alpha vào bối cảnh | PASS |
| [vfx-supervisor/keyframe-motion-package](../skills/vfx-supervisor/keyframe-motion-package/TOOL.md) | `compile_prompt.py` | Biên dịch shot đã duyệt thành yêu cầu ảnh→video trung lập cho Muse hoặc công cụ khác | HOLD: đúng định dạng nhưng CHƯA gửi thử Muse/công cụ video nào |
| [vfx-supervisor/particle-effects-cpu](../skills/vfx-supervisor/particle-effects-cpu/TOOL.md) | `rockfall.py` | Đá lăn trên sườn dốc có vật lý, bụi và rung máy, vân đá lấy từ chính plate | HOLD: đã xem 28/12: khớp cảnh lở đất có bụi, còn giả trên nền trống |
| [vfx-supervisor/vfx-shot-planning](../skills/vfx-supervisor/vfx-shot-planning/TOOL.md) | `vfx_check.py` | Bóc tách VFX | PASS |
| [vfx-supervisor/water-flood-sim-spec](../skills/vfx-supervisor/water-flood-sim-spec/TOOL.md) | `flow_water.py` | Làm sông, biển, lũ trong ảnh chảy thật mà giữ nguyên chất ảnh (flow-map hai pha) | PASS |
| [vfx-supervisor/weather-effects](../skills/vfx-supervisor/weather-effects/TOOL.md) | `atmosphere.py` | Phủ mưa nhiều lớp, sương trôi, chớp có giới hạn an toàn, hạt phim lên ảnh hoặc video | PASS |

### Chạy lại kiểm thử công cụ

```bash
pip install numpy scipy opencv-python-headless pillow onnxruntime   # và cần ffmpeg
# dựng media thử từ assets/ vào một thư mục ngoài repo: xem python3 qa/prepare_media.py -h
python3 qa/run_tool_tests.py --media /duong/dan/media --model /duong/dan/depth_s_int8.onnx
```

Thêm công cụ: đặt vào `scripts/` của skill phù hợp, thêm mục trong `TOOL.md`, thêm ca đúng và ca cố ý sai vào `qa/run_tool_tests.py`, mở kết quả rồi ghi `qa/tool_reviews.json`.

### Engine Motion V5 (bổ sung 29/12/2026)

| Engine | Lệnh | Việc | Trạng thái |
|---|---|---|---|
| [motion_v5](../motion_v5/README.md) | `studio.py` | Kịch bản TXT, JSON, Excel ra phim MP4 có thoại, khẩu hình tiếng Việt, tiếng động, nhạc, phụ đề | Xem [QA-REPORT.md](../motion_v5/QA-REPORT.md); chờ chủ repo duyệt |

Đây là engine, không tính thêm vào 64 skill. Skill liên quan đã trỏ tới: `voice-dialogue-mix`, `keyframe-motion-package`.
