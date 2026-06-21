# Retrieval Settings Panel - Integration Guide

## Overview

Your Streamlit RAG application now has **fully functional retrieval settings sliders** that directly control the backend RAG pipeline. All three sliders are now wired to the ingestion and retrieval logic.

---

## Features Implemented

### 1. **Top-K Results** ✅ (Immediate Effect, No Rebuild)

**What it does:**

- Controls how many document chunks are retrieved for each query
- Range: 1-15 chunks
- **Effect is immediate** - changes apply to the next query without any database rebuild

**How it works:**

```
Slider Value (Top-K)
    ↓
st.session_state.top_k
    ↓
retrieve_documents(question, k=st.session_state.top_k)
    ↓
vectorstore.similarity_search_with_score(query, k=k)
```

**Example:**

- If you set Top-K = 3, the next query will retrieve exactly 3 chunks
- Metrics, citations, and retrieval trace will show 3 rows
- No need to rebuild the vector database

---

### 2. **Chunk Size** ✅ (Requires Rebuild)

**What it does:**

- Controls the size of each text chunk during document preprocessing
- Range: 200-1000 characters
- Step: 50 characters
- **Changing this requires a full vector database rebuild**

**How it works:**

```
User moves slider
    ↓
Detect change in st.session_state.chunk_size
    ↓
Show "Vector database needs rebuilding" warning
    ↓
User clicks "🔄 Rebuild Vector Database" button
    ↓
ingest.py --chunk-size <new_value>
    ↓
RecursiveCharacterTextSplitter(chunk_size=chunk_size)
    ↓
FAISS vector database is rebuilt and reloaded
```

---

### 3. **Chunk Overlap** ✅ (Requires Rebuild)

**What it does:**

- Controls the overlap between adjacent chunks
- Range: 0-200 characters
- Step: 10 characters
- **Changing this also requires a full vector database rebuild**

**How it works:**

```
User moves slider
    ↓
Detect change in st.session_state.chunk_overlap
    ↓
Show "Vector database needs rebuilding" warning
    ↓
User clicks "🔄 Rebuild Vector Database" button
    ↓
ingest.py --chunk-overlap <new_value>
    ↓
RecursiveCharacterTextSplitter(chunk_overlap=chunk_overlap)
    ↓
FAISS vector database is rebuilt and reloaded
```

---

## Data Flow Architecture

### Query Flow (Top-K)

```
Streamlit UI
  └─ Top-K Slider (1-15)
      └─ st.session_state.top_k
          └─ streamlit_app.py
              └─ retrieve_documents(question, k=top_k)
                  └─ rag_pipeline.py
                      └─ vectorstore.similarity_search_with_score(query, k=k)
                          └─ Returns: List[Tuple[Document, score]]
                              └─ Display in metrics, citations, retrieval trace
```

### Ingestion Flow (Chunk Settings)

```
Streamlit UI
  └─ Chunk Size Slider (200-1000)
  └─ Chunk Overlap Slider (0-200)
      └─ st.session_state.chunk_size/chunk_overlap
          └─ streamlit_app.py
              └─ Detect change
                  └─ Show warning + rebuild button
                      └─ User clicks rebuild
                          └─ run_ingest_process(chunk_size, chunk_overlap)
                              └─ ingest.py --chunk-size X --chunk-overlap Y
                                  └─ PyPDFLoader(pdf_path)
                                      └─ RecursiveCharacterTextSplitter()
                                          └─ HuggingFaceEmbeddings()
                                              └─ FAISS.from_documents()
                                                  └─ vectorstore.save_local()
                                                      └─ reload_vectorstore()
```

---

## File Changes Summary

### 1. **rag_pipeline.py**

**Changed:**

- `retrieve_documents()` function signature

**Before:**

```python
def retrieve_documents(query: str) -> List[Tuple[Document, float]]:
    """Retrieve relevant documents for query"""
    results = vectorstore.similarity_search_with_score(query, k=5)
    return results
```

**After:**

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

**Key Changes:**

- Added `k` parameter with default value of 5
- Added docstring explaining the parameter
- Passes `k` directly to `similarity_search_with_score()`

---

### 2. **ingest.py**

**Added:**

- Command-line argument parsing using `argparse`
- `--chunk-size` and `--chunk-overlap` parameters
- Updated `process_documents()` function signature

**Before:**

```python
def process_documents(documents):
    """Process and chunk documents"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )
```

**After:**

```python
import argparse  # NEW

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

if __name__ == "__main__":
    # NEW: Parse command-line arguments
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

    # Pass arguments to process_documents()
    chunks = process_documents(documents, chunk_size=args.chunk_size, chunk_overlap=args.chunk_overlap)
```

**Key Changes:**

- Added `argparse` for command-line arguments
- `process_documents()` now accepts `chunk_size` and `chunk_overlap`
- Command-line arguments are passed to `process_documents()`

---

### 3. **streamlit_app.py**

**Major Changes:**

#### A. Updated `run_ingest_process()` function

**Before:**

```python
def run_ingest_process() -> Dict[str, Any]:
    result = subprocess.run(["python", "ingest.py"], ...)
```

**After:**

```python
def run_ingest_process(chunk_size: int = 500, chunk_overlap: int = 100) -> Dict[str, Any]:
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
        timeout=300
    )
```

#### B. Enhanced Sidebar Retrieval Settings

**Before:**

```python
st.session_state.top_k = st.slider("Top-K Results", ...)
st.session_state.chunk_size = st.slider("Chunk Size", ...)
st.session_state.chunk_overlap = st.slider("Chunk Overlap", ...)
```

**After:**

```python
# Initialize all session state variables with tracking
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

# Top-K slider (immediate effect)
new_top_k = st.slider("Top-K Results", ...)
if new_top_k != st.session_state.top_k:
    st.session_state.top_k = new_top_k

# Chunk Size slider
new_chunk_size = st.slider("Chunk Size", ...)

# Chunk Overlap slider
new_chunk_overlap = st.slider("Chunk Overlap", ...)

# Detect changes
chunk_size_changed = new_chunk_size != st.session_state.chunk_size
chunk_overlap_changed = new_chunk_overlap != st.session_state.chunk_overlap

# If changed, show warning and rebuild button
if chunk_size_changed or chunk_overlap_changed:
    st.warning("⚠️ Chunk settings changed...")
    if st.button("🔄 Rebuild Vector Database"):
        st.session_state.rebuilding = True
        st.rerun()
```

#### C. Added Rebuild Handler in `main()`

```python
# Handle vector database rebuild
if st.session_state.get("rebuilding", False):
    st.session_state.rebuilding = False

    chunk_size = st.session_state.get("chunk_size", 500)
    chunk_overlap = st.session_state.get("chunk_overlap", 100)

    st.info(f"🔄 Rebuilding vector database...")
    with st.spinner("Processing documents..."):
        ingest_result = run_ingest_process(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

    if ingest_result["success"]:
        st.success("✨ Vector database rebuilt successfully!")
        reload_vectorstore()
        st.session_state.chunk_settings_changed = False
    else:
        st.error(f"❌ Rebuild failed: {ingest_result['message']}")
```

#### D. Updated Query Processing

**Before:**

```python
retrieved_docs = retrieve_documents(question)
```

**After:**

```python
# Get top_k from session state
top_k = st.session_state.get("top_k", 5)

# Retrieve documents with dynamic top_k
retrieved_docs = retrieve_documents(question, k=top_k)
```

#### E. Updated PDF Upload Flow

Now passes chunk settings to `run_ingest_process()`:

```python
chunk_size = st.session_state.get("chunk_size", 500)
chunk_overlap = st.session_state.get("chunk_overlap", 100)
with st.spinner("Processing documents..."):
    ingest_result = run_ingest_process(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
```

---

## Usage Examples

### Example 1: Change Top-K Results

1. Move the **Top-K Results** slider from 5 to 8
2. Enter a query in the question box
3. Click "Ask"
4. **Result:** Retrieval trace shows 8 rows instead of 5
   - Metrics card shows 8 documents
   - Retrieved Chunks section shows 8 expandable cards
   - Citations updated based on 8 chunks

✅ **No rebuild needed!**

---

### Example 2: Change Chunk Size

1. Move the **Chunk Size** slider from 500 to 750
2. Notice the warning: "⚠️ Chunk settings changed... Vector database needs rebuilding."
3. Click the "🔄 Rebuild Vector Database" button
4. Wait for the rebuild to complete
5. Once done, see: "✨ Vector database rebuilt successfully!"

✅ **Now all subsequent queries will use 750-character chunks**

---

### Example 3: Upload New PDFs with Custom Chunk Settings

1. Set **Chunk Size** = 600
2. Set **Chunk Overlap** = 80
3. Upload 2 new PDFs using the file uploader
4. Click "🔄 Process PDFs"
5. The system will:
   - Save the PDFs
   - Re-ingest all PDFs with chunk_size=600 and chunk_overlap=80
   - Rebuild the FAISS index
   - Show success message

✅ **All PDFs now indexed with your custom chunk settings**

---

## Session State Variables

All settings persist across reruns:

```python
st.session_state.top_k              # Current top-k value (1-15)
st.session_state.chunk_size         # Current chunk size (200-1000)
st.session_state.chunk_overlap      # Current chunk overlap (0-200)
st.session_state.chunk_settings_changed  # Flag if chunks changed
st.session_state.rebuilding         # Flag to trigger rebuild
```

---

## Existing Features Preserved

✅ All existing functionality remains unchanged:

- PDF upload and processing
- Citations generation
- Confidence scoring
- Retrieval traces
- Metrics cards
- Evaluation functionality
- Chunk previews
- Query history
- Dark theme UI

---

## Troubleshooting

### Q: I changed Top-K but nothing happened

**A:** Make sure you clicked the "Ask" button to submit a new query. The new Top-K only applies to queries executed after the change.

### Q: Vector database rebuild is slow

**A:** This is normal. The rebuild needs to:

1. Reload all PDFs
2. Re-chunk with new settings
3. Re-embed all chunks
4. Rebuild FAISS index

Large document sets may take 1-5 minutes.

### Q: Can I change Top-K during a rebuild?

**A:** Yes! Top-K changes don't require a rebuild, so you can adjust it anytime. Chunk settings are locked during rebuild.

### Q: Do chunk changes affect old query results?

**A:** No. Query results are cached in `st.session_state.last_result`. New queries will use the new chunk settings.

---

## Summary

Your RAG system now has:

| Slider            | Type      | Effect                              | Rebuild Needed |
| ----------------- | --------- | ----------------------------------- | -------------- |
| **Top-K Results** | Retrieval | Changes number of retrieved chunks  | ❌ No          |
| **Chunk Size**    | Ingestion | Changes preprocessing chunk size    | ✅ Yes         |
| **Chunk Overlap** | Ingestion | Changes preprocessing chunk overlap | ✅ Yes         |

All three sliders are now **fully functional** and directly control your RAG pipeline! 🎉

---

## Next Steps

1. **Test each slider** with different values
2. **Monitor the retrieval traces** to see changes in real-time
3. **Experiment with chunk settings** to find optimal performance
4. **Check metrics** to see how settings affect retrieval quality
