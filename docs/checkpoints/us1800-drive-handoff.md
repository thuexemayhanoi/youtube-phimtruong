# US1800 Drive handoff (zip nhỏ ≤6,5MB)

- Zip gốc handoff-us1800.zip SHA-256 27e96cffe6fa2161550d72f1f59ddaff49c4171ef4a7d3fce73add0e0ba6a3c6 (giữ nguyên, không xóa; 18 zip cũ us1800-part-* cũng giữ nguyên).
- Chia lại: 56 zip độc lập us1800b-part-01.zip … us1800b-part-56.zip, mỗi zip ≤6,5MB (lớn nhất 6.298.664 byte ≈6,30MB), giữ đường dẫn assets/us-expansion/..., integrity test OK từng zip, tổng file bên trong 2.660.
- Drive riêng tư: youtube-phimtruong/us1800-tam-nho https://drive.google.com/drive/folders/12ssJYh05ibEbr9OeuFrN3gOhvns5n4aK — 57 file (56 zip + SHA256SUMS.txt), dung lượng khớp local, shared:false.
- Trạng thái: CHỜ FILE trên GitHub — Claude tải từng zip (<10MB), kiểm SHA256SUMS.txt, giải nén vào assets/us-expansion/ và push; xác nhận xong mới ghi hoàn thành.
- Luật từ nay: mỗi lô 20-30 tài sản đóng zip ≤6,5MB tải Drive tạm xác minh rồi mới làm lô kế tiếp; manifest ghi CHỜ FILE đến khi có xác nhận trên GitHub.

- Claude 2026-12-29: ĐÃ PUSH đủ 2.660/2.660 file lên `assets/us-expansion/` (56/56 zip và từng file khớp SHA-256; 2.560 WebP giải mã được, 1280x720). QA nội dung giữ nguyên điểm Muse, chưa chấm lại độc lập. Bản Drive tạm chưa xóa.
