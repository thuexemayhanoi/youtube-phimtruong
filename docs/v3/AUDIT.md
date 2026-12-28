# Kiểm kê nguồn Sơn Tinh – Thủy Tinh

Mốc main `de74d021ce8a82019834c3a42be31e8b6044a2b3`, V2 `e0dad5644d25e4bd88cc0e4b343ace60be3155eb`. Tách V3 từ V2.1 sau khi kiểm tra khác biệt với main. Các thay đổi riêng trên main thuộc mở rộng studio, hướng dẫn và nhật ký. Không đưa các lô Muse vào nhánh thử. Đối chiếu AGENTS, README, docs/pilots/manifest-vn-sttt.json, checkpoint VN lô 06, motion-v2, expansion8000 phase2, Matrix và QA V2, mã dựng V1, giải rig, bake, mô phỏng, camera, shader, âm và export V2.

## Phạm vi đã xác minh

- [1.991 tệp](ASSET_INVENTORY.csv) có mã Git tại mốc V2.1. 757 tệp đọc trực tiếp gồm 180 tệp pilot và 577 tệp engine/bằng chứng V2. 1.234 tệp ngoài phạm vi pilot chỉ kiểm mã Git với MEDIA.csv. Tệp ảnh pilot được giải mã đủ, WAV được mở kiểm header. Cột source_status thuộc ID gốc, gồm cả biến thể và ảnh cũ. Không cộng biến thể vào số ID. Chạy `python cinematic_v3/pipeline/inventory.py` từ gốc.
- Pilot 120 ID có 11 người, 3 linh thú, 12 trang phục, 20 đạo cụ, 16 bối cảnh, 10 nhạc cụ, 16 bộ keyframe, 20 plate FX, 8 preset camera/ánh sáng, 4 ambience. Manifest ghi 118 PASS ở cấp gốc và CH-012/014 HOLD. Không suy ra PASS diễn xuất. Phạm vi cả kho assets có 892 JPG, 441 PNG, 54 WAV, 25 ZIP giọng và 2 MP4. Chưa xác minh quyền thương mại từng ảnh.
- Không có FBX, GLB, OBJ, BVH, model I2V hay vật liệu da quét đa kênh trong cây nguồn. V2 có actor.npz dẫn xuất MakeHuman CC0, 13.380 đỉnh, 26.756 tam giác, 46 xương, 17 shape key, hai tệp Blender thử, shader và đạo cụ tham số. Ảnh vũ khí, áo, alpha không có rig.
- [Kiểm từng motion](MOTION_AUDIT.csv) đối chiếu SHA-256 track, độ dài, mốc cắt, video lô và số đo screening. 100 sinh hoạt, 150 chiến đấu, 100 giao tiếp, 80 mặt và 70 đặc biệt. 30.125 khung ở 24 fps, 466 điểm 10, 32 điểm 9, 2 điểm 8 kỹ thuật. Cột acting trống. **0 PASS, 500 HOLD, 0 FAIL** sản xuất. 437/446 cần soi tốc độ. Không cấp điểm diễn xuất từ hash hay điểm kỹ thuật.

## Hạ tầng

AMD EPYC 9V74, cgroup 400000/100000 (4 CPU), RAM 16 GiB, ổ trống khoảng 30 GiB lúc khảo sát. Không có /dev/dri hoặc nvidia-smi. Mesa llvmpipe LLVM 19.1.7, Blender 4.3.2, Python 3.12.14, FFmpeg 7.1.5. Không có workflow .github ở mốc khảo sát, API Actions trả 0 push run cho HEAD main, chưa xác định hạn mức miễn phí. Không kích hoạt job ngoài. Danh mục 12 mô hình video được kiểm giá chỉ đọc, tất cả tính credit. Không có backend I2V miễn phí đã xác minh. Không tải ảnh dự án ra ngoài để tạo video.
