# SmartTailor 360 – AI-Based Body Measurement & Fabric Estimation System

**Software-Based Project · Computer Vision + Machine Learning + 3D Visualization**

- **Live Web App:** https://smarttailor360.netlify.app
- **Backend API & Docs:** https://smarttailor-360-api.onrender.com/docs
- **GitHub Repository:** https://github.com/banavathuramkumar/smarttailor-360

SmartTailor 360 is a full-stack intelligent tailoring platform that transforms front and side body photographs into calibrated body measurements, gender-specific interactive 3D wireframe visualizations, clothing size recommendations, pattern-geometry fabric consumption estimates, and downloadable 4-page PDF reports.

---

## 1. Problem Statement

Traditional tailoring requires customers to undergo manual body measurements using measuring tapes to determine the dimensions required for stitching shirts, pants, and other garments. This process is time-consuming, depends heavily on the tailor's measurement skills, and can result in inconsistent measurements and unnecessary fabric wastage due to inaccurate fabric estimation.

Currently, customers and small tailoring businesses lack an accessible, automated solution that can estimate body measurements, recommend appropriate clothing sizes, and calculate fabric requirements based on individual body proportions and garment preferences.

The proposed system aims to develop an image-based intelligent tailoring solution that uses **Computer Vision** and **Machine Learning** techniques to estimate body measurements, recommend clothing sizes, and optimize fabric consumption, reducing dependence on traditional manual measurement methods.

---

## 2. Project Description

**SmartTailor 360** is a software-based intelligent tailoring assistance system designed to automate the body measurement and fabric estimation process.

- The system allows users to upload their **front-view** and **side-view** photographs along with basic information such as **height, weight, age, and clothing preferences**.
- Using **Computer Vision** techniques (MediaPipe Pose landmarks + OpenCV silhouette extraction), the system identifies human body landmarks, extracts body proportions, and estimates important measurements such as **chest circumference, waist circumference, shoulder width, arm length, hip circumference, and leg length (inseam/outseam)**.
- **Machine Learning** models (XGBoost regression trained on the Amazon BodyM dataset) assist in refining measurement predictions and recommending suitable clothing sizes.
- Based on the estimated measurements and selected garment designs, a dedicated **pattern-geometry fabric estimation engine** calculates the approximate fabric required for stitching shirts, trousers, kurtis, blouses, dresses, and traditional wear across **44-inch** and **58-inch** bolt widths.
- The final output provides customers and tailors with an **interactive 3D wireframe body model**, editable measurement dashboard, clothing-size recommendations, fabric consumption breakdown, and a **4-page illustrated PDF measurement report**.

---

## 3. Key Features

- **10-Step Guided Measurement Wizard** with collapsible/slide-over sidebar navigation and persistent session state:
  1. **Clothing Profile** (Male / Female selection)
  2. **Basic Body Info** (Height, Weight, Age, cm/inches preference)
  3. **Photo Upload & Consent** (Front & Side views with format/size validation and explicit privacy consent)
  4. **CV Quality Gatekeeper** (Checks full-body visibility, blur, lighting, pose landmarks, and background)
  5. **Body Scanning & Analysis** (Real-time backend Computer Vision + ML inference pipeline)
  6. **Interactive 3D Wireframe Body** (Gender-specific Three.js wireframe with vertical rotation & clickable measurement highlights)
  7. **Measurement Results & Manual Correction** (Upper & lower body tables with uncertain-value flags and inline editing)
  8. **Clothing Customization** (8 Male & 9 Female garment categories with design, sleeve, fit, length & bolt width options)
  9. **Fabric Estimation Engine** (Pattern-geometry calculation with seam/cutting allowances and layout breakdown)
  10. **Final Summary Dashboard & 4-Page PDF Report** (Downloadable & shareable ReportLab PDF)
- **Measurement History Dashboard** to search, filter, review, and delete saved sessions.
- **Toast Notifications** (`react-toastify`) for real-time validation, requirements, and error feedback.

---

## 4. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React, Vite, Tailwind CSS, Framer Motion, Three.js, Lucide Icons, Recharts, React Toastify |
| **Backend** | Python, FastAPI, Pydantic, SQLAlchemy ORM, SQLite (PostgreSQL-ready), ReportLab |
| **Computer Vision** | OpenCV, MediaPipe Pose (`pose_landmarker_lite.task`) |
| **Machine Learning** | XGBoost, Scikit-learn, Joblib (trained on Amazon BodyM: `testA` MAE `1.76 cm`, `testB` MAE `1.90 cm`) |

---

## 5. Project Structure

```text
SmartTailor 360/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # REST API endpoints (sessions, upload, analysis, garments, reports)
│   │   ├── assets/              # Pre-rendered 3D wireframe assets for PDF reports
│   │   ├── core/                # Config & privacy/security helpers
│   │   ├── database/            # SQLAlchemy models & DB session setup
│   │   ├── schemas/             # Pydantic request/response contracts
│   │   ├── services/            # CV validation, pose detection, ML inference, fabric engine, PDF generator
│   │   └── main.py              # FastAPI application entry point
│   ├── ml/                      # BodyM training, evaluation & dataset setup scripts + trained artifact
│   ├── .env.example
│   └── requirements.txt
└── frontend/
    ├── public/                  # Logo & landing hero assets
    └── src/
        ├── components/          # Floating glassmorphism Navbar & shared UI
        ├── features/wizard/     # 10-step measurement wizard components
        ├── pages/               # LandingPage & UserDashboard
        ├── services/            # Backend REST API client
        └── three/               # Three.js male & female 3D wireframe body viewer
```

---

## 6. Installation & Running Locally

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** & **npm**

### 1. Backend Setup (FastAPI)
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
API docs will be available at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup (React + Vite)
```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```
Open **`http://127.0.0.1:5173/`** in your browser.

---

## 7. Accuracy & Privacy Disclaimer

- **Measurement Accuracy:** Uncalibrated single-camera photographs provide **estimated** body dimensions, not exact physical tape measurements. Values flagged as uncertain should be verified manually before final garment cutting.
- **Privacy:** Body photographs require explicit user consent before processing and are stored temporarily only for analysis unless the user opts to save the session profile.
