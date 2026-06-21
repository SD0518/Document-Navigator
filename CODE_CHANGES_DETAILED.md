# Exact Code Changes - Implementation Details

## File 1: rag_pipeline.py

### Location: Lines 34-41 (retrieve_documents function)

#### ❌ BEFORE

```python
def retrieve_documents(query: str) -> List[Tuple[Document, float]]:
    """Retrieve relevant documents for query"""
    results = vectorstore.similarity_search_with_score(query, k=5)
    return results
```

#### ✅ AFTER

```python
def retrieve_documents(query: str, k: int = 5) -> List[Tuple[Document, float]]:
    """
    Retrieve relevant documents for query.

    Args:
        query: The search query
        k: Number of top results to retrieve (default: 5)

    Returns:
        List of tuples containing (Document, similarity_score)
    """
    results = vectorstore.similarity_search_with_score(query, k=k)
    return results
```

#### Changes:

- ✅ Added `k: int = 5` parameter
- ✅ Updated docstring with parameter documentation
- ✅ Changed `k=5` to `k=k` in similarity_search_with_score call
- ✅ Default value is 5 (backward compatible)

---

## File 2: ingest.py

### Change 1: Add imports (Lines 1-5)

#### ❌ BEFORE

```python
import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
```

#### ✅ AFTER

```python
import os
import sys
import argparse

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
```

#### Changes:

- ✅ Added `import sys` (for potential use)
- ✅ Added `import argparse` (for CLI arguments)

---

### Change 2: Update process_documents function signature (Lines 37-40)

#### ❌ BEFORE

```python
def process_documents(documents):
    """Process and chunk documents"""

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )
```

#### ✅ AFTER

```python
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
```

#### Changes:

- ✅ Added `chunk_size=500` parameter
- ✅ Added `chunk_overlap=100` parameter
- ✅ Updated function docstring
- ✅ Use parameters instead of hardcoded values

---

### Change 3: Add argparse in **main** (Lines 60-85)

#### ❌ BEFORE

```python
if __name__ == "__main__":

    pdf_directory = "data/pdfs"

    print("Loading PDFs...")
```

#### ✅ AFTER

```python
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
```

#### Changes:

- ✅ Create ArgumentParser
- ✅ Add --chunk-size argument (int, default 500)
- ✅ Add --chunk-overlap argument (int, default 100)
- ✅ Parse arguments into args object

---

### Change 4: Pass arguments to process_documents (Line ~89)

#### ❌ BEFORE

```python
    chunks = process_documents(documents)

    print(f"Created {len(chunks)} chunks")
```

#### ✅ AFTER

```python
    chunks = process_documents(documents, chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)

    print(f"Created {len(chunks)} chunks with chunk_size={args.chunk_size}, chunk_overlap={args.chunk_overlap}")
```

#### Changes:

- ✅ Pass `chunk_size=args.chunk_size` to process_documents
- ✅ Pass `chunk_overlap=args.chunk_overlap` to process_documents
- ✅ Update print statement to show actual values used

---

## File 3: streamlit_app.py

### Change 1: Update run_ingest_process function signature (Lines ~360-385)

#### ❌ BEFORE

```python
def run_ingest_process() -> Dict[str, Any]:
    """
    Run the ingest.py script to process PDFs and rebuild the vectorstore.
    Returns the result of the ingestion process.
    """
    try:
        # Run ingest.py as subprocess
        result = subprocess.run(
            ["python", "ingest.py"],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
```

#### ✅ AFTER

```python
def run_ingest_process(chunk_size: int = 500, chunk_overlap: int = 100) -> Dict[str, Any]:
    """
    Run the ingest.py script to process PDFs and rebuild the vectorstore.

    Args:
        chunk_size: Size of each text chunk
        chunk_overlap: Overlap between chunks

    Returns:
        The result of the ingestion process.
    """
    try:
        # Run ingest.py as subprocess with chunk parameters
        result = subprocess.run(
            [
                "python",
                "ingest.py",
                "--chunk-size",
                str(chunk_size),
                "--chunk-overlap",
                str(chunk_overlap)
            ],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
```

#### Changes:

- ✅ Added `chunk_size: int = 500` parameter
- ✅ Added `chunk_overlap: int = 100` parameter
- ✅ Updated subprocess.run to include CLI arguments
- ✅ Convert values to strings for command-line

---

### Change 2: Expand Retrieval Settings in render_sidebar (Lines ~650-710)

#### ❌ BEFORE

```python
        # Retrieval Settings Section
        st.markdown(
            '<div class="sidebar-section">'
            '<div class="sidebar-title">⚙️ Retrieval Settings</div>',
            unsafe_allow_html=True
        )

        # Store settings in session state
        if "top_k" not in st.session_state:
            st.session_state.top_k = 5
        if "chunk_size" not in st.session_state:
            st.session_state.chunk_size = 500
        if "chunk_overlap" not in st.session_state:
            st.session_state.chunk_overlap = 50

        st.session_state.top_k = st.slider(
            "Top-K Results",
            min_value=1,
            max_value=15,
            value=st.session_state.top_k,
            help="Number of document chunks to retrieve"
        )

        st.session_state.chunk_size = st.slider(
            "Chunk Size",
            min_value=200,
            max_value=1000,
            value=st.session_state.chunk_size,
            step=50,
            help="Size of each text chunk"
        )

        st.session_state.chunk_overlap = st.slider(
            "Chunk Overlap",
            min_value=0,
            max_value=200,
            value=st.session_state.chunk_overlap,
            step=10,
            help="Overlap between chunks"
        )
        st.markdown('</div>', unsafe_allow_html=True)
```

#### ✅ AFTER

```python
        # Retrieval Settings Section
        st.markdown(
            '<div class="sidebar-section">'
            '<div class="sidebar-title">⚙️ Retrieval Settings</div>',
            unsafe_allow_html=True
        )

        # Store settings in session state
        if "top_k" not in st.session_state:
            st.session_state.top_k = 5
        if "chunk_size" not in st.session_state:
            st.session_state.chunk_size = 500
        if "chunk_overlap" not in st.session_state:
            st.session_state.chunk_overlap = 100
        if "previous_chunk_size" not in st.session_state:
            st.session_state.previous_chunk_size = 500
        if "previous_chunk_overlap" not in st.session_state:
            st.session_state.previous_chunk_overlap = 100
        if "chunk_settings_changed" not in st.session_state:
            st.session_state.chunk_settings_changed = False

        # Top-K slider (no rebuild needed, immediate effect on retrieval)
        new_top_k = st.slider(
            "Top-K Results",
            min_value=1,
            max_value=15,
            value=st.session_state.top_k,
            help="Number of document chunks to retrieve"
        )
        if new_top_k != st.session_state.top_k:
            st.session_state.top_k = new_top_k

        st.divider()

        # Chunk Size slider
        new_chunk_size = st.slider(
            "Chunk Size",
            min_value=200,
            max_value=1000,
            value=st.session_state.chunk_size,
            step=50,
            help="Size of each text chunk"
        )

        # Chunk Overlap slider
        new_chunk_overlap = st.slider(
            "Chunk Overlap",
            min_value=0,
            max_value=200,
            value=st.session_state.chunk_overlap,
            step=10,
            help="Overlap between chunks"
        )

        # Detect chunk setting changes
        chunk_size_changed = new_chunk_size != st.session_state.chunk_size
        chunk_overlap_changed = new_chunk_overlap != st.session_state.chunk_overlap

        # Update session state
        st.session_state.chunk_size = new_chunk_size
        st.session_state.chunk_overlap = new_chunk_overlap

        # Show rebuild button if chunks changed
        if chunk_size_changed or chunk_overlap_changed:
            st.session_state.chunk_settings_changed = True

            st.warning(
                f"⚠️ Chunk settings changed:\n\n"
                f"• Chunk Size: {new_chunk_size}\n"
                f"• Chunk Overlap: {new_chunk_overlap}\n\n"
                f"**Vector database needs rebuilding.**"
            )

            rebuild_button = st.button(
                "🔄 Rebuild Vector Database",
                use_container_width=True,
                type="primary",
                key="rebuild_vectorstore_button",
                help="Rebuild the vector database with new chunk settings"
            )

            if rebuild_button:
                st.session_state.rebuilding = True
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
```

#### Changes:

- ✅ Added 4 new session state initializers
- ✅ Changed top_k slider to read new_top_k
- ✅ Added divider between sliders
- ✅ Changed chunk_size slider to read new_chunk_size
- ✅ Changed chunk_overlap slider to read new_chunk_overlap
- ✅ Added change detection logic
- ✅ Added warning message when changes detected
- ✅ Added rebuild button with callback
- ✅ Fixed default chunk_overlap from 50 to 100

---

### Change 3: Add rebuild handler in main() (Lines ~1100-1145)

#### ❌ BEFORE

```python
def main():
    """Main application function."""

    # Initialize session state
    if "query_history" not in st.session_state:
        st.session_state.query_history = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "processing" not in st.session_state:
        st.session_state.processing = False

    # Render sidebar
    render_sidebar()

    # Handle PDF upload processing
    if st.session_state.processing:
        st.session_state.processing = False
        ...
```

#### ✅ AFTER

```python
def main():
    """Main application function."""

    # Initialize session state
    if "query_history" not in st.session_state:
        st.session_state.query_history = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "processing" not in st.session_state:
        st.session_state.processing = False
    if "rebuilding" not in st.session_state:
        st.session_state.rebuilding = False

    # Render sidebar
    render_sidebar()

    # Handle vector database rebuild
    if st.session_state.get("rebuilding", False):
        st.session_state.rebuilding = False

        chunk_size = st.session_state.get("chunk_size", 500)
        chunk_overlap = st.session_state.get("chunk_overlap", 100)

        # Create a container for rebuild feedback
        rebuild_container = st.container()

        with rebuild_container:
            # Step 1: Show settings
            st.info(
                f"🔄 Rebuilding vector database with new settings:\n\n"
                f"• Chunk Size: {chunk_size}\n"
                f"• Chunk Overlap: {chunk_overlap}"
            )

            # Step 2: Run ingestion
            with st.spinner("Processing documents..."):
                ingest_result = run_ingest_process(
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap
                )

            if ingest_result["success"]:
                st.success("✨ Vector database rebuilt successfully!")
                st.info(f"📊 {len([f for f in get_pdf_files()])} PDFs re-indexed with new chunk settings")

                # Reload vectorstore
                reload_vectorstore()

                # Mark that rebuild is complete
                st.session_state.chunk_settings_changed = False

            else:
                st.error(f"❌ Rebuild failed: {ingest_result['message']}")

            st.divider()

    # Handle PDF upload processing
    if st.session_state.processing:
        st.session_state.processing = False
        ...
```

#### Changes:

- ✅ Added "rebuilding" session state initializer
- ✅ Added entire rebuild handler block BEFORE PDF upload handler
- ✅ Show info with new chunk settings
- ✅ Call run_ingest_process with parameters
- ✅ Show success/error messages
- ✅ Reload vectorstore on success

---

### Change 4: Update PDF upload to use chunk settings (Lines ~1150-1165)

#### ❌ BEFORE

```python
                    # Step 2: Run ingestion
                    st.info("🔄 Rebuilding vector database...")
                    with st.spinner("Processing documents..."):
                        ingest_result = run_ingest_process()

                    if ingest_result["success"]:
                        # Step 3: Success
                        st.success(f"✨ {save_result['saved_count']} PDF(s) indexed successfully!")
```

#### ✅ AFTER

```python
                    # Step 2: Run ingestion with current chunk settings
                    st.info("🔄 Rebuilding vector database...")
                    chunk_size = st.session_state.get("chunk_size", 500)
                    chunk_overlap = st.session_state.get("chunk_overlap", 100)
                    with st.spinner("Processing documents..."):
                        ingest_result = run_ingest_process(
                            chunk_size=chunk_size,
                            chunk_overlap=chunk_overlap
                        )

                    if ingest_result["success"]:
                        # Step 3: Success
                        st.success(f"✨ {save_result['saved_count']} PDF(s) indexed successfully!")
```

#### Changes:

- ✅ Get current chunk_size from session state
- ✅ Get current chunk_overlap from session state
- ✅ Pass both to run_ingest_process

---

### Change 5: Update query execution to use dynamic top_k (Lines ~1180-1185)

#### ❌ BEFORE

```python
        with st.spinner("🔄 Retrieving and processing..."):
            try:
                # Retrieve documents
                retrieved_docs = retrieve_documents(question)

                # Process retrieved documents
                processed = process_retrieved_documents(retrieved_docs)
```

#### ✅ AFTER

```python
        with st.spinner("🔄 Retrieving and processing..."):
            try:
                # Get top_k from session state
                top_k = st.session_state.get("top_k", 5)

                # Retrieve documents with dynamic top_k
                retrieved_docs = retrieve_documents(question, k=top_k)

                # Process retrieved documents
                processed = process_retrieved_documents(retrieved_docs)
```

#### Changes:

- ✅ Get top_k from session state
- ✅ Pass k=top_k to retrieve_documents
- ✅ This makes Top-K slider actually control retrieval

---

## Summary of Changes

| File             | Changes                                                      | Type       |
| ---------------- | ------------------------------------------------------------ | ---------- |
| rag_pipeline.py  | Added k parameter to retrieve_documents                      | Core Logic |
| ingest.py        | Added argparse CLI arguments, updated process_documents      | Core Logic |
| streamlit_app.py | Added rebuild handler, detect chunk changes, pass parameters | UI Logic   |

**Total Lines Changed:** ~150
**Total New Code:** ~80 lines
**Backward Compatible:** ✅ Yes (all defaults provided)
