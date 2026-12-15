# PDE3802 — Assessment 2: Object Detection and 3D Pose Estimation

Group 09 | Middlesex University Mauritius

Team: Khrisvin Nepaulsing and Vanshika Gunnasya

## Final presentation and demonstration

- [Group 09 Final Presentation (PowerPoint)](docs/presentation/Group09_Presentation.pptx)
- [Group 09 Demonstration Video (YouTube)](https://youtu.be/MG5__MB1tfI)

## Overview

This ROS 2 Jazzy project estimates camera-relative 3D object poses on a Raspberry Pi 4 Model B. Two objects use ArUco markers and three use a custom YOLO11n Pose model exported to NCNN. Accepted poses are broadcast through TF and visualised in RViz2 together with the annotated camera image.

The tested deployment used a USB camera at 640 × 480. The assessment brief specifies a PiCamera; confirm acceptance of the USB camera with the lecturer. The supplied calibration is specific to the tested camera and resolution.

## Objects

| Object | Method | TF child frame |
|---|---|---|
| BOSS box | ArUco ID 0 | `boss_box` |
| White box | ArUco ID 1 | `white_box` |
| Casio box | YOLO11 Pose | `casio_box` |
| Prince box | YOLO11 Pose | `prince_box` |
| Stapler | YOLO11 Pose | `stapler` |

## Architecture

```mermaid
flowchart TD
    A[Calibrated camera] --> B[ArUco corner detection]
    A --> C[NCNN keypoint inference]
    B --> D[IPPE Square pose]
    C --> E[SolvePnP and refinement]
    E --> F[Geometric validation]
    D --> G[Pose smoothing and quaternion conversion]
    F --> G
    G --> H[ROS 2 TF]
    H --> I[RViz2]
    A --> J[Annotated image output]
    J --> I
```

The static transform links `camera_link` to `camera_optical_frame`. Object translations are in metres and rotations are represented by quaternions. The optical frame uses X right, Y down and Z forward. The markerless pipeline associates predicted 2D keypoints with measured 3D landmarks, estimates pose and rejects solutions that fail geometric checks.

## Requirements

- Raspberry Pi 4 Model B with a supported 64-bit Linux environment, Docker and Docker Compose.
- Tested USB camera, physical objects and correctly sized markers; monitor and active graphical desktop for RViz.
- Adequate cooling and storage; internet access for first-time image build.
- ROS 2 Jazzy, OpenCV 4.11.0.86, NumPy below 2, CPU PyTorch, Ultralytics and NCNN (installed by the Dockerfile).

The Compose configuration uses host networking, host IPC, device mounts and privileged mode for the lab. Use only in a trusted lab environment. Do not commit X11 credentials or GitHub access tokens.

## Installation

Run the following on the Raspberry Pi host, not in Windows PowerShell. Obtain authorised GitHub access first if the repository is private.

```bash
git clone https://github.com/khrisvin/PDE3802-Assessment2-Object-Pose.git
cd PDE3802-Assessment2-Object-Pose
mkdir -p ~/ros2_ws/src
cp -a pde3802_pose ~/ros2_ws/src/
cd docker
docker compose up -d --build
```

These commands assume a fresh workspace and no conflicting container named `ros_dev`. For an existing deployment, review local changes before copying files or recreating the container. If the image is already built, use `docker compose up -d --no-build`. The fresh-clone procedure should be checked by a team member before submission.

For the tested Pi desktop session (display `:0`), refresh the X11 authorisation file from the host:

```bash
docker cp /home/pde3802/.Xauthority ros_dev:/root/.Xauthority
docker exec -it ros_dev bash
```

Inside the Docker container:

```bash
chmod 600 /root/.Xauthority
export XAUTHORITY=/root/.Xauthority
cd /root/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select pde3802_pose
source install/setup.bash
echo "$ROS_DOMAIN_ID"
ros2 pkg executables pde3802_pose
```

Expected domain ID: `9`. The package executable is `object_pose_node`. Other desktop sessions may require a different DISPLAY or Xauthority path.

## Run the system

Inside the container, with the workspace sourced and the camera connected:

```bash
export XAUTHORITY=/root/.Xauthority
ros2 launch pde3802_pose pose_demo.launch.py
```

For headless operation:

```bash
ros2 launch pde3802_pose pose_demo.launch.py rviz:=false
```

An alternative configuration can be supplied using the `config_file` launch argument with an absolute path inside the container. Stop the launch with Ctrl+C before starting another instance.

## Expected outputs and demonstration

The terminal should report camera opening, model loading and accepted object translations with reprojection errors when suitable objects are visible. RViz should display the annotated image and object TF frames, with `camera_link` as the fixed frame. Present each object individually, move it slowly and rotate it while observing its frame. Two-object detection has also been demonstrated.

In a second shell inside the same container, inspect ROS topics and an example transform:

```bash
source /root/ros2_ws/install/setup.bash
ros2 topic list
ros2 run tf2_ros tf2_echo camera_optical_frame boss_box
```

The BOSS marker must be visible for fresh transforms. Repeat with the other child frame names as required.

## Configuration

Edit `pde3802_pose/config/objects.yaml`, synchronise the package into the deployed workspace and rebuild as necessary. Restart the launch after changes.

| Parameter | Value / purpose |
|---|---|
| Camera device | 0 |
| Width × height | 640 × 480 |
| Configured processing rate | 15 Hz target, not measured throughput |
| Calibration | `config/calib.npz` |
| ArUco dictionary | `DICT_5X5_100` |
| Marker side length | 0.05 m |
| Model | `models/best_ncnn_model` |
| Model image size | 416 |
| Detection confidence | 0.4 |
| Keypoint confidence | 0.5 |
| Markerless maximum reprojection error | 8 px |
| Smoothing alpha | 0.6 |
| Parent frame | `camera_optical_frame` |
| ROS domain | 9 |
| RViz rendering target | 10 FPS |

Print markers without scaling and verify the black square measures 50 mm. Recalibrate if the camera, lens or resolution changes.

## Dataset and model evidence

The corrected dataset has 380 images, 453 object annotations and 20 negative images. The grouped split contains 271 training, 69 validation and 40 test images. Thirteen invalid keypoint coordinates were corrected; grouping reduced flagged cross-split similar pairs from 155 to zero under the implemented hash criterion. This does not prove complete scene independence.

YOLO11n Pose training stopped after 88 epochs; epoch 58 was selected for deployment. Each markerless object has six defined 3D landmarks.

| Held-out metric | PyTorch | NCNN |
|---|---:|---:|
| Box mAP50 | 100.00% | 100.00% |
| Box mAP50–95 | 91.40% | 91.47% |
| Pose mAP50 | 85.48% | 85.48% |
| Pose mAP50–95 | 73.24% | 71.63% |

These metrics come from a small held-out subset (40 images, 48 instances) and are not measures of absolute 3D pose accuracy. The raw training dataset is not included in the tracked file listing; the repository includes deployment weights and dataset documentation. Retraining requires access to the preserved dataset separately.

## Live validation

All five objects were individually visualised in RViz on 14 December 2026. Simultaneous tagged-object detection and hybrid tagged/markerless detection were demonstrated, including an alternative background.

On 13 December the observed annotated-image publication rate was approximately 0.97 Hz before optimisation, 3.95 Hz headless and 2.74 Hz with optimised RViz. These were short tests under different thermal and rendering conditions, not controlled model-only inference benchmarks. The final loaded temperature on 14 December was 79.8°C with throttling flags `0x0`; the system was stopped to cool down.

See [final validation](docs/live_validation/final_validation.md), [performance measurements](docs/live_validation/performance_results.md) and [photographic evidence](docs/live_validation/screenshots/).

![Simultaneous ArUco detection](docs/live_validation/screenshots/06_simultaneous_aruco.webp)

## Repository guide

| Path | Purpose |
|---|---|
| `docker/` | Dockerfile and Compose configuration |
| `pde3802_pose/` | ROS package, launch, calibration, configuration, models and RViz settings |
| `markers/` | Printable ArUco markers |
| `tools/` | Calibration, detection and diagnostic scripts |
| [ArUco experiments](docs/aruco_testing.md) | Marker tests |
| [Dataset annotation](docs/dataset_annotation.md) | Annotation methodology |
| [Dataset acquisition](docs/dataset_capture.md) | Casio and Prince dataset acquisition and annotation |
| [Dataset validation](docs/dataset_validation.md) | Correction and grouped splitting |
| [Model training](docs/model_training/training_report.md) | Training and held-out evaluation |
| [Pose experiments](docs/pose_experiments/experiment_report.md) | Geometric pose evaluation |
| [Live validation](docs/live_validation/final_validation.md) | Final deployment evidence |
| [Deployment verification](docs/live_validation/deployment_verification.md) | Raspberry Pi, Docker, camera and startup verification |

Earlier reports describe the system at their respective development stages; the final validation record supersedes earlier statements about pending ROS integration and live testing.

## Troubleshooting

| Symptom | Action |
|---|---|
| Camera fails to open | Check camera connection, `v4l2-ctl --list-devices`, device index and other camera processes. |
| Incorrect resolution | Verify 640 × 480 and matching calibration. |
| ROS package not found | Build the package and source the workspace. |
| Python cannot import rclpy | Source /opt/ros/jazzy/setup.bash and /root/ros2_ws/install/setup.bash before running Python. |
| ROS nodes cannot discover one another | Verify domain ID 9 and use the same container/network environment. |
| RViz cannot connect to display | Verify active Pi desktop, DISPLAY and refreshed Xauthority file; do not disable access control globally. |
| Marker not detected | Verify dictionary, ID, printed size, lighting and visible corners. |
| Markerless pose missing | Use clear front/top landmarks and suitable lighting; low confidence or geometric checks may reject a pose. |
| Slow or unstable operation | Check host temperature and throttling with `vcgencmd measure_temp` and `vcgencmd get_throttled`; improve airflow, stop near the team's 80°C threshold, or use headless mode for diagnosis. |

## Limitations

- Casio keypoint localisation is weak on the held-out subset (NCNN pose mAP50–95: 26.8%).
- Stapler live reprojection errors frequently approach the 8 px acceptance threshold.
- Reprojection error is not independent ground-truth translation or rotation accuracy.
- Static photographs cannot establish continuous motion response or frame-by-frame reliability.
- All five objects simultaneously have not been demonstrated.
- Sustained thermal stability and fresh-environment reproducibility require further verification.
- The USB camera differs from the camera specified in the brief; lecturer acceptance is not yet verified.

## Individual responsibilities

The following allocations are based on the team's confirmed account of work completed.

| Work area | Responsible member(s) |
|---|---|
| Object selection | Both |
| Camera calibration | Khrisvin |
| ArUco implementation | Khrisvin |
| Casio and Prince dataset capture | Vanshika |
| Stapler, mixed and background image capture | Khrisvin |
| Physical keypoint measurements | Khrisvin |
| Roboflow annotations | Both |
| Dataset validation and correction | Khrisvin |
| YOLO11 model training | Both |
| NCNN export | Khrisvin |
| SolvePnP experiments | Khrisvin |
| Docker configuration | Vanshika |
| ROS 2 integration and RViz configuration | Khrisvin |
| Live testing and optimisation | Both |
| Experimental documentation | Both |


The contribution audit on 14 December 2026 recorded 21 commits: 20 attributed to Khrisvin and one attributed to Vanshika. The responsibility table records team-confirmed work separately from Git author metadata.

### Contribution declaration

| Team member | Completion of assigned responsibilities |
|---|---:|
| Khrisvin Nepaulsing (M01003462) | 100% |
| Vanshika Gunnasya (M00991475) | 100% |

## Acknowledgements

## Generative AI declaration

ChatGPT was used to assist with project planning,
technical explanations, code generation and suggestions,
debugging, troubleshooting, experimental analysis,
documentation, presentation drafting and design,


The team is responsible for reviewing, understanding,
testing and validating the submitted work.


