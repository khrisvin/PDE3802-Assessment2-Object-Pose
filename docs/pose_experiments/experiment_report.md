\# Independent Object Pose Estimation Experiments



\*\*Module:\*\* PDE3802 – Artificial Intelligence  

\*\*Assessment:\*\* Assessment 2 – Object Pose Estimation  

\*\*Group:\*\* 09  

\*\*Team members:\*\* Khrisvin Nepaulsing and Vanshika  

\*\*Hardware platform:\*\* Raspberry Pi 4 Model B  

\*\*Model:\*\* YOLO11n Pose V1  

\*\*Camera calibration:\*\* V3  



\## 1. Objective



The objective of these experiments was to evaluate the performance and reliability of the keypoint-based 3D object pose estimation pipeline developed for the three unmarked objects:



\- Prince chocolate box

\- Casio watch box

\- Blue stapler



Although the trained YOLO11n Pose model demonstrated successful object detection, accurate object detection alone does not guarantee accurate 3D position and orientation estimation.



A series of independent experiments was therefore conducted to investigate keypoint localisation, camera calibration, geometric correspondence, reprojection errors and deployment model compatibility.



The additional objective was to implement geometric validation to prevent unreliable pose estimates from being accepted for subsequent ROS 2 transformation broadcasting.



\## 2. Experimental Setup



The experiments were performed offline on a Windows computer using photographs previously captured with the Raspberry Pi camera.



The following configuration was used:



| Parameter | Configuration |

|---|---|

| Camera resolution | 640 × 480 pixels |

| Camera calibration | Calibration V3 |

| Calibration RMS error | 0.613 pixels |

| AI architecture | YOLO11n Pose |

| Model input size | 416 pixels |

| Keypoints per object | 6 |

| Minimum detection confidence | 0.4 |

| Minimum keypoint confidence | 0.5 |

| Minimum valid keypoints | 4 |

| Pose estimation algorithm | SQPnP |

| Pose refinement | Levenberg–Marquardt |

| Reference model | PyTorch |

| Deployment model | NCNN |



A total of 18 photographs excluded from the original training dataset were used during the baseline investigation. These consisted of 15 general test photographs and three photographs captured at a nominal distance of 50 cm.



The camera intrinsic matrix was approximately:



| | | |

|---:|---:|---:|

| 907.226 | 0 | 283.264 |

| 0 | 951.685 | 162.578 |

| 0 | 0 | 1 |



The measured 3D object landmarks were defined in metres and stored in the object configuration file.



\## 3. Baseline Pose Estimation



The original laboratory pose estimation implementation was initially tested using the trained PyTorch model.



All 18 photographs produced mathematical pose solutions. However, visual inspection and reprojection errors revealed inaccuracies in the estimated poses.



\### 3.1 General Test Results



| Object | Images | Mean reprojection error | Minimum error | Maximum error |

|---|---:|---:|---:|---:|

| Prince box | 5 | 5.98 px | 4.0 px | 7.9 px |

| Casio box | 5 | 6.28 px | 4.5 px | 9.5 px |

| Stapler | 5 | 13.88 px | 9.6 px | 19.9 px |

| Overall | 15 | 8.71 px | 4.0 px | 19.9 px |



The stapler demonstrated substantially higher reprojection errors than the rectangular objects.



\### 3.2 Nominal 50 cm Test



| Object | Nominal distance | Estimated Z depth | Mean reprojection error |

|---|---:|---:|---:|

| Prince box | 50 cm | 40.60 cm | 6.7 px |

| Casio box | 50 cm | 48.30 cm | 7.0 px |

| Stapler | 50 cm | 73.91 cm | 9.8 px |



Visual inspection identified several issues:



\- Predicted Prince box landmarks extended beyond the physical packaging.

\- Some Casio upper landmarks appeared above the physical object.

\- Stapler landmarks were clustered or displaced from their intended physical locations.

\- Certain viewing angles made individual landmarks difficult to distinguish.



These findings indicated that successful object classification and high keypoint confidence were insufficient to guarantee physically accurate pose estimation.



The nominal distance comparisons were treated as indicative because the exact relationship between the physical measurement reference and the object coordinate origin had not been independently established.



\## 4. Manual Keypoint Control Experiment



A manual keypoint experiment was performed on the Prince box to investigate the contribution of automatic keypoint localisation errors.



Instead of using the six landmarks predicted by YOLO, four clearly identifiable corners of the front face were manually selected.



The selected image coordinates were:



| Keypoint | X coordinate | Y coordinate |

|---|---:|---:|

| k0 | 162 | 271 |

| k1 | 503 | 264 |

| k2 | 506 | 155 |

| k3 | 160 | 158 |



The same camera calibration and pose estimation algorithm were retained.



\### Results



| Measurement | Automatic | Manual |

|---|---:|---:|

| Number of landmarks | 6 | 4 |

| Estimated Z depth | 40.60 cm | 44.19 cm |

| Euclidean distance | 41.30 cm | 44.87 cm |

| Mean reprojection error | 6.70 px | 3.14 px |

| RMS reprojection error | Not recorded | 3.20 px |



The manual experiment reduced the mean reprojection error by approximately 53.1%.



The estimated depth also moved closer to the nominal distance, improving from 40.60 cm to 44.19 cm.



However, a remaining discrepancy of approximately 5.81 cm indicated that automatic landmark localisation was unlikely to be the only factor influencing the distance estimate.



Possible additional factors included camera intrinsic accuracy, physical object measurements, measurement reference and planar pose ambiguity.



The experiment used four coplanar landmarks rather than six landmarks. Consequently, it was considered a diagnostic control rather than a complete validation of the object's six-degree-of-freedom pose.



\## 5. Camera Calibration Diagnostic



A further experiment investigated the influence of lens distortion on the estimated Prince box pose.



The same four manually selected landmarks and camera intrinsic matrix were used under two configurations:



1\. Original camera distortion coefficients.

2\. Distortion coefficients temporarily set to zero.



\### Results



| Measurement | Original calibration | Without distortion |

|---|---:|---:|

| Estimated Z depth | 44.19 cm | 45.11 cm |

| Euclidean distance | 44.87 cm | 45.78 cm |

| Mean reprojection error | 3.14 px | 2.85 px |

| RMS reprojection error | 3.20 px | 2.94 px |



Removing distortion increased the estimated depth by approximately 0.92 cm.



Although a small improvement was observed, the remaining discrepancy indicated that disabling distortion was not sufficient to resolve the problem.



The original calibration coefficients were therefore retained.



Further independent calibration verification is required before drawing conclusions about the overall accuracy of the camera intrinsic parameters.



\## 6. Stapler Keypoint Ordering Diagnostic



The stapler demonstrated the highest reprojection errors during the baseline experiments.



One possible explanation was a mismatch between the keypoint annotation order and the corresponding 3D object coordinates.



The stapler's k2 and k3 ordering differs from the convention used for the rectangular objects.



An experiment was therefore conducted using six stapler photographs to compare the original landmark configuration against a temporary configuration where k2 and k3 were exchanged.



\### Results



| Test | Original ordering | Swapped k2/k3 |

|---|---:|---:|

| S1 | 19.88 px | 22.42 px |

| S2 | 13.12 px | 14.84 px |

| S3 | 13.67 px | 14.74 px |

| S4 | 13.15 px | 15.83 px |

| S5 | 9.64 px | 13.64 px |

| Nominal 50 cm | 9.79 px | 11.37 px |

| Average | 13.21 px | 15.47 px |



Swapping the two landmarks increased the average reprojection error by approximately 17.1%.



The alternative configuration performed worse in every tested photograph.



Consequently, the proposed k2/k3 exchange was rejected, and the original 3D keypoint configuration was retained.



This experiment did not establish that every existing landmark correspondence was correct, but it demonstrated that exchanging these two landmarks was not an effective solution.



\## 7. Individual Keypoint Ablation Analysis



A leave-one-out experiment was conducted to determine whether a particular stapler landmark was disproportionately responsible for the high reprojection errors.



Each landmark was individually excluded while the remaining five landmarks were used to estimate the object pose.



Both the retained-landmark error and the error across all six original landmarks were recorded.



\### Results



| Configuration | Retained-point mean error | All-point mean error |

|---|---:|---:|

| All landmarks | 13.21 px | 13.21 px |

| Exclude k0 | 12.82 px | 14.62 px |

| Exclude k1 | 10.69 px | 13.96 px |

| Exclude k2 | 9.87 px | 13.69 px |

| Exclude k3 | 12.21 px | 14.29 px |

| Exclude k4 | 12.05 px | 15.03 px |

| Exclude k5 | 13.84 px | 16.25 px |



Excluding k2 produced the largest reduction in retained-landmark error, approximately 25.3%.



However, the overall reprojection error increased.



Furthermore, removing k2 increased the estimated depth of the nominal 50 cm photograph from 73.91 cm to 79.48 cm.



The results did not support permanently removing any individual landmark.



\### Keypoint Confidence



The predicted stapler keypoint confidence values ranged from approximately 0.962 to 1.000, despite the relatively high reprojection errors.



This demonstrated that high neural network confidence did not necessarily correspond to accurate physical landmark localisation.



Increasing the confidence threshold alone was therefore considered insufficient.



The results suggested that the stapler required a broader investigation of annotation consistency, landmark visibility, physical geometry and prediction accuracy.



\## 8. Geometric Pose Solver Improvements



The original laboratory pose estimation implementation was adapted to introduce additional geometric validation.



The following improvements were implemented:



\- Validation of matching 2D and 3D landmark counts.

\- Filtering of non-finite numerical values.

\- Validation of image coordinate boundaries.

\- Filtering of missing and low-confidence landmarks.

\- Rejection of insufficient landmark correspondences.

\- Rejection of collinear 3D landmark configurations.

\- Verification of positive camera-relative landmark depths.

\- Calculation of RMS reprojection error.

\- Automatic rejection of poses exceeding a provisional error threshold.

\- Handling of OpenCV pose estimation exceptions.



The SQPnP algorithm and Levenberg–Marquardt refinement were retained.



A provisional maximum RMS reprojection error of 8.0 pixels was introduced.



\### Validated PyTorch Results



The improved solver was evaluated using the 15 general test photographs.



| Object | Detected | Accepted poses | Rejected poses |

|---|---:|---:|---:|

| Prince box | 5 | 5 | 0 |

| Casio box | 5 | 4 | 1 |

| Stapler | 5 | 0 | 5 |

| Total | 15 | 9 | 6 |



The pose acceptance rate was 60%.



The average RMS reprojection error among accepted poses was approximately 5.97 pixels.



The improved implementation successfully prevented geometrically inconsistent estimates from being accepted. However, it did not directly correct the underlying landmark predictions.



In particular, the stapler remained unresolved and required further investigation.



The 8-pixel RMS threshold was treated as a provisional engineering parameter rather than an independently validated physical accuracy requirement.



\## 9. NCNN Deployment Model Comparison



The exported NCNN model was evaluated on Windows using the same photographs, camera calibration, 3D object configuration and improved pose solver.



NCNN version 1.0.20261020 was successfully installed and imported.



The purpose of this experiment was to verify compatibility between the exported deployment model and the geometric pose estimation pipeline before Raspberry Pi integration.



\### Overall Results



| Metric | PyTorch | NCNN |

|---|---:|---:|

| Photographs tested | 15 | 15 |

| Objects detected | 15 | 14 |

| Detection rate | 100% | 93.3% |

| Accepted poses | 9 | 8 |

| Rejected poses | 6 | 6 |

| Missed detections | 0 | 1 |

| Pose acceptance rate | 60.0% | 53.3% |

| Mean RMS of accepted poses | 5.97 px | 3.88 px |



\### Matched Photograph Comparison



To provide a more consistent comparison, the eight photographs for which both models produced accepted poses were compared separately.



| Test | PyTorch RMS | NCNN RMS |

|---|---:|---:|

| P1 | 8.0 px | 5.6 px |

| P2 | 7.5 px | 5.9 px |

| P4 | 4.2 px | 3.7 px |

| P5 | 4.5 px | 3.7 px |

| C2 | 6.2 px | 2.6 px |

| C3 | 6.5 px | 2.6 px |

| C4 | 5.6 px | 2.6 px |

| C5 | 4.6 px | 4.3 px |

| Average | 5.89 px | 3.88 px |



Based on the unrounded averages calculated from the displayed results, the NCNN model reduced the matched mean RMS reprojection error by approximately 34.2%.



NCNN produced lower reprojection errors in all eight matched photographs.



However, it failed to detect one Prince box photograph, resulting in a lower overall pose acceptance rate.



Both models failed to produce an accepted stapler pose.



These findings demonstrated successful Windows compatibility with the NCNN deployment model, but did not establish superior physical pose accuracy or Raspberry Pi performance.



NCNN was retained as the intended deployment model, while PyTorch remained the reference implementation.



\## 10. Limitations and Future Improvements



Several limitations were identified during the experiments.



\### 10.1 Stapler Pose Estimation



The stapler produced consistently high reprojection errors. Neither landmark ordering changes nor individual landmark removal resolved the problem.



Further work is required to investigate annotation consistency, physical landmark geometry and viewpoint-dependent predictions.



\### 10.2 Camera Calibration



Although Calibration V3 achieved an RMS calibration error of 0.613 pixels, discrepancies remained between nominal physical distances and estimated depths.



Independent calibration verification is therefore required.



\### 10.3 Landmark Visibility



Some testing viewpoints resulted in partially hidden or overlapping landmarks, particularly for the stapler.



Additional experiments using oblique viewpoints would provide more information about landmark visibility and pose reliability.



\### 10.4 Physical Ground Truth



The general test photographs did not contain independently verified ground-truth translations or rotations.



Reprojection error was therefore used as a geometric consistency metric rather than a complete measurement of physical pose accuracy.



\### 10.5 Deployment Performance



The NCNN pipeline was successfully verified on Windows. However, Raspberry Pi inference speed, end-to-end latency and real-time pose stability remain to be evaluated.



\### 10.6 ROS 2 Integration



The improved solver still requires integration and testing within the ROS 2 environment.



Future work includes:



\- Verifying camera and solver compatibility.

\- Integrating ArUco and YOLO-based pose estimation.

\- Resolving stapler landmark inconsistencies.

\- Investigating robust outlier rejection.

\- Broadcasting accepted object transformations.

\- Visualising all five objects in RViz.

\- Evaluating pose stability during object movement.

\- Conducting a complete live demonstration.



\## 11. Attribution



The initial pose estimation utilities and offline keypoint pose checking script were derived from the laboratory materials provided for the PDE3802 module.



The original implementation served as the foundation for the subsequent diagnostic experiments and geometric validation improvements.



OpenCV was used for camera calibration, image processing, SolvePnP, pose refinement and reprojection calculations.



Ultralytics YOLO11n Pose was used for object detection and keypoint prediction, while NCNN was selected as the intended deployment inference framework.



ChatGPT was used as an assistive tool for technical guidance, experimental design, debugging, code adaptation, numerical analysis and preparation of a working documentation draft.



The experimental results presented in this report were obtained from actual program executions. The final implementation, documentation, individual contributions and experimental conclusions must be reviewed and verified by the project team.



\## Conclusion



The independent experiments demonstrated that successful object detection and high keypoint confidence do not necessarily guarantee accurate 3D pose estimation.



The manual landmark experiment identified keypoint localisation as an important contributor to pose inconsistency. Subsequent calibration, landmark ordering and ablation experiments helped eliminate several proposed corrective approaches.



The improved geometric validation pipeline successfully rejected unreliable estimates and established a more controlled foundation for ROS 2 integration.



The NCNN deployment model was also successfully tested on Windows, producing lower reprojection errors across matched accepted poses, although its overall detection and pose acceptance rates were slightly lower than those of PyTorch.



Further work is required to resolve stapler pose estimation, independently verify physical accuracy and complete the Raspberry Pi, ROS 2, TF and RViz integration.

