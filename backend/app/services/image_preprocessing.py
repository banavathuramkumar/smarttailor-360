import io
from typing import Tuple
import cv2
import numpy as np
from PIL import Image, ImageOps


def preprocess_image_bytes(
    image_bytes: bytes,
    max_dimension: int = 1280,
) -> Tuple[np.ndarray, np.ndarray, Tuple[int, int], Tuple[int, int]]:
    """
    Decode raw uploaded image bytes, apply EXIF orientation correction,
    resize to a consistent max dimension, and apply subtle LAB CLAHE
    normalization for downstream CV landmarking.

    Returns:
        rgb_image: Preprocessed RGB uint8 numpy array.
        bgr_image: Preprocessed BGR uint8 numpy array.
        original_size: (width, height) before resizing.
        processed_size: (width, height) after resizing.
    """
    pil_img = Image.open(io.BytesIO(image_bytes))
    pil_img = ImageOps.exif_transpose(pil_img).convert("RGB")
    orig_w, orig_h = pil_img.size

    scale = 1.0
    if max(orig_w, orig_h) > max_dimension:
        scale = max_dimension / float(max(orig_w, orig_h))

    new_w = max(1, int(round(orig_w * scale)))
    new_h = max(1, int(round(orig_h * scale)))
    if scale != 1.0:
        pil_img = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    rgb = np.array(pil_img, dtype=np.uint8)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    # Subtle CLAHE on luminance channel to stabilize shadow/highlight contrast
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l_chan, a_chan, b_chan = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8))
    l_norm = clahe.apply(l_chan)
    lab_norm = cv2.merge((l_norm, a_chan, b_chan))
    bgr_norm = cv2.cvtColor(lab_norm, cv2.COLOR_LAB2BGR)
    rgb_norm = cv2.cvtColor(bgr_norm, cv2.COLOR_BGR2RGB)

    return rgb_norm, bgr_norm, (orig_w, orig_h), (new_w, new_h)
