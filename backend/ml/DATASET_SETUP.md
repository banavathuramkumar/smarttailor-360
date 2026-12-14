# Dataset Acquisition & Setup Guide (SmartTailor 360)

SmartTailor 360 does **not** ship with fabricated training data or a pre-trained model claiming clinical accuracy.
To train and validate the regression pipeline on genuine anthropometric datasets, obtain one or more of the following datasets legally and place them under `backend/ml/data/`:

## 1. BodyM (Amazon Science)
- **Access:** Public research dataset on AWS Open Data (`s3://amazon-bodym/`).
- **Contents:** ~2,500+ subjects with front/side silhouette images, height, weight, gender, and 14 ground-truth tape measurements in cm.
- **Setup:**
  ```bash
  aws s3 sync --no-sign-request s3://amazon-bodym/ backend/ml/data/bodym/
  ```

## 2. NOMO-3D-400
- **Access:** Academic/research request from the authors.
- **Contents:** 3D body scans and ground-truth anthropometric measurements for male and female subjects.

## 3. BODY-fit / BODY-rgb
- **Access:** Research license via dataset maintainers.
- **Contents:** Calibrated RGB front/side photos paired with tailoring measurements.

## 4. CAESAR (Civilian American and European Surface Anthropometry Resource)
- **Access:** Commercial / institutional license via SAE International.

## Expected CSV Format for `train_models.py`
Place a unified CSV at `backend/ml/data/measurements_dataset.csv` with columns:
- `subject_id` (required for subject-level split — prevents data leakage across views/sessions)
- `gender` (`male` / `female`)
- `height_cm`, `weight_kg`, `age`, `shoulder_width_cv_cm`
- Target columns (in cm): `chest_circumference`, `waist_circumference`, `hip_circumference`, `neck_circumference`, `arm_circumference`, `thigh_circumference`, `knee_circumference`

## Process Separation
1. **Direct Geometric (CV):** `shoulder_width`, `sleeve_length`, `shirt_length`, `outseam`, and ellipse-derived `chest/waist/hip` when both front & side silhouettes are clean.
2. **ML-Predicted:** Secondary circumferences (`neck`, `arm`, `thigh`, `knee`) or refinement of torso circumferences once trained on genuine data.
3. **3D Reconstruction Required for Exactness:** True non-convex cross-sections (e.g., exact crotch-to-floor `inseam`, asymmetric posture) require multi-view 3D mesh reconstruction or manual tape verification.
