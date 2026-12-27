# Công cụ chạy thật: rights-license-clearance

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `rights_check.py`

Sổ quyền sử dụng: nguồn, giấy phép thương mại, chi phí của ảnh, âm thanh, font, model, mã nguồn. Dùng khi thêm tài sản hoặc thư viện ngoài và trước khi phát hành.

**Đầu vào:** Manifest có `source`, `rights`, `cost`; thư mục `skills/_vendor/`.

1. Chạy công cụ; mọi LỖI chặn phát hành.
2. Thứ gì mới từ ngoài: ghi URL, giấy phép, commit vào `docs/THIRD_PARTY_LICENSES.md`.
3. Không rõ giấy phép = không dùng.
4. Có chi phí > 0: dừng, xin chủ repo duyệt.

Luật:

- Cấm: CC BY-NC, “chỉ nghiên cứu”, sở hữu riêng.
- Model cũng có giấy phép: Depth Anything V2 Small dùng được (Apache-2.0), bản Large thì không.

```bash
python3 skills/producer/rights-license-clearance/scripts/rights_check.py
```

**Đầu ra:** số nguồn, tài sản thiếu quyền, chi phí.

**Nguồn:** NOTICE của cinematic-skills (MIT) gợi ý cách ghi nguồn.
