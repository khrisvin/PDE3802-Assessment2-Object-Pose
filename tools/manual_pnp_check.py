import cv2
import numpy as np
import yaml
from pathlib import Path

image_path = (
    Path.home()
    / "PDE3802_Backup"
    / "dataset"
    / "pose_test_50cm"
    / "pose_test_50cm_1796837992249802195.jpg"
)

calib = np.load("pde3802_pose/config/calib.npz")
K = calib["K"]
dist = calib["dist"]

with open("pde3802_pose/config/objects.yaml") as f:
    config = yaml.safe_load(f)

object_pts = np.array(
    config["keypoint_model"]["objects"]
    ["prince_box"]["points"][:4],
    dtype=np.float64
)

img = cv2.imread(str(image_path))

assert img is not None
assert img.shape[:2] == (480, 640)

canvas = img.copy()
points = []

def click(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        if len(points) < 4:
            points.append([x, y])

            cv2.circle(
                canvas, (x, y), 5, (0, 255, 255), -1
            )

            cv2.putText(
                canvas, str(len(points) - 1),
                (x + 8, y - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 255, 255), 2
            )

cv2.namedWindow("Manual keypoints")
cv2.setMouseCallback("Manual keypoints", click)

print("Click k0, k1, k2, k3 in order.")
print("Press R to reset or Q to cancel.")

while len(points) < 4:
    cv2.imshow("Manual keypoints", canvas)
    key = cv2.waitKey(20) & 0xFF

    if key == ord("q"):
        cv2.destroyAllWindows()
        raise SystemExit

    if key == ord("r"):
        points.clear()
        canvas[:] = img

cv2.destroyAllWindows()

image_pts = np.array(points, dtype=np.float64)

ok, rvec, tvec = cv2.solvePnP(
    object_pts, image_pts, K, dist,
    flags=cv2.SOLVEPNP_SQPNP
)

if not ok:
    raise RuntimeError("SolvePnP failed")

rvec, tvec = cv2.solvePnPRefineLM(
    object_pts, image_pts, K, dist, rvec, tvec
)

projected, _ = cv2.projectPoints(
    object_pts, rvec, tvec, K, dist
)

projected = projected.reshape(-1, 2)

errors = np.linalg.norm(
    projected - image_pts, axis=1
)

R, _ = cv2.Rodrigues(rvec)
depths = (R @ object_pts.T + tvec)[2]

print("\nMANUAL PNP RESULTS")
print("Selected points:", image_pts)
print("Translation (m):", tvec.ravel())
print("Z depth (cm):", float(tvec[2, 0]) * 100)
print("Distance (cm):", np.linalg.norm(tvec) * 100)
print("Mean error (px):", errors.mean())
print("RMS error (px):", np.sqrt(np.mean(errors**2)))
print("Positive landmark depths:", np.all(depths > 0))

for u, v in projected:
    cv2.circle(
        canvas, (round(u), round(v)),
        8, (0, 0, 255), 2
    )

cv2.drawFrameAxes(canvas, K, dist, rvec, tvec, 0.05)

out = (
    Path.home()
    / "PDE3802_Backup"
    / "Offline_Results"
    / "prince_manual_pnp.jpg"
)

cv2.imwrite(str(out), canvas)

print("Saved:", out)

cv2.imshow("Manual PnP result", canvas)
cv2.waitKey(0)
cv2.destroyAllWindows()