# Diễn viên và đạo cụ V3.0

[Hồ sơ nhận diện](../../docs/v3/CHARACTER_BIBLE.md) · [Khóa nguồn](references.json) · [Kiểm hình đầu trượng](evidence/regalia.jpg)

## Cách chạy

Từ `cinematic_v3`, đặt `PYTHONPATH=.:../motion_v2` trong môi trường đã cài phụ thuộc V2. Chạy `python -m characters.lock` kiểm tra SHA-256 bộ ảnh. Chạy `python -m characters.check_regalia` để kiểm lưới và kết xuất đầu trượng ở 0°, 42°, 83°. Sáu hình cùng dùng một hướng đèn, không gian Y lên theo mét. Góc bên hông là hình dựng để duyệt, chưa có ảnh nguồn xác nhận chính xác mặt cắt của vật.

`ActorStage(w, h, samples)` mở EGL. Tái sử dụng một stage qua các khung. Gán thời gian giây vào `time`, mức ướt vào `storm`, đèn chớp vào `flash` và độ ấm vào `warmth` từ 0 đến 1. Với từng diễn viên, gọi `tr = stage.actor(c, blue)`, rồi `weapon(stage, tr, c, kind)` nếu cầm trượng. Một lượt `stage.draw` dùng chung bộ đệm chiều sâu cho cả hai vai. Hình học phục trang đã ở trong actor. Thêm dải vải cũ của V2 sẽ làm chồng tóc và tà áo.

## Cơ thể và tạo hình

- Nguồn lưới, 46 xương, trọng số, 17 hình thái mặt và giấy phép CC0 của cơ thể theo [Motion V2](../../motion_v2/README.md). Mỗi vai giữ một biến thể lưới ở tư thế gốc với sống mũi, cằm, gò má, ngực và bắp tay riêng. Bắp tay đổi khối theo góc khuỷu. Chân giữ nguyên kích thước lưới V2 để khớp phép đo đế chân. Quai dép là màu bám trên lưới.
- Màu da mặt lấy theo tọa độ bề mặt trước biến dạng từ CH-001 và CH-002-EXPR. Đồng tử và mống mắt nằm trên cầu mắt xoay riêng dưới mí chuyển động. Độ lồi giác mạc, vân mống mắt và điểm sáng được tính gần đúng. Điểm sáng chưa phản chiếu toàn bộ môi trường.
- Da dùng phản xạ vi bề mặt GGX, Fresnel Schlick, nhiễu sắc tố, hạt mồ hôi, chi tiết pháp tuyến thủ tục và ánh sáng khuếch tán vòng qua đường viền. Tán xạ dưới da chỉ là xấp xỉ màu ở vùng chuyển sáng. Ảnh tham chiếu còn bóng sáng gốc. Chưa có bản quét da, bản đồ tán xạ hay vật liệu PBR hiệu chuẩn.
- Tóc sau đầu gồm 108 hoặc 129 lọn cong và 40 lọn mai. Chân tóc theo hộp sọ, đuôi chịu gió trễ pha theo chiều dài và bị giới hạn sau vai trong hệ ngực. Râu bám theo mặt. Chưa có chuyển động từng sợi râu hay giải quán tính động lực học toàn bộ tóc.
- Vạt áo tách quanh hai chân, tay áo và giáp tay bám theo đoạn chi. Khăn vai nối qua lưng, tà trước bám chuyển động đùi. Nếp gấp và gió được tính theo thời gian tuyệt đối để kết quả không phụ thuộc thứ tự render. Đây là biến dạng có ràng buộc đơn giản. Chưa giải tự va chạm vải, độ giãn và lực cản nước. Cần soi mép vai, gối gập, đường nối cổ, ngón tay và vành mí ở cận cảnh.
- Đất lấy mẫu CL-004, có bóng tiếp xúc hai cặp chân và nhiễu sỏi. Nước dùng tia phản xạ với hai khối gần đúng theo cổ chân. Núi trồi nhận màu từ lưới địa hình cùng pháp tuyến nhiễu nhiều tỷ lệ. Ánh sáng có bóng chiều sâu 1.536² và lấy mẫu 3×3. Chưa có chiếu sáng toàn cục hay mô phỏng chất lỏng thể tích.

## Liên tục phục trang

Mẫu dưới đây lấy trung vị RGB vùng 17×17 pixel quanh tọa độ (x,y) trên JPG CH-001 hoặc CH-002 2048×1152, gốc trái trên. Đây là màu quan sát trên ảnh đã chiếu sáng. Các mảng không được hoán đổi giữa hai vai. Khi ướt tối đa, màu giáp tay, tay áo, đai và vạt quần nhân thêm 0,86, độ bóng lọn tóc tăng từ 0,11 lên 0,28. Không đổi hình dáng, tuổi, bên đeo đồ hay thay trang phục trong năm clip.

|Vai|Khăn vai|Vạt dưới|Mẫu da|Chi tiết 1|Chi tiết 2|
|---|---|---|---|---|---|
|CH-001|#344431 (475,380)|#453424 (260,923)|#b76a44 (1593,428)|#916d52 (385,373)|#382516 (1658,95)|
|CH-002|#25454a (426,334)|#0f2c3a (224,883)|#7e645a (1624,217)|#35505a (389,379)|#1e3b42 (151,477)|

## Trượng ở cảnh 04 và 05

Giữ nguyên trạng thái lành lặn, cầm tay phải. Sơn Tinh dùng PR-001, đĩa đồng tỏa tia phía sau đỉnh núi. Thủy Tinh dùng PR-002, thủy long xanh có hai khoảng rỗng. Chuôi gỗ tiện đường kính nắm 32 mm, từ điểm nắm đến đuôi 531 mm và đến tâm quy ước va chạm 1.038 mm. Chiều dài cả trượng xấp xỉ 1,64 m. Đây là tỷ lệ dựng theo nhân vật thử.

`regalia.py` dựng phù điêu hai mặt từ đường bao vẽ tay, trường khoảng cách, sống nổi theo họa tiết và màu lấy từ ảnh PR. Đầu núi có 9.382 đỉnh, 18.760 tam giác. Đầu rồng có 7.686 đỉnh, 15.376 tam giác. Đã kiểm từng cạnh đầu trượng có đúng hai tam giác kề. Bề dày lớn nhất xấp xỉ 85 mm và 70 mm. Nét khắc mảnh và vân hông còn thô khi soi sát. Điểm chạm theo điều khiển tay và trục trượng. Đo khoảng cách tâm riêng với khoảng cách bề mặt, chưa có giải va chạm cứng.

**HOLD hình ảnh và diễn xuất** cho tới khi kiểm đủ video, tỷ lệ và độ thật so với V1. Bốn kiểm thử hợp đồng character-identity-sheet, costume-design, material-palette và prop-design đã chạy trên fixture. Kết quả đó chỉ xác nhận quy trình dữ liệu. Quyền ảnh tham chiếu theo hồ sơ gốc của dự án, không bổ sung xác nhận quyền khai thác thương mại.
