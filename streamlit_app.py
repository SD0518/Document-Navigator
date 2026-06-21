"""
Document Navigator - A Transparent RAG Assistant
Modern Streamlit frontend for the RAG pipeline with professional dark theme
"""

import streamlit as st
import pandas as pd
from typing import List, Tuple, Dict, Any
from langchain_core.documents import Document
from rag_pipeline import retrieve_documents, rag_query
import logging
import time
import os
import subprocess
import shutil
from pathlib import Path

# Configure page
st.set_page_config(
    page_title="Document Navigator",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern dark theme
st.markdown("""
<style>
    /* Dark theme root */
    :root {
        --primary: #667eea;
        --primary-dark: #764ba2;
        --secondary: #8b5cf6;
        --bg-dark: #0f172a;
        --bg-secondary: #1e293b;
        --bg-tertiary: #334155;
        --text-primary: #f1f5f9;
        --text-secondary: #cbd5e1;
        --border-color: #475569;
        --success: #10b981;
        --warning: #f59e0b;
        --error: #ef4444;
    }

    /* Global styling */
    * {
        box-sizing: border-box;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-dark) !important;
        color: var(--text-primary) !important;
    }

    [data-testid="stSidebar"] {
        background-color: var(--bg-secondary) !important;
    }

    /* Main content area */
    .main {
        background-color: var(--bg-dark);
        padding: 0 !important;
    }

    [data-testid="stMainBlockContainer"] {
        padding: 2rem 1rem !important;
        max-width: 1200px !important;
        margin: 0 auto !important;
    }

    /* Header styling */
    .header-hero {
        text-align: center;
        margin-bottom: 2.5rem;
        padding: 2.5rem 1rem;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        border-radius: 16px;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }

    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #8b5cf6 50%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }

    .subtitle {
        font-size: 1rem;
        color: var(--text-secondary);
        font-weight: 400;
        letter-spacing: 0.5px;
    }

    /* Input area styling */
    .input-section {
        background: var(--bg-secondary);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid var(--border-color);
        margin-bottom: 2rem;
    }

    .input-label {
        font-size: 0.95rem;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 0.75rem;
        display: block;
    }

    /* Text area styling */
    [data-testid="stTextArea"] textarea {
        background-color: var(--bg-dark) !important;
        border: 1px solid var(--border-color) !important;
        color: var(--text-primary) !important;
        border-radius: 8px !important;
        padding: 0.75rem !important;
        font-size: 0.95rem !important;
    }

    [data-testid="stTextArea"] textarea::placeholder {
        color: #64748b !important;
    }

    [data-testid="stTextArea"] textarea:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
    }

    /* Button styling */
    [data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%) !important;
        border-radius: 8px !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 0.6rem 1.5rem !important;
        transition: all 0.3s ease !important;
    }

    [data-testid="baseButton-primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3) !important;
    }

    /* Answer card styling */
    .answer-container {
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-left: 4px solid var(--primary);
        border-radius: 12px;
        padding: 1.75rem;
        margin: 2rem 0 1.5rem 0;
    }

    .answer-title {
        font-size: 1rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .answer-text {
        font-size: 0.95rem;
        line-height: 1.6;
        color: var(--text-primary);
        margin-bottom: 1.25rem;
    }

    .confidence-badge {
        display: inline-block;
        padding: 0.4rem 0.9rem;
        border-radius: 6px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-top: 1rem;
    }

    .confidence-high {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }

    .confidence-medium {
        background-color: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }

    .confidence-low {
        background-color: rgba(239, 68, 68, 0.15);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }

    /* Citations section */
    .citations-section {
        margin: 2rem 0;
    }

    .citation-badge {
        display: inline-block;
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        padding: 0.5rem 0.9rem;
        border-radius: 20px;
        font-size: 0.85rem;
        margin: 0.3rem;
        font-family: 'Monaco', 'Courier New', monospace;
        color: var(--primary);
        transition: all 0.2s ease;
    }

    .citation-badge:hover {
        background: rgba(102, 126, 234, 0.2);
        border-color: var(--primary);
    }

    /* Metrics styling */
    .metrics-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin: 1.5rem 0;
    }

    .metric-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-radius: 10px;
        padding: 1.25rem;
        text-align: center;
        transition: all 0.2s ease;
    }

    .metric-card:hover {
        border-color: var(--primary);
        background: rgba(102, 126, 234, 0.05);
    }

    .metric-value {
        font-size: 1.8rem;
        font-weight: 800;
        color: var(--primary);
        margin: 0.5rem 0;
    }

    .metric-label {
        font-size: 0.8rem;
        color: var(--text-secondary);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Retrieval trace section */
    .trace-section {
        margin: 2rem 0;
    }

    .section-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 1.25rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Expandable cards */
    [data-testid="stExpander"] {
        border: 1px solid var(--border-color) !important;
        border-radius: 10px !important;
        background-color: var(--bg-secondary) !important;
        margin-bottom: 0.75rem !important;
    }

    [data-testid="stExpanderDetails"] {
        background-color: var(--bg-dark) !important;
    }

    /* Dataframe styling */
    [data-testid="stDataFrame"] {
        background-color: var(--bg-secondary) !important;
    }

    [data-testid="stDataFrame"] thead {
        background-color: var(--bg-tertiary) !important;
    }

    [role="rowgroup"] {
        background-color: var(--bg-secondary) !important;
    }

    /* Footer styling */
    .footer {
        text-align: center;
        padding: 2.5rem 1rem;
        color: var(--text-secondary);
        border-top: 1px solid var(--border-color);
        margin-top: 3rem;
        font-size: 0.85rem;
        letter-spacing: 0.3px;
    }

    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: var(--bg-secondary);
    }

    ::-webkit-scrollbar-thumb {
        background: var(--border-color);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: var(--primary);
    }

    /* Sidebar styling improvements */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        padding: 0.5rem 0;
    }

    .sidebar-section {
        margin-bottom: 2rem;
        padding: 1.25rem;
        background: var(--bg-tertiary);
        border-radius: 10px;
        border: 1px solid var(--border-color);
    }

    .sidebar-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Loader animation */
    .loader {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(102, 126, 234, 0.3);
        border-radius: 50%;
        border-top-color: var(--primary);
        animation: spin 1s ease-in-out infinite;
    }

    @keyframes spin {
        to { transform: rotate(360deg); }
    }
</style>
""", unsafe_allow_html=True)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def determine_confidence(similarity_score: float) -> str:
    """
    Determine confidence level based on similarity score.
    Higher score = lower confidence (distance metric in FAISS)
    """
    if similarity_score < 1.0:
        return "high"
    elif similarity_score < 1.5:
        return "medium"
    else:
        return "low"


def get_confidence_emoji(confidence: str) -> str:
    """Get emoji for confidence level."""
    return {
        "high": "✅",
        "medium": "⚠️",
        "low": "❌"
    }.get(confidence, "●")


def format_confidence_text(confidence: str) -> str:
    """Format confidence level for display."""
    text_map = {
        "high": "High Confidence",
        "medium": "Medium Confidence",
        "low": "Low Confidence"
    }
    return text_map.get(confidence, "Unknown")


def process_retrieved_documents(docs: List[Tuple[Document, float]]) -> Dict[str, Any]:
    """
    Process retrieved documents and extract metadata.
    Returns structured data for display.
    """
    processed = {
        "documents": [],
        "citations": [],
        "avg_similarity": 0.0
    }
    
    if not docs:
        return processed
    
    similarity_scores = []
    citations_set = set()
    
    for doc, score in docs:
        similarity_scores.append(score)
        
        # Extract metadata
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", 0)
        chunk_id = doc.metadata.get("chunk_id", "N/A")
        
        # Add to processed data
        processed["documents"].append({
            "chunk_id": chunk_id,
            "similarity_score": score,
            "confidence": determine_confidence(score),
            "source": source,
            "page": page + 1,
            "content": doc.page_content,
            "rank": len(processed["documents"]) + 1
        })
        
        # Collect unique citations
        citation = f"{source}:{page + 1}"
        citations_set.add(citation)
    
    processed["citations"] = sorted(list(citations_set))
    processed["avg_similarity"] = sum(similarity_scores) / len(similarity_scores) if similarity_scores else 0.0
    
    return processed


# ============================================================================
# PDF UPLOAD AND INGESTION FUNCTIONS
# ============================================================================

def ensure_pdf_directory() -> str:
    """
    Ensure the PDF storage directory exists.
    Returns the path to the PDFs directory.
    """
    pdf_dir = Path("data/pdfs")
    pdf_dir.mkdir(parents=True, exist_ok=True)
    return str(pdf_dir)


def save_uploaded_files(uploaded_files: List) -> Dict[str, Any]:
    """
    Save uploaded PDF files to the data/pdfs directory.
    Returns a summary of saved files and any errors.
    """
    if not uploaded_files:
        return {"success": False, "message": "No files uploaded", "saved_files": [], "errors": []}
    
    pdf_dir = ensure_pdf_directory()
    saved_files = []
    errors = []
    
    for uploaded_file in uploaded_files:
        try:
            # Validate file type
            if not uploaded_file.name.lower().endswith('.pdf'):
                errors.append(f"❌ {uploaded_file.name} - Not a PDF file")
                continue
            
            # Save file
            file_path = os.path.join(pdf_dir, uploaded_file.name)
            
            with open(file_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            saved_files.append({
                "name": uploaded_file.name,
                "size": uploaded_file.size,
                "path": file_path
            })
            
        except Exception as e:
            errors.append(f"❌ {uploaded_file.name} - Error: {str(e)}")
    
    return {
        "success": len(saved_files) > 0,
        "saved_files": saved_files,
        "errors": errors,
        "saved_count": len(saved_files),
        "error_count": len(errors)
    }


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
        
        if result.returncode == 0:
            return {
                "success": True,
                "message": "Documents indexed successfully!",
                "output": result.stdout
            }
        else:
            return {
                "success": False,
                "message": f"Ingestion failed: {result.stderr}",
                "output": result.stderr
            }
            
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "message": "Ingestion process timed out (exceeded 5 minutes)",
            "output": ""
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error running ingestion: {str(e)}",
            "output": ""
        }


def reload_vectorstore():
    """
    Reload the vectorstore in the session.
    This allows the newly ingested documents to be immediately searchable.
    """
    try:
        # Clear the vectorstore from cache if it exists
        if "vectorstore" in st.session_state:
            del st.session_state.vectorstore
        
        # Force reimport of rag_pipeline to reload vectorstore
        import importlib
        import rag_pipeline
        importlib.reload(rag_pipeline)
        
        return True
    except Exception as e:
        logger.error(f"Error reloading vectorstore: {str(e)}")
        return False


def get_pdf_count() -> int:
    """Get the number of PDF files in the data/pdfs directory."""
    pdf_dir = Path("data/pdfs")
    if not pdf_dir.exists():
        return 0
    return len(list(pdf_dir.glob("*.pdf")))


def get_pdf_files() -> List[str]:
    """Get a list of PDF filenames in the data/pdfs directory."""
    pdf_dir = Path("data/pdfs")
    if not pdf_dir.exists():
        return []
    return [f.name for f in pdf_dir.glob("*.pdf")]


# ============================================================================
# SIDEBAR CONFIGURATION
# ============================================================================

def render_sidebar():
    """Render sidebar with project overview and settings."""
    with st.sidebar:
        # Project Overview Section
        st.markdown(
            '<div class="sidebar-section">'
            '<div class="sidebar-title">📋 Project Overview</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            "**Document Navigator** is a transparent RAG system that answers "
            "questions about your documents with full retrieval transparency."
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Tech Stack Section
        st.markdown(
            '<div class="sidebar-section">'
            '<div class="sidebar-title">🛠️ Tech Stack</div>',
            unsafe_allow_html=True
        )
        
        tech_stack = [
            ("🔗", "LangChain", "Orchestration"),
            ("🔍", "FAISS", "Vector DB"),
            ("🚀", "Groq", "LLM"),
            ("🤗", "HuggingFace", "Embeddings"),
            ("⚡", "Streamlit", "UI")
        ]
        
        for emoji, tech, role in tech_stack:
            st.markdown(f"**{emoji} {tech}** — {role}")
        st.markdown('</div>', unsafe_allow_html=True)
        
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
        
        # PDF Upload Section
        st.markdown(
            '<div class="sidebar-section">'
            '<div class="sidebar-title">📤 Upload PDFs</div>',
            unsafe_allow_html=True
        )
        
        # File uploader
        uploaded_files = st.file_uploader(
            "Select PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            help="Upload one or more PDF files to add to the vector database",
            label_visibility="collapsed",
            key="pdf_uploader"
        )
        
        # Current PDF count
        current_pdfs = get_pdf_count()
        if current_pdfs > 0:
            st.info(f"📁 **{current_pdfs}** PDF(s) indexed")
        else:
            st.warning("📁 No PDFs indexed yet")
        
        # Process button
        if uploaded_files:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                process_button = st.button(
                    "🔄 Process PDFs",
                    use_container_width=True,
                    type="primary",
                    key="process_pdfs_button",
                    help="Save and index the uploaded PDFs"
                )
            
            with col2:
                show_files = st.button(
                    "📋 Preview",
                    use_container_width=True,
                    key="preview_files_button",
                    help="Show uploaded files"
                )
            
            # Preview uploaded files
            if show_files:
                st.markdown("**Files to upload:**")
                for file in uploaded_files:
                    st.markdown(f"• `{file.name}` ({file.size / 1024:.1f} KB)")
            
            # Process PDFs when button is clicked
            if process_button:
                st.session_state.sidebar_files = uploaded_files
                st.session_state.processing = True
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # About RAG Section
        st.markdown(
            '<div class="sidebar-section">'
            '<div class="sidebar-title">ℹ️ How RAG Works</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            "Documents are split into chunks, converted to embeddings, and stored in FAISS. "
            "When you ask a question, we retrieve the most relevant chunks and use an LLM "
            "to generate an answer with citations."
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Evaluation Results Section
        st.markdown(
            '<div class="sidebar-section">'
            '<div class="sidebar-title">📊 Evaluation Results</div>',
            unsafe_allow_html=True
        )
        
        if st.button("📈 View Evaluation Metrics", use_container_width=True):
            try:
                with open('evaluation/retrieval_report.md', 'r', encoding='utf-8') as f:
                    report_content = f.read()
                st.markdown(report_content)
            except FileNotFoundError:
                st.error("📋 Evaluation report not found. Run evaluate.py first.")
        
        st.markdown(
            "<small>Click above to view system performance metrics, precision@k scores, "
            "success/failure analysis, and improvement recommendations.</small>",
            unsafe_allow_html=True
        )
        st.markdown('</div>', unsafe_allow_html=True)


# ============================================================================
# MAIN CONTENT FUNCTIONS
# ============================================================================

def render_header():
    """Render the main header with title and subtitle."""
    st.markdown(
        '<div class="header-hero">'
        '<div class="main-title">📄 Document Navigator</div>'
        '<div class="subtitle">Transparent PDF Question Answering using RAG</div>'
        '</div>',
        unsafe_allow_html=True
    )


def render_question_input() -> tuple[str, bool]:
    """Render the question input section with modern design."""
    st.markdown('<div class="input-section">', unsafe_allow_html=True)
    st.markdown('<label class="input-label">❓ Ask Your Question</label>', unsafe_allow_html=True)
    
    col_input, col_button = st.columns([4, 1], gap="small")
    
    with col_input:
        question = st.text_area(
            "question",
            placeholder="Ask anything about your documents...",
            height=100,
            label_visibility="collapsed",
            key="question_input"
        )
    
    with col_button:
        st.markdown("<div style='height: 36px'></div>", unsafe_allow_html=True)
        submit_button = st.button(
            "🔍 Ask",
            use_container_width=True,
            type="primary",
            key="submit_button"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    return question, submit_button


def render_answer_section(answer: str, avg_confidence: str):
    """Render the answer section with modern card styling."""
    st.markdown(
        '<div class="answer-container">'
        '<div class="answer-title">💡 Generated Answer</div>',
        unsafe_allow_html=True
    )
    
    # Split answer and citations
    answer_parts = answer.split("Citations:")
    main_answer = answer_parts[0].strip()
    
    st.markdown(
        f'<div class="answer-text">{main_answer}</div>',
        unsafe_allow_html=True
    )
    
    # Confidence badge
    confidence_class = f"confidence-{avg_confidence}"
    emoji = get_confidence_emoji(avg_confidence)
    confidence_text = format_confidence_text(avg_confidence)
    
    st.markdown(
        f'<div class="confidence-badge {confidence_class}">{emoji} {confidence_text}</div>',
        unsafe_allow_html=True
    )
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_citations_section(citations: List[str]):
    """Render citations as modern badge-style chips."""
    if not citations:
        return
    
    st.markdown('<div class="citations-section">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📚 Citations</div>', unsafe_allow_html=True)
    
    # Create badge-style citations
    badges_html = ""
    for citation in citations:
        badges_html += f'<div class="citation-badge">[{citation}]</div>'
    
    st.markdown(f'<div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">{badges_html}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_metrics(processed_docs: List[Dict[str, Any]], response_time: float = 0):
    """Render key metrics in a modern grid layout."""
    if not processed_docs:
        return
    
    st.markdown('<div class="metrics-grid">', unsafe_allow_html=True)
    
    # Calculate metrics
    total_docs = len(processed_docs)
    high_conf_count = sum(1 for doc in processed_docs if doc["confidence"] == "high")
    avg_score = sum(doc["similarity_score"] for doc in processed_docs) / total_docs
    best_score = processed_docs[0]["similarity_score"]
    
    # Metrics
    metrics = [
        ("📊", "Documents", str(total_docs)),
        ("✅", "High Conf.", f"{high_conf_count}/{total_docs}"),
        ("📈", "Avg Score", f"{avg_score:.3f}"),
        ("⭐", "Best Match", f"{best_score:.3f}")
    ]
    
    for emoji, label, value in metrics:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-label">{emoji} {label}</div>'
            f'<div class="metric-value">{value}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_retrieval_trace(processed_docs: List[Dict[str, Any]]):
    """Render retrieval trace with modern table layout."""
    if not processed_docs:
        st.info("No documents retrieved.")
        return
    
    st.markdown('<div class="trace-section">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🔍 Retrieval Trace</div>', unsafe_allow_html=True)
    
    # Create table data
    table_data = []
    for doc in processed_docs:
        confidence_emoji = get_confidence_emoji(doc["confidence"])
        
        table_data.append({
            "#": doc["rank"],
            "Chunk ID": doc["chunk_id"],
            "Score": f"{doc['similarity_score']:.4f}",
            "Conf": confidence_emoji,
            "Source": doc["source"],
            "Page": doc["page"]
        })
    
    df = pd.DataFrame(table_data)
    
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "#": st.column_config.NumberColumn(width=50),
            "Chunk ID": st.column_config.TextColumn(width=100),
            "Score": st.column_config.TextColumn(width=80),
            "Conf": st.column_config.TextColumn(width=60),
            "Source": st.column_config.TextColumn(width=120),
            "Page": st.column_config.NumberColumn(width=70)
        }
    )
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_chunk_previews(processed_docs: List[Dict[str, Any]]):
    """Render expandable chunk previews with modern cards."""
    if not processed_docs:
        return
    
    st.markdown('<div class="trace-section">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📖 Retrieved Chunks</div>', unsafe_allow_html=True)
    
    for doc in processed_docs:
        confidence_emoji = get_confidence_emoji(doc["confidence"])
        confidence_text = format_confidence_text(doc["confidence"])
        
        expander_label = (
            f"{confidence_emoji} Chunk {doc['rank']} — "
            f"{doc['source']} (p. {doc['page']}) — "
            f"Score: {doc['similarity_score']:.3f}"
        )
        
        with st.expander(expander_label, expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Chunk ID", doc["chunk_id"], label_visibility="collapsed")
            
            with col2:
                st.metric("Score", f"{doc['similarity_score']:.4f}", label_visibility="collapsed")
            
            with col3:
                st.metric("Status", confidence_text, label_visibility="collapsed")
            
            st.markdown("---")
            
            # Chunk content with styling
            st.markdown("**Chunk Content:**")
            st.markdown(
                f'<div style="background-color: rgba(102, 126, 234, 0.05); '
                f'padding: 1rem; border-radius: 8px; border-left: 3px solid #667eea; '
                f'font-size: 0.9rem; line-height: 1.6; color: #f1f5f9;">'
                f'{doc["content"]}'
                f'</div>',
                unsafe_allow_html=True
            )
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_footer():
    """Render professional footer."""
    st.markdown(
        '<div class="footer">'
        '🧠 Built with LangChain | FAISS | Groq | HuggingFace | Streamlit<br>'
        'Retrieval-Augmented Generation for Transparent Document Question Answering'
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================================
# MAIN APPLICATION
# ============================================================================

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
        
        # Get uploaded files from sidebar
        sidebar_uploaded_files = st.session_state.get("sidebar_files", [])
        
        if sidebar_uploaded_files:
            # Create a container for upload feedback
            upload_container = st.container()
            
            with upload_container:
                # Step 1: Save files
                st.info("📥 Uploading PDFs...")
                save_result = save_uploaded_files(sidebar_uploaded_files)
                
                if save_result["success"]:
                    # Show saved files
                    for saved_file in save_result["saved_files"]:
                        st.success(f"✅ {saved_file['name']} saved")
                    
                    # Show any errors
                    for error in save_result["errors"]:
                        st.warning(error)
                    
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
                        
                        # Show updated PDF count
                        updated_count = get_pdf_count()
                        st.info(f"📁 Total PDFs indexed: **{updated_count}**")
                        
                        # Reload vectorstore
                        reload_vectorstore()
                        
                    else:
                        st.error(f"❌ Indexing failed: {ingest_result['message']}")
                
                else:
                    st.error("❌ No files were saved. Please check the file format.")
                    for error in save_result["errors"]:
                        st.error(error)
    
    # Main content area
    render_header()
    
    # Question input section
    question, submit_button = render_question_input()
    
    # Process query when button is clicked
    if submit_button and question.strip():
        start_time = time.time()
        
        with st.spinner("🔄 Retrieving and processing..."):
            try:
                # Get top_k from session state
                top_k = st.session_state.get("top_k", 5)
                
                # Retrieve documents with dynamic top_k
                retrieved_docs = retrieve_documents(question, k=top_k)
                
                # Process retrieved documents
                processed = process_retrieved_documents(retrieved_docs)
                
                # Generate response using RAG
                response = rag_query(question)
                
                # Calculate response time
                response_time = time.time() - start_time
                
                # Determine average confidence
                if processed["documents"]:
                    avg_confidence_scores = [
                        doc["confidence"] for doc in processed["documents"]
                    ]
                    # Determine overall confidence
                    if all(c == "high" for c in avg_confidence_scores):
                        avg_confidence = "high"
                    elif any(c == "low" for c in avg_confidence_scores):
                        avg_confidence = "low"
                    else:
                        avg_confidence = "medium"
                else:
                    avg_confidence = "low"
                
                # Store result in session state
                st.session_state.last_result = {
                    "question": question,
                    "response": response,
                    "processed_docs": processed["documents"],
                    "citations": processed["citations"],
                    "avg_confidence": avg_confidence,
                    "response_time": response_time
                }
                
                st.session_state.query_history.append(question)
                
            except Exception as e:
                st.error(f"❌ Error processing query: {str(e)}")
                logger.error(f"Query processing error: {str(e)}")
    
    # Display last result if available
    if st.session_state.last_result:
        result = st.session_state.last_result
        
        # Answer section
        render_answer_section(result["response"], result["avg_confidence"])
        
        # Metrics section
        render_metrics(result["processed_docs"], result.get("response_time", 0))
        
        # Citations section
        render_citations_section(result["citations"])
        
        # Retrieval trace table
        render_retrieval_trace(result["processed_docs"])
        
        # Chunk previews
        render_chunk_previews(result["processed_docs"])
    
    # Footer
    render_footer()


if __name__ == "__main__":
    main()
