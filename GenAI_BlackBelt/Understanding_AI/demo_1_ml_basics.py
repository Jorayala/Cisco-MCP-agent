#!/usr/bin/env python3
"""
Demo 1: Machine Learning Basics - Supervised vs Unsupervised Learning
======================================================================

This script demonstrates the fundamental distinction between:
1. Supervised Learning (Classification and Regression)
2. Unsupervised Learning (Clustering)

Perfect for explaining to a panel: "Here's a practical demonstration 
showing how ML algorithms learn differently based on whether we 
provide labels (supervised) or let them discover patterns (unsupervised)."

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification, make_blobs, make_regression
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, silhouette_score, mean_squared_error

# Set random seed for reproducibility
np.random.seed(42)


def demo_supervised_classification():
    """
    Demonstrates supervised classification learning.
    We provide labeled data and the algorithm learns to predict labels.
    """
    print("\n" + "="*60)
    print("SUPERVISED LEARNING: Classification")
    print("="*60)
    
    # Generate synthetic labeled data (2 features, 2 classes)
    # This simulates labeled training data like "normal traffic" vs "anomaly"
    X, y = make_classification(
        n_samples=200, 
        n_features=2, 
        n_redundant=0, 
        n_informative=2,
        n_clusters_per_class=1, 
        random_state=42
    )
    
    # Split into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    
    print(f"\n📊 Dataset: {len(X)} samples, 2 features, 2 classes")
    print(f"   Training set: {len(X_train)} samples")
    print(f"   Test set: {len(X_test)} samples")
    
    # Train multiple classifiers
    classifiers = {
        "Logistic Regression": LogisticRegression(),
        "Decision Tree": DecisionTreeClassifier(max_depth=5)
    }
    
    print("\n📈 Training classifiers with LABELED data...")
    print("   (This is supervised learning - we tell the model what each sample is)")
    
    results = {}
    for name, clf in classifiers.items():
        clf.fit(X_train, y_train)  # Learn from labeled data
        y_pred = clf.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        results[name] = accuracy
        print(f"\n   {name}:")
        print(f"   └── Accuracy: {accuracy:.2%}")
    
    # Visualization
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    # Plot 1: Original labeled data
    axes[0].scatter(X[y==0, 0], X[y==0, 1], c='blue', label='Class 0', alpha=0.7)
    axes[0].scatter(X[y==1, 0], X[y==1, 1], c='red', label='Class 1', alpha=0.7)
    axes[0].set_title('Original Labeled Data\n(Supervised Learning Input)')
    axes[0].set_xlabel('Feature 1')
    axes[0].set_ylabel('Feature 2')
    axes[0].legend()
    
    # Plot 2 & 3: Decision boundaries
    for idx, (name, clf) in enumerate(classifiers.items()):
        ax = axes[idx + 1]
        
        # Create mesh for decision boundary
        x_min, x_max = X[:, 0].min() - 0.5, X[:, 0].max() + 0.5
        y_min, y_max = X[:, 1].min() - 0.5, X[:, 1].max() + 0.5
        xx, yy = np.meshgrid(np.linspace(x_min, x_max, 100),
                             np.linspace(y_min, y_max, 100))
        
        Z = clf.predict(np.c_[xx.ravel(), yy.ravel()])
        Z = Z.reshape(xx.shape)
        
        ax.contourf(xx, yy, Z, alpha=0.3, cmap='RdBu')
        ax.scatter(X[y==0, 0], X[y==0, 1], c='blue', label='Class 0', alpha=0.7)
        ax.scatter(X[y==1, 0], X[y==1, 1], c='red', label='Class 1', alpha=0.7)
        ax.set_title(f'{name}\n(Accuracy: {results[name]:.2%})')
        ax.set_xlabel('Feature 1')
        ax.set_ylabel('Feature 2')
    
    plt.tight_layout()
    plt.savefig('output_supervised_classification.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_supervised_classification.png")
    
    return results


def demo_supervised_regression():
    """
    Demonstrates supervised regression learning.
    Predicting continuous values instead of categories.
    """
    print("\n" + "="*60)
    print("SUPERVISED LEARNING: Regression")
    print("="*60)
    
    # Generate synthetic data for regression
    # This simulates predicting network latency based on traffic volume
    X, y = make_regression(n_samples=100, n_features=1, noise=15, random_state=42)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    
    print(f"\n📊 Dataset: {len(X)} samples, predicting continuous values")
    print("   Real-world analogy: Predicting network latency based on load")
    
    # Train linear regression
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    print(f"\n📈 Linear Regression Results:")
    print(f"   └── RMSE: {rmse:.2f}")
    print(f"   └── Coefficient: {model.coef_[0]:.2f}")
    print(f"   └── Intercept: {model.intercept_:.2f}")
    
    # Visualization
    plt.figure(figsize=(10, 5))
    
    plt.subplot(1, 2, 1)
    plt.scatter(X_train, y_train, c='blue', alpha=0.7, label='Training Data')
    plt.scatter(X_test, y_test, c='green', alpha=0.7, label='Test Data')
    plt.xlabel('Feature (e.g., Network Load)')
    plt.ylabel('Target (e.g., Latency)')
    plt.title('Original Data')
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.scatter(X_test, y_test, c='green', alpha=0.7, label='Actual')
    plt.scatter(X_test, y_pred, c='red', alpha=0.7, label='Predicted')
    
    # Plot regression line
    X_line = np.linspace(X.min(), X.max(), 100).reshape(-1, 1)
    y_line = model.predict(X_line)
    plt.plot(X_line, y_line, 'r-', linewidth=2, label='Regression Line')
    
    plt.xlabel('Feature')
    plt.ylabel('Target')
    plt.title(f'Regression Predictions (RMSE: {rmse:.2f})')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('output_supervised_regression.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_supervised_regression.png")


def demo_unsupervised_clustering():
    """
    Demonstrates unsupervised learning through clustering.
    No labels provided - algorithm discovers patterns on its own.
    """
    print("\n" + "="*60)
    print("UNSUPERVISED LEARNING: Clustering")
    print("="*60)
    
    # Generate data WITHOUT labels (unsupervised scenario)
    # Algorithm must discover the structure itself
    X, true_labels = make_blobs(
        n_samples=300, 
        centers=4, 
        cluster_std=0.8, 
        random_state=42
    )
    
    print(f"\n📊 Dataset: {len(X)} samples, NO LABELS provided")
    print("   Real-world analogy: Discovering customer segments without predefined groups")
    print("   Or: Finding patterns in network traffic without labeled attack data")
    
    # Try different numbers of clusters
    print("\n📈 K-Means Clustering (algorithm discovers groups)...")
    
    k_values = [2, 3, 4, 5, 6]
    silhouette_scores = []
    
    for k in k_values:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(X)
        score = silhouette_score(X, cluster_labels)
        silhouette_scores.append(score)
        print(f"   K={k}: Silhouette Score = {score:.3f}")
    
    # Find optimal K
    best_k = k_values[np.argmax(silhouette_scores)]
    print(f"\n   ✨ Optimal K = {best_k} (highest silhouette score)")
    
    # Final clustering with optimal K
    kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    final_labels = kmeans.fit_predict(X)
    
    # Visualization
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    
    # Plot 1: Raw data (no labels visible to algorithm)
    axes[0].scatter(X[:, 0], X[:, 1], c='gray', alpha=0.6)
    axes[0].set_title('Raw Unlabeled Data\n(What the algorithm sees)')
    axes[0].set_xlabel('Feature 1')
    axes[0].set_ylabel('Feature 2')
    
    # Plot 2: Discovered clusters
    scatter = axes[1].scatter(X[:, 0], X[:, 1], c=final_labels, cmap='viridis', alpha=0.7)
    axes[1].scatter(kmeans.cluster_centers_[:, 0], kmeans.cluster_centers_[:, 1], 
                   c='red', marker='X', s=200, edgecolors='black', linewidths=2)
    axes[1].set_title(f'Discovered Clusters (K={best_k})\n(Pattern found by algorithm)')
    axes[1].set_xlabel('Feature 1')
    axes[1].set_ylabel('Feature 2')
    
    # Plot 3: Silhouette score analysis
    axes[2].plot(k_values, silhouette_scores, 'bo-', linewidth=2, markersize=8)
    axes[2].axvline(x=best_k, color='r', linestyle='--', label=f'Optimal K={best_k}')
    axes[2].set_xlabel('Number of Clusters (K)')
    axes[2].set_ylabel('Silhouette Score')
    axes[2].set_title('Finding Optimal K\n(Elbow Method Alternative)')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('output_unsupervised_clustering.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_unsupervised_clustering.png")


def demo_comparison():
    """
    Side-by-side comparison highlighting the key differences.
    """
    print("\n" + "="*60)
    print("KEY DIFFERENCES: Supervised vs Unsupervised")
    print("="*60)
    
    comparison = """
    ┌─────────────────────────────────────────────────────────────────┐
    │                    SUPERVISED LEARNING                          │
    ├─────────────────────────────────────────────────────────────────┤
    │  ✓ Requires labeled training data (X → y mapping)              │
    │  ✓ Goal: Learn the mapping from input to output                 │
    │  ✓ Can evaluate performance with ground truth                   │
    │  ✓ Examples: Classification, Regression                         │
    │  ✓ Use case: Spam detection (spam/not spam labels exist)        │
    └─────────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────────────────────────────┐
    │                   UNSUPERVISED LEARNING                         │
    ├─────────────────────────────────────────────────────────────────┤
    │  ✓ No labels needed (only X, no y)                              │
    │  ✓ Goal: Discover hidden patterns or structures                 │
    │  ✓ Evaluation is more subjective                                │
    │  ✓ Examples: Clustering, Dimensionality Reduction               │
    │  ✓ Use case: Customer segmentation (no predefined groups)       │
    └─────────────────────────────────────────────────────────────────┘

    Real-World Network Example:
    - Supervised: "Is this traffic an attack?" (need labeled attack data)
    - Unsupervised: "What types of traffic patterns exist?" (discover naturally)
    """
    print(comparison)


def main():
    """Run all demonstrations."""
    print("\n" + "🧠"*30)
    print("\n   MACHINE LEARNING BASICS DEMONSTRATION")
    print("   Supervised vs Unsupervised Learning")
    print("\n" + "🧠"*30)
    
    # Run all demos
    demo_supervised_classification()
    demo_supervised_regression()
    demo_unsupervised_clustering()
    demo_comparison()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_supervised_classification.png")
    print("   - output_supervised_regression.png")
    print("   - output_unsupervised_clustering.png")
    print("\n💡 Key takeaway: The fundamental difference is whether we")
    print("   provide labels (supervised) or let the algorithm discover")
    print("   patterns on its own (unsupervised).\n")


if __name__ == "__main__":
    main()


