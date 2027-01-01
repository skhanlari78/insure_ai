# InsureAI

An AI-powered insurance document assistant
based on Retrieval-Augmented Generation (RAG).

## Project Objective

Enable users to ask questions about Italian
insurance policies and receive grounded answers
with source citations.

## Planned Technologies

- Python
- Sentence Transformers
- FAISS
- Azure OpenAI
- FastAPI
- Streamlit
- Power BI
- Docker

## Project Status

Under development.

## Implemented Features

### PDF Document Ingestion

- PDF text extraction using PyMuPDF
- Page-level metadata preservation
- File format and integrity validation
- Password-protected document detection
- Exception handling and application logging
- Automated testing with Pytest

## Run Tests

python -m pytest -v

## Document Preprocessing and Chunking

The document processing pipeline prepares insurance policy
documents for semantic retrieval and RAG.

### Features

- PDF text extraction with page-level metadata
- Whitespace and line-ending normalization
- Empty page detection and removal
- Configurable word-based chunking with overlap
- Preservation of source document and page metadata
- Deterministic chunk identifiers
- JSON serialization and deserialization
- Data structure validation and exception handling
- UTF-8 support for multilingual insurance documents
- Structured application logging

### Data Processing Pipeline

PDF Documents → Text Extraction → Preprocessing →
Chunking → JSON Storage

### Chunk Configuration

| Parameter | Default Value |
|---|---|
| Chunk size | 100 words |
| Overlap | 20 words |
| Storage format | JSON |

### Pipeline Validation Results

The pipeline was validated using an Italian motor insurance PDF.

| Metric | Result |
|---|---:|
| Original pages | 83 |
| Processed pages | 81 |
| Removed pages | 2 |
| Generated chunks | 508 |
| Serialization round-trip | Passed |

## Testing

The project uses pytest for automated testing.

| Module | Passed Tests |
|---|---:|
| PDF ingestion | 8 |
| Text preprocessing | 10 |
| Text chunking | 18 |
| JSON storage | 38 |
| Total | 74 |

Run the complete test suite:

```bash
python -m pytest -v
```

All 74 automated tests passed.

## Semantic Search and Vector Retrieval

InsureAI implements multilingual semantic document retrieval
using pretrained transformer embeddings and FAISS.

### Features

- Multilingual sentence embeddings
- CPU-based model inference
- Batch embedding generation
- L2 vector normalization
- Cosine similarity through inner product search
- FAISS vector indexing
- Top-k semantic retrieval
- Source metadata preservation
- Persistent vector index
- Cross-lingual English and Italian retrieval

### Embedding Configuration

| Parameter | Value |
|---|---|
| Model | paraphrase-multilingual-MiniLM-L12-v2 |
| Embedding dimension | 384 |
| Maximum sequence length | 128 tokens |
| Chunk size used | 50 words |
| Chunk overlap used | 10 words |
| Generated embeddings | 989 |
| Index type | FAISS IndexFlatIP |
| Similarity metric | Cosine similarity |

### Chunk Optimization

The initial configuration resulted in 88.58% of document
chunks exceeding the embedding model's token limit.

Reducing the chunk size from 100 to 50 words eliminated
token truncation for the evaluated insurance document.

### Current Limitations

- Retrieval relevance is not guaranteed for every query.
- Word-based chunking may exceed the token limit on other documents.
- The index must be rebuilt when documents or the embedding model change.

### Testing

The project currently contains 83 passing automated tests.

Run the test suite:

```bash
python -m pytest -v
```