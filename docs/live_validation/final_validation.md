# Final System Validation

Date: 14 December 2026
Group: 09
Hardware: Raspberry Pi 4 Model B
Environment: ROS 2 Jazzy and Docker
Baseline commit: 35ea754

## Deployment verification

- Docker container successfully recreated.
- ROS_DOMAIN_ID permanently configured as 9.
- ROS package successfully rebuilt.
- Total build time: 6.33 seconds.
- RViz rendering target: 10 FPS.
- Single-command system launch successful.
- Camera resolution: 640x480.
- NCNN pose model successfully loaded.

## Individual object results

| Object | Method | TF frame | RViz |
|---|---|---|---|
| BOSS | ArUco ID 0 | boss_box | Pass |
| White | ArUco ID 1 | white_box | Pass |
| Casio | YOLO11 Pose | casio_box | Pass |
| Prince | YOLO11 Pose | prince_box | Pass |
| Stapler | YOLO11 Pose | stapler | Pass |

## Observed reprojection errors

| Object | Error range (pixels) |
|---|---|
| BOSS | 0.1-0.9 |
| White | 0.1-1.0 |
| Casio | 3.6-7.9 |
| Prince | 2.4-5.8 |
| Stapler | 5.9-8.0 |

ArUco errors are mean corner reprojection errors.
Markerless errors are RMS reprojection errors.

## Optional requirements

- Simultaneous BOSS and White detection demonstrated.
- Simultaneous BOSS and Casio detection demonstrated.
- Tagged and markerless pose estimation demonstrated together.
- Alternative dark background successfully tested.

## Thermal results

Initial temperature: 39.9 C
Final loaded temperature: 79.8 C
Throttling status: 0x0
Loaded CPU frequency: approximately 1.8 GHz
Temperature after stopping: 69.1 C

## Evidence

Seven RViz photographs are stored in screenshots/.
Experimental terminal logs are stored in logs/.
Previous benchmarks are recorded in performance_results.md.

## Limitations

- Successful visualisation does not establish perfect detection accuracy.
- Physical pose accuracy requires independent ground-truth measurements.
- Markerless detection remains sensitive to viewing conditions.
- Stapler estimates frequently approach the 8 pixel rejection threshold.
- Photographs establish visualisation but not continuous rotation response.
- Sustained thermal performance requires adequate cooling.
- RViz rendering FPS differs from image publication FPS.
