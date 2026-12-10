# ArUco Detection and 3D Pose Estimation Testing

## 1. Project Information

- **Module:** PDE3802 – Artificial Intelligence
- **Assessment:** Assessment 2 – Object Pose Estimation
- **Group:** 09
- **Members:** Khrisvin Nepaulsing and Vanshika
- **Testing date:** 10 December 2026

## 2. Experimental Objective

The purpose of this experiment was to evaluate the detection and calibrated 3D pose estimation of two physical objects using ArUco markers and a Raspberry Pi camera.

The experiments investigated marker detection, simultaneous object recognition, pose estimation, distance accuracy and robustness under different environmental conditions.

## 3. Experimental Setup

| Parameter | Specification |
|---|---|
| Hardware | Raspberry Pi 4 Model B |
| Camera | Raspberry Pi Camera |
| Resolution | 640 × 480 pixels |
| OpenCV version | 4.10.0 |
| ArUco dictionary | DICT_5X5_100 |
| Marker size | 50 × 50 mm |
| Calibration file | calib.npz |
| Calibration RMS error | 0.613 pixels |
| Pose estimation method | SolvePnP – IPPE Square |
| Testing distances | 30 cm, 50 cm and 80 cm |

## 4. Physical Objects

| Object | Marker ID | Dimensions (mm) | Assigned TF frame |
|---|---|---|---|
| BOSS box | 0 | 131 × 110 × 78 | boss_box |
| White box | 1 | 86 × 76 × 54 | white_box |

Both markers were printed, physically measured and attached to flat surfaces on their respective objects.

## 5. Camera Calibration Parameters

| Parameter | Value |
|---|---:|
| fx | 907.22641231 |
| fy | 951.68517947 |
| cx | 283.26436378 |
| cy | 162.57822422 |

Distortion coefficients:

- k1 = -0.477961781
- k2 = 1.42190634
- p1 = 0.00190752173
- p2 = -0.00311079684
- k3 = -12.3056419

The calibration was performed at a resolution of 640 × 480 pixels, achieving an RMS reprojection error of 0.613 pixels.

## 6. ArUco Detection Results

| Test | Observed result |
|---|---|
| BOSS box individually | Stable |
| White box individually | Stable |
| Both boxes simultaneously | Stable |
| Detection at 30 cm | Stable |
| Detection at 50 cm | Stable |
| Detection at 80 cm | Stable |
| Viewing angle of approximately 45 degrees | Stable |
| Slow movement of both boxes | Stable |
| Reduced lighting | Stable |
| Partial occlusion of one marker corner | Stable |

All ten qualitative detection scenarios were reported as stable. However, these results represent visual observations rather than frame-by-frame statistical detection measurements.

## 7. Pose Estimation Implementation

The calibrated pose estimation script uses the four detected ArUco marker corners, the known physical marker dimensions, the camera intrinsic matrix and distortion coefficients.

OpenCV SolvePnP with the IPPE Square method calculates the rotation and translation vectors of each detected marker.

The live interface displays:

- Object name and marker ID.
- X, Y and Z translation coordinates in metres.
- Camera-to-marker distance.
- Rotation vector.
- RMS reprojection error.
- Three-dimensional coordinate axes.

The red, green and blue axes represent the marker's X, Y and Z axes respectively.

The estimated pose corresponds to the centre of the marker rather than the geometric centre of the physical box.

## 8. Functional Testing

| Functionality | Result |
|---|---|
| Simultaneous detection of both objects | Passed |
| Visualisation of coordinate axes | Passed |
| Display of X, Y and Z coordinates | Passed |
| Display of estimated distance | Passed |
| Display of reprojection error | Passed |
| Translation updates during movement | Passed |
| Orientation updates during rotation | Passed |

All seven functional tests passed during standalone testing.

## 9. Quantitative Distance Testing

| Object | Actual distance (m) | Estimated distance (m) | Absolute error (cm) | Percentage error | Reprojection error (px) |
|---|---:|---:|---:|---:|---:|
| BOSS | 0.300 | 0.285 | 1.5 | 5.00% | 1.52 |
| BOSS | 0.500 | 0.476 | 2.4 | 4.80% | 0.57 |
| BOSS | 0.800 | 0.789 | 1.1 | 1.38% | 0.15 |
| White | 0.300 | 0.289 | 1.1 | 3.67% | 1.72 |
| White | 0.500 | 0.479 | 2.1 | 4.20% | 0.63 |
| White | 0.800 | 0.779 | 2.1 | 2.63% | 0.19 |

## 10. Performance Summary

| Metric | Result |
|---|---:|
| Qualitative detection scenarios passed | 10/10 |
| Functional pose tests passed | 7/7 |
| Mean absolute distance error | 1.72 cm |
| Root mean square distance error | 1.79 cm |
| Mean absolute percentage error | 3.61% |
| Mean reprojection error | 0.80 px |
| Maximum absolute distance error | 2.40 cm |
| Minimum absolute distance error | 1.10 cm |
| Maximum percentage error | 5.00% |
| Maximum tested distance | 80 cm |

## 11. Discussion

The experimental results demonstrate that both ArUco markers can be detected individually and simultaneously under the tested conditions.

The estimated distances were close to the physically measured reference distances, with percentage errors ranging from approximately 1.38% to 5.00%.

Both objects exhibited higher reprojection errors at 30 cm compared with 50 cm and 80 cm. All six estimated distances were lower than their corresponding reference measurements, suggesting a possible systematic underestimation.

Potential contributing factors include camera calibration