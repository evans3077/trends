import os
import cv2
import numpy as np


def compute_brightness(frame):
    """Return average brightness of a frame."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    return float(np.mean(hsv[:, :, 2]))


def compute_sharpness(frame):
    """Return sharpness using variance of Laplacian."""
    return float(cv2.Laplacian(frame, cv2.CV_64F).var())


def compute_edge_density(frame):
    """Percentage of edges in the frame."""
    edges = cv2.Canny(frame, 100, 200)
    edge_pixels = np.sum(edges > 0)
    total_pixels = edges.size
    return float(edge_pixels / total_pixels)


def compute_motion(prev, current):
    """Motion intensity using absolute frame difference."""
    if prev is None:
        return 0.0
    diff = cv2.absdiff(prev, current)
    motion = np.mean(diff)
    return float(motion)


def analyze_visual_features(frames_folder: str):
    """
    Compute full visual metrics for frames extracted from the video.
    Returns:
        {
            frame_count,
            avg_brightness,
            avg_sharpness,
            motion_intensity,
            edge_density
        }
    """
    frame_files = sorted([
        f for f in os.listdir(frames_folder)
        if f.lower().endswith((".jpg", ".png"))
    ])

    if len(frame_files) == 0:
        return {
            "frame_count": 0,
            "avg_brightness": 0,
            "avg_sharpness": 0,
            "motion_intensity": 0,
            "edge_density": 0,
        }

    brightness_vals = []
    sharpness_vals = []
    edge_vals = []
    motion_vals = []

    prev_frame_gray = None

    for fname in frame_files:
        frame_path = os.path.join(frames_folder, fname)
        frame = cv2.imread(frame_path)

        if frame is None:
            continue

        # Resize to reduce CPU load
        frame = cv2.resize(frame, (640, 360))

        # --- Brightness
        brightness_vals.append(compute_brightness(frame))

        # --- Sharpness
        sharpness_vals.append(compute_sharpness(frame))

        # --- Edge density
        edge_vals.append(compute_edge_density(frame))

        # --- Motion intensity
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        motion_vals.append(compute_motion(prev_frame_gray, gray))
        prev_frame_gray = gray

    return {
        "frame_count": len(frame_files),
        "avg_brightness": float(np.mean(brightness_vals)),
        "avg_sharpness": float(np.mean(sharpness_vals)),
        "motion_intensity": float(np.mean(motion_vals)),
        "edge_density": float(np.mean(edge_vals))
    }
