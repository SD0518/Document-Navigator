# Evaluation Module
# Evaluate RAG system performance using precision@k metrics

import os
import sys
from typing import List, Dict, Tuple
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# Load environment variables
load_dotenv()

# Initialize embeddings and vectorstore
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
    print(f"Error loading vectorstore: {e}")
    print("Make sure to run ingest.py first to create the vectorstore.")
    sys.exit(1)

# Evaluation Questions
evaluation_set = [

    {
        "question": "What are the stages of a RAG pipeline?",
        "gold_source": "guide_rag_basics.pdf"
    },

    {
        "question": "Why is chunk overlap important?",
        "gold_source": "guide_rag_basics.pdf"
    },

    {
        "question": "What chunk overlap size is commonly recommended?",
        "gold_source": "guide_chunking_strategy.pdf"
    },

    {
        "question": "What happens when chunks are too large?",
        "gold_source": "guide_chunking_strategy.pdf"
    },

    {
        "question": "What is Precision@k?",
        "gold_source": "guide_evaluation_metrics.pdf"
    },

    {
        "question": "What information should retrieval traces contain?",
        "gold_source": "guide_logging_monitoring.pdf"
    },

    {
        "question": "What should a RAG assistant do when evidence is weak?",
        "gold_source": "guide_system_prompting.pdf"
    },

    {
        "question": "What is hybrid retrieval?",
        "gold_source": "guide_vector_search.pdf"
    },

    {
        "question": "What is a Star Schema?",
        "gold_source": "17_Soham_IT.pdf"
    },

    {
        "question": "What is a Snowflake Schema?",
        "gold_source": "17_Soham_IT.pdf"
    },

    {
        "question": "What are the advantages of Star Schema?",
        "gold_source": "17_Soham_IT.pdf"
    },

    {
        "question": "What is Data Preprocessing?",
        "gold_source": "17_Soham_IT.pdf"
    },

    {
        "question": "What are the steps in Data Preprocessing?",
        "gold_source": "17_Soham_IT.pdf"
    },

    {
        "question": "Why is Data Preprocessing important?",
        "gold_source": "17_Soham_IT.pdf"
    },

    {
        "question": "What is Market Basket Analysis?",
        "gold_source": "careconnect__Copy_ (4).pdf"
    },

    {
        "question": "What metrics are used in association rule mining?",
        "gold_source": "careconnect__Copy_ (4).pdf"
    },

    {
        "question": "What is FP-Growth?",
        "gold_source": "careconnect__Copy_ (4).pdf"
    },

    {
        "question": "Why is FP-Growth preferred over Apriori?",
        "gold_source": "careconnect__Copy_ (4).pdf"
    },

    {
        "question": "What is the objective of the Basket Sense project?",
        "gold_source": "careconnect__Copy_ (4).pdf"
    },

    {
        "question": "What technologies were used in Basket Sense?",
        "gold_source": "careconnect__Copy_ (4).pdf"
    }
]

# ============================================================================
# Evaluation Execution
# ============================================================================

def evaluate_retrieval() -> Dict:
    """
    Evaluate RAG retrieval performance on evaluation set.
    
    Returns:
        Dictionary with evaluation metrics and results
    """
    print("\n" + "=" * 80)
    print("RAG RETRIEVAL EVALUATION")
    print("=" * 80)
    print(f"\nEvaluating {len(evaluation_set)} questions...\n")
    
    hits_at_5 = 0
    results = []
    
    for idx, item in enumerate(evaluation_set, 1):
        question = item["question"]
        gold_source = item["gold_source"]
        
        # Retrieve top-5 documents using vectorstore similarity search
        docs = vectorstore.similarity_search(question, k=5)
        
        # Extract source names from retrieved documents
        retrieved_sources = [
            doc.metadata.get("source", "Unknown")
            for doc in docs
        ]
        
        # Check if gold source is in top-5
        hit = gold_source in retrieved_sources
        if hit:
            hits_at_5 += 1
        
        # Store result
        results.append({
            "question": question,
            "gold_source": gold_source,
            "retrieved": retrieved_sources,
            "hit": hit
        })
        
        # Print individual result
        status = "✓ HIT" if hit else "✗ MISS"
        print(f"{idx:2d}. {status} | {question[:50]}...")
        print(f"     Expected: {gold_source}")
        print(f"     Retrieved: {retrieved_sources}")
    
    # Calculate metrics
    total = len(evaluation_set)
    precision_at_5 = hits_at_5 / total if total > 0 else 0
    
    # Print summary
    print("\n" + "=" * 80)
    print("EVALUATION SUMMARY")
    print("=" * 80)
    print(f"Total Queries:        {total}")
    print(f"Successful Retrievals: {hits_at_5}/{total}")
    print(f"Precision@5:          {precision_at_5:.1%}")
    print("=" * 80 + "\n")
    
    return {
        "total": total,
        "hits": hits_at_5,
        "precision_at_5": precision_at_5,
        "results": results
    }

if __name__ == "__main__":
    metrics = evaluate_retrieval()
