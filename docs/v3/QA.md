# Duyệt hình và tiếng • V3

[Phim thử 55 giây](../../cinematic_v3/evidence/five-tests.mp4) · [Đối chiếu ba bản](../../cinematic_v3/evidence/compare-v1-v2-v3.mp4) · [16 điểm từng cảnh](QA_REPORT.csv) · [Master Matrix](MASTER_MATRIX.csv)

**HOLD cả năm bài thử.** Đã xem chuỗi hình thu nhỏ từ MP4, hình đầu, giữa và cuối 15 shot, ảnh chọn cỡ gốc và nghe bản trích mono của cả 55 giây. Đây là tự đánh giá phục vụ dựng thử. Chưa duyệt bởi đạo diễn độc lập hoặc kiểm âm phòng chiếu. Chỉ chấm trục áp dụng. Khi cảnh có thoại dùng tiêu chí khẩu hình. Đối chiếu cột required riêng từng trục. Điểm tổng thể là nhận xét độc lập, không bù các trục thấp.

|Cảnh|Dải hình từng shot|Tất cả khung theo thứ tự|Hình kiểm|Điểm tổng thể|Nhận xét chính|
|---|---|---|---|---:|---|
|[01 Rừng](../../cinematic_v3/evidence/test-01.mp4)|[01](../../cinematic_v3/evidence/qa/contact-01.jpg)|[240](../../cinematic_v3/evidence/qa/timeline-01.jpg)|[F041](../../cinematic_v3/evidence/qa/frame-01-041.jpg)|6,5|Chân trụ và dừng xoay đầu đọc được. Nền xa đi chậm, đuôi tóc còn đơ.|
|[02 Chạy](../../cinematic_v3/evidence/test-02.mp4)|[02](../../cinematic_v3/evidence/qa/contact-02.jpg)|[240](../../cinematic_v3/evidence/qa/timeline-02.jpg)|[F109](../../cinematic_v3/evidence/qa/frame-02-109.jpg)|6,5|Tăng rồi hãm tốc, phần thân ít nhún, đất đá nằm ngoài dải đặt chân.|
|[03 Thoại](../../cinematic_v3/evidence/final/test-03.mp4)|[03](../../cinematic_v3/evidence/qa/contact-03.jpg)|[240](../../cinematic_v3/evidence/qa/timeline-03.jpg)|[F161](../../cinematic_v3/evidence/qa/frame-03-161.jpg)|6|Có khoảng ngừng và phản ứng mắt. Giọng còn máy, vai cổ chưa hòa da.|
|[04 Đối đầu](../../cinematic_v3/evidence/test-04.mp4)|[04](../../cinematic_v3/evidence/qa/contact-04.jpg)|[240](../../cinematic_v3/evidence/qa/timeline-04.jpg)|[F054](../../cinematic_v3/evidence/qa/frame-04-054.jpg)|6|Tiếng vào đúng ba nhịp, cách trả về thế thủ lặp, chưa thấy đủ lực bật ngược.|
|[05 Đại chiến](../../cinematic_v3/evidence/test-05.mp4)|[05](../../cinematic_v3/evidence/qa/contact-05.jpg)|[360](../../cinematic_v3/evidence/qa/timeline-05.jpg)|[F069](../../cinematic_v3/evidence/qa/frame-05-069.jpg)|6,5|Sóng và núi có hình khối, nước phản chiếu gần đúng. Tia sét nền cố định, sóng có đỉnh nhọn, trượng che mặt ở F120.|

## So sánh cùng đoạn 15 giây

Các điểm dưới là ước lượng thị giác trên đoạn pilot, tách khỏi điểm kỹ thuật motion. Ba cột video dùng cùng điểm cắt, nội dung cảnh 05 theo kịch bản mới. Đoạn mở V3 có cả hai người trên sông. V1 và V2.1 mở bằng xoáy nước. Bản ghép dùng tiếng V3, ba ô 640×360 và nhãn. Không so độ phân giải qua bản thu nhỏ.

|Trục /10|V1|V2.1|V3|
|---|---:|---:|---:|
|Độ chân thực|8,5|6|6|
|Nhận diện theo CH|8|5|7|
|Diễn xuất hình thể|N/A|7|6,5|
|Ánh sáng|8|7|7|
|Hiệu ứng|7|7|6,5|
|Tổng thể|7|6|6,5|

V1 phụ thuộc ảnh gốc, không có khớp diễn viên để chấm hình thể. V3 gần CH hơn ở vai, trâm, áo và trượng. Tông người vẫn giống CG. Chưa có lưới mặt khớp nhiều hướng, vật liệu scan, mô phỏng tóc và vải đạt chuẩn phim, diễn viên lồng tiếng hoặc nguồn I2V miễn phí có kiểm soát. Không cấp PASS. Không chuyển 500 motion sang trạng thái mới. Các điểm hình ảnh này không thay đổi hồ sơ QA lịch sử V1 hay V2.

## Đo máy và sửa lại

- [Mốc thời gian và SHA-256](../../cinematic_v3/evidence/qa/movies.json), [1.320 hàng chỉ số hình](../../cinematic_v3/evidence/qa/frames.csv), [đo âm thanh sau ghép](../../cinematic_v3/evidence/audio-check.json), [kiểm phim tổng](../../cinematic_v3/evidence/qa/all.json). Mỗi clip có đủ số khung phân biệt, không phát hiện đen, đứng hình hay chớp dồn. Đã sửa metadata bản ghép đầu từ 54,958333 giây thành 55 giây theo CFR. Không kéo dài hoặc lặp shot. Cả năm bản AAC khớp WAV theo tương quan. Mốc thoại lệch một mẫu so với 91.200 mẫu dự kiến.
- [Hình thoại trước và sau](../../cinematic_v3/evidence/review/03-change.jpg). Sau lượt 720p 97,723 giây, bổ sung sợi, hoa văn trâm, phản sáng giác mạc và điều chỉnh khoảng cách máy. Render lại ở 1080p, hạ mẫu cho cuộn 720p. Chưa đạt diễn xuất người thật.
- [Kiểm rig](../../cinematic_v3/motion/measurements.json) trên 1.920 lượt pose, kể cả đối thủ ngoài khung. Lệch neo dưới 0,001 mm, dịch chuyển lớn nhất trong khoảng gần sàn 0,052 mm. Đó là đo trên điều khiển và thân mesh, không bảo đảm mọi đỉnh vải luôn chạm đúng. Khoảng cách đỉnh gần nhất giữa đầu hai trượng 1,731–2,142 mm. Hình chiếu X chồng 7–8 mm nên chưa xác nhận va chạm vật rắn.
- [Ngã và đứng dậy A/B](../../cinematic_v3/evidence/review/slip.mp4) là bài kỹ thuật ngoài 55 giây. Lượt đầu gối phải đi xuyên mặt sàn 49,4 mm ở khung 48 khi cổ chân nâng sát hông. Giảm độ nhấc chân từ 91 còn 26 mm. [Sau sửa](../../cinematic_v3/motion/variants.json) khoảng hở nhỏ nhất 0,54 mm, xem [khung 47–48](../../cinematic_v3/evidence/review/slip.jpg). Chưa xác nhận chuyển trọng lượng tay. Mười lăm cấu hình đi, ngã, nhảy và tám lớp cảm xúc là điều khiển bổ sung, không phải ID thư viện mới.
