\# YOLO11n Pose Model Training, Evaluation and NCNN Deployment



\*\*Module:\*\* PDE3802 — Artificial Intelligence  

\*\*Assessment:\*\* Assessment 2 — Object Pose Estimation  

\*\*Group:\*\* 09  

\*\*Team members:\*\* Khrisvin Nepaulsing and Vanshika  

\*\*Experiment date:\*\* 12 December 2026  

\*\*Model version:\*\* V1



\## 1. Introduction



The objective of this stage was to train a custom deep learning model capable of detecting three unmarked physical objects and estimating their corresponding two-dimensional keypoints.



The predicted keypoints will subsequently be associated with measured three-dimensional object coordinates to estimate object position and orientation using the Perspective-n-Point (PnP) algorithm.



The three objects selected for keypoint-based pose estimation were:



\- Casio box

\- Prince box

\- Stapler



The two remaining assessment objects, the BOSS box and white box, utilise ArUco marker-based pose estimation.



YOLO11n Pose was selected as the baseline architecture because its relatively lightweight design is suitable for investigating deployment on resource-constrained embedded hardware such as the Raspberry Pi 4 Model B.



\## 2. Dataset Configuration



The corrected and validated dataset developed during the previous stage was used for model training.



The dataset contained 380 photographs, 453 object annotations and 20 negative background images.



\### 2.1 Dataset Distribution



| Subset | Images | Object instances | Background images |

|---|---:|---:|---:|

| Training | 271 | 300 | 14 |

| Validation | 69 | 105 | 4 |

| Testing | 40 | 48 | 2 |

| Total | 380 | 453 | 20 |



\### 2.2 Class Distribution



| Class | Training | Validation | Testing | Total |

|---|---:|---:|---:|---:|

| casio\_box | 96 | 37 | 20 | 153 |

| prince\_box | 102 | 34 | 14 | 150 |

| stapler | 102 | 34 | 14 | 150 |

| Total | 300 | 105 | 48 | 453 |



Each object was represented using six predefined keypoints associated with its measured physical geometry.



The dataset configuration specified:



\- Number of classes: 3

\- Keypoint shape: \[6, 3]

\- Original image resolution: 640 × 480 pixels

\- Training input resolution: 416 × 416 pixels

\- Keypoint coordinates: normalised X and Y coordinates with visibility information



The dataset had previously undergone numerical validation, annotation correction and grouped splitting to reduce identified cross-subset image similarity.



Further information regarding dataset preparation is available in `docs/dataset\_validation.md`.



\## 3. Training Environment



Model training was conducted using Google Colab with GPU acceleration.



| Component | Specification |

|---|---|

| Platform | Google Colab |

| GPU | NVIDIA Tesla T4 |

| Available GPU memory | 14,913 MiB |

| Python version | 3.13.18 |

| PyTorch version | 2.14.1+cu130 |

| Ultralytics version | 8.4.234 |

| CUDA acceleration | Enabled |

| Automatic Mixed Precision | Enabled |

| Dataset format | YOLO Pose |



The Automatic Mixed Precision compatibility checks completed successfully before training.



Ultralytics detected no corrupted photographs in the training or validation subsets.



\## 4. Model Architecture and Transfer Learning



The pretrained `yolo11n-pose.pt` model was used as the starting point.



Transfer learning enabled the utilisation of previously learned visual features while adapting the model to the custom object classes and keypoint configuration.



During model initialisation, Ultralytics automatically modified the original model configuration:



\- The class configuration was changed from 80 to 3 classes.

\- The keypoint configuration was changed from \[17, 3] to \[6, 3].

\- A total of 499 out of 541 pretrained weight items were successfully transferred.



\### 4.1 Model Architecture Summary



| Parameter | Value |

|---|---:|

| Architecture | YOLO11n Pose |

| Layers before fusion | 196 |

| Trainable model parameters | 2,672,991 total parameters |

| Gradient-enabled parameters | 2,672,975 |

| Reported computational complexity | 6.8 GFLOPs |

| Layers after fusion | 109 |

| Parameters after fusion | 2,665,195 |



The nano architecture was selected to balance detection accuracy, keypoint localisation performance and anticipated embedded inference requirements.



\## 5. Training Configuration



The following hyperparameters were used during the baseline training experiment.



| Hyperparameter | Value |

|---|---|

| Maximum epochs | 150 |

| Batch size | 16 |

| Image size | 416 |

| Early stopping patience | 30 |

| Optimiser selection | Automatic |

| Selected optimiser | AdamW |

| Initial selected learning rate | 0.001429 |

| Momentum | 0.9 |

| Weight decay | 0.0005 |

| Random seed | 42 |

| Deterministic mode | Enabled |

| Data loader workers | 2 |

| Checkpoint saving interval | 10 epochs |



A fixed random seed was specified to improve experimental reproducibility.



\## 6. Data Augmentation



Conservative data augmentation was selected to improve robustness while maintaining the semantic correspondence between predicted keypoints and the measured physical landmarks.



| Augmentation | Configuration |

|---|---|

| Rotation | ±10 degrees |

| Brightness variation | HSV value 0.2 |

| Translation | 0.05 |

| Scaling | 0.1 |

| Horizontal flipping | Disabled |

| Vertical flipping | Disabled |

| Mosaic | Disabled |

| MixUp | Disabled |

| Shearing | Disabled |

| Perspective transformation | Disabled |

| Hue variation | Disabled |

| Saturation variation | Disabled |



Horizontal and vertical flipping were disabled to avoid introducing incorrect keypoint identities.



Ultralytics also reported the following automatically configured Albumentations operations:



\- Blur, probability 0.01

\- Median blur, probability 0.01

\- Grayscale conversion, probability 0.01

\- CLAHE, probability 0.01



These transformations introduced additional limited appearance variation during training.



\## 7. Training Results



The model was configured for a maximum of 150 epochs. However, early stopping terminated training after 88 epochs.



The best-performing checkpoint according to the implemented Ultralytics fitness criterion was obtained at epoch 58.



| Training result | Value |

|---|---|

| Maximum configured epochs | 150 |

| Completed epochs | 88 |

| Best checkpoint epoch | 58 |

| Training duration | 0.090 hours |

| Approximate duration | 5 minutes 24 seconds |

| Typical GPU memory usage | 1.17 GB |

| Best checkpoint | best.pt |

| Final checkpoint | last.pt |



Early stopping prevented further training after the selected fitness metric failed to improve for 30 consecutive epochs.



\### 7.1 Training Loss Progression



| Epoch | Box loss | Pose loss | Classification loss |

|---|---:|---:|---:|

| 1 | 1.5330 | 7.8850 | 3.6060 |

| 10 | 0.6891 | 2.0570 | 0.5685 |

| 20 | 0.6138 | 0.7191 | 0.4274 |

| 40 | 0.4718 | 0.3711 | 0.3218 |

| 58 | 0.4042 | 0.2505 | 0.2753 |

| 88 | 0.3674 | 0.1774 | 0.2401 |



The training pose loss decreased by approximately 97.75% between the first and final epochs.



The reduction in training losses indicates that the model learned features associated with the custom objects and their landmarks.



However, the validation metrics fluctuated during training. Consequently, decreasing training loss alone was not considered sufficient evidence of reliable generalisation.



\### 7.2 Training Curves



!\[YOLO11n Pose training results](results.png)



The complete epoch-by-epoch training statistics are available in `results.csv`.



The complete training configuration is available in `args.yaml`.



\## 8. Validation Performance



The best checkpoint was evaluated against the validation subset containing 69 images and 105 annotated object instances.



\### 8.1 Overall Validation Results



| Metric | Bounding box | Keypoint pose |

|---|---:|---:|

| Precision | 90.0% | 89.0% |

| Recall | 90.2% | 89.2% |

| mAP50 | 88.8% | 87.2% |

| mAP50-95 | 76.6% | 59.6% |



\### 8.2 Class-Specific Validation Results



| Object | Box mAP50 | Box mAP50-95 | Pose mAP50 | Pose mAP50-95 |

|---|---:|---:|---:|---:|

| Casio box | 100.0% | 81.0% | 100.0% | 41.7% |

| Prince box | 66.3% | 61.7% | 66.3% | 55.6% |

| Stapler | 100.0% | 86.9% | 95.2% | 81.4% |

| Overall | 88.8% | 76.6% | 87.2% | 59.6% |



The stapler demonstrated the strongest overall validation keypoint localisation performance.



The Casio box achieved excellent detection performance but substantially weaker performance under stricter keypoint localisation thresholds.



The Prince box demonstrated weaker detection recall during validation.



\## 9. Held-Out Test Evaluation



Following training and checkpoint selection, `best.pt` was evaluated against the held-out test subset.



The testing subset contained:



\- 40 photographs

\- 48 object instances

\- 20 Casio box instances

\- 14 Prince box instances

\- 14 stapler instances

\- 2 negative background images



The evaluation was performed without further model training or weight modification.



\### 9.1 Overall Test Results



| Metric | Bounding box | Keypoint pose |

|---|---:|---:|

| Precision | 99.55% | 91.25% |

| Recall | 100.00% | 91.67% |

| mAP50 | 100.00% | 85.48% |

| mAP50-95 | 91.40% | 73.24% |



The model achieved a bounding-box mAP50 of 100% on the held-out test subset.



The overall pose mAP50 was 85.48%, while the stricter pose mAP50-95 was 73.24%.



These results indicate strong object detection performance within the available test dataset, with varying keypoint localisation reliability between classes.



\### 9.2 Class-Specific Test Results



| Object | Pose precision | Pose recall | Pose mAP50 | Pose mAP50-95 |

|---|---:|---:|---:|---:|

| Casio box | 74.6% | 75.0% | 56.4% | 26.6% |

| Prince box | 99.5% | 100.0% | 100.0% | 97.8% |

| Stapler | 99.6% | 100.0% | 100.0% | 95.4% |



All three object classes achieved a bounding-box mAP50 of 100% on the held-out test subset.



The Prince box and stapler achieved particularly strong keypoint localisation performance. However, the Casio box demonstrated considerably weaker performance.



\### 9.3 Testing Confusion Matrix



!\[PyTorch test confusion matrix](evaluation/group09\_test\_v1/confusion\_matrix.png)



\### 9.4 Keypoint Precision-Recall Curve



!\[PyTorch pose precision-recall curve](evaluation/group09\_test\_v1/PosePR\_curve.png)



\### 9.5 Example Predictions



!\[PyTorch test predictions](evaluation/group09\_test\_v1/val\_batch0\_pred.jpg)



\## 10. NCNN Model Export



To prepare the trained model for Raspberry Pi deployment, the best PyTorch checkpoint was converted to NCNN format.



The export was performed using the Ultralytics export interface with an input resolution of 416 × 416 pixels.



\### 10.1 Export Configuration



| Parameter | Value |

|---|---|

| Source checkpoint | best.pt |

| Target format | NCNN |

| NCNN version | 1.0.20261020 |

| PNNX version | 20260526 |

| Export device | CPU |

| Input dimensions | 416 × 416 |

| Batch size | 1 |

| Quantisation | None specified |

| Total export duration | 8.3 seconds |

| Export status | Successful |



The required NCNN and PNNX dependencies were automatically installed.



Although installation and deprecation warnings were reported, the export completed successfully and the exported model was subsequently evaluated.



\### 10.2 Exported Model Files



| File | Size in bytes |

|---|---:|

| best.pt | 5,631,496 |

| model.ncnn.bin | 10,732,148 |

| model.ncnn.param | 25,349 |

| metadata.yaml | 636 |

| model\_ncnn.py | 785 |



The NCNN metadata confirmed that the exported model retained the three custom object classes, six-keypoint configuration and pose estimation task.



The deployment model is stored in:



`pde3802\_pose/models/best\_ncnn\_model/`



\## 11. NCNN Model Evaluation



The exported NCNN model was evaluated using the same held-out test subset to investigate whether conversion introduced a significant reduction in detection or keypoint localisation performance.



\### 11.1 PyTorch and NCNN Comparison



| Metric | PyTorch | NCNN | Difference (percentage points) |

|---|---:|---:|---:|

| Box precision | 99.55% | 99.70% | +0.15 |

| Box recall | 100.00% | 100.00% | 0.00 |

| Box mAP50 | 100.00% | 100.00% | 0.00 |

| Box mAP50-95 | 91.40% | 91.47% | +0.07 |

| Pose precision | 91.25% | 91.37% | +0.12 |

| Pose recall | 91.67% | 91.67% | 0.00 |

| Pose mAP50 | 85.48% | 85.48% | 0.00 |

| Pose mAP50-95 | 73.24% | 71.63% | -1.61 |



The NCNN model retained the original bounding-box and pose mAP50 scores.



A reduction of 1.61 percentage points was observed in pose mAP50-95.



This reduction was considered acceptable for proceeding to preliminary embedded deployment and physical pose estimation experiments.



\### 11.2 NCNN Class-Specific Performance



| Object | Box mAP50 | Pose mAP50 | Pose mAP50-95 |

|---|---:|---:|---:|

| Casio box | 100.0% | 56.4% | 26.8% |

| Prince box | 100.0% | 100.0% | 92.9% |

| Stapler | 100.0% | 100.0% | 95.2% |



The Casio box remained the weakest class following conversion, indicating that its localisation difficulties were already present in the original PyTorch model.



\### 11.3 NCNN Confusion Matrix



!\[NCNN test confusion matrix](evaluation/group09\_ncnn\_test\_v1/confusion\_matrix.png)



\### 11.4 NCNN Pose Precision-Recall Curve



!\[NCNN pose precision-recall curve](evaluation/group09\_ncnn\_test\_v1/PosePR\_curve.png)



\### 11.5 Example NCNN Predictions



!\[NCNN test predictions](evaluation/group09\_ncnn\_test\_v1/val\_batch0\_pred.jpg)



\## 12. Preliminary Inference Performance



The inference performance of both model formats was recorded during held-out test evaluation.



| Processing stage | PyTorch — Tesla T4 GPU | NCNN — Intel Xeon CPU |

|---|---:|---:|

| Preprocessing | 1.0 ms | 1.2 ms |

| Inference | 10.3 ms | 64.8 ms |

| Postprocessing | 2.0 ms | 1.7 ms |

| Total reported processing time | 13.3 ms | 67.7 ms |



The NCNN model achieved a theoretical processing throughput of approximately 14.77 frames per second based on the reported average processing time.



However, these results were obtained on different hardware platforms and using different evaluation batch sizes. Therefore, they do not constitute a controlled comparison of the computational efficiency of PyTorch and NCNN.



Furthermore, the NCNN benchmark was conducted on an Intel Xeon CPU rather than the target Raspberry Pi.



Actual Raspberry Pi performance must be measured independently after deployment.



\## 13. Analysis of Model Weaknesses



\### 13.1 Casio Box



The Casio box demonstrated excellent bounding-box detection but comparatively weak keypoint localisation.



Its NCNN pose mAP50-95 was only 26.8%, despite achieving a bounding-box mAP50 of 100%.



Potential contributing factors include:



\- Inconsistent keypoint annotation.

\- Ambiguity between visually similar object corners.

\- Occlusion of physical landmarks.

\- Insufficient viewpoint diversity.

\- Differences in image difficulty between dataset subsets.



These factors remain hypotheses and require further investigation through visual inspection and physical testing.



\### 13.2 Prince Box



The Prince box achieved excellent held-out test performance but comparatively weaker validation detection performance.



This discrepancy suggests sensitivity to the composition or difficulty of the evaluation subsets.



Additional independent photographs are required to assess its robustness.



\### 13.3 Stapler



The stapler demonstrated consistently strong keypoint localisation across validation and held-out testing.



Its distinctive physical geometry may assist landmark recognition, although this explanation has not been experimentally established.



\## 14. Experimental Limitations



The following limitations were identified:



1\. The held-out test dataset contains only 40 images and 48 object instances.

2\. Dataset splitting using perceptual hashing reduces identified image similarity but cannot guarantee complete capture-scene independence.

3\. Numerical annotation validation does not guarantee physically accurate landmark placement.

4\. Bounding-box and keypoint mAP scores do not directly measure three-dimensional translation or rotation accuracy.

5\. The Casio box requires further investigation.

6\. The Raspberry Pi inference speed has not yet been measured.

7\. Camera calibration uncertainty may affect subsequent physical pose estimation.

8\. ROS 2 integration and TF broadcasting remain unverified.

9\. Simultaneous five-object detection and pose estimation have not yet been demonstrated.



Consequently, the reported machine learning performance should not be interpreted as evidence of a fully validated robotic pose estimation system.



\## 15. Model Selection



The NCNN version of the epoch-58 checkpoint was selected as the initial deployment candidate.



This decision was based on:



\- Successful NCNN export.

\- Retention of the original bounding-box mAP50.

\- Retention of the original pose mAP50.

\- Limited reduction in strict pose localisation performance.

\- Suitability for investigating embedded CPU deployment.



Immediate retraining was deferred until independent physical pose estimation experiments could establish whether the identified weaknesses prevent reliable operation.



If subsequent experiments demonstrate unacceptable localisation errors, targeted annotation correction and additional training may be required.



\## 16. Integration with the Object Pose Estimation System



The trained model will be integrated into the proposed robotics pipeline.



The intended processing stages are:



1\. Acquire images from the calibrated Raspberry Pi camera.

2\. Perform NCNN-based object detection and keypoint inference.

3\. Identify the detected object class.

4\. Retrieve its predefined three-dimensional landmark coordinates.

5\. Associate predicted two-dimensional keypoints with their corresponding three-dimensional coordinates.

6\. Estimate object rotation and translation using SolvePnP.

7\. Calculate reprojection errors and reject unreliable estimates.

8\. Convert accepted object poses into ROS-compatible coordinate transformations.

9\. Broadcast object-specific TF frames relative to the camera optical frame.

10\. Visualise the estimated poses using RViz.



The two ArUco-tagged objects will use their separate marker-based pose estimation pipeline.



The final integrated system is intended to provide pose estimates for all five assessment objects.



\## 17. Supporting Repository Evidence



| File or directory | Purpose |

|---|---|

| args.yaml | Complete training configuration |

| results.csv | Epoch-by-epoch training statistics |

| results.png | Training performance graphs |

| evaluation/group09\_test\_v1/ | PyTorch held-out evaluation evidence |

| evaluation/group09\_ncnn\_test\_v1/ | NCNN held-out evaluation evidence |

| pde3802\_pose/models/best.pt | Best PyTorch checkpoint |

| pde3802\_pose/models/best\_ncnn\_model/ | NCNN deployment model |



The two evaluation directories contain precision-recall curves, F1 curves, confusion matrices, annotated ground-truth images and model prediction images.



A deployment backup was also created and extracted successfully onto the Windows development laptop.



Backup filename:



`PDE3802\_Group09\_Deployment.zip`



\## 18. Conclusion



A custom YOLO11n Pose model was successfully trained using the corrected dataset containing three unmarked object classes and six predefined keypoints per object.



Training completed after 88 epochs, with epoch 58 selected as the best checkpoint.



The PyTorch model achieved a held-out bounding-box mAP50 of 100% and pose mAP50 of 85.48%.



Following conversion to NCNN, both mAP50 scores were retained, while pose mAP50-95 decreased from 73.24% to 71.63%.



Although these results provide a promising baseline, the Casio box remains a significant keypoint localisation limitation.



The next development stage will focus on independent image inference, calibrated SolvePnP experiments, reprojection error measurement, physical distance validation and Raspberry Pi integration.



Final acceptance of the model will depend on its ability to produce sufficiently reliable physical three-dimensional object poses and support the ROS 2 demonstration requirements.

