# Công cụ chạy thật: structure-45min

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `beats_check.py`

Dựng và soát cấu trúc ba hồi cho phim 10–60 phút: điểm vào hồi, cao trào, nhịp cảnh. Dùng khi lập dàn cảnh, phim lê thê, hoặc cần chia thời lượng.

**Đầu vào:** Tiền đề một câu; thời lượng; `scenes.json`.

1. Viết cái kết trước, rồi lật ngược thành mở đầu.
2. Hồi 1: thế giới, mong muốn, lời hứa bị đe dọa (15–32%).
3. Hồi 2: hai bên cùng leo thang; điểm giữa đổi ý nghĩa cuộc chơi.
4. Hồi 3: cao trào sau 60%, rồi hậu quả và hình ảnh khép.
5. Mỗi cảnh nối cảnh sau bằng “vì thế” hoặc “nhưng”, không phải “rồi thì”.
6. Chạy công cụ, sửa LỖI, cân nhắc LƯU Ý.

Luật:

- Phần trăm là hàng rào, không phải công thức.
- Đối thủ phải mạnh ngang hoặc hơn nhân vật chính.

```bash
python3 skills/screenwriter/structure-45min/scripts/beats_check.py scenes.json
```

**Đầu ra:** vị trí hồi 2, hồi 3, cao trào.

**Nguồn:** nguyên tắc tổng quát từ screenwriting-skills (MIT, phần nguyên tác); không chép trích dẫn sách.
