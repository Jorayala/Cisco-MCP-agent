#!/usr/bin/env python3
"""
Demo 1: LLM Architecture Visualization
========================================

This script visualizes the key components of an LLM architecture,
showing the flow from input tokens to output predictions.

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def visualize_llm_architecture():
    """Create a visual representation of LLM architecture."""
    print("\n" + "="*60)
    print("LLM ARCHITECTURE OVERVIEW")
    print("="*60)
    
    architecture = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    LLM ARCHITECTURE                              │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  COMPONENT           SIZE (LLaMA-7B)      FUNCTION               │
    │  ───────────────────────────────────────────────────────────────│
    │                                                                  │
    │  Vocabulary          32,000 tokens        Text ↔ IDs            │
    │                                                                  │
    │  Token Embeddings    32,000 × 4,096       Token → Vector         │
    │                      = 131M params                               │
    │                                                                  │
    │  Position Encoding   RoPE (Rotary)        Inject position info   │
    │                                                                  │
    │  Transformer Blocks  32 layers            Core computation       │
    │  ├─ Attention        32 heads × 128       Learn relationships    │
    │  ├─ FFN              4,096 → 11,008       Process features       │
    │  ├─ RMSNorm          Per layer            Normalize activations  │
    │  └─ Residual         Add connections      Enable depth           │
    │                                                                  │
    │  Output Projection   4,096 → 32,000       Predict next token     │
    │                      = 131M params                               │
    │                                                                  │
    │  TOTAL              ~7 Billion params                            │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(architecture)


def simulate_forward_pass():
    """Simulate a simplified forward pass through an LLM."""
    print("\n" + "="*60)
    print("SIMULATED FORWARD PASS")
    print("="*60)
    
    # Simplified dimensions
    vocab_size = 1000
    d_model = 64
    num_layers = 4
    seq_len = 5
    
    print(f"\n   Simplified model:")
    print(f"   - Vocabulary: {vocab_size} tokens")
    print(f"   - Model dimension: {d_model}")
    print(f"   - Layers: {num_layers}")
    
    # Input: "Hello world how are you"
    tokens = ["Hello", "world", "how", "are", "you"]
    token_ids = np.array([42, 156, 89, 234, 567])  # Simulated IDs
    
    print(f"\n   Input: '{' '.join(tokens)}'")
    print(f"   Token IDs: {token_ids}")
    
    # Token embeddings
    np.random.seed(42)
    embedding_matrix = np.random.randn(vocab_size, d_model) * 0.1
    embeddings = embedding_matrix[token_ids]
    
    print(f"\n   Step 1: Token Embeddings")
    print(f"   Shape: {embeddings.shape}")
    print(f"   First token embedding (truncated): {embeddings[0][:5].round(3)}...")
    
    # Positional encoding (simplified)
    positions = np.arange(seq_len)[:, np.newaxis]
    pos_enc = np.sin(positions / 10.0) * np.ones((1, d_model))
    embeddings = embeddings + pos_enc * 0.1
    
    print(f"\n   Step 2: Add Positional Encoding")
    
    # Simulate transformer layers
    hidden = embeddings
    for layer in range(num_layers):
        # Self-attention (simplified)
        Q = hidden
        K = hidden
        V = hidden
        scores = Q @ K.T / np.sqrt(d_model)
        attn_weights = np.exp(scores) / np.exp(scores).sum(axis=-1, keepdims=True)
        attn_output = attn_weights @ V
        
        # Residual + "LayerNorm"
        hidden = hidden + attn_output
        hidden = (hidden - hidden.mean(axis=-1, keepdims=True)) / (hidden.std(axis=-1, keepdims=True) + 1e-6)
        
        # FFN (simplified)
        ffn_output = np.maximum(0, hidden @ np.random.randn(d_model, d_model) * 0.1)
        hidden = hidden + ffn_output
        
        print(f"   Step 3.{layer+1}: Transformer Block {layer+1} - Shape: {hidden.shape}")
    
    # Output projection
    output_proj = np.random.randn(d_model, vocab_size) * 0.1
    logits = hidden @ output_proj
    
    print(f"\n   Step 4: Output Projection")
    print(f"   Logits shape: {logits.shape}")
    
    # Get prediction for last position
    last_logits = logits[-1]
    probs = np.exp(last_logits) / np.exp(last_logits).sum()
    predicted_token = np.argmax(probs)
    
    print(f"\n   Step 5: Predict Next Token")
    print(f"   Predicted token ID: {predicted_token}")
    print(f"   Probability: {probs[predicted_token]:.4f}")
    
    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Token embeddings
    im1 = axes[0, 0].imshow(embeddings, cmap='RdBu', aspect='auto')
    axes[0, 0].set_xlabel('Embedding Dimension')
    axes[0, 0].set_ylabel('Token Position')
    axes[0, 0].set_yticks(range(len(tokens)))
    axes[0, 0].set_yticklabels(tokens)
    axes[0, 0].set_title('Token Embeddings + Position')
    plt.colorbar(im1, ax=axes[0, 0])
    
    # Final hidden states
    im2 = axes[0, 1].imshow(hidden, cmap='RdBu', aspect='auto')
    axes[0, 1].set_xlabel('Dimension')
    axes[0, 1].set_ylabel('Token Position')
    axes[0, 1].set_yticks(range(len(tokens)))
    axes[0, 1].set_yticklabels(tokens)
    axes[0, 1].set_title('Final Hidden States\n(After all layers)')
    plt.colorbar(im2, ax=axes[0, 1])
    
    # Attention pattern (last layer)
    im3 = axes[1, 0].imshow(attn_weights, cmap='Blues')
    axes[1, 0].set_xlabel('Key Position')
    axes[1, 0].set_ylabel('Query Position')
    axes[1, 0].set_xticks(range(len(tokens)))
    axes[1, 0].set_yticks(range(len(tokens)))
    axes[1, 0].set_xticklabels(tokens, rotation=45, ha='right')
    axes[1, 0].set_yticklabels(tokens)
    axes[1, 0].set_title('Attention Pattern\n(Last Layer)')
    plt.colorbar(im3, ax=axes[1, 0])
    
    # Output probabilities (top 10)
    top_k = 10
    top_indices = np.argsort(probs)[-top_k:][::-1]
    top_probs = probs[top_indices]
    
    axes[1, 1].barh(range(top_k), top_probs, color='steelblue')
    axes[1, 1].set_xlabel('Probability')
    axes[1, 1].set_ylabel('Token ID')
    axes[1, 1].set_yticks(range(top_k))
    axes[1, 1].set_yticklabels([f'Token {i}' for i in top_indices])
    axes[1, 1].set_title('Next Token Prediction\n(Top 10 Probabilities)')
    axes[1, 1].invert_yaxis()
    
    plt.suptitle('LLM Forward Pass Visualization', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_llm_forward_pass.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_llm_forward_pass.png")


def show_parameter_distribution():
    """Show where parameters are in an LLM."""
    print("\n" + "="*60)
    print("PARAMETER DISTRIBUTION")
    print("="*60)
    
    # LLaMA-7B approximate parameter counts
    components = {
        'Token Embeddings': 131,
        'Attention (Q,K,V,O)': 2048,
        'Feed-Forward (FFN)': 2816,
        'Layer Norms': 32,
        'Output Projection': 131,
    }
    
    total = sum(components.values())
    
    print(f"\n   LLaMA-7B Parameter Distribution (in millions):")
    for name, params in components.items():
        pct = params / total * 100
        bar = "█" * int(pct / 2)
        print(f"   {name:25s}: {params:5d}M ({pct:5.1f}%) {bar}")
    
    print(f"\n   Total: ~{total/1000:.1f}B parameters")
    
    # Pie chart
    plt.figure(figsize=(10, 6))
    
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
    plt.pie(components.values(), labels=components.keys(), colors=colors,
            autopct='%1.1f%%', startangle=90)
    plt.title('LLM Parameter Distribution\n(LLaMA-7B Approximate)')
    
    plt.tight_layout()
    plt.savefig('output_llm_parameters.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_llm_parameters.png")


def main():
    """Run all LLM architecture demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   LLM ARCHITECTURE DEMONSTRATION")
    print("   Understanding the Building Blocks")
    print("\n" + "🤖"*30)
    
    visualize_llm_architecture()
    simulate_forward_pass()
    show_parameter_distribution()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_llm_forward_pass.png")
    print("   - output_llm_parameters.png")
    print("\n💡 Key takeaways:")
    print("   1. LLMs are decoder-only Transformers")
    print("   2. Most parameters are in attention and FFN layers")
    print("   3. Forward pass: Embed → Transform → Project → Sample")
    print("   4. Each layer refines the representation\n")


if __name__ == "__main__":
    main()


