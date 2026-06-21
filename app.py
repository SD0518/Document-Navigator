# Main Application
# Web interface or CLI for the RAG system

import streamlit as st
import os

def main():
    """Main application entry point"""

    st.title("Document Navigator")

    uploaded_files = st.file_uploader(
        "Upload PDF Files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:

        if st.button("Process Uploaded PDFs"):

            for uploaded_file in uploaded_files:

                save_path = os.path.join(
                    "data/pdfs",
                    uploaded_file.name
                )

                with open(save_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

            with st.spinner("Processing PDFs..."):

                os.system("python ingest.py")

            st.success("PDFs uploaded and indexed successfully!")

            st.cache_resource.clear()

            st.rerun()
if __name__ == "__main__":
    main()