# Lệnh triển khai Motion V6 — diễn xuất cơ thể tự nhiên, QA ≥ 8/10

Thực thi trọn quy trình sửa code, chạy thử, xem phim, sửa lỗi, chấm lại và push kết quả. Đây là nhiệm vụ triển khai. Điểm 8 là mục tiêu, chưa phải kết quả.

## Lấy mốc và bảo vệ công việc cũ

1. Mở thuexemayhanoi/youtube-phimtruong, fetch và đọc AGENTS.md, README.md, Bible, Matrix, docs/PROGRESS.md, qa/BOARD.json, motion_v5/{README.md,QA-REPORT.md,BENCHMARK.json,SOURCES.md}. Kiểm tra công việc đang chạy, dùng checkpoint.py claim/release cho các ID thực hiện. Tạo nhánh upgrade-motion-v6-natural-body từ upgrade-motion-v5-neural-cinematic hoặc tiếp tục nhánh V6 đã có sau khi kiểm tra nguồn. Không ghi đè thay đổi của người khác, không force push, không merge main.
2. Dùng V5 làm nền, giữ mocap người thật V4 và kết quả V1–V5. Đặt phần mở rộng trong motion_v6, tái dùng engine V5 qua adapter hoặc cờ mặc định tắt. Kiểm tra cache theo phiên bản, seed, nguồn chuyển động và thông số. Giữ lệnh V5 hoạt động. Không thay ảnh, lời, nhịp cắt hay camera để che lỗi khi so sánh.
3. Chạy python3 motion_v5/tests.py và python3 studio.py --script motion_v5/scripts/hung-dao-15s.json --plan. Xem bản evidence sau sửa môi và đai đỏ. Ghi SHA, thông số và lỗi theo timecode. Điểm vòng 7 trước hai sửa cuối là thân 6, dáng đi 7, tóc/râu/áo 6,5, khẩu hình 6,5 và chân thực 6,5. Đo lại mốc hiện tại.

## Sửa theo thứ tự ưu tiên

- **Thân, vai và cổ**. Lần theo engine/act.py, shot.py, face.py và dữ liệu điều khiển. Đồng bộ theo thời gian thực của khung hình. Truyền chuyển động từ điểm tựa qua hông, cột sống, lồng ngực, xương đòn, cổ đến đầu. Giữ chiều dài xương và giới hạn khớp. Khi cúi, thân trên phải tham gia. Khi ngẩng có giảm tốc và ổn định. Hơi thở làm đổi hình vai, cổ áo và nếp ngực theo câu thoại. Hai vai có độ lệch tự nhiên. Loại bỏ dịch nguyên mảng chân dung, rung ngẫu nhiên và dao động lặp đều.
- **Tay và diễn xuất**. Thêm cử chỉ có chủ đích từ vai qua khuỷu đến cổ tay và ngón. Có chuẩn bị, chuyển trọng lượng, điểm nhấn và thả lỏng. Dùng chuyển động tham chiếu có quyền, giải IK khi cần giữ tiếp xúc. Kiểm tra bàn tay không xuyên áo, biến dạng hoặc thừa ngón. Để người nghe phản ứng bằng mắt và tư thế trước khi đáp.
- **Dáng đi**. Trong walk.py, xác định pha tiếp đất theo vận tốc và cao độ gót/mũi ở hệ tọa độ sàn. Giữ điểm tì trong pha chịu lực, chuyển gót sang mũi rồi nhả khóa mềm. Phối hợp xoay hông và vai ngược chiều, vung tay đối chân, gối mềm và trọng tâm chuyển sang chân trụ. Giữ tiếp xúc bóng, giày và âm bước chân. Tách chuyển động camera trước khi đo trượt. Không khóa cứng cả bàn chân lúc nhấc gót.
- **Vải, râu và tóc**. Kiểm tra cloth.py, cutout.py và khâu ghép. Neo cổ áo, vai, thắt lưng, chân tóc và chân râu vào đúng bộ phận. Tạo nếp nén và kéo theo tư thế, chuyển động trễ có giảm chấn theo gia tốc cho tay áo, tà áo, tóc và râu. Râu đi theo hàm khi nói. Kiểm tra che khuất, xuyên thân, viền sáng, tóc trong suốt và đai đỏ lóe ở 11,1 giây.
- **Mắt, mặt và tiếng**. Giữ đúng người, hướng nhìn và giới hạn góc mặt V5. Mắt dẫn hướng, đầu và thân theo sau tùy hành động. Chớp mắt theo diễn xuất. Phối hợp môi, hàm, má, cằm theo âm vị tiếng Việt, giữ các âm khép miệng. Sửa giật một khung mà không làm trễ thoại. Nghe lại thoại, tiếng vải và bước chân. Không dùng tiếng động để che lỗi hình.

## Cảnh nghiệm thu

| Mẫu | Điều cần quan sát |
|---|---|
| S01, 0–3 giây | Lão thần lo lắng, lấy hơi, vai và cổ áo phản ứng khi nói |
| S02, 3–6 giây | Hưng Đạo nghe, cúi và ngẩng, mắt, cổ, vai và ngực chuyển động nối tiếp |
| S03, 6–11 giây | Lời đáp có trọng lượng, môi, hàm và râu khớp, nếp áo thay đổi |
| S04, 11–15 giây | Đi xa máy, trọng tâm và tay chân phối hợp, áo và bóng tiếp đất hợp lý |
| T01, 5 giây | Trung cảnh cố định, đưa một tay lên ra hiệu dừng rồi hạ xuống, thấy rõ ngón và khuỷu |
| T02, 6 giây | Toàn thân máy cố định, đứng, bước ba bước, dừng và ổn định, thấy trọn giày |
| T03, 5 giây | Đổi diễn viên hoặc phục trang, nghe rồi quay nhẹ và đáp, kiểm tra khả năng tái sử dụng |

Giữ bốn cảnh gốc thành phim riêng 15 giây. T01–T03 là bài thử bổ sung. Thiếu dữ liệu phải ghi rõ phần chưa kiểm chứng. Không dùng cùng một đoạn diễn lại cho mọi tình huống.

## Cách chấm và bàn giao

1. Thêm test hồi quy cho khóa chân, trục khớp, đồng bộ thời gian, giới hạn góc, cache và chuyển động phụ. Thử chủ động đưa lỗi trượt chân, bật môi và áo đứng yên vào bản test để kiểm tra bộ phát hiện. Soi từng khung ở điểm tiếp xúc. Mục tiêu trượt dư mỗi lần tì ≤ 2 px quy về chiều cao 512 px sau bù camera, tiếng bước lệch ≤ 2 khung ở 30 fps. Ghi sai số, độ tin cậy và đánh dấu chưa đo được nếu bị che. Kiểm tra khung đứng, nhấp nháy và biến dạng, không đánh lỗi khoảng lặng có chủ ý.
2. Dựng A/B ẩn nhãn với cùng âm thanh, bố cục, FPS và kích thước. Xem ở tốc độ thật, sau đó 0,25× và từng khung. Mời người hoặc agent độc lập chấm từng cảnh theo các mục thân–vai–cổ, tay, dáng đi, tiếp xúc, vải, tóc/râu, mắt–biểu cảm, khẩu hình và chân thực tổng thể. Chấm riêng từng mục có thể thấy. 6 = cứng rõ, 7 = còn lỗi thấy khi xem thường, 8 = tự nhiên ở tốc độ thật, chỉ lộ lỗi nhỏ khi soi, 9 = khó phát hiện ngay cả khi xem chậm. Ghi lý do và timecode. Mục khuất ghi N/A kèm lý do, bắt buộc có cảnh khác chứng minh.
3. PASS chuyển động khi từng mục áp dụng ở từng cảnh ≥ 8, đủ bằng chứng và đánh giá độc lập, không lỗi tiếp xúc, sai nhận diện hoặc giật hình nghiêm trọng. Giữ báo cáo 12 mục V5 riêng, không gộp tốc độ render vào điểm diễn xuất. Thiếu người chấm hoặc có mục dưới ngưỡng thì HOLD. Sửa đúng cảnh, chạy lại hồi quy và chấm lại bản cuối. Không tự nâng điểm.
4. CPU, không mua dịch vụ hay dùng API AI ngoài. Máy 8 GB chỉ chạy một tác vụ nặng. Preview 480p, nghiệm thu cùng độ phân giải và FPS bản đối chứng. Đo RAM, đĩa, thời gian từng cảnh và toàn phim, so với mốc 1.687,7 giây trên 2 vCPU. Chỉ chạy Actions sau khi kiểm tra runner, dung lượng mô hình và chi phí. Không chạy trùng, không render hàng loạt.
5. Push code, tests, lệnh tái lập, báo cáo trước/sau, bảng điểm từng cảnh, lỗi còn lại, checkpoint và liên kết video thực theo quy tắc lưu trữ của repo. Xác minh SHA trên remote, trả link nhánh, phim 15 giây, A/B và ba bài thử. Nếu bị chặn, vẫn lưu phần đã kiểm chứng và nêu đúng bước còn thiếu. Chờ chủ repo duyệt trước khi gộp hoặc sản xuất phim dài.
