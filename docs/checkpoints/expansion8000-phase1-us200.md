# Checkpoint mở rộng 8.000 — Giai đoạn 1 (2026-12-28)

- Kế hoạch: +7.200 ID (US/CN/KR/UK mỗi studio +1.800), ID nối tiếp V1, phân bổ CH260/CO260/EN260/PR340/MO340/FX160/CL80/AU100. Kiểm tra tự động: 7.200 ID + 7.200 tên duy nhất, 0 trùng 800 V1. Pilot VN 120 giữ riêng.
- Sản xuất US 200 ID đầu: CH-031..055, CO-031..055, EN-031..055, PR-041..065, MO-041..065, FX-021..045, CL-001..025, AU-011..035.
- Kết quả: **200 PASS / 0 HOLD**, QA tĩnh trung bình 8.96, min 8.67, max 9.67 (mở xem từng ảnh; AU QA waveform/peak, chưa nghe trực tiếp).
- File repo đích: `assets/us-expansion/` — 175 WebP 1280×720 q85 (master 2048×1152 QA trước nén), 75 alpha WebP rembg verified (CH/CO/PR), 25 OGG ambience tổng hợp nguyên bản 12s. Tổng binary ~43MB stage.
- MO/FX: keyframe/plate + motion_package, MOTION-HOLD/KEYFRAME-READY, không PASS chuyển động.
- Push: text (AGENTS/README/EXPANSION_8000/manifests/QA/checkpoint/BOARD) qua GitHub MCP; binary WebP/OGG cần phê duyệt/kênh push binary (MCP push-files chỉ UTF-8 ≤16MiB) — stage tại workspace phimtruong/expansion8000/stage cho Claude/Codex push nếu cần. Không lưu Drive, không force-push.
