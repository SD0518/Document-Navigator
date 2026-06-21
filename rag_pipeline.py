# RAG Pipeline
# Main retrieval and generation pipeline
import os
from typing import List, Tuple

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_core.documents import Document

load_dotenv()

groq_api_key = os.getenv("Groq_API_KEY")

if not groq_api_key:
    raise ValueError("Groq_API_KEY environment variable not set")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

try:
    vectorstore = FAISS.load_local(
        "vectorstore",
        embeddings,
        allow_dangerous_deserialization=True
    )
except Exception as e:
    raise RuntimeError(f"Failed to load vectorstore: {e}")

llm = ChatGroq(groq_api_key=groq_api_key, model_name="llama-3.1-8b-instant") # type: ignore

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

def generate_response(query: str, retrieved_docs: List[Tuple[Document, float]]) -> str:
    """Generate response based on retrieved documents"""
    if not retrieved_docs:
        return "No documents found matching your query."

    context = "\n".join([doc.page_content for doc, _ in retrieved_docs])
    citations = []
    
    print("\nRetrieved Chunks:\n")
    for doc, score in retrieved_docs:
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", 0)
        chunk_id = doc.metadata.get("chunk_id", "N/A")
        
        print(f"Chunk ID: {chunk_id}")
        print(f"Score: {score:.4f}")
        print(f"Source: {source}:{page + 1}")
        print(doc.page_content[:200])
        print("-" * 50)
        
        citation = f"[{source}:{page + 1}]"
        if citation not in citations:
            citations.append(citation)
    
    top_score = retrieved_docs[0][1]
    
    # In FAISS: lower score = better match
    if top_score > 2.5:
        return "❌ Insufficient evidence found in the documents."
    elif top_score > 1.5:
        confidence = "Low Confidence"  # Fixed from "Medium"
        disclaimer = "\n⚠️ **Note:** This answer has LOW confidence. Evidence is weak."
    else:
        confidence = "High Confidence"
        disclaimer = ""
    
    prompt = f"""
You are a helpful document assistant.

Answer the question ONLY using the provided context.

If the context partially answers the question,
provide the best possible grounded answer.

Only say:
'Insufficient evidence found in the documents.'

when the retrieved context is completely unrelated.

Keep answers concise and factual.

Context:
{context}

Question:
{query}
"""
    try:
        response = llm.invoke(prompt)
        citations_str = " ".join(citations) if citations else "No citations"
        final_answer = f"{response.content}\n\nCitations: {citations_str}{disclaimer}"
        return final_answer
    except Exception as e:
        return f"Error generating response: {str(e)}"

def rag_query(query: str) -> str:
    """End-to-end RAG query processing"""
    if not query or not query.strip():
        return "Error: Please provide a valid query."

    try:
        docs = retrieve_documents(query)
        response = generate_response(query, docs)
        return response
    except Exception as e:
        return f"Error processing query: {str(e)}"

if __name__ == "__main__":

    print("Document Navigator RAG Assistant")
    print("Type 'exit' to quit.\n")

    while True:

        try:
            query = input("Enter your question: ")

            if query.lower() == "exit":
                print("Exiting RAG Assistant...")
                break

            result = rag_query(query)

            print("\nAnswer:\n")
            print(result)
            print("\n" + "=" * 80 + "\n")

        except KeyboardInterrupt:
            print("\nExiting RAG Assistant...")
            break

        except Exception as e:
            print(f"\nError: {str(e)}")