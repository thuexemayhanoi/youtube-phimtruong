# Bàn giao push binary — US expansion đủ 1.800 ID (giai đoạn 1-4)

Muse GitHub connector chỉ push UTF-8, không push được binary WebP/OGG.
Gói binary đóng sẵn cho Claude/Codex (hoặc phiên có git) push vào repo này.
Thay thế hoàn toàn handoff-us800.zip cũ.

## Gói bàn giao
- File: `handoff-us1800.zip` (máy Muse: `~/workspace/phimtruong/expansion8000/handoff-us1800.zip`, 328 MB)
- SHA-256 zip: `27e96cffe6fa2161550d72f1f59ddaff49c4171ef4a7d3fce73add0e0ba6a3c6`
- Nội dung: 2.660 file trong `assets/us-expansion/` (343,1 MB)
  - 1.700 WebP 1280x720 q85 (ảnh chính, đã QA xem ảnh PASS >=7)
  - 860 alpha WebP (rembg, CH/CO/PR)
  - 100 OGG ambience 12s (AU-011..110)
- Hash từng file: `docs/PUSH_BINARY_HANDOFF.sha256` (2.660 dòng, đường dẫn `assets/us-expansion/...`)

## Cách push bằng git
```bash
git clone https://github.com/thuexemayhanoi/youtube-phimtruong.git
cd youtube-phimtruong
git pull --rebase origin main
unzip /duong/dan/handoff-us1800.zip
git add assets/us-expansion
git commit -m "assets: US expansion binary 1800 IDs (2660 files)"
git push origin main
ls assets/us-expansion | wc -l   # 2660
sha256sum -c docs/PUSH_BINARY_HANDOFF.sha256
```
Manifest/QA/checkpoint text: `docs/studios/manifest-us-expansion.json`,
`qa/us-expansion-phase4-qa.json`, `docs/checkpoints/expansion8000-phase4-us.md`.
Không lưu Drive, không force-push.
