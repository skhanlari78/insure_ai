from src.retrieval.embedder import Embedder
from src.retrieval.vector_store import VectorStore


class Retriever:
    """
    Retrieve relevant document chunks using semantic search.
    """

    def __init__(
        self,
        embedder: Embedder,
        vector_store: VectorStore,
        chunks: list[dict]
    ) -> None:

        self.embedder = embedder
        self.vector_store = vector_store
        self.chunks = chunks

        if vector_store.index.ntotal != len(chunks):
            raise ValueError(
                "Number of indexed vectors must match number of chunks."
            )

    def retrieve(
        self,
        question: str,
        k: int = 3
    ) -> list[dict]:

        if type(k) is not int or k <= 0:
            raise ValueError("k must be a positive integer.")

        if not self.chunks:
            return []

        k = min(k, len(self.chunks))

        query_embedding = self.embedder.embed_query(question)

        scores, indices = self.vector_store.search(
            query_embedding,
            k
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            chunk = self.chunks[index].copy()

            chunk["score"] = float(score)

            results.append(chunk)

        return results