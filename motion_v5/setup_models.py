#!/usr/bin/env python3
"""Tải và khóa đúng phiên bản các mô hình mở mà V5 dùng. Chạy một lần.

    python3 motion_v5/setup_models.py            # khuôn mặt + video (khoảng 24 GB)
    python3 motion_v5/setup_models.py --face     # chỉ khuôn mặt và khẩu hình (1 GB)
    python3 motion_v5/setup_models.py --voice    # giọng đọc tiếng Việt (0,8 GB)
    python3 motion_v5/setup_models.py --cast     # cắt nền để thêm diễn viên mới (0,25 GB)

Mọi thứ tải miễn phí từ Hugging Face, không cần tài khoản."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

HOME = Path(os.environ.get("V5_HOME", Path.home() / ".cache" / "motion_v5"))
# repo, commit, folder, files
FACE = [
    ("KlingTeam/LivePortrait", "82a4fa6735ca58432b6ce39301b4b9ee066dea47", "lp", ["liveportrait/base_models/*", "liveportrait/retargeting_models/*", "liveportrait/landmark.onnx"]),
    ("kingfang008/BonFrame-JoyVASA-ONNX", "521946da4e2d155626ccc5cec4939f2fe134e74c", "joy", ["*.onnx", "*.json", "*.npz", "README.md"]),
    ("opencv/face_recognition_sface", "3d7082438a6e4551e840c9b2bb60b71e8da4b524", "sface", ["face_recognition_sface_2021dec.onnx", "LICENSE"]),
]
CAST = [
    ("onnx-community/BEN2-ONNX", "c552aa82688edce09f0ac9d2e31ad53d9d629010", "ben2", ["onnx/model_fp16.onnx", "README.md"]),
    ("litert-community/MediaPipe-ImageSegmenter-Selfie-Multiclass", "c7b7e9e0f1e73c10a12114379077b5257e60c25c", "parts", ["selfie_multiclass_256x256.tflite", "README.md"]),
]
VIDEO = [
    ("litert-community/MediaPipe-ImageSegmenter-Selfie-Multiclass", "c7b7e9e0f1e73c10a12114379077b5257e60c25c", "parts", ["selfie_multiclass_256x256.tflite", "README.md"]),
    ("lightx2v/Autoencoders", "043793f3b3a2ea8db7d0ed8b5a0e8134436d529b", "tae", ["lighttaew2_2_v2.safetensors"]),
    ("FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers", "3e187042a324f6f5fb68fd22110a78725253de8f", "fw", ["transformer/*", "tokenizer/*", "text_encoder/*", "vae/config.json"]),
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--face", action="store_true")
    p.add_argument("--video", action="store_true")
    p.add_argument("--voice", action="store_true")
    p.add_argument("--cast", action="store_true")
    a = p.parse_args()
    every = not (a.face or a.video or a.voice or a.cast)
    jobs = (FACE if a.face or every else []) + (CAST if a.cast or every else []) + (VIDEO if a.video or every else [])
    if jobs:
        from huggingface_hub import snapshot_download

        for repo, rev, folder, files in jobs:
            print("tải", repo, rev[:8], flush=True)
            snapshot_download(repo, revision=rev, local_dir=HOME / "models" / folder, allow_patterns=files)
    if a.voice or every:
        kit = HOME / "vieneu-tts" / "scripts" / "install.sh"
        if not kit.exists():
            sys.exit(f"Chép skill vieneu-tts vào {HOME / 'vieneu-tts'} rồi chạy lại với --voice.")
        subprocess.run(["sh", str(kit)], check=True)
    print("Xong:", HOME)


if __name__ == "__main__":
    main()
