# Nguồn, quyền sử dụng và công nghệ đã xét

Đọc thẻ mô hình và tệp giấy phép trên Hugging Face ngày 29/12/2026. Đây là ghi chép kỹ thuật, không phải ý kiến luật sư.

## Đang dùng

| Phần | Nguồn (đã khóa phiên bản trong `setup_models.py`) | Quyền | Dùng để |
|---|---|---|---|
| Cử động khuôn mặt | [KlingTeam/LivePortrait](https://huggingface.co/KlingTeam/LivePortrait) | MIT | Một ảnh nhân vật thành khuôn mặt quay đầu, chớp mắt, nói |
| Giọng thành nét mặt | [JoyVASA bản ONNX](https://huggingface.co/kingfang008/BonFrame-JoyVASA-ONNX) | MIT | Nhịp đầu, má, hàm theo giọng nói |
| Vẽ cảnh đi | [FastWan2.2-TI2V-5B-FullAttn](https://huggingface.co/FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers) | Apache-2.0 | Vẽ lại bản nháp cảnh đi cho thật; cũng dùng để vẽ ảnh sau lưng khi kho chưa có và làm già khuôn mặt lão thần |
| Giải mã hình | [lightx2v/Autoencoders](https://huggingface.co/lightx2v/Autoencoders), tệp `lighttaew2_2_v2` | Apache-2.0 | Bản nhẹ, 30 giây thay vì khoảng 1,5 giờ cho 97 khung |
| Dáng đi | `motion_v4/data` ([100STYLE, Ian Mason](https://www.ianxmason.com/100style/)) | CC BY 4.0 | Người thật đi, phải ghi công |
| Giọng Việt | VieNeu-TTS v3 Turbo (skill `vieneu-tts`) | Apache-2.0 | Lời thoại |
| Thời điểm từng âm | [eSpeak NG](https://github.com/espeak-ng/espeak-ng) | GPL-3.0, chỉ gọi như công cụ, không chép mã | Khẩu hình theo âm vị tiếng Việt |
| Cắt nền từng sợi tóc | [BEN2 bản ONNX](https://huggingface.co/onnx-community/BEN2-ONNX) | MIT | Đưa ảnh nhân vật bất kỳ thành diễn viên |
| Tách đầu, cổ, tay, áo | [MediaPipe Selfie Multiclass](https://huggingface.co/litert-community/MediaPipe-ImageSegmenter-Selfie-Multiclass) | Apache-2.0 | Chỉ cho đầu cử động, áo đứng theo thân |
| Kiểm tra đúng người | [OpenCV SFace](https://huggingface.co/opencv/face_recognition_sface) | Apache-2.0 | QA nhận diện, không dùng để tạo hình |

OpenVINO (Apache-2.0) chạy các mạng khuôn mặt và cắt nền; phần tự gửi thống kê sử dụng qua mạng của nó đã tắt trong `engine/face.py`.

Mã trong `engine/liveportrait/` lấy từ LivePortrait, giữ tệp `LICENSE` MIT, đã sửa để chạy nhanh trên CPU. Bộ dò mặt InsightFace đi kèm bản gốc **không được dùng**, vì các bản đóng gói ghi rõ chỉ cho mục đích phi thương mại. V5 dùng mạng điểm mốc của chính LivePortrait.

Nhạc, tiếng bước chân, tiếng vải và tiếng vang do `engine/sound.py` tự tổng hợp, không lấy mẫu của ai.

Mặt, trang phục và bối cảnh: tài sản Đại Việt P01 (`VN-WC-CH-0001`, `VN-WC-EN-0001`) do Muse tạo. Lão thần dùng khuôn mặt phương án B của cùng mã, engine làm già thêm (lông mày bạc, bọng mắt, nếp nhăn) và giữ chi tiết da gốc. Bàn ghế trên sàn đại điện được engine xóa bằng FastWan2.2 rồi chỉnh màu, để người đi được. Chưa xác minh điều khoản thương mại của Muse, xem `docs/PROGRESS.md`.

### Dòng ghi công dán vào mô tả video

> Hình và giọng do AI tạo. Motion data: The 100STYLE Dataset, Ian Mason (CC BY 4.0), modified.

## Đã xét, không chọn

| Công nghệ | Lý do |
|---|---|
| [MuseTalk](https://huggingface.co/TMElyralab/MuseTalk) | Vùng mặt chỉ 256×256 và cần sẵn video gốc. LivePortrait cho mặt 512×512 từ một ảnh |
| [LatentSync 1.6](https://huggingface.co/ByteDance/LatentSync-1.6) | Chỉ thay môi trên video có sẵn, dạng khuếch tán nên chậm trên CPU |
| [EchoMimicV3](https://huggingface.co/BadToBest/EchoMimicV3) | Apache-2.0, nhưng mỗi cảnh thoại phải chạy cả mô hình video. LivePortrait nhanh hơn nhiều và giữ mặt chắc hơn |
| Self-Forcing, CausVid | Trọng số CC BY-NC-SA, cấm thương mại |
| Wan2.2-TI2V-5B-Turbo | Không ghi giấy phép |
| [MiniMax H3 bản mở](https://huggingface.co/MiniMaxAI/MiniMax-H3) | Giấy phép không cho chiếu sản phẩm ở Mỹ, EU, Anh, Hàn Quốc |
| BiRefNet (MIT) | Cắt nền tốt nhưng cần hơn 8 GB RAM trên CPU, máy hiện tại không chạy được |
| LTX-Video | Giấy phép riêng, chưa xét kỹ |
| Motion matching ([orangeduck](https://github.com/orangeduck/Motion-Matching)) | Dữ liệu đi kèm cấm thương mại. V4 đã có cách nối động tác riêng |
| Tạo cảnh đi thẳng từ chữ | Dáng đi ngẫu nhiên, không điều khiển được. V5 bắt mô hình vẽ theo người thật của V4 |

## Vì sao chia hai cách dựng

- **Cảnh cận và thoại:** LivePortrait. Mặt là ảnh thật của nhân vật nên không bị đổi người, mỗi khung chỉ mất dưới 2 giây.
- **Cảnh quay lưng bước đi:** nháp 3D (dáng người thật, áo mô phỏng vật lý, máy quay trong gian điện) mặc ảnh sau lưng thật của diễn viên, rồi mô hình video vẽ lại một phần. Chậm, nhưng chuyển động, máy quay, khuôn đầu và trang phục do engine quyết định.
- **Đã thử và bỏ (29–30/12/2026):**
  1. Chỉ đưa bản nháp 3D trơn cho mô hình vẽ rồi nhuộm lại áo. Người chấm độc lập cho tóc và áo 5/10 vì ra một người khác, mất khăn vấn, viền tay áo lộ màu.
  2. Cho ảnh thật làm khung đầu, vẽ lại 82%. Đúng người lúc đầu, nhưng khăn vấn dần thành mũ, đai đỏ rực, vạt áo lóe màu be; tóc và áo 6/10.
  3. Ảnh thật phủ lên áo ở **mọi** khung, vẽ lại 65%, ghim thảm ở 50%. Hết đổi mũ, nhưng áo cứng như áo khoác, tay áo như ống không có bàn tay, sàn nhòe hai bên, giày trượt khoảng 1,8 điểm ảnh mỗi khung; người chấm cho dáng đi 5/10.
  4. Cách đang dùng: như trên nhưng bản nháp giống phim hơn (ủng thay chân trần, tay áo rộng dừng ở cổ tay, áo có nếp xếp, bàn chân ghim xuống sàn), **không** ghim thảm nữa, và hậu kỳ nhẹ tay: mỗi lần làm nét, dệt sợi hay viền sáng quá đà, người chấm lại thấy áo giống đồ họa. Bản nháp càng gần phim thì mô hình vẽ lại càng gần phim.
