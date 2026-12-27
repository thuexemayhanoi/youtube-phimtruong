# Distribution Thumbnail Trailer Qc

**Bộ phận:** Distribution.

## Đầu vào
- Owned approved footage, transcript/cut, rights and brand.

## Quy trình
1. Chọn frame/trailer source time ranges thật, tránh spoiler và thumbnail gây hiểu nhầm; không làm lại phim.
2. Xuất JPG 1280×720; xem preview 320×180, giữ chủ thể/độ đọc; trailer 9:16 kiểm crop thủ công.
3. Giữ audio/SRT sync/CTA, không render hàng loạt hoặc tái tạo nhạc có bản quyền.

## Đầu ra
- Thumbnail/trailer plan, source ranges, JPG preview and QA.

## QA và HOLD
- HOLD thiếu provenance, sai profile hoặc visual review chưa có.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill distribution--title-thumbnail` đọc [fixture](../../../qa/fixtures/distribution--title-thumbnail.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/social-media-skills/youtube-skill/tree/0ea92bf1ecd0096ac1bcfcb8afad5a0d25aa7748
- https://github.com/Benitoow/cinema-skills/tree/b3d96caaf90729f086ce8bfa96654f40fd98e4e5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
