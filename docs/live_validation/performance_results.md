# Raspberry Pi Live Performance Validation

Date: 13 December 2026
Hardware: Raspberry Pi 4 Model B (8 GB)
Environment: ROS 2 Jazzy, Docker
Model: YOLO11n Pose NCNN
Camera resolution: 640x480
Model input size: 416

## Experimental results

| Configuration | Image rate (Hz) | Temperature |
|---|---:|---:|
| RViz 30 FPS - Run 1 | 0.972 | 84.7 C observed |
| RViz 30 FPS - Run 2 | 0.962 | 84.7 C observed |
| Without RViz | 3.951 | 77.4 C max observed |
| RViz 10 FPS | 2.743 | 76.9 C observed |

## Hardware diagnostics

Original throttling: 0xe0006
After cooling: 0xe0000
Optimised throttling: 0xe0000
Optimised CPU frequency: approximately 1.8 GHz
Available RAM during initial test: 6.6 GiB

## Additional measurements

Original TF publication rate: 0.957 Hz
Optimised minimum image interval: 0.303 s
Optimised maximum image interval: 0.679 s
Optimised measurement window: 66 samples

## Configuration changes

- Corrected ROS_DOMAIN_ID from 09 to 9.
- Reduced RViz rendering target from 30 to 10 FPS.
- Preserved camera and model resolutions.
- Preserved detection and pose rejection thresholds.

## Observed improvement

Original mean image rate: 0.967 Hz
Optimised image rate: 2.743 Hz
Relative improvement: 183.7 percent
Speed multiplier: approximately 2.84
Observed temperature reduction: 7.8 C

## Limitations

Temperature and rendering workload were not
independently controlled.

Image publication rate is not isolated model
inference speed or RViz rendering speed.

Short benchmarks do not establish sustained
thermal stability.

The provisional 3 Hz performance target was
not reached.

All five objects require final RViz verification
under the optimised configuration.
