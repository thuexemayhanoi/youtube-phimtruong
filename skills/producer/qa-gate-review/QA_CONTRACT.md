# Studio Evidence Qa

**Bộ phận:** Post-production.

## Đầu vào
- Manifest, actual evidence, dimension scores and defect log.

## Quy trình
1. Phân loại evidence: concept/plate/keyframe/animatic không chứng minh diễn xuất, sim hoặc final.
2. Áp dụng ≥7/10 từng chiều liên quan; critical visual/audio defect HOLD dù điểm tổng cao.
3. Ghi video/frame/audio inspection thật; test synthetic hoặc ffprobe chỉ chứng minh contract/kỹ thuật.

## Đầu ra
- QA decision per scope, defect log, evidence paths.

## QA và HOLD
- Fixture animatic 26s/24fps=624 frames, motion HOLD. Không promote khi thiếu visual evidence hoặc score<7.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill producer--qa-gate-review` đọc [fixture](../../../qa/fixtures/producer--qa-gate-review.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/rghrmkr1993/pro-cinematic-studio/tree/78971efc32eaf62f8e0edb7e493e3691c09814c5
- https://github.com/alfaris/full-production-studio/tree/6eca872c56c04103634ba67d5599c50ac1b979b7

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
