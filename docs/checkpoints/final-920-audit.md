# Kiểm toán cuối 920 ID (27/12/2026)

Đối chiếu manifest 5 nhóm, Drive ID từng tài sản, QA xem ảnh/nghe-kiểm tra gián tiếp audio tổng hợp.

| Nhóm | Tổng | PASS | HOLD | QUEUED | Drive ID | Alpha | QA TB | QA min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| VN-STTT pilot | 120 | 118 | 2 | 0 | 120 | supplements | 8.85 | 6.8 |
| US | 200 | 200 | 0 | 0 | 200 | 100 | 8.95 | 8.0 |
| CN | 200 | 200 | 0 | 0 | 200 | 100 | 9.21 | 8.0 |
| KR | 200 | 200 | 0 | 0 | 200 | 100 | 9.08 | 8.0 |
| UK | 200 | 200 | 0 | 0 | 200 | 100 | 8.83 | 8.0 |
| **Tổng** | **920** | **918** | **2** | **0** | **920** | **400+** | | |

- 2 HOLD: VN-STTT-CH-012 voi chín ngà (7/9 ngà), VN-STTT-CH-014 ngựa chín hồng mao (10/9 lọn); không hạ chuẩn, cần inpaint/edit có đếm.
- Chuyển động thật/rigging/compositing/render: MOTION-HOLD/KEYFRAME-READY toàn bộ; keyframe triptych, motion_package, plate phân lớp, alpha CH/CO/PR, preset camera/ánh sáng sẵn cho engine. Không PASS chuyển động bằng ảnh tĩnh.
- Audio AU/MI: WAV tổng hợp nguyên bản 44.1kHz, QA waveform/spectrum, chưa nghe trực tiếp; không sample/nhạc bản quyền.
- Media: Drive `youtube-phimtruong/{vn-sttt,us,cn,kr,uk}`; repo giữ manifest/matrix/checkpoint, không commit media nặng. Chi phí 0 ngoài hạn mức, không mua tín dụng.
