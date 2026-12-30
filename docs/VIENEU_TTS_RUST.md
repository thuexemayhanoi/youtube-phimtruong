# VieNeu-TTS-Rust cho lời thoại phim trường

Trạng thái 31/12/2026: **PASS cho `gian` và `gap_gap`**, chủ repo đã nghe `so-sanh.mp3` và duyệt. Các cảm xúc khác vẫn **HOLD**. Bộ giọng cũ (VieNeu bản Python) giữ nguyên. Bộ này là lựa chọn thứ hai khi câu thoại cần cảm xúc.

## Cài và chạy

```bash
V=skills/post-production/voice-dialogue-mix/scripts/vieneu_rust.py
python3 $V setup                     # tải khoảng 400 MB vào ~/.cache/phimtruong, không vào Git
python3 $V lines qa/evidence/vieneu-rust/lines.json --out /tmp/thoai
```

Cần Python 3.12 trở lên. Bản nháp cho nhanh: thêm `--model q8` ở cả hai lệnh.

Mỗi câu trong `lines.json`: `id`, `text`, `voice` (tên có dấu). Tùy chọn: `emotion`, `strength`, `slot`, `seed`, `speed`.

## Chọn cảm xúc

| `emotion` | Kết quả đo ở `strength` 0,7 | Cách dùng |
|---|---|---|
| `gian` | Cao hơn 2,4–2,9 nửa cung ở cả 3 câu | PASS, nghe lại từng câu trước khi dựng |
| `gap_gap` | 5/6 câu cao hơn 0,5–2,5 nửa cung; 1 câu gần như không đổi | PASS, nghe lại từng câu vì có câu không đổi |
| `buon` | Không ổn định: 1 câu thấp hơn 3,5 nửa cung, 2 câu gần như không đổi | HOLD |
| `vui`, `thi_tham`, `ke_chuyen`, `kinh_di`, `trang_trong` | Chưa đo | HOLD |

Script chặn `strength` trên 1. Ở mức 1,5, giọng Thiện Minh (Sơn Tinh) vọt cao khoảng 15 nửa cung và không còn giống nhân vật.

## So với bộ giọng cũ

14 câu, 12 giọng, lấy từ kịch bản Sơn Tinh – Thủy Tinh. Máy 2 vCPU, không GPU.

| Bản | Thời gian cả lượt | RAM đỉnh | Sai ký tự (ASR) |
|---|---:|---:|---:|
| Mới, `base` | 42,4 s | 721 MB | 1,1% |
| Mới, `q8` | 26,5 s | 514 MB | 0,9% |
| Cũ, int8 (mặc định) | 34,2 s | 860 MB | 1,3% |
| Cũ, fp32 | 52,6 s | 1.444 MB | 1,4% |

Mẫu nhỏ, nên chênh lệch sai ký tự không cho thấy bản nào đọc đúng hơn. Số từng câu: [`ket-qua.json`](../qa/evidence/vieneu-rust/ket-qua.json). Nghe so sánh: [`so-sanh.mp3`](../qa/evidence/vieneu-rust/so-sanh.mp3).

## Luật

- Không dùng 8 giọng Bảo Trang, Gia Huy, Hà My, Hữu Đức, Kim Oanh, Mai Chi, Quang Minh, Tiến Đạt. VieNeu-TTS gốc không có các giọng này và repo Rust không nêu nguồn. Script tự chặn.
- Không nhân bản giọng người thật khi chưa có đồng ý bằng văn bản. Script không có lệnh nhân bản.
- Một nhân vật giữ một engine suốt phim: hai engine đọc cùng một giọng vẫn hơi khác nhau.
- Mỗi câu chạy riêng một lượt. Gộp nhiều câu thì đổi một câu làm đổi luôn các câu sau.
- Khi đăng: ghi công như `voices/LICENSES.md` và bật nhãn nội dung tổng hợp.

## Nguồn và an toàn

- [vuisme/VieNeu-TTS-Rust](https://github.com/vuisme/VieNeu-TTS-Rust) v0.2.8, Apache-2.0. Mã đã quét ở commit `b2fbe1b`: không thấy thu thập dữ liệu, chỉ tải từ HuggingFace và GitHub. Đây là quét nhanh, chưa phải kiểm toán đầy đủ.
- Script ghim phiên bản và kiểm SHA-256 của gói chạy, model, từ điển phát âm. Sai mã là dừng.
- Tác giả tải model từ nhánh `main`, nên model có thể đổi. Khi script báo khác mã: chạy lại bài so sánh này rồi mới cập nhật.
- Gói Linux x86_64 đã chạy thử. macOS, Windows, Linux ARM64 chưa thử.
- Hướng `gian`, `buon`, `gap_gap`, `vui` dựa trên bộ dữ liệu ViSEC (CC-BY-4.0): ghi công ViSEC khi dùng.
