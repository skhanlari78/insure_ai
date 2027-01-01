import logging
import numpy as np
from sentence_transformers import SentenceTransformer
from src.ingestion.storage import validate_chunks

logger = logging.getLogger(__name__)

default_model_name = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)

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

class Embedder:
    """
    Generate multilingual embeddings for document chunks
    and user queries.
    """

    def __init__(
        self,
        model_name: str = default_model_name, 
        device: str = "cpu"
    ) -> None:

        self.model_name = model_name
        self.device = device

        logger.info("Loading embedding model: %s", model_name)

        self.model = SentenceTransformer(
            model_name,
            device=device # Stores the computational device
        )

        self.dimension = self.model.get_embedding_dimension()

        logger.info(
            "Embedding model loaded. Dimension: %s",
            self.dimension
        )

        query = "Does my insurance cover theft?"
        embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

    def embed_documents(
            self,
            chunks: list[dict],
            batch_size: int = 16
    ) -> np.ndarray:

        """
        Generate normalized embeddings for document chunks.

        Args:
            chunks: List of document chunks.
            batch_size: Number of texts processed per batch.

        Returns:
            A two-dimensional NumPy embedding matrix.
        """
        validate_chunks(chunks)

        if not chunks:
            raise ValueError("Chunks must not be empty.")

        if type(batch_size) is not int or batch_size <= 0:
            raise ValueError("Batch size must be a positive integer.")
        
        texts = [chunk["text"] for chunk in chunks]
        logger.info("Encoding %s document chunks", len(texts))

        embeddings = self.model.encode(
            texts,
            batch_size=16,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=True
        )

        logger.info(
            "Generated embedding matrix with shape: %s",
            embeddings.shape
        )

        return embeddings


    def embed_query(self, query: str) -> np.ndarray:
        """
        Generate a normalized embedding for a user query.

        Args:
            query: User question.

        Returns:
            A two-dimensional NumPy array containing one embedding.
        """
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")
        
        embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        return embedding
