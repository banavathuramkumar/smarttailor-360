import base64
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import cv2
import mediapipe as mp
import numpy as np
from app.core.config import MODEL_ARTIFACTS_DIR

POSE_MODEL_PATH = MODEL_ARTIFACTS_DIR / "pose_landmarker_lite.task"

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


def _create_landmarker():
    if not POSE_MODEL_PATH.exists():
        return None
    try:
        BaseOptions = mp.tasks.BaseOptions
        PoseLandmarker = mp.tasks.vision.PoseLandmarker
        PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode

        options = PoseLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path=str(POSE_MODEL_PATH),
                delegate=BaseOptions.Delegate.CPU,
            ),
            running_mode=VisionRunningMode.IMAGE,
            num_poses=1,
            min_pose_detection_confidence=0.45,
            min_pose_presence_confidence=0.45,
            min_tracking_confidence=0.45,
        )
        return PoseLandmarker.create_from_options(options)
    except Exception:
        return None


def detect_pose(rgb_image: np.ndarray) -> Dict[str, Any]:
    """
    Run MediaPipe PoseLandmarker on an RGB image.
    Returns normalized landmarks, pixel coordinates, visibility summary,
    and an annotated preview image (base64 PNG) for the analysis screen.
    """
    h, w, _ = rgb_image.shape
    landmarker = _create_landmarker()

    if landmarker is not None:
        try:
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)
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
        finally:
            try:
                landmarker.close()
            except Exception:
                pass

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

    # Resize preview to compact width for UI display
    target_w = 420
    scale = target_w / float(w)
    preview = cv2.resize(bgr, (target_w, max(1, int(h * scale))), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", preview)
    if not ok:
        return ""
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode("ascii")
