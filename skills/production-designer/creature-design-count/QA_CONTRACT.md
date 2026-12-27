# Kiểm thử hợp đồng creature-design-count

Phạm vi: fixture ghi nhận lỗi đếm ở asset HOLD, không tự nâng PASS; count mới cần media thật

Đọc [SKILL.md](SKILL.md) trước. Fixture mô phỏng nhỏ cho pilot Sơn Tinh – Thủy Tinh; 800 V1 bốn phim trường và 120 ID pilot riêng. Không tạo tài sản mới, không render hàng loạt. Hợp đồng JSON có ví dụ hợp lệ, các trường hợp sai và rules được thực thi bằng Python stdlib.

- [Fixture](../../../qa/fixtures/production-designer--creature-design-count.json)
- Chạy từ gốc repo: python scripts/skill_qa.py --skill production-designer--creature-design-count
- Kiểm đầu ra của bạn: python scripts/skill_qa.py --skill production-designer--creature-design-count --input path/to/handoff.json

Thiếu nguồn hoặc bằng chứng thật thì HOLD; PASS fixture không phải PASS thẩm mỹ, diễn xuất, motion, công bố YouTube hay phim 45 phút. Giữ nguyên dữ liệu/giấy phép/chi phí và mọi kết quả asset scope cũ.
