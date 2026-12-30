
import re
import logging

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """
    Clean and normalize extracted document text
    while preserving meaningful content.

    Args:
        text: Raw text extracted from a document.

    Returns:
        Cleaned and normalized text.
    """
    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Normalize repeated spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove surrounding whitespace from each line
    lines = [line.strip() for line in text.splitlines()]
    text = "\n".join(lines)

    # Remove repeated blank lines
    text = re.sub(r"\n{2,}", "\n", text)

     # Remove surrounding whitespace
    text = text.strip()

    return text

def preprocess_pages(pages: list[dict]) -> list[dict]:
    """
    Clean extracted PDF pages and remove empty pages
    while preserving their metadata.

    Args:
        pages: List of extracted PDF page records.

    Returns:
        List of cleaned, non-empty page records.
    """
    processed_pages = []

    logger.info("Starting the page cleaning of %s pages", len(pages))

    for page in pages:

        cleaned_text = clean_text(page["text"])

        if not cleaned_text:
            logger.warning(
                "Skipping empty page %s from %s", 
                page["page"], 
                page["filename"]
            )
            continue

        cleaned_page = page.copy()
        cleaned_page["text"] = cleaned_text
        processed_pages.append(cleaned_page)

    logger.info(
        "Successfully processed %s out of %s pages.",
        len(processed_pages),
        len(pages)
    )
    return processed_pages