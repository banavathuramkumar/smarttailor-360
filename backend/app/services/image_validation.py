from typing import Any, Dict, List
import cv2
import numpy as np
from app.services.pose_detection import detect_pose


def validate_body_image(
    rgb_image: np.ndarray,
    bgr_image: np.ndarray,
    view: str,
) -> Dict[str, Any]:
    """
    Perform Computer Vision quality checks on an uploaded front or side body photograph:
    - Resolution sufficiency
    - Blur (Laplacian variance)
    - Brightness and contrast
    - Human pose landmark detection
    - Full body visibility (head to feet)
    - View orientation (front vs side)
    """
    h, w, _ = rgb_image.shape
    gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)

    issues: List[str] = []
    recommendations: List[str] = []

    # 1. Resolution check
    if w < 240 or h < 360:
        issues.append(f"Image resolution ({w}x{h}) is too low for reliable body landmark detection.")
        recommendations.append("Upload a clear portrait photograph at least 480x720 pixels.")

    # 2. Blur check (Laplacian variance)
    blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    if blur_score < 28.0:
        issues.append("The photograph appears blurry. Motion blur reduces measurement accuracy.")
        recommendations.append("Hold the camera steady or use a timer in bright lighting.")

    # 3. Brightness & contrast check
    brightness_score = float(np.mean(gray))
    contrast_score = float(np.std(gray))
    if brightness_score < 38.0:
        issues.append("Insufficient lighting detected (image is too dark).")
        recommendations.append("Move to a well-lit area facing a soft light source.")
    elif brightness_score > 235.0:
        issues.append("Image is overexposed (too bright), washing out body contours.")
        recommendations.append("Avoid direct harsh backlighting or flash glare.")

    if contrast_score < 16.0:
        issues.append("Very low image contrast makes it hard to separate body edges from the background.")
        recommendations.append("Wear fitted clothing that contrasts with a plain background.")

    # 4. Pose detection & full-body visibility
    pose_res = detect_pose(rgb_image, view=view)
    landmarks = pose_res.get("landmarks", {})
    landmarks_detected = bool(pose_res.get("detected"))

    full_body_visible = False
    posture_ok = False

    if not landmarks_detected:
        issues.append(f"Could not detect a full human pose in the {view} view photograph.")
        recommendations.append("Ensure one person is centered from head to feet against a plain background.")
    else:
        required_upper = ["nose", "left_shoulder", "right_shoulder"]
        required_hips = ["left_hip", "right_hip"]
        required_feet = ["left_ankle", "right_ankle"]

        has_upper = all(k in landmarks and landmarks[k]["visibility"] > 0.35 for k in required_upper)
        has_hips = all(k in landmarks and landmarks[k]["visibility"] > 0.35 for k in required_hips)
        has_feet = any(
            k in landmarks and landmarks[k]["visibility"] > 0.30 and landmarks[k]["y"] <= 0.985
            for k in required_feet
        )

        if not has_upper:
            issues.append("Your head and shoulders are not clearly visible.")
            recommendations.append("Step back so your entire head and shoulders fit inside the frame.")

        if not has_hips:
            issues.append("Your torso and hips could not be clearly detected.")
            recommendations.append("Avoid bulky or loose outerwear that hides your torso outline.")

        if not has_feet:
            issues.append("Your feet are not completely visible. Please upload another photograph.")
            recommendations.append("Step back or tilt the camera slightly so both feet and ankles are fully visible.")

        # Check head top margin
        head_y = landmarks.get("nose", {}).get("y", 0.0)
        if head_y < 0.02:
            issues.append("The top of your head is too close to the upper edge of the frame.")
            recommendations.append("Leave a small margin above your head.")

        full_body_visible = has_upper and has_hips and has_feet and (head_y >= 0.02)

        # Posture / view orientation check
        if has_upper and has_hips:
            shoulder_dx = abs(landmarks["left_shoulder"]["x"] - landmarks["right_shoulder"]["x"])
            if view == "front":
                if shoulder_dx < 0.07:
                    issues.append("Front view does not appear to face the camera directly.")
                    recommendations.append("Stand facing straight toward the camera with arms slightly away from your torso.")
                else:
                    posture_ok = True
            elif view == "side":
                if shoulder_dx > 0.26:
                    issues.append("Side view appears angled toward the camera instead of perpendicular.")
                    recommendations.append("Turn 90 degrees sideways so the camera faces your profile.")
                else:
                    posture_ok = True

    passed = len(issues) == 0
    return {
        "view": view,
        "passed": passed,
        "blur_score": round(blur_score, 2),
        "brightness_score": round(brightness_score, 2),
        "contrast_score": round(contrast_score, 2),
        "full_body_visible": full_body_visible,
        "landmarks_detected": landmarks_detected,
        "posture_ok": posture_ok,
        "issues": issues,
        "recommendations": recommendations,
        "pose_result": pose_res,
    }
