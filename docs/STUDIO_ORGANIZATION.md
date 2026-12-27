# Bàn giao pilot

Nhà sản xuất giữ bản tích hợp duy nhất và duyệt merge. Theo thứ tự trong [registry](SKILL_REGISTRY.md), biên kịch nhận thời lượng, đạo diễn nhận beat, quay phim và mỹ thuật làm song song theo shot, VFX nhận cả hai, hậu kỳ nhận frame tiếp xúc, phát hành nhận bản dựng đã duyệt hoặc chỉ lập nháp. Mỗi agent trả riêng khối JSON của mình và ghi chú. Không sửa chung manifest.

Sao chép qa/pilot.json thành plan.json ngoài vùng commit. Đây là đề xuất mới 26 giây, cắt thẳng ở frame 144 và 408, kết thúc trước 624. Không thay animatic 5 shot. Mốc toàn cục tính từ 0 ở 24 fps. ID rút gọn có tiền tố VN-STTT-. Hai giá trị hand ứng với trước/sau khi hạ trượng. Các mảng camera theo thứ tự shot.

Chạy `python3 qa/check.py plan.json` với Python 3.9+ từ gốc kho. Bộ kiểm tra chỉ dành cho bài tập này. Đổi cấu trúc cảnh cần cập nhật test riêng. Khi thay shot, kiểm lại các bộ phận sau. Chưa đủ quyền, bằng chứng media hoặc QA sáng tạo thì HOLD sản xuất dù kiểm tra hồ sơ thành công.
