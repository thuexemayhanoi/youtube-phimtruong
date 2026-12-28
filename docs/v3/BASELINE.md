# Đối chiếu trước khi dựng V3

[8 khung đối chiếu](../../cinematic_v3/evidence/baseline.jpg) · [10 clip thử, cách 2 giây](../../cinematic_v3/evidence/baseline-tests.jpg) · [phát song song](../../motion_v2/evidence/compare.mp4)

V1 là MP4 1280×720/24 fps gồm 360 hình. Mã [render_sttt_test15.py](../pilots/render_sttt_test15.py) ghép ảnh FX, panel từ MO-011/012, camera 2.5D, hạt, hiệu ứng và âm thanh. Da, râu, tóc, đồng và lũ có chi tiết từ ảnh. V1 không có diễn viên skinned trong shot. V2.1 854×480/24 fps, 360 hình do mesh biến dạng, IK, mặt, shader và plate. Các điểm cắt chung là 0, 36, 82, 120, 158, 176, 240, 278. V1 và V2 được kiểm tra qua MP4, V2 thêm 10 bài thử 240 hình mỗi bài.

- Hình 18 có xoáy thật di chuyển ở V2 nhưng độ đục và bọt kém phong phú. 63, 102 lộ tóc thành hai dải, tay cầm và vai Thủy Tinh cứng, viền cổ cao. 142, 168, 207 mất chất da rám, vai trần, giáp đồng và chi tiết trượng Sơn Tinh. 259, 316 V2 thêm đá đạn đạo và hai đối thủ thật nhưng bề mặt nước còn tuần hoàn.
- Nguyên nhân chính là dùng chung topology và tỷ lệ, lấy màu một hướng chiếu trên mặt, thiếu độ nhám/chi tiết dưới da, sợi mảnh, mép trang phục và phản sáng cùng môi trường. V2.1 che phần đùi sau vạt, không thể dùng nguyên cách đó cho bài đi bộ. Nâng kích thước khung hình không phục hồi dữ liệu này.
- [Điểm và giới hạn V2](../../motion_v2/QA.md). Điểm nhân vật và vật liệu 6/10 của đoạn đối chiếu khác với điểm chức năng rig 8/10. Duyệt riêng chuyển động, nhận diện và hình ảnh.
