# Motion V2 • sân khấu thử diễn CPU

Chạy lệnh trong thư mục này với Python 3.12, FFmpeg, Mesa EGL và các gói trong requirements.txt. Dùng môi trường riêng. Dữ liệu cơ thể đã đóng gói, dựng hình không cần mạng. Test nền bằng `python checks.py`. Hệ trục mét, Y lên, +Z trước, +X bên trái diễn viên. Góc độ. Pose tay tương đối vai, bàn chân neo trong thế giới. `rig.solve` trả phép biến đổi bind → thế giới, `rig.skin` trả đỉnh sau biến hình mặt và skinning. `speech.synth` xuất WAV và timeline âm vị đồng thời qua callback eSpeak NG tiếng Việt, giọng máy dùng thử.

## Nguồn

actor.npz là dữ liệu dẫn xuất từ MakeHuman hm08, [commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data), CC0 theo từng header và license trường weights. © 2020–21 Data Collection AB, Joel Palmius, Jonas Hauquier, tác giả gốc Manuel Bastioni. [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Không kèm mã MakeHuman. Để đóng gói lại, lấy các file trong sources.txt dưới makehuman/data tại commit trên vào một thư mục phẳng, kiểm SHA256 với sources.sha256 rồi chạy `python prepare.py /đường/dẫn/thư/mục`. Hình học nhân vật dùng shader trang phục stage.py. Bản diễn thử cách điệu, chưa phải diễn viên photoreal. Không có quyền thương mại mới nào được xác nhận cho plate của repo.

## Kho chuyển động

[Master Matrix](Matrix.md) liệt kê các lô 25 ID. Mỗi NPZ chứa một mảng cho từng kênh ở 24 Hz, có cả key đầu và cuối. Ví dụ đọc khung 18:

```python
import numpy as np
from rig import solve, skin
with np.load("batches/01/MV2-002.npz") as data:
    controls = {key: values[18] for key, values in data.items()}
skeleton = solve(controls)
mesh = skin(skeleton, controls)
```

Nguồn biên đạo trong scores/ theo thứ tự ID. Mỗi từ gồm tay trái, tay phải (HAND, in hoa là nắm), thân (BODY). Vũ khí dùng thêm hướng BLADE. Nét mặt gồm hai nhóm kênh tách bằng dấu /, mã kênh là chỉ số cơ số 22 của FACE_KEYS, theo sau là giá trị phần mười hoặc góc độ. Cử chỉ với đồ sinh hoạt là diễn câm, cần gắn đạo cụ theo cảnh. Chỉnh score rồi chạy lần lượt:

```sh
python audit.py
python atlas.py 1 20
python review.py 1 20
```

Audit so khớp từng đôi trên 17 mốc thời gian chuẩn hóa bằng 1 − cosine của dịch chuyển khớp, hướng đầu, biến dạng mặt, ánh mắt và vũ khí. Chặn <0,002. Sau khi chỉnh 7 cặp, cặp duy nhất dưới 0,01 là đi và chạy (002/006, khác pha bay và quỹ đạo tay). Không dùng tốc độ hay tên để phân biệt. Lưới MP4 kiểm nhanh nén mỗi score về 2 giây ở 12 mẫu/s, 5 hàng × 5 cột theo ID. Đây là chỉ mục chẩn đoán. Clip chứng minh 24 fps nằm riêng. pixels.json đếm pixel có biên độ thay đổi >22 trong ô sau giải mã. Phép thử này phát hiện ô tĩnh, không xác định ý nghĩa động tác hay gán điểm diễn xuất.
