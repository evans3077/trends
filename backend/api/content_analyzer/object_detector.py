# backend/api/content_analyzer/object_detector.py

import os
from ultralytics import YOLO
import ultralytics
ultralytics.utils.settings['verbose'] = False

model = YOLO("yolo11n.pt", verbose=False)


# Load YOLO model once (CPU mode)
model = YOLO("yolo11n.pt")


def detect_objects_in_frame(frame_path: str):
    """
    Detect objects in a single frame, return list of unique class names.
    """
    results = model(frame_path)
    detections = []

    for r in results:
        for box in r.boxes:
            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            detections.append(label)

    return list(set(detections))  # unique labels only


def detect_objects_yolo_cpu_raw(frames_folder: str):
    """
    ORIGINAL VERSION (FRAME-BY-FRAME RESULTS)
    [
        { "frame": "001.jpg", "objects": ["person", "car"] },
        ...
    ]
    """
    if not os.path.exists(frames_folder):
        return []

    results = []

    for frame in sorted(os.listdir(frames_folder)):
        fpath = os.path.join(frames_folder, frame)

        if not frame.lower().endswith((".jpg", ".png", ".jpeg")):
            continue

        try:
            objects = detect_objects_in_frame(fpath)
            results.append({
                "frame": frame,
                "objects": objects
            })
        except:
            continue

    return results


def detect_objects_yolo_cpu(frames_folder: str):
    """
    SERVICE.PY COMPATIBLE VERSION
    ➜ Return only unique objects across all frames:
        ["person", "car", "phone"]
    """
    raw = detect_objects_yolo_cpu_raw(frames_folder)

    unique_objects = set()

    for item in raw:
        for obj in item["objects"]:
            unique_objects.add(obj)

    return list(unique_objects)
