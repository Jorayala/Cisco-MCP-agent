#!/usr/bin/env python3
"""
Demo 5: Fine-Tuning and Transfer Learning
==========================================

This script demonstrates transfer learning concepts:
1. Pre-trained models and feature reuse
2. Freezing/unfreezing layers
3. Fine-tuning strategies

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def explain_transfer_learning():
    """Explain transfer learning concepts."""
    print("\n" + "="*60)
    print("TRANSFER LEARNING FUNDAMENTALS")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    TRANSFER LEARNING                             │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  WHY TRANSFER LEARNING?                                          │
    │  ──────────────────────                                          │
    │  • Training from scratch requires huge datasets                  │
    │  • Pre-trained models learned useful features                    │
    │  • Lower layers learn general features (edges, textures)        │
    │  • Higher layers learn task-specific features                    │
    │                                                                  │
    │  THE PROCESS:                                                    │
    │  ─────────────                                                   │
    │                                                                  │
    │  Step 1: Start with pre-trained model                           │
    │  ┌──────────────────────────────────────────┐                   │
    │  │  ResNet-50 trained on ImageNet          │                    │
    │  │  (1.2M images, 1000 classes)            │                    │
    │  └──────────────────────────────────────────┘                   │
    │                     │                                            │
    │                     ▼                                            │
    │  Step 2: Replace final layer for your task                       │
    │  ┌──────────────────────────────────────────┐                   │
    │  │  Keep: All conv layers (feature extractor)│                   │
    │  │  Remove: Final 1000-class classifier      │                   │
    │  │  Add: New classifier for your classes     │                   │
    │  └──────────────────────────────────────────┘                   │
    │                     │                                            │
    │                     ▼                                            │
    │  Step 3: Train on your data                                      │
    │  ┌──────────────────────────────────────────┐                   │
    │  │  Option A: Freeze all, train only head   │ (small data)      │
    │  │  Option B: Unfreeze gradually            │ (medium data)     │
    │  │  Option C: Fine-tune all with low LR     │ (large data)      │
    │  └──────────────────────────────────────────┘                   │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def demo_feature_hierarchy():
    """Visualize the feature hierarchy in pre-trained networks."""
    print("\n" + "="*60)
    print("FEATURE HIERARCHY IN DEEP NETWORKS")
    print("="*60)
    
    print("""
    Deep networks learn hierarchical features:
    
    Early Layers → General features (edges, colors, textures)
    Middle Layers → Parts and patterns
    Late Layers → Objects and concepts (task-specific)
    
    The earlier layers are more reusable across tasks!
    """)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Create layer visualization
    layers = [
        ('Input\nImage', 0.0, 'lightgray', 'Raw pixels'),
        ('Conv 1-2', 0.15, '#3498db', 'Edges, Gradients, Colors'),
        ('Conv 3-4', 0.35, '#2ecc71', 'Textures, Patterns'),
        ('Conv 5-6', 0.55, '#f1c40f', 'Parts, Shapes'),
        ('Conv 7-8', 0.75, '#e67e22', 'Objects, Concepts'),
        ('Classifier', 0.95, '#e74c3c', 'Task-specific classes'),
    ]
    
    transferability = [1.0, 0.95, 0.85, 0.7, 0.5, 0.2]
    
    for i, (name, x, color, desc) in enumerate(layers):
        # Layer box
        height = 0.6
        width = 0.12
        rect = plt.Rectangle((x - width/2, 0.2), width, height,
                              facecolor=color, edgecolor='black', linewidth=2)
        ax.add_patch(rect)
        
        # Layer name
        ax.text(x, 0.85, name, ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Description
        ax.text(x, 0.15, desc, ha='center', va='top', fontsize=8, style='italic')
        
        # Transferability bar
        bar_width = 0.08
        bar_height = transferability[i] * 0.5
        bar = plt.Rectangle((x - bar_width/2, -0.6), bar_width, bar_height,
                             facecolor='green', alpha=0.7, edgecolor='black')
        ax.add_patch(bar)
    
    # Arrow showing data flow
    ax.annotate('', xy=(0.9, 0.5), xytext=(0.1, 0.5),
                arrowprops=dict(arrowstyle='->', color='black', lw=2))
    
    # Labels
    ax.text(0.5, 0.95, 'Data Flow →', ha='center', fontsize=12)
    ax.text(0.5, -0.75, 'Transferability (how reusable for new tasks)', ha='center', fontsize=10)
    ax.text(-0.05, -0.35, 'High', fontsize=9, color='green')
    ax.text(-0.05, -0.55, 'Low', fontsize=9, color='green')
    
    ax.set_xlim(-0.1, 1.1)
    ax.set_ylim(-0.8, 1.0)
    ax.axis('off')
    ax.set_title('Feature Hierarchy: Earlier Layers Are More Transferable', fontsize=14)
    
    plt.tight_layout()
    plt.savefig('output_feature_hierarchy.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_feature_hierarchy.png")


def demo_fine_tuning_strategies():
    """Demonstrate different fine-tuning strategies."""
    print("\n" + "="*60)
    print("FINE-TUNING STRATEGIES")
    print("="*60)
    
    strategies = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                  FINE-TUNING STRATEGIES                          │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  STRATEGY 1: Feature Extraction (Freeze All)                    │
    │  ─────────────────────────────────────────────                   │
    │  • Freeze ALL pre-trained layers                                 │
    │  • Only train new classification head                            │
    │  • Best for: Small dataset, similar domain                       │
    │  • Fastest training, least risk of overfitting                   │
    │                                                                  │
    │  ┌───────────────────────────────────────────┐                  │
    │  │ Conv1 │ Conv2 │ Conv3 │ Conv4 │ NEW HEAD │                  │
    │  │  ❄️   │  ❄️   │  ❄️   │  ❄️   │   🔥    │                  │
    │  └───────────────────────────────────────────┘                  │
    │  ❄️ = Frozen (no gradient)  🔥 = Trainable                      │
    │                                                                  │
    │  STRATEGY 2: Gradual Unfreezing                                  │
    │  ─────────────────────────────                                   │
    │  • Start with frozen model, train head                           │
    │  • Gradually unfreeze from top to bottom                         │
    │  • Best for: Medium dataset                                      │
    │                                                                  │
    │  Epoch 1-5:  ❄️ ❄️ ❄️ ❄️ 🔥  (only head)                        │
    │  Epoch 6-10: ❄️ ❄️ ❄️ 🔥 🔥  (+ last conv block)                 │
    │  Epoch 11+:  ❄️ ❄️ 🔥 🔥 🔥  (+ more layers)                     │
    │                                                                  │
    │  STRATEGY 3: Discriminative Learning Rates                       │
    │  ──────────────────────────────────────────                      │
    │  • Different learning rate for each layer                        │
    │  • Lower LR for early layers (preserve general features)        │
    │  • Higher LR for later layers (adapt to task)                   │
    │                                                                  │
    │  ┌───────────────────────────────────────────┐                  │
    │  │ Conv1 │ Conv2 │ Conv3 │ Conv4 │  HEAD   │                   │
    │  │ lr/100│ lr/10 │  lr   │ lr×2  │  lr×10  │                   │
    │  └───────────────────────────────────────────┘                  │
    │                                                                  │
    │  STRATEGY 4: Full Fine-Tuning                                    │
    │  ────────────────────────────                                    │
    │  • Unfreeze all layers                                           │
    │  • Use very low learning rate                                    │
    │  • Best for: Large dataset, different domain                     │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(strategies)


def demo_learning_rate_comparison():
    """Compare learning rates for fine-tuning."""
    print("\n" + "="*60)
    print("LEARNING RATE SELECTION FOR FINE-TUNING")
    print("="*60)
    
    # Simulate training curves with different LRs
    epochs = 50
    
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    
    # Too high LR - unstable
    np.random.seed(42)
    loss_high = 0.8 + 0.5 * np.random.randn(epochs).cumsum() * 0.1
    loss_high = np.clip(loss_high, 0.3, 2)
    axes[0].plot(loss_high, 'r-', linewidth=2)
    axes[0].set_title('LR = 0.01 (Too High)\nUnstable, may diverge')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].grid(True, alpha=0.3)
    
    # Just right LR
    np.random.seed(42)
    loss_good = 0.8 * np.exp(-0.08 * np.arange(epochs)) + 0.1
    loss_good += np.random.randn(epochs) * 0.02
    axes[1].plot(loss_good, 'g-', linewidth=2)
    axes[1].set_title('LR = 1e-4 (Good)\nSmooth convergence')
    axes[1].set_xlabel('Epoch')
    axes[1].grid(True, alpha=0.3)
    
    # Too low LR - slow
    np.random.seed(42)
    loss_low = 0.8 * np.exp(-0.01 * np.arange(epochs)) + 0.3
    axes[2].plot(loss_low, 'b-', linewidth=2)
    axes[2].set_title('LR = 1e-6 (Too Low)\nVery slow learning')
    axes[2].set_xlabel('Epoch')
    axes[2].grid(True, alpha=0.3)
    
    plt.suptitle('Fine-Tuning: Use 10-100× Lower LR Than Training From Scratch', fontsize=12)
    plt.tight_layout()
    plt.savefig('output_fine_tuning_lr.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_fine_tuning_lr.png")


def demo_practical_tips():
    """Practical tips for fine-tuning."""
    print("\n" + "="*60)
    print("PRACTICAL FINE-TUNING TIPS")
    print("="*60)
    
    tips = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                  PRACTICAL TIPS                                  │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  1. START WITH FROZEN BACKBONE                                   │
    │     • Train only the head first                                  │
    │     • Validate that learning works                               │
    │     • Then consider unfreezing                                   │
    │                                                                  │
    │  2. LEARNING RATE GUIDELINES                                     │
    │     • Pre-trained layers: 1e-5 to 1e-4                          │
    │     • New layers: 1e-4 to 1e-3                                  │
    │     • Use warmup for first few epochs                            │
    │                                                                  │
    │  3. DATA AUGMENTATION                                            │
    │     • Essential for small datasets                               │
    │     • Use augmentations matching your domain                     │
    │     • Don't over-augment (may hurt)                             │
    │                                                                  │
    │  4. REGULARIZATION                                               │
    │     • Weight decay: 0.01 to 0.1                                  │
    │     • Dropout on new layers: 0.2 to 0.5                         │
    │     • Early stopping with patience                               │
    │                                                                  │
    │  5. BATCH SIZE                                                   │
    │     • Larger batches = more stable gradients                     │
    │     • Smaller batches = better generalization                    │
    │     • Common: 16-64 for fine-tuning                              │
    │                                                                  │
    │  6. WHEN TO FINE-TUNE MORE LAYERS?                               │
    │     • If validation loss plateaus                                │
    │     • If domain is very different from pre-training             │
    │     • If you have enough data to avoid overfitting              │
    │                                                                  │
    │  CONNECTION TO YOUR PROJECT:                                     │
    │  ────────────────────────────                                    │
    │  LLMs (GPT, Claude) used in LangGraph are pre-trained on        │
    │  massive text corpora. Fine-tuning (or prompting) adapts        │
    │  them to specific tasks like network management queries.        │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(tips)


def main():
    """Run all fine-tuning demonstrations."""
    print("\n" + "🧬"*30)
    print("\n   FINE-TUNING & TRANSFER LEARNING")
    print("   Adapting Pre-trained Models")
    print("\n" + "🧬"*30)
    
    explain_transfer_learning()
    demo_feature_hierarchy()
    demo_fine_tuning_strategies()
    demo_learning_rate_comparison()
    demo_practical_tips()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_feature_hierarchy.png")
    print("   - output_fine_tuning_lr.png")
    print("\n💡 Key takeaways:")
    print("   1. Transfer learning reuses pre-trained features")
    print("   2. Earlier layers are more general/transferable")
    print("   3. Start frozen, gradually unfreeze if needed")
    print("   4. Use lower LR than training from scratch\n")


if __name__ == "__main__":
    main()


