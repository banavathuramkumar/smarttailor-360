from typing import Dict, Optional, Tuple
import cv2
import numpy as np


def segment_body_silhouette(
    bgr_image: np.ndarray,
    landmarks: Optional[Dict[str, Dict[str, float]]] = None,
) -> np.ndarray:
    """
    Segment the human foreground silhouette from the background using
    OpenCV GrabCut seeded by detected pose landmarks (or centered bounding box).
    Returns a binary uint8 mask (0 or 255).
    """
    h, w, _ = bgr_image.shape
    # Downscale for fast, low-memory GrabCut on cloud hosts, then resize mask back
    max_gc_h = 480
    scale = min(1.0, max_gc_h / float(h))
    if scale < 1.0:
        gc_w = max(32, int(w * scale))
        gc_h = max(48, int(h * scale))
        work_bgr = cv2.resize(bgr_image, (gc_w, gc_h), interpolation=cv2.INTER_AREA)
    else:
        gc_w, gc_h = w, h
        work_bgr = bgr_image

    mask = np.zeros((gc_h, gc_w), np.uint8)

    if landmarks and "left_shoulder" in landmarks and "right_ankle" in landmarks:
        xs = [lm["px"] * scale for lm in landmarks.values()]
        ys = [lm["py"] * scale for lm in landmarks.values()]
        pad_x = int(gc_w * 0.10)
        pad_y_top = int(gc_h * 0.08)
        pad_y_bot = int(gc_h * 0.05)
        x1 = max(2, int(min(xs)) - pad_x)
        y1 = max(2, int(min(ys)) - pad_y_top)
        x2 = min(gc_w - 3, int(max(xs)) + pad_x)
        y2 = min(gc_h - 3, int(max(ys)) + pad_y_bot)
        rect = (x1, y1, max(20, x2 - x1), max(40, y2 - y1))
    else:
        rect = (int(gc_w * 0.15), int(gc_h * 0.05), int(gc_w * 0.70), int(gc_h * 0.90))

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)

    try:
        cv2.grabCut(work_bgr, mask, rect, bgd_model, fgd_model, 2, cv2.GC_INIT_WITH_RECT)
        fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    except cv2.error:
        # Fallback to Otsu thresholding on luminance if GrabCut fails on tiny/uniform images
        gray = cv2.cvtColor(work_bgr, cv2.COLOR_BGR2GRAY)
        _, fg_mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Clean noise with morphological closing + opening
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel, iterations=1)
    if scale < 1.0:
        fg_mask = cv2.resize(fg_mask, (w, h), interpolation=cv2.INTER_NEAREST)
    return fg_mask


def measure_horizontal_span_at_y(
    mask: np.ndarray,
    y_px: int,
    x_min_bound: Optional[int] = None,
    x_max_bound: Optional[int] = None,
    band_half_height: int = 3,
) -> float:
    """
    Measure the median foreground pixel width around row `y_px` within optional
    horizontal bounds (e.g. to isolate the torso from extended arms).
    """
    h, w = mask.shape
    y0 = max(0, y_px - band_half_height)
    y1 = min(h, y_px + band_half_height + 1)
    x0 = max(0, x_min_bound) if x_min_bound is not None else 0
    x1 = min(w, x_max_bound) if x_max_bound is not None else w

    widths = []
    for row in range(y0, y1):
        slice_row = mask[row, x0:x1]
        xs = np.where(slice_row > 0)[0]
        if len(xs) >= 4:
            widths.append(float(xs[-1] - xs[0]))

    if not widths:
        return 0.0
    return float(np.median(widths))
