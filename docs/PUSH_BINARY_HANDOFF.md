# Bàn giao push binary — US expansion giai đoạn 1 (200 ID)

Muse GitHub connector chỉ push UTF-8 ≤16MiB, không push được binary WebP/OGG.
Gói binary đã đóng sẵn cho Claude/Codex (hoặc phiên có git) push vào repo này.

## Gói bàn giao

- File: `handoff-us200.zip` (lưu tại máy Muse: `~/workspace/phimtruong/expansion8000/handoff-us200.zip`)
- SHA-256 zip: `3004687f0b5178232db527ceb8c5c9ee03b74aef7a759087eb6849bf35077bee`
- Nội dung: 275 file trong `assets/us-expansion/`
  - 175 WebP 1280×720 q85 (CH/CO/EN/PR/MO/FX/CL × 25)
  - 75 alpha WebP rembg verified (CH/CO/PR × 25, hậu tố `-alpha.webp`)
  - 25 OGG ambience tổng hợp nguyên bản 12s (AU × 25)
- Danh sách hash từng file: `docs/PUSH_BINARY_HANDOFF.sha256` (275 dòng, sha256sum chuẩn)

## Cách push bằng git

```bash
git clone https://github.com/thuexemayhanoi/youtube-phimtruong.git
cd youtube-phimtruong
git pull --rebase origin main        # đồng bộ trước, không force-push
unzip /duong/dan/handoff-us200.zip   # tạo assets/us-expansion/ đúng cấu trúc
git add assets/us-expansion
git status --short | wc -l           # kỳ vọng 275 file mới
git commit -m "assets: US expansion phase1 binary 200 IDs (275 files)"
git push origin main
```

## Xác minh sau push

```bash
ls assets/us-expansion | wc -l       # 275
cd assets/us-expansion && sha256sum -c ../../docs/PUSH_BINARY_HANDOFF.sha256
```

Kỳ vọng: 275/275 OK. Manifest/QA/checkpoint text tương ứng đã có trên repo
(`docs/studios/manifest-us-expansion.json`, `qa/us-expansion-phase1-qa.json`,
`docs/checkpoints/expansion8000-phase1-us200.md`). Không lưu Drive.
