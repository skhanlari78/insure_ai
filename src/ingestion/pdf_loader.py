import logging
import pymupdf
from pathlib import Path

logger = logging.getLogger(__name__) #__name__ identifies the current Python module.

def validate_file(file_path: Path) -> None:
    """
    Validate the existence, type and extension of a PDF file.

    Args:
        file_path: Path to the document.

    Raises:
        FileNotFoundError: If the file does not exist.
        IsADirectoryError: If the path is a directory.
        ValueError: If the file type or extension is invalid.
    """

    if not file_path.exists():
        raise FileNotFoundError(f"File does not exist: {file_path}")

    if file_path.is_dir():
        raise IsADirectoryError(f"Path is a directory: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Path is not a regular file: {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError(f"Unsupported file format: {file_path}")


def load_pdf(file_path: str | Path) -> list[dict]:

    """
    Extract text and page-level metadata from a PDF.

    Args:
        file_path: Path to the PDF document.

    Returns:
        A list of dictionaries containing filename,
        page number and extracted text.

    Raises:
    FileNotFoundError: If the file does not exist.
    IsADirectoryError: If the path is a directory.
    ValueError: If the document is invalid, empty,
        password-protected or has an unsupported format.

    """

    file_path = Path(file_path)
    validate_file(file_path)
    pages = []

    try:
        logger.info("Starting PDF extraction %s", file_path)
        with pymupdf.open(file_path) as doc:

            if not doc.is_pdf:
                raise ValueError(f"Not a valid PDF: {file_path}")
            
            if doc.needs_pass:
                raise ValueError(f"Password-protected PDF: {file_path}")

            if doc.page_count == 0:
                raise ValueError(f"PDF contains no pages: {file_path}")
            
            # page_number: physical pdf page number
            # page: represents the PyMuPDF page object
            # start=1: starts counting from 1
            for page_number, page in enumerate(doc, start=1):
                logger.debug("Page number %s", page_number)

                text = page.get_text()
                if not text.strip(): # strip() removes whitespace from the beginning and end of a string
                    logger.warning("Page %s contains no extractable text", page_number)

                doc_dict = {
                    "filename" : file_path.name,
                    "page" : page_number,
                    "text" : text
                }

                pages.append(doc_dict)

    except pymupdf.FileDataError as e:
        logger.error("Invalid PDF document: %s", file_path.name)
        raise ValueError(f"Invalid PDF document: {file_path}") from e

    logger.info(
        "Successfully extracted %s pages from %s",
        len(pages),
        file_path.name
    )

    return pages