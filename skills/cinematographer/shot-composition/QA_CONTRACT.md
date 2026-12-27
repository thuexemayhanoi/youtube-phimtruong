# Kiểm thử hợp đồng shot-composition

Phạm vi: safe margin fixture, 3 plane tách, chưa xác nhận bố cục thẩm mỹ

Đọc [SKILL.md](SKILL.md) trước. Fixture mô phỏng nhỏ cho pilot Sơn Tinh – Thủy Tinh; 800 V1 bốn phim trường và 120 ID pilot riêng. Không tạo tài sản mới, không render hàng loạt. Hợp đồng JSON có ví dụ hợp lệ, các trường hợp sai và rules được thực thi bằng Python stdlib.

- [Fixture](../../../qa/fixtures/cinematographer--shot-composition.json)
- Chạy từ gốc repo: python scripts/skill_qa.py --skill cinematographer--shot-composition
- Kiểm đầu ra của bạn: python scripts/skill_qa.py --skill cinematographer--shot-composition --input path/to/handoff.json

Thiếu nguồn hoặc bằng chứng thật thì HOLD; PASS fixture không phải PASS thẩm mỹ, diễn xuất, motion, công bố YouTube hay phim 45 phút. Giữ nguyên dữ liệu/giấy phép/chi phí và mọi kết quả asset scope cũ.
