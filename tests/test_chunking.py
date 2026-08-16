from app.services.chunking import chunk_text


def test_empty_text_returns_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_short_text_returns_single_chunk():
    text = "Hello world, this is a short document."
    assert chunk_text(text, chunk_size=800, overlap=100) == [text]


def test_long_text_splits_into_multiple_chunks_within_size_limit():
    text = "word " * 500  # 2500 chars
    chunks = chunk_text(text, chunk_size=800, overlap=100)

    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk) <= 800


def test_chunks_do_not_start_or_end_with_whitespace():
    text = "alpha beta gamma delta epsilon " * 50
    chunks = chunk_text(text, chunk_size=100, overlap=20)

    for chunk in chunks:
        assert chunk == chunk.strip()
        assert chunk != ""


def test_consecutive_chunks_overlap():
    text = " ".join(f"word{i}" for i in range(400))
    chunks = chunk_text(text, chunk_size=200, overlap=50)

    assert len(chunks) > 1
    # With a positive overlap, the end of one chunk and the start of the next
    # should share at least one word.
    first_words = set(chunks[0].split())
    second_words = set(chunks[1].split())
    assert first_words & second_words
