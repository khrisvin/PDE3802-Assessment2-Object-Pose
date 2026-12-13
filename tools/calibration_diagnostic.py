import cv2
import numpy as np
import yaml

calib = np.load("pde3802_pose/config/calib.npz")

K = calib["K"]
dist = calib["dist"]

with open("pde3802_pose/config/objects.yaml") as f:
    config = yaml.safe_load(f)

obj = np.array(
    config["keypoint_model"]["objects"]
    ["prince_box"]["points"][:4],
    dtype=np.float64
)

img = np.array([
    [162, 271],
    [503, 264],
    [506, 155],
    [160, 158]
], dtype=np.float64)

experiments = {
    "Original calibration": dist,
    "Without distortion": np.zeros_like(dist)
}

for name, D in experiments.items():

    ok, rvec, tvec = cv2.solvePnP(
        obj, img, K, D,
        flags=cv2.SOLVEPNP_SQPNP
    )

    if not ok:
        print(name, "FAILED")
        continue

    rvec, tvec = cv2.solvePnPRefineLM(
        obj, img, K, D, rvec, tvec
    )

    proj, _ = cv2.projectPoints(
        obj, rvec, tvec, K, D
    )

    errors = np.linalg.norm(
        proj.reshape(-1, 2) - img,
        axis=1
    )

    print("\n" + name)
    print("-" * 40)
    print("Translation (m):", tvec.ravel())
    print("Z depth (cm):", tvec[2, 0] * 100)
    print("Distance (cm):", np.linalg.norm(tvec) * 100)
    print("Mean error (px):", errors.mean())
    print("RMS error (px):", np.sqrt(np.mean(errors**2)))