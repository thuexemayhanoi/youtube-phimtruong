# Công cụ chạy thật: checkpoint-manifest

Phần này bổ sung cho [SKILL.md](SKILL.md): lệnh chạy được trên CPU và đã thử với tài sản thật. Chạy từ gốc repo; mã thoát 0 đạt, 1 có lỗi phải sửa, 2 gọi sai. Điểm và bằng chứng: [`qa/TOOL_MATRIX.csv`](../../../qa/TOOL_MATRIX.csv).

## `checkpoint.py`

Giữ chỗ lô việc, bàn giao và tiếp tục giữa Claude, Codex, Muse mà không giẫm chân nhau. Dùng trước khi nhận việc, khi xong lô, khi tiếp tục phiên trước.

**Đầu vào:** `qa/BOARD.json` (tự tạo), checkpoint mới nhất trong `docs/checkpoints/`.

1. `git pull`, xem `status`.
2. `claim` 1–30 ID; bị báo trùng thì chọn ID khác.
3. Commit và push BOARD ngay để agent khác thấy.
4. Làm việc, viết checkpoint: đã xong / còn HOLD / bước kế tiếp / lệnh đã chạy.
5. `release` với `--note` trỏ tới checkpoint.

Luật:

- Một người tích hợp duy nhất hợp nhất vào `main`; không force-push.
- Giữ chỗ hết hạn sau 24 giờ.

```bash
python3 skills/producer/checkpoint-manifest/scripts/checkpoint.py claim --agent codex --batch KR-01 --ids KR-CH-001 KR-CH-002
```

**Đầu ra:** trạng thái các lô đang giữ.

**Nguồn:** trạng thái resumable từ film-production-skills (MIT), viết lại.
