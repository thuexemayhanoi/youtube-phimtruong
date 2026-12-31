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

---

## Lô công cụ chạy thật — 27/12/2026

Khi lô này sắp hợp nhất, `main` đã có 64 skill và 8 bộ định tuyến do agent khác thêm. Lô này giữ nguyên toàn bộ, không thêm skill trùng, chỉ gắn 41 script vào 40 skill đó.

| Hạng mục | Đạt | Tổng | Ghi chú |
|---|---:|---:|---|
| Tài sản V1 | 600 | 800 | US, CN, KR mỗi bên 200 theo manifest; UK chưa có. 5 mục KR đang ghi PASS sai chuẩn, xem dưới |
| Tài sản pilot | 118 | 120 | HOLD: CH-012, CH-014 |
| Công cụ | 37 | 41 | HOLD: `compile_prompt.py`, `rockfall.py`, `sfx_synth.py`, `retention.py` |
| Chi phí phát sinh | 0 | – | |

- Chạy cả chuỗi trên tài sản thật tải từ Drive: 12 giây, 854×480, 24 fps, có lời Việt, sấm, mưa, nước chảy, thị sai; −13,7 LUFS. [Ảnh tổng hợp](../qa/evidence/tools/chain_test_12s.jpg). Đây là thử công cụ, không phải bản test 20–30 giây của AGENTS.md mục 4.
- `gate.py` trả **HOLD** cho đoạn này: nhân vật chưa cử động, chưa có người nghe âm thanh.
- Tốc độ trên 2 vCPU: khoảng 0,03 giây/khung 480p cho mưa, nước, thị sai.

### Phát hiện trong dữ liệu cũ (mục 2, 3, 4 đã sửa 28/12)

1. `vn-sttt-animatic-test-480p.mp4` dùng pixel `yuvj444p` (nhiều điện thoại không phát được) và chỉ −21,6 LUFS.
2. CH-012 và CH-014: điểm trong Asset Bible (8,5 và 8,0) khác manifest (6,8 và 7,5).
3. KR ghi PASS trái AGENTS.md mục 4: KR-MO-031…034 không có điểm; KR-FX-013 có một trục 6/10. Cần chấm lại hoặc chuyển HOLD.
4. 16 tài sản PASS không có điểm từng trục: CN-MO-031…034, CN-FX-015…018, KR-PR-023…026, KR-FX-015…018.
5. 600 tài sản US/CN/KR thiếu trường `rights`.

### Bước tiếp theo

1. Chủ repo duyệt dàn 24 cảnh nháp 45 phút (`qa/tool_fixtures/sttt/scenes.json`) hoặc giao viết lại.
2. Gửi thử 1 shot qua Muse bằng `compile_prompt.py`, duyệt bằng `take_review.py`.
3. Người nghe duyệt 7 SFX và giọng đọc.
4. Có footage nhân vật cử động thì dựng bản test 20–30 giây.

---

# PROGRESS — thư viện tài sản 920 ID (kiểm toán cuối 27/12/2026)

> Số mới nhất 28/12: 916 PASS / 4 HOLD, xem cuối file.

- Tổng 920 ID: **918 PASS / 2 HOLD / 0 QUEUED**; Drive ID đủ 920/920.
- VN-STTT pilot 118/120 PASS (HOLD: voi 7/9 ngà, ngựa 10/9 lọn bờm); US/CN/KR/UK mỗi studio 200/200 PASS.
- Alpha tách nền verified: 100/studio US/CN/KR/UK (CH/CO/PR) + supplements pilot.
- Motion/rigging/compositing/render: MOTION-HOLD/KEYFRAME-READY; keyframe + motion_package + plate phân lớp sẵn cho engine.
- Chi tiết: `docs/checkpoints/final-920-audit.md`.

## 28/12/2026 — Bản sao media trong Git

Đọc [danh sách file](../assets/MEDIA.csv) từ gốc repo để tìm tài sản cục bộ. Có 1.413 đường dẫn, 1.385.293.322 byte. Cột git_blob_sha tương ứng với kết quả git hash-object của file. Đối chiếu theo đường dẫn trong danh sách khi manifest cũ trỏ tới máy dựng hoặc Drive.

- UK, KR, CN mỗi thư mục 300 file. US có 309 file, gồm 12 bản trùng trong assets/us/alternates. Khi dựng phim ưu tiên bản ngoài alternates.
- VN-STTT có 179 file gồm bản dựng nháp 480p. Giữ trạng thái HOLD và QA cũ.
- assets/voices có 25 ZIP gốc. Giải nén khi cần và xem [hướng dẫn giọng đọc](VOICE_LIBRARY.md) để ghi công.
- Bản gốc trên Drive được giữ nguyên. Số file bao gồm bản bổ sung và các bản trùng, khác số ID trong manifest.

## 28/12/2026 — Kiểm chứng độc lập hệ thống skill

| Hạng mục | Đạt | Tổng | HOLD |
|---|---:|---:|---|
| Nguồn GitHub còn đúng commit ghim | 10 | 10 | – |
| Skill chi tiết (kiểm hợp đồng) | 64 | 64 | – |
| Bộ định tuyến | 8 | 8 | – |
| Công cụ chạy thật | 37 | 41 | `compile_prompt.py`, `rockfall.py`, `sfx_synth.py`, `retention.py` |
| Tài sản tĩnh | 916 | 920 | VN-STTT-CH-012, VN-STTT-CH-014, KR-FX-013, UK-MO-017 |

- Mở xem 22 ảnh: 20 ảnh trước đó thiếu điểm từng trục đã được chấm; KR-FX-013 và UK-MO-017 chuyển HOLD vì có trục 6/10.
- Sửa điểm CH-012 (6,8) và CH-014 (7,5) trong Bible theo manifest; bỏ nhãn "(planned)" ở 24 tài sản US đã có file.
- `rockfall.py`: thêm khớp sáng theo nền, nhoè chuyển động, đá vụn, lọc vân đá. Đã khớp cảnh lở đất có bụi, còn giả trên nền trống nên giữ HOLD.
- Thêm `qa/prepare_media.py`: dựng media thử từ `assets/`, không cần tải Drive.
- Claude tự nhận skill `phim-truong` khi mở repo. Codex chưa thử thật.
- Còn mở: 800 tài sản thiếu `rights` (chưa xác minh điều khoản thương mại của Muse); repo chưa có LICENSE ở gốc; chuyển động thật vẫn MOTION-HOLD.

## 28/12/2026 — Kịch bản pilot VN-STTT (45 phút)

- Bản Excel nguyên bản: [SON-TINH-THUY-TINH-KICH-BAN-45-PHUT.xlsx](pilots/SON-TINH-THUY-TINH-KICH-BAN-45-PHUT.xlsx). 3 hồi × 15 phút; 30 cảnh, 171 nhịp, 353 câu thoại, 4.873 đơn vị tách theo khoảng trắng, 2.700 giây ở 24 FPS (64.800 frame).
- Bản biên kịch có timecode, thoại lồng tiếng, hành động, camera/ánh sáng, cue âm thanh nguyên bản, cast giọng và 112 ID tài sản tham chiếu. Kiểm tra cấu trúc dữ liệu không phát hiện gap/overlap hoặc ID thiếu; chưa xác nhận thời lượng thoại bằng WAV thật.
- Nhận xét biên kịch thủ công: 7,8/10; có thể bắt đầu tiền kỳ. Bản hiện tại giữ nguyên; các đề xuất chỉnh thoại, tăng tình cảm, thêm hành trình tìm linh thú của Thủy Tinh và mở rộng cao trào chưa triển khai. Dàn 24 cảnh cũ trong fixture vẫn giữ làm bài thử công cụ, không thay thế dữ liệu 30 cảnh trong Excel.
- Bàn giao tiếp theo: tách shot ngắn dưới beat, thu thử thoại, sửa CH-012/CH-014, dựng đoạn test 20–30 giây và QA chuyển động/âm thanh/continuity ≥7/10 trước khi render dài. Không đổi trạng thái tài sản, không render hàng loạt, không mua quota.

## 28/12/2026 — Preview Sơn Tinh – Thủy Tinh (15 giây)

- Đã sản xuất thử [MP4 720p/24 FPS](../assets/vn-sttt/previews/SON-TINH-THUY-TINH-TEST-15S.mp4) từ tài sản repo, 8 shot, 360 frame khác nhau và SFX stereo. Technical PASS, **MOTION-HOLD**: dùng mesh biến dạng 2.5D và VFX, chưa đạt diễn xuất/chuyển động cơ thể thực. Không nhạc, không thoại; không render hàng loạt.
- [QA và cách tái dựng](pilots/STTT-TEST-15S-QA.md). Bản thử không thay đổi manifest hoặc trạng thái PASS/HOLD tài sản.

## 28/12/2026 — Đại Việt Chiến Quốc (kế hoạch tạm dừng)

- [Master Matrix 7.000 ID](projects/daiviet-chien-quoc/DAI-VIET-CHIEN-QUOC-MASTER-MATRIX-20-PHIM-7000-TAI-SAN.xlsx) và [checkpoint](projects/daiviet-chien-quoc/README.md): 20 phim × 45 phút, 6.500 media/hồ sơ dự kiến + 500 motion, 100% QUEUED. Pilot P01 Đức Thánh Trần – Hưng Đạo Đại Vương.
- **PAUSED** theo yêu cầu chủ repo. Chỉ lưu kế hoạch; không tạo thêm asset, không đổi manifest hiện hữu hoặc checkpoint Muse, không render hoặc mua quota. Chỉ bắt đầu khi chủ repo giao việc.

## Motion V2 • nhánh upgrade-cinematic-motion-v2

[Matrix độc lập](../motion_v2/Matrix.md) · [QA 8 trục](../motion_v2/QA.md) · [Checkpoint](checkpoints/motion-v2.md) · [V1/V2 đối chiếu](../motion_v2/evidence/compare.mp4). 500 track ở 24 Hz, 20 lô, 10 clip thử và 1 cảnh pilot 15s. Có exporter Blender và 2 tệp .blend. Chưa duyệt sản xuất từng ID, pilot HOLD mức chân thực. Chưa đổi số liệu 920 tài sản gốc.

## Motion V5 • nhánh upgrade-motion-v5-neural-cinematic

Kịch bản TXT, JSON hoặc Excel ra phim MP4 bằng một lệnh, chạy trên CPU, không dịch vụ trả phí. [Hướng dẫn](../motion_v5/README.md) · [Phim thử 15 giây](../motion_v5/evidence/V5-HungDao-15s.mp4) · [Chấm điểm](../motion_v5/QA-REPORT.md) · [Số đo](../motion_v5/BENCHMARK.json) · [Checkpoint](checkpoints/motion-v5.md). Trạng thái HOLD, chờ chủ repo duyệt. V1 đến V4, tài sản và điểm QA của Muse không đổi.
