# Document Navigator - RAG System

A Retrieval-Augmented Generation (RAG) system for document-based question answering.

## Project Structure

- **data/pdfs/**: PDF documents for ingestion
- **vectorstore/**: Vector store for document embeddings
- **evaluation/**: Evaluation metrics and reports
- **ingest.py**: Document ingestion and processing
- **rag_pipeline.py**: RAG pipeline implementation
- **app.py**: Application interface
- **evaluate.py**: Evaluation utilities
- **requirements.txt**: Project dependencies
- **.env**: Environment configuration

## Installation

```bash
pip install -r requirements.txt
```

## Usage

1. Add PDF documents to `data/pdfs/`
2. Run ingestion: `python ingest.py`
3. Start the application: `python app.py`
4. Evaluate performance: `python evaluate.py`

## Configuration

Create a `.env` file with your API keys and configuration:

```
OPENAI_API_KEY=your_key_here
```
