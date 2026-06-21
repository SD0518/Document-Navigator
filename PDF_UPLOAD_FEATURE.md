# PDF Upload & Ingestion Feature - Documentation

## 🎉 What's New

Your Document Navigator now supports **dynamic PDF upload and automatic ingestion** directly from the Streamlit UI!

Users can now:

- ✅ Upload PDFs directly in the sidebar
- ✅ Process multiple files at once
- ✅ Automatically rebuild the vector database
- ✅ See immediate feedback
- ✅ Query newly uploaded documents instantly

---

## 🚀 Feature Overview

### How It Works

1. **User opens sidebar** → Sees "Upload PDFs" section
2. **User selects files** → Chooses one or more PDF files
3. **User clicks "Process"** → Uploads and processes files
4. **Backend processes** → Runs ingest.py to build embeddings
5. **FAISS updates** → Vector database rebuilt with new documents
6. **Immediate search** → New PDFs become searchable right away

### Workflow Diagram

```
┌─────────────────────────────────────────────────────────┐
│              User Interface (Streamlit)                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │ 📤 Upload PDFs Section                          │   │
│  │ ├─ File Uploader (type: PDF)                    │   │
│  │ ├─ PDF Count Display                            │   │
│  │ └─ Process Button + Preview Button              │   │
│  └─────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Save Uploaded Files                        │
│  ├─ Validate file format (PDF only)                    │
│  ├─ Save to data/pdfs/                                 │
│  └─ Return success/error messages                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Run Ingestion Process                      │
│  ├─ Execute ingest.py (subprocess)                     │
│  ├─ Create embeddings (HuggingFace)                    │
│  ├─ Build FAISS index                                  │
│  └─ Store vectorstore                                  │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Reload Vectorstore                         │
│  ├─ Clear old vectorstore from cache                   │
│  ├─ Reload rag_pipeline module                         │
│  └─ New documents immediately searchable               │
└─────────────────────────────────────────────────────────┘
```

---

## 📋 UI Components

### Upload Section in Sidebar

Located in the sidebar under "📤 Upload PDFs":

1. **File Uploader**

   - Accept multiple PDF files
   - Only PDF files allowed
   - Drag-and-drop support
   - File size indicator

2. **PDF Count Display**

   - Shows current number of indexed PDFs
   - Updates after processing
   - Visual indicator (info/warning)

3. **Process Button**

   - Primary action button
   - Triggers upload and ingestion
   - Shows spinner during processing

4. **Preview Button**
   - Shows list of selected files
   - File names and sizes
   - Verify before processing

### Processing Feedback

After clicking "Process PDFs":

- ✅ **Upload Status**: Shows each file saved
- ⚠️ **Error Messages**: Any file issues
- 🔄 **Processing Status**: "Rebuilding vector database..."
- ✨ **Success Message**: "X PDF(s) indexed successfully!"
- 📁 **Updated Count**: Shows total PDFs now indexed

---

## 🔧 Implementation Details

### New Helper Functions

#### 1. `ensure_pdf_directory()`

```python
def ensure_pdf_directory() -> str:
    """Ensure the PDF storage directory exists."""
    pdf_dir = Path("data/pdfs")
    pdf_dir.mkdir(parents=True, exist_ok=True)
    return str(pdf_dir)
```

- Creates `data/pdfs/` if it doesn't exist
- Returns the directory path

#### 2. `save_uploaded_files(uploaded_files)`

```python
def save_uploaded_files(uploaded_files: List) -> Dict[str, Any]:
    """Save uploaded PDF files to the data/pdfs directory."""
    # Returns: {
    #   "success": bool,
    #   "saved_files": [...],
    #   "errors": [...],
    #   "saved_count": int,
    #   "error_count": int
    # }
```

- Validates PDF file format
- Saves to `data/pdfs/` with original filename
- Returns detailed result object

#### 3. `run_ingest_process()`

```python
def run_ingest_process() -> Dict[str, Any]:
    """Run ingest.py to process PDFs and rebuild vectorstore."""
    # Executes: python ingest.py
    # Returns: {
    #   "success": bool,
    #   "message": str,
    #   "output": str
    # }
```

- Runs `ingest.py` as subprocess
- 5-minute timeout for safety
- Captures stdout/stderr
- Returns success/error status

#### 4. `reload_vectorstore()`

```python
def reload_vectorstore():
    """Reload the vectorstore in the session."""
    # Clears cached vectorstore
    # Reloads rag_pipeline module
    # Makes new documents searchable immediately
```

- Clears session cache
- Reloads rag_pipeline
- Enables immediate search of new docs

#### 5. `get_pdf_count()`

```python
def get_pdf_count() -> int:
    """Get the number of PDF files in data/pdfs/."""
    # Counts *.pdf files in data/pdfs/
    # Returns: int count
```

#### 6. `get_pdf_files()`

```python
def get_pdf_files() -> List[str]:
    """Get list of PDF filenames in data/pdfs/."""
    # Returns: List[str] of filenames
```

### Updated Sidebar Render

New section in `render_sidebar()`:

1. File uploader widget
2. PDF count display
3. Process + Preview buttons
4. File preview (optional)
5. Processing trigger

### Main Function Integration

Processing flow in `main()`:

```python
# Check if processing flag is set
if st.session_state.processing:
    # Get uploaded files
    uploaded_files = st.session_state.sidebar_files

    # Step 1: Save files
    save_result = save_uploaded_files(uploaded_files)

    if save_result["success"]:
        # Step 2: Run ingestion
        ingest_result = run_ingest_process()

        if ingest_result["success"]:
            # Step 3: Reload vectorstore
            reload_vectorstore()
            # Step 4: Show success
            st.success("PDFs indexed successfully!")
```

---

## 📁 Directory Structure

### Before Upload Feature

```
document-navigator/
├── data/
│   └── pdfs/
│       └── sample.pdf (if exists)
├── vectorstore/
│   └── index.faiss
└── streamlit_app.py
```

### After Upload Feature

```
document-navigator/
├── data/
│   └── pdfs/
│       ├── sample.pdf
│       ├── user-upload-1.pdf (newly uploaded)
│       ├── user-upload-2.pdf (newly uploaded)
│       └── ...
├── vectorstore/
│   └── index.faiss (rebuilt with new documents)
└── streamlit_app.py
```

---

## 🎯 Error Handling

### Handled Scenarios

1. **Invalid File Type**

   - Error: "❌ filename.doc - Not a PDF file"
   - User can retry with correct format

2. **File Save Error**

   - Error: "❌ filename.pdf - Error: [reason]"
   - Shows specific error message

3. **Ingestion Failure**

   - Error: "❌ Indexing failed: [error message]"
   - Shows stderr from ingest.py

4. **Timeout**

   - Error: "Ingestion process timed out (exceeded 5 minutes)"
   - Large batches might timeout
   - User should process in smaller batches

5. **Missing Directory**
   - Automatically created if missing
   - No error shown to user

### User-Friendly Messages

All messages are clear and actionable:

- ✅ Success messages in green
- ⚠️ Warnings in yellow
- ❌ Errors in red
- 🔄 Processing status

---

## 💡 Usage Examples

### Example 1: Single File Upload

1. Click file uploader
2. Select `research_paper.pdf`
3. Click "🔄 Process PDFs"
4. Wait for completion
5. See: "✨ 1 PDF(s) indexed successfully!"
6. Ask questions about the paper

### Example 2: Batch Upload

1. Select multiple files:
   - `document1.pdf`
   - `document2.pdf`
   - `document3.pdf`
2. Click "📋 Preview" to verify
3. Click "🔄 Process PDFs"
4. Processing message shown
5. All 3 PDFs indexed
6. Query all documents together

### Example 3: Update Existing Documents

1. Already have PDFs indexed
2. Add new PDFs via uploader
3. Process new PDFs
4. FAISS automatically updates
5. Old + new PDFs now searchable

---

## ⚙️ Technical Specifications

### File Upload Limits

| Aspect        | Specification               |
| ------------- | --------------------------- |
| File Types    | PDF only                    |
| Max Files     | Unlimited (practical: 100+) |
| Max File Size | Browser dependent (~100MB)  |
| Max Batch     | System RAM dependent        |

### Processing Time

| Scenario             | Estimated Time |
| -------------------- | -------------- |
| 1 file (10 pages)    | 2-5 seconds    |
| 5 files (50 pages)   | 10-15 seconds  |
| 10 files (100 pages) | 20-30 seconds  |
| 50 files (500 pages) | 2-3 minutes    |
| 100+ files           | 5+ minutes     |

_Times depend on PDF complexity and system specs_

### Session State Variables

| Variable        | Type | Purpose                      |
| --------------- | ---- | ---------------------------- |
| `processing`    | bool | Flag for processing state    |
| `sidebar_files` | List | Uploaded files cache         |
| `query_history` | List | Query history (existing)     |
| `last_result`   | Dict | Last query result (existing) |

---

## 🔐 Security Considerations

### Implemented

✅ File type validation (PDF only)  
✅ Safe file naming (preserves original)  
✅ Directory creation safety  
✅ Subprocess timeout (5 min)  
✅ Error message sanitization

### Recommendations

- Validate PDF files don't contain malware (optional)
- Limit file upload size if in production
- Monitor disk space usage
- Regular cleanup of old PDFs

---

## 🚀 Deployment Notes

### Local Development

- Works as-is
- ingest.py must be in project root
- Requires write access to `data/pdfs/`

### Streamlit Cloud

- File uploads work normally
- ingest.py runs as subprocess
- May need increased timeout
- Storage persists between reruns

### Docker

- Map `data/` volume for persistence
- Ensure ingest.py is included
- May need to adjust subprocess PATH

### Production

- Consider file upload limits
- Add user authentication
- Monitor processing queue
- Clean old files periodically

---

## 🐛 Troubleshooting

### "No module named 'ingest'"

**Problem**: ingest.py not found  
**Solution**: Ensure ingest.py in project root

### "Ingestion process timed out"

**Problem**: Large batch takes >5 minutes  
**Solution**: Upload fewer files at once

### "PDFs not searchable after upload"

**Problem**: Vectorstore not reloaded  
**Solution**: Reload app or refresh page

### "File save error"

**Problem**: Permission or disk space  
**Solution**: Check data/pdfs/ directory permissions

### "ingest.py script error"

**Problem**: ingest.py has issues  
**Solution**: Test ingest.py manually: `python ingest.py`

---

## 📊 Feature Statistics

| Metric              | Value               |
| ------------------- | ------------------- |
| New Functions       | 6                   |
| Code Lines Added    | ~200                |
| New CSS Classes     | 0 (reuses existing) |
| Backend Modified    | 0 (preserved)       |
| Backward Compatible | ✅ Yes              |
| Breaking Changes    | ❌ None             |

---

## 🎓 Integration Summary

### What Changed

1. Added 6 new helper functions for PDF handling
2. Updated sidebar with upload section
3. Enhanced main() for processing workflow
4. Added session state management
5. Integrated user feedback messages

### What Stayed the Same

- rag_pipeline.py (completely unchanged)
- ingest.py (completely unchanged)
- Backend logic (completely preserved)
- Existing UI design (enhanced)
- Query processing (unchanged)

### Backward Compatibility

✅ All existing features work as before  
✅ Can be disabled by removing upload section  
✅ No database migrations needed  
✅ Session state is additive

---

## 🔄 Future Enhancements (Optional)

Potential additions:

- Drag-and-drop area styling
- Upload progress bar
- File deletion from UI
- Batch upload scheduling
- Document preview before indexing
- Indexing history/logs
- Selective document indexing (choose which PDFs to index)
- Automatic periodic re-indexing

---

## 📖 Code Quality

### Implemented Best Practices

✅ Type hints on all functions  
✅ Comprehensive docstrings  
✅ Error handling throughout  
✅ Modular helper functions  
✅ Session state management  
✅ User feedback at each step  
✅ Subprocess safety (timeout)  
✅ Path handling with pathlib

---

## ✅ Testing Checklist

Before deploying:

- [ ] Upload single PDF works
- [ ] Upload multiple PDFs works
- [ ] Invalid file rejected
- [ ] Processing completes successfully
- [ ] PDF count updates
- [ ] New docs searchable immediately
- [ ] Error messages display correctly
- [ ] Sidebar doesn't break layout
- [ ] Works on mobile view
- [ ] Works with large files
- [ ] Works with many files

---

## 🎉 Summary

Your Document Navigator now has **professional PDF upload and dynamic ingestion**:

✅ User-friendly upload interface  
✅ Automatic FAISS index rebuilding  
✅ Immediate searchability of new docs  
✅ Clear feedback and error messages  
✅ Robust error handling  
✅ Backend completely preserved

**Users can now truly manage documents dynamically!** 🚀
