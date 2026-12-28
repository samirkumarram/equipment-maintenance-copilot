import pytest

from rag.chunking import chunk_text


def test_chunk_text_returns_empty_list_for_empty_text():
    assert chunk_text("") == []


def test_chunk_text_creates_single_chunk():
    text = " ".join(f"word{i}" for i in range(50))

    chunks = chunk_text(text)

    assert len(chunks) == 1
    assert len(chunks[0].split()) == 50


def test_chunk_text_creates_overlapping_chunks():
    text = " ".join(f"word{i}" for i in range(145))

    chunks = chunk_text(text)

    assert len(chunks) == 2
    assert len(chunks[0].split()) == 80
    assert len(chunks[1].split()) == 80

    first_words = chunks[0].split()
    second_words = chunks[1].split()

    assert first_words[-15:] == second_words[:15]


def test_chunk_text_rejects_invalid_chunk_size():
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=0)


def test_chunk_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=80, overlap=80)
