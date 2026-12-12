\# Dataset Annotation and Quality Control



\## 1. Overview



The dataset was created for Assessment 2 of the PDE3802 Artificial Intelligence module. Its purpose is to train a keypoint detection model capable of identifying three unmarked objects and predicting their 2D keypoint locations for subsequent 3D pose estimation using SolvePnP.



All images were captured using the Raspberry Pi Camera at a resolution of 640 × 480 pixels.



\## 2. Dataset Composition



A total of 380 images were collected and annotated using Roboflow.



| Dataset category | Number of images |

|---|---:|

| Prince box | 100 |

| Casio box | 100 |

| Stapler | 100 |

| Mixed objects | 60 |

| Negative background images | 20 |

| \*\*Total\*\* | \*\*380\*\* |



\## 3. Roboflow Configuration



\- Project name: `pde3802-group09`

\- Project type: Keypoint Detection

\- Annotation method: Manual

\- Number of object classes: 3

\- Number of keypoints per object: 6

\- Keypoint identifiers: k0, k1, k2, k3, k4 and k5



The three object classes are:



\- `prince\_box`

\- `casio\_box`

\- `stapler`



The BOSS box and white box were excluded from keypoint annotation because their poses are estimated using ArUco markers.



\## 4. Annotation Methodology



Each target object was annotated using a bounding box and six predefined keypoints corresponding to measured physical landmarks on the object.



The keypoint ordering was maintained consistently across different object orientations, distances, viewing angles and lighting conditions.



The corresponding 3D keypoint coordinates are defined in the object configuration file and documented in the individual keypoint reference documents.



For mixed-object photographs, each target object was annotated separately using its corresponding class and keypoint skeleton.



When a keypoint was obstructed, its visibility was handled using the annotation editor's visibility controls.



\## 5. Negative Background Images



Twenty background photographs containing none of the three target objects were included in the dataset.



These photographs were marked as null annotations in Roboflow.



The purpose of these negative examples is to help the model distinguish target objects from unrelated objects and background environments, potentially reducing false-positive detections.



No additional background class was created.



\## 6. Annotation Challenges



The stapler presented a greater annotation challenge than the Prince and Casio boxes because of its irregular geometry and curved surfaces.



Particular attention was given to the front corners of the base, the upper-arm nose corners and the two measured rear landmarks.



Reference images and physical measurements were used to guide consistent keypoint placement.



Maintaining the correct keypoint identity when objects were rotated or partially obstructed was also an important consideration.



\## 7. Quality Control



Following annotation, the following quality checks were completed and reported as passed by the team:



\- Verification of the total dataset count of 380 images.

\- Verification of the three object classes.

\- Inspection of 10 randomly selected Prince box annotations.

\- Inspection of 10 randomly selected Casio box annotations.

\- Inspection of 10 randomly selected stapler annotations.

\- Inspection of 10 mixed-object photographs.

\- Verification of all 20 negative background photographs.

\- Verification of keypoint ordering and visibility settings.



These checks were performed to reduce annotation inconsistencies before model training.



\## 8. Team Contributions



The dataset annotation was completed collaboratively by Khrisvin Nepaulsing and Vanshika.



\- Khrisvin: Prince box annotation.

\- Vanshika: Casio box annotation.

\- Shared tasks: Stapler annotation, mixed-object annotation and negative background preparation.



Both team members contributed to the dataset preparation process.



\## 9. Planned Dataset Split



The dataset will be divided into training, validation and testing subsets using the following target distribution before augmentation:



| Subset | Percentage | Target images |

|---|---:|---:|

| Training | 70% | 266 |

| Validation | 20% | 76 |

| Testing | 10% | 38 |

| \*\*Total\*\* | \*\*100%\*\* | \*\*380\*\* |



Care will be taken to minimise data leakage between subsets.



Horizontal flipping will be disabled to preserve the established physical keypoint conventions.



\## 10. Current Status



The collection, manual annotation and initial quality review of all 380 images have been completed.



The next stage consists of dataset generation, YOLO11 Pose model training, model evaluation, NCNN export and integration with the Raspberry Pi and ROS 2 pose estimation system.

