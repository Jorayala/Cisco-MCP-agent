#!/usr/bin/env python3
"""
Demo 2: Neural Network from Scratch + PyTorch Comparison
=========================================================

This script demonstrates the fundamental concepts of neural networks:
1. A neural network implemented from scratch (just NumPy)
2. The same network using PyTorch (modern DL framework)

Perfect for explaining to a panel: "Let me show you how neural networks
actually learn, step by step, with a from-scratch implementation, and
then how frameworks like PyTorch simplify this."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

# Check if PyTorch is available
try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("⚠️  PyTorch not installed. Only NumPy demo will run.")

np.random.seed(42)


class NeuralNetworkFromScratch:
    """
    A simple 2-layer neural network implemented from scratch.
    This helps understand what happens "under the hood."
    
    Architecture:
    Input (2) -> Hidden (4) -> Output (1)
    
    This could represent:
    - Input: [CPU usage, Memory usage]
    - Output: [Probability of system failure]
    """
    
    def __init__(self, input_size=2, hidden_size=4, output_size=1, learning_rate=0.1):
        """Initialize weights and biases randomly."""
        self.lr = learning_rate
        
        # Layer 1: Input -> Hidden
        # Xavier initialization for better gradient flow
        self.W1 = np.random.randn(input_size, hidden_size) * np.sqrt(2.0 / input_size)
        self.b1 = np.zeros((1, hidden_size))
        
        # Layer 2: Hidden -> Output
        self.W2 = np.random.randn(hidden_size, output_size) * np.sqrt(2.0 / hidden_size)
        self.b2 = np.zeros((1, output_size))
        
        # Store for visualization
        self.losses = []
    
    def sigmoid(self, z):
        """Sigmoid activation function: maps values to (0, 1)."""
        return 1 / (1 + np.exp(-np.clip(z, -500, 500)))
    
    def sigmoid_derivative(self, a):
        """Derivative of sigmoid for backpropagation."""
        return a * (1 - a)
    
    def relu(self, z):
        """ReLU activation: max(0, z)."""
        return np.maximum(0, z)
    
    def relu_derivative(self, z):
        """Derivative of ReLU."""
        return (z > 0).astype(float)
    
    def forward(self, X):
        """
        Forward pass: Input -> Predictions
        
        Step 1: z1 = X @ W1 + b1
        Step 2: a1 = ReLU(z1)         # Hidden activation
        Step 3: z2 = a1 @ W2 + b2
        Step 4: a2 = sigmoid(z2)      # Output probability
        """
        self.z1 = X @ self.W1 + self.b1
        self.a1 = self.relu(self.z1)  # Hidden layer uses ReLU
        
        self.z2 = self.a1 @ self.W2 + self.b2
        self.a2 = self.sigmoid(self.z2)  # Output uses sigmoid for probability
        
        return self.a2
    
    def backward(self, X, y, output):
        """
        Backward pass: Compute gradients using chain rule
        
        This is the heart of learning - we calculate how much each
        weight contributed to the error and adjust accordingly.
        """
        m = X.shape[0]  # Number of samples
        
        # Output layer error
        delta2 = output - y  # Shape: (m, 1)
        
        # Gradients for W2 and b2
        dW2 = (self.a1.T @ delta2) / m
        db2 = np.sum(delta2, axis=0, keepdims=True) / m
        
        # Hidden layer error (backpropagate through W2)
        delta1 = (delta2 @ self.W2.T) * self.relu_derivative(self.z1)
        
        # Gradients for W1 and b1
        dW1 = (X.T @ delta1) / m
        db1 = np.sum(delta1, axis=0, keepdims=True) / m
        
        # Update weights (gradient descent)
        self.W2 -= self.lr * dW2
        self.b2 -= self.lr * db2
        self.W1 -= self.lr * dW1
        self.b1 -= self.lr * db1
    
    def compute_loss(self, y_true, y_pred):
        """Binary cross-entropy loss."""
        epsilon = 1e-15  # Prevent log(0)
        y_pred = np.clip(y_pred, epsilon, 1 - epsilon)
        loss = -np.mean(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))
        return loss
    
    def train(self, X, y, epochs=1000, verbose=True):
        """
        Training loop: Forward pass -> Compute Loss -> Backward pass -> Repeat
        """
        for epoch in range(epochs):
            # Forward pass
            output = self.forward(X)
            
            # Compute and store loss
            loss = self.compute_loss(y, output)
            self.losses.append(loss)
            
            # Backward pass (updates weights)
            self.backward(X, y, output)
            
            if verbose and epoch % 100 == 0:
                accuracy = np.mean((output > 0.5) == y)
                print(f"   Epoch {epoch:4d}: Loss = {loss:.4f}, Accuracy = {accuracy:.2%}")
        
        return self.losses
    
    def predict(self, X):
        """Make predictions (forward pass only)."""
        return (self.forward(X) > 0.5).astype(int)


def create_xor_dataset():
    """
    Create XOR dataset - a classic problem that requires non-linear decision boundary.
    Linear models cannot solve XOR, but neural networks can!
    
    XOR Truth Table:
    Input 1 | Input 2 | Output
       0    |    0    |   0
       0    |    1    |   1
       1    |    0    |   1
       1    |    1    |   0
    """
    # Expanded XOR dataset with some noise
    np.random.seed(42)
    n_samples = 200
    
    X = np.random.rand(n_samples, 2) * 2 - 1  # Values between -1 and 1
    
    # XOR logic: output is 1 if exactly one input is positive
    y = ((X[:, 0] > 0) ^ (X[:, 1] > 0)).astype(int).reshape(-1, 1)
    
    return X, y


def demo_scratch_implementation():
    """Demonstrate neural network from scratch."""
    print("\n" + "="*60)
    print("NEURAL NETWORK FROM SCRATCH (NumPy Only)")
    print("="*60)
    
    print("\n📊 Problem: XOR Classification")
    print("   XOR cannot be solved by linear classifiers!")
    print("   This is why we need the non-linearity of neural networks.")
    
    # Create dataset
    X, y = create_xor_dataset()
    
    print(f"\n   Dataset: {len(X)} samples")
    print(f"   Input dimension: {X.shape[1]}")
    print(f"   Classes: {np.unique(y.flatten())}")
    
    # Create and train network
    print("\n🧠 Network Architecture:")
    print("   Input (2) -> Hidden (4, ReLU) -> Output (1, Sigmoid)")
    
    print("\n📈 Training (watch the loss decrease)...")
    nn = NeuralNetworkFromScratch(input_size=2, hidden_size=4, output_size=1, learning_rate=0.5)
    losses = nn.train(X, y, epochs=1000, verbose=True)
    
    # Final accuracy
    predictions = nn.predict(X)
    accuracy = np.mean(predictions == y)
    print(f"\n   ✨ Final Accuracy: {accuracy:.2%}")
    
    # Visualize results
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    # Plot 1: Training loss
    axes[0].plot(losses, 'b-', linewidth=1)
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss (Binary Cross-Entropy)')
    axes[0].set_title('Training Loss Over Time\n(Gradient Descent in Action)')
    axes[0].grid(True, alpha=0.3)
    
    # Plot 2: Original data
    axes[1].scatter(X[y.flatten()==0, 0], X[y.flatten()==0, 1], 
                   c='blue', label='Class 0', alpha=0.7)
    axes[1].scatter(X[y.flatten()==1, 0], X[y.flatten()==1, 1], 
                   c='red', label='Class 1', alpha=0.7)
    axes[1].set_xlabel('Feature 1')
    axes[1].set_ylabel('Feature 2')
    axes[1].set_title('XOR Data Distribution\n(Non-linearly Separable)')
    axes[1].legend()
    
    # Plot 3: Decision boundary
    xx, yy = np.meshgrid(np.linspace(-1.5, 1.5, 100), np.linspace(-1.5, 1.5, 100))
    grid_points = np.c_[xx.ravel(), yy.ravel()]
    Z = nn.forward(grid_points)
    Z = Z.reshape(xx.shape)
    
    axes[2].contourf(xx, yy, Z, levels=np.linspace(0, 1, 11), cmap='RdBu_r', alpha=0.8)
    axes[2].scatter(X[y.flatten()==0, 0], X[y.flatten()==0, 1], c='blue', edgecolors='white')
    axes[2].scatter(X[y.flatten()==1, 0], X[y.flatten()==1, 1], c='red', edgecolors='white')
    axes[2].set_xlabel('Feature 1')
    axes[2].set_ylabel('Feature 2')
    axes[2].set_title('Learned Decision Boundary\n(Non-linear!)')
    axes[2].set_xlim(-1.5, 1.5)
    axes[2].set_ylim(-1.5, 1.5)
    
    plt.tight_layout()
    plt.savefig('output_nn_from_scratch.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_nn_from_scratch.png")
    
    return nn


def demo_pytorch_implementation():
    """Demonstrate the same network using PyTorch."""
    if not PYTORCH_AVAILABLE:
        print("\n⚠️  Skipping PyTorch demo (not installed)")
        return None
    
    print("\n" + "="*60)
    print("NEURAL NETWORK WITH PYTORCH")
    print("="*60)
    
    print("\n📝 Note: Same architecture, but using a modern framework")
    print("   PyTorch handles gradients automatically (autograd)")
    
    # Create dataset
    X_np, y_np = create_xor_dataset()
    X = torch.FloatTensor(X_np)
    y = torch.FloatTensor(y_np)
    
    # Define network using PyTorch
    class SimpleNN(nn.Module):
        def __init__(self):
            super(SimpleNN, self).__init__()
            self.layer1 = nn.Linear(2, 4)
            self.layer2 = nn.Linear(4, 1)
            self.relu = nn.ReLU()
            self.sigmoid = nn.Sigmoid()
        
        def forward(self, x):
            x = self.relu(self.layer1(x))
            x = self.sigmoid(self.layer2(x))
            return x
    
    print("\n🧠 PyTorch Network Definition:")
    print("""
    class SimpleNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.layer1 = nn.Linear(2, 4)   # Input -> Hidden
            self.layer2 = nn.Linear(4, 1)   # Hidden -> Output
            self.relu = nn.ReLU()
            self.sigmoid = nn.Sigmoid()
        
        def forward(self, x):
            x = self.relu(self.layer1(x))
            x = self.sigmoid(self.layer2(x))
            return x
    """)
    
    # Initialize
    model = SimpleNN()
    criterion = nn.BCELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.1)
    
    print("📈 Training with PyTorch...")
    losses = []
    
    for epoch in range(1000):
        # Forward pass
        outputs = model(X)
        loss = criterion(outputs, y)
        
        # Backward pass (automatic!)
        optimizer.zero_grad()
        loss.backward()  # PyTorch computes all gradients automatically
        optimizer.step()
        
        losses.append(loss.item())
        
        if epoch % 100 == 0:
            predictions = (outputs > 0.5).float()
            accuracy = (predictions == y).float().mean()
            print(f"   Epoch {epoch:4d}: Loss = {loss.item():.4f}, Accuracy = {accuracy:.2%}")
    
    # Final accuracy
    with torch.no_grad():
        predictions = (model(X) > 0.5).float()
        accuracy = (predictions == y).float().mean()
    print(f"\n   ✨ Final Accuracy: {accuracy:.2%}")
    
    # Visualize
    plt.figure(figsize=(10, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(losses, 'b-', linewidth=1)
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('PyTorch Training Loss')
    plt.grid(True, alpha=0.3)
    
    plt.subplot(1, 2, 2)
    xx, yy = np.meshgrid(np.linspace(-1.5, 1.5, 100), np.linspace(-1.5, 1.5, 100))
    grid_tensor = torch.FloatTensor(np.c_[xx.ravel(), yy.ravel()])
    with torch.no_grad():
        Z = model(grid_tensor).numpy().reshape(xx.shape)
    
    plt.contourf(xx, yy, Z, levels=np.linspace(0, 1, 11), cmap='RdBu_r', alpha=0.8)
    plt.scatter(X_np[y_np.flatten()==0, 0], X_np[y_np.flatten()==0, 1], c='blue', edgecolors='white')
    plt.scatter(X_np[y_np.flatten()==1, 0], X_np[y_np.flatten()==1, 1], c='red', edgecolors='white')
    plt.xlabel('Feature 1')
    plt.ylabel('Feature 2')
    plt.title('PyTorch Decision Boundary')
    
    plt.tight_layout()
    plt.savefig('output_nn_pytorch.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_nn_pytorch.png")
    
    return model


def explain_backpropagation():
    """Visual explanation of backpropagation."""
    print("\n" + "="*60)
    print("HOW BACKPROPAGATION WORKS")
    print("="*60)
    
    explanation = """
    
    ┌─────────────────────────────────────────────────────────────────┐
    │                    BACKPROPAGATION EXPLAINED                     │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  FORWARD PASS (Making Predictions):                             │
    │  ──────────────────────────────────                             │
    │                                                                  │
    │    Input (X)                                                     │
    │        │                                                         │
    │        ↓ × W₁ + b₁                                               │
    │    ┌───────┐                                                     │
    │    │Hidden │ ← Apply activation (ReLU, Sigmoid, etc.)           │
    │    └───────┘                                                     │
    │        │                                                         │
    │        ↓ × W₂ + b₂                                               │
    │    ┌───────┐                                                     │
    │    │Output │ ← Our prediction (ŷ)                               │
    │    └───────┘                                                     │
    │        │                                                         │
    │        ↓                                                         │
    │    ┌───────┐                                                     │
    │    │ Loss  │ ← Compare to true value: L(y, ŷ)                   │
    │    └───────┘                                                     │
    │                                                                  │
    │  BACKWARD PASS (Learning from Mistakes):                         │
    │  ───────────────────────────────────────                         │
    │                                                                  │
    │    Loss                                                          │
    │        │                                                         │
    │        ↓ ∂L/∂W₂  (How much did W₂ contribute to error?)         │
    │    ┌───────┐                                                     │
    │    │Update │ → W₂ = W₂ - lr × ∂L/∂W₂                            │
    │    │  W₂   │                                                     │
    │    └───────┘                                                     │
    │        │                                                         │
    │        ↓ ∂L/∂W₁  (Chain rule: ∂L/∂W₁ = ∂L/∂a₁ × ∂a₁/∂W₁)        │
    │    ┌───────┐                                                     │
    │    │Update │ → W₁ = W₁ - lr × ∂L/∂W₁                            │
    │    │  W₁   │                                                     │
    │    └───────┘                                                     │
    │                                                                  │
    │  The CHAIN RULE is key:                                          │
    │  ∂L/∂W₁ = ∂L/∂output × ∂output/∂hidden × ∂hidden/∂W₁            │
    │                                                                  │
    │  This is why it's called "backpropagation" - we propagate       │
    │  the error backwards through the network!                        │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    
    KEY INSIGHT: Each weight is adjusted proportionally to how much 
    it contributed to the error. Weights that caused more error get 
    bigger updates. This is gradient descent applied to neural networks.
    """
    print(explanation)


def main():
    """Run all neural network demonstrations."""
    print("\n" + "🧠"*30)
    print("\n   NEURAL NETWORK DEMONSTRATION")
    print("   From Scratch + PyTorch Comparison")
    print("\n" + "🧠"*30)
    
    # Explain the concept
    explain_backpropagation()
    
    # Run demonstrations
    demo_scratch_implementation()
    demo_pytorch_implementation()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_nn_from_scratch.png")
    if PYTORCH_AVAILABLE:
        print("   - output_nn_pytorch.png")
    print("\n💡 Key takeaways:")
    print("   1. Neural networks learn by adjusting weights to minimize error")
    print("   2. Backpropagation uses chain rule to compute gradients")
    print("   3. Non-linear activations allow learning complex patterns")
    print("   4. Frameworks like PyTorch automate gradient computation\n")


if __name__ == "__main__":
    main()


