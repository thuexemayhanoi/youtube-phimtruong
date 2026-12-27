# Producer Scope Budget

**Bộ phận:** Producer.

## Đầu vào
- AGENTS.md, README, Matrix, Asset Bible và quyền chi phí.
- Thời lượng, FPS, profile, nguồn lực đã được duyệt.

## Quy trình
1. Tạo brief bất biến theo project ID, source revision, độ dài, FPS, profile, ngân sách và phạm vi asset.
2. VN-STTT: 2700 giây × 24 = 64800 frame; V1 800 thuộc bốn phim trường, pilot 120 riêng.
3. Ước RAM/disk và benchmark CPU theo shot, lưu giả định; không mở rộng, không trả phí, không render phim dài.

## Đầu ra
- Production brief, giới hạn còn thiếu, chấp thuận producer và checkpoint.

## QA và HOLD
- FPS 24; 480p/720p mặc định, không quá 1080p; CPU; zero phí phát sinh.
- HOLD scope drift, thiếu bằng chứng hoặc mua API chưa duyệt.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill producer--budget-quota-guard` đọc [fixture](../../../qa/fixtures/producer--budget-quota-guard.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/AlterLab-IEU/AlterLab-FC-Skills/tree/9559c97a6b6fc90c0fbe5a20b7718716f7aee677
- https://github.com/jtydhr88/screenwriting-skills/tree/81110874ee98d4415f86efb8310e06b0e778e2d9

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
