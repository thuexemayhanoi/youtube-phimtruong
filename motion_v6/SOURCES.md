# Nguồn và quyền sử dụng • V6

V6 dùng lại toàn bộ mô hình, giọng và ảnh của V5, xem [motion_v5/SOURCES.md](../motion_v5/SOURCES.md). Không tải thêm mô hình nào, không gọi dịch vụ ngoài. Phần dưới chỉ ghi những gì V6 thêm vào.

| Phần | Nguồn | Quyền | Dùng để |
|---|---|---|---|
| Bước đi của Hưng Đạo (S04) | [100STYLE, Ian Mason](https://www.ianxmason.com/100style/) `st-di-rung`, bản ghi V5 đang dùng, đã có sẵn trong repo. V6 chỉnh thêm: khóa từng bàn chân, tay vào nhịp với chân, vai xoay ngược hông | CC BY 4.0, phải ghi công | Dáng đi người thật |
| Ba bước rồi đứng (T02) | Nối ba bản ghi: CMU Graphics Lab Motion Capture Database clip `82_08`, tệp `motion_v4/data/cmu-82-08.npz` đã có sẵn trong repo (cất bước), 100STYLE `st-di-rung` và `100s-dung-tho` (đi, dừng, đứng thở) | CMU: được đưa vào phim bán ra, **không bán lại dữ liệu chuyển động, kể cả đã đổi định dạng**. 100STYLE như trên | Bước, dừng, dồn trọng lượng |
| Cánh tay và bàn tay (T01) | Thân người MakeHuman của V4. **Đường đi của tay do V6 tự viết và giải bằng IK, không theo bản ghi người thật nào**; hơi thở và độ đung đưa của thân lấy từ `100s-dung-tho` | CC0 cho khối người | Khung xương và khối cho cánh tay giơ lên |
| Vẽ vải ở cảnh cận | FastWan2.2-TI2V-5B, cùng tệp V5 đang dùng cho cảnh đi | Apache-2.0 | Vẽ lại nếp vải theo chuyển động của thân |
| Cổ và ve áo sau râu (`cast/*-ao.webp`), sảnh trống của S04 (`sets/dai-dien-trai.*`) | FastWan2.2-TI2V-5B vẽ thêm lên ảnh Muse đã có trong repo, chạy trên máy này bằng `cast/ve_ao.py` và `sets/ve_san.py` | Mô hình Apache-2.0; ảnh gốc theo điều khoản Muse, xem cuối trang | Phần ảnh gốc không có |
| Câu thoại của T03 (`voices/`) | VieNeu-TTS đọc trên máy, như hai câu của V5 | Apache-2.0 | Chạy được bài thử khi chưa cài giọng |
| Đọc số pha âm cho eSpeak | `espeakng-loader` 0.2.4 | GPL-3.0, chỉ gọi như công cụ | Đúng gói V2 đã ghim |

Khung xương thân trên, hơi thở, cách dồn trọng lượng, khóa bàn chân, tay áo và các bộ dò lỗi do V6 tự viết, không chép mã của ai.

## Dòng ghi công dán vào mô tả video

> Hình và giọng do AI tạo. Motion data: The 100STYLE Dataset, Ian Mason (CC BY 4.0), modified. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

Engine tự ghi dòng này vào phần chú thích của tệp MP4 khi phim có dùng dữ liệu CMU.

## Chưa rõ

Điều khoản thương mại của Muse (ảnh nhân vật, bối cảnh) vẫn chưa được xác minh, như V5 đã nêu.
