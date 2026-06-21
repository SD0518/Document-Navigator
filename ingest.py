# Document ingestion module
# Handles PDF loading and processing
import os
import sys
import argparse

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

def load_pdfs(pdf_directory):
    """Load PDF documents from directory"""

    documents = []

    for file in os.listdir(pdf_directory):

        if file.endswith(".pdf"):

            pdf_path = os.path.join(pdf_directory, file)

            loader = PyPDFLoader(pdf_path)

            pages = loader.load()

            

            

            for page in pages:
                 page.metadata["source"] = file

            documents.extend(pages)

    return documents

def process_documents(documents, chunk_size=500, chunk_overlap=100):
    """
    Process and chunk documents.
    
    Args:
        documents: List of documents to process
        chunk_size: Size of each text chunk (default: 500)
        chunk_overlap: Overlap between chunks (default: 100)
    
    Returns:
        List of chunked documents
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    chunks = text_splitter.split_documents(documents)

    # Add chunk IDs
    for idx, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = idx

    return chunks

if __name__ == "__main__":
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Ingest PDFs and create vector database")
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="Size of each text chunk (default: 500)"
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=100,
        help="Overlap between chunks (default: 100)"
    )
    args = parser.parse_args()

    pdf_directory = "data/pdfs"

    print("Loading PDFs...")

    documents = load_pdfs(pdf_directory)

    print(f"Loaded {len(documents)} pages")

    print("Processing documents...")

    chunks = process_documents(documents, chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)

    print(f"Created {len(chunks)} chunks with chunk_size={args.chunk_size}, chunk_overlap={args.chunk_overlap}")

    print("Creating embeddings...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("Creating FAISS vector store...")

    vectorstore = FAISS.from_documents(chunks, embeddings)

    vectorstore.save_local("vectorstore")

    print("Vector store saved successfully!")
