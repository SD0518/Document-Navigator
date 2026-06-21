# Slider Integration - Quick Reference

## What Changed

### 3 Files Modified:

#### 1️⃣ `rag_pipeline.py`

- `retrieve_documents(query, k=5)` now accepts dynamic `k` parameter
- Passes `k` to `vectorstore.similarity_search_with_score(query, k=k)`

#### 2️⃣ `ingest.py`

- Added CLI arguments: `--chunk-size` and `--chunk-overlap`
- `process_documents()` accepts `chunk_size` and `chunk_overlap` parameters
- Supports: `python ingest.py --chunk-size 600 --chunk-overlap 80`

#### 3️⃣ `streamlit_app.py`

- `run_ingest_process()` now passes chunk parameters to ingest.py
- Sidebar detects chunk setting changes and shows rebuild button
- Query execution passes `top_k` to `retrieve_documents(question, k=top_k)`
- New rebuild handler processes chunk changes with progress feedback

---

## How Each Slider Works

### 🔵 Top-K Results (1-15)

```
Change slider → Immediate effect on next query
No rebuild needed
Retrieved chunks = exactly top_k chunks
```

### 🟡 Chunk Size (200-1000)

```
Change slider → Yellow warning appears
Must click "Rebuild" button
Entire vectorstore re-indexed with new chunk_size
Can take 1-5 minutes
```

### 🟠 Chunk Overlap (0-200)

```
Change slider → Yellow warning appears
Must click "Rebuild" button
Entire vectorstore re-indexed with new chunk_overlap
Can take 1-5 minutes
```

---

## Expected Behaviors

| Action             | Before         | After                                        |
| ------------------ | -------------- | -------------------------------------------- |
| Move Top-K slider  | Value changes  | Value changes + next query uses new k        |
| Move Chunk Size    | Value changes  | Yellow warning + rebuild button              |
| Move Chunk Overlap | Value changes  | Yellow warning + rebuild button              |
| Click Rebuild      | N/A            | Vectorstore rebuilds (status messages shown) |
| Upload PDFs        | N/A            | Uses current chunk settings                  |
| Refresh page       | Settings reset | Settings persist (session state)             |

---

## Session State Tracking

```python
st.session_state.top_k              # 1-15 (applied immediately)
st.session_state.chunk_size         # 200-1000 (requires rebuild)
st.session_state.chunk_overlap      # 0-200 (requires rebuild)
st.session_state.chunk_settings_changed  # True if rebuild needed
st.session_state.rebuilding         # Triggers rebuild process
```

---

## Testing Quick Start

1. **Test Top-K:**

   - Set to 3 → Ask query → Check retrieval trace shows 3 rows ✓

2. **Test Chunk Size:**

   - Change to 600 → Click rebuild → Wait → Success ✓

3. **Test Chunk Overlap:**

   - Change to 75 → Click rebuild → Wait → Success ✓

4. **Test Upload:**
   - Set custom settings → Upload PDF → Auto-rebuild with new settings ✓

---

## Command Line Usage

```bash
# Default settings (500, 100)
python ingest.py

# Custom settings
python ingest.py --chunk-size 600 --chunk-overlap 80

# Max settings
python ingest.py --chunk-size 1000 --chunk-overlap 200

# Min settings
python ingest.py --chunk-size 200 --chunk-overlap 0
```

---

## UI User Experience

### Top-K Change

```
User: Moves slider to 8
UI: "Top-K Results: 8"
User: Asks question
System: Retrieves 8 chunks
UI: Metrics shows 8 documents
```

### Chunk Settings Change

```
User: Moves Chunk Size slider to 600
UI: ⚠️ Yellow warning "Chunk settings changed"
UI: "🔄 Rebuild Vector Database" button appears
User: Clicks rebuild
UI: 🔄 "Rebuilding vector database..."
UI: ⏳ Spinner "Processing documents..."
UI: ✨ "Vector database rebuilt successfully!"
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────┐
│               STREAMLIT UI                               │
│  ┌────────────────────────────────────────────────────┐  │
│  │ Top-K Results (1-15)                               │  │
│  │ Chunk Size (200-1000)                              │  │
│  │ Chunk Overlap (0-200)                              │  │
│  └────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                 │
        ↓                ↓                 ↓
    ┌────────────┐  ┌──────────────────┐  ┌──────────────────┐
    │  Top-K     │  │  Chunk Size      │  │  Chunk Overlap   │
    │ (Immediate)│  │  (Rebuild)       │  │  (Rebuild)       │
    └────┬───────┘  └────┬─────────────┘  └────┬─────────────┘
         │               │                     │
         ↓               ↓                     ↓
    ┌─────────────────────────────────────────────────────┐
    │         streamlit_app.py                             │
    │  ┌─────────────────────────────────────────────────┐│
    │  │ retrieve_documents(q, k=top_k)                  ││
    │  │ run_ingest_process(chunk_sz, chunk_ovlp)        ││
    │  └─────────────────────────────────────────────────┘│
    └─────────────────────────────────────────────────────┘
         │                          │
         ↓                          ↓
    ┌────────────┐           ┌──────────────┐
    │ rag_        │           │ ingest.py    │
    │ pipeline.py │           │              │
    │ retrieve    │           │ --chunk-size │
    │ _documents()│           │ --chunk-     │
    │ k=top_k     │           │ overlap      │
    └────┬───────┘           └──────┬───────┘
         │                          │
         ↓                          ↓
    ┌────────────────┐      ┌──────────────────┐
    │ FAISS Search   │      │ RecursiveCharacter│
    │ k=top_k        │      │ TextSplitter     │
    │                │      │ chunk_size       │
    │ Returns List   │      │ chunk_overlap    │
    │ [Doc, score]   │      │                  │
    └────┬───────────┘      │ FAISS.save_local()
         │                  └──────┬───────────┘
         ↓                         │
    ┌─────────────────────────┐   │
    │ Display Results         │   │
    │ - Metrics cards         │   │
    │ - Retrieval trace       │   │
    │ - Retrieved chunks      │   │
    │ - Citations             │   │
    └─────────────────────────┘   │
                                  ↓
                            ┌──────────────────┐
                            │ reload_vectorstore│
                            │ Restart pipeline │
                            └──────────────────┘
```

---

## Key Implementation Points

1. **Top-K is stateless** - No rebuild, just change the k value
2. **Chunk settings are stateful** - Require full vectorstore rebuild
3. **Session state persists** - Settings survive page refreshes
4. **All existing features work** - Citations, confidence, traces, metrics
5. **PDF uploads respect settings** - Uses current chunk settings

---

## Verify Installation

Run this to verify everything works:

```bash
# Check rag_pipeline.py has k parameter
grep "def retrieve_documents" rag_pipeline.py

# Check ingest.py has argparse
grep "argparse" ingest.py

# Check streamlit_app.py passes top_k
grep "retrieve_documents(question, k=" streamlit_app.py

# Expected: All three commands should find matches
```

---

## Performance Tips

| Setting           | Performance         | Quality                               |
| ----------------- | ------------------- | ------------------------------------- |
| Chunk Size 200    | Slow (many chunks)  | High (small granularity)              |
| Chunk Size 500    | Balanced            | Balanced                              |
| Chunk Size 1000   | Fast (fewer chunks) | Lower (large chunks may miss details) |
| Chunk Overlap 0   | Faster              | May miss context                      |
| Chunk Overlap 100 | Balanced            | Balanced                              |
| Chunk Overlap 200 | Slower              | Better context continuity             |
| Top-K 1           | Fastest             | Risky (single chunk)                  |
| Top-K 5           | Balanced            | Balanced                              |
| Top-K 15          | Slower search       | More comprehensive                    |

---

## Recommended Settings

### For Speed:

```
Chunk Size: 700
Chunk Overlap: 50
Top-K: 3
```

### For Quality:

```
Chunk Size: 400
Chunk Overlap: 100
Top-K: 8
```

### Balanced (Default):

```
Chunk Size: 500
Chunk Overlap: 100
Top-K: 5
```
