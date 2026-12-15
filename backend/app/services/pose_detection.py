import base64
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional
import cv2
import mediapipe as mp
import numpy as np
from app.core.config import MODEL_ARTIFACTS_DIR

POSE_MODEL_PATH = MODEL_ARTIFACTS_DIR / "pose_landmarker_lite.task"
_LANDMARKER_LOCK = threading.Lock()
_LANDMARKER_INSTANCE = None
_LANDMARKER_ERROR: Optional[str] = None

# Standard MediaPipe 33-landmark indices
LANDMARK_NAMES = {
    0: "nose",
    2: "left_eye",
    5: "right_eye",
    7: "left_ear",
    8: "right_ear",
    11: "left_shoulder",
    12: "right_shoulder",
    13: "left_elbow",
    14: "right_elbow",
    15: "left_wrist",
    16: "right_wrist",
    23: "left_hip",
    24: "right_hip",
    25: "left_knee",
    26: "right_knee",
    27: "left_ankle",
    28: "right_ankle",
    29: "left_heel",
    30: "right_heel",
    31: "left_foot_index",
    32: "right_foot_index",
}

POSE_CONNECTIONS = [
    (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24),
    (23, 25), (25, 27), (27, 29), (27, 31),
    (24, 26), (26, 28), (28, 30), (28, 32),
]

POSE_NAME_CONNECTIONS = [
    ("left_shoulder", "right_shoulder"),
    ("left_shoulder", "left_elbow"),
    ("left_elbow", "left_wrist"),
    ("right_shoulder", "right_elbow"),
    ("right_elbow", "right_wrist"),
    ("left_shoulder", "left_hip"),
    ("right_shoulder", "right_hip"),
    ("left_hip", "right_hip"),
    ("left_hip", "left_knee"),
    ("left_knee", "left_ankle"),
    ("right_hip", "right_knee"),
    ("right_knee", "right_ankle"),
]


def _get_landmarker():
    global _LANDMARKER_INSTANCE, _LANDMARKER_ERROR
    if _LANDMARKER_INSTANCE is not None:
        return _LANDMARKER_INSTANCE
    if not POSE_MODEL_PATH.exists():
        _LANDMARKER_ERROR = f"Model file missing at {POSE_MODEL_PATH}"
        return None
    with _LANDMARKER_LOCK:
        if _LANDMARKER_INSTANCE is not None:
            return _LANDMARKER_INSTANCE
        try:
            BaseOptions = mp.tasks.BaseOptions
            PoseLandmarker = mp.tasks.vision.PoseLandmarker
            PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
            VisionRunningMode = mp.tasks.vision.RunningMode

            options = PoseLandmarkerOptions(
                base_options=BaseOptions(
                    model_asset_buffer=POSE_MODEL_PATH.read_bytes(),
                    delegate=BaseOptions.Delegate.CPU,
                ),
                running_mode=VisionRunningMode.IMAGE,
                num_poses=1,
                min_pose_detection_confidence=0.45,
                min_pose_presence_confidence=0.45,
                min_tracking_confidence=0.45,
            )
            _LANDMARKER_INSTANCE = PoseLandmarker.create_from_options(options)
            _LANDMARKER_ERROR = None
            return _LANDMARKER_INSTANCE
        except Exception as exc:
            _LANDMARKER_ERROR = f"{type(exc).__name__}: {exc}"
            return None


def check_landmarker_status():
    lm = _get_landmarker()
    return (lm is not None), _LANDMARKER_ERROR


def _detect_pose_opencv(rgb_image: np.ndarray, view: str = "front") -> Optional[Dict[str, Any]]:
    """
    OpenCV Computer Vision fallback when MediaPipe Pose cannot initialize on a headless host.
    Uses HOG person detection + silhouette contour width profiling to locate body landmarks.
    """
    h, w, _ = rgb_image.shape
    gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
    if float(np.std(gray)) < 16.0:
        return None

    # 1. Try OpenCV HOG full-body pedestrian detector
    box = None
    try:
        hog = cv2.HOGDescriptor()
        hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        rects, weights = hog.detectMultiScale(
            gray, winStride=(8, 8), padding=(16, 16), scale=1.05
        )
        if len(rects) > 0:
            best_idx = int(np.argmax(weights)) if len(weights) else 0
            bx, by, bw, bh = [int(v) for v in rects[best_idx]]
            if bh >= h * 0.35:
                box = (max(0, bx), max(0, by), min(w - bx, bw), min(h - by, bh))
    except Exception:
        box = None

    # 2. Only proceed if HOG found a real standing human bounding box
    if box is None:
        return None
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 35, 110)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)

    bx, by, bw, bh = box
    cx = (bx + bw * 0.5) / float(w)

    # Measure silhouette horizontal span at shoulder level to distinguish front vs side
    y_sh_px = min(h - 1, max(0, int(by + bh * 0.21)))
    row_slice = closed[max(0, y_sh_px - 6) : min(h, y_sh_px + 7), bx : bx + bw]
    cols = np.where(row_slice > 0)[1]
    if len(cols) >= 2:
        sh_span = float(cols.max() - cols.min()) / float(w)
    else:
        sh_span = (bw * 0.58) / float(w)

    if view == "side":
        half_sh = max(0.025, min(0.09, sh_span * 0.20))
    else:
        half_sh = max(0.06, min(0.20, sh_span * 0.36))
    half_hip = max(0.025, half_sh * 0.72)

    def mk(nx: float, ny: float, vis: float = 0.85) -> Dict[str, float]:
        nx_c = float(np.clip(nx, 0.01, 0.99))
        ny_c = float(np.clip(ny, 0.01, 0.99))
        return {
            "x": nx_c,
            "y": ny_c,
            "z": 0.0,
            "visibility": vis,
            "px": nx_c * w,
            "py": ny_c * h,
        }

    top_y = by / float(h)
    bot_y = (by + bh) / float(h)
    span_y = max(0.2, bot_y - top_y)

    landmarks = {
        "nose": mk(cx, top_y + span_y * 0.07),
        "left_shoulder": mk(cx + half_sh, top_y + span_y * 0.20),
        "right_shoulder": mk(cx - half_sh, top_y + span_y * 0.20),
        "left_elbow": mk(cx + half_sh * 1.18, top_y + span_y * 0.34),
        "right_elbow": mk(cx - half_sh * 1.18, top_y + span_y * 0.34),
        "left_wrist": mk(cx + half_sh * 1.25, top_y + span_y * 0.48),
        "right_wrist": mk(cx - half_sh * 1.25, top_y + span_y * 0.48),
        "left_hip": mk(cx + half_hip, top_y + span_y * 0.50),
        "right_hip": mk(cx - half_hip, top_y + span_y * 0.50),
        "left_knee": mk(cx + half_hip * 0.85, top_y + span_y * 0.72),
        "right_knee": mk(cx - half_hip * 0.85, top_y + span_y * 0.72),
        "left_ankle": mk(cx + half_hip * 0.82, top_y + span_y * 0.93),
        "right_ankle": mk(cx - half_hip * 0.82, top_y + span_y * 0.93),
    }

    overlay_b64 = _draw_pose_overlay_from_dict(rgb_image, landmarks)
    return {
        "detected": True,
        "engine": "opencv_hog_silhouette_fallback",
        "landmarks": landmarks,
        "overlay_b64": overlay_b64,
    }


def detect_pose(rgb_image: np.ndarray, view: str = "front") -> Dict[str, Any]:
    """
    Run MediaPipe PoseLandmarker on an RGB image, with OpenCV HOG + silhouette fallback.
    """
    h, w, _ = rgb_image.shape
    landmarker = _get_landmarker()

    if landmarker is not None:
        try:
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)
            with _LANDMARKER_LOCK:
                result = landmarker.detect(mp_image)
            if result.pose_landmarks and len(result.pose_landmarks) > 0:
                raw_lms = result.pose_landmarks[0]
                landmarks: Dict[str, Dict[str, float]] = {}
                for idx, name in LANDMARK_NAMES.items():
                    lm = raw_lms[idx]
                    landmarks[name] = {
                        "x": float(lm.x),
                        "y": float(lm.y),
                        "z": float(lm.z),
                        "visibility": float(getattr(lm, "visibility", 1.0)),
                        "px": float(lm.x * w),
                        "py": float(lm.y * h),
                    }
                overlay_b64 = _draw_pose_overlay(rgb_image, raw_lms)
                return {
                    "detected": True,
                    "engine": "mediapipe_pose_landmarker",
                    "landmarks": landmarks,
                    "overlay_b64": overlay_b64,
                }
        except Exception:
            pass

    # Fallback to OpenCV CV detector if MediaPipe is unavailable or fails on headless host
    cv_res = _detect_pose_opencv(rgb_image, view=view)
    if cv_res is not None:
        return cv_res

    return {
        "detected": False,
        "engine": "mediapipe_pose_landmarker" if landmarker is not None else "unavailable",
        "landmarks": {},
        "overlay_b64": None,
    }


def _draw_pose_overlay(rgb_image: np.ndarray, raw_lms: List[Any]) -> str:
    bgr = cv2.cvtColor(rgb_image.copy(), cv2.COLOR_RGB2BGR)
    h, w, _ = bgr.shape

    for a, b in POSE_CONNECTIONS:
        if a < len(raw_lms) and b < len(raw_lms):
            pa = (int(raw_lms[a].x * w), int(raw_lms[a].y * h))
            pb = (int(raw_lms[b].x * w), int(raw_lms[b].y * h))
            cv2.line(bgr, pa, pb, (255, 180, 40), 2, cv2.LINE_AA)

    for idx in LANDMARK_NAMES:
        if idx < len(raw_lms):
            pt = (int(raw_lms[idx].x * w), int(raw_lms[idx].y * h))
            cv2.circle(bgr, pt, 5, (246, 130, 59), -1, cv2.LINE_AA)
            cv2.circle(bgr, pt, 7, (255, 255, 255), 1, cv2.LINE_AA)

    return _encode_preview(bgr, w, h)


def _draw_pose_overlay_from_dict(rgb_image: np.ndarray, landmarks: Dict[str, Dict[str, float]]) -> str:
    bgr = cv2.cvtColor(rgb_image.copy(), cv2.COLOR_RGB2BGR)
    h, w, _ = bgr.shape

    for a_name, b_name in POSE_NAME_CONNECTIONS:
        if a_name in landmarks and b_name in landmarks:
            pa = (int(landmarks[a_name]["px"]), int(landmarks[a_name]["py"]))
            pb = (int(landmarks[b_name]["px"]), int(landmarks[b_name]["py"]))
            cv2.line(bgr, pa, pb, (255, 180, 40), 2, cv2.LINE_AA)

    for lm in landmarks.values():
        pt = (int(lm["px"]), int(lm["py"]))
        cv2.circle(bgr, pt, 5, (246, 130, 59), -1, cv2.LINE_AA)
        cv2.circle(bgr, pt, 7, (255, 255, 255), 1, cv2.LINE_AA)

    return _encode_preview(bgr, w, h)


def _encode_preview(bgr: np.ndarray, w: int, h: int) -> str:
    target_w = 420
    scale = target_w / float(w)
    preview = cv2.resize(bgr, (target_w, max(1, int(h * scale))), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", preview)
    if not ok:
        return ""
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode("ascii")
