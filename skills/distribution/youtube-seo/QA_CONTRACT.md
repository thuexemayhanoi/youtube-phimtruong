# Distribution Youtube Package

**Bộ phận:** Distribution.

## Đầu vào
- Approved film, transcript, metadata, quyền và channel.

## Quy trình
1. Tạo title/mô tả theo nội dung, tags/hashtags, CTA; search volumes chỉ dùng số có nguồn và ghi ngày.
2. Tạo chapters theo cut, từ 0:00, >=3 và tối thiểu 10s mỗi chapter; title ≤100 ký tự, mô tả bảo thủ ≤5000 byte.
3. Tạo SRT/JPG/JSON cùng mã phim; kiểm disclosure/audience khi thực tế áp dụng; chưa upload.

## Đầu ra
- SEO JSON, SRT, JPG và QA metadata.

## QA và HOLD
- HOLD metrics không nguồn, title quá dài, chapters invalid, no upload.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill distribution--youtube-seo` đọc [fixture](../../../qa/fixtures/distribution--youtube-seo.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/social-media-skills/youtube-skill/tree/0ea92bf1ecd0096ac1bcfcb8afad5a0d25aa7748
- https://github.com/Benitoow/cinema-skills/tree/b3d96caaf90729f086ce8bfa96654f40fd98e4e5

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
