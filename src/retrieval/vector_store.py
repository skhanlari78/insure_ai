import logging
import faiss
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Manage document embeddings using a FAISS vector index.
    """

    def __init__(self, dimension: int) -> None:

        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)

    def add_embeddings(self, embeddings: np.ndarray) -> None:

        embeddings = np.ascontiguousarray(
            embeddings,
            dtype=np.float32
        )

        self.index.add(embeddings)

        logger.info(
                "Total indexed vectors: %s",
                self.index.ntotal
        )

    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 3
    ) -> tuple[np.ndarray, np.ndarray]:

        query_embedding = np.ascontiguousarray(
            query_embedding,
            dtype=np.float32
        )

        scores, indices = self.index.search(
            query_embedding,
            k
        )

        return scores, indices

    def save(self, file_path: str | Path) -> None:

        file_path = Path(file_path)

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(self.index, str(file_path))

        logger.info("FAISS index saved to %s", file_path)

    @classmethod
    def load(cls, file_path: str | Path) -> "VectorStore":

        index = faiss.read_index(str(file_path))

        vector_store = cls(index.d)

        vector_store.index = index

        return vector_store