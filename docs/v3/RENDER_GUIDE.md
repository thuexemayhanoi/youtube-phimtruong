# Dựng lại cảnh thử V3

Xem [5 phim 55 giây](../../cinematic_v3/evidence/five-tests.mp4) và [bản đối chiếu](../../cinematic_v3/evidence/compare-v1-v2-v3.mp4) trước khi dựng lại. [QA](QA.md) ghi lỗi theo cảnh. Dữ liệu V1/V2 không bị ghi đè. Lệnh dựng ghi đè đầu ra V3 tương ứng nên thử trong worktree riêng khi muốn giữ nguyên bằng chứng.

## Thiết lập

Dùng Python 3.12 trong môi trường riêng với các phiên bản trong [requirements.txt](../../motion_v2/requirements.txt), Mesa EGL, FFmpeg 7.1 có libx264, AAC và drawtext, ffprobe, font DejaVu Sans và Mono. Cần thư mục assets/vn-sttt, assets/MEDIA.csv và motion_v2, gồm lịch sử commit V2.1 nếu chạy lại inventory. Không cần kết nối mạng khi đã có các tệp và thư viện trên máy. ModernGL chọn EGL. Máy thử chạy llvmpipe. Trên máy có thiết bị EGL phần cứng, xác minh GL_RENDERER trước khi đo riêng. Không có benchmark GPU hoặc Actions.

Từ gốc repo, chạy các lệnh cần thiết. Để chỉ xem phim đã có, không cần dựng lại.

```bash
cd cinematic_v3
export PYTHONPATH=".:../motion_v2:${PYTHONPATH}"
export LP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1
python -m characters.lock
python audio/sound.py
python -m motion.verify
python -m motion.test_variants
python -m camera.inspect_path
python -m pipeline.render 1 2 4 5
python -m pipeline.render 3 --profile final
python -m pipeline.delivery dialogue compare reel
python -m pipeline.screen
python audio/verify_sound.py evidence/test-0?.mp4 > evidence/audio-check.json
python tests/check.py
```

Kiểm phim chính bằng `python ../skills/post-production/export-delivery-spec/scripts/film_qa.py evidence/five-tests.mp4 --expect 55 --out evidence/qa/all.json`. Thay đường dẫn và số giây cho mỗi bài. Không dùng profile 16:9 cho đối chiếu ba ô. Xem lại các mốc bằng mắt và nghe kiểm trước khi cân nhắc đổi điểm. Để kiểm lỗi ngã độc lập, chạy `python -m motion.recovery`. Từ gốc repo có thể chạy lại `python cinematic_v3/pipeline/inventory.py`.

## Chạy theo cảnh

- Mỗi lệnh nhận một hoặc nhiều số cảnh. `--profile low` dùng 854×480, mặc định preview 1280×720, final 1920×1080. `--scope` cắt giữa về gần 2,39:1, chọn lại bố cục nếu mất trượng hoặc bàn chân. [Bài kiểm 24 khung](../../cinematic_v3/evidence/review/scope.mp4) dùng 854×358. Không phóng to clip 480p thành phim 720p.
- Mỗi tiến trình giữ context và bộ đệm dựng. Dùng lại bảng hình học, bề mặt, shader và ảnh đã lọc. Từng shot chia thành đoạn tối đa 72 khung. Tệp .part chỉ chuyển thành đoạn dùng được khi kiểm đủ khung. Chạy lại nguyên lệnh sau gián đoạn để dùng lại cache. Không cho hai tiến trình ghi cùng cảnh và profile. Video hoặc nhật ký thiếu, thay đổi hay hỏng sẽ không được tin cậy.
- Khóa theo phiên bản mã, tài nguyên, cấu hình, timeline thoại và checksum. Khi chỉ thay đổi WAV, trộn lại âm với đoạn hình đã lưu. Mã dùng chung thay đổi có thể vô hiệu hóa nhiều khóa. Khóa mới bổ sung SHA cho từng đoạn và FX-016 sau lượt thử. Cache cũ không được tái đánh dấu hợp lệ. Không cần dựng lại các tệp mẫu đã kiểm để xem phim. Đường dẫn .cache/ và WAV trung gian được loại khỏi Git.
- Rừng và đường núi dùng plate xa EN-010/012 cùng địa hình 3D độc lập, cỏ và đá đặt ngoài đường đi. 03 lấy mẫu hình học gần mặt. 04 đổi góc cùng phía trục ở hình 72, 141, 207. 05 dùng mặt nước có độ cao nền 7,9 cm, lên 19,3 cm lúc 5 giây rồi về 13,8 cm lúc 11 giây, chưa tính đỉnh sóng. Núi trồi từ 5,92 tới 8,63 giây, nước bị chặn theo trường chiều cao. Đây là xấp xỉ bề mặt, không giải Navier–Stokes.
- Ánh sáng chính từ trên trái, đổi tông theo giông và sự kiện tại 1,12 / 4,25 / 10,42 / 13 s của 05. Bóng đổ theo lưới. Phản chiếu chỉ dùng thể tích đại diện. 01–02 tracking, 03 dolly và chuyển nét nhẹ, 04 vòng máy và phản ứng theo nhịp đòn, 05 crane, góc thấp và cận 135 mm. Bộ dựng không có GI đầy đủ, mô phỏng vải tự va chạm hoặc tự hiệu chỉnh góc qua vai cho mọi bố cục.

## Chi phí đo được

|Cảnh|Kích thước gốc|Giây dựng|Đỉnh Python MiB|
|---|---|---:|---:|
|01|1280×720|90,813|327|
|02|1280×720|262,057|647,4|
|03 sau sửa|1920×1080|284,460|434,4|
|04|1280×720|210,266|561|
|05|1280×720|362,293|406,2|

Tổng các đoạn hình trong năm bản chọn là 1.209,889 giây. Cộng lượt 03 trước sửa thành 1.307,612 giây. Các tiến trình có chạy đồng thời, tổng này không phải thời gian thực từ đầu đến cuối. RSS là số đỉnh lũy kế từng tiến trình Python, chưa gộp FFmpeg. Chưa tính lượt hình thử, dựng tiếng, ghép phim và QA. [Dữ liệu đo](../../cinematic_v3/evidence/qa/movies.json) và JSON cạnh mỗi MP4 lưu mốc cắt. API và credit phát sinh bằng 0. Không suy ra giá thuê máy. Chưa đủ điều kiện mở rộng thành 45 phút.
