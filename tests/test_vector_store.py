import numpy as np

from src.retrieval.vector_store import VectorStore


def test_create_vector_store():

    store = VectorStore(dimension=3)

    assert store.dimension == 3
    assert store.index.ntotal == 0


def test_add_embeddings():

    store = VectorStore(dimension=3)

    embeddings = np.array([
        [1, 0, 0],
        [0, 1, 0]
    ], dtype=np.float32)

    store.add_embeddings(embeddings)

    assert store.index.ntotal == 2


def test_similarity_search():

    store = VectorStore(dimension=3)

    embeddings = np.array([
        [1, 0, 0],
        [0, 1, 0],
        [0, 0, 1]
    ], dtype=np.float32)

    store.add_embeddings(embeddings)

    query = np.array([
        [1, 0, 0]
    ], dtype=np.float32)

    scores, indices = store.search(query, k=1)

    assert indices[0][0] == 0
    assert np.isclose(scores[0][0], 1.0)


def test_save_and_load_index(tmp_path):

    store = VectorStore(dimension=3)

    embeddings = np.array([
        [1, 0, 0],
        [0, 1, 0]
    ], dtype=np.float32)

    store.add_embeddings(embeddings)

    file_path = tmp_path / "test.index"

    store.save(file_path)

    loaded_store = VectorStore.load(file_path)

    assert file_path.exists()
    assert loaded_store.dimension == 3
    assert loaded_store.index.ntotal == 2

    query = np.array([[1, 0, 0]], dtype=np.float32)

    original_scores, original_indices = store.search(query, k=2)

    loaded_scores, loaded_indices = loaded_store.search(query, k=2)

    assert np.allclose(original_scores, loaded_scores)
    assert np.array_equal(original_indices, loaded_indices)