\# Dataset Validation, Correction and Grouped Splitting



\## 1. Overview



Following the completion of manual annotation in Roboflow, the dataset was exported in YOLOv8 format and downloaded into Google Colab for validation before training the YOLO11n Pose model.



The validation process was designed to identify missing annotations, invalid keypoint coordinates, class imbalance and potential data leakage between the training, validation and testing subsets.



\## 2. Original Dataset Configuration



| Parameter | Configuration |

|---|---|

| Roboflow project | pde3802-group09 |

| Dataset version | 1 |

| Export format | YOLOv8 |

| Image resolution | 640 × 480 pixels |

| Total images | 380 |

| Object annotations | 453 |

| Object classes | 3 |

| Keypoints per object | 6 |

| Negative background images | 20 |



\### Class Mapping



| Class ID | Class name | Object annotations |

|---|---|---:|

| 0 | casio\_box | 153 |

| 1 | prince\_box | 150 |

| 2 | stapler | 150 |

| | Total | 453 |



Each object annotation contains 23 values, consisting of one class identifier, four bounding-box values and eighteen keypoint values.



The keypoint configuration is defined as `kpt\_shape: \[6, 3]`, representing six keypoints with X coordinates, Y coordinates and visibility values.



\## 3. Initial Structural Validation



An automated Python script was executed in Google Colab to inspect the exported dataset.



The validation confirmed:



\- All 380 images were successfully exported.

\- All 453 object annotations were present.

\- No label files were missing.

\- No annotations contained an incorrect number of values.

\- All 20 negative background images had empty label files.

\- The three object classes were approximately balanced.



The original dataset distribution was:



| Subset | Images | Object annotations | Negative images |

|---|---:|---:|---:|

| Training | 266 | 317 | 14 |

| Validation | 76 | 91 | 4 |

| Testing | 38 | 45 | 2 |

| Total | 380 | 453 | 20 |



\## 4. Numerical Keypoint Validation



A second automated validation script was developed to inspect the numerical validity of the bounding boxes, class identifiers, keypoint coordinates and visibility values.



The audit identified 13 keypoints with normalised coordinates outside the permitted range of 0 to 1.



\### Identified Problems



The affected annotations included:



\- Prince box keypoint k1 extending below the image boundary.

\- Casio box keypoint k5 extending slightly above the image boundary.



Representative invalid annotations were visually inspected using Matplotlib to determine the appropriate correction strategy.



The original visibility distribution was:



| Visibility value | Number of keypoints |

|---|---:|

| Visible — 2 | 2,716 |

| Occluded — 1 | 0 |

| Unlabelled — 0 | 2 |

| Total | 2,718 |



\## 5. Annotation Correction



A separate copy of the original Roboflow dataset was created to preserve the original exported annotations.



The affected out-of-image keypoints were conservatively marked as unavailable using the following representation:



`\[0, 0, 0]`



This approach avoided moving unavailable landmarks to artificial positions on the image boundary.



A correction report was generated to record the original coordinates, visibility values, object classes and filenames associated with each modification.



\### Correction Results



| Metric | Before correction | After correction |

|---|---:|---:|

| Object annotations | 453 | 453 |

| Invalid coordinates | 13 | 0 |

| Visible keypoints | 2,716 | 2,703 |

| Unlabelled keypoints | 2 | 15 |

| Negative examples | 20 | 20 |



All 13 invalid coordinates were corrected without removing images or object annotations.



\## 6. Potential Data Leakage Detection



As many photographs were captured consecutively, there was a risk that visually similar images could appear in different dataset subsets.



A difference hashing technique, commonly referred to as dHash, was implemented to compare image similarity.



Each image was converted to grayscale and resized to 9 × 8 pixels. Adjacent pixel intensities were compared to generate a 64-bit perceptual hash.



The Hamming distance between image hashes was then calculated.



Images with a Hamming distance of four or less were considered potentially similar.



\### Initial Screening Results



| Metric | Result |

|---|---:|

| Images inspected | 380 |

| Identical perceptual hash pairs across splits | 1 |

| Near-identical perceptual hash pairs across splits | 154 |

| Total flagged cross-split pairs | 155 |



These results indicated a risk of inflated model evaluation performance if highly similar photographs appeared in both training and evaluation subsets.



Identical perceptual hashes do not necessarily indicate pixel-identical photographs.



\## 7. Similar Image Grouping



A union-find algorithm was implemented to organise potentially similar photographs into connected groups.



All image pairs were compared using the same Hamming distance threshold.



The grouping process produced the following results:



| Metric | Result |

|---|---:|

| Total images | 380 |

| Total image groups | 265 |

| Single-image groups | 239 |

| Multi-image groups | 26 |

| Largest group | 15 images |

| Groups crossing original dataset splits | 20 |



The grouped splitting approach ensured that images belonging to the same identified similarity group were assigned to a single dataset subset.



\## 8. Grouped Split Optimisation



An allocation algorithm was implemented to redistribute the image groups while maintaining an approximately 70/20/10 training, validation and testing split.



The optimisation considered:



\- Total images per subset.

\- Object class distributions.

\- Negative background images.

\- Preservation of complete similarity groups.



A total of 100 allocation attempts were performed using random seed 42 to support reproducibility.



The selected allocation achieved an optimisation score of approximately 0.241355 under the implemented objective function.



\## 9. Final Dataset Distribution



The resulting grouped dataset contained 380 images.



| Subset | Images | Percentage |

|---|---:|---:|

| Training | 271 | 71.3% |

| Validation | 69 | 18.2% |

| Testing | 40 | 10.5% |

| Total | 380 | 100% |



\### Final Class Distribution



| Category | Training | Validation | Testing | Total |

|---|---:|---:|---:|---:|

| Casio box | 96 | 37 | 20 | 153 |

| Prince box | 102 | 34 | 14 | 150 |

| Stapler | 102 | 34 | 14 | 150 |

| Negative images | 14 | 4 | 2 | 20 |

| Object annotations | 300 | 105 | 48 | 453 |



The final percentages differ slightly from the original target because preserving complete similarity groups was prioritised over achieving an exact numerical split.



\## 10. Final Automated Validation



The corrected and grouped dataset was subjected to a final automated audit.



| Validation metric | Initial result | Final result |

|---|---:|---:|

| Total images | 380 | 380 |

| Object annotations | 453 | 453 |

| Negative images | 20 | 20 |

| Missing labels | 0 | 0 |

| Invalid coordinates | 13 | 0 |

| Identified cross-split similar pairs | 155 | 0 |



All automated validation assertions passed successfully.



\## 11. Visual Quality Review



A targeted visual inspection was performed using sampled photographs from the training, validation and testing subsets.



Bounding boxes and labelled keypoints were displayed over the original photographs using OpenCV and Matplotlib.



The review was intended to assess the physical correspondence of the annotated landmarks and identify potential visibility inconsistencies.



Completion of the targeted visual review was confirmed by the team.



\## 12. Dataset Version Management



Three separate dataset directories were maintained in Google Colab.



| Directory | Purpose |

|---|---|

| pde3802-group09-1 | Original Roboflow export |

| pde3802-group09-clean | Dataset containing corrected keypoint coordinates |

| pde3802-group09-final | Corrected dataset with grouped splitting |



The final dataset was backed up as:



`PDE3802\_Group09\_Final\_Dataset.zip`



The original Roboflow export was preserved to maintain traceability.



\## 13. Supporting Evidence



The following supporting files are stored in `docs/dataset\_validation/`:



\- `correction\_report.csv` — records the 13 corrected keypoints.

\- `split\_manifest.csv` — records the original and final subset assignments for all 380 images.

\- `data.yaml` — records the final dataset configuration used in Google Colab.



The YAML file contains a Colab-specific dataset path and may require adjustment when used in another environment.



\## 14. Limitations



Although all automated validation checks passed, several limitations remain:



\- Perceptual hashing cannot identify every possible similarity between images.

\- Zero identified cross-split similar pairs does not guarantee complete independence between capture scenes.

\- Numerical validation cannot guarantee that every keypoint corresponds accurately to its measured physical landmark.

\- The high proportion of visible keypoints may indicate inconsistencies in the treatment of occluded landmarks.

\- The relatively small testing subset limits the statistical reliability of model performance estimates.

\- Independent physical testing is required to evaluate actual 3D pose estimation accuracy.



\## 15. Conclusion



The dataset validation process successfully identified and corrected 13 invalid keypoint coordinates and resolved all 155 cross-split similarity pairs identified by the implemented screening method.



All 380 photographs, 453 object annotations and 20 negative background images were retained.



The final corrected dataset provides an improved foundation for YOLO11n Pose training and subsequent 3D pose estimation experiments.



The next stage involves model training, performance evaluation, NCNN export and integration with the Raspberry Pi and ROS 2 system.

