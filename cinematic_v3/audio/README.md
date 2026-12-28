# Âm thanh V3 • năm cảnh thử

Dựng từ thư mục `cinematic_v3` với Python 3.12, [phụ thuộc V2](../../motion_v2/requirements.txt), FFmpeg và ffprobe. Cần có bốn tệp WAV gốc của dự án VN-STTT-AU-001 đến 004 trong `assets/vn-sttt`. Toàn bộ xử lý tại máy, không gọi dịch vụ.

```sh
export PYTHONPATH=".:../motion_v2:${PYTHONPATH}"
python audio/sound.py
python audio/verify_sound.py
```

- Dùng `python audio/sound.py 3 --stems` để dựng lại riêng cảnh 03 và xuất các lớp WAV stereo float trước lọc tổng. WAV là bộ nhớ đệm cục bộ. Mỗi cảnh có seed cố định và có thể dựng riêng. Lệnh ghi lại WAV, báo cáo JSON tương ứng và mốc khẩu hình nếu có thoại.
- Khi ghép với hình, dùng AAC 192 kb/s 48 kHz stereo, giữ nguyên thời lượng. Có thể truyền năm đường dẫn MP4 theo thứ tự 01…05 vào `python audio/verify_sound.py` để so với WAV vừa dựng. Kiểm tra yêu cầu cùng mốc đầu, không thêm khoảng lặng hoặc đổi tốc độ.
- Đọc các trường `cues` trong từng báo cáo để tra thời gian, bus, khung 24 fps gần nhất, mẫu PCM, mức trộn trước master và vị trí trái/phải. Âm trường dùng gain theo khoảng cách, suy hao cao tần, phản hồi sớm và đuôi vang khác nhau ở mỗi kênh.

## Nguồn và điểm đồng bộ

Nền mưa sấm, nước lũ, gió và địa chấn lần lượt lấy từ [AU-001…004, âm tổng hợp gốc](../../docs/pilots/SON_TINH_THUY_TINH_ASSETS.md). Tiếng chim, hơi thở, vải, nền đất, sỏi, trượng, đá vỡ, sấm, nước bắn, sóng xung kích và phép thuật được tổng hợp riêng trong [sound.py](sound.py). Không dùng nhạc trong bản kiểm hiệu ứng và lời thoại này.

- [01](test-01.json) và [02](test-02.json) dùng 14 và 24 mốc chạm đất do [motion.acting.contacts](../motion/acting.py) trả về. Tiếng gót, lực dồn tới mũi chân, vật liệu dưới chân và vạt áo có độ trễ khác nhau.
- [03](test-03.json) dùng [eSpeak NG tiếng Việt qua V2](../../motion_v2/speech.py) làm giọng thử, không nhân bản giọng người. Lời thoại là “Ta không đến đây để tranh giành quyền lực. Ta đến để giữ bình yên cho muôn dân.” Bản thu dài hơn bản máy 13%, cộng 610 ms nghỉ giữa hai câu. Đồng thời dời toàn bộ sự kiện âm vị. [vi.json](vi.json) chứa 70 sự kiện, thời gian tương đối với mốc bắt đầu 1,900 giây. Hạ nền 8 dB dưới lời, hồi âm lượng trong khoảng nghỉ.
- [04](test-04.json) có ba va chạm trượng tại 2,25 / 5,00 / 7,75 giây. [05](test-05.json) có đỉnh sóng 4,25 giây, chấn động 8,50 giây, hai trượng giao nhau 13,00 giây. Sấm trễ theo quãng đường âm thanh từ bốn tia chớp.

## QA âm thanh

Đã nghe hai lượt cả 55 giây trên bản kiểm mono 16 kHz. Sau lượt đầu, giảm gió và hơi thở, thay đổi độ tắt âm kim loại theo đòn, thay đổi âm gót chân theo tiếp xúc. Giọng tổng hợp vẫn cứng và chuyển sắc giọng nghèo. Một số bước chạy và tiếng trượng còn đều. Chưa duyệt trên loa thật hay tai nghe stereo. Giữ HOLD cho diễn xuất thoại và khâu phát hành. Khi thay giọng phải tạo lại mốc khẩu hình.

Số đo [AAC thử mã hóa 192 kb/s](aac-check.json) lấy từ âm đã giải mã, độc lập với MP4 ghép hình. Cảnh 05 từng lên −0,95 dBTP sau AAC dù WAV không vỡ. Đã giảm ngưỡng giới hạn đỉnh, dựng và nghe lại 05, đo lại cả năm.

| Cảnh | WAV LUFS | WAV dBTP | AAC LUFS | AAC dBTP |
|---|---:|---:|---:|---:|
| 01 | −14,14 | −2,37 | −14,25 | −2,06 |
| 02 | −14,05 | −2,18 | −14,19 | −2,26 |
| 03 | −14,20 | −2,49 | −14,17 | −2,44 |
| 04 | −14,03 | −2,45 | −14,16 | −2,26 |
| 05 | −14,09 | −2,91 | −14,22 | −2,70 |

Không có mẫu PCM quá mức. Độ lệch WAV và AAC theo tương quan chéo bằng 0 mẫu. Tiếng thoại riêng đối chiếu với bản trộn AAC nằm ở mẫu 91.199, sớm 1 mẫu so với mốc 91.200. Kết quả này đo thời gian truyền tiếng, cần đối chiếu thêm hình môi, gót chân và vũ khí ở phim ghép.
