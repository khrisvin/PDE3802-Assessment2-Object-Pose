# Raspberry Pi Deployment Verification

Date: 14 December 2026
Group: 09
Repository revision tested: baa7685

## Environment Verification

| Component | Verified result |
|---|---|
| Hardware | Raspberry Pi 4 Model B |
| Architecture | aarch64 |
| Container | ros_dev |
| ROS distribution | Jazzy |
| ROS Domain ID | 9 |
| DISPLAY | :0 |
| OpenCV | 4.11.0 |
| NumPy | 1.26.4 |
| PyTorch | 2.15.0+cpu |
| Ultralytics | 8.4.225 |
| NCNN | 1.0.20261020 |
| ROS Python | Import successful after sourcing |
| ROS executable | object_pose_node |

## Camera Verification

- USB camera detected at /dev/video0.
- Camera opened successfully.
- Frame captured successfully.
- Frame shape: (480, 640, 3).

## Application Startup

The following processes started successfully:

- static_transform_publisher
- object_pose_node
- rviz2

The camera configuration and NCNN keypoint model
loaded successfully.

All three processes terminated cleanly following
a user-initiated Ctrl+C interruption.

## Troubleshooting

The initial Python dependency check failed to
import rclpy because the ROS environment had
not been sourced.

The import succeeded after sourcing:

- /opt/ros/jazzy/setup.bash
- /root/ros2_ws/install/setup.bash

X11 authentication was refreshed before launching RViz.

## Thermal Verification

| Measurement | Result |
|---|---|
| Initial temperature | 44.3 C |
| Final temperature | 52.1 C |
| Temperature increase | 7.8 C |
| Initial throttling flags | 0x0 |
| Final throttling flags | 0x0 |

No throttling was recorded during the verification.

## Limitations

This short verification confirms dependency imports,
camera capture, model loading and application startup.

It does not establish sustained thermal stability,
fresh-install reproducibility or continuous object
pose accuracy.

Full object movement testing and demonstration
video recording remain separate activities.
