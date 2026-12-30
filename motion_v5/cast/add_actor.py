"""Thêm một diễn viên từ ảnh có sẵn. Chạy trong motion_v5/:

    python cast/add_actor.py --models ~/.cache/motion_v5/models --picture ../assets/vn-daiviet/VN-WC-CH-0002.webp \\
        --id hung-dao-giap --name "Hưng Đạo mặc giáp" --voice "Minh Đức" --close 850,0,430,720 --medium 432,0,418,720 \\
        --look "a Vietnamese general with a full dark beard" --wears "dark lamellar armour over a red robe, a black headband and a topknot"

--close và --medium là khung cắt x,y,rộng,cao trên ảnh: một khung cận mặt, một khung nửa người. Thiếu một trong hai vẫn chạy.
Cảnh quay lưng bước đi cần thêm ảnh sau lưng: xem make_back.py.
Ảnh nên là góc nghiêng ba phần tư, mặt cao từ 200 điểm ảnh ở khung cận. Mặc định coi như nhân vật nhìn sang phải."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--models", required=True)
    p.add_argument("--picture", required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--voice", required=True)
    p.add_argument("--look", default="", help="tả người bằng tiếng Anh, ví dụ: a Vietnamese general with a full dark beard")
    p.add_argument("--wears", default="", help="tả trang phục nhìn từ sau lưng bằng tiếng Anh, cần cho cảnh quay lưng bước đi")
    p.add_argument("--close")
    p.add_argument("--medium")
    p.add_argument("--faces", type=int, choices=(1, -1), default=1, help="1 nhìn sang phải, -1 nhìn sang trái")
    p.add_argument("--aliases", default="", help="tên gọi khác, cách nhau dấu phẩy")
    a = p.parse_args()
    from cast.make_plates import save
    from engine.cutout import Cutter, actor

    rgb, cut, plates = np.asarray(Image.open(a.picture).convert("RGB")), Cutter(a.models), {}
    for size, box in (("close", a.close), ("medium", a.medium)):
        if not box:
            continue
        x, y, w, h = map(int, box.split(","))
        r = actor(cut, rgb[y:y + h, x:x + w].copy())
        if cut.face is None:
            sys.exit(f"Không thấy khuôn mặt trong khung {size}.")
        save(f"{a.id}-{size}", *r)
        plates[size] = dict(file=f"{a.id}-{size}", box=cut.face, **({} if a.faces == 1 else {"faces": -1}))
    if not plates:
        sys.exit("Cần ít nhất một khung --close hoặc --medium.")
    f = HERE / "cast" / "cast.json"
    cast = json.loads(f.read_text())
    cast[a.id] = dict(name=a.name, aliases=[q.strip() for q in a.aliases.split(",") if q.strip()], plates=plates, source=str(a.picture), voice=a.voice, speed=1.0,
                      look=a.look or "a person", wears=a.wears or "historical Vietnamese dress", robe=[0.03, 0.03, 0.03], sash=[0.05, 0.03, 0.02])
    f.write_text(json.dumps(cast, ensure_ascii=False, indent=2) + "\n")
    print("Đã thêm", a.name, plates)


if __name__ == "__main__":
    main()
