#!/usr/bin/env python3
"""
Demo 3: LLM Inference and Text Generation
==========================================

This script demonstrates how LLMs generate text:
- Autoregressive generation
- Sampling strategies (temperature, top-k, top-p)
- Greedy vs sampling

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def softmax(x, temperature=1.0):
    """Softmax with temperature."""
    x = x / temperature
    exp_x = np.exp(x - np.max(x))
    return exp_x / np.sum(exp_x)


def demo_autoregressive_generation():
    """Demonstrate autoregressive text generation."""
    print("\n" + "="*60)
    print("AUTOREGRESSIVE GENERATION")
    print("="*60)
    
    print("""
    LLMs generate text ONE TOKEN AT A TIME:
    
    Input:  "The capital of France is"
                    ↓
    Step 1: Predict next token → "Paris" (highest prob)
                    ↓
    Input:  "The capital of France is Paris"
                    ↓
    Step 2: Predict next token → "." (highest prob)
                    ↓
    Input:  "The capital of France is Paris."
                    ↓
    Step 3: Continue until <END> or max length
    
    This is called AUTOREGRESSIVE because each prediction
    depends on all previous tokens.
    """)
    
    # Simulate token generation
    prompt = "The server"
    vocabulary = ["is", "CPU", "running", "down", "memory", "at", ".", "slow"]
    
    # Simulated logits at each step
    generation_steps = [
        (["is", "CPU", "running"], [0.4, 0.3, 0.2]),  # probabilities
        (["running", "at", "down"], [0.35, 0.35, 0.2]),
        (["slow", "at", "down"], [0.45, 0.3, 0.15]),
        ([".", "!", "..."], [0.6, 0.2, 0.1]),
    ]
    
    print(f"\n   Prompt: '{prompt}'")
    print("\n   Generation trace (greedy - always pick highest prob):")
    
    generated = prompt
    for i, (candidates, probs) in enumerate(generation_steps, 1):
        best = candidates[0]
        generated += " " + best
        print(f"   Step {i}: {candidates} with probs {probs} → '{best}'")
    
    print(f"\n   Final output: '{generated}'")


def demo_sampling_strategies():
    """Demonstrate different sampling strategies."""
    print("\n" + "="*60)
    print("SAMPLING STRATEGIES")
    print("="*60)
    
    # Simulated vocabulary and logits
    vocab = ["Paris", "Lyon", "France", "city", "capital", "the", "is", "a"]
    logits = np.array([3.0, 1.5, 1.0, 0.8, 0.5, 0.3, 0.2, 0.1])
    
    print(f"\n   Vocabulary: {vocab}")
    print(f"   Raw logits: {logits}")
    
    # 1. Greedy
    print("\n   1. GREEDY DECODING:")
    probs = softmax(logits)
    print(f"      Always select highest prob token")
    print(f"      Selected: '{vocab[np.argmax(probs)]}' (prob: {probs[0]:.3f})")
    
    # 2. Temperature
    print("\n   2. TEMPERATURE SAMPLING:")
    for temp in [0.5, 1.0, 2.0]:
        probs = softmax(logits, temperature=temp)
        print(f"\n      Temperature = {temp}:")
        for w, p in zip(vocab[:4], probs[:4]):
            bar = "█" * int(p * 30)
            print(f"         {w:10s}: {p:.3f} {bar}")
        print(f"         T<1: Sharper (more confident)")
        print(f"         T>1: Flatter (more random)") if temp > 1 else None
    
    # 3. Top-K
    print("\n   3. TOP-K SAMPLING:")
    k = 3
    probs = softmax(logits)
    top_k_indices = np.argsort(probs)[-k:][::-1]
    top_k_probs = probs[top_k_indices]
    top_k_probs = top_k_probs / top_k_probs.sum()  # renormalize
    
    print(f"      K = {k} (only consider top {k} tokens)")
    for idx, p in zip(top_k_indices, top_k_probs):
        print(f"         {vocab[idx]:10s}: {p:.3f}")
    
    # 4. Top-P (Nucleus)
    print("\n   4. TOP-P (NUCLEUS) SAMPLING:")
    p_threshold = 0.9
    probs = softmax(logits)
    sorted_indices = np.argsort(probs)[::-1]
    sorted_probs = probs[sorted_indices]
    cumsum = np.cumsum(sorted_probs)
    
    cutoff_idx = np.searchsorted(cumsum, p_threshold) + 1
    nucleus_indices = sorted_indices[:cutoff_idx]
    
    print(f"      P = {p_threshold} (tokens covering {p_threshold*100}% probability mass)")
    print(f"      Selected tokens: {[vocab[i] for i in nucleus_indices]}")
    
    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    temperatures = [0.5, 1.0, 2.0]
    colors = ['#2ecc71', '#3498db', '#e74c3c']
    
    # Temperature comparison
    ax = axes[0, 0]
    x = np.arange(len(vocab))
    width = 0.25
    for i, temp in enumerate(temperatures):
        probs = softmax(logits, temperature=temp)
        ax.bar(x + i*width, probs, width, label=f'T={temp}', alpha=0.8)
    ax.set_xticks(x + width)
    ax.set_xticklabels(vocab, rotation=45, ha='right')
    ax.set_ylabel('Probability')
    ax.set_title('Temperature Effect on Distribution')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    # Entropy over temperature
    ax = axes[0, 1]
    temps = np.linspace(0.1, 3.0, 50)
    entropies = []
    for t in temps:
        p = softmax(logits, temperature=t)
        entropy = -np.sum(p * np.log(p + 1e-10))
        entropies.append(entropy)
    ax.plot(temps, entropies, 'b-', linewidth=2)
    ax.axvline(x=1.0, color='red', linestyle='--', label='T=1 (original)')
    ax.set_xlabel('Temperature')
    ax.set_ylabel('Entropy (randomness)')
    ax.set_title('Higher Temperature = Higher Entropy')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Top-K visualization
    ax = axes[1, 0]
    k_values = [1, 3, 5, 8]
    for k in k_values:
        probs = softmax(logits)
        mask = np.zeros_like(probs)
        top_k_idx = np.argsort(probs)[-k:]
        mask[top_k_idx] = probs[top_k_idx]
        mask = mask / mask.sum()
        ax.bar(x + k_values.index(k)*0.2, mask, 0.2, label=f'K={k}', alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(vocab, rotation=45, ha='right')
    ax.set_ylabel('Probability (renormalized)')
    ax.set_title('Top-K Sampling')
    ax.legend()
    
    # Top-P visualization
    ax = axes[1, 1]
    probs = softmax(logits)
    sorted_idx = np.argsort(probs)[::-1]
    sorted_probs = probs[sorted_idx]
    cumsum = np.cumsum(sorted_probs)
    
    ax.bar(range(len(vocab)), sorted_probs, color='steelblue', alpha=0.7, label='Probability')
    ax.plot(range(len(vocab)), cumsum, 'r-o', label='Cumulative', linewidth=2)
    ax.axhline(y=0.9, color='green', linestyle='--', label='P=0.9 threshold')
    ax.set_xticks(range(len(vocab)))
    ax.set_xticklabels([vocab[i] for i in sorted_idx], rotation=45, ha='right')
    ax.set_ylabel('Probability')
    ax.set_title('Top-P (Nucleus) Sampling')
    ax.legend()
    
    plt.tight_layout()
    plt.savefig('output_sampling.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_sampling.png")


def demo_generation_comparison():
    """Compare outputs from different sampling strategies."""
    print("\n" + "="*60)
    print("GENERATION COMPARISON")
    print("="*60)
    
    comparison = """
    ┌─────────────────────────────────────────────────────────────────┐
    │              SAMPLING STRATEGY COMPARISON                        │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  GREEDY (temperature=0):                                         │
    │  ─────────────────────────                                       │
    │  "The capital of France is Paris. It is the largest city..."   │
    │  ✓ Deterministic, consistent                                    │
    │  ✗ Can be repetitive, boring                                    │
    │  Use: Factual tasks, structured output                           │
    │                                                                  │
    │  LOW TEMPERATURE (0.3):                                          │
    │  ──────────────────────                                          │
    │  "The capital of France is Paris. Known for the Eiffel..."      │
    │  ✓ Mostly coherent, slight variation                            │
    │  Use: Code generation, technical writing                         │
    │                                                                  │
    │  MEDIUM TEMPERATURE (0.7):                                       │
    │  ─────────────────────────                                       │
    │  "The capital of France is Paris, a beautiful city renowned..." │
    │  ✓ Good balance of coherence and creativity                     │
    │  Use: General conversation, creative writing                     │
    │                                                                  │
    │  HIGH TEMPERATURE (1.5):                                         │
    │  ────────────────────────                                        │
    │  "The capital of France is Paris, where dreamers wander..."     │
    │  ✓ Creative, unexpected                                         │
    │  ✗ May lose coherence                                           │
    │  Use: Brainstorming, poetry                                      │
    │                                                                  │
    │  RECOMMENDED SETTINGS:                                           │
    │  ─────────────────────                                           │
    │  • Factual/Code: temperature=0-0.3                              │
    │  • Conversation: temperature=0.7, top_p=0.9                     │
    │  • Creative: temperature=0.9-1.2, top_p=0.95                    │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(comparison)


def main():
    """Run all inference demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   LLM INFERENCE DEMONSTRATION")
    print("   Text Generation Strategies")
    print("\n" + "🤖"*30)
    
    demo_autoregressive_generation()
    demo_sampling_strategies()
    demo_generation_comparison()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_sampling.png")
    print("\n💡 Key takeaways:")
    print("   1. LLMs generate one token at a time (autoregressive)")
    print("   2. Temperature controls randomness")
    print("   3. Top-K/Top-P filter unlikely tokens")
    print("   4. Choose sampling based on task requirements\n")


if __name__ == "__main__":
    main()


