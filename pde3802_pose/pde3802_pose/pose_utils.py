"""Helper functions for PDE3802 Assessment 2.

Pure Python/NumPy/OpenCV: nothing in this file needs ROS, so you can test it
on your laptop or in Colab before running it on the Pi.
"""
import array

import cv2
import numpy as np


# ---------------------------------------------------------------------------
# Calibration
# ---------------------------------------------------------------------------
def load_calibration(path):
    """Load the camera matrix K (3x3) and distortion coefficients.

    Expects a .npz file saved with np.savez(path, K=K, dist=dist).
    Calibrate at the SAME resolution you use at run time (e.g. 640x480).
    """
    data = np.load(path)
    K = np.asarray(data['K'], dtype=np.float64).reshape(3, 3)
    dist = np.asarray(data['dist'], dtype=np.float64).reshape(-1, 1)
    return K, dist


# ---------------------------------------------------------------------------
# Rotations
# ---------------------------------------------------------------------------
def rotation_matrix_to_quaternion(R):
    """3x3 rotation matrix -> quaternion (x, y, z, w), the order ROS uses."""
    R = np.asarray(R, dtype=np.float64)
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0.0:
        s = 2.0 * np.sqrt(tr + 1.0)
        w = 0.25 * s
        x = (R[2, 1] - R[1, 2]) / s
        y = (R[0, 2] - R[2, 0]) / s
        z = (R[1, 0] - R[0, 1]) / s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = 2.0 * np.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])
        w = (R[2, 1] - R[1, 2]) / s
        x = 0.25 * s
        y = (R[0, 1] + R[1, 0]) / s
        z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = 2.0 * np.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2])
        w = (R[0, 2] - R[2, 0]) / s
        x = (R[0, 1] + R[1, 0]) / s
        y = 0.25 * s
        z = (R[1, 2] + R[2, 1]) / s
    else:
        s = 2.0 * np.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1])
        w = (R[1, 0] - R[0, 1]) / s
        x = (R[0, 2] + R[2, 0]) / s
        y = (R[1, 2] + R[2, 1]) / s
        z = 0.25 * s
    q = np.array([x, y, z, w])
    q /= np.linalg.norm(q)
    if q[3] < 0:          # keep w >= 0 so the sign does not flip between frames
        q = -q
    return q


def rvec_to_quaternion(rvec):
    """OpenCV rotation vector (Rodrigues) -> quaternion (x, y, z, w)."""
    R, _ = cv2.Rodrigues(np.asarray(rvec, dtype=np.float64).reshape(3, 1))
    return rotation_matrix_to_quaternion(R)


def rvec_to_euler_deg(rvec):
    """Rotation vector -> (roll, pitch, yaw) in degrees, for printing only."""
    R, _ = cv2.Rodrigues(np.asarray(rvec, dtype=np.float64).reshape(3, 1))
    sy = np.hypot(R[0, 0], R[1, 0])
    if sy > 1e-6:
        roll = np.arctan2(R[2, 1], R[2, 2])
        pitch = np.arctan2(-R[2, 0], sy)
        yaw = np.arctan2(R[1, 0], R[0, 0])
    else:                 # gimbal lock
        roll = np.arctan2(-R[1, 2], R[1, 1])
        pitch = np.arctan2(-R[2, 0], sy)
        yaw = 0.0
    return np.degrees([roll, pitch, yaw])


# ---------------------------------------------------------------------------
# Pose estimation
# ---------------------------------------------------------------------------
def aruco_object_points(marker_length):
    """3D corners of a square marker, centred on the marker, z = 0.

    Order matches the ArUco detector: top-left, top-right, bottom-right,
    bottom-left. This is the order SOLVEPNP_IPPE_SQUARE expects.
    """
    h = marker_length / 2.0
    return np.array([[-h,  h, 0.0],
                     [ h,  h, 0.0],
                     [ h, -h, 0.0],
                     [-h, -h, 0.0]], dtype=np.float64)


def reprojection_error(object_pts, image_pts, rvec, tvec, K, dist):
    """Mean distance in pixels between detected and re-projected points."""
    proj, _ = cv2.projectPoints(object_pts, rvec, tvec, K, dist)
    return float(np.mean(np.linalg.norm(proj.reshape(-1, 2) - image_pts.reshape(-1, 2), axis=1)))


def solve_marker_pose(corners, marker_length, K, dist):
    """Pose of one ArUco marker. corners: (1,4,2) or (4,2) array from the detector."""
    obj = aruco_object_points(marker_length)
    img = np.asarray(corners, dtype=np.float64).reshape(4, 2)
    ok, rvec, tvec = cv2.solvePnP(obj, img, K, dist, flags=cv2.SOLVEPNP_IPPE_SQUARE)
    if not ok:
        return None
    return rvec, tvec, reprojection_error(obj, img, rvec, tvec, K, dist)

def solve_keypoint_pose(model_pts, image_pts, kpt_conf, K, dist,
                        min_conf=0.5, min_points=4,
                        max_reproj_px=8.0):
    """Estimate and validate an object pose using 2D/3D landmarks.

    Adapted from the original PDE3802 laboratory implementation.

    Returns (rvec, tvec, RMS reprojection error, points used)
    or None if the pose fails validation.
    """

    model_pts = np.asarray(
        model_pts, dtype=np.float64
    ).reshape(-1, 3)

    image_pts = np.asarray(
        image_pts, dtype=np.float64
    ).reshape(-1, 2)

    if len(model_pts) != len(image_pts):
        return None

    n = len(model_pts)

    keep = np.isfinite(model_pts).all(axis=1)
    keep &= np.isfinite(image_pts).all(axis=1)

    if kpt_conf is not None:
        conf = np.asarray(kpt_conf).reshape(-1)

        if len(conf) != n:
            return None

        keep &= np.isfinite(conf)
        keep &= conf >= min_conf

    keep &= image_pts[:, 0] >= 0
    keep &= image_pts[:, 0] < 640
    keep &= image_pts[:, 1] >= 0
    keep &= image_pts[:, 1] < 480

    keep &= np.any(image_pts != 0, axis=1)

    if keep.sum() < min_points:
        return None

    obj = model_pts[keep]
    img = image_pts[keep]

    if np.linalg.matrix_rank(obj - obj.mean(axis=0)) < 2:
        return None

    try:
        ok, rvec, tvec = cv2.solvePnP(
            obj, img, K, dist,
            flags=cv2.SOLVEPNP_SQPNP
        )

        if not ok:
            return None

        rvec, tvec = cv2.solvePnPRefineLM(
            obj, img, K, dist, rvec, tvec
        )

        if not np.isfinite(rvec).all():
            return None

        if not np.isfinite(tvec).all():
            return None

        R, _ = cv2.Rodrigues(rvec)

        depths = (R @ model_pts.T + tvec)[2]

        if not np.all(depths > 0):
            return None

        projected, _ = cv2.projectPoints(
            obj, rvec, tvec, K, dist
        )

        errors = np.linalg.norm(
            projected.reshape(-1, 2) - img,
            axis=1
        )

        rms = float(np.sqrt(np.mean(errors ** 2)))

        if not np.isfinite(rms):
            return None

        if rms > max_reproj_px:
            return None

        return rvec, tvec, rms, int(keep.sum())

    except cv2.error:
        return None



# ---------------------------------------------------------------------------
# Smoothing (optional)
# ---------------------------------------------------------------------------
class PoseSmoother:
    """Exponential moving average on position, normalised lerp on rotation.

    alpha = 1.0 means no smoothing; 0.3-0.5 removes most jitter.
    """

    def __init__(self, alpha=0.5):
        self.alpha = alpha
        self.t = None
        self.q = None

    def update(self, t, q):
        t = np.asarray(t, dtype=np.float64).reshape(3)
        q = np.asarray(q, dtype=np.float64).reshape(4)
        if self.t is None:
            self.t, self.q = t, q
        else:
            if np.dot(self.q, q) < 0:   # take the short way round
                q = -q
            self.t = self.alpha * t + (1 - self.alpha) * self.t
            self.q = self.alpha * q + (1 - self.alpha) * self.q
            self.q /= np.linalg.norm(self.q)
        return self.t.copy(), self.q.copy()


# ---------------------------------------------------------------------------
# Images without cv_bridge
# ---------------------------------------------------------------------------
def fill_image_msg(msg, frame_bgr):
    """Copy an OpenCV BGR image into a sensor_msgs/Image message.

    We avoid cv_bridge on purpose: it is compiled against a specific NumPy
    version and breaks easily when pip packages (e.g. ultralytics) are added.
    """
    h, w = frame_bgr.shape[:2]
    msg.height = h
    msg.width = w
    msg.encoding = 'bgr8'
    msg.is_bigendian = 0
    msg.step = w * 3
    msg.data = array.array('B', np.ascontiguousarray(frame_bgr).tobytes())
    return msg
