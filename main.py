
import logging
from src.ingestion.pdf_loader import load_pdf
from src.ingestion.preprocessor import preprocess_pages
from src.ingestion.chunker import chunk_pages
from src.ingestion.storage import save_chunks, load_chunks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    #2026-12-29 19:25:01 | WARNING | src.ingestion.pdf_loader | Page 15 contains no text
)




def main():

    pages = load_pdf("data/raw/groupama_auto.pdf")
    processed_pages = preprocess_pages(pages)

    chunks = chunk_pages(processed_pages, chunk_size=100, overlap=20)

    output_path = "data/processed/groupama_auto_chunks.json"

    save_chunks(chunks, output_path)

    loaded_chunks = load_chunks(output_path)

    print("Original pages:", len(pages))
    print("Processed pages:", len(processed_pages))
    print("Removed pages:", len(pages) - len(processed_pages))

    print("Original chunks:", len(chunks))
    print("Loaded chunks:", len(loaded_chunks))
    print("Data identical:", chunks == loaded_chunks)

    if chunks:
        print("\nFirst chunk:", chunks[0])
        print("First chunk word count:", len(chunks[0]["text"].split()))


if __name__ == "__main__":
    main()