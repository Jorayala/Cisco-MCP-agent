#!/usr/bin/env python3
"""
Demo 1: Layer Functions - Understanding Each Layer's Purpose
=============================================================

This script demonstrates what each layer type does in a neural network:
1. Dense (Fully Connected) layers
2. Activation functions
3. Batch Normalization
4. Dropout

Perfect for explaining: "Let me show you exactly what happens to data
as it passes through each layer type..."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

# Check for PyTorch
try:
    import torch
    import torch.nn as nn
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("⚠️  PyTorch not installed. Running NumPy-only demo.")

np.random.seed(42)


def demo_dense_layer():
    """Demonstrate what a Dense/Linear layer does."""
    print("\n" + "="*60)
    print("DENSE (FULLY CONNECTED) LAYER")
    print("="*60)
    
    print("""
    Purpose: Transform input by learning weight combinations
    
    Operation: output = input × Weights + bias
    
    Each output neuron receives input from ALL input neurons.
    """)
    
    # Simple example
    input_data = np.array([[1.0, 2.0, 3.0]])  # 1 sample, 3 features
    
    # Weights and bias (normally learned, here we set manually)
    weights = np.array([
        [0.5, -0.3],   # weights for input 1 → outputs
        [0.2, 0.8],    # weights for input 2 → outputs
        [-0.1, 0.4]    # weights for input 3 → outputs
    ])
    bias = np.array([0.1, -0.2])
    
    # Dense layer computation
    output = input_data @ weights + bias
    
    print(f"   Input:   {input_data[0]}")
    print(f"   Weights shape: {weights.shape} (3 inputs → 2 outputs)")
    print(f"   Output:  {output[0]}")
    
    print("""
    Calculation for output[0]:
    y₁ = (1.0 × 0.5) + (2.0 × 0.2) + (3.0 × -0.1) + 0.1
       = 0.5 + 0.4 - 0.3 + 0.1 = 0.7
    """)
    
    # Visualize
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    
    # Input
    axes[0].bar(range(3), input_data[0], color='steelblue')
    axes[0].set_title('Input (3 features)')
    axes[0].set_xlabel('Feature Index')
    axes[0].set_ylabel('Value')
    
    # Weights heatmap
    im = axes[1].imshow(weights, cmap='RdBu', aspect='auto')
    axes[1].set_title('Weight Matrix')
    axes[1].set_xlabel('Output Neurons')
    axes[1].set_ylabel('Input Features')
    plt.colorbar(im, ax=axes[1])
    
    # Output
    axes[2].bar(range(2), output[0], color='coral')
    axes[2].set_title('Output (2 neurons)')
    axes[2].set_xlabel('Neuron Index')
    axes[2].set_ylabel('Value')
    
    plt.tight_layout()
    plt.savefig('output_dense_layer.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_dense_layer.png")


def demo_activation_functions():
    """Demonstrate different activation functions."""
    print("\n" + "="*60)
    print("ACTIVATION FUNCTIONS")
    print("="*60)
    
    print("""
    Purpose: Introduce non-linearity
    
    Without activation functions, a neural network is just
    a linear transformation (y = Wx + b), no matter how deep!
    """)
    
    # Input range
    x = np.linspace(-5, 5, 200)
    
    # Activation functions
    def relu(x):
        return np.maximum(0, x)
    
    def leaky_relu(x, alpha=0.1):
        return np.where(x > 0, x, alpha * x)
    
    def sigmoid(x):
        return 1 / (1 + np.exp(-x))
    
    def tanh(x):
        return np.tanh(x)
    
    def gelu(x):
        return 0.5 * x * (1 + np.tanh(np.sqrt(2/np.pi) * (x + 0.044715 * x**3)))
    
    activations = {
        'ReLU': (relu, 'Most common, fast, sparse'),
        'Leaky ReLU': (leaky_relu, 'Prevents dead neurons'),
        'Sigmoid': (sigmoid, 'Output 0-1, for probabilities'),
        'Tanh': (tanh, 'Output -1 to 1, zero-centered'),
        'GELU': (gelu, 'Used in Transformers'),
    }
    
    # Visualize
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    axes = axes.flatten()
    
    colors = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6', '#f39c12']
    
    for idx, (name, (func, desc)) in enumerate(activations.items()):
        ax = axes[idx]
        y = func(x)
        
        ax.plot(x, y, color=colors[idx], linewidth=2)
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(x=0, color='gray', linestyle='--', alpha=0.5)
        ax.set_title(f'{name}\n({desc})')
        ax.set_xlabel('Input')
        ax.set_ylabel('Output')
        ax.grid(True, alpha=0.3)
        ax.set_xlim(-5, 5)
    
    # Comparison in last plot
    ax = axes[5]
    for idx, (name, (func, _)) in enumerate(list(activations.items())[:4]):
        ax.plot(x, func(x), color=colors[idx], linewidth=2, label=name)
    ax.legend()
    ax.set_title('Comparison')
    ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    ax.axvline(x=0, color='gray', linestyle='--', alpha=0.5)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(-5, 5)
    
    plt.tight_layout()
    plt.savefig('output_activations.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_activations.png")
    
    # Show effect on data
    print("\n   Effect of ReLU on sample data:")
    sample = np.array([-2.0, -0.5, 0.0, 0.5, 2.0])
    print(f"   Input:  {sample}")
    print(f"   Output: {relu(sample)}")
    print("   Negative values become 0 (sparsity)")


def demo_batch_normalization():
    """Demonstrate Batch Normalization."""
    print("\n" + "="*60)
    print("BATCH NORMALIZATION")
    print("="*60)
    
    print("""
    Purpose: Normalize activations to stabilize training
    
    Steps:
    1. Compute batch mean: μ = mean(batch)
    2. Compute batch variance: σ² = var(batch)
    3. Normalize: x_norm = (x - μ) / √(σ² + ε)
    4. Scale and shift: y = γ × x_norm + β  (learned)
    """)
    
    # Simulate batch of activations (e.g., from previous layer)
    np.random.seed(42)
    batch_size = 64
    features = 10
    
    # Raw activations (different scales per feature)
    raw_activations = np.random.randn(batch_size, features)
    raw_activations[:, 0] *= 10  # Feature 0: large scale
    raw_activations[:, 1] += 5   # Feature 1: shifted mean
    raw_activations[:, 2] *= 0.1 # Feature 2: small scale
    
    # Batch normalization
    epsilon = 1e-5
    mean = raw_activations.mean(axis=0)
    var = raw_activations.var(axis=0)
    normalized = (raw_activations - mean) / np.sqrt(var + epsilon)
    
    print(f"\n   Before BatchNorm:")
    print(f"   Feature 0 - mean: {raw_activations[:,0].mean():.2f}, std: {raw_activations[:,0].std():.2f}")
    print(f"   Feature 1 - mean: {raw_activations[:,1].mean():.2f}, std: {raw_activations[:,1].std():.2f}")
    print(f"   Feature 2 - mean: {raw_activations[:,2].mean():.2f}, std: {raw_activations[:,2].std():.2f}")
    
    print(f"\n   After BatchNorm:")
    print(f"   Feature 0 - mean: {normalized[:,0].mean():.4f}, std: {normalized[:,0].std():.4f}")
    print(f"   Feature 1 - mean: {normalized[:,1].mean():.4f}, std: {normalized[:,1].std():.4f}")
    print(f"   Feature 2 - mean: {normalized[:,2].mean():.4f}, std: {normalized[:,2].std():.4f}")
    
    # Visualize
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    
    # Before normalization
    for i in range(3):
        axes[0, i].hist(raw_activations[:, i], bins=20, color='coral', alpha=0.7, edgecolor='black')
        axes[0, i].set_title(f'Feature {i} - Before BatchNorm')
        axes[0, i].set_xlabel('Activation Value')
        axes[0, i].axvline(x=0, color='black', linestyle='--')
    
    # After normalization
    for i in range(3):
        axes[1, i].hist(normalized[:, i], bins=20, color='steelblue', alpha=0.7, edgecolor='black')
        axes[1, i].set_title(f'Feature {i} - After BatchNorm')
        axes[1, i].set_xlabel('Activation Value')
        axes[1, i].axvline(x=0, color='black', linestyle='--')
        axes[1, i].set_xlim(-4, 4)
    
    plt.suptitle('Batch Normalization Effect: All features normalized to mean=0, std=1', fontsize=12)
    plt.tight_layout()
    plt.savefig('output_batchnorm.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_batchnorm.png")


def demo_dropout():
    """Demonstrate Dropout regularization."""
    print("\n" + "="*60)
    print("DROPOUT LAYER")
    print("="*60)
    
    print("""
    Purpose: Regularization - prevent overfitting
    
    During Training:
    - Randomly set neurons to 0 with probability p
    - Scale remaining neurons by 1/(1-p)
    
    During Inference:
    - Use all neurons (no dropout)
    """)
    
    np.random.seed(42)
    
    # Simulate layer activations
    activations = np.array([0.5, 0.8, 0.3, 0.9, 0.2, 0.7, 0.4, 0.6])
    dropout_rate = 0.5
    
    # Apply dropout
    mask = np.random.binomial(1, 1 - dropout_rate, activations.shape)
    dropped = activations * mask / (1 - dropout_rate)  # Scale to maintain expected value
    
    print(f"\n   Original activations:  {activations}")
    print(f"   Dropout mask (p=0.5):  {mask}")
    print(f"   After dropout:         {dropped}")
    print(f"\n   Note: Kept values are scaled by 2 (1/(1-0.5)) to maintain expected value")
    
    # Visualize multiple dropout applications
    fig, axes = plt.subplots(2, 3, figsize=(14, 7))
    
    original = np.ones((8, 8))
    axes[0, 0].imshow(original, cmap='Blues', vmin=0, vmax=1)
    axes[0, 0].set_title('Original (All Active)')
    axes[0, 0].axis('off')
    
    for idx in range(5):
        ax = axes.flatten()[idx + 1]
        mask = np.random.binomial(1, 1 - dropout_rate, (8, 8))
        ax.imshow(mask, cmap='Blues', vmin=0, vmax=1)
        ax.set_title(f'Dropout Sample {idx + 1}\n({mask.sum()}/64 active)')
        ax.axis('off')
    
    plt.suptitle(f'Dropout (p={dropout_rate}): Different neurons dropped each forward pass', fontsize=12)
    plt.tight_layout()
    plt.savefig('output_dropout.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_dropout.png")
    
    print("""
    Why Dropout Works:
    - Forces network to learn redundant representations
    - No single neuron can be relied upon
    - Acts like training an ensemble of networks
    - Only used during training, not inference!
    """)


def demo_complete_forward_pass():
    """Show a complete forward pass through multiple layers."""
    print("\n" + "="*60)
    print("COMPLETE FORWARD PASS")
    print("="*60)
    
    print("""
    Let's trace data through: Input → Dense → ReLU → Dense → Softmax
    """)
    
    np.random.seed(42)
    
    # Input: 4 features
    x = np.array([[1.0, 2.0, -1.0, 0.5]])
    
    # Layer 1: Dense (4 → 3)
    W1 = np.random.randn(4, 3) * 0.5
    b1 = np.zeros(3)
    z1 = x @ W1 + b1
    
    print(f"   Input x:         {x[0]}")
    print(f"   After Dense1:    {z1[0].round(3)}")
    
    # Activation: ReLU
    a1 = np.maximum(0, z1)
    print(f"   After ReLU:      {a1[0].round(3)}")
    
    # Layer 2: Dense (3 → 2) - for binary classification
    W2 = np.random.randn(3, 2) * 0.5
    b2 = np.zeros(2)
    z2 = a1 @ W2 + b2
    print(f"   After Dense2:    {z2[0].round(3)}")
    
    # Softmax
    exp_z = np.exp(z2 - np.max(z2))  # Numerical stability
    softmax = exp_z / exp_z.sum(axis=1, keepdims=True)
    print(f"   After Softmax:   {softmax[0].round(3)} (probabilities sum to 1)")
    
    # Visualize the flow
    fig, axes = plt.subplots(1, 5, figsize=(16, 3))
    
    data_stages = [
        (x[0], 'Input\n(4 features)', 'steelblue'),
        (z1[0], 'After Dense1\n(3 neurons)', 'coral'),
        (a1[0], 'After ReLU\n(negatives → 0)', 'green'),
        (z2[0], 'After Dense2\n(2 outputs)', 'purple'),
        (softmax[0], 'After Softmax\n(probabilities)', 'gold'),
    ]
    
    for ax, (data, title, color) in zip(axes, data_stages):
        ax.bar(range(len(data)), data, color=color, edgecolor='black')
        ax.set_title(title)
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    
    plt.suptitle('Data Transformation Through Neural Network Layers', fontsize=12)
    plt.tight_layout()
    plt.savefig('output_forward_pass.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_forward_pass.png")


def main():
    """Run all layer demonstrations."""
    print("\n" + "🧬"*30)
    print("\n   LAYER FUNCTIONS DEMONSTRATION")
    print("   Understanding Each Layer's Purpose")
    print("\n" + "🧬"*30)
    
    demo_dense_layer()
    demo_activation_functions()
    demo_batch_normalization()
    demo_dropout()
    demo_complete_forward_pass()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_dense_layer.png")
    print("   - output_activations.png")
    print("   - output_batchnorm.png")
    print("   - output_dropout.png")
    print("   - output_forward_pass.png")
    print("\n💡 Key takeaways:")
    print("   1. Dense layers learn weighted feature combinations")
    print("   2. Activations add non-linearity (essential!)")
    print("   3. BatchNorm stabilizes training")
    print("   4. Dropout prevents overfitting\n")


if __name__ == "__main__":
    main()


