# Sơn Tinh – Thủy Tinh · V3.1 · HOLD
[Thử ánh mắt dưới mưa](STTT-V3.1.mp4) · 4 giây, 352×352, 24 fps đầu ra. Sơn Tinh ở nửa đầu, Thủy Tinh ở nửa sau. Âm thanh VN-STTT-AU-001. Hai đoạn AI tạo từ hình tham chiếu, mỗi đoạn 12 khung nguồn, có lặp và giữ hình. Chưa thử thoại, bước chân, ghép với xương hoặc thay đổi mô hình V3. Chuyển động còn giật, chi tiết tóc và phụ kiện có thể thay đổi. Chưa duyệt nhận diện hay sản xuất.
 
Chạy `bash cinematic_v3/cast_v31/export.sh assets/vn-sttt/alpha cinematic_v3/cast_v31/cast` từ gốc repo với ImageMagick 6 để tách hai bảng alpha V1 thành sáu PNG (front, three-quarter, close). So sánh ghép lại từng bảng bằng AE = 0. Hai ảnh profile là góc nghiêng mới do AI suy dựng từ CH-001 và CH-002, không phải ảnh chụp xác minh. GitHub dùng WebP alpha cho hai góc mới. Gói ZIP có bản PNG, hai GIF nguồn và preview.sh. Chạy bash preview.sh /đường/dẫn/assets/vn-sttt trong thư mục giải nén.
 
Bước tiếp theo: so sánh khuôn mặt theo góc quay, kiểm tóc và trang sức, thử chuỗi liên tục nhiều khung thực trước khi thử thoại. Giữ toàn bộ trạng thái QA V3.
