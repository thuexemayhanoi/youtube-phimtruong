# Motion V2 • sân khấu thử diễn CPU

Chạy lệnh trong thư mục này với Python 3.12, FFmpeg, Mesa EGL và các gói trong requirements.txt. Dùng môi trường riêng. Dữ liệu cơ thể đã đóng gói, dựng hình không cần mạng. Test nền bằng `python checks.py`. Hệ trục mét, Y lên, +Z trước, +X bên trái diễn viên. Góc độ. Pose tay tương đối vai, bàn chân neo trong thế giới. `rig.solve` trả phép biến đổi bind → thế giới, `rig.skin` trả đỉnh sau biến hình mặt và skinning. `speech.synth` xuất WAV và timeline âm vị đồng thời qua callback eSpeak NG tiếng Việt, giọng máy dùng thử.

## Nguồn

actor.npz là dữ liệu dẫn xuất từ MakeHuman hm08, [commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data), CC0 theo từng header và license trường weights. © 2020–21 Data Collection AB, Joel Palmius, Jonas Hauquier, tác giả gốc Manuel Bastioni. [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Không kèm mã MakeHuman. Để đóng gói lại, lấy các file trong sources.txt dưới makehuman/data tại commit trên vào một thư mục phẳng, kiểm SHA256 với sources.sha256 rồi chạy `python prepare.py /đường/dẫn/thư/mục`. Hình học nhân vật dùng shader trang phục stage.py. Bản diễn thử cách điệu, chưa phải diễn viên photoreal. Không có quyền thương mại mới nào được xác nhận cho plate của repo.
