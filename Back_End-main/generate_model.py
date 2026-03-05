"""
generate_model.py  (fixed)
--------------------------
Trains a YOLOv8-nano classifier on synthetic crack images and saves
the best.pt to ml_model/export_package/model/crack_severity.pt

Run from: c:\\stravexx main\\Back_End-main
    python generate_model.py

Fixes applied vs previous version:
  - workers=0       → no subprocess spawning (was causing WinError 1455 paging file crash)
  - device='cpu'    → no CUDA DLLs loaded during training
  - if __name__ guard wraps ALL execution (prevents multiprocessing re-import crash)
  - Saves as .pt    → crack_service.py updated to use .pt directly via YOLO
"""

import os
import shutil
from pathlib import Path


OUTPUT_DIR   = Path("ml_model/export_package/model")
DATASET_DIR  = Path("ml_model/crack_dataset")
OUTPUT_PT    = OUTPUT_DIR / "crack_severity.pt"


def make_synthetic_dataset():
    """Create small synthetic dataset with PIL-drawn crack and plain images."""
    import random
    from PIL import Image, ImageDraw

    print("Generating synthetic crack images...")

    for split in ["train", "val"]:
        for cls, n in [("cracked", 80), ("uncracked", 80)]:
            folder = DATASET_DIR / split / cls
            folder.mkdir(parents=True, exist_ok=True)

            for i in range(n):
                img = Image.new("RGB", (224, 224), color=(200 + random.randint(-20, 20),) * 3)
                draw = ImageDraw.Draw(img)

                if cls == "cracked":
                    x, y = random.randint(20, 80), random.randint(20, 80)
                    for _ in range(random.randint(6, 18)):
                        nx = x + random.randint(-25, 25)
                        ny = y + random.randint(4, 20)
                        draw.line([(x, y), (nx, ny)], fill=(20 + random.randint(0, 30),) * 3,
                                  width=random.randint(1, 4))
                        x, y = nx, ny
                else:
                    for _ in range(15):
                        c = random.randint(185, 215)
                        x0, y0 = random.randint(0, 210), random.randint(0, 210)
                        draw.ellipse([x0, y0, x0 + 14, y0 + 14], fill=(c, c, c))

                img.save(folder / f"{cls}_{i:04d}.jpg")

    print(f"Synthetic dataset ready at: {DATASET_DIR}")


def build_dataset():
    cracked_train = DATASET_DIR / "train" / "cracked"
    if cracked_train.exists() and len(list(cracked_train.glob("*.jpg"))) >= 10:
        print("Dataset already present, skipping generation.")
        return
    make_synthetic_dataset()


def train_and_save():
    from ultralytics import YOLO

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\nTraining YOLOv8-nano classification model (CPU, no workers)...")
    model = YOLO("yolov8n-cls.pt")

    model.train(
        data=str(DATASET_DIR),
        epochs=15,
        imgsz=224,
        batch=8,
        project="ml_model/runs",
        name="crack_cls",
        exist_ok=True,
        verbose=True,
        workers=0,       # ← no subprocess workers (prevents WinError 1455)
        device="cpu",    # ← CPU only (no CUDA DLL spawning in subprocesses)
    )

    # YOLO saves to runs/classify/<project>/<name>/weights/
    best = Path("runs/classify/ml_model/runs/crack_cls/weights/best.pt")
    if not best.exists():
        best = Path("runs/classify/ml_model/runs/crack_cls/weights/last.pt")

    shutil.copy(best, OUTPUT_PT)
    print(f"\n✅  Model saved to: {OUTPUT_PT}")
    print("    Uvicorn will auto-reload — image analysis is now enabled.")


if __name__ == "__main__":
    build_dataset()
    train_and_save()
