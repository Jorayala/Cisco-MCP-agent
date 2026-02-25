#!/usr/bin/env python3
"""
Demo 2: Tokenization - How LLMs Process Text
==============================================

This script demonstrates tokenization concepts:
- Why tokenization matters
- Different tokenization approaches
- BPE (Byte Pair Encoding) algorithm

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt
from collections import Counter
import re

np.random.seed(42)


def explain_tokenization():
    """Explain why tokenization is important."""
    print("\n" + "="*60)
    print("WHY TOKENIZATION?")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    TOKENIZATION                                  │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  Problem: Neural networks work with numbers, not text           │
    │                                                                  │
    │  Solution: Convert text to token IDs                             │
    │                                                                  │
    │  "Hello world" → Tokenizer → [15496, 995] → Embedding → Vectors │
    │                                                                  │
    │  APPROACHES:                                                     │
    │  ───────────                                                     │
    │                                                                  │
    │  1. Character-level:                                             │
    │     "Hello" → ['H', 'e', 'l', 'l', 'o'] → [72, 101, 108, 108, 111]│
    │     ✓ Small vocabulary (~256)                                   │
    │     ✗ Very long sequences                                       │
    │     ✗ Hard to learn word meanings                               │
    │                                                                  │
    │  2. Word-level:                                                  │
    │     "Hello" → ["Hello"] → [42]                                  │
    │     ✓ Meaningful units                                          │
    │     ✗ Huge vocabulary (100K+ words)                             │
    │     ✗ Can't handle unknown words                                │
    │                                                                  │
    │  3. Subword (BPE, SentencePiece) - USED BY LLMs:               │
    │     "unhappiness" → ["un", "happiness"] → [348, 8234]           │
    │     ✓ Balanced vocabulary (32K-100K)                            │
    │     ✓ Handles unknown words                                     │
    │     ✓ Captures morphology                                       │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def simple_bpe_demo():
    """Demonstrate simplified BPE algorithm."""
    print("\n" + "="*60)
    print("BYTE PAIR ENCODING (BPE) ALGORITHM")
    print("="*60)
    
    print("""
    BPE learns the most common character pairs and merges them.
    
    Let's trace through a simple example:
    """)
    
    # Simplified corpus
    corpus = "low low low low low lower lower newest newest newest"
    
    print(f"   Corpus: '{corpus}'")
    
    # Initialize with characters
    words = corpus.split()
    word_freqs = Counter(words)
    
    # Add end-of-word marker
    vocab = {}
    for word, freq in word_freqs.items():
        chars = list(word) + ['</w>']
        vocab[' '.join(chars)] = freq
    
    print(f"\n   Initial vocabulary (characters + </w>):")
    for word, freq in vocab.items():
        print(f"      {word}: {freq}")
    
    # BPE iterations
    print("\n   BPE Merging Process:")
    print("   " + "-"*50)
    
    def get_pairs(vocab):
        pairs = Counter()
        for word, freq in vocab.items():
            symbols = word.split()
            for i in range(len(symbols) - 1):
                pairs[(symbols[i], symbols[i+1])] += freq
        return pairs
    
    def merge_vocab(pair, vocab):
        new_vocab = {}
        bigram = ' '.join(pair)
        replacement = ''.join(pair)
        
        for word, freq in vocab.items():
            new_word = word.replace(bigram, replacement)
            new_vocab[new_word] = freq
        
        return new_vocab
    
    num_merges = 5
    merges = []
    
    for i in range(num_merges):
        pairs = get_pairs(vocab)
        if not pairs:
            break
        
        best_pair = max(pairs, key=pairs.get)
        merges.append(best_pair)
        vocab = merge_vocab(best_pair, vocab)
        
        print(f"\n   Merge {i+1}: '{best_pair[0]}' + '{best_pair[1]}' → '{''.join(best_pair)}'")
        print(f"   New vocabulary:")
        for word, freq in vocab.items():
            print(f"      {word}: {freq}")
    
    print("\n   Final learned merges (subword vocabulary):")
    for i, merge in enumerate(merges, 1):
        print(f"      {i}. {''.join(merge)}")


def demo_tokenization_examples():
    """Show tokenization examples for different inputs."""
    print("\n" + "="*60)
    print("TOKENIZATION EXAMPLES")
    print("="*60)
    
    # Simulated tokenization (in practice, use tiktoken or transformers)
    examples = [
        ("Hello world!", ["Hello", " world", "!"]),
        ("The server CPU is at 85%", ["The", " server", " CPU", " is", " at", " 85", "%"]),
        ("unhappiness", ["un", "happiness"]),
        ("https://example.com", ["https", "://", "example", ".", "com"]),
        ("def hello():", ["def", " hello", "():", ""]),
        ("日本語テスト", ["日", "本", "語", "テ", "スト"]),
    ]
    
    print("\n   Examples of subword tokenization:")
    print("   " + "-"*60)
    
    for text, tokens in examples:
        print(f"\n   Input: '{text}'")
        print(f"   Tokens: {tokens}")
        print(f"   Token count: {len([t for t in tokens if t])}")
    
    print("""
    
    Key Observations:
    ─────────────────
    • Common words often stay whole: "Hello", "world"
    • Spaces are often attached to following word: " server"
    • Rare words are split: "unhappiness" → "un" + "happiness"
    • Numbers may be split: "85" could be one or two tokens
    • Special characters often separate: "https" "://" 
    • Non-English text may be split more: each character or small groups
    """)


def visualize_token_count():
    """Visualize how different texts tokenize."""
    print("\n" + "="*60)
    print("TOKEN COUNT VISUALIZATION")
    print("="*60)
    
    # Simulated token counts for different text types
    examples = {
        "English prose": (100, 75),  # (chars, tokens)
        "Technical docs": (100, 85),
        "Code (Python)": (100, 90),
        "JSON/XML": (100, 110),
        "URLs": (100, 95),
        "Chinese text": (100, 95),
        "Mixed lang": (100, 100),
    }
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    texts = list(examples.keys())
    chars = [examples[t][0] for t in texts]
    tokens = [examples[t][1] for t in texts]
    ratios = [t/c for c, t in zip(chars, tokens)]
    
    x = np.arange(len(texts))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, chars, width, label='Characters', color='steelblue')
    bars2 = ax.bar(x + width/2, tokens, width, label='Tokens', color='coral')
    
    ax.set_ylabel('Count (per 100 chars)')
    ax.set_title('Character vs Token Count by Text Type')
    ax.set_xticks(x)
    ax.set_xticklabels(texts, rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add ratio labels
    for i, (bar, ratio) in enumerate(zip(bars2, ratios)):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                f'{ratio:.2f}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('output_tokenization.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_tokenization.png")
    
    print("""
    Token/Character Ratio Insights:
    ──────────────────────────────
    • English prose: ~0.75 (efficient, common words)
    • Code: ~0.90 (more symbols, specific syntax)
    • JSON/XML: ~1.10 (many special characters)
    • Non-English: Higher ratio (less in training data)
    
    Cost Implication:
    LLM APIs charge per token, not per character!
    """)


def main():
    """Run all tokenization demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   TOKENIZATION DEMONSTRATION")
    print("   How LLMs Process Text")
    print("\n" + "🤖"*30)
    
    explain_tokenization()
    simple_bpe_demo()
    demo_tokenization_examples()
    visualize_token_count()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_tokenization.png")
    print("\n💡 Key takeaways:")
    print("   1. Tokenization converts text to numbers")
    print("   2. Subword tokenization (BPE) balances vocabulary size and coverage")
    print("   3. Different text types have different token efficiencies")
    print("   4. Token count affects API costs and context limits\n")


if __name__ == "__main__":
    main()


