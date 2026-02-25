#!/usr/bin/env python3
"""
Demo 5: Understanding Embeddings - The Foundation of Modern AI
================================================================

This script demonstrates embedding concepts:
1. What are embeddings and why they matter
2. Simple word embeddings visualization
3. How embeddings enable semantic search (RAG foundation)

This is crucial because embeddings are the backbone of:
- RAG (Retrieval Augmented Generation)
- Semantic search
- Text similarity
- Recommendation systems

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity

np.random.seed(42)


# Simulated word embeddings (in practice, these come from Word2Vec, BERT, etc.)
# Each word is represented as a dense vector in semantic space
WORD_EMBEDDINGS = {
    # Network-related terms (cluster together)
    "router": np.array([0.8, 0.2, 0.1, 0.9, 0.3]),
    "switch": np.array([0.75, 0.25, 0.15, 0.85, 0.35]),
    "firewall": np.array([0.7, 0.3, 0.5, 0.8, 0.4]),
    "network": np.array([0.85, 0.15, 0.2, 0.88, 0.25]),
    "bandwidth": np.array([0.72, 0.28, 0.18, 0.82, 0.32]),
    
    # Server-related terms (different cluster)
    "server": np.array([0.3, 0.8, 0.2, 0.4, 0.85]),
    "cpu": np.array([0.25, 0.85, 0.15, 0.35, 0.9]),
    "memory": np.array([0.28, 0.82, 0.18, 0.38, 0.88]),
    "disk": np.array([0.32, 0.78, 0.22, 0.42, 0.82]),
    "compute": np.array([0.27, 0.83, 0.17, 0.37, 0.87]),
    
    # Security-related terms (another cluster)
    "security": np.array([0.4, 0.4, 0.9, 0.3, 0.35]),
    "encryption": np.array([0.35, 0.45, 0.92, 0.25, 0.38]),
    "authentication": np.array([0.38, 0.42, 0.88, 0.28, 0.4]),
    "attack": np.array([0.42, 0.38, 0.85, 0.32, 0.36]),
    "vulnerability": np.array([0.4, 0.4, 0.87, 0.3, 0.37]),
    
    # General terms
    "performance": np.array([0.5, 0.6, 0.3, 0.55, 0.65]),
    "monitoring": np.array([0.55, 0.55, 0.4, 0.58, 0.58]),
    "alert": np.array([0.52, 0.48, 0.55, 0.5, 0.5]),
}


def explain_embeddings():
    """Explain what embeddings are and why they matter."""
    print("\n" + "="*60)
    print("WHAT ARE EMBEDDINGS?")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    UNDERSTANDING EMBEDDINGS                      │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  The Problem:                                                    │
    │  ────────────                                                    │
    │  Computers understand numbers, not words. How do we represent    │
    │  text in a way that captures meaning?                            │
    │                                                                  │
    │  Traditional Approach (One-Hot Encoding):                        │
    │  ─────────────────────────────────────────                       │
    │  cat = [1, 0, 0, 0, ...]                                         │
    │  dog = [0, 1, 0, 0, ...]                                         │
    │  kitten = [0, 0, 1, 0, ...]                                      │
    │                                                                  │
    │  Problem: cat and kitten are equally distant from dog!           │
    │  No semantic meaning is captured.                                │
    │                                                                  │
    │  Embeddings (Dense Vectors):                                     │
    │  ────────────────────────────                                    │
    │  cat    = [0.2, 0.8, 0.1, 0.9]  ─┐                               │
    │  kitten = [0.25, 0.78, 0.12, 0.88] ├── Close in vector space!   │
    │  dog    = [0.3, 0.75, 0.15, 0.85] ─┘                             │
    │  car    = [0.9, 0.1, 0.8, 0.2]  ─── Far from animals             │
    │                                                                  │
    │  Key Properties:                                                 │
    │  ───────────────                                                 │
    │  1. Similar concepts → similar vectors                           │
    │  2. Relationships are preserved:                                 │
    │     king - man + woman ≈ queen                                   │
    │  3. Dense (few dimensions) vs sparse (thousands)                 │
    │  4. Learned from data (not hand-crafted)                         │
    │                                                                  │
    │  Modern LLM Embeddings:                                          │
    │  ──────────────────────                                          │
    │  • Contextual: Same word, different meanings based on context    │
    │  • High-dimensional: 768-4096 dimensions typically               │
    │  • Capture deep semantic relationships                           │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def demo_embedding_similarity():
    """Demonstrate how embeddings capture semantic similarity."""
    print("\n" + "="*60)
    print("EMBEDDING SIMILARITY DEMO")
    print("="*60)
    
    print("\n📊 Computing similarities between network/IT terms...")
    
    words = list(WORD_EMBEDDINGS.keys())
    embeddings = np.array([WORD_EMBEDDINGS[w] for w in words])
    
    # Compute cosine similarity matrix
    similarity_matrix = cosine_similarity(embeddings)
    
    # Show some interesting similarities
    print("\n📝 Semantic Similarities (Cosine Similarity):")
    print("   (1.0 = identical, 0.0 = completely different)\n")
    
    pairs = [
        ("router", "switch"),      # Should be similar (networking)
        ("router", "security"),    # Less similar (different domains)
        ("cpu", "memory"),         # Similar (server components)
        ("cpu", "firewall"),       # Less similar
        ("security", "encryption"), # Similar (security domain)
        ("server", "compute"),     # Similar
    ]
    
    for word1, word2 in pairs:
        idx1, idx2 = words.index(word1), words.index(word2)
        sim = similarity_matrix[idx1, idx2]
        bar = "█" * int(sim * 20)
        print(f"   {word1:15s} ↔ {word2:15s}: {sim:.3f} {bar}")
    
    # Visualization: 2D projection using PCA
    print("\n📈 Projecting 5D embeddings to 2D for visualization...")
    
    pca = PCA(n_components=2)
    embeddings_2d = pca.fit_transform(embeddings)
    
    plt.figure(figsize=(12, 8))
    
    # Color by category
    categories = {
        "network": ["router", "switch", "firewall", "network", "bandwidth"],
        "server": ["server", "cpu", "memory", "disk", "compute"],
        "security": ["security", "encryption", "authentication", "attack", "vulnerability"],
        "general": ["performance", "monitoring", "alert"]
    }
    
    colors = {"network": "#3498db", "server": "#2ecc71", 
              "security": "#e74c3c", "general": "#9b59b6"}
    
    for category, category_words in categories.items():
        indices = [words.index(w) for w in category_words]
        x = embeddings_2d[indices, 0]
        y = embeddings_2d[indices, 1]
        plt.scatter(x, y, c=colors[category], label=category.capitalize(), s=100, alpha=0.7)
        
        for i, word in enumerate(category_words):
            plt.annotate(word, (x[i], y[i]), fontsize=10, 
                        xytext=(5, 5), textcoords='offset points')
    
    plt.xlabel('Principal Component 1')
    plt.ylabel('Principal Component 2')
    plt.title('Word Embeddings Visualization\n(Similar words cluster together)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('output_embeddings_visualization.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_embeddings_visualization.png")
    
    # Heatmap
    plt.figure(figsize=(12, 10))
    
    # Use a subset for readability
    subset_words = ["router", "switch", "server", "cpu", "security", "encryption", 
                    "performance", "monitoring"]
    subset_idx = [words.index(w) for w in subset_words]
    subset_sim = similarity_matrix[np.ix_(subset_idx, subset_idx)]
    
    plt.imshow(subset_sim, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)
    plt.colorbar(label='Cosine Similarity')
    plt.xticks(range(len(subset_words)), subset_words, rotation=45, ha='right')
    plt.yticks(range(len(subset_words)), subset_words)
    plt.title('Embedding Similarity Matrix\n(Darker green = more similar)')
    
    # Add text annotations
    for i in range(len(subset_words)):
        for j in range(len(subset_words)):
            plt.text(j, i, f'{subset_sim[i,j]:.2f}', ha='center', va='center', fontsize=8)
    
    plt.tight_layout()
    plt.savefig('output_embeddings_heatmap.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_embeddings_heatmap.png")


def demo_semantic_search():
    """Demonstrate semantic search using embeddings (RAG foundation)."""
    print("\n" + "="*60)
    print("SEMANTIC SEARCH DEMO (RAG Foundation)")
    print("="*60)
    
    # Simulated document embeddings (in practice from docs + embedding model)
    documents = [
        ("How to configure router ACL for network security", 
         np.mean([WORD_EMBEDDINGS["router"], WORD_EMBEDDINGS["security"], 
                  WORD_EMBEDDINGS["network"]], axis=0)),
        ("Server CPU and memory monitoring best practices",
         np.mean([WORD_EMBEDDINGS["server"], WORD_EMBEDDINGS["cpu"], 
                  WORD_EMBEDDINGS["memory"], WORD_EMBEDDINGS["monitoring"]], axis=0)),
        ("Firewall rules for encryption traffic",
         np.mean([WORD_EMBEDDINGS["firewall"], WORD_EMBEDDINGS["encryption"], 
                  WORD_EMBEDDINGS["security"]], axis=0)),
        ("Network bandwidth optimization guide",
         np.mean([WORD_EMBEDDINGS["network"], WORD_EMBEDDINGS["bandwidth"], 
                  WORD_EMBEDDINGS["performance"]], axis=0)),
        ("Disk storage and compute resource management",
         np.mean([WORD_EMBEDDINGS["disk"], WORD_EMBEDDINGS["compute"], 
                  WORD_EMBEDDINGS["server"]], axis=0)),
        ("Authentication and security vulnerability assessment",
         np.mean([WORD_EMBEDDINGS["authentication"], WORD_EMBEDDINGS["security"],
                  WORD_EMBEDDINGS["vulnerability"]], axis=0)),
    ]
    
    doc_titles = [d[0] for d in documents]
    doc_embeddings = np.array([d[1] for d in documents])
    
    print("\n📚 Document Database:")
    for i, title in enumerate(doc_titles):
        print(f"   {i+1}. {title}")
    
    # Simulate query embeddings
    queries = [
        ("switch configuration", 
         np.mean([WORD_EMBEDDINGS["switch"], WORD_EMBEDDINGS["network"]], axis=0)),
        ("memory performance issues",
         np.mean([WORD_EMBEDDINGS["memory"], WORD_EMBEDDINGS["performance"]], axis=0)),
        ("security attack prevention",
         np.mean([WORD_EMBEDDINGS["security"], WORD_EMBEDDINGS["attack"]], axis=0)),
    ]
    
    print("\n🔍 Semantic Search Results:")
    print("   (Finding relevant documents by meaning, not keywords)\n")
    
    for query_text, query_embedding in queries:
        print(f"   Query: '{query_text}'")
        
        # Compute similarities
        similarities = cosine_similarity([query_embedding], doc_embeddings)[0]
        
        # Rank documents
        ranked_indices = np.argsort(similarities)[::-1]
        
        print("   Top matches:")
        for rank, idx in enumerate(ranked_indices[:3], 1):
            print(f"      {rank}. [{similarities[idx]:.3f}] {doc_titles[idx]}")
        print()


def explain_rag_connection():
    """Explain how embeddings connect to RAG in the application."""
    print("\n" + "="*60)
    print("CONNECTION TO RAG IN YOUR APPLICATION")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │           RAG (Retrieval Augmented Generation)                   │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  The Problem RAG Solves:                                         │
    │  ────────────────────────                                        │
    │  LLMs have a knowledge cutoff and can hallucinate. RAG grounds   │
    │  responses in actual documents/data.                             │
    │                                                                  │
    │  How RAG Uses Embeddings:                                        │
    │  ────────────────────────                                        │
    │                                                                  │
    │  INDEXING PHASE (Once):                                          │
    │  ┌──────────────────────────────────────────────────────────┐   │
    │  │ Documents → Chunks → Embedding Model → Vector Database    │   │
    │  │                                                           │   │
    │  │  "Router config..."  →  [0.8, 0.2, 0.1, ...]  →  Store   │   │
    │  │  "Server metrics..." →  [0.3, 0.8, 0.2, ...]  →  Store   │   │
    │  └──────────────────────────────────────────────────────────┘   │
    │                                                                  │
    │  QUERY PHASE (Every request):                                    │
    │  ┌──────────────────────────────────────────────────────────┐   │
    │  │ 1. User: "How do I check router performance?"             │   │
    │  │                     ↓                                     │   │
    │  │ 2. Query → Embedding: [0.75, 0.3, 0.15, ...]              │   │
    │  │                     ↓                                     │   │
    │  │ 3. Find similar vectors in database (semantic search)     │   │
    │  │                     ↓                                     │   │
    │  │ 4. Retrieve top-k relevant document chunks                │   │
    │  │                     ↓                                     │   │
    │  │ 5. Pass to LLM with context:                              │   │
    │  │    "Given this context: [retrieved docs], answer: ..."    │   │
    │  │                     ↓                                     │   │
    │  │ 6. LLM generates grounded response                        │   │
    │  └──────────────────────────────────────────────────────────┘   │
    │                                                                  │
    │  In Your LangGraph Agent:                                        │
    │  ────────────────────────                                        │
    │  When users ask about network metrics, documentation, or         │
    │  troubleshooting, RAG can retrieve relevant:                     │
    │  • Historical data and patterns                                  │
    │  • Configuration documentation                                   │
    │  • Best practices and runbooks                                   │
    │  • Previous similar incidents                                    │
    │                                                                  │
    │  This makes responses accurate and contextually relevant!        │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def main():
    """Run all embedding demonstrations."""
    print("\n" + "🧠"*30)
    print("\n   EMBEDDINGS DEMONSTRATION")
    print("   Foundation of Modern AI & RAG")
    print("\n" + "🧠"*30)
    
    # Run demonstrations
    explain_embeddings()
    demo_embedding_similarity()
    demo_semantic_search()
    explain_rag_connection()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_embeddings_visualization.png")
    print("   - output_embeddings_heatmap.png")
    print("\n💡 Key takeaways:")
    print("   1. Embeddings represent text as dense numerical vectors")
    print("   2. Similar concepts have similar embeddings")
    print("   3. This enables semantic search (finding by meaning)")
    print("   4. RAG uses embeddings to ground LLM responses in data\n")


if __name__ == "__main__":
    main()


