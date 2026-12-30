# Motion V5 • từ kịch bản ra phim, chạy trên máy thường

[Phim thử 15 giây](evidence/V5-HungDao-15s.mp4) · [So sánh V4 và V5](evidence/V4-vs-V5.mp4) · [Chấm điểm](QA-REPORT.md) · [Số đo](BENCHMARK.json) · [Nguồn và quyền](SOURCES.md)

Viết kịch bản, chạy một lệnh, nhận phim MP4 có hình, lời thoại tiếng Việt, khẩu hình, tiếng động, nhạc và phụ đề. Không cần card đồ họa, không gọi dịch vụ trả phí. V1 đến V4 giữ nguyên.

## Chạy

```sh
python3 studio.py --script motion_v5/scripts/hung-dao-15s.json --auto
```

Phim nằm ở `motion_v5/out/`, kèm phụ đề `.srt` và bảng số đo `.qa.json`. Phim mẫu 15 giây mất 28 phút trên máy 2 nhân, 8 GB RAM: mỗi giây phim cảnh cận cần 35 giây máy, mỗi giây cảnh bước đi cần khoảng 5 phút.

| Thêm vào lệnh | Để làm gì |
|---|---|
| `--plan` | Chỉ in danh sách cảnh, vài giây |
| `--quality preview` | Bản nháp 480p, cảnh đi xong nhanh gần gấp đôi: phim mẫu mất 18 phút |
| `--shots S02,S03` | Chỉ dựng vài cảnh |
| `--no-music` | Bỏ nhạc |

**Sửa một câu thoại rồi chạy lại:** chỉ cảnh có câu đó và phần tiếng được làm lại, gần 4 phút. **Mất điện giữa chừng:** chạy lại đúng lệnh cũ, cảnh đã xong được dùng lại.

## Cài một lần

```sh
pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r motion_v5/requirements.txt        # cần Python 3.11 trở lên và FFmpeg
python3 motion_v5/setup_models.py                # tải mô hình mở, khoảng 24 GB
```

Chỉ làm cảnh thoại thì thêm `--face` cho lệnh cuối: tải khoảng 1 GB. Giọng đọc dùng skill `vieneu-tts`: chép skill vào `~/.cache/motion_v5/vieneu-tts` rồi chạy `setup_models.py --voice`. Hai câu trong phim thử đã có sẵn ở `voices/` nên chạy được ngay cả khi chưa cài giọng.

Máy tối thiểu: 8 GB RAM, 30 GB đĩa trống. Cảnh toàn thân cần trọn bộ nhớ, nên đừng chạy việc nặng khác cùng lúc.

## Viết kịch bản

Dạng chữ (`.txt`):

```text
# Tên phim
CẢNH: Đại điện
Lão thần (lo lắng): Bẩm Quốc công, thế giặc mạnh lắm. {3s}
[Hưng Đạo cúi đầu suy nghĩ rồi ngẩng mặt] {3s}
Hưng Đạo (cương quyết): Giặc mạnh, nhưng lòng dân ta mạnh hơn. {5s}
[Hưng Đạo quay lưng bước đi trong đại điện] {4s}
```

Bỏ `{3s}` thì engine tự tính theo độ dài giọng đọc. Excel dùng các cột **Cảnh, Nhân vật, Thoại, Hành động, Cảm xúc, Giây**. JSON xem `scripts/hung-dao-15s.json`. Ba dạng cho ra cùng một phim.

- **Cảm xúc:** lo lắng, suy tư, buồn, tức giận, cương quyết, uy nghiêm, bình thản.
- **Hành động làm được:** cúi đầu, suy nghĩ, ngẩng mặt, gật đầu, lắc đầu, nhìn xuống, bước đi, đi nhanh, chạy. Hành động khác hiện chỉ ra dáng đứng nghe.
- **Đang có:** diễn viên Hưng Đạo, Lão thần; bối cảnh Đại điện. Gọi tên chưa có, engine dừng và báo ngay.

## Thêm diễn viên

```sh
cd motion_v5 && python cast/add_actor.py -h
```

Đưa vào một ảnh của Muse, engine tự cắt nền tới từng sợi tóc, tự tách đầu khỏi áo và ghi vào `cast/cast.json`. Đã thử với Hưng Đạo mặc giáp (`VN-WC-CH-0002`): từ ảnh tới một câu thoại có khẩu hình mất khoảng 2 phút.

**Cảnh quay lưng bước đi cần thêm một ảnh nhìn từ sau lưng.** Không có ảnh này, mô hình tự nghĩ ra một người khác. Ảnh tốt nhất: toàn thân từ đỉnh đầu tới giày, đứng thẳng, hai tay buông, cùng trang phục và khăn mũ với ảnh cận. Engine cắt chính ảnh đó thành áo, đai và đầu cho người đang bước. Ảnh chỉ tới đầu gối vẫn dùng được, nhưng áo do máy vẽ nhiều hơn nên kém giống. Cách rẻ nhất là nhờ Muse vẽ thêm góc này cho mỗi bảng nhân vật, rồi:

```sh
python cast/make_back.py hung-dao --picture sau-lung.webp
```

Chưa có ảnh thì `make_back.py --turn` cho nhân vật tự quay lưng từ ảnh nửa người rồi vẽ vài bản để chọn. Ảnh của Hưng Đạo ghép từ khăn vấn, búi tóc thật trong ảnh cận và phần thân do máy vẽ, có sửa tay, vì mô hình cứ biến khăn vấn thành mũ.

## Thêm bối cảnh

Một ảnh chụp thẳng trục, thấy rõ sàn, tường, trần, đặt vào `sets/` rồi khai trong `sets/sets.json`: `horizon` là hàng điểm ảnh ngang tầm mắt, `vanish` là cột nơi các đường sâu chụm lại. Cảnh đi cần sàn trống, vì bàn ghế trong ảnh phẳng bị kéo dài khi máy quay tiến vào; ảnh đã dọn sàn khai ở `walk_plate`.

## Bên trong

| Bước | Tệp | Cách làm |
|---|---|---|
| Đọc kịch bản, phân cảnh, chọn góc máy | `engine/plan.py` | Hai người đứng đối mặt, máy không vượt trục; hai cảnh liền nhau của một người luôn đổi cỡ |
| Giọng đọc và thời điểm từng âm | `studio.py`, `engine/act.py` | VieNeu-TTS, eSpeak NG, rồi dò lại theo năng lượng âm để môi mở đúng lúc |
| Diễn xuất | `engine/act.py` | JoyVASA nghe giọng ra nhịp đầu; khẩu hình theo âm tiếng Việt; mắt đi trước đầu; chớp mắt, nuốt nước bọt, hít thở, đầu người thật từ V4. Không dùng dao động sin |
| Khuôn mặt | `engine/face.py`, `engine/shot.py` | LivePortrait vẽ đầu, chi tiết da lấy lại từ ảnh gốc; áo và cổ đứng theo thân; râu dài đung đưa trễ theo cằm; lông mày bạc đi theo từng sợi khi nhướng |
| Không khí | `engine/air.py` | Đèn chập chờn, khói hương, bụi trong nắng |
| Dáng đi | `engine/walk.py`, `engine/cloth.py` | Người thật (V4) xoay nốt người rồi bước đi, chân mang ủng dựng sẵn, bàn chân đang chịu lực được ghim xuống sàn. Áo, đai và đầu cắt từ ảnh sau lưng thật, mặc lên áo mô phỏng vật lý, trong bối cảnh 3D dựng từ ảnh; máy quay bám phía sau ở khoảng cách đều |
| Vẽ cảnh đi | `engine/video.py`, `engine/worker.py` | FastWan2.2 vẽ lại lên bản nháp đó, hai bước: người và điện 65%, đầu 30%. Sau đó chỉ sửa nhẹ: trả màu áo và đai về ảnh gốc, đặt lại khăn vấn thật, làm đều độ nét giữa các khung, thêm chút viền đèn, làm mờ nền theo khoảng cách |
| Tiếng | `engine/sound.py` | Tự tổng hợp nền điện, bước chân, vải, nhạc; lời luôn rõ hơn nhạc |
| Kiểm tra | `engine/qa.py` | Khung đứng, nhấp nháy, đúng người, môi theo tiếng, bám người thật, âm lượng. Cảnh lỗi tự dựng lại một lần |

Kiểm tra nhanh, không cần mô hình: `python3 motion_v5/tests.py`.

## GitHub Actions

Kho công khai được dùng máy chuẩn miễn phí, không giới hạn phút: 4 nhân, 16 GB RAM, 14 GB đĩa ([tài liệu GitHub](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)). Vì đĩa nhỏ hơn bộ mô hình video, `.github/workflows/motion-v5.yml` chỉ dựng **cảnh cận và thoại**. Tệp này chỉ chạy khi bấm tay và **chưa chạy thử lần nào**: tốc độ trên máy GitHub chưa biết, vì chip ở đó có thể không có bộ nhân ma trận như máy đã đo. Nút bấm chỉ hiện khi tệp nằm trên nhánh `main`.

## Còn thiếu

- Chưa có cử chỉ tay, chưa có hai người trong một khung hình, chưa đánh nhau, chưa cưỡi ngựa.
- Mỗi bối cảnh cần một ảnh chụp thẳng trục có sàn, tường, trần rõ. Cảnh sông núi ngoài trời chưa làm cảnh đi được.
- Cảnh đi mới có góc nhìn từ phía sau.
