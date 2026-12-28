# Checkpoint giai đoạn 4 — US expansion hoàn thành 1.800/1.800

- Giai đoạn 4: 1.000 ID cuối (CO-271..290, EN-081..290, PR-091..380, MO-091..380, FX-071..180, CL-051..080, AU-061..110)
- Kết quả giai đoạn 4: **1.000 PASS / 0 HOLD / 0 QUEUED**, QA tĩnh trung bình 9,03, min 7,83
- US expansion tổng: **1.800 PASS / 0 HOLD / 0 QUEUED** (CH 260, CO 260, EN 260, PR 340, MO 340, FX 160, CL 80, AU 100)
- QA tĩnh toàn US expansion: trung bình 9,02, min 7,83, max 10,0; ID/tên duy nhất 1.800/1.800
- Motion: toàn bộ `MOTION-HOLD/KEYFRAME-READY` (QA tĩnh/keyframe, không tính motion thật)
- Stage binary: 2.660 file, 343,1 MB — 1.700 WebP 1280x720 q85 + 860 alpha WebP (rembg) + 100 OGG ambience 12s
- Manifest: `docs/studios/manifest-us-expansion.json`; QA giai đoạn 4: `qa/us-expansion-phase4-qa.json`
- Binary chưa vào GitHub: Muse connector chỉ push UTF-8. Bàn giao `handoff-us1800.zip` (328 MB, SHA-256 `27e96cffe6fa2161550d72f1f59ddaff49c4171ef4a7d3fce73add0e0ba6a3c6`) cho Claude/Codex git push vào `assets/us-expansion/`, xem `docs/PUSH_BINARY_HANDOFF.md`. Không Drive, không force-push.
- Mở rộng 8.000: US xong 1.800/7.200 ID mới; còn CN/KR/UK mỗi studio 1.800.
