# Công cụ chạy thật: asset-library-governance

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `asset_audit.py`

Kiểm toán kho tài sản: trùng ID, PASS không có bằng chứng, trục dưới 7, lệch giữa Asset Bible và manifest. Dùng sau mỗi lô tài sản và trước khi báo cáo số lượng.

**Đầu vào:** Manifest JSON trong `docs/`; Asset Bible `.md` nếu cần đối chiếu.

1. Chạy trên toàn bộ manifest.
2. Sửa hết LỖI trước khi báo cáo; mỗi LƯU Ý ghi lý do hoặc sửa.
3. Lấy số PASS/HOLD từ công cụ, không đếm tay.
4. Báo riêng số `motion_hold`: ảnh PASS chưa phải chuyển động PASS.

Luật:

- Không hạ chuẩn để ra PASS.
- Không sửa manifest của agent khác khi họ đang giữ lô.

```bash
python3 skills/producer/asset-library-governance/scripts/asset_audit.py --bible docs/pilots/SON_TINH_THUY_TINH_ASSETS.md
```

**Đầu ra:** tổng tài sản, PASS/HOLD, lỗi và lệch số.

**Nguồn:** tự phát triển.
