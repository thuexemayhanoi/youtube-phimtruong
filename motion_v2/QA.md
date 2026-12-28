# QA Motion V2 • HOLD tích hợp

[Master Matrix](Matrix.md) · [10 clip và số đo](evidence/videos.json) · [Thời gian thoại, cổ chân](evidence/timing.json) · [Cách chạy](README.md)

## Đánh giá chức năng trên video thử

Điểm tự đánh giá dựa trên khung hình giải mã từ MP4, đối chiếu dữ liệu điều khiển và QA máy. Mỗi trục tối đa 10, gồm phạm vi thao tác 0–3, độ rõ khi xem 0–3, tính liên tục 0–2 và tái sử dụng 0–2. Mốc 7 là dùng được ở bản thử có giới hạn. Không dùng điểm trung bình. Chưa có lượt duyệt nghệ thuật độc lập hoặc nghe kiểm âm trọn vẹn. Điểm này không cấp PASS riêng cho 500 ID.

|Trục|Điểm thành phần|/10|Bằng chứng và giới hạn|
|---|---|---:|---|
|Skeleton Rig|3+2+1+2|8|[02](evidence/test-02.mp4) 1–8s ngồi và đứng, [Blender](evidence/walk.blend) 46 xương, FK thân và ngón, IK hai đoạn, test bảo toàn chiều dài. Vai chưa có trượt xương bả vai.|
|Locomotion|3+2+1+1|7|[01](evidence/test-01.mp4) đi, chạy sau 4,16s, xoay sau 8,64s. [03](evidence/test-03.mp4) lên và xuống bậc cách 29 cm, cao 12,2 cm. Sai lệch cổ chân so với neo dưới 2 mm. Chưa đo xuyên bậc ở mọi đỉnh mũi giày.|
|Facial Animation|3+2+1+1|7|[04](evidence/test-04.mp4) giật mình, mím môi, buồn. Thấy nhướng mày, chuyển gaze, chớp mắt, khóe miệng hạ. Sửa phần trắng mắt xuyên mí, làm tối khoang miệng và bỏ sàn sau mặt. Vẫn cách điệu.|
|Vietnamese Lip Sync|2+2+1+2|7|[05](evidence/test-05.mp4) và [86 sự kiện](evidence/vi.json). Tương quan chéo WAV gốc và AAC giải mã tìm được đúng độ trễ 1,650s. Sáu âm đầu/âm cuối b,m có jaw=0 ở mốc sự kiện. Soát 24 hình đầu lời thoại, dịch tay khỏi môi. Chỉ kiểm giọng tổng hợp vi, chưa căn tự động lời thu ngoài.|
|Motion Blending|2+2+1+2|7|[10](evidence/test-10.mp4) chuyển cử chỉ rồi hai cú nhảy 7–10s. Trộn kênh trước IK, thêm ramp tay vào chạy ở 01 và giữ dịch chuyển gốc khi nối nhảy. Vẫn có nhịp về thế chuẩn giữa đòn.|
|Combat Animation|3+2+1+1|7|[06](evidence/test-06.mp4) thêm bạn diễn, né thấp trước phản đòn. [07](evidence/test-07.mp4) kiếm, [08](evidence/test-08.mp4) giáo rồi gậy ở 5s. Nới khung sau lỗi cắt ngọn. Tay phải dẫn đạo cụ, chưa khóa hai tay hay giải va chạm giữa hai đấu thủ.|
|Physics|3+2+1+1|7|[09](evidence/test-09.mp4) đá chạm nước phát hạt và chìm, nước lên rồi hạ. 10 có nhảy và tiếp đất. Tăng giảm chấn, giới hạn độ văng vạt áo, bổ sung phản sáng và bọt đỉnh sóng. Va chạm đơn giản, đá chưa đẩy mực nước, vải không tự va chạm.|
|Cinematic Camera|3+2+1+2|8|01 tracking, 02 dolly, 04 cận có DOF, 06–08 rung tay, 10 nâng hạ và vòng quanh diễn viên. Hai mẫu phơi sáng ở 07/08/10. Mép sâu và chuyển động nhanh có thể còn viền kép.|

## Kiểm tra dữ liệu và video

- Chạy python checks.py đạt 8/8, gồm đối chứng đổi tên và đổi thời lượng phải bị loại. 124.750 cặp được so sánh trước khi xuất NPZ. Không có cặp dưới 0,002 sau sửa. Cặp sát nhất 002/006 đạt 0,002285 và khác pha bay. Cùng chữ “Tự hào” ở 336 và 417 lần lượt là tay chạm ngực và cười nâng cằm, khác kênh, khác quỹ đạo.
- 500/500 tệp nạp được, kiểm SHA và số mẫu. 20 MP4 chỉ mục đã giải mã, rà ảnh trích từng lưới. Mỗi ID có thay đổi pixel. Bản lưới quá nhỏ để kết luận đủ 500 diễn xuất tự nhiên hoặc phân biệt được bằng mắt. Mở từng ID bằng play.py để duyệt cận, bổ sung đạo cụ và điểm chạm. 0/500 được cấp PASS sản xuất.
- 10 MP4 thử 10 giây, mỗi bản 240 khung khác nhau. CPU llvmpipe, Python 3.12, FFmpeg, H.264 854×480, 24 fps. Render 10,92–39,75 giây/clip. RSS đỉnh tiến trình Python trong các lượt xuất bản cuối tối đa 630 MiB, gồm cache các clip trước cùng tiến trình, không gồm FFmpeg. QA máy không có khung đen, đứng hình hay chớp dồn. Chín clip kiểm hình im lặng có chủ ý. 05 từ −17,5 lên −14,5 LUFS, true peak −1,8 dBTP. Hai khoảng lặng trước và sau thoại có chủ ý. Xem ảnh trích một lần/giây và các cụm khung cận, chưa xác nhận giọng nghe tự nhiên.
