import pytest

from src.ingestion.chunker import (
    chunk_text,
    chunk_pages,
    validate_chunk_parameters
)


def test_valid_chunk_parameters():
    validate_chunk_parameters(chunk_size=100, overlap=20)


@pytest.mark.parametrize(
    "chunk_size, overlap",
    [
        (0, 0),
        (-1, 0),
        (100, -1),
        (100, 100),
        (100, 120)
    ]
)
def test_invalid_chunk_parameters(chunk_size, overlap):

    with pytest.raises(ValueError):
        validate_chunk_parameters(chunk_size, overlap)


def test_chunk_text_with_overlap():
    text = "One two three four five six seven eight nine ten"

    result = chunk_text(text, chunk_size=4, overlap=1)

    assert result == [
        "One two three four",
        "four five six seven",
        "seven eight nine ten"
    ]


def test_chunk_text_without_overlap():
    text = "One two three four five six"

    result = chunk_text(text, chunk_size=2, overlap=0)

    assert result == [
        "One two",
        "three four",
        "five six"
    ]


def test_short_text():
    text = "Insurance policy coverage"

    result = chunk_text(text, chunk_size=100, overlap=20)

    assert result == ["Insurance policy coverage"]


def test_exact_chunk_size():
    text = "One two three four"

    result = chunk_text(text, chunk_size=4, overlap=1)

    assert result == ["One two three four"]


def test_empty_text():
    assert chunk_text("") == []


def test_whitespace_only():
    assert chunk_text(" \n\t ") == []


def test_maximum_chunk_size():
    text = " ".join(str(i) for i in range(250))

    result = chunk_text(text, chunk_size=100, overlap=20)

    assert all(len(chunk.split()) <= 100 for chunk in result)


def test_overlap_preservation():
    text = " ".join(str(i) for i in range(250))

    chunks = chunk_text(text, chunk_size=100, overlap=20)

    for previous, current in zip(chunks, chunks[1:]):

        previous_words = previous.split()
        current_words = current.split()

        assert previous_words[-20:] == current_words[:20]


def test_chunk_pages_metadata():
    pages = [
        {
            "filename": "insurance.pdf",
            "page": 5,
            "text": "One two three four five six seven"
        }
    ]

    chunks = chunk_pages(pages, chunk_size=4, overlap=1)

    assert len(chunks) == 2

    assert chunks[0] == {
        "chunk_id": "insurance.pdf_p5_c1",
        "filename": "insurance.pdf",
        "page": 5,
        "chunk_index": 1,
        "text": "One two three four"
    }

    assert chunks[1] == {
        "chunk_id": "insurance.pdf_p5_c2",
        "filename": "insurance.pdf",
        "page": 5,
        "chunk_index": 2,
        "text": "four five six seven"
    }


def test_chunk_multiple_pages():
    pages = [
        {
            "filename": "insurance.pdf",
            "page": 1,
            "text": "One two three four five"
        },
        {
            "filename": "insurance.pdf",
            "page": 3,
            "text": "Six seven eight nine"
        }
    ]

    chunks = chunk_pages(pages, chunk_size=3, overlap=1)

    assert len(chunks) == 4

    assert [chunk["page"] for chunk in chunks] == [1, 1, 3, 3]

    assert [chunk["chunk_index"] for chunk in chunks] == [1, 2, 1, 2]

    chunk_ids = [chunk["chunk_id"] for chunk in chunks]

    assert len(chunk_ids) == len(set(chunk_ids))


def test_chunk_empty_pages():
    assert chunk_pages([]) == []


def test_chunk_pages_invalid_parameters():
    with pytest.raises(ValueError):
        chunk_pages([], chunk_size=10, overlap=10)