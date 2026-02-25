#!/usr/bin/env python3
"""
Demo 2: The Complete Training Process
======================================

This script demonstrates the full training loop:
1. Forward pass
2. Loss computation
3. Backward pass (backpropagation)
4. Weight updates
5. Validation and monitoring

Perfect for explaining: "Here's exactly how a neural network learns,
step by step, with visualization of the gradient flow..."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


class TrainingDemo:
    """
    A simple neural network with detailed training visualization.
    Architecture: 2 inputs → 4 hidden → 1 output
    """
    
    def __init__(self, learning_rate=0.1):
        self.lr = learning_rate
        
        # Initialize weights (He initialization)
        self.W1 = np.random.randn(2, 4) * np.sqrt(2.0 / 2)
        self.b1 = np.zeros((1, 4))
        self.W2 = np.random.randn(4, 1) * np.sqrt(2.0 / 4)
        self.b2 = np.zeros((1, 1))
        
        # Training history
        self.losses = []
        self.accuracies = []
        self.gradients = {'W1': [], 'W2': [], 'b1': [], 'b2': []}
        self.weight_history = {'W1': [], 'W2': []}
        
    def relu(self, x):
        return np.maximum(0, x)
    
    def relu_derivative(self, x):
        return (x > 0).astype(float)
    
    def sigmoid(self, x):
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    
    def forward(self, X, store=True):
        """Forward pass with intermediate value storage."""
        self.z1 = X @ self.W1 + self.b1
        self.a1 = self.relu(self.z1)
        self.z2 = self.a1 @ self.W2 + self.b2
        self.a2 = self.sigmoid(self.z2)
        return self.a2
    
    def compute_loss(self, y_true, y_pred):
        """Binary cross-entropy loss."""
        epsilon = 1e-15
        y_pred = np.clip(y_pred, epsilon, 1 - epsilon)
        loss = -np.mean(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))
        return loss
    
    def backward(self, X, y_true, y_pred):
        """Backward pass - compute gradients."""
        m = X.shape[0]
        
        # Output layer gradients
        dz2 = y_pred - y_true  # Derivative of BCE + sigmoid
        dW2 = (self.a1.T @ dz2) / m
        db2 = np.sum(dz2, axis=0, keepdims=True) / m
        
        # Hidden layer gradients (chain rule!)
        da1 = dz2 @ self.W2.T
        dz1 = da1 * self.relu_derivative(self.z1)
        dW1 = (X.T @ dz1) / m
        db1 = np.sum(dz1, axis=0, keepdims=True) / m
        
        # Store gradients for visualization
        self.gradients['W1'].append(np.abs(dW1).mean())
        self.gradients['W2'].append(np.abs(dW2).mean())
        self.gradients['b1'].append(np.abs(db1).mean())
        self.gradients['b2'].append(np.abs(db2).mean())
        
        return dW1, db1, dW2, db2
    
    def update_weights(self, dW1, db1, dW2, db2):
        """Gradient descent update."""
        self.W1 -= self.lr * dW1
        self.b1 -= self.lr * db1
        self.W2 -= self.lr * dW2
        self.b2 -= self.lr * db2
        
        # Store for visualization
        self.weight_history['W1'].append(self.W1.copy())
        self.weight_history['W2'].append(self.W2.copy())
    
    def train_step(self, X, y):
        """One complete training step."""
        # 1. Forward pass
        y_pred = self.forward(X)
        
        # 2. Compute loss
        loss = self.compute_loss(y, y_pred)
        self.losses.append(loss)
        
        # 3. Compute accuracy
        predictions = (y_pred > 0.5).astype(int)
        accuracy = np.mean(predictions == y)
        self.accuracies.append(accuracy)
        
        # 4. Backward pass
        dW1, db1, dW2, db2 = self.backward(X, y, y_pred)
        
        # 5. Update weights
        self.update_weights(dW1, db1, dW2, db2)
        
        return loss, accuracy


def create_dataset():
    """Create a non-linearly separable dataset (circles)."""
    np.random.seed(42)
    n_samples = 200
    
    # Inner circle (class 0)
    r1 = np.random.uniform(0, 0.5, n_samples // 2)
    theta1 = np.random.uniform(0, 2 * np.pi, n_samples // 2)
    X1 = np.column_stack([r1 * np.cos(theta1), r1 * np.sin(theta1)])
    y1 = np.zeros((n_samples // 2, 1))
    
    # Outer circle (class 1)
    r2 = np.random.uniform(0.7, 1.0, n_samples // 2)
    theta2 = np.random.uniform(0, 2 * np.pi, n_samples // 2)
    X2 = np.column_stack([r2 * np.cos(theta2), r2 * np.sin(theta2)])
    y2 = np.ones((n_samples // 2, 1))
    
    X = np.vstack([X1, X2])
    y = np.vstack([y1, y2])
    
    # Shuffle
    indices = np.random.permutation(n_samples)
    return X[indices], y[indices]


def demo_training_loop():
    """Demonstrate the complete training loop with visualization."""
    print("\n" + "="*60)
    print("THE COMPLETE TRAINING LOOP")
    print("="*60)
    
    print("""
    Training Loop Structure:
    
    for epoch in range(epochs):
        # 1. FORWARD PASS
        predictions = model.forward(X)
        
        # 2. COMPUTE LOSS
        loss = loss_function(predictions, y)
        
        # 3. BACKWARD PASS (Backpropagation)
        gradients = compute_gradients(loss)
        
        # 4. UPDATE WEIGHTS
        weights = weights - learning_rate * gradients
    """)
    
    # Create dataset
    X, y = create_dataset()
    print(f"\n📊 Dataset: {len(X)} samples, 2 classes (circles)")
    
    # Create and train model
    model = TrainingDemo(learning_rate=0.5)
    epochs = 100
    
    print(f"\n🧠 Training for {epochs} epochs...")
    print("-" * 40)
    
    for epoch in range(epochs):
        loss, accuracy = model.train_step(X, y)
        
        if epoch % 10 == 0:
            print(f"   Epoch {epoch:3d}: Loss = {loss:.4f}, Accuracy = {accuracy:.2%}")
    
    print("-" * 40)
    print(f"   Final:     Loss = {model.losses[-1]:.4f}, Accuracy = {model.accuracies[-1]:.2%}")
    
    # Visualization
    fig = plt.figure(figsize=(16, 12))
    
    # 1. Training curves
    ax1 = fig.add_subplot(2, 3, 1)
    ax1.plot(model.losses, 'b-', linewidth=1, label='Loss')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Loss', color='b')
    ax1.tick_params(axis='y', labelcolor='b')
    ax1.set_title('Training Curves')
    ax1.grid(True, alpha=0.3)
    
    ax1b = ax1.twinx()
    ax1b.plot(model.accuracies, 'r-', linewidth=1, label='Accuracy')
    ax1b.set_ylabel('Accuracy', color='r')
    ax1b.tick_params(axis='y', labelcolor='r')
    
    # 2. Gradient magnitudes over time
    ax2 = fig.add_subplot(2, 3, 2)
    ax2.plot(model.gradients['W1'], label='W1 (input→hidden)')
    ax2.plot(model.gradients['W2'], label='W2 (hidden→output)')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Mean |Gradient|')
    ax2.set_title('Gradient Flow\n(Both layers receiving updates)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. Decision boundary evolution
    ax3 = fig.add_subplot(2, 3, 3)
    
    # Plot final decision boundary
    xx, yy = np.meshgrid(np.linspace(-1.5, 1.5, 100), np.linspace(-1.5, 1.5, 100))
    grid_points = np.c_[xx.ravel(), yy.ravel()]
    Z = model.forward(grid_points)
    Z = Z.reshape(xx.shape)
    
    ax3.contourf(xx, yy, Z, levels=np.linspace(0, 1, 11), cmap='RdBu_r', alpha=0.8)
    ax3.scatter(X[y.flatten()==0, 0], X[y.flatten()==0, 1], c='blue', edgecolors='white', label='Class 0')
    ax3.scatter(X[y.flatten()==1, 0], X[y.flatten()==1, 1], c='red', edgecolors='white', label='Class 1')
    ax3.set_title('Learned Decision Boundary\n(Non-linear!)')
    ax3.legend()
    
    # 4. Weight evolution (W1)
    ax4 = fig.add_subplot(2, 3, 4)
    W1_evolution = np.array([w.flatten() for w in model.weight_history['W1']])
    for i in range(W1_evolution.shape[1]):
        ax4.plot(W1_evolution[:, i], alpha=0.7, linewidth=0.8)
    ax4.set_xlabel('Epoch')
    ax4.set_ylabel('Weight Value')
    ax4.set_title('W1 Weight Evolution\n(8 weights changing over time)')
    ax4.grid(True, alpha=0.3)
    
    # 5. Weight distribution before/after
    ax5 = fig.add_subplot(2, 3, 5)
    initial_weights = model.weight_history['W1'][0].flatten()
    final_weights = model.weight_history['W1'][-1].flatten()
    ax5.hist(initial_weights, bins=15, alpha=0.6, label='Initial', color='gray')
    ax5.hist(final_weights, bins=15, alpha=0.6, label='Final', color='steelblue')
    ax5.set_xlabel('Weight Value')
    ax5.set_ylabel('Count')
    ax5.set_title('Weight Distribution Change')
    ax5.legend()
    
    # 6. Training process summary
    ax6 = fig.add_subplot(2, 3, 6)
    ax6.axis('off')
    summary = """
    TRAINING PROCESS SUMMARY
    ════════════════════════
    
    Each epoch performs:
    
    1. FORWARD PASS
       Input → Hidden → Output
       Store intermediate values
    
    2. LOSS COMPUTATION
       Compare predictions to targets
       BCE = -[y·log(p) + (1-y)·log(1-p)]
    
    3. BACKWARD PASS
       Compute ∂Loss/∂Weight for all weights
       Uses chain rule through layers
    
    4. WEIGHT UPDATE
       W = W - lr × ∂Loss/∂W
       Move weights to reduce loss
    
    ════════════════════════
    Key insight: Gradients flow backwards
    from loss to input, adjusting each
    weight proportionally to its
    contribution to the error.
    """
    ax6.text(0.1, 0.95, summary, transform=ax6.transAxes, fontsize=10,
             verticalalignment='top', fontfamily='monospace')
    
    plt.tight_layout()
    plt.savefig('output_training_process.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_training_process.png")
    
    return model


def demo_learning_rate_effect():
    """Demonstrate the effect of different learning rates."""
    print("\n" + "="*60)
    print("LEARNING RATE EFFECTS")
    print("="*60)
    
    X, y = create_dataset()
    learning_rates = [0.01, 0.1, 0.5, 2.0]
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    
    for idx, lr in enumerate(learning_rates):
        np.random.seed(42)  # Same initialization
        model = TrainingDemo(learning_rate=lr)
        
        for _ in range(100):
            model.train_step(X, y)
        
        ax = axes[idx]
        ax.plot(model.losses, 'b-', linewidth=1)
        ax.set_xlabel('Epoch')
        ax.set_ylabel('Loss')
        ax.set_title(f'Learning Rate = {lr}')
        ax.grid(True, alpha=0.3)
        
        status = ""
        if lr < 0.1:
            status = "(Too slow - needs more epochs)"
        elif lr > 1.0:
            status = "(Too high - may be unstable)"
        else:
            status = "(Good range)"
        ax.set_title(f'Learning Rate = {lr}\n{status}')
    
    plt.suptitle('Effect of Learning Rate on Training', fontsize=14)
    plt.tight_layout()
    plt.savefig('output_learning_rates.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_learning_rates.png")
    
    print("""
    Learning Rate Guidelines:
    - Too low: Very slow convergence, may get stuck
    - Too high: Unstable, may diverge (loss increases)
    - Just right: Fast convergence, stable training
    
    Common starting points:
    - Adam optimizer: 1e-4 to 3e-4
    - SGD: 1e-2 to 1e-1
    - Fine-tuning: 10x-100x smaller than training from scratch
    """)


def demo_overfitting():
    """Demonstrate overfitting vs good generalization."""
    print("\n" + "="*60)
    print("OVERFITTING DEMONSTRATION")
    print("="*60)
    
    # Create small dataset (prone to overfitting)
    np.random.seed(42)
    X_train = np.random.randn(30, 2)
    y_train = ((X_train[:, 0] + X_train[:, 1]) > 0).astype(float).reshape(-1, 1)
    
    X_test = np.random.randn(100, 2)
    y_test = ((X_test[:, 0] + X_test[:, 1]) > 0).astype(float).reshape(-1, 1)
    
    print(f"   Training set: {len(X_train)} samples (small!)")
    print(f"   Test set: {len(X_test)} samples")
    
    # Train for many epochs
    model = TrainingDemo(learning_rate=0.5)
    train_losses, test_losses = [], []
    
    epochs = 500
    for epoch in range(epochs):
        # Training
        y_pred_train = model.forward(X_train)
        train_loss = model.compute_loss(y_train, y_pred_train)
        dW1, db1, dW2, db2 = model.backward(X_train, y_train, y_pred_train)
        model.update_weights(dW1, db1, dW2, db2)
        train_losses.append(train_loss)
        
        # Validation (no gradient update)
        y_pred_test = model.forward(X_test)
        test_loss = model.compute_loss(y_test, y_pred_test)
        test_losses.append(test_loss)
    
    # Find point of minimum test loss (early stopping point)
    best_epoch = np.argmin(test_losses)
    
    plt.figure(figsize=(10, 5))
    plt.plot(train_losses, 'b-', label='Training Loss', linewidth=1)
    plt.plot(test_losses, 'r-', label='Test Loss', linewidth=1)
    plt.axvline(x=best_epoch, color='green', linestyle='--', 
                label=f'Best epoch ({best_epoch})')
    plt.fill_between(range(best_epoch, epochs), 0, max(test_losses),
                     alpha=0.2, color='red', label='Overfitting region')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Overfitting: When Training Loss ↓ but Test Loss ↑')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('output_overfitting.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_overfitting.png")
    
    print(f"""
    Observations:
    - Training loss keeps decreasing (model fits training data better)
    - Test loss decreases then INCREASES (overfitting!)
    - Best epoch (early stopping): {best_epoch}
    
    Solutions:
    - Early stopping (stop when validation loss increases)
    - Regularization (dropout, weight decay)
    - More training data
    - Simpler model
    """)


def main():
    """Run all training demonstrations."""
    print("\n" + "🧬"*30)
    print("\n   TRAINING PROCESS DEMONSTRATION")
    print("   Complete Training Loop Explained")
    print("\n" + "🧬"*30)
    
    demo_training_loop()
    demo_learning_rate_effect()
    demo_overfitting()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_training_process.png")
    print("   - output_learning_rates.png")
    print("   - output_overfitting.png")
    print("\n💡 Key takeaways:")
    print("   1. Training = Forward → Loss → Backward → Update")
    print("   2. Learning rate is crucial for convergence")
    print("   3. Monitor validation loss to detect overfitting")
    print("   4. Early stopping prevents overfitting\n")


if __name__ == "__main__":
    main()


