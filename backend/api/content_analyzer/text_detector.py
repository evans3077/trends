# backend/api/content_analyzer/text_detector.py

import os
import easyocr

# Load OCR engine (CPU mode)
_ocr = easyocr.Reader(["en"], gpu=False)


def detect_text_easyocr(frames_folder: str):
    """
    Extract readable text from video frames using EasyOCR.
    """
    if not os.path.exists(frames_folder):
        return []

    results = []

    for frame in sorted(os.listdir(frames_folder)):
        fpath = os.path.join(frames_folder, frame)

        try:
            detections = _ocr.readtext(fpath)
            frame_texts = [d[1] for d in detections]  # (bbox, text, conf)
            results.append({
                "frame": frame,
                "text": frame_texts
            })

        except Exception:
            continue

    return results
