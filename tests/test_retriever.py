import numpy as np
import pytest

from unittest.mock import Mock

from src.retrieval.vector_store import VectorStore
from src.retrieval.retriever import Retriever


@pytest.fixture
def retriever():

    chunks = [
        {
            "chunk_id": "insurance.pdf_p1_c1",
            "filename": "insurance.pdf",
            "page": 1,
            "chunk_index": 1,
            "text": "Vehicle theft is covered."
        },
        {
            "chunk_id": "insurance.pdf_p2_c1",
            "filename": "insurance.pdf",
            "page": 2,
            "chunk_index": 1,
            "text": "Fire damage is covered."
        }
    ]

    embedder = Mock()

    embedder.embed_query.return_value = np.array(
        [[1, 0, 0]],
        dtype=np.float32
    )

    store = VectorStore(dimension=3)

    store.add_embeddings(
        np.array([
            [1, 0, 0],
            [0, 1, 0]
        ], dtype=np.float32)
    )

    return Retriever(embedder, store, chunks)


def test_retrieve_relevant_chunk(retriever):

    results = retriever.retrieve(
        "Is theft covered?",
        k=1
    )

    assert len(results) == 1
    assert results[0]["page"] == 1
    assert results[0]["text"] == "Vehicle theft is covered."
    assert np.isclose(results[0]["score"], 1.0)


def test_retrieve_top_k(retriever):

    results = retriever.retrieve("Insurance", k=2)

    assert len(results) == 2


def test_k_exceeds_available_chunks(retriever):

    results = retriever.retrieve("Insurance", k=10)

    assert len(results) == 2


def test_invalid_k(retriever):

    with pytest.raises(ValueError):
        retriever.retrieve("Insurance", k=0)


def test_original_chunks_not_modified(retriever):

    retriever.retrieve("Insurance", k=1)

    assert "score" not in retriever.chunks[0]