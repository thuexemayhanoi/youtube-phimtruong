# Thứ tự triển khai

1. Khóa V1, V2.1, lập chỉ mục tệp và trạng thái 500 chuyển động. Không đổi dữ liệu nguồn.
2. Khóa mặt, tuổi, dáng, tóc, trang phục và vật cầm theo CH, EXPR và MO. Dựng thử lại cùng pose theo hai cách. A dùng lưới V2, B chờ I2V được phép, C kết hợp hình học 3D độc lập với tham chiếu ảnh, bóng, nước và môi trường. Đối chiếu A/C trước khi xuất.
3. Dùng bước chân và điểm chạm chung cho IK, bụi và Foley. Căn âm vị từ callback tiếng Việt. Đặt camera phía +Z ở các cảnh đối đầu. Cập nhật ánh sáng tại tác động.
4. Thử hình 480p, xuất 720p thật ở 24 fps và đo chi phí. Thử 1080p nếu đủ tài nguyên. Lưu đoạn rời có thể tiếp tục. Chỉ chạy lại phần bị thay đổi.
5. Kiểm 240 + 240 + 240 + 240 + 360 hình, thời gian, âm lượng, đầu giữa cuối từng shot và 16 tiêu chí. Lưu bằng chứng lỗi trước và sau sửa. Giữ HOLD khi bất kỳ ngưỡng riêng nào chưa đạt, hình thua V1, hoặc thiếu bằng chứng. Không merge và không dựng phim dài.
