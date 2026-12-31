# Công cụ chạy thật: keyframe-motion-package

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `compile_prompt.py`

Biên dịch shot đã duyệt thành yêu cầu ảnh→video trung lập cho Muse hoặc công cụ khác: ảnh tham chiếu, trạng thái đầu/cuối, máy, sáng, điều cấm. Dùng khi chuẩn bị tạo footage.

**Đầu vào:** `shots.json` đã qua `shot-list`; tài sản tham chiếu PASS.

1. Kiểm công cụ đích có hỗ trợ ảnh→video, số ảnh tham chiếu, giây tối đa.
2. Chạy công cụ với `--max-dur`, `--max-ref` đúng khả năng đó.
3. Gửi thử 1 shot, duyệt bằng `director-qa`, rồi mới làm lô.
4. Ghi prompt, tham số, hạn mức đã dùng vào manifest.

Luật:

- Không đổi câu chuyện khi viết yêu cầu.
- Không tự mua hạn mức.

```bash
python3 skills/vfx-supervisor/keyframe-motion-package/scripts/compile_prompt.py shots.json --out requests.json
```

**Đầu ra:** yêu cầu tạo video theo shot.

**Nguồn:** compile-generation-prompts (MIT); [tính khả thi](../../_vendor/director-agent/references/generation-feasibility.md); [mẫu câu](../../_vendor/cinematic-skills/references/templates.md).

## `motion_v5` (tự dựng chuyển động, không gửi đi đâu)

Trước khi soạn yêu cầu gửi công cụ ngoài, thử engine V5: cận mặt có thoại, nửa người có diễn xuất, đi bộ nhìn từ phía sau đều dựng được trên CPU. Chỉ dùng `compile_prompt.py` cho cảnh V5 chưa làm được (đánh nhau, cưỡi ngựa, hai người chung khung).

```bash
python3 studio.py --script kichban.txt --auto --plan     # xem engine chia cảnh ra sao
python3 studio.py --script kichban.txt --auto
```

Hướng dẫn: [motion_v5/README.md](../../../motion_v5/README.md).
