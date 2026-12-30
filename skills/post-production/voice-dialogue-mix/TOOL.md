# Công cụ chạy thật: voice-dialogue-mix

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `voice_check.py`

Làm và kiểm lời thoại, lời dẫn tiếng Việt: tốc độ, vỡ tiếng, khoảng lặng, vừa shot. Dùng khi thu giọng hoặc tạo TTS.

**Đầu vào:** Lời đã qua `dialogue-vietnamese`; WAV.

1. Giọng miễn phí chạy CPU: VieNeu-TTS v3 Turbo (Apache-2.0, `pip install vieneu`); không dùng 6 giọng v2 cũ (CC BY-NC).
2. Mỗi nhân vật một giọng cố định, ghi vào `bible.json`.
3. Tạo từng câu một file, đặt tên theo mã shot.
4. Chạy công cụ với `--slot` là giây của shot.
5. Nghe lại thanh điệu, tên riêng, cảm xúc.

Luật:

- Không nhân bản giọng người khác khi chưa có đồng ý bằng văn bản.
- Phát hành phải gắn nhãn giọng AI.
- Khớp miệng tiếng Việt: dùng engine V5 (mục `motion_v5` bên dưới). Cảnh V5 chưa làm được thì ưu tiên góc sau lưng, xa, lời dẫn.

```bash
python3 skills/post-production/voice-dialogue-mix/scripts/voice_check.py line.wav --text 'Lời trong kịch bản' --slot 6
```

**Đầu ra:** tốc độ âm tiết, khoảng lặng, nền ồn.

**Nguồn:** tự phát triển.

## `mix_master.py`

Trộn lời, nhạc, SFX, nền; tự hạ nhạc dưới lời; master −14 LUFS, đỉnh thật ≤ −1 dBTP. Dùng khi phim to nhỏ thất thường hoặc trước khi xuất.

**Đầu vào:** `mix.json` liệt kê track, bus, mốc giờ.

1. Lời rõ trước, rồi mới thêm nhạc và nền.
2. Chạy công cụ; đọc LUFS và true peak.
3. Nghe ở loa điện thoại: còn hiểu lời không.
4. Giữ stem riêng để sửa về sau.

Luật:

- Không tăng tổng để chữa lời nhỏ: hạ thứ đè lên lời.
- Sai ±0,7 LUFS là phải làm lại.

```bash
python3 skills/post-production/voice-dialogue-mix/scripts/mix_master.py mix.json --out mix.wav
```

**Đầu ra:** WAV, LUFS, true peak.

**Nguồn:** mốc loudness từ export-checklist (MIT), mã tự viết.

## `motion_v5` (khớp miệng, giọng, trộn tiếng trong một lệnh)

Nhân vật nói tiếng Việt, môi đi theo từng âm, nền điện, bước chân, nhạc và âm lượng −16 LUFS. Dùng khi cần cảnh thoại có mặt người.

```bash
python3 studio.py --script motion_v5/scripts/hung-dao-15s.json --auto
```

**Đầu ra:** MP4, SRT, bảng số đo. Hướng dẫn: [motion_v5/README.md](../../../motion_v5/README.md). Điểm và lỗi còn lại: [QA-REPORT.md](../../../motion_v5/QA-REPORT.md).

**Luật riêng:** nghe lại bằng tai trước khi phát hành; ghi nhãn AI và dòng ghi công trong `motion_v5/SOURCES.md` vào mô tả video.
