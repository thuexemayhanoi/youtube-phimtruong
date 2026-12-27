# Cinema Lighting Exposure

**Bộ phận:** Cinematographer.

## Đầu vào
- Lighting time/weather, camera profile, luma histogram khi có sample.

## Quy trình
1. Ghi nguồn key/fill, hướng, WB, exposure offset và continuity.
2. Nếu có sample, tính histogram 256 bin và tỷ lệ clip ở 0/255; ngưỡng fixture 2% mỗi đầu, exception cần lý do và frame.
3. Không coi synthetic histogram là QA thẩm mỹ; xem visual thật.

## Đầu ra
- lighting_plan.json và clipping/exception evidence.

## QA và HOLD
- Key/fill dương, Kelvin 1500–12000; clip cao hơn ngưỡng HOLD nếu chưa duyệt.

Bài kiểm tra thực thi: `python scripts/skill_qa.py --skill cinematographer--exposure-continuity` đọc [fixture](../../../qa/fixtures/cinematographer--exposure-continuity.json). PASS chỉ là hợp đồng quy trình trên fixture, không xác nhận cảnh phim/asset thẩm mỹ. Nếu thiếu đầu vào thật, trả HOLD kèm lý do.

## Nguồn nghiên cứu
- https://github.com/AustinZ21/cinematic-skills/tree/0e5b3fe575740cd022d9ffdec7b7568684c885a5
- https://github.com/SHIFT-R/director-agent/tree/dd015f22e03a68f4308b7e0f9524a1d6a63bcb11

Triển khai độc lập; không cài, copy code hoặc chạy script upstream.
