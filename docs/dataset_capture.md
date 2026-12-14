# Dataset Acquisition and Annotation

Contributor: Vanshika Gunnassya
Group: 09
Module: PDE3802 - Artificial Intelligence in Robotics

## 1. Object Selection

The Casio and Prince boxes were selected as two of
the three markerless objects in the hybrid object
detection and 3D pose estimation system.

| Object | Dimensions | Method |
|---|---|---|
| Casio box | 71 x 102 x 92 mm | YOLO11 Pose |
| Prince box | 167 x 57 x 57 mm | YOLO11 Pose |

Both objects provide identifiable physical landmarks
for establishing 2D-to-3D point correspondences.

## 2. Image Acquisition

The dataset acquisition objective was to obtain
representative photographs for training a custom
object detection and keypoint localisation model.

The acquisition requirements included:

- Variation in object position and orientation.
- Different camera-to-object distances.
- Front, side and elevated viewpoints.
- Variation in lighting and backgrounds.
- Visibility of predefined physical landmarks.
- Avoidance of excessive motion blur.

## 3. Dataset Quantity

| Category | Images | Contributor |
|---|---:|---|
| Casio box | 100 | Vanshika |
| Prince box | 100 | Vanshika |
| Stapler | 100 | Khrisvin |
| Mixed objects | 60 | Khrisvin |
| Background images | 20 | Khrisvin |
| Total | 380 | Group 09 |

Vanshika contributed 200 individual object images,
representing approximately 52.6 percent of the
complete image dataset.

## 4. Viewpoint and Environmental Variation

Viewpoint variation is important for recognising
physical landmarks under changes in perspective,
object scale and orientation.

Background and illumination diversity help reduce
dependence on environmental features unrelated to
the target objects.

The complete dataset also included 20 negative
background images containing no target objects.

Exact acquisition angles, distances and lighting
measurements were not formally recorded.

## 5. Roboflow Annotation

Both group members participated in dataset annotation
using Roboflow.

| Parameter | Configuration |
|---|---|
| Project | pde3802-group09 |
| Platform | Roboflow |
| Export format | YOLOv8 Pose |
| Image resolution | 640 x 480 |
| Object classes | 3 |
| Keypoints per object | 6 |
| Total annotations | 453 |

Each annotated object contains a bounding box,
class identifier and six predefined keypoints.

Consistent keypoint ordering is necessary for
matching predicted 2D landmarks with measured
3D object coordinates during SolvePnP.

## 6. Challenges Identified

The team identified several challenges during
dataset preparation and model evaluation:

- Visually similar Casio corners.
- Ambiguous landmark correspondence.
- Changes in object perspective.
- Partial landmark visibility.
- Invalid keypoint coordinates.
- Similar photographs appearing across dataset splits.

The subsequent dataset validation identified
13 invalid keypoint coordinates and 155 potentially
similar cross-split image pairs.

The corrected dataset retained all 380 images
and 453 object annotations.

## 7. Final Dataset Distribution

| Subset | Images | Percentage |
|---|---:|---:|
| Training | 271 | 71.3% |
| Validation | 69 | 18.2% |
| Testing | 40 | 10.5% |
| Total | 380 | 100% |

Similar image groups were preserved within individual
subsets to reduce the identified risk of data leakage.

## 8. Model Evaluation

| Object | NCNN Pose mAP50 | NCNN Pose mAP50-95 |
|---|---:|---:|
| Casio box | 56.4% | 26.8% |
| Prince box | 100% | 92.9% |

The Casio box demonstrated weaker keypoint
localisation than the Prince box.

Both classes achieved a bounding-box mAP50 of 100%
on the held-out test subset.

These results demonstrate the distinction between
object detection and keypoint localisation.

They do not establish absolute physical 3D pose
accuracy.

## 9. Lessons Learned and Improvements

The experimental findings suggest the following
potential improvements:

- Increase viewpoint diversity for the Casio box.
- Improve annotation consistency.
- Review ambiguous physical landmarks.
- Improve occluded keypoint handling.
- Identify similar images before dataset splitting.
- Collect additional independent test photographs.
- Evaluate physical pose accuracy using ground truth.

## 10. Individual Contribution

Vanshika contributed to:

- Joint object selection.
- Casio box image acquisition.
- Prince box image acquisition.
- Joint Roboflow annotation.
- Joint YOLO11 model training.
- Docker configuration.
- Joint live testing and optimisation.
- Joint experimental documentation.

## 11. Supporting Evidence

- [Dataset annotation](dataset_annotation.md)
- [Dataset validation](dataset_validation.md)
- [Casio keypoint geometry](keypoints_casio_box.md)
- [Prince keypoint geometry](keypoints_prince_box.md)
- [Model training report](model_training/training_report.md)
- [Final system validation](live_validation/final_validation.md)
