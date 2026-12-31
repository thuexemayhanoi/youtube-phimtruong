# Motion V6 • thân người sống động, vẫn chạy trên máy thường

[Chấm điểm và lỗi còn lại](QA-REPORT.md) · [Số đo](BENCHMARK.json) · [Nguồn và quyền](SOURCES.md)

V6 giữ kịch bản, giọng, khuôn mặt, bối cảnh cận, âm thanh và khâu dựng của V5. Cảnh đi có máy quay theo sau được vẽ hai lượt để sàn không trôi dưới chân, nên mất gấp đôi thời gian vẽ. Cảnh cận cũng chậm hơn V5 khoảng 4 đến 6 lần, vì vải được vẽ lại từng khung. Phần thay là thân người: hơi thở nâng vai và cổ áo, cúi đầu kéo theo lưng, tay giơ lên có khuỷu và ngón, bàn chân đứng yên khi chịu lực, vải đổi nếp theo từng động tác. Không card đồ họa, không dịch vụ trả phí. Lệnh V5 vẫn chạy như cũ.

## Chạy

Cài như V5 (xem [motion_v5/README.md](../motion_v5/README.md)), không thêm mô hình nào. Từ gốc repo:

```sh
python3 motion_v6/studio.py --script motion_v5/scripts/hung-dao-15s.json --auto   # phim 15 giây S01–S04
python3 motion_v6/studio.py --script motion_v6/scripts/v6-bai-thu.json --auto     # ba bài thử T01–T03
```

Phim ra ở `motion_v6/out/` (đổi bằng `--out`), không đè phim của V5. Thêm `--shots T01` để dựng riêng một cảnh, `--plan` để chỉ xem danh sách. Cảnh đã dựng nằm ở `~/.cache/motion_v6`, tên tệp tính từ phiên bản, seed, nguồn chuyển động và mọi tham số, nên không lẫn với V5.

## Kiểm tra

```sh
python3 motion_v6/tests.py                              # test hồi quy, có cả lỗi cố ý đưa vào
python3 motion_v6/check.py phim.mp4                     # soi lỗi trên chính tệp phim
python3 motion_v6/ab.py cu.mp4 moi.mp4 thu-muc          # gói so sánh mù hai bản
```

`check.py` soi từng khung của tệp phim. Mã thoát: 0 không thấy lỗi, 1 có lỗi, 2 gọi sai.

| Tìm gì | Cách đo và giới hạn |
|---|---|
| Khung đứng, người đứng hình trong lúc nền vẫn chạy | Hạt phim được loại ra trước khi so. Người được so riêng theo viền ghi lúc dựng cảnh (`<key>.him.npz`) |
| Ảnh lạc chỗ, cả hình nhảy, hình đen, trắng | So mỗi khung với các khung trước và sau |
| Chấm đen, chấm lạc màu | Soi cả tệp gốc của cảnh (`work/shots/<key>.mkv`), vì nén phim làm mất chấm li ti |
| Chân trượt | Bám một mẩu da ủng bên trong viền, lúc cả gót và mũi cùng chạm sàn, rồi trừ chuyển động của tấm thảm cạnh ủng. Con số là quãng trượt từ đầu này tới đầu kia, tính ở khung cao 512, sai số khoảng 1 đến 2 px. Đo trên cả phim lẫn tệp gốc: quá 2 px ở cả hai là lỗi, quá ở một bên thì ghi là chưa chắc, phải xem bằng mắt |
| Tiếng chân lệch | So cả hàng bước với cả hàng tiếng. Bước nghe không rõ hoặc lệch quá 2 khung được kể tên để nghe lại |
| Đai đỏ chớp tắt | Từ nửa đai trở lên, sáng hoặc tối đột ngột |
| Nếp áo không đổi | Số này đo lúc dựng cảnh, không đo trên phim |

Khung bị che, ủng đang lăn trên gót hoặc mũi, và mọi thứ không đo được đều được kể ở dòng `CHƯA ĐO ĐƯỢC`, không tính là đạt. `check.py` **không** tìm biến dạng mặt và tay, nhấp nháy cục bộ, lỗi râu tóc và mép viền. Những thứ đó và diễn xuất phải có người xem.

## Viết thêm trong kịch bản

Mỗi cảnh trong JSON có thể thêm khối `"v6"`:

| Trường | Ý nghĩa |
|---|---|
| `"gesture": "stop"` | Giơ một tay ra hiệu dừng rồi hạ xuống. Cảnh tự chuyển sang cỡ nửa người và kéo dài tới 4,6 giây nếu ngắn hơn |
| `"clip": "v6:ba-buoc-roi-dung"` | Đứng, bước ba bước, dừng và đứng yên |
| `"tripod": {...}` | Máy quay đứng yên, thấy cả người. `{}` lấy mặc định; đổi được `far`, `aside`, `lens`, `eye`, `photo` |
| `"beats"`, `"joints"` | Đường diễn của đầu, mắt, mày và của từng đốt thân. Đã viết thì engine dùng đúng như vậy |
| `"shows"` | Câu tả động tác cho mô hình vẽ vải |

## Bên trong

| Bước | Tệp | Cách làm |
|---|---|---|
| Khung xương | `living/body.py` | Hông, sống lưng, lồng ngực, hai xương đòn, cổ, đầu. Mỗi khớp có giới hạn, hai vai không bao giờ đối xứng tuyệt đối |
| Diễn | `living/play.py` | Hơi thở, dồn trọng lượng, mắt đi trước, cổ, vai, ngực theo sau |
| Tách lớp | `living/close.py` | Ảnh diễn viên tách thành áo và đầu. Râu nằm trên cổ áo và đi theo cằm, xương áo và xương đầu chuyển động riêng |
| Tay | `living/hand.py` | Cánh tay 3D đủ năm ngón, tay áo mô phỏng, nối vào vai của ảnh |
| Vẽ vải | `living/close.py` | FastWan2.2 chỉ được vẽ lại vải. Khuôn mặt là ảnh gốc; màu và độ sâu nếp vải bị ghìm theo ảnh |
| Bước đi | `living/gait.py`, `living/walkshot.py` | Bản ghi người thật, dồn trọng lượng lên chân trụ, khóa từng bàn chân bằng hông và gối. Cả đầu (khăn, tóc, tai, gáy) lấy từ ảnh sau lưng của diễn viên, sợi tóc được chải thêm vì ảnh gốc mờ |
| Đại điện, ủng | `living/hall.py`, `living/boots.py` | Sảnh vẽ sẵn, treo đúng khối tường sàn để dàn cảnh; ủng da đặt đúng chỗ bàn chân đã khóa |
| Sàn đi theo chân | `living/ground.py` | Lượt vẽ một cho biết đôi ủng đặt ở đâu và sàn phải chạy nhanh bao nhiêu. Lượt hai vẽ lại cả cảnh với sàn chạy đúng tốc độ đó. Vài điểm ảnh còn lệch do ống chân dưới gấu áo chịu |
| Vẽ sẵn | `cast/ve_ao.py`, `sets/ve_san.py` | Chạy một lần cho mỗi ảnh diễn viên và mỗi sảnh: phần áo mà râu che, sảnh trống. Xem bằng mắt rồi cất vào kho |
| Bộ dò lỗi | `living/measure.py`, `check.py` | Pha gót, mũi; trượt chân; tiếng chân; khung đứng; vải có đổi nếp hay không |

## Giới hạn

- Hành động tay mới có một: giơ tay ra hiệu dừng. Đường đi của tay được viết bằng tay rồi giải khớp, chưa có bản ghi người thật làm mẫu. Tay khác cần viết thêm trong `living/hand.py`.
- Tay áo, tà áo và râu có chuyển động trễ rồi tắt dần. Tóc xõa ở cảnh đi cũng vậy (tối đa 6 px). Búi tóc, và tóc ở cảnh cận, thì chưa: chúng đi liền với đầu.
- `--quality preview` (480p) chỉ rút ngắn cảnh đi. Cảnh cận vẫn được vẽ đủ cỡ nên không nhanh hơn; chế độ này chưa chạy thử ở V6.
- Cảnh đi cần ảnh nhìn từ sau lưng của diễn viên; hiện chỉ Hưng Đạo có. Thiếu ảnh thì engine báo trước khi dựng.
- Đổi hoặc thêm ảnh diễn viên phải chạy `cast/ve_ao.py` cho ảnh đó. Chưa chạy thì phần cổ sau râu chỉ là mảng tô mịn.
- Cảnh cận dài hơn 5 giây được vẽ làm hai lượt; chưa kiểm chỗ nối.
- Diễn viên vẫn là hai người của V5. Mặt quay tối đa 6 độ về phía máy, 18 độ ra xa so với ảnh gốc.
- Một lúc chỉ dựng một cảnh, vì khâu vẽ cần trọn máy.
