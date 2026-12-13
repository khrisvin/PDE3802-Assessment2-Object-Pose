
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml
from ultralytics import YOLO

sys.path.insert(0, str(Path("pde3802_pose").resolve()))

from pde3802_pose import pose_utils as pu

K, dist = pu.load_calibration(
    "pde3802_pose/config/calib.npz"
)

with open("pde3802_pose/config/objects.yaml") as f:
    config = yaml.safe_load(f)

obj = np.array(
    config["keypoint_model"]["objects"]["stapler"]["points"],
    dtype=np.float64
)

model = YOLO("pde3802_pose/models/best.pt")

root = Path.home() / "PDE3802_Backup/dataset"

images = sorted(
    (root / "pose_test").glob("*.jpg")
) + sorted(
    (root / "pose_test_50cm").glob("*.jpg")
)

scores = {}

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

    if r.keypoints is None or r.keypoints.conf is None:
        continue

    for i, c in enumerate(r.boxes.cls):

        if r.names[int(c.item())] != "stapler":
            continue

        xy = r.keypoints.xy[i].cpu().numpy()
        kc = r.keypoints.conf[i].cpu().numpy()

        print("\nIMAGE:", path.name)
        print("KEYPOINT CONFIDENCE:", kc.round(3))

        for excluded in [-1, 0, 1, 2, 3, 4, 5]:

            conf = kc.copy()

            if excluded >= 0:
                conf[excluded] = 0.0

            name = (
                "All points"
                if excluded == -1
                else f"Exclude k{excluded}"
            )

            try:
                result = pu.solve_keypoint_pose(
                    obj, xy, conf, K, dist
                )
            except cv2.error:
                result = None

            if result is None:
                print(name, ": FAILED")
                continue

            rvec, tvec, err, n = result

            proj, _ = cv2.projectPoints(
                obj, rvec, tvec, K, dist
            )

            errors = np.linalg.norm(
                proj.reshape(-1, 2) - xy,
                axis=1
            )

            R, _ = cv2.Rodrigues(rvec)
            depths = (R @ obj.T + tvec)[2]

            if not np.all(depths > 0):
                print(name, ": INVALID DEPTH")
                continue

            scores.setdefault(name, []).append(
                [err, errors.mean()]
            )

            print(
                f"{name}: "
                f"Z={tvec[2, 0]*100:.2f} cm, "
                f"used error={err:.2f} px, "
                f"all-point error={errors.mean():.2f} px"
            )

            if excluded == -1:
                print(
                    "Individual errors:",
                    errors.round(2)
                )
            else:
                print(
                    "Excluded point error:",
                    round(errors[excluded], 2)
                )

print("\nFINAL SUMMARY")
print("=" * 55)

for name, values in scores.items():

    values = np.array(values)

    print(
        f"{name}: "
        f"count={len(values)}, "
        f"used mean={values[:, 0].mean():.2f} px, "
        f"all-point mean={values[:, 1].mean():.2f} px"
    )
