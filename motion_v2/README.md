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

## Blender 4.3

Mở [walk.blend](evidence/walk.blend) hoặc [surprise.blend](evidence/surprise.blend), chọn Performer và chạy timeline. Tạo file mới từ bất kỳ ID nào:

```sh
python export.py batches/01/MV2-002.npz /tmp/my-walk.blend
```

Exporter gọi Blender ở chế độ nền, tạo hệ 46 xương cha con, nhóm đỉnh, modifier Armature, action FK sau khi giải IK, 17 shape key và action mặt. Chuyển Y lên thành Z lên, +Z trước thành −Y. Kiểm đầu xương ở khung cuối với ma trận Python (sai số <0,1 mm). Bản Blender phục vụ retarget và sửa đường cong. Vật liệu là màu nháp. Mắt rời, hướng con ngươi, vũ khí, tóc, vạt áo, ánh sáng và môi trường của stage.py chưa chuyển sang Blender. Không phải rig IK tương tác trong Blender.

## Cảnh thử

Từ thư mục motion_v2 với assets/vn-sttt đã checkout đầy đủ. Cần FFmpeg kèm drawtext, libx264, Mesa EGL OpenGL 3.3. Trên máy nhiều nhân có thể giới hạn LP_NUM_THREADS=3 và OPENBLAS_NUM_THREADS=1. Gói espeakng-loader chỉ cần khi dựng thoại. Các lệnh render ghi lại evidence, hãy dùng bản sao nếu muốn giữ nguyên bằng chứng.

```sh
python film.py 1 2 3 4 5 6 7 8 9 10
python film.py 11
sh compare.sh
python diagnostics.py
python verify.py
```

- 3D chạy bằng Python, NumPy, SciPy và ModernGL, renderer thử Mesa llvmpipe. Không gọi API. Rig 3D dùng dữ liệu riêng. physics.py giải chuỗi Verlet cho tóc và vải, mặt nước dạng hàm sóng, hạt bắn và đá va chạm mặt nước/sàn. Không mô phỏng chất lỏng thể tích hay va chạm toàn thân. Điều khiển vũ khí theo tay phải.
- 2.5D dùng plates.py để cắt cảnh nền, làm mờ và dịch lớp sau. Bộ dựng 2.5D V1 giữ nguyên tại docs/pilots/render_sttt_test15.py. Chỉ ghép hình khi dựng, không suy xương từ ảnh. Nguồn nội bộ CL-001/002, FX-002/005/008/016/019, âm thanh V1 (AU-001/002/004 và SFX), không thêm nhạc.
- Quay 854×480 gốc, không upscale. Camera 3D, DOF xấp xỉ bằng độ sâu với 04/05/10 và cận pilot, blur chuyển động bằng 2 mẫu cách 1/96 giây ở 07/08/10. Scene 03 cắt sang bộ bậc xuống ở giây 5, scene 08 đổi vũ khí ở giây 5. 09 clip không tiếng dành để kiểm hình. Thoại thử 05 và pilot có âm thanh.
- [QA](QA.md) · [Số đo từng file](evidence/videos.json) · [Sai số neo và thời gian thoại](evidence/timing.json). Không kết luận PASS nghệ thuật từ QA máy.

Xem một ID riêng ở tốc độ gốc, không cần plate hoặc Blender, bằng `python play.py batches/15/MV2-363.npz /tmp/surprise.mp4`. File đích phải mới. Chạy lệnh từ motion_v2. Trình xem dùng NPZ, còn bộ dựng cảnh film.py lấy trực tiếp score liên tục để lấy mẫu dưới khung hình.

## Lượt kiểm tra chuyển động 24 Hz

Đường dẫn trong manifest và lệnh dưới đây tính từ motion_v2. Bộ kiểm tra giải trực tiếp mọi mẫu NPZ, không đo từ thông số chuyển động mong muốn. Ảnh lưới 12 Hz cũ là lịch sử trước sửa. Để dựng lại lô 01 và rà từng khung, chạy lần lượt:

```sh
python probe_tracks.py 1
python reels.py 1
python screen.py 1
```

Mỗi video motion.mp4 ghép 25 ID tuần tự ở tốc độ gốc. cuts.json dùng số khung từ 0, mốc cuối loại trừ key biên. screening.json ghi điểm kỹ thuật cho từng ID. Điều kiện bắt buộc gồm khớp SHA của NPZ, số mẫu, vị trí mốc, giải mã trọn MP4 854×480/24 fps yuv420p. Mỗi mục sau được 1 điểm, tổng 10. Ngưỡng do nhóm dựng chọn cho rig cao 1,63 m, chưa hiệu chuẩn với mocap.

1. Xoay cổ tay hoặc đầu tối đa dưới 45°/khung.
2. Dịch cổ tay dưới 150 mm/khung.
3. Hơn 12 pixel đổi biên độ kênh xanh lục trên 18 trong vùng giữa hình thu về 320×180. Đã loại nhãn số.
4. Ít nhất 4 khoảng khung liên tiếp có pixel đổi trên 9.
5. Sai số neo cổ chân ≤2 mm.
6. Không có bước xoay từ 65° trở lên.
7. Không có bước cổ tay từ 230 mm trở lên.
8. Tâm hai cổ tay cách nhau trên 55 mm.
9. Mỗi bước đổi dưới 9.000 pixel có chênh lệch trên 22.
10. Vùng giữa hình luôn có pixel sáng trên 75.

Hai mức giới hạn tốc độ để tách dấu hiệu cần soi chậm khỏi giật rõ rệt. Kiểm tra này không loại trừ xuyên ngón tay, chuyển trọng tâm sai hoặc thiếu đạo cụ. Không dùng điểm kỹ thuật để cấp PASS nghệ thuật.

## Phòng duyệt 500 đoạn

Chạy `python -m http.server 8080 --bind 127.0.0.1` từ motion_v2 rồi mở [phòng duyệt](http://127.0.0.1:8080/#MV2-002) với trình duyệt hỗ trợ H.264. Gõ tên không dấu hoặc ID, chọn nhóm, bật **Soát tốc độ** để lọc 34 ID, đổi tốc độ, lặp hoặc bước từng hình. Mỗi lần đổi lô, trang nạp một MP4 vào bộ nhớ để tua cả trên máy chủ không hỗ trợ byte ranges. Chạy `python catalog.py` sau khi cập nhật bằng chứng và manifest. Nếu thay đổi biên đạo, audit sẽ bỏ điểm cũ của lô đó để chờ kiểm lại.
