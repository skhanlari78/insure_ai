
import logging

logger = logging.getLogger(__name__)


def validate_chunk_parameters(chunk_size: int, overlap: int) -> None:
    """
    Validate chunk size and overlap parameters.

    Raises:
        ValueError: If chunk size or overlap is invalid.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0:
        raise ValueError("Overlap must be non-negative.")

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")


def chunk_text(text: str, chunk_size: int = 100, overlap: int = 20) -> list[str]:
    
    """
    Split text into overlapping word-based chunks.
    """
    validate_chunk_parameters(chunk_size, overlap)
    
    chunks = []
    words = text.split()
    step_size = chunk_size - overlap

    for start in range(0, len(words), step_size):

        chunk_words = words[start:start + chunk_size]
        chunks.append(" ".join(chunk_words))

        if start + chunk_size >=len(words):
            break

    return chunks


def chunk_pages(pages: list[dict], chunk_size: int = 100, overlap: int = 20) -> list[dict]:
    """
    Split document pages into overlapping chunks
    while preserving source metadata.

    Args:
        pages: List of preprocessed page records.
        chunk_size: Maximum number of words per chunk.
        overlap: Number of shared words between chunks.

    Returns:
        List of chunks with source metadata.
    """

    validate_chunk_parameters(chunk_size, overlap)

    all_chunks = []

    logger.info("Chunking is started.")
    for page in pages:

        filename = page["filename"]
        page_number = page["page"]
        text = page["text"]

        page_chunks = chunk_text(text, chunk_size, overlap)
        
        for chunk_index, chunk in enumerate(page_chunks, start=1):

            chunk_id = f"{filename}_p{page_number}_c{chunk_index}"

            chunk_dict = {
                "chunk_id" : chunk_id,
                "filename" : filename,
                "page" : page_number,
                "chunk_index" : chunk_index,
                "text" : chunk
            }

            all_chunks.append(chunk_dict)

    logger.info("Generated %s chunks.", len(all_chunks))
    return all_chunks
