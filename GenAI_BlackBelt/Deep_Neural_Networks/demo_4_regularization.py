#!/usr/bin/env python3
"""
Demo 4: Regularization Techniques
==================================

This script demonstrates techniques to prevent overfitting:
1. L1 and L2 regularization (weight decay)
2. Dropout
3. Early stopping
4. Data augmentation concepts

Perfect for explaining: "Here are the key techniques we use to ensure
our models generalize well to unseen data..."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def create_overfit_prone_data():
    """Create a small dataset that's prone to overfitting."""
    np.random.seed(42)
    n_train = 20
    n_test = 100
    
    # Training data (small)
    X_train = np.linspace(-3, 3, n_train).reshape(-1, 1)
    y_train = np.sin(X_train) + np.random.randn(n_train, 1) * 0.3
    
    # Test data (larger, for evaluation)
    X_test = np.linspace(-3.5, 3.5, n_test).reshape(-1, 1)
    y_test = np.sin(X_test)  # True function
    
    return X_train, y_train, X_test, y_test


def polynomial_features(X, degree):
    """Create polynomial features up to given degree."""
    features = [np.ones((X.shape[0], 1))]  # bias term
    for d in range(1, degree + 1):
        features.append(X ** d)
    return np.hstack(features)


def demo_l2_regularization():
    """Demonstrate L2 regularization (Ridge/Weight Decay)."""
    print("\n" + "="*60)
    print("L2 REGULARIZATION (Weight Decay / Ridge)")
    print("="*60)
    
    print("""
    Concept: Add penalty for large weights to the loss function
    
    Original Loss: L = MSE(y, ŷ)
    Regularized:   L = MSE(y, ŷ) + λ × Σ(w²)
    
    Effect: Weights are pushed towards zero (but rarely exactly zero)
    
    λ (lambda) controls regularization strength:
    - λ = 0: No regularization
    - λ large: Strong regularization (simpler model)
    """)
    
    X_train, y_train, X_test, y_test = create_overfit_prone_data()
    
    # High-degree polynomial (prone to overfitting)
    degree = 15
    X_train_poly = polynomial_features(X_train, degree)
    X_test_poly = polynomial_features(X_test, degree)
    
    # Different regularization strengths
    lambdas = [0, 0.001, 0.1, 10]
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    
    for idx, lam in enumerate(lambdas):
        # Ridge regression closed-form solution
        # w = (X'X + λI)^(-1) X'y
        n_features = X_train_poly.shape[1]
        I = np.eye(n_features)
        I[0, 0] = 0  # Don't regularize bias
        
        w = np.linalg.solve(
            X_train_poly.T @ X_train_poly + lam * I,
            X_train_poly.T @ y_train
        )
        
        # Predictions
        y_pred_train = X_train_poly @ w
        y_pred_test = X_test_poly @ w
        
        train_mse = np.mean((y_train - y_pred_train) ** 2)
        test_mse = np.mean((y_test - y_pred_test) ** 2)
        
        # Plot
        ax = axes[idx]
        ax.scatter(X_train, y_train, c='blue', s=50, label='Training data', zorder=5)
        ax.plot(X_test, y_test, 'g--', linewidth=2, label='True function')
        ax.plot(X_test, y_pred_test, 'r-', linewidth=2, label='Model prediction')
        ax.set_xlim(-4, 4)
        ax.set_ylim(-2, 2)
        ax.set_title(f'λ = {lam}\nTrain MSE: {train_mse:.3f}, Test MSE: {test_mse:.3f}')
        ax.legend(loc='upper right', fontsize=8)
        ax.grid(True, alpha=0.3)
        
        # Show weight magnitude
        weight_norm = np.linalg.norm(w)
        ax.text(0.02, 0.98, f'||w|| = {weight_norm:.1f}', transform=ax.transAxes,
                verticalalignment='top', fontsize=10, 
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.suptitle('L2 Regularization: Higher λ = Simpler, Smoother Curves', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_l2_regularization.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_l2_regularization.png")


def demo_l1_vs_l2():
    """Compare L1 and L2 regularization."""
    print("\n" + "="*60)
    print("L1 vs L2 REGULARIZATION")
    print("="*60)
    
    print("""
    L1 (Lasso):  L = Loss + λ × Σ|w|
    - Creates sparse weights (many exactly zero)
    - Acts as feature selection
    
    L2 (Ridge):  L = Loss + λ × Σw²
    - Small but non-zero weights
    - Smoother regularization
    """)
    
    # Visualize the regularization penalty
    w = np.linspace(-3, 3, 100)
    
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    
    # L1 penalty
    axes[0].plot(w, np.abs(w), 'b-', linewidth=2)
    axes[0].set_xlabel('Weight Value')
    axes[0].set_ylabel('Penalty')
    axes[0].set_title('L1 Penalty: |w|')
    axes[0].grid(True, alpha=0.3)
    axes[0].axhline(y=0, color='gray', linestyle='--')
    axes[0].axvline(x=0, color='gray', linestyle='--')
    
    # L2 penalty
    axes[1].plot(w, w**2, 'r-', linewidth=2)
    axes[1].set_xlabel('Weight Value')
    axes[1].set_ylabel('Penalty')
    axes[1].set_title('L2 Penalty: w²')
    axes[1].grid(True, alpha=0.3)
    axes[1].axhline(y=0, color='gray', linestyle='--')
    axes[1].axvline(x=0, color='gray', linestyle='--')
    
    # Contour comparison (2D weights)
    ax = axes[2]
    w1 = np.linspace(-2, 2, 100)
    w2 = np.linspace(-2, 2, 100)
    W1, W2 = np.meshgrid(w1, w2)
    
    # L1 contour (diamond)
    L1 = np.abs(W1) + np.abs(W2)
    ax.contour(W1, W2, L1, levels=[0.5, 1, 1.5, 2], colors='blue', linestyles='-')
    
    # L2 contour (circle)
    L2 = W1**2 + W2**2
    ax.contour(W1, W2, L2, levels=[0.5, 1, 1.5, 2, 3], colors='red', linestyles='--')
    
    ax.set_xlabel('w₁')
    ax.set_ylabel('w₂')
    ax.set_title('L1 (blue) vs L2 (red) Contours')
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')
    ax.legend(['L1 (diamond)', 'L2 (circle)'])
    
    plt.tight_layout()
    plt.savefig('output_l1_vs_l2.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_l1_vs_l2.png")
    
    print("""
    Key Insight:
    - L1 contours are diamonds → solutions hit corners (sparse)
    - L2 contours are circles → solutions rarely hit axes exactly
    """)


def demo_dropout_effect():
    """Demonstrate dropout's regularization effect."""
    print("\n" + "="*60)
    print("DROPOUT REGULARIZATION")
    print("="*60)
    
    print("""
    Concept: Randomly zero out neurons during training
    
    During Training:
    - Each neuron has probability p of being dropped
    - Remaining neurons scaled by 1/(1-p)
    
    During Inference:
    - All neurons active (no dropout)
    
    Effect: Network learns redundant representations
    - No single neuron can be relied upon
    - Acts like training an ensemble of networks
    """)
    
    np.random.seed(42)
    
    # Simulate network without dropout vs with dropout
    def train_network(X, y, use_dropout=False, epochs=500):
        np.random.seed(42)
        
        # Simple network: 2 -> 20 -> 1
        W1 = np.random.randn(1, 20) * 0.5
        b1 = np.zeros((1, 20))
        W2 = np.random.randn(20, 1) * 0.5
        b2 = np.zeros((1, 1))
        
        lr = 0.01
        dropout_rate = 0.5 if use_dropout else 0.0
        train_losses = []
        
        for epoch in range(epochs):
            # Forward
            z1 = X @ W1 + b1
            a1 = np.maximum(0, z1)  # ReLU
            
            # Dropout
            if use_dropout and dropout_rate > 0:
                mask = np.random.binomial(1, 1 - dropout_rate, a1.shape)
                a1 = a1 * mask / (1 - dropout_rate)
            
            z2 = a1 @ W2 + b2
            y_pred = z2
            
            # Loss
            loss = np.mean((y - y_pred) ** 2)
            train_losses.append(loss)
            
            # Backward
            dz2 = 2 * (y_pred - y) / len(y)
            dW2 = a1.T @ dz2
            db2 = np.sum(dz2, axis=0, keepdims=True)
            
            da1 = dz2 @ W2.T
            dz1 = da1 * (z1 > 0)
            dW1 = X.T @ dz1
            db1 = np.sum(dz1, axis=0, keepdims=True)
            
            # Update
            W1 -= lr * dW1
            b1 -= lr * db1
            W2 -= lr * dW2
            b2 -= lr * db2
        
        return W1, b1, W2, b2, train_losses
    
    # Create data
    X_train = np.linspace(-2, 2, 30).reshape(-1, 1)
    y_train = np.sin(2 * X_train) + np.random.randn(30, 1) * 0.3
    X_test = np.linspace(-2.5, 2.5, 100).reshape(-1, 1)
    y_test = np.sin(2 * X_test)
    
    # Train both
    W1_no, b1_no, W2_no, b2_no, loss_no = train_network(X_train, y_train, use_dropout=False)
    W1_do, b1_do, W2_do, b2_do, loss_do = train_network(X_train, y_train, use_dropout=True)
    
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    
    # Training curves
    axes[0].plot(loss_no, 'r-', label='Without Dropout', alpha=0.7)
    axes[0].plot(loss_do, 'g-', label='With Dropout', alpha=0.7)
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].set_title('Training Loss Comparison')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Predictions - Without dropout
    def predict(X, W1, b1, W2, b2):
        a1 = np.maximum(0, X @ W1 + b1)
        return a1 @ W2 + b2
    
    y_pred_no = predict(X_test, W1_no, b1_no, W2_no, b2_no)
    axes[1].scatter(X_train, y_train, c='blue', s=30, label='Training')
    axes[1].plot(X_test, y_test, 'g--', linewidth=2, label='True')
    axes[1].plot(X_test, y_pred_no, 'r-', linewidth=2, label='Prediction')
    axes[1].set_title('Without Dropout\n(May overfit)')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    # Predictions - With dropout
    y_pred_do = predict(X_test, W1_do, b1_do, W2_do, b2_do)
    axes[2].scatter(X_train, y_train, c='blue', s=30, label='Training')
    axes[2].plot(X_test, y_test, 'g--', linewidth=2, label='True')
    axes[2].plot(X_test, y_pred_do, 'r-', linewidth=2, label='Prediction')
    axes[2].set_title('With Dropout\n(Better generalization)')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('output_dropout_effect.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_dropout_effect.png")


def demo_early_stopping():
    """Demonstrate early stopping."""
    print("\n" + "="*60)
    print("EARLY STOPPING")
    print("="*60)
    
    print("""
    Concept: Stop training when validation loss stops improving
    
    Why it works:
    - Training loss always decreases (model fits training data)
    - Validation loss decreases then INCREASES (overfitting)
    - Stop at the minimum of validation loss
    
    Implementation:
    - Track validation loss each epoch
    - If no improvement for 'patience' epochs, stop
    - Restore best weights
    """)
    
    # Simulate training curves
    epochs = 100
    
    # Training loss always decreases
    train_loss = 1.0 * np.exp(-0.03 * np.arange(epochs)) + 0.05
    
    # Validation loss decreases then increases (overfitting)
    val_loss = 0.8 * np.exp(-0.05 * np.arange(epochs)) + 0.15
    val_loss[40:] += 0.008 * (np.arange(40, epochs) - 40) ** 1.2
    val_loss += np.random.randn(epochs) * 0.02
    
    # Find best epoch
    best_epoch = np.argmin(val_loss)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Full training
    axes[0].plot(train_loss, 'b-', linewidth=2, label='Training Loss')
    axes[0].plot(val_loss, 'r-', linewidth=2, label='Validation Loss')
    axes[0].axvline(x=best_epoch, color='green', linestyle='--', linewidth=2,
                    label=f'Best Epoch ({best_epoch})')
    axes[0].fill_between(range(best_epoch, epochs), 0, max(val_loss),
                         alpha=0.2, color='red')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].set_title('Without Early Stopping\n(Continues training into overfitting)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    axes[0].text(70, max(val_loss) * 0.8, 'Overfitting\nRegion', fontsize=10, color='red')
    
    # With early stopping
    stopped_train = train_loss[:best_epoch + 10]
    stopped_val = val_loss[:best_epoch + 10]
    
    axes[1].plot(stopped_train, 'b-', linewidth=2, label='Training Loss')
    axes[1].plot(stopped_val, 'r-', linewidth=2, label='Validation Loss')
    axes[1].axvline(x=best_epoch, color='green', linestyle='--', linewidth=2,
                    label=f'Early Stop (patience=10)')
    axes[1].scatter([best_epoch], [val_loss[best_epoch]], c='green', s=100, zorder=5,
                    marker='*', label='Best Model Saved')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Loss')
    axes[1].set_title('With Early Stopping\n(Stops before overfitting)')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('output_early_stopping.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_early_stopping.png")


def demo_regularization_summary():
    """Summary of all regularization techniques."""
    print("\n" + "="*60)
    print("REGULARIZATION SUMMARY")
    print("="*60)
    
    summary = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                  REGULARIZATION TECHNIQUES                       │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  L2 Regularization (Weight Decay)                               │
    │  ─────────────────────────────────                               │
    │  • Adds λ × Σw² to loss                                         │
    │  • Pushes weights toward zero                                    │
    │  • Most common in practice                                       │
    │  • In PyTorch: optimizer = Adam(..., weight_decay=0.01)         │
    │                                                                  │
    │  L1 Regularization (Lasso)                                       │
    │  ──────────────────────────                                      │
    │  • Adds λ × Σ|w| to loss                                         │
    │  • Creates sparse weights (feature selection)                    │
    │  • Less common in deep learning                                  │
    │                                                                  │
    │  Dropout                                                         │
    │  ───────                                                         │
    │  • Randomly drops neurons during training                        │
    │  • Forces redundant representations                              │
    │  • Common rates: 0.1-0.5                                         │
    │  • In PyTorch: nn.Dropout(p=0.5)                                │
    │                                                                  │
    │  Early Stopping                                                  │
    │  ──────────────                                                  │
    │  • Monitor validation loss                                       │
    │  • Stop when it increases                                        │
    │  • Restore best weights                                          │
    │  • Requires validation set                                       │
    │                                                                  │
    │  Data Augmentation                                               │
    │  ─────────────────                                               │
    │  • Artificially expand training set                              │
    │  • Transforms: flip, rotate, crop, color jitter                 │
    │  • Makes model invariant to transformations                      │
    │                                                                  │
    │  Batch Normalization                                             │
    │  ────────────────────                                            │
    │  • Normalizes layer inputs                                       │
    │  • Has slight regularization effect                              │
    │  • Main purpose: stabilize training                              │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(summary)


def main():
    """Run all regularization demonstrations."""
    print("\n" + "🧬"*30)
    print("\n   REGULARIZATION TECHNIQUES DEMONSTRATION")
    print("   Preventing Overfitting")
    print("\n" + "🧬"*30)
    
    demo_l2_regularization()
    demo_l1_vs_l2()
    demo_dropout_effect()
    demo_early_stopping()
    demo_regularization_summary()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_l2_regularization.png")
    print("   - output_l1_vs_l2.png")
    print("   - output_dropout_effect.png")
    print("   - output_early_stopping.png")
    print("\n💡 Key takeaways:")
    print("   1. L2 regularization: Add penalty for large weights")
    print("   2. Dropout: Random neuron deactivation during training")
    print("   3. Early stopping: Stop when validation loss increases")
    print("   4. Combine techniques for best results!\n")


if __name__ == "__main__":
    main()


