from transformers import pipeline

summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def summarize_long_text(text, chunk_size=700):
    chunks = []
    words = text.split()

    # Split text into word chunks (safe for transformers)
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i+chunk_size])
        chunks.append(chunk)

    summaries = []

    for chunk in chunks:
        result = summarizer(
            chunk,
            max_length=250,
            min_length=80,
            do_sample=False
        )
        summaries.append(result[0]["summary_text"])

    # Combine chunk summaries into one final summary
    final_summary = " ".join(summaries)
    return final_summary
