from app.services.chunker import split_text_into_chunks


def test_chunking():

    sample_text = " ".join(
        [f"word{i}" for i in range(1000)]
    )
    chunks = split_text_into_chunks(sample_text)

    assert len(chunks) == 4

    assert chunks[0]["start_word"] == 0
    assert chunks[0]["end_word"] == 300
    assert chunks[1]["start_word"] == 250
    assert chunks[1]["end_word"] == 550
    assert chunks[0]["chunk_text"].split()[-50:] == (
        chunks[1]["chunk_text"].split()[:50]
    )