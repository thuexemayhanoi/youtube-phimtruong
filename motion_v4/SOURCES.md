# Nguồn và quyền sử dụng

## Dữ liệu chuyển động (người thật)

| Nguồn | Dùng cho | Quyền | Bắt buộc |
|---|---|---|---|
| [100STYLE, Ian Mason](https://www.ianxmason.com/100style/) ([Zenodo 8127870](https://zenodo.org/records/8127870)) | clip `100s-*`, `st-di-rung`, `st-dung-nhin` | CC BY 4.0, dùng thương mại được | Ghi công. Đã chỉnh: cắt đoạn, gắn sang bộ xương V4, khóa chân, ghép nối, đổi hướng đầu |
| [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu/) | clip `cmu-*`, `st-mua-truong` | Được đưa vào sản phẩm bán ra | **Không bán lại dữ liệu chuyển động, kể cả đã chuyển định dạng.** Ràng buộc này đi theo file `data/cmu-*.npz` và `data/st-mua-truong.npz` |

Bản BVH của CMU lấy từ [EntVista/metrixel-cmu-mocap-clean](https://huggingface.co/datasets/EntVista/metrixel-cmu-mocap-clean) (đã lọc rung và khóa chân, giữ nguyên điều kiện CMU), vì trang CMU không truy cập được ngày 29/12/2026.

### Dòng ghi công dán vào phần mô tả video

> Motion data: The 100STYLE Dataset, Ian Mason (CC BY 4.0), modified. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

Thân người: MakeHuman CC0, xem `motion_v2/README.md`.

## Kho đã đọc để học cách làm (không chép mã)

Số sao đọc từ bản lưu trang GitHub, tháng 10 đến 12/2026.

| Kho | Sao | Học được | Vì sao không dùng trực tiếp |
|---|---:|---|---|
| [freemocap/freemocap](https://github.com/freemocap/freemocap) | 10,6k | Quay người thật bằng camera thường | Mã AGPL-3.0 |
| [sebastianstarke/AI4Animation](https://github.com/sebastianstarke/AI4Animation) | 9,0k | Chuyển động lấy từ dữ liệu người thật | Chỉ cho nghiên cứu, cấm thương mại |
| [GuyTevet/motion-diffusion-model](https://github.com/GuyTevet/motion-diffusion-model) | 4,2k | Sinh động tác từ câu mô tả | Dữ liệu huấn luyện có điều kiện riêng |
| [YanjieZe/GMR](https://github.com/YanjieZe/GMR) | 2,8k | Gắn chuyển động sang thân hình khác, chạy CPU | Dành cho robot |
| [facebookresearch/ai4animationpy](https://github.com/facebookresearch/ai4animationpy) | 2,1k | Khung Python cho hoạt họa | CC BY-NC 4.0 |
| [orangeduck/Motion-Matching](https://github.com/orangeduck/Motion-Matching) | 961 | Khóa bàn chân, nối động tác không giật | Mã MIT, nhưng dữ liệu kèm theo cấm thương mại |

Bài đọc: [dead blending](https://theorangeduck.com/page/dead-blending), [code vs data driven displacement](https://theorangeduck.com/page/code-vs-data-driven-displacement), [two-joint IK](https://theorangeduck.com/page/simple-two-joint).
