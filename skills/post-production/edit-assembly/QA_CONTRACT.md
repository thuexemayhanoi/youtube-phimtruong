# Kiểm thử hợp đồng edit-assembly

Phạm vi: đoạn animatic kế hoạch 26s; không chứng nhận full film

Đọc [SKILL.md](SKILL.md) trước. Fixture mô phỏng nhỏ cho pilot Sơn Tinh – Thủy Tinh; 800 V1 bốn phim trường và 120 ID pilot riêng. Không tạo tài sản mới, không render hàng loạt. Hợp đồng JSON có ví dụ hợp lệ, các trường hợp sai và rules được thực thi bằng Python stdlib.

- [Fixture](../../../qa/fixtures/post-production--edit-assembly.json)
- Chạy từ gốc repo: python scripts/skill_qa.py --skill post-production--edit-assembly
- Kiểm đầu ra của bạn: python scripts/skill_qa.py --skill post-production--edit-assembly --input path/to/handoff.json

Thiếu nguồn hoặc bằng chứng thật thì HOLD; PASS fixture không phải PASS thẩm mỹ, diễn xuất, motion, công bố YouTube hay phim 45 phút. Giữ nguyên dữ liệu/giấy phép/chi phí và mọi kết quả asset scope cũ.
