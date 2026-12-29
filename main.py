
import logging
from src.ingestion.pdf_loader import load_pdf

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    #2026-12-29 19:25:01 | WARNING | src.ingestion.pdf_loader | Page 15 contains no text
)




def main():

    pages = load_pdf("data/raw/groupama_auto.pdf")

    print("Total pages:", len(pages))
    print("Filename:", pages[0]["filename"])
    print("Page:", pages[0]["page"])
    print("Text:", pages[0]["text"])




if __name__ == "__main__":
    main()