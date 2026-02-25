#!/usr/bin/env python3
"""
Demo 3: Positional Encoding
============================

This script demonstrates how positional information is added to
Transformer inputs, since self-attention is position-agnostic.

Perfect for explaining: "Self-attention treats input as a set,
so we need positional encodings to preserve word order..."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def sinusoidal_positional_encoding(seq_len, d_model):
    """
    Create sinusoidal positional encodings (original Transformer paper).
    
    PE(pos, 2i)   = sin(pos / 10000^(2i/d_model))
    PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))
    
    Args:
        seq_len: Maximum sequence length
        d_model: Model dimension
    
    Returns:
        Positional encodings (seq_len, d_model)
    """
    pe = np.zeros((seq_len, d_model))
    
    position = np.arange(seq_len)[:, np.newaxis]  # (seq_len, 1)
    div_term = np.exp(np.arange(0, d_model, 2) * (-np.log(10000.0) / d_model))
    
    # Even indices: sine
    pe[:, 0::2] = np.sin(position * div_term)
    # Odd indices: cosine
    pe[:, 1::2] = np.cos(position * div_term)
    
    return pe


def demo_positional_encoding():
    """Demonstrate sinusoidal positional encodings."""
    print("\n" + "="*60)
    print("POSITIONAL ENCODING")
    print("="*60)
    
    print("""
    The Problem:
    ─────────────
    Self-attention is permutation equivariant - it treats input as a SET.
    
    "dog bites man" and "man bites dog" would be processed identically!
    
    Word order matters, but attention doesn't naturally capture it.
    
    The Solution:
    ─────────────
    Add positional information to the embeddings.
    
    Input = Token Embedding + Positional Encoding
    """)
    
    # Create positional encodings
    seq_len = 50
    d_model = 64
    
    pe = sinusoidal_positional_encoding(seq_len, d_model)
    
    print(f"\n📊 Positional Encoding Matrix:")
    print(f"   Shape: {pe.shape} (sequence_length × embedding_dim)")
    print(f"   Each position gets a unique d_model-dimensional vector")
    
    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Full PE matrix
    im = axes[0, 0].imshow(pe, cmap='RdBu', aspect='auto')
    axes[0, 0].set_xlabel('Dimension')
    axes[0, 0].set_ylabel('Position')
    axes[0, 0].set_title('Positional Encoding Matrix\n(each row is unique)')
    plt.colorbar(im, ax=axes[0, 0])
    
    # Individual dimensions over positions
    for i, dim in enumerate([0, 1, 4, 8, 16, 32]):
        if dim < d_model:
            axes[0, 1].plot(pe[:, dim], label=f'dim {dim}', alpha=0.8)
    axes[0, 1].set_xlabel('Position')
    axes[0, 1].set_ylabel('Encoding Value')
    axes[0, 1].set_title('Different Dimensions = Different Frequencies')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Similarity between positions
    similarity = pe @ pe.T  # Dot product similarity
    im2 = axes[1, 0].imshow(similarity[:20, :20], cmap='viridis')
    axes[1, 0].set_xlabel('Position')
    axes[1, 0].set_ylabel('Position')
    axes[1, 0].set_title('Position Similarity Matrix\n(nearby positions more similar)')
    plt.colorbar(im2, ax=axes[1, 0])
    
    # Relative position encoding property
    # PE[pos + k] can be expressed as linear function of PE[pos]
    axes[1, 1].axis('off')
    explanation = """
    Why Sinusoidal Encodings?
    ═════════════════════════
    
    1. UNIQUE POSITIONS
       Each position has a unique encoding vector.
    
    2. BOUNDED VALUES
       sin/cos are always between -1 and 1.
    
    3. RELATIVE POSITIONS
       PE[pos+k] = f(PE[pos]) - relative positions
       can be learned as linear transformations.
       
    4. EXTRAPOLATION
       Works for any sequence length
       (not limited to training lengths).
    
    ─────────────────────────────
    
    Modern Alternative: Learned Positional Embeddings
    
    pos_embed = nn.Embedding(max_len, d_model)
    
    - More flexible (learned from data)
    - May not extrapolate to unseen lengths
    - Used in BERT, GPT, etc.
    
    ─────────────────────────────
    
    Newer: Rotary Position Embedding (RoPE)
    
    - Used in LLaMA, Claude
    - Encodes relative positions directly
    - Better for long sequences
    """
    axes[1, 1].text(0.05, 0.95, explanation, transform=axes[1, 1].transAxes,
                    fontsize=10, verticalalignment='top', fontfamily='monospace')
    
    plt.tight_layout()
    plt.savefig('output_positional_encoding.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_positional_encoding.png")


def demo_position_impact():
    """Demonstrate how positional encoding affects representations."""
    print("\n" + "="*60)
    print("IMPACT OF POSITIONAL ENCODING")
    print("="*60)
    
    # Simulate the effect
    d_model = 16
    
    # Same word at different positions
    word = "cat"
    word_embedding = np.random.randn(d_model) * 0.5  # Same for "cat" everywhere
    
    pe = sinusoidal_positional_encoding(10, d_model)
    
    # "cat" at positions 0, 3, 7
    positions = [0, 3, 7]
    
    print(f"\n📝 Same word '{word}' at different positions:")
    print(f"   Word embedding (same for all): shape {word_embedding.shape}")
    
    final_embeddings = []
    for pos in positions:
        final = word_embedding + pe[pos]
        final_embeddings.append(final)
        print(f"\n   Position {pos}:")
        print(f"   Token embed: {word_embedding[:4].round(2)}...")
        print(f"   Pos encode:  {pe[pos][:4].round(2)}...")
        print(f"   Final:       {final[:4].round(2)}...")
    
    # Compute similarities
    print("\n📊 Similarity between 'cat' at different positions:")
    for i, pos1 in enumerate(positions):
        for j, pos2 in enumerate(positions):
            if j > i:
                sim = np.dot(final_embeddings[i], final_embeddings[j])
                sim /= (np.linalg.norm(final_embeddings[i]) * np.linalg.norm(final_embeddings[j]))
                print(f"   Position {pos1} vs {pos2}: {sim:.3f}")
    
    # Visualization
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    
    # Bar chart of embeddings
    x = np.arange(d_model)
    width = 0.25
    
    for i, (pos, final) in enumerate(zip(positions, final_embeddings)):
        axes[0].bar(x + i*width, final[:d_model], width, 
                   label=f'Position {pos}', alpha=0.8)
    
    axes[0].set_xlabel('Dimension')
    axes[0].set_ylabel('Value')
    axes[0].set_title(f'Same word "{word}" at different positions\n(Different final representations)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Show the positional encodings alone
    for i, pos in enumerate(positions):
        axes[1].bar(x + i*width, pe[pos][:d_model], width, 
                   label=f'Position {pos}', alpha=0.8)
    
    axes[1].set_xlabel('Dimension')
    axes[1].set_ylabel('Value')
    axes[1].set_title('Positional Encodings Only\n(What position information looks like)')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('output_position_impact.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_position_impact.png")


def main():
    """Run all positional encoding demonstrations."""
    print("\n" + "🔄"*30)
    print("\n   POSITIONAL ENCODING DEMONSTRATION")
    print("   Preserving Sequence Order")
    print("\n" + "🔄"*30)
    
    demo_positional_encoding()
    demo_position_impact()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_positional_encoding.png")
    print("   - output_position_impact.png")
    print("\n💡 Key takeaways:")
    print("   1. Self-attention is position-agnostic")
    print("   2. Positional encoding adds order information")
    print("   3. Same word gets different representation at different positions")
    print("   4. Modern models use RoPE for better long-range handling\n")


if __name__ == "__main__":
    main()


