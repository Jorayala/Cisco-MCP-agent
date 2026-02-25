#!/usr/bin/env python3
"""
Demo 3: DNN Architectures - Building Different Network Types
=============================================================

This script demonstrates different neural network architectures:
1. Multi-Layer Perceptron (MLP)
2. Convolutional Neural Network (CNN) concepts
3. Residual connections (skip connections)

Perfect for explaining: "Let me show you how different architectures
are designed for different types of problems..."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def demo_mlp_architecture():
    """Demonstrate Multi-Layer Perceptron architecture."""
    print("\n" + "="*60)
    print("MULTI-LAYER PERCEPTRON (MLP)")
    print("="*60)
    
    print("""
    Architecture: Fully connected layers stacked together
    
    Input → Dense → ReLU → Dense → ReLU → ... → Dense → Output
    
    Characteristics:
    - Every neuron connected to every neuron in adjacent layers
    - Good for tabular data, feature combinations
    - Can learn any function (universal approximator)
    - Many parameters (can overfit)
    """)
    
    # Simulate MLP forward pass visualization
    layer_sizes = [4, 8, 6, 4, 2]  # Architecture
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Draw neurons and connections
    layer_positions = np.linspace(0, 1, len(layer_sizes))
    
    for layer_idx, (size, x_pos) in enumerate(zip(layer_sizes, layer_positions)):
        y_positions = np.linspace(0.1, 0.9, size)
        
        # Draw neurons
        for y in y_positions:
            circle = plt.Circle((x_pos, y), 0.02, color='steelblue', zorder=5)
            ax.add_patch(circle)
        
        # Draw connections to next layer
        if layer_idx < len(layer_sizes) - 1:
            next_size = layer_sizes[layer_idx + 1]
            next_x = layer_positions[layer_idx + 1]
            next_y_positions = np.linspace(0.1, 0.9, next_size)
            
            for y1 in y_positions:
                for y2 in next_y_positions:
                    ax.plot([x_pos, next_x], [y1, y2], 'gray', alpha=0.2, linewidth=0.5)
    
    # Labels
    for i, (size, x_pos) in enumerate(zip(layer_sizes, layer_positions)):
        label = f"Layer {i}\n({size} neurons)"
        if i == 0:
            label = f"Input\n({size} features)"
        elif i == len(layer_sizes) - 1:
            label = f"Output\n({size} classes)"
        ax.text(x_pos, -0.05, label, ha='center', fontsize=10)
    
    ax.set_xlim(-0.1, 1.1)
    ax.set_ylim(-0.15, 1)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('Multi-Layer Perceptron (MLP)\nFully Connected Architecture', fontsize=14)
    
    plt.tight_layout()
    plt.savefig('output_mlp_architecture.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_mlp_architecture.png")
    
    # Calculate parameters
    total_params = 0
    for i in range(len(layer_sizes) - 1):
        params = layer_sizes[i] * layer_sizes[i+1] + layer_sizes[i+1]  # weights + biases
        total_params += params
        print(f"   Layer {i}→{i+1}: {layer_sizes[i]}×{layer_sizes[i+1]} + {layer_sizes[i+1]} = {params} params")
    print(f"   Total: {total_params} parameters")


def demo_cnn_concepts():
    """Demonstrate CNN concepts with visualizations."""
    print("\n" + "="*60)
    print("CONVOLUTIONAL NEURAL NETWORK (CNN) CONCEPTS")
    print("="*60)
    
    print("""
    Key Innovation: Convolution operation extracts local features
    
    Instead of connecting every pixel to every neuron:
    - Use small filters (e.g., 3×3) that slide across the image
    - Same filter applied everywhere = weight sharing
    - Dramatically fewer parameters than MLP for images
    """)
    
    # Create a simple image-like input
    np.random.seed(42)
    image = np.zeros((8, 8))
    # Add an edge pattern
    image[2:6, 3] = 1
    image[2:6, 4] = 1
    
    # Define filters
    filters = {
        'Vertical Edge': np.array([[-1, 0, 1],
                                    [-1, 0, 1],
                                    [-1, 0, 1]]),
        'Horizontal Edge': np.array([[-1, -1, -1],
                                       [0, 0, 0],
                                       [1, 1, 1]]),
        'Blur': np.array([[1, 1, 1],
                          [1, 1, 1],
                          [1, 1, 1]]) / 9,
    }
    
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    
    # Original image
    axes[0, 0].imshow(image, cmap='gray')
    axes[0, 0].set_title('Input Image')
    axes[0, 0].axis('off')
    
    # Filters and their outputs
    for idx, (name, kernel) in enumerate(filters.items()):
        # Show filter
        axes[0, idx + 1].imshow(kernel, cmap='RdBu', vmin=-1, vmax=1)
        axes[0, idx + 1].set_title(f'Filter: {name}')
        for i in range(3):
            for j in range(3):
                axes[0, idx + 1].text(j, i, f'{kernel[i,j]:.1f}', 
                                      ha='center', va='center', fontsize=8)
        axes[0, idx + 1].axis('off')
        
        # Apply convolution (valid padding)
        output = np.zeros((6, 6))
        for i in range(6):
            for j in range(6):
                output[i, j] = np.sum(image[i:i+3, j:j+3] * kernel)
        
        # Show output
        axes[1, idx + 1].imshow(output, cmap='RdBu')
        axes[1, idx + 1].set_title(f'After {name}')
        axes[1, idx + 1].axis('off')
    
    # Explain convolution process
    axes[1, 0].axis('off')
    explanation = """
    Convolution Process:
    
    1. Slide filter over image
    2. At each position:
       - Multiply filter × patch
       - Sum all products
       - Store result
    
    Benefits:
    - Local patterns detected
    - Translation equivariant
    - Parameter efficient
    """
    axes[1, 0].text(0.1, 0.9, explanation, transform=axes[1, 0].transAxes,
                    fontsize=10, verticalalignment='top', fontfamily='monospace')
    
    plt.suptitle('Convolution: Filters Extract Different Features', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_cnn_convolution.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_cnn_convolution.png")


def demo_pooling():
    """Demonstrate pooling operations."""
    print("\n" + "="*60)
    print("POOLING LAYERS")
    print("="*60)
    
    print("""
    Purpose: Reduce spatial dimensions while keeping important information
    
    Types:
    - Max Pooling: Take maximum value in each region
    - Average Pooling: Take average value in each region
    """)
    
    # Create feature map
    np.random.seed(42)
    feature_map = np.random.randint(0, 10, (4, 4))
    
    # Max pooling 2x2
    max_pooled = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            max_pooled[i, j] = feature_map[i*2:(i+1)*2, j*2:(j+1)*2].max()
    
    # Average pooling 2x2
    avg_pooled = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            avg_pooled[i, j] = feature_map[i*2:(i+1)*2, j*2:(j+1)*2].mean()
    
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    
    # Original
    im0 = axes[0].imshow(feature_map, cmap='Blues')
    axes[0].set_title(f'Input Feature Map (4×4)\nTotal: {feature_map.size} values')
    for i in range(4):
        for j in range(4):
            axes[0].text(j, i, str(feature_map[i, j]), ha='center', va='center', fontsize=12)
    
    # Max pooling
    axes[1].imshow(max_pooled, cmap='Blues')
    axes[1].set_title(f'Max Pooling 2×2 (2×2)\n{max_pooled.size} values')
    for i in range(2):
        for j in range(2):
            axes[1].text(j, i, f'{int(max_pooled[i, j])}', ha='center', va='center', fontsize=14)
    
    # Average pooling
    axes[2].imshow(avg_pooled, cmap='Blues')
    axes[2].set_title(f'Average Pooling 2×2 (2×2)\n{avg_pooled.size} values')
    for i in range(2):
        for j in range(2):
            axes[2].text(j, i, f'{avg_pooled[i, j]:.1f}', ha='center', va='center', fontsize=14)
    
    for ax in axes:
        ax.axis('off')
    
    plt.suptitle('Pooling: Reduces Dimensions by 4× (2×2 pooling)', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_pooling.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_pooling.png")


def demo_residual_connections():
    """Demonstrate residual/skip connections."""
    print("\n" + "="*60)
    print("RESIDUAL CONNECTIONS (Skip Connections)")
    print("="*60)
    
    print("""
    The Problem: Very deep networks suffer from:
    - Vanishing gradients (gradients become tiny)
    - Degradation (adding layers hurts performance)
    
    The Solution: Residual connections (ResNet, 2015)
    
    Instead of learning: H(x)
    Learn the residual: F(x) = H(x) - x
    Output: F(x) + x
    
    Benefits:
    - Gradients flow directly through skip connection
    - Easy to learn identity if needed (F(x) = 0)
    - Enables very deep networks (100+ layers)
    """)
    
    # Simulate gradient flow comparison
    np.random.seed(42)
    layers = 20
    
    # Without skip connections (gradients diminish)
    gradient_no_skip = [1.0]
    for _ in range(layers):
        # Each layer reduces gradient by some factor
        gradient_no_skip.append(gradient_no_skip[-1] * 0.8)
    
    # With skip connections (gradients preserved)
    gradient_with_skip = [1.0]
    for _ in range(layers):
        # Skip connection provides alternative path
        main_path = gradient_with_skip[-1] * 0.8
        skip_path = gradient_with_skip[-1] * 0.95  # Direct gradient path
        gradient_with_skip.append(max(main_path, skip_path))
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Gradient flow comparison
    axes[0].plot(range(layers + 1), gradient_no_skip, 'r-o', label='Without Skip', markersize=4)
    axes[0].plot(range(layers + 1), gradient_with_skip, 'g-o', label='With Skip', markersize=4)
    axes[0].set_xlabel('Layer (from output to input)')
    axes[0].set_ylabel('Gradient Magnitude')
    axes[0].set_title('Gradient Flow Through Network')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    axes[0].set_yscale('log')
    
    # Residual block diagram
    axes[1].axis('off')
    
    # Draw residual block
    block_text = """
    RESIDUAL BLOCK
    ══════════════════════════════════════════
    
                x (input)
                   │
           ┌───────┴───────┐
           │               │
           ↓               │
    ┌─────────────┐        │
    │   Conv      │        │
    │   BatchNorm │        │
    │   ReLU      │        │ Skip Connection
    └──────┬──────┘        │ (Identity)
           ↓               │
    ┌─────────────┐        │
    │   Conv      │        │
    │   BatchNorm │        │
    └──────┬──────┘        │
           │               │
           └───────┬───────┘
                   │
                   ↓
               ┌───────┐
               │   +   │  ← Element-wise addition
               └───┬───┘
                   ↓
                 ReLU
                   │
                   ↓
             F(x) + x (output)
    
    ══════════════════════════════════════════
    
    Key Insight:
    If F(x) learns to be 0, output = x (identity)
    Learning "do nothing" is easy!
    Allows training 100+ layer networks.
    """
    axes[1].text(0.05, 0.95, block_text, transform=axes[1].transAxes,
                 fontsize=10, verticalalignment='top', fontfamily='monospace')
    
    plt.tight_layout()
    plt.savefig('output_residual.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_residual.png")


def demo_architecture_comparison():
    """Compare different architectures side by side."""
    print("\n" + "="*60)
    print("ARCHITECTURE COMPARISON")
    print("="*60)
    
    comparison = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                  ARCHITECTURE COMPARISON                         │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  MLP (Multi-Layer Perceptron)                                   │
    │  ────────────────────────────                                    │
    │  Structure: Fully connected layers                               │
    │  Best for: Tabular data, feature combinations                    │
    │  Params: Many (all-to-all connections)                           │
    │  Example: Credit scoring, recommendation                         │
    │                                                                  │
    │  CNN (Convolutional Neural Network)                              │
    │  ──────────────────────────────────                              │
    │  Structure: Conv → Pool → Conv → Pool → FC                       │
    │  Best for: Images, spatial data                                  │
    │  Params: Fewer (weight sharing via filters)                      │
    │  Example: Image classification, object detection                 │
    │                                                                  │
    │  ResNet (Residual Network)                                       │
    │  ─────────────────────────                                       │
    │  Structure: CNN with skip connections                            │
    │  Best for: Very deep networks                                    │
    │  Params: Same as CNN, but deeper                                 │
    │  Example: ImageNet winners, transfer learning                    │
    │                                                                  │
    │  Transformer                                                     │
    │  ───────────                                                     │
    │  Structure: Attention layers                                     │
    │  Best for: Sequences, text, long-range dependencies             │
    │  Params: Many (attention matrices)                               │
    │  Example: LLMs (GPT, BERT), translation                         │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    
    Connection to Your Project:
    ───────────────────────────
    The LangGraph Agent uses Transformer-based LLMs (GPT-4/Claude).
    Transformers use self-attention instead of convolution/recurrence,
    allowing them to capture relationships between any positions
    in the input sequence - perfect for understanding language!
    """
    print(comparison)
    
    # Create visual comparison
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    architectures = [
        ('MLP', ['Input', 'Dense\n+ReLU', 'Dense\n+ReLU', 'Dense', 'Output'], 
         [4, 8, 8, 4, 2]),
        ('CNN', ['Input\nImage', 'Conv+Pool', 'Conv+Pool', 'Flatten\nDense', 'Output'],
         [32, 16, 8, 4, 2]),
        ('Transformer', ['Input\nTokens', 'Embed+Pos', 'Attention\nBlock ×N', 'Output\nHead', 'Output'],
         [8, 8, 8, 4, 2]),
    ]
    
    colors = ['#3498db', '#2ecc71', '#e74c3c']
    
    for ax, (name, layers, sizes), color in zip(axes, architectures, colors):
        y_positions = np.linspace(0.9, 0.1, len(layers))
        
        for i, (layer, y, size) in enumerate(zip(layers, y_positions, sizes)):
            # Draw box
            box_height = 0.12
            box_width = size / 40
            rect = plt.Rectangle((0.5 - box_width/2, y - box_height/2), 
                                  box_width, box_height, 
                                  facecolor=color, alpha=0.7, edgecolor='black')
            ax.add_patch(rect)
            
            # Layer name
            ax.text(0.5, y, layer, ha='center', va='center', fontsize=9, fontweight='bold')
            
            # Arrow to next layer
            if i < len(layers) - 1:
                ax.annotate('', xy=(0.5, y_positions[i+1] + box_height/2),
                           xytext=(0.5, y - box_height/2),
                           arrowprops=dict(arrowstyle='->', color='gray'))
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_title(name, fontsize=14, fontweight='bold')
        ax.axis('off')
    
    plt.suptitle('Architecture Comparison: Data Flow Through Different Networks', fontsize=12)
    plt.tight_layout()
    plt.savefig('output_architecture_comparison.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_architecture_comparison.png")


def main():
    """Run all architecture demonstrations."""
    print("\n" + "🧬"*30)
    print("\n   DNN ARCHITECTURES DEMONSTRATION")
    print("   Building Different Network Types")
    print("\n" + "🧬"*30)
    
    demo_mlp_architecture()
    demo_cnn_concepts()
    demo_pooling()
    demo_residual_connections()
    demo_architecture_comparison()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_mlp_architecture.png")
    print("   - output_cnn_convolution.png")
    print("   - output_pooling.png")
    print("   - output_residual.png")
    print("   - output_architecture_comparison.png")
    print("\n💡 Key takeaways:")
    print("   1. MLP: Fully connected, good for tabular data")
    print("   2. CNN: Convolutions extract spatial features")
    print("   3. Pooling: Reduces dimensions efficiently")
    print("   4. Skip connections: Enable very deep networks\n")


if __name__ == "__main__":
    main()


