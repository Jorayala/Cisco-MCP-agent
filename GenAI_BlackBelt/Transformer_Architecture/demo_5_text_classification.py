#!/usr/bin/env python3
"""
Demo 5: Transformer for Text Classification (NLP Task)
========================================================

This script demonstrates how Transformers are used for a practical
NLP task: text classification.

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def softmax(x, axis=-1):
    exp_x = np.exp(x - np.max(x, axis=axis, keepdims=True))
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


class SimpleTransformerClassifier:
    """
    Simplified Transformer for text classification.
    
    Architecture:
    Input → Embedding → Transformer Block → Pooling → Classifier → Output
    """
    
    def __init__(self, vocab_size, d_model, num_classes):
        self.vocab_size = vocab_size
        self.d_model = d_model
        self.num_classes = num_classes
        
        np.random.seed(42)
        # Token embeddings
        self.token_embed = np.random.randn(vocab_size, d_model) * 0.1
        
        # Attention weights
        self.W_q = np.random.randn(d_model, d_model) * 0.1
        self.W_k = np.random.randn(d_model, d_model) * 0.1
        self.W_v = np.random.randn(d_model, d_model) * 0.1
        
        # Classifier head
        self.W_cls = np.random.randn(d_model, num_classes) * 0.1
        self.b_cls = np.zeros(num_classes)
    
    def embed(self, token_ids):
        """Convert token IDs to embeddings."""
        return self.token_embed[token_ids]
    
    def self_attention(self, x):
        """Self-attention layer."""
        Q = x @ self.W_q
        K = x @ self.W_k
        V = x @ self.W_v
        
        scores = Q @ K.T / np.sqrt(self.d_model)
        weights = softmax(scores, axis=-1)
        return weights @ V, weights
    
    def classify(self, token_ids):
        """Full forward pass for classification."""
        # Embed tokens
        x = self.embed(token_ids)
        
        # Self-attention
        x, attn = self.self_attention(x)
        
        # Mean pooling (aggregate sequence)
        pooled = x.mean(axis=0)
        
        # Classification head
        logits = pooled @ self.W_cls + self.b_cls
        probs = softmax(logits)
        
        return probs, attn


def demo_classification():
    """Demonstrate text classification with Transformer."""
    print("\n" + "="*60)
    print("TRANSFORMER FOR TEXT CLASSIFICATION")
    print("="*60)
    
    print("""
    Task: Classify network support tickets
    
    Categories:
    - hardware (0)
    - software (1)
    - connectivity (2)
    """)
    
    # Simple vocabulary
    vocab = {
        "<PAD>": 0, "server": 1, "disk": 2, "error": 3, "network": 4,
        "connection": 5, "failed": 6, "slow": 7, "restart": 8, "crash": 9,
        "timeout": 10, "hardware": 11, "software": 12, "ping": 13, "cpu": 14
    }
    
    classes = ["hardware", "software", "connectivity"]
    
    # Sample tickets (as token IDs)
    tickets = [
        ("disk failed server", [2, 6, 1]),       # hardware
        ("software crash error", [12, 9, 3]),    # software  
        ("network connection timeout", [4, 5, 10]),  # connectivity
        ("cpu error restart", [14, 3, 8]),       # could be hw or sw
    ]
    
    # Create classifier
    model = SimpleTransformerClassifier(
        vocab_size=len(vocab),
        d_model=32,
        num_classes=len(classes)
    )
    
    print("\n📊 Classification Results:")
    print("-" * 50)
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    
    for idx, (text, token_ids) in enumerate(tickets):
        probs, attn = model.classify(np.array(token_ids))
        predicted_class = classes[np.argmax(probs)]
        
        print(f"\n   Ticket: '{text}'")
        print(f"   Predicted: {predicted_class}")
        print(f"   Probabilities: ", end="")
        for cls, prob in zip(classes, probs):
            print(f"{cls}: {prob:.1%}  ", end="")
        print()
        
        # Visualize attention
        ax = axes[idx]
        words = text.split()
        im = ax.imshow(attn, cmap='Blues')
        ax.set_xticks(range(len(words)))
        ax.set_yticks(range(len(words)))
        ax.set_xticklabels(words)
        ax.set_yticklabels(words)
        ax.set_title(f'"{text}"\nPredicted: {predicted_class}')
    
    plt.suptitle('Transformer Text Classification: Attention Patterns', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_text_classification.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_text_classification.png")


def demo_connection_to_langgraph():
    """Explain connection to LangGraph agent."""
    print("\n" + "="*60)
    print("CONNECTION TO LANGGRAPH AGENT")
    print("="*60)
    
    connection = """
    ┌─────────────────────────────────────────────────────────────────┐
    │         HOW TRANSFORMERS POWER YOUR LANGGRAPH AGENT             │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  User Query: "Check if my server CPU usage is high"            │
    │                      │                                           │
    │                      ↓                                           │
    │  ┌───────────────────────────────────────────────────────┐      │
    │  │              TOKENIZATION                              │      │
    │  │  ["Check", "if", "my", "server", "CPU", "usage",      │      │
    │  │   "is", "high"] → [2341, 45, 892, 1203, 5892, ...]    │      │
    │  └───────────────────────────────────────────────────────┘      │
    │                      │                                           │
    │                      ↓                                           │
    │  ┌───────────────────────────────────────────────────────┐      │
    │  │              TRANSFORMER LAYERS                        │      │
    │  │                                                        │      │
    │  │  Each layer applies:                                   │      │
    │  │  1. Self-attention (understand relationships)          │      │
    │  │  2. FFN (process representations)                      │      │
    │  │  3. Residual + LayerNorm (stable training)            │      │
    │  │                                                        │      │
    │  │  The model "understands":                              │      │
    │  │  - "CPU usage" → metric type                           │      │
    │  │  - "my server" → requires context/identification       │      │
    │  │  - "is high" → threshold check needed                  │      │
    │  └───────────────────────────────────────────────────────┘      │
    │                      │                                           │
    │                      ↓                                           │
    │  ┌───────────────────────────────────────────────────────┐      │
    │  │              OUTPUT GENERATION                         │      │
    │  │                                                        │      │
    │  │  LLM generates structured output:                      │      │
    │  │  {                                                     │      │
    │  │    "reasoning": "User wants CPU metrics...",          │      │
    │  │    "tool_call": "get_server_metrics",                 │      │
    │  │    "parameters": {"metric": "cpu", "server": "..."}   │      │
    │  │  }                                                     │      │
    │  └───────────────────────────────────────────────────────┘      │
    │                      │                                           │
    │                      ↓                                           │
    │  ┌───────────────────────────────────────────────────────┐      │
    │  │              LANGGRAPH ORCHESTRATION                   │      │
    │  │                                                        │      │
    │  │  1. Parse tool call                                    │      │
    │  │  2. Execute get_server_metrics()                       │      │
    │  │  3. Return results to LLM                              │      │
    │  │  4. LLM generates human response                       │      │
    │  └───────────────────────────────────────────────────────┘      │
    │                      │                                           │
    │                      ↓                                           │
    │  Response: "Your server's CPU usage is at 78%, which is         │
    │             above the recommended 70% threshold..."              │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    
    The Transformer's self-attention is what allows the LLM to:
    ✓ Understand complex queries
    ✓ Identify relevant entities (server, CPU, metrics)
    ✓ Generate appropriate tool calls
    ✓ Produce coherent, helpful responses
    """
    print(connection)


def main():
    """Run all demonstrations."""
    print("\n" + "🔄"*30)
    print("\n   TRANSFORMER NLP APPLICATIONS")
    print("   Text Classification & Agent Connection")
    print("\n" + "🔄"*30)
    
    demo_classification()
    demo_connection_to_langgraph()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_text_classification.png")
    print("\n💡 Key takeaways:")
    print("   1. Transformers excel at NLP tasks")
    print("   2. Attention helps understand word relationships")
    print("   3. Same architecture powers your LangGraph agent")
    print("   4. LLMs use Transformers to understand and generate text\n")


if __name__ == "__main__":
    main()


