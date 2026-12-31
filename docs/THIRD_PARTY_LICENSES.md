# Kiểm tra nguồn

Không nhập mã, tài liệu, media hay cài phụ thuộc ngoài. Chỉ dùng kiến trúc tham khảo, gộp chức năng trùng theo đầu ra. Loại tích hợp trả phí, phụ thuộc nhà cung cấp và luồng tự xuất bản. Quét tĩnh không bảo đảm an toàn khi chạy upstream.

### Nguồn 1–5

Đã quét tĩnh 322 tệp văn bản, gồm 109 SKILL.md. Loại ảnh PNG/JPG và gói skill.zip khỏi phạm vi, không chạy mã nguồn ngoài. Số lượng trong bảng chỉ đếm SKILL.md.

| Kho và phiên bản | Số skill | Giấy phép và kiểm tra kỹ thuật | Quyết định thiết kế |
|---|---:|---|---|
| [AlterLab-IEU/AlterLab-FC-Skills](https://github.com/AlterLab-IEU/AlterLab-FC-Skills/tree/9559c97a6b6fc90c0fbe5a20b7718716f7aee677) | 72 | MIT. Trình kiểm tra dùng Node fs/path, chế độ --fix ghi lại tệp. Một số hướng dẫn yêu cầu tải tư liệu lên dịch vụ ngoài. | Tham khảo phân công tiền kỳ và âm thanh. Loại tác vụ học thuật, nhân bản giọng và dịch vụ trả phí. |
| [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills/tree/81110874ee98d4415f86efb8310e06b0e778e2d9) | 27 | MIT chỉ cho nội dung gốc. NOTICE loại trích dẫn sách và kịch bản. Python chuẩn kiểm tra liên kết và frontmatter cho Claude/Codex. | Dùng ý tưởng rà xung đột và động cơ theo cảnh, không lấy ví dụ hay mô phỏng tác giả. |
| [SHIFT-R/director-agent](https://github.com/SHIFT-R/director-agent/tree/dd015f22e03a68f4308b7e0f9524a1d6a63bcb11) | 1 | MIT. 17 tài liệu tham chiếu, 4 mẫu, 2 trình kiểm tra Python chuẩn. Hướng dẫn chỉ lập kế hoạch, không gọi API. | Kiểm tra vị trí và trạng thái giữa hai cú máy. Tránh phụ thuộc định dạng Haoink. |
| [AustinZ21/cinematic-skills](https://github.com/AustinZ21/cinematic-skills/tree/0e5b3fe575740cd022d9ffdec7b7568684c885a5) | 2 | MIT kèm NOTICE.md. finish.sh dùng FFmpeg -y có thể ghi đè. Nhánh xử lý ảnh dùng NumPy, SciPy, Torch, tải trọng số. Depth Anything V2 Large hạn chế thương mại. | Chỉ tham khảo cách chọn chuyển động máy theo cảm xúc. Loại chuỗi dựng ảnh chiều sâu và tải mô hình khỏi quy trình CPU. |
| [zhangzhangco/film-production-skills](https://github.com/zhangzhangco/film-production-skills/tree/47b2a6a432235e716fa2aa0d08eefae76fdb34fd) | 7 | MIT. Trình kiểm tra JSON dùng Python chuẩn. Hướng dẫn tạo media có thể gửi dữ liệu và phát sinh chi phí khi kết nối nhà cung cấp. | Tham khảo đầu vào, đầu ra và điều kiện bàn giao. Tách kế hoạch khỏi thực thi dịch vụ. |
### Nguồn 6–10

Quét tĩnh văn bản, không chạy mã nguồn ngoài. Cột S/R/T/C đếm tệp SKILL.md, tệp trong references/, tệp trong templates/ và mã (.py, .mjs, .js, .ts, .tsx, .jsx, .sh, .ps1). Các nhóm có thể giao nhau. Chỉ tham khảo thiết kế, không phân phối lại.

| Kho tại phiên bản kiểm tra | S/R/T/C | Giấy phép và quyết định |
|---|---|---|
| [GordenSun/Gorden-vfx-video](https://github.com/GordenSun/Gorden-vfx-video/tree/160e343b8ca2) | 1/8/4/18 | Apache-2.0 kèm NOTICE. Tách tính quỹ đạo khỏi kết xuất trên CPU, quy đổi thời gian sang 24 fps. Không chạy scripts/setup.sh có sudo. Engine cần NumPy, SciPy, Pillow, FFmpeg. |
| [Benitoow/cinema-skills](https://github.com/Benitoow/cinema-skills/tree/b3d96caaf907) | 5/0/0/0 | MIT. Markdown thuần, hợp nhiều agent. Nối phân cảnh, danh sách cú máy, bảng màu và điểm cắt bằng ID. Kiểm tra thông số xuất theo phim trường. |
| [social-media-skills/youtube-skill](https://github.com/social-media-skills/youtube-skill/tree/0ea92bf1ecd0) | 1/2/0/6 | MIT, YuNet MIT, phông Inter và Poppins SIL OFL. Dùng phụ đề có sẵn để kiểm tra tiêu đề và chương ngoại tuyến. Bỏ truy vấn mạng suggest.py, API, WoopSocial và xử lý ảnh qua FFmpeg/Pillow. |
| [rghrmkr1993/pro-cinematic-studio](https://github.com/rghrmkr1993/pro-cinematic-studio/tree/78971efc32ea) | 101/388/3/178 | Độc quyền theo README, điều khoản từng thành phần riêng trong THIRD_PARTY.md, kể cả Remotion. Chỉ nghiên cứu kiến trúc phân tuyến và bàn giao giữa các bộ phận. Loại gói, tránh tải mô hình và phông tự động. |
| [alfaris/full-production-studio](https://github.com/alfaris/full-production-studio/tree/6eca872c56c0) | 95/102/13/53 | MIT cho gói, kiểm tra riêng THIRD_PARTY_LICENSES khi tái sử dụng. Có 78 nội dung SKILL.md khác nhau, 17 bản trùng ở originals/. Tham khảo phân vai và ghi phiên bản nguồn. Tránh scripts/install.sh xóa thư mục đích, studio.py tái tạo thư mục và các bước cần khóa Gemini/YouTube. |

---

<!-- Bổ sung lớp 64 skill chi tiết 2026-12-27 -->

# THIRD_PARTY_LICENSES — nguồn nghiên cứu skills

Không sao chép nguyên văn văn bản/mã nguồn bên thứ ba vào `skills/`; 64 skill tự viết độc lập, chỉ học kiến trúc/nguyên tắc. Không chạy code, không cài dependencies của các repo nguồn.

| Nguồn | License | Skill khảo sát | Cách dùng | Rủi ro chính |
|---|---|---:|---|---|
| AlterLab-IEU/AlterLab-FC-Skills | MIT | 72 | Nguyên tắc adapt, strip chỉ thị autonomous/paid | Higgsfield/ElevenLabs/Suno trả phí, upscale 4K/8K, voice-cloner loại |
| jtydhr88/screenwriting-skills | MIT, NOTICE loại trừ trích dẫn sách/kịch bản | 27 | Chỉ nguyên tắc/checklist nguyên tác | Bản quyền trích dẫn reference.md, context phình |
| SHIFT-R/director-agent | MIT | 1 (11 modes) | Kiến trúc director/continuity | skill.zip không kiểm chứng, loại |
| AustinZ21/cinematic-skills | MIT + NOTICE (Adrian Punk...) | 2 | Shot grammar, still-to-film có điều kiện | torch/HF weights, Depth Anything V2 Large non-commercial loại, YAML lỗi |
| zhangzhangco/film-production-skills | MIT | 7 | Pipeline facts/asset/shot/QA | execute-media-generation nối provider trả phí, hoãn |
| GordenSun/Gorden-vfx-video | Apache-2.0 + NOTICE | 1 | Kiến trúc VFX CPU 2D | setup.sh cài hệ thống, render nạp code tùy ý |
| Benitoow/cinema-skills | MIT | 5 | Breakdown/shot/cut-list adapt | Thấp; supply-chain khi npx add |
| social-media-skills/youtube-skill | MIT (+OFL font, YuNet riêng) | 1 | SEO/thumbnail/caption local | Gửi media Groq/OpenAI/WoopSocial, OAuth; không tự đăng |
| rghrmkr1993/pro-cinematic-studio | Proprietary, không LICENSE gốc | 72+15 agents | CHỈ học cấu trúc crew/pipeline, tự viết | Paid MCP, Playwright session, Bash không giới hạn, license mâu thuẫn |
| alfaris/full-production-studio | MIT + upstream MIT/pin | 78 | Adapt nguyên tắc post/distribution | Toolkit clone, API key, downloader ToS, ads/posting loại |

Tổng khảo sát: 266 skill/module. Attribution từng skill: cột source/license trong `qa/SKILL_MATRIX.csv`. Trước khi vendor/chạy bất kỳ code nguồn nào: audit source + pin commit SHA + đọc lại LICENSE/NOTICE trực tiếp (một số nội dung khảo sát qua index thứ cấp do GitHub 429).

## Bổ sung kiểm tra độc lập commit và an toàn
[Bản kiểm tra 10 kho ghim commit](skill-research/PINNED_SOURCE_AUDIT.md) ghi cụ thể phạm vi SKILL/references/templates/scripts, LICENSE/NOTICE, dependencies, quyết định sử dụng hoặc HOLD. Không vendor, cài, chạy code hoặc mua dịch vụ từ nguồn. Các source mơ hồ hoặc installer ghi đè không được cài triển khai.

---

## Thành phần bên thứ ba có trong repo (bổ sung 27/12/2026)

Các mục trên nói không nhập mã ngoài; điều đó vẫn đúng với 64 skill. Lớp công cụ có chép một phần nhỏ, đúng giấy phép, tất cả nằm trong `skills/_vendor/`:

| Thành phần | Commit | Đường dẫn | Giấy phép |
|---|---|---|---|
| 8 tài liệu máy quay, `flash_check.py`, `contact_sheet.py` © 2026 AustinZ21; cấu trúc gốc ghi công @AdrianPunk115 | `0e5b3fe` | `skills/_vendor/cinematic-skills/` | MIT, kèm LICENSE và NOTICE |
| 5 tài liệu đạo diễn © 2026 SHIFT-R | `dd015f2` | `skills/_vendor/director-agent/` | MIT, kèm LICENSE |
| Font Inter | – | `skills/_vendor/fonts/` | SIL OFL 1.1, kèm giấy phép |

Hai script trên đã đọc hết mã: không gọi mạng, chỉ gọi ffmpeg/ffprobe. Quyết định cho từng file trong 312 SKILL.md: [`qa/SOURCE_SKILL_AUDIT.csv`](../qa/SOURCE_SKILL_AUDIT.csv). File bị loại được xét theo tên và mô tả, không đọc hết nội dung.

Cài ngoài, không commit: NumPy, SciPy (BSD), OpenCV (Apache-2.0), Pillow (HPND), ONNX Runtime (MIT), FFmpeg (GPL khi có libx264), Depth Anything V2 **Small** ONNX (Apache-2.0, SHA-256 `fcf51f1b230362b28690bb9d1809bf0431f29cad20534e3f589bd7285547f20d`), VieNeu-TTS v3 Turbo (Apache-2.0), VieNeu-TTS-Rust v0.2.8 (Apache-2.0; hướng cảm xúc từ ViSEC, CC-BY-4.0). Bản Depth Anything V2 Large phi thương mại, không dùng.

Đối chiếu lại 28/12/2026: 10/10 nguồn vẫn ở đúng commit đã ghim, không có gì mới để nhập.

Motion V5 (29/12/2026): `motion_v5/engine/liveportrait/` chép và sửa từ LivePortrait (MIT, kèm LICENSE). Mô hình tải ngoài, không commit; danh sách, phiên bản khóa và giấy phép ở [`motion_v5/SOURCES.md`](../motion_v5/SOURCES.md).

Repo chưa có file LICENSE ở gốc: chủ repo cần chọn giấy phép cho phần tự viết.
