# Kiểm thử hợp đồng analytics-review

Phạm vi: metrics tổng hợp giả lập được đánh dấu fixture, không tuyên bố số live

Đọc [SKILL.md](SKILL.md) trước. Fixture mô phỏng nhỏ cho pilot Sơn Tinh – Thủy Tinh; 800 V1 bốn phim trường và 120 ID pilot riêng. Không tạo tài sản mới, không render hàng loạt. Hợp đồng JSON có ví dụ hợp lệ, các trường hợp sai và rules được thực thi bằng Python stdlib.

- [Fixture](../../../qa/fixtures/distribution--analytics-review.json)
- Chạy từ gốc repo: python scripts/skill_qa.py --skill distribution--analytics-review
- Kiểm đầu ra của bạn: python scripts/skill_qa.py --skill distribution--analytics-review --input path/to/handoff.json

Thiếu nguồn hoặc bằng chứng thật thì HOLD; PASS fixture không phải PASS thẩm mỹ, diễn xuất, motion, công bố YouTube hay phim 45 phút. Giữ nguyên dữ liệu/giấy phép/chi phí và mọi kết quả asset scope cũ.
