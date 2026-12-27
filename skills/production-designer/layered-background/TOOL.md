# Công cụ chạy thật: layered-background

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `parallax.py`

Biến plate tĩnh thành shot 2.5D có thị sai thật theo độ sâu, tách nhân vật khỏi nền, chạy CPU. Dùng khi có ảnh đẹp nhưng chưa có footage và cần máy quay di chuyển nhẹ.

**Đầu vào:** Plate; bản đồ độ sâu, hoặc model ONNX, hoặc đường chân trời.

1. Tải model một lần (không commit): `curl -L -o depth_s_int8.onnx https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model_quantized.onnx` (27 MB, Apache-2.0); `pip install onnxruntime`.
2. Đặt `--anchor` vào mặt nhân vật.
3. Bắt đầu với `--tz 0.10 --tx 0.015`; xem khung đầu và cuối.
4. Thêm `--water` để nước chảy trong khung.
5. Phủ mưa/sương bằng `weather-effects`.

Luật:

- Giới hạn |tx| 0.05, |ty| 0.04, |tz| 0.35: quá là lộ vùng lấp mờ sau lưng nhân vật.
- Đây là shot máy quay, KHÔNG phải chuyển động nhân vật; không dùng làm bằng chứng diễn xuất.

```bash
python3 skills/production-designer/layered-background/scripts/parallax.py plate.jpg --model depth_s_int8.onnx --tz 0.1 --anchor 0.36,0.12 --out shot.mp4
```

**Đầu ra:** MP4, giây/khung, số lớp.

**Nguồn:** ý tưởng still-to-film (MIT) và [giới hạn máy](../../_vendor/cinematic-skills/references/depth-renderer.md); bộ render CPU tự viết.
