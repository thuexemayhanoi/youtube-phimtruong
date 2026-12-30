# V5 • checkpoint nhánh upgrade-motion-v5-neural-cinematic

Nền: `upgrade-motion-v4` (4fec9ca). Phim, điểm và số đo: [QA-REPORT](../../motion_v5/QA-REPORT.md) · [BENCHMARK](../../motion_v5/BENCHMARK.json) · [Hướng dẫn chạy](../../motion_v5/README.md) · [Nguồn và quyền](../../motion_v5/SOURCES.md).

## Đã xong

- Một lệnh từ kịch bản TXT, JSON, Excel ra MP4 có thoại, khẩu hình tiếng Việt, tiếng động, nhạc, phụ đề. Chạy trên CPU, không dịch vụ trả phí.
- Cận mặt và nửa người: LivePortrait trên ảnh thật của Muse. Cảnh quay lưng bước đi: dáng đi người thật của V4, áo mô phỏng vật lý, FastWan2.2 vẽ lại một phần.
- Chạy tiếp sau khi bị ngắt, và sửa một câu chỉ dựng lại cảnh có câu đó: đã thử thật, số đo trong BENCHMARK.
- Thêm diễn viên từ ảnh Muse: đã thử với `VN-WC-CH-0002` (Hưng Đạo mặc giáp), chưa đưa vào kho diễn viên.
- Bảy vòng chấm mù bởi agent riêng. Trạng thái **HOLD**: 7/12 mục đạt từ 7 điểm; khẩu hình, thân người, tóc và áo, độ chân thực 6 tới 6,5; tốc độ 6.
- V1 đến V4 không đổi tệp nào. Không động vào lô Muse, không merge main, không dựng phim dài.

## Làm tiếp, theo thứ tự

1. Chủ repo xem phim, duyệt hoặc chỉ ra chỗ chưa ưng.
2. Nhờ Muse vẽ thêm **góc sau lưng toàn thân** cho mỗi bảng nhân vật: đứng thẳng, hai tay buông, cùng trang phục và khăn mũ với ảnh cận. Thiếu ảnh này cảnh đi phải ghép tay.
3. Thêm diễn viên và bối cảnh có sẵn trên kho P01 bằng `cast/add_actor.py`, `cast/make_back.py`, `sets/sets.json`.
4. Thân và áo ở cảnh cận còn cứng: thử cho FastWan2.2 vẽ nhẹ lại phần áo như ở cảnh đi. `cast/make_back.py --turn` cho thấy mô hình này tự quay người từ ảnh thật khá tự nhiên trong khoảng 3 phút máy, có thể dùng cho cảnh quay lưng.
5. Cử chỉ tay, hai người trong một khung hình, cảnh đánh. Chưa có trong V5.
6. Bấm chạy thử `.github/workflows/motion-v5.yml` sau khi lên `main`; tới giờ chưa chạy lần nào.

## Lưu ý cho người làm sau

- Máy 8 GB chỉ chạy một việc nặng mỗi lúc: khâu vẽ cảnh đi dùng tới 5,9 GB.
- Bản vẽ của mô hình video được lưu riêng (`work/paint`), nên sửa màu, tóc, mép áo, tiếng thì không phải vẽ lại.
- Ảnh mới của nhân vật và bối cảnh phải xem ở mức phóng to trước khi dùng: lỗi trên ảnh gốc sẽ hiện ở mọi khung.
- Muốn cảnh đi đẹp hơn thì sửa bản nháp trong `engine/walk.py` cho giống phim hơn, đừng tăng nét, dệt sợi hay viền sáng ở hậu kỳ.
