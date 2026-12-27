# Distribution Release Approval

**Bộ phận:** Distribution.

## Đầu vào
- Approved master, SHA256, exact channel ID, user approval, schedule and visibility.

## Quy trình
1. Đối chiếu đúng channel, video ID cũ và hash; nếu đã có video thì update đúng scope, không delete/reupload.
2. Lập date/time timezone, visibility/audience/AI disclosure theo thông tin thật; phát hiện collision với lịch.
3. Chỉ thực thi Studio khi user duyệt rõ; readback từng video. Không lộ secret, không gọi API trả phí.

## Đầu ra
- Release dry-run manifest, collision list, approval, readback proof.

## QA và HOLD
- Không tự publish; reject absent approval, different channel, date collision, re-upload.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill distribution--upload-scheduling` đọc [fixture](../../../qa/fixtures/distribution--upload-scheduling.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/social-media-skills/youtube-skill/tree/0ea92bf1ecd0096ac1bcfcb8afad5a0d25aa7748

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
