import os
import json

from .utils.file_utils import read_text_file, ensure_dir
from .utils.text_utils import clean_text

from .speech_to_text import transcribe_audio_file
from .summarizer import generate_summary
from .keyword_extractor import extract_keywords_keybert
from .topic_extractor import extract_topics_minilm
from .sentiment_analyzer import analyze_sentiment

from ultralytics import YOLO
from .text_detector import detect_text_easyocr
from .visual_analyzer import analyze_visual_features

# Load YOLO model once
yolo_model = YOLO("yolov8s.pt")


def detect_objects_yolov8(frames_folder: str, model):
    detected = set()

    if not os.path.exists(frames_folder):
        return []

    for file in os.listdir(frames_folder):
        if not file.lower().endswith((".jpg", ".png", ".jpeg")):
            continue

        frame_path = os.path.join(frames_folder, file)
        results = model.predict(frame_path, verbose=False)[0]

        for box in results.boxes:
            cls_id = int(box.cls.cpu().numpy()[0])
            label = results.names[cls_id]
            detected.add(label)

    return list(detected)


def analyze_job(job_path: str):

    # FIXED: all paths now come from job_path ONLY
    frames_folder = os.path.join(job_path, "frames")
    audio_path = os.path.join(job_path, "audio", "audio.wav")
    video_path = os.path.join(job_path, "video", "original.mp4")

    transcript_path = os.path.join(job_path, "analysis", "transcript.txt")
    summary_path = os.path.join(job_path, "analysis", "summary.txt")

    # ----------------------------
    # 1. TRANSCRIPT
    # ----------------------------
    if os.path.exists(transcript_path):
        transcript = read_text_file(transcript_path)
    else:
        transcript = transcribe_audio_file(audio_path)
        ensure_dir(os.path.dirname(transcript_path))
        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write(transcript)

    transcript_clean = clean_text(transcript)

    # ----------------------------
    # 2. SUMMARY
    # ----------------------------
    if os.path.exists(summary_path):
        summary = read_text_file(summary_path)
    else:
        summary = generate_summary(transcript_clean)
        ensure_dir(os.path.dirname(summary_path))
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(summary)

    # ----------------------------
    # 3. NLP: Keywords / Topics / Sentiment
    # ----------------------------
    keywords = extract_keywords_keybert(transcript_clean)
    topics = extract_topics_minilm(transcript_clean)
    sentiment = analyze_sentiment(transcript_clean)

    # ----------------------------
    # 4. OBJECT DETECTION (YOLO)
    # ----------------------------
    detected_objects = detect_objects_yolov8(frames_folder, yolo_model)

    # ----------------------------
    # 5. OCR TEXT DETECTION
    # ----------------------------
    detected_text = detect_text_easyocr(frames_folder)

    # ----------------------------
    # 6. VISUAL ANALYZER
    # ----------------------------
    visual_stats = analyze_visual_features(frames_folder)

    # ----------------------------
    # 7. BUILD RESULT JSON
    # ----------------------------
    result = {
        "status": "completed",

        "paths": {
            "transcript": transcript_path,
            "summary": summary_path,
            "video": video_path,
            "audio": audio_path,
            "frames_folder": frames_folder,
        },

        "text": {
            "transcript": transcript,
            "summary": summary,
            "keywords": keywords,
            "topics": topics,
            "sentiment": sentiment,
        },

        "visual": {
            "stats": visual_stats,
            "detected_objects": detected_objects,
            "detected_text": detected_text,
        },

        "audio": {
            "path": audio_path
        }
    }

    # ----------------------------
    # 8. SAVE OUTPUT FILE
    # ----------------------------
    output_path = os.path.join(job_path, "analysis", "content_analysis.json")
    ensure_dir(os.path.dirname(output_path))

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4)

    return result
