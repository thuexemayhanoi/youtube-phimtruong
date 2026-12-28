# Bàn giao push binary — US expansion giai đoạn 1-3 (800 ID)

Muse GitHub connector chỉ push UTF-8, không push được binary WebP/OGG.
Gói binary đóng sẵn cho Claude/Codex (hoặc phiên có git) push vào repo này.

## Gói bàn giao
- File: `handoff-us800.zip` (máy Muse: `~/workspace/phimtruong/expansion8000/handoff-us800.zip`, 158MB)
- SHA-256 zip: `9f4b90356376b13bd3a309aff8389e7fee9c3f2d0123c9b335be3324550f83dd`
- Nội dung: 1.350 file trong `assets/us-expansion/` (1.300 WebP 1280x720 q85 gồm alpha rembg + 50 OGG ambience)
  - Giai đoạn 1-2: 550 file (200+200 ID) — thay thế handoff-us400.zip cũ
  - Giai đoạn 3: 800 file (400 WebP + 400 alpha, US-CH-081..290 + US-CO-081..270)
- Hash từng file: `docs/PUSH_BINARY_HANDOFF.sha256` (1.350 dòng)

## Cách push bằng git
```bash
git clone https://github.com/thuexemayhanoi/youtube-phimtruong.git
cd youtube-phimtruong
git pull --rebase origin main
unzip /duong/dan/handoff-us800.zip
git add assets/us-expansion
git commit -m "assets: US expansion phase1-3 binary 800 IDs (1350 files)"
git push origin main
ls assets/us-expansion | wc -l   # 1350
cd assets/us-expansion && sha256sum -c ../../docs/PUSH_BINARY_HANDOFF.sha256
```
Manifest/QA/checkpoint text: `docs/studios/manifest-us-expansion.json`,
`qa/us-expansion-phase3-qa.json`, `docs/checkpoints/expansion8000-phase3-us.md`.
Không lưu Drive, không force-push.
