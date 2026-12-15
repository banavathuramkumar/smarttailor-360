# ✂️ SmartTailor 360 – AI-Based Body Measurement & Fabric Estimation System

![Status](https://img.shields.io/badge/Status-Live-10B981?style=for-the-badge)
![Frontend](https://img.shields.io/badge/Frontend-React%20%7C%20Vite%20%7C%20Three.js-06B6D4?style=for-the-badge)
![Backend](https://img.shields.io/badge/Backend-FastAPI%20%7C%20OpenCV%20%7C%20MediaPipe-3B82F6?style=for-the-badge)
![ML](https://img.shields.io/badge/ML-XGBoost%20(Amazon%20BodyM)-8B5CF6?style=for-the-badge)

> **Software-Based Project · Computer Vision + Machine Learning + 3D Visualization**

- 🌐 **Live Web App (Netlify):** https://smarttailor360.netlify.app
- ⚡ **Backend API & Docs (Render):** https://smarttailor-360-api.onrender.com/docs
- 📦 **GitHub Repository:** https://github.com/banavathuramkumar/smarttailor-360

**SmartTailor 360** is a full-stack intelligent tailoring platform that transforms front and side body photographs into calibrated body measurements, gender-specific interactive 3D wireframe visualizations, clothing size recommendations, pattern-geometry fabric consumption estimates, and downloadable 4-page PDF reports.

---

## 🎯 1. Problem Statement

Traditional tailoring requires customers to undergo manual body measurements using measuring tapes to determine the dimensions required for stitching shirts, pants, and other garments. This process is time-consuming, depends heavily on the tailor's measurement skills, and can result in inconsistent measurements and unnecessary fabric wastage due to inaccurate fabric estimation.

Currently, customers and small tailoring businesses lack an accessible, automated solution that can estimate body measurements, recommend appropriate clothing sizes, and calculate fabric requirements based on individual body proportions and garment preferences.

The proposed system aims to develop an image-based intelligent tailoring solution that uses **Computer Vision** and **Machine Learning** techniques to estimate body measurements, recommend clothing sizes, and optimize fabric consumption, reducing dependence on traditional manual measurement methods.

---

## 🧠 2. Project Description

**SmartTailor 360** is a software-based intelligent tailoring assistance system designed to automate the body measurement and fabric estimation process:

- 📸 **Guided Photo Capture:** Users upload **front-view** and **side-view** photographs along with basic details (**height, weight, age, and clothing profile**).
- 👁️ **Computer Vision Pipeline:** Using **MediaPipe Pose** landmarks and **OpenCV** silhouette segmentation, the system locates anatomical landmarks, extracts body proportions, and computes **12 upper-body and lower-body measurements** (chest, waist, hip, shoulder width, neck, sleeve length, arm, shirt length, thigh, knee, inseam, and outseam).
- 🤖 **Machine Learning Refinement:** An **XGBoost** regression model trained on the **Amazon BodyM** dataset refines 3D/occluded circumferences and recommends tailored garment sizes.
- 🧵 **Pattern-Geometry Fabric Engine:** Calculates fabric consumption for **8 Male** and **9 Female** garment categories across **44-inch** and **58-inch** bolt widths, including seam and cutting allowances.
- 🧍 **Interactive 3D & PDF Output:** Displays gender-specific **Three.js** 3D wireframe body models with clickable measurement highlights and exports a dynamic **4-page illustrated PDF report** (`ReportLab`).

---

## ✨ 3. Key Features

- 🧭 **10-Step Guided Measurement Wizard** with collapsible/slide-over sidebar navigation and persistent session state:
  1. 👤 **Clothing Profile** — Male / Female profile selection
  2. 📏 **Body Information** — Height, Weight, Age & unit preference (`cm` / `in`)
  3. 📤 **Photo Upload & Consent** — Drag-and-drop Front & Side views with format/size validation (`JPG`, `JPEG`, `PNG`, `WEBP`, ≤ 10 MB)
  4. 🛡️ **CV Quality Gatekeeper** — Verifies sharpness, lighting, contrast, full-body visibility, pose landmarks & camera angle
  5. ⚙️ **Body Scanning & Analysis** — Real-time backend MediaPipe Pose + OpenCV GrabCut + XGBoost pipeline
  6. 🧊 **Interactive 3D Wireframe Body** — Gender-specific Three.js quad-wireframe models with vertical-axis rotation & clickable measurement highlights
  7. 📊 **Measurement Results & Editing** — Upper & lower body tables with inline manual correction
  8. 👔 **Clothing Customization** — 17 garment categories (design, sleeve type, fit, length & fabric width)
  9. 📐 **Fabric Estimation Engine** — Pattern-panel layout geometry, allowances & cutting wastage breakdown
  10. 📄 **Final Summary & 4-Page PDF Report** — Downloadable & shareable ReportLab PDF + `My Reports` history dashboard
- 🔔 **Real-Time Toast Notifications** (`react-toastify`) for validation requirements, errors, and status updates.

---

## 📊 4. Dataset & Model Performance

- **Dataset:** **Amazon BodyM** (`bodym`, subject-level split — zero subject overlap between training and testing)
  - **Training Set:** `2,018` subjects
  - **Unseen Test (`testA`):** `87` subjects — **1.76 cm MAE**
  - **Unseen Test (`testB`):** `400` subjects — **1.90 cm MAE**
- **Saved Artifacts:** `backend/ml/artifacts/measurement_regressor.joblib` (XGBoost) & `pose_landmarker_lite.task` (MediaPipe Pose).

---

## 🛠️ 5. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| 🎨 **Frontend** | React, Vite, Tailwind CSS, Framer Motion, Three.js, Lucide Icons, Recharts, React Toastify |
| ⚡ **Backend** | Python 3.11, FastAPI, Pydantic, SQLAlchemy ORM, SQLite (PostgreSQL-ready), ReportLab |
| 👁️ **Computer Vision** | OpenCV (`opencv-python-headless`), MediaPipe Pose (`pose_landmarker_lite.task`) |
| 🤖 **Machine Learning** | XGBoost, Scikit-learn, Joblib, Pandas, NumPy |
| ☁️ **Deployment** | Netlify (Frontend SPA) · Render Docker (Backend API) |

---

## 📁 6. Project Structure

```text
SmartTailor 360/
├── backend/
│   ├── Dockerfile                   # Python 3.11-slim + libgl1/libgles2 for Render
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── api/routes/              # REST API routes (profile, upload, analysis, measurements, garments, fabric, reports)
│   │   ├── assets/                  # Pre-rendered male & female 3D wireframe PNGs for PDF reports
│   │   ├── core/                    # Config & file-validation/privacy helpers
│   │   ├── database/                # SQLAlchemy models & session management
│   │   ├── schemas/                 # Pydantic schemas
│   │   ├── services/                # CV quality checks, pose detection, GrabCut, ML engine, fabric engine, PDF generator
│   │   └── main.py                  # FastAPI entry point
│   └── ml/
│       ├── artifacts/               # Trained XGBoost model & MediaPipe pose task file
│       ├── train_bodym.py           # Amazon BodyM training script
│       ├── evaluate_models.py       # MAE/RMSE evaluation script
│       └── DATASET_SETUP.md         # Guide for obtaining Amazon BodyM locally
└── frontend/
    ├── netlify.toml                 # Netlify build & SPA redirect rules
    ├── package.json
    ├── public/                      # Logo & landing hero wireframe asset
    └── src/
        ├── components/              # Floating glassmorphism Navbar
        ├── features/wizard/         # 10-step measurement wizard & garment/fabric views
        ├── pages/                   # LandingPage & UserDashboard
        ├── services/                # REST API client (VITE_API_BASE_URL)
        └── three/                   # Three.js male & female 3D wireframe viewers
```

---

## 💻 7. Installation & Running Locally

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** & **npm**

### 1️⃣ Backend (FastAPI)
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
API docs: `http://127.0.0.1:8000/docs`

### 2️⃣ Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```
Open **`http://127.0.0.1:5173/`** in your browser.

---

## ⚠️ 8. Accuracy & Privacy Disclaimer

- **📏 Measurement Accuracy:** Uncalibrated single-camera photographs provide **estimated** body dimensions, not exact physical tape measurements. Values flagged as uncertain should be verified manually before final garment cutting.
- **🔒 Privacy:** Body photographs require explicit user consent before processing and are automatically deleted after analysis unless the user opts in to save their session profile.
