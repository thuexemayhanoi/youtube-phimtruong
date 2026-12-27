# Studio License Dependency Gate

**Bộ phận:** Producer.

## Đầu vào
- Upstream exact commit/path/SPDX, notices, dependencies, budget authority.

## Quy trình
1. Ghi source URL, SHA, phạm vi license, NOTICE, license riêng asset/model. HOLD nếu scope mơ hồ.
2. Static inspect script, không chạy installer, exec/import code không kiểm soát, network/model downloads, service trả phí.
3. Chỉ dùng tài liệu độc lập/stdlib offline khi phù hợp; không vendoring khi chưa xác minh.

## Đầu ra
- License and risk register, disposition and approved implementation.

## QA và HOLD
- Reject conflicting license, overwrite installer, payment without approval, unpinned deps.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill producer--rights-license-clearance` đọc [fixture](../../../qa/fixtures/producer--rights-license-clearance.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/rghrmkr1993/pro-cinematic-studio/tree/78971efc32eaf62f8e0edb7e493e3691c09814c5
- https://github.com/alfaris/full-production-studio/tree/6eca872c56c04103634ba67d5599c50ac1b979b7

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
