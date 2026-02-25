#!/usr/bin/env python3
"""
Demo 2: Multi-Head Attention
=============================

This script demonstrates multi-head attention, showing how multiple
attention patterns are computed in parallel.

Perfect for explaining: "Multi-head attention allows the model to
attend to different types of relationships simultaneously..."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def softmax(x, axis=-1):
    """Numerically stable softmax."""
    exp_x = np.exp(x - np.max(x, axis=axis, keepdims=True))
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def single_head_attention(Q, K, V):
    """Single head attention computation."""
    d_k = K.shape[-1]
    scores = Q @ K.T / np.sqrt(d_k)
    weights = softmax(scores, axis=-1)
    output = weights @ V
    return output, weights


class MultiHeadAttention:
    """
    Multi-Head Attention implementation from scratch.
    
    The key idea: Run multiple attention operations in parallel,
    each with its own learned projection matrices.
    """
    
    def __init__(self, d_model, num_heads):
        self.d_model = d_model
        self.num_heads = num_heads
        self.d_k = d_model // num_heads  # Dimension per head
        
        # Initialize projection matrices for each head
        np.random.seed(42)
        self.W_q = [np.random.randn(d_model, self.d_k) * 0.3 for _ in range(num_heads)]
        self.W_k = [np.random.randn(d_model, self.d_k) * 0.3 for _ in range(num_heads)]
        self.W_v = [np.random.randn(d_model, self.d_k) * 0.3 for _ in range(num_heads)]
        
        # Output projection
        self.W_o = np.random.randn(num_heads * self.d_k, d_model) * 0.3
        
    def forward(self, X, verbose=True):
        """
        Forward pass through multi-head attention.
        
        Args:
            X: Input sequence (seq_len, d_model)
        
        Returns:
            output: Multi-head attention output (seq_len, d_model)
            all_weights: Attention weights for each head
        """
        seq_len = X.shape[0]
        
        head_outputs = []
        all_weights = []
        
        if verbose:
            print(f"   Input shape: {X.shape}")
            print(f"   Number of heads: {self.num_heads}")
            print(f"   Dimension per head: {self.d_k}")
        
        # Process each head
        for h in range(self.num_heads):
            # Project to Q, K, V for this head
            Q_h = X @ self.W_q[h]
            K_h = X @ self.W_k[h]
            V_h = X @ self.W_v[h]
            
            # Compute attention for this head
            output_h, weights_h = single_head_attention(Q_h, K_h, V_h)
            
            head_outputs.append(output_h)
            all_weights.append(weights_h)
            
            if verbose:
                print(f"\n   Head {h+1}:")
                print(f"      Q shape: {Q_h.shape}, K shape: {K_h.shape}, V shape: {V_h.shape}")
        
        # Concatenate all heads
        concat = np.concatenate(head_outputs, axis=-1)
        if verbose:
            print(f"\n   Concatenated shape: {concat.shape}")
        
        # Final linear projection
        output = concat @ self.W_o
        if verbose:
            print(f"   Output shape: {output.shape}")
        
        return output, all_weights


def demo_multi_head():
    """Demonstrate multi-head attention."""
    print("\n" + "="*60)
    print("MULTI-HEAD ATTENTION")
    print("="*60)
    
    print("""
    Key Idea: Multiple attention patterns in parallel
    
    Each head can learn to attend to different things:
    - Head 1: Previous/next word patterns
    - Head 2: Subject-verb relationships
    - Head 3: Semantic similarity
    - Head 4: Long-range dependencies
    """)
    
    # Example sentence
    words = ["The", "cat", "sat", "on", "the", "mat"]
    seq_len = len(words)
    d_model = 8
    num_heads = 4
    
    # Simulated embeddings
    np.random.seed(42)
    X = np.random.randn(seq_len, d_model) * 0.5
    
    print(f"\n📝 Sentence: '{' '.join(words)}'")
    print(f"   Sequence length: {seq_len}")
    print(f"   Model dimension: {d_model}")
    print(f"   Number of heads: {num_heads}")
    print(f"   Dimension per head: {d_model // num_heads}")
    
    # Create multi-head attention
    mha = MultiHeadAttention(d_model, num_heads)
    
    print("\n" + "-"*50)
    print("FORWARD PASS")
    print("-"*50)
    
    output, all_weights = mha.forward(X)
    
    # Visualize attention patterns for each head
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    
    head_descriptions = [
        "Head 1: May capture local patterns",
        "Head 2: May capture distant relationships",
        "Head 3: May focus on specific positions",
        "Head 4: May distribute attention broadly"
    ]
    
    for h, (ax, weights, desc) in enumerate(zip(axes, all_weights, head_descriptions)):
        im = ax.imshow(weights, cmap='Blues', vmin=0, vmax=weights.max())
        ax.set_xticks(range(len(words)))
        ax.set_yticks(range(len(words)))
        ax.set_xticklabels(words, rotation=45, ha='right')
        ax.set_yticklabels(words)
        ax.set_xlabel('Key (attends to)')
        ax.set_ylabel('Query')
        ax.set_title(desc)
        plt.colorbar(im, ax=ax, fraction=0.046)
    
    plt.suptitle('Multi-Head Attention: Different Heads Learn Different Patterns', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_multi_head_attention.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_multi_head_attention.png")


def demo_head_specialization():
    """Show how different heads specialize."""
    print("\n" + "="*60)
    print("HEAD SPECIALIZATION")
    print("="*60)
    
    print("""
    Research shows that attention heads learn specialized roles:
    
    ┌────────────────────────────────────────────────────────────┐
    │                 HEAD SPECIALIZATION                         │
    ├────────────────────────────────────────────────────────────┤
    │                                                             │
    │  Positional Heads:                                          │
    │  - Attend to previous/next token                            │
    │  - Fixed offset patterns                                    │
    │                                                             │
    │  Syntactic Heads:                                           │
    │  - Subject → Verb                                           │
    │  - Noun → Adjective                                         │
    │  - Opening → Closing brackets                               │
    │                                                             │
    │  Rare Token Heads:                                          │
    │  - Attend to punctuation                                    │
    │  - Special tokens (BOS, EOS)                                │
    │                                                             │
    │  Semantic Heads:                                            │
    │  - Similar words attend to each other                       │
    │  - Coreference (pronouns → antecedents)                    │
    │                                                             │
    │  Broad Attention Heads:                                     │
    │  - Distribute attention evenly                              │
    │  - Background context                                       │
    │                                                             │
    └────────────────────────────────────────────────────────────┘
    """)
    
    # Simulate specialized attention patterns
    words = ["The", "big", "cat", "chased", "the", "mouse"]
    n = len(words)
    
    # Simulate different head patterns
    patterns = {
        'Previous Word': np.eye(n, k=-1) + np.eye(n) * 0.3,
        'Subject→Verb': np.zeros((n, n)),
        'Adjective→Noun': np.zeros((n, n)),
        'Broad Context': np.ones((n, n)) / n,
    }
    
    # Subject-Verb pattern
    patterns['Subject→Verb'][3, 2] = 1.0  # "chased" attends to "cat"
    patterns['Subject→Verb'][3, 5] = 0.8  # "chased" attends to "mouse"
    patterns['Subject→Verb'] = patterns['Subject→Verb'] / (patterns['Subject→Verb'].sum(axis=1, keepdims=True) + 1e-9)
    patterns['Subject→Verb'] = np.nan_to_num(patterns['Subject→Verb'])
    
    # Adjective-Noun pattern
    patterns['Adjective→Noun'][2, 1] = 1.0  # "cat" attends to "big"
    patterns['Adjective→Noun'] = patterns['Adjective→Noun'] / (patterns['Adjective→Noun'].sum(axis=1, keepdims=True) + 1e-9)
    patterns['Adjective→Noun'] = np.nan_to_num(patterns['Adjective→Noun'])
    
    # Normalize previous word pattern
    patterns['Previous Word'] = patterns['Previous Word'] / (patterns['Previous Word'].sum(axis=1, keepdims=True) + 1e-9)
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    
    for ax, (name, pattern) in zip(axes, patterns.items()):
        im = ax.imshow(pattern, cmap='Blues', vmin=0, vmax=pattern.max() if pattern.max() > 0 else 1)
        ax.set_xticks(range(n))
        ax.set_yticks(range(n))
        ax.set_xticklabels(words, rotation=45, ha='right')
        ax.set_yticklabels(words)
        ax.set_title(name)
        ax.set_xlabel('Attends To')
        ax.set_ylabel('Query')
    
    plt.suptitle('Different Heads Learn Different Attention Patterns\n(Simulated Examples)', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_head_specialization.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_head_specialization.png")


def main():
    """Run all multi-head attention demonstrations."""
    print("\n" + "🔄"*30)
    print("\n   MULTI-HEAD ATTENTION DEMONSTRATION")
    print("   Parallel Attention Patterns")
    print("\n" + "🔄"*30)
    
    demo_multi_head()
    demo_head_specialization()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_multi_head_attention.png")
    print("   - output_head_specialization.png")
    print("\n💡 Key takeaways:")
    print("   1. Multiple heads run attention in parallel")
    print("   2. Each head has its own Q, K, V projections")
    print("   3. Heads specialize in different patterns")
    print("   4. Outputs are concatenated and projected\n")


if __name__ == "__main__":
    main()


