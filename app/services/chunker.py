CHUNK_SIZE = 300

CHUNK_OVERLAP = 50


def split_text_into_chunks(text: str):

    words = text.split()

    chunks = []

    start = 0

    chunk_index = 0

    while start < len(words):

        end = min(
            start + CHUNK_SIZE,
            len(words)
        )

        chunk_words = words[start:end]

        chunk_text = " ".join(chunk_words)

        chunks.append({
            "chunk_index": chunk_index,
            "chunk_text": chunk_text,
            "start_word": start,
            "end_word": end
        })

        chunk_index += 1

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks