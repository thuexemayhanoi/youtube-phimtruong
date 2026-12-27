# Post Frame Accurate Assembly

**Bộ phận:** Post-production.

## Đầu vào
- Approved EDL, shot IDs and render ranges.

## Quy trình
1. Sort half-open frame intervals, xác định quy tắc chuyển cảnh overlap có khai báo.
2. Kiểm không gap/overlap ngoài transition duyệt và không tràn timeline, HOLD footage thiếu.
3. Tách 45 phút 64800 frame và 26s animatic 624 frame, không thay thế.

## Đầu ra
- Timeline/EDL, missing-shot report.

## QA và HOLD
- Frame range contiguous và exact; no render batch.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill post-production--cut-list-edl` đọc [fixture](../../../qa/fixtures/post-production--cut-list-edl.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/Benitoow/cinema-skills/tree/b3d96caaf90729f086ce8bfa96654f40fd98e4e5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
