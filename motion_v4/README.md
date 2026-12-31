# Motion V4 • chuyển động người thật

[Phim thử 20 giây](evidence/v4-demo.mp4) · [So sánh cũ và mới](evidence/v4-so-sanh.mp4) · [Nguồn và quyền](SOURCES.md) · [Danh sách clip](manifest.json)

Trạng thái: **HOLD, chờ chủ repo duyệt**. Bộ `motion_v2` và `cinematic_v3` giữ nguyên, V4 chỉ đọc chúng.

## Vì sao bộ cũ như robot

500 động tác MV2 được viết tay bằng công thức. Đo bằng `python measure.py`: 410/410 động tác thân người khựng toàn thân, trung bình 1,4 lần mỗi giây, vì mỗi tư thế trung gian là một điểm dừng. Lưng chỉ gập ở một khớp, hông không nghiêng.

## V4 thay đổi gì

| Phần | Cũ | V4 |
|---|---|---|
| Nguồn chuyển động | Công thức | Người thật diễn, ghi 60 đến 120 khung/giây |
| Lưng | 1 khớp | 3 khớp (`waist`, `ribs`, `spine-3`), hông nghiêng tự do |
| Vai | Cứng theo ngực | Xương đòn riêng |
| Bàn chân | 1 khối | Gập ở mũi chân, gót và mũi thay nhau làm trụ |
| Cẳng tay | Vặn ở cổ tay | Vặn dần dọc cẳng tay |
| Nối động tác | Trộn hai tư thế | Tìm khung khớp nhất rồi tắt dần sai lệch |
| Tóc, khăn | Dao động sin | Lắc theo quán tính của người |
| Tay cầm trượng | Một tay | Hai tay giải lại để nắm đúng cán, tay sau trượt trên cán |

## Dùng

Cần Python 3.12 trở lên, numpy, scipy, pillow, moderngl, Mesa EGL, FFmpeg. Chạy trong thư mục này.

```sh
python tests.py            # kiểm tra nhanh, không cần mạng
python demo.py film        # dựng phim thử 3 cảnh
python demo.py compare     # dựng video so sánh
python build.py /tmp/mocap # tải nguồn và dựng lại toàn bộ data/
```

```python
from stage4 import LiveStage          # nạp trước để đặt đường dẫn
import live
from clips import load
m = load("100s-di-duong-hoang")       # xem manifest.json
live.look(m, [(0, 0, 0), (2, 30, -5)])  # đạo diễn hướng nhìn: giây, quay, ngẩng
st = LiveStage(1280, 720)
pose, c = st.perform(m, 1.5, face=dict(brow=-0.3))
```

Nối hai đoạn ghi gốc bằng `splice.best` rồi `splice.join`, sau đó mới `retarget` để bàn chân được khóa trên cả đoạn dài. Ví dụ trong `build.py`.

## Kiểm tra

- `manifest.json` ghi số đo từng clip. `KY-THUAT-DAT` nghĩa là không xuyên sàn quá 5 mm, khớp nhanh nhất dưới 2.200 độ/giây, chân trụ trượt dưới 80 mm/giây (phân vị 95). Đây là đạt kỹ thuật, **chưa phải PASS diễn xuất**. Mỗi clip mới được xem 4 khung hình.
- `needs_set: true` là động tác cần bối cảnh khớp (bậc thang, ghế, gờ đá), nếu không nhân vật sẽ lơ lửng.
- Tên clip CMU theo mã gốc `người_lượt`, trường `source` mô tả động tác.

## Còn thiếu

- Mặt, tóc, vải và da vẫn là mô hình V3, còn giống CG.
- Bản ghi không có ngón tay và nét mặt. Hai phần này do `live.py` sinh ra.
- Chưa có thoại khớp môi trên V4. Chưa thử hai nhân vật chạm nhau. Thủy Tinh dựng được bằng `blue=True`, chưa kiểm hình.
- Hai người đánh nhau cần bản ghi đôi hoặc dàn dựng riêng.
