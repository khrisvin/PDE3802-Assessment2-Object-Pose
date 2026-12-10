"""Standalone calibrated ArUco pose diagnostic for Group 09."""
import cv2
import numpy as np
from pathlib import Path

with np.load(Path(__file__).with_name('calib.npz')) as calib:
    K = calib['K']
    dist = calib['dist']
    width = int(calib['width'].item())
    height = int(calib['height'].item())

L = 0.050
obj = np.array([[-L/2,L/2,0], [L/2,L/2,0], [L/2,-L/2,0], [-L/2,-L/2,0]], dtype=np.float32)
names = {0: 'BOSS Box', 1: 'White Box'}
dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)
params = cv2.aruco.DetectorParameters()
params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
detector = cv2.aruco.ArucoDetector(dictionary, params)
cap = cv2.VideoCapture(0)
try:
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    if not cap.isOpened():
        raise RuntimeError('Camera not detected')
    print('ArUco pose started. Q to quit.')
    while True:
        ret, frame = cap.read()
        if not ret:
            print('Camera frame failed')
            break
        if frame.shape[:2] != (height, width):
            raise RuntimeError('Camera resolution does not match calibration')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = detector.detectMarkers(gray)
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
            row = 0
            for i, mid in sorted(enumerate(ids.flatten()), key=lambda pair: pair[1]):
                if int(mid) not in names:
                    continue
                pts = corners[i].reshape(4, 2).astype(np.float32)
                ok, rvec, tvec = cv2.solvePnP(obj, pts, K, dist, flags=cv2.SOLVEPNP_IPPE_SQUARE)
                if not ok or not np.isfinite(tvec).all() or not np.isfinite(rvec).all() or tvec[2,0] <= 0:
                    continue
                projected, _ = cv2.projectPoints(obj, rvec, tvec, K, dist)
                err = np.sqrt(np.mean(np.sum((projected.reshape(4,2)-pts)**2, axis=1)))
                x, y, z = tvec.flatten()
                distance = np.linalg.norm(tvec)
                cv2.drawFrameAxes(frame, K, dist, rvec, tvec, 0.025)
                lines = [f'{names[int(mid)]} ID {mid}', f'X:{x:.3f} Y:{y:.3f} Z:{z:.3f} m', f'Distance:{distance:.3f} m Error:{err:.2f} px', f'Rvec: {np.round(rvec.flatten(),3)}']
                for j, text in enumerate(lines):
                    pos = (10, 25 + row*100 + j*22)
                    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0,0,0), 3)
                    cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0,255,0), 1)
                row += 1
        cv2.imshow('PDE3802 ArUco Pose', frame)
        if cv2.waitKey(1) & 0xFF in (ord('q'), ord('Q')):
            break
finally:
    cap.release()
    cv2.destroyAllWindows()
