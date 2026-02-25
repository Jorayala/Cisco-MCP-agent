#!/usr/bin/env python3
"""
Demo 1: Self-Attention Mechanism from Scratch
==============================================

This script implements self-attention step by step, showing exactly
how the mechanism works with visualizations.

Perfect for explaining: "Let me show you exactly how self-attention
computes which words should attend to which other words..."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def softmax(x, axis=-1):
    """Numerically stable softmax."""
    exp_x = np.exp(x - np.max(x, axis=axis, keepdims=True))
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def self_attention(Q, K, V, mask=None):
    """
    Scaled Dot-Product Attention.
    
    Args:
        Q: Query matrix (seq_len, d_k)
        K: Key matrix (seq_len, d_k)
        V: Value matrix (seq_len, d_v)
        mask: Optional mask for causal attention
    
    Returns:
        output: Attention output (seq_len, d_v)
        attention_weights: Attention pattern (seq_len, seq_len)
    """
    d_k = K.shape[-1]
    
    # Step 1: Compute attention scores (Q × K^T)
    scores = Q @ K.T
    print(f"   Step 1 - Raw scores (Q × Kᵀ):\n{scores.round(2)}")
    
    # Step 2: Scale by sqrt(d_k)
    scaled_scores = scores / np.sqrt(d_k)
    print(f"\n   Step 2 - Scaled scores (÷ √{d_k}):\n{scaled_scores.round(2)}")
    
    # Step 3: Apply mask if provided (for causal attention)
    if mask is not None:
        scaled_scores = np.where(mask == 0, -1e9, scaled_scores)
        print(f"\n   Step 3 - After masking:\n{scaled_scores.round(2)}")
    
    # Step 4: Softmax to get attention weights
    attention_weights = softmax(scaled_scores, axis=-1)
    print(f"\n   Step 4 - Attention weights (softmax):\n{attention_weights.round(3)}")
    
    # Step 5: Weighted sum of values
    output = attention_weights @ V
    print(f"\n   Step 5 - Output (weights × V):\n{output.round(3)}")
    
    return output, attention_weights


def demo_basic_attention():
    """Demonstrate basic self-attention with a simple example."""
    print("\n" + "="*60)
    print("SELF-ATTENTION FROM SCRATCH")
    print("="*60)
    
    print("""
    Sentence: "The cat sat"
    
    We'll trace through self-attention step by step.
    """)
    
    # Simulate word embeddings (simplified 4-dimensional)
    # In practice, these would be 512-4096 dimensions
    words = ["The", "cat", "sat"]
    d_model = 4
    
    # Input embeddings (simulated)
    X = np.array([
        [1.0, 0.5, 0.2, 0.1],   # "The"
        [0.3, 0.9, 0.4, 0.2],   # "cat"
        [0.2, 0.3, 0.8, 0.6],   # "sat"
    ])
    
    print(f"📝 Input embeddings (X):")
    for word, emb in zip(words, X):
        print(f"   {word:5s}: {emb}")
    
    # Projection matrices (normally learned)
    np.random.seed(42)
    W_q = np.random.randn(d_model, d_model) * 0.5
    W_k = np.random.randn(d_model, d_model) * 0.5
    W_v = np.random.randn(d_model, d_model) * 0.5
    
    # Project to Q, K, V
    Q = X @ W_q
    K = X @ W_k
    V = X @ W_v
    
    print(f"\n📝 Projections (X × W):")
    print(f"   Q (queries - 'what am I looking for?'):\n{Q.round(2)}")
    print(f"   K (keys - 'what do I contain?'):\n{K.round(2)}")
    print(f"   V (values - 'what is my content?'):\n{V.round(2)}")
    
    print("\n" + "-"*50)
    print("ATTENTION COMPUTATION")
    print("-"*50)
    
    # Compute attention
    output, attention_weights = self_attention(Q, K, V)
    
    # Interpretation
    print("\n📊 INTERPRETATION:")
    print("-"*50)
    for i, word in enumerate(words):
        print(f"\n   '{word}' attends to:")
        for j, other_word in enumerate(words):
            weight = attention_weights[i, j]
            bar = "█" * int(weight * 20)
            print(f"      {other_word:5s}: {weight:.3f} {bar}")
    
    # Visualization
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    
    # Attention weights heatmap
    im = axes[0].imshow(attention_weights, cmap='Blues', vmin=0, vmax=1)
    axes[0].set_xticks(range(len(words)))
    axes[0].set_yticks(range(len(words)))
    axes[0].set_xticklabels(words)
    axes[0].set_yticklabels(words)
    axes[0].set_xlabel('Attends To (Keys)')
    axes[0].set_ylabel('Query Position')
    axes[0].set_title('Self-Attention Weights')
    for i in range(len(words)):
        for j in range(len(words)):
            axes[0].text(j, i, f'{attention_weights[i,j]:.2f}',
                        ha='center', va='center', fontsize=10)
    plt.colorbar(im, ax=axes[0])
    
    # Input vs Output comparison
    axes[1].bar(np.arange(d_model) - 0.2, X[1], 0.4, label='Input (cat)', alpha=0.7)
    axes[1].bar(np.arange(d_model) + 0.2, output[1], 0.4, label='Output (cat)', alpha=0.7)
    axes[1].set_xlabel('Dimension')
    axes[1].set_ylabel('Value')
    axes[1].set_title('Input vs Output for "cat"\n(contextualized by attention)')
    axes[1].legend()
    axes[1].set_xticks(range(d_model))
    
    # Attention pattern visualization
    ax = axes[2]
    ax.axis('off')
    positions = [(0.2, 0.7), (0.5, 0.7), (0.8, 0.7)]
    for i, (word, (x, y)) in enumerate(zip(words, positions)):
        ax.text(x, y, word, fontsize=14, ha='center', fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightblue'))
        
        # Draw attention connections (from position 1 = "cat")
        if i != 1:  # Skip self
            weight = attention_weights[1, i]
            ax.annotate('', xy=(x, y-0.05), xytext=(0.5, 0.65),
                       arrowprops=dict(arrowstyle='->', lw=weight*5+0.5,
                                      color='blue', alpha=weight))
    ax.text(0.5, 0.3, f'"cat" attention pattern\n(thicker = stronger attention)',
            ha='center', fontsize=10)
    ax.set_title('Attention Visualization')
    
    plt.tight_layout()
    plt.savefig('output_self_attention.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_self_attention.png")


def demo_causal_attention():
    """Demonstrate causal (masked) attention for autoregressive models."""
    print("\n" + "="*60)
    print("CAUSAL (MASKED) SELF-ATTENTION")
    print("="*60)
    
    print("""
    In decoder-only models (GPT, Claude), each position can only
    attend to PREVIOUS positions (can't see the future).
    
    This is achieved with a causal mask.
    """)
    
    words = ["The", "cat", "sat", "on"]
    seq_len = len(words)
    d_model = 4
    
    # Simulated embeddings
    np.random.seed(42)
    X = np.random.randn(seq_len, d_model) * 0.5
    
    # Simple projections
    Q = X
    K = X
    V = X
    
    # Create causal mask
    causal_mask = np.tril(np.ones((seq_len, seq_len)))
    print(f"   Causal mask (lower triangular):")
    print(f"   {causal_mask.astype(int)}")
    print(f"\n   1 = can attend, 0 = cannot attend (future positions)")
    
    # Compute attention with mask
    scores = Q @ K.T / np.sqrt(d_model)
    
    # Apply mask (set future positions to -inf)
    masked_scores = np.where(causal_mask == 0, -1e9, scores)
    
    # Softmax
    attention_weights = softmax(masked_scores, axis=-1)
    
    print(f"\n   Causal attention weights:")
    for i, word in enumerate(words):
        print(f"   {word:5s}: {attention_weights[i].round(3)}")
    
    # Visualization
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    # Causal mask
    im1 = axes[0].imshow(causal_mask, cmap='Greens', vmin=0, vmax=1)
    axes[0].set_xticks(range(len(words)))
    axes[0].set_yticks(range(len(words)))
    axes[0].set_xticklabels(words)
    axes[0].set_yticklabels(words)
    axes[0].set_xlabel('Key Position')
    axes[0].set_ylabel('Query Position')
    axes[0].set_title('Causal Mask\n(1=can attend, 0=blocked)')
    for i in range(len(words)):
        for j in range(len(words)):
            axes[0].text(j, i, int(causal_mask[i,j]),
                        ha='center', va='center', fontsize=12)
    
    # Causal attention weights
    im2 = axes[1].imshow(attention_weights, cmap='Blues', vmin=0, vmax=1)
    axes[1].set_xticks(range(len(words)))
    axes[1].set_yticks(range(len(words)))
    axes[1].set_xticklabels(words)
    axes[1].set_yticklabels(words)
    axes[1].set_xlabel('Attends To')
    axes[1].set_ylabel('Query Position')
    axes[1].set_title('Causal Attention Weights\n(Upper triangle is zero)')
    for i in range(len(words)):
        for j in range(len(words)):
            axes[1].text(j, i, f'{attention_weights[i,j]:.2f}',
                        ha='center', va='center', fontsize=10)
    plt.colorbar(im2, ax=axes[1])
    
    plt.tight_layout()
    plt.savefig('output_causal_attention.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_causal_attention.png")


def main():
    """Run all self-attention demonstrations."""
    print("\n" + "🔄"*30)
    print("\n   SELF-ATTENTION DEMONSTRATION")
    print("   The Core of Transformers")
    print("\n" + "🔄"*30)
    
    demo_basic_attention()
    demo_causal_attention()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_self_attention.png")
    print("   - output_causal_attention.png")
    print("\n💡 Key takeaways:")
    print("   1. Self-attention: Q, K, V all come from same input")
    print("   2. Attention weights show which positions are relevant")
    print("   3. Causal mask prevents attending to future (for generation)")
    print("   4. Output is contextualized by all attended positions\n")


if __name__ == "__main__":
    main()


