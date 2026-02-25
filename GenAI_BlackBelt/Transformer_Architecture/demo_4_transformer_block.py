#!/usr/bin/env python3
"""
Demo 4: Complete Transformer Block
===================================

This script implements a full Transformer block with all components:
- Multi-head attention
- Feed-forward network
- Layer normalization
- Residual connections

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def softmax(x, axis=-1):
    exp_x = np.exp(x - np.max(x, axis=axis, keepdims=True))
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def layer_norm(x, eps=1e-6):
    """Layer normalization: normalize across features."""
    mean = x.mean(axis=-1, keepdims=True)
    std = x.std(axis=-1, keepdims=True)
    return (x - mean) / (std + eps)


def gelu(x):
    """GELU activation (used in modern Transformers)."""
    return 0.5 * x * (1 + np.tanh(np.sqrt(2/np.pi) * (x + 0.044715 * x**3)))


class TransformerBlock:
    """
    Complete Transformer block (decoder-style).
    
    Architecture:
        x → LayerNorm → Multi-Head Attention → + → LayerNorm → FFN → + → output
            └──────────────────────────────────┘   └──────────────────┘
                    (residual connection)             (residual connection)
    """
    
    def __init__(self, d_model, num_heads, d_ff):
        self.d_model = d_model
        self.num_heads = num_heads
        self.d_k = d_model // num_heads
        self.d_ff = d_ff
        
        # Multi-head attention weights
        np.random.seed(42)
        self.W_q = np.random.randn(d_model, d_model) * 0.1
        self.W_k = np.random.randn(d_model, d_model) * 0.1
        self.W_v = np.random.randn(d_model, d_model) * 0.1
        self.W_o = np.random.randn(d_model, d_model) * 0.1
        
        # Feed-forward weights
        self.W_ff1 = np.random.randn(d_model, d_ff) * 0.1
        self.b_ff1 = np.zeros(d_ff)
        self.W_ff2 = np.random.randn(d_ff, d_model) * 0.1
        self.b_ff2 = np.zeros(d_model)
    
    def multi_head_attention(self, x, mask=None):
        """Multi-head self-attention."""
        seq_len = x.shape[0]
        
        Q = x @ self.W_q
        K = x @ self.W_k
        V = x @ self.W_v
        
        # Scaled dot-product attention
        scores = Q @ K.T / np.sqrt(self.d_model)
        
        if mask is not None:
            scores = np.where(mask == 0, -1e9, scores)
        
        weights = softmax(scores, axis=-1)
        attn_output = weights @ V
        
        output = attn_output @ self.W_o
        return output, weights
    
    def feed_forward(self, x):
        """Position-wise feed-forward network."""
        hidden = gelu(x @ self.W_ff1 + self.b_ff1)
        output = hidden @ self.W_ff2 + self.b_ff2
        return output
    
    def forward(self, x, mask=None, verbose=True):
        """Full forward pass through transformer block."""
        if verbose:
            print(f"\n   Input shape: {x.shape}")
        
        # Sub-layer 1: Multi-head attention with residual
        x_norm = layer_norm(x)
        attn_output, attn_weights = self.multi_head_attention(x_norm, mask)
        x = x + attn_output  # Residual connection
        
        if verbose:
            print(f"   After attention + residual: {x.shape}")
        
        # Sub-layer 2: Feed-forward with residual
        x_norm = layer_norm(x)
        ff_output = self.feed_forward(x_norm)
        x = x + ff_output  # Residual connection
        
        if verbose:
            print(f"   After FFN + residual: {x.shape}")
        
        return x, attn_weights


def demo_transformer_block():
    """Demonstrate a complete transformer block."""
    print("\n" + "="*60)
    print("COMPLETE TRANSFORMER BLOCK")
    print("="*60)
    
    print("""
    Transformer Block Components:
    
    1. Layer Normalization (pre-norm style)
    2. Multi-Head Self-Attention
    3. Residual Connection (add input back)
    4. Layer Normalization
    5. Feed-Forward Network (expand then compress)
    6. Residual Connection
    
    ┌─────────────────────────────────────────┐
    │              Input (x)                   │
    │                 │                        │
    │           ┌─────┴─────┐                  │
    │           │           │                  │
    │           ↓           │                  │
    │      LayerNorm        │                  │
    │           ↓           │                  │
    │    Multi-Head Attn    │ (residual)       │
    │           │           │                  │
    │           └─────┬─────┘                  │
    │                 + ←────────────────────┐ │
    │                 │                      │ │
    │           ┌─────┴─────┐                │ │
    │           │           │                │ │
    │           ↓           │                │ │
    │      LayerNorm        │ (residual)     │ │
    │           ↓           │                │ │
    │    Feed-Forward       │                │ │
    │           │           │                │ │
    │           └─────┬─────┘                │ │
    │                 + ←────────────────────┘ │
    │                 │                        │
    │              Output                      │
    └─────────────────────────────────────────┘
    """)
    
    # Parameters
    d_model = 64
    num_heads = 4
    d_ff = 256
    
    words = ["The", "network", "is", "down"]
    seq_len = len(words)
    
    # Simulated input embeddings + positional encoding
    np.random.seed(42)
    x = np.random.randn(seq_len, d_model) * 0.5
    
    print(f"\n📝 Configuration:")
    print(f"   d_model (embedding dim): {d_model}")
    print(f"   num_heads: {num_heads}")
    print(f"   d_ff (FFN hidden): {d_ff}")
    print(f"   Sequence: '{' '.join(words)}'")
    
    # Create and run transformer block
    block = TransformerBlock(d_model, num_heads, d_ff)
    
    print("\n" + "-"*50)
    print("FORWARD PASS")
    print("-"*50)
    
    output, attn_weights = block.forward(x)
    
    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Input embeddings
    im1 = axes[0, 0].imshow(x, cmap='RdBu', aspect='auto')
    axes[0, 0].set_xlabel('Dimension')
    axes[0, 0].set_ylabel('Position')
    axes[0, 0].set_yticks(range(len(words)))
    axes[0, 0].set_yticklabels(words)
    axes[0, 0].set_title('Input Embeddings')
    plt.colorbar(im1, ax=axes[0, 0])
    
    # Output embeddings
    im2 = axes[0, 1].imshow(output, cmap='RdBu', aspect='auto')
    axes[0, 1].set_xlabel('Dimension')
    axes[0, 1].set_ylabel('Position')
    axes[0, 1].set_yticks(range(len(words)))
    axes[0, 1].set_yticklabels(words)
    axes[0, 1].set_title('Output Embeddings\n(contextualized)')
    plt.colorbar(im2, ax=axes[0, 1])
    
    # Attention weights
    im3 = axes[1, 0].imshow(attn_weights, cmap='Blues')
    axes[1, 0].set_xticks(range(len(words)))
    axes[1, 0].set_yticks(range(len(words)))
    axes[1, 0].set_xticklabels(words)
    axes[1, 0].set_yticklabels(words)
    axes[1, 0].set_xlabel('Attends To')
    axes[1, 0].set_ylabel('Query')
    axes[1, 0].set_title('Attention Pattern')
    plt.colorbar(im3, ax=axes[1, 0])
    
    # Residual connection importance
    axes[1, 1].axis('off')
    residual_text = """
    WHY RESIDUAL CONNECTIONS?
    ═════════════════════════
    
    output = x + sublayer(x)
    
    Benefits:
    
    1. GRADIENT FLOW
       Gradients can flow directly through
       the skip connection, preventing
       vanishing gradients.
    
    2. IDENTITY LEARNING
       If sublayer learns to output 0,
       the block becomes identity.
       Easy to "do nothing" if needed.
    
    3. FEATURE REUSE
       Input features are preserved
       and refined, not replaced.
    
    4. DEEP NETWORKS
       Enables training 100+ layer
       Transformers (GPT-4 has 120 layers).
    
    ═════════════════════════
    
    Without residual connections,
    very deep Transformers would
    be nearly impossible to train!
    """
    axes[1, 1].text(0.1, 0.95, residual_text, transform=axes[1, 1].transAxes,
                    fontsize=10, verticalalignment='top', fontfamily='monospace')
    
    plt.tight_layout()
    plt.savefig('output_transformer_block.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_transformer_block.png")


def demo_stacked_blocks():
    """Demonstrate multiple stacked transformer blocks."""
    print("\n" + "="*60)
    print("STACKED TRANSFORMER BLOCKS")
    print("="*60)
    
    print("""
    Real Transformers stack many blocks:
    
    - BERT-base: 12 blocks
    - GPT-2: 12-48 blocks
    - GPT-3: 96 blocks
    - GPT-4: ~120 blocks (estimated)
    
    Each block refines the representation further.
    """)
    
    d_model = 32
    num_heads = 4
    d_ff = 128
    num_layers = 6
    
    words = ["Check", "server", "status"]
    seq_len = len(words)
    
    np.random.seed(42)
    x = np.random.randn(seq_len, d_model) * 0.5
    
    # Create and stack blocks
    blocks = [TransformerBlock(d_model, num_heads, d_ff) for _ in range(num_layers)]
    
    print(f"\n📝 Stacking {num_layers} transformer blocks...")
    
    representations = [x.copy()]
    current = x
    
    for i, block in enumerate(blocks):
        current, _ = block.forward(current, verbose=False)
        representations.append(current.copy())
        norm = np.linalg.norm(current)
        print(f"   Layer {i+1}: output norm = {norm:.2f}")
    
    # Visualize evolution of representations
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    axes = axes.flatten()
    
    layer_indices = [0, 1, 2, 3, 4, 5, 6]
    
    for ax_idx, layer_idx in enumerate(layer_indices):
        if ax_idx < len(axes):
            ax = axes[ax_idx]
            rep = representations[layer_idx]
            im = ax.imshow(rep, cmap='RdBu', aspect='auto', vmin=-2, vmax=2)
            ax.set_xlabel('Dimension')
            ax.set_ylabel('Token')
            ax.set_yticks(range(len(words)))
            ax.set_yticklabels(words)
            
            if layer_idx == 0:
                ax.set_title('Input')
            else:
                ax.set_title(f'After Block {layer_idx}')
    
    # Use last subplot for text
    axes[-1].axis('off')
    text = """
    LAYER PROGRESSION
    ═════════════════
    
    Layer 1-2:
    Low-level features
    (syntax, local patterns)
    
    Layer 3-4:
    Mid-level features
    (phrases, relationships)
    
    Layer 5-6:
    High-level features
    (semantics, task-specific)
    
    Each layer refines
    the representation!
    """
    axes[-1].text(0.1, 0.9, text, transform=axes[-1].transAxes,
                  fontsize=11, verticalalignment='top', fontfamily='monospace')
    
    plt.suptitle('Representation Evolution Through Transformer Layers', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_stacked_blocks.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_stacked_blocks.png")


def main():
    """Run transformer block demonstrations."""
    print("\n" + "🔄"*30)
    print("\n   TRANSFORMER BLOCK DEMONSTRATION")
    print("   Complete Architecture")
    print("\n" + "🔄"*30)
    
    demo_transformer_block()
    demo_stacked_blocks()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_transformer_block.png")
    print("   - output_stacked_blocks.png")
    print("\n💡 Key takeaways:")
    print("   1. Transformer block = Attention + FFN + Residuals + LayerNorm")
    print("   2. Residual connections enable deep networks")
    print("   3. Stacking blocks builds hierarchical representations")
    print("   4. Each layer refines features progressively\n")


if __name__ == "__main__":
    main()


