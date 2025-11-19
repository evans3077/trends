import os
import math
import whisper
from pydub import AudioSegment

# Load Whisper model once (CPU mode)
model = whisper.load_model("base")


def split_audio(path: str, chunk_minutes: int = 15):
    """
    Splits audio into smaller chunks to avoid Whisper cutoff.
    Returns list of temporary wav paths.
    """
    audio = AudioSegment.from_wav(path)
    chunk_ms = chunk_minutes * 60 * 1000
    chunks = []

    total_chunks = math.ceil(len(audio) / chunk_ms)

    base_dir = os.path.dirname(path)
    temp_dir = os.path.join(base_dir, "chunks")
    os.makedirs(temp_dir, exist_ok=True)

    for i in range(total_chunks):
        start = i * chunk_ms
        end = start + chunk_ms
        chunk = audio[start:end]

        chunk_path = os.path.join(temp_dir, f"chunk_{i}.wav")
        chunk.export(chunk_path, format="wav")
        chunks.append(chunk_path)

    return chunks


def transcribe_audio(audio_path: str, chunk_minutes: int = 15):
    """
    Chunk-safe Whisper transcription.
    Guaranteed: NO cut-off for long videos.
    """

    # 1. Create chunks
    chunks = split_audio(audio_path, chunk_minutes)

    full_transcript = ""

    # 2. Transcribe each chunk
    for i, chunk_path in enumerate(chunks):
        try:
            print(f"Transcribing chunk {i + 1}/{len(chunks)}...")
            result = model.transcribe(chunk_path)
            full_transcript += result["text"].strip() + "\n\n"
        except Exception as e:
            full_transcript += f"\n[Error transcribing chunk {i}: {e}]\n"

    return full_transcript.strip()
