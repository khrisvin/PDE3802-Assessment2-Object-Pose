import sys
from pathlib import Path

import cv2
import numpy as np
import yaml
from ultralytics import YOLO

sys.path.insert(
    0, str(Path("pde3802_pose").resolve())
)

from pde3802_pose import pose_utils as pu

K, dist = pu.load_calibration(
    "pde3802_pose/config/calib.npz"
)

with open("pde3802_pose/config/objects.yaml") as f:
    config = yaml.safe_load(f)

original = np.array(
    config["keypoint_model"]["objects"]
    ["stapler"]["points"],
    dtype=np.float64
)

swapped = original.copy()
swapped[[2, 3]] = swapped[[3, 2]]

model = YOLO("pde3802_pose/models/best.pt")

root = Path.home() / "PDE3802_Backup/dataset"

images = sorted(
    (root / "pose_test").glob("*.jpg")
) + sorted(
    (root / "pose_test_50cm").glob("*.jpg")
)

scores = {
    "Original": [],
    "Swapped k2/k3": []
}

for path in images:

    img = cv2.imread(str(path))

    if img is None or img.shape[:2] != (480, 640):
        continue

    r = model.predict(
        img,
        imgsz=416,
        conf=0.4,
        device="cpu",
        verbose=False
    )[0]

    if r.keypoints is None:
        continue

    for i, c in enumerate(r.boxes.cls):

        if r.names[int(c.item())] != "stapler":
            continue

        xy = r.keypoints.xy[i].cpu().numpy()
        kc = r.keypoints.conf[i].cpu().numpy()

        print("\nIMAGE:", path.name)

        for name, pts in [
            ("Original", original),
            ("Swapped k2/k3", swapped)
        ]:
            result = pu.solve_keypoint_pose(
                pts, xy, kc, K, dist
            )

            if result is None:
                print(name, ": FAILED")
                continue

            rvec, tvec, err, n = result

            scores[name].append(err)

            print(
                f"{name}: "
                f"Z={tvec[2, 0]*100:.2f} cm, "
                f"mean error={err:.2f} px, "
                f"points={n}"
            )

print("\nSUMMARY")

for name, values in scores.items():
    if values:
        print(
            f"{name}: "
            f"count={len(values)}, "
            f"average error={np.mean(values):.2f} px"
        )