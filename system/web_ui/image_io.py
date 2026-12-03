from __future__ import annotations

import numpy as np
import cv2


def gray_to_png_bytes(img: np.ndarray) -> bytes:
    """Encode 2-D grayscale to PNG bytes for `st.image` (avoids stale media file ids on reruns)."""
    a = np.asarray(img)
    if a.ndim != 2:
        raise ValueError("expected HxW grayscale")
    if a.dtype != np.uint8:
        a = np.clip(np.rint(a), 0, 255).astype(np.uint8)
    a = np.ascontiguousarray(a)
    ok, enc = cv2.imencode(".png", a)
    if not ok:
        raise ValueError("PNG encode failed")
    return enc.tobytes()


def decode_upload_to_gray(upload) -> np.ndarray:
    upload.seek(0)
    file_bytes = np.asarray(bytearray(upload.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("无法解析图片，请重新选择图片文件。")
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
