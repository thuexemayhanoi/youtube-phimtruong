# VN-STTT — thử nghiệm điện ảnh 15 giây (28/12/2026)

- File: [SON-TINH-THUY-TINH-TEST-15S.mp4](../../assets/vn-sttt/previews/SON-TINH-THUY-TINH-TEST-15S.mp4)
- Trạng thái kỹ thuật: PASS. Trạng thái diễn xuất/chuyển động: **MOTION-HOLD**; preview không phải cảnh phim hoàn chỉnh.
- Nguồn: hình VN-STTT-FX-008, VN-STTT-MO-012, VN-STTT-MO-011, VN-STTT-FX-016, VN-STTT-FX-019; ambience VN-STTT-AU-001/002/004 từ chính repo. Hình đã xác minh Git blob SHA. Bổ sung SFX procedural (tiếng va chạm, ầm thấp), không nhạc, không thoại.
- Dựng 8 shot từ keyframe: xoáy nước (0–1.5s); Thủy Tinh (1.5–5s); Sơn Tinh (5–10s); núi dâng (10–11.583s); giao tranh (11.583–15s).
- Phương pháp: biến dạng mesh cục bộ tóc/áo/tay/trượng, dòng nước/đá chuyển động, hạt mưa/bụi, camera và ánh sáng. Có 360 frame khác nhau; không phải rig 3D, video AI diễn xuất hay chuyển động cơ thể tự nhiên.
- QA đo thật: 1280×720, 24 FPS, 360 frame duy nhất, H.264/yuv420p, AAC stereo 48 kHz, đúng 15.000 giây, giải mã không lỗi, −15.6 LUFS, true peak −1.7 dBTP, 5,142,411 byte. Git blob sha dcf638715b9dca2a1700cb8f8ba88050df242ee1.
- QA nhìn 8 shot: hình có tính điện ảnh, VFX và nhịp dựng tương đối rõ; hạn chế đáng kể là tư thế còn giống ảnh tĩnh, chuyển động tay/trượng và gương mặt chưa tự nhiên. Không cấp PASS ≥7/10 cho chuyển động.
- Chưa xác minh quyền thương mại tài sản Muse; giữ nguyên checkpoint/manifest và số lượng tài sản PASS/HOLD. Chưa xuất bản phim dài hoặc YouTube.

## Tái dựng
Chạy từ gốc repo với Python (NumPy, Pillow, SciPy) và FFmpeg/FFprobe:
```bash
python docs/pilots/render_sttt_test15.py --assets assets/vn-sttt --out outputs/sttt-test15
```
Hình và âm thanh được đọc trực tiếp từ thư viện repo; thư mục làm việc/output riêng. Mã là bản render thử đã điều chỉnh đường dẫn để dùng trong repo, không gọi dịch vụ AI.
