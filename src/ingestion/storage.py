import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def validate_json_extension(file_path: Path) -> None:
    """
    Validate that the file has a JSON extension.

    Raises:
        ValueError: If the file extension is unsupported.
    """
    if file_path.suffix.lower() != ".json":
        raise ValueError(f"Unsupported JSON file format: {file_path}")
    

def validate_chunks(chunks: list[dict]) -> None:
    """
    Validate the structure and metadata of document chunks.

    Args:
        chunks: List of document chunks.

    Raises:
        ValueError: If the chunk structure or metadata is invalid.
    """

    if not isinstance(chunks, list):
        raise ValueError("Chunks must be a list.")

    required_fields = {
        "chunk_id",
        "filename",
        "page",
        "chunk_index",
        "text"
    }

    for index, chunk in enumerate(chunks):

        if not isinstance(chunk, dict):
            raise ValueError(f"Chunk at index {index} must be a dictionary.")

        missing_fields = required_fields - chunk.keys()

        if missing_fields:
            raise ValueError(
                f"Chunk at index {index} has missing fields: {missing_fields}"
            )

        for field in ("chunk_id", "filename", "text"):
            if not isinstance(chunk[field], str) or not chunk[field].strip():
                raise ValueError(
                    f"Invalid {field} at chunk index {index}."
                )

        for field in ("page", "chunk_index"):
            if type(chunk[field]) is not int or chunk[field] <= 0:
                raise ValueError(
                    f"{field} must be a positive integer at chunk index {index}."
                )


def save_chunks(chunks: list[dict], file_path: str | Path) -> None:
    """
    Serialize validated document chunks to a JSON file.

    Args:
        chunks: List of document chunks with source metadata.
        file_path: Destination JSON file path.
    """
    validate_chunks(chunks)

    file_path = Path(file_path)

    if file_path.is_dir():
        raise IsADirectoryError(f"Path is a directory: {file_path}")
    
    validate_json_extension(file_path)

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file: 
        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=4
        )

    logger.info(
        "Successfully saved %s chunks to %s",
        len(chunks),
        file_path
    )



def load_chunks(file_path: str | Path) -> list[dict]:
    """
    Load and validate document chunks from a JSON file.

    Args:
        file_path: Path to the JSON file.

    Returns:
        List of validated document chunks.

    Raises:
        FileNotFoundError: If the file does not exist.
        IsADirectoryError: If the path is a directory.
        ValueError: If the file format, JSON content or
            chunk structure is invalid.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File does not exist: {file_path}")

    if file_path.is_dir():
        raise IsADirectoryError(f"Path is a directory: {file_path}")
    
    validate_json_extension(file_path)

    try:
        with file_path.open("r", encoding="utf-8") as file:
            chunks = json.load(file)

    except json.JSONDecodeError as e:
        logger.error("Invalid JSON file: %s", file_path)

        raise ValueError(f"Invalid JSON file: {file_path}") from e

    validate_chunks(chunks)

    logger.info(
        "Successfully loaded %s chunks from %s", 
        len(chunks),
        file_path
    )

    return chunks