# Document Navigator - Streamlit Frontend Setup

## Quick Start

### 1. Install Dependencies

Make sure all requirements are installed:

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```
Groq_API_KEY=your_groq_api_key_here
```

### 3. Run the Streamlit App

```bash
streamlit run streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

---

## Features Overview

### 🎯 Core Components

#### 1. **Header & Branding**

- Clean title: "Document Navigator"
- Professional subtitle: "Transparent PDF Question Answering using RAG"
- Modern gradient styling

#### 2. **Sidebar Configuration**

- **Project Overview**: Explains the RAG system
- **Tech Stack Display**: Shows LangChain, FAISS, Groq, HuggingFace, Streamlit
- **Dynamic Settings**:
  - Top-K results slider (1-15)
  - Chunk size selector (200-1000)
  - Chunk overlap configuration (0-200)

#### 3. **Question Input**

- Large, user-friendly text area
- Placeholder: "Ask questions about your documents..."
- Submit button with visual feedback

#### 4. **Answer Display**

- Styled card container with gradient background
- Confidence indicator (High/Medium/Low) with emoji
- Full response from Groq LLM
- Professional academic layout

#### 5. **Citations Section**

- Auto-formatted citations: `[filename:page]`
- Clean card-based display
- Three-column responsive layout
- Source document tracking

#### 6. **Retrieval Trace Table**

- **Rank**: Position of retrieved chunk
- **Chunk ID**: Unique identifier
- **Similarity Score**: 4-decimal precision
- **Confidence**: Visual indicator (✅/⚠️/❌)
- **Source File**: PDF filename
- **Page Number**: Exact page reference

#### 7. **Retrieved Chunk Previews**

- Expandable accordions for each chunk
- Per-chunk metrics:
  - Chunk ID
  - Similarity score
  - Confidence level
- Full chunk text content preview
- Clean formatting with visual hierarchy

#### 8. **Retrieval Statistics**

- Total documents retrieved
- Average similarity score
- High-confidence count
- Best match score

#### 9. **Confidence System**

- **High Confidence** (✅): Similarity score < 1.0
- **Medium Confidence** (⚠️): Similarity score 1.0-1.5
- **Low Confidence** (❌): Similarity score > 1.5
- Color-coded throughout interface

#### 10. **Footer**

- RAG explanation
- Professional attribution

---

## Design Highlights

### 🎨 Modern UI/UX

- **Gradient Colors**: Purple-blue theme (#667eea to #764ba2)
- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Dark/Light Mode**: Streamlit-compatible automatic theming
- **Spacing**: Generous padding and margins for readability
- **Typography**: Clear hierarchy with varied font sizes and weights

### 🏗️ Code Architecture

The app is modular with distinct functions:

1. **Utility Functions**

   - `determine_confidence()`: Maps similarity scores to confidence levels
   - `get_confidence_color()`: Returns CSS classes for styling
   - `format_confidence_text()`: Formats confidence with emoji
   - `process_retrieved_documents()`: Structures retrieval data

2. **Sidebar Functions**

   - `render_sidebar()`: Configuration and project info

3. **Display Functions**

   - `render_header()`: Title and branding
   - `render_question_input()`: Input area with submit button
   - `render_answer_section()`: Answer display with confidence
   - `render_citations_section()`: Citation cards
   - `render_retrieval_trace()`: Statistics table
   - `render_chunk_previews()`: Expandable chunk details
   - `render_retrieval_stats()`: Metric cards
   - `render_footer()`: Footer info

4. **Main Function**
   - Orchestrates the entire app flow
   - Manages session state
   - Handles user interactions

---

## Session State Management

The app maintains state for:

- **Settings**: Top-K, chunk size, chunk overlap
- **Query History**: Tracks all user queries
- **Last Result**: Caches the most recent query results
  - Question asked
  - Response generated
  - Processed documents
  - Citations
  - Confidence level

---

## Backend Integration

The app integrates with your existing backend:

### Functions Used

- `retrieve_documents(query)`: Returns List[Tuple[Document, float]]
- `rag_query(query)`: End-to-end RAG processing

### Document Metadata Expected

- `source`: PDF filename
- `page`: Page number (0-indexed, converted to 1-indexed for display)
- `chunk_id`: Unique chunk identifier
- `page_content`: The actual text content

### Similarity Scoring

- Relies on FAISS similarity scores
- Lower scores indicate higher relevance
- Converted to confidence levels automatically

---

## Customization Tips

### Change Colors

Modify the gradient colors in the CSS section:

```python
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Adjust Layouts

- Modify column ratios in `col1, col2 = st.columns([5, 1])`
- Change expander behavior in `render_chunk_previews()`

### Add More Metrics

Add to `render_retrieval_stats()`:

```python
with col5:
    st.metric("Your Metric", value)
```

### Customize Settings Range

Adjust sliders in `render_sidebar()`:

```python
st.slider("Setting Name", min_value=X, max_value=Y, value=Z)
```

---

## Performance Considerations

- **Caching**: Uses Streamlit's @st.cache_data for backend calls (if needed)
- **Session State**: Preserves results across reruns
- **Lazy Loading**: Chunk previews only expand when clicked
- **Responsive Tables**: Uses st.dataframe with dynamic columns

---

## Troubleshooting

### App Won't Start

```bash
# Clear Streamlit cache
streamlit cache clear

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Backend Errors

- Ensure `.env` file has `Groq_API_KEY`
- Verify vectorstore is loaded in `rag_pipeline.py`
- Check FAISS index exists in `vectorstore/` directory

### Styling Issues

- Different browsers may render CSS slightly differently
- Use Chrome/Edge for best compatibility
- Check Streamlit version (1.28+) for latest CSS support

---

## Future Enhancements

Potential additions:

1. Query history sidebar with previous questions
2. Export results as PDF or JSON
3. Feedback mechanism for answer quality
4. Batch processing for multiple questions
5. Custom document upload functionality
6. Advanced filtering of retrieval results
7. Integration with other LLM providers
8. Visualization of embedding similarities

---

## Running in Production

For production deployment:

```bash
# Install production dependencies
pip install gunicorn

# Run with Streamlit
streamlit run streamlit_app.py --server.port 8000 --server.maxUploadSize 200
```

Or use Docker:

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "streamlit_app.py"]
```

---

**Built with ❤️ using Streamlit, LangChain, and FAISS**
