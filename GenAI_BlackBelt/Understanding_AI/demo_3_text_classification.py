#!/usr/bin/env python3
"""
Demo 3: Text Classification - Traditional ML vs Deep Learning Approach
=======================================================================

This script demonstrates the evolution of NLP:
1. Traditional ML: Bag of Words + Logistic Regression
2. Modern approach: Neural Networks with learned representations

Perfect for explaining: "Here's how we evolved from feature engineering
to learned representations, which is the foundation of modern LLMs."

Real-world context: This is exactly what our LangGraph agent does 
internally - understanding user queries to route them to the right tools.

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt
from collections import Counter
import re
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

# Set random seed
np.random.seed(42)


# Sample dataset: Network-related support tickets
# Categories: hardware, software, connectivity, security
SAMPLE_DATA = [
    # Hardware issues
    ("Server disk is full and needs replacement", "hardware"),
    ("Fan making loud noise in rack unit", "hardware"),
    ("Memory modules showing errors", "hardware"),
    ("Power supply failure in switch", "hardware"),
    ("Hard drive SMART warning detected", "hardware"),
    ("CPU temperature exceeding threshold", "hardware"),
    ("RAID controller battery needs replacement", "hardware"),
    ("Network card showing hardware errors", "hardware"),
    ("Blade server not powering on", "hardware"),
    ("UPS battery backup failing", "hardware"),
    
    # Software issues
    ("Application crashes on startup", "software"),
    ("Software update failed to install", "software"),
    ("Database query running slowly", "software"),
    ("Configuration file corrupted", "software"),
    ("Service not starting after reboot", "software"),
    ("Memory leak in application", "software"),
    ("API returning error codes", "software"),
    ("Scheduled job failing to execute", "software"),
    ("Version compatibility issue detected", "software"),
    ("Application license expired", "software"),
    
    # Connectivity issues
    ("Cannot ping remote server", "connectivity"),
    ("Network timeout errors occurring", "connectivity"),
    ("VPN connection dropping frequently", "connectivity"),
    ("DNS resolution failing", "connectivity"),
    ("High packet loss on interface", "connectivity"),
    ("Bandwidth utilization at 100%", "connectivity"),
    ("VLAN configuration not working", "connectivity"),
    ("Routing table not updating", "connectivity"),
    ("Latency spikes to remote site", "connectivity"),
    ("Load balancer not distributing traffic", "connectivity"),
    
    # Security issues  
    ("Unauthorized login attempts detected", "security"),
    ("Firewall blocking legitimate traffic", "security"),
    ("Certificate expired warning", "security"),
    ("Suspicious network activity alert", "security"),
    ("Port scan detected from external IP", "security"),
    ("Access control list needs update", "security"),
    ("Password policy violation logged", "security"),
    ("Malware signature detected", "security"),
    ("Encryption key rotation needed", "security"),
    ("Two-factor authentication failing", "security"),
]


def preprocess_text(text):
    """
    Simple text preprocessing:
    - Lowercase
    - Remove special characters
    - Tokenize
    """
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    tokens = text.split()
    return tokens


class BagOfWordsVectorizer:
    """
    Traditional ML approach: Bag of Words
    
    This converts text into numerical vectors by counting word occurrences.
    It's simple but loses word order and context.
    """
    
    def __init__(self, max_features=100):
        self.max_features = max_features
        self.vocabulary = {}
    
    def fit(self, texts):
        """Build vocabulary from training texts."""
        word_counts = Counter()
        
        for text in texts:
            tokens = preprocess_text(text)
            word_counts.update(tokens)
        
        # Keep most common words
        most_common = word_counts.most_common(self.max_features)
        self.vocabulary = {word: idx for idx, (word, _) in enumerate(most_common)}
        
        print(f"   Vocabulary size: {len(self.vocabulary)} words")
        print(f"   Top 10 words: {list(self.vocabulary.keys())[:10]}")
    
    def transform(self, texts):
        """Convert texts to BoW vectors."""
        vectors = np.zeros((len(texts), len(self.vocabulary)))
        
        for i, text in enumerate(texts):
            tokens = preprocess_text(text)
            for token in tokens:
                if token in self.vocabulary:
                    vectors[i, self.vocabulary[token]] += 1
        
        return vectors
    
    def fit_transform(self, texts):
        """Fit and transform in one step."""
        self.fit(texts)
        return self.transform(texts)


class SimpleNeuralTextClassifier:
    """
    Simple neural network for text classification.
    
    This demonstrates how neural networks can learn representations
    from the BoW features, potentially capturing feature interactions.
    """
    
    def __init__(self, input_size, hidden_size, output_size, lr=0.01):
        self.lr = lr
        
        # Two-layer network
        self.W1 = np.random.randn(input_size, hidden_size) * 0.1
        self.b1 = np.zeros((1, hidden_size))
        self.W2 = np.random.randn(hidden_size, output_size) * 0.1
        self.b2 = np.zeros((1, output_size))
        
        self.losses = []
    
    def relu(self, z):
        return np.maximum(0, z)
    
    def relu_derivative(self, z):
        return (z > 0).astype(float)
    
    def softmax(self, z):
        """Softmax for multi-class output."""
        exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
        return exp_z / np.sum(exp_z, axis=1, keepdims=True)
    
    def forward(self, X):
        self.z1 = X @ self.W1 + self.b1
        self.a1 = self.relu(self.z1)
        self.z2 = self.a1 @ self.W2 + self.b2
        self.a2 = self.softmax(self.z2)
        return self.a2
    
    def backward(self, X, y_onehot, output):
        m = X.shape[0]
        
        delta2 = output - y_onehot
        dW2 = (self.a1.T @ delta2) / m
        db2 = np.sum(delta2, axis=0, keepdims=True) / m
        
        delta1 = (delta2 @ self.W2.T) * self.relu_derivative(self.z1)
        dW1 = (X.T @ delta1) / m
        db1 = np.sum(delta1, axis=0, keepdims=True) / m
        
        self.W2 -= self.lr * dW2
        self.b2 -= self.lr * db2
        self.W1 -= self.lr * dW1
        self.b1 -= self.lr * db1
    
    def compute_loss(self, y_onehot, output):
        epsilon = 1e-15
        return -np.mean(np.sum(y_onehot * np.log(output + epsilon), axis=1))
    
    def train(self, X, y_onehot, epochs=500, verbose=True):
        for epoch in range(epochs):
            output = self.forward(X)
            loss = self.compute_loss(y_onehot, output)
            self.losses.append(loss)
            self.backward(X, y_onehot, output)
            
            if verbose and epoch % 100 == 0:
                predictions = np.argmax(output, axis=1)
                actual = np.argmax(y_onehot, axis=1)
                accuracy = np.mean(predictions == actual)
                print(f"   Epoch {epoch:4d}: Loss = {loss:.4f}, Accuracy = {accuracy:.2%}")
    
    def predict(self, X):
        return np.argmax(self.forward(X), axis=1)


def demo_traditional_ml():
    """Demonstrate traditional ML approach with BoW + Logistic Regression."""
    print("\n" + "="*60)
    print("TRADITIONAL ML: Bag of Words + Logistic Regression")
    print("="*60)
    
    print("\n📊 Dataset: Network Support Tickets")
    print(f"   {len(SAMPLE_DATA)} samples across 4 categories")
    print("   Categories: hardware, software, connectivity, security")
    
    # Prepare data
    texts = [text for text, _ in SAMPLE_DATA]
    labels = [label for _, label in SAMPLE_DATA]
    
    # Create label encoder
    unique_labels = sorted(set(labels))
    label_to_idx = {label: idx for idx, label in enumerate(unique_labels)}
    y = np.array([label_to_idx[label] for label in labels])
    
    print(f"\n📝 Step 1: Text Preprocessing")
    print(f"   Example: '{texts[0]}'")
    print(f"   Tokens: {preprocess_text(texts[0])}")
    
    print(f"\n📝 Step 2: Bag of Words Vectorization")
    vectorizer = BagOfWordsVectorizer(max_features=50)
    X = vectorizer.fit_transform(texts)
    print(f"   Feature matrix shape: {X.shape}")
    print(f"   Each text is now a {X.shape[1]}-dimensional vector")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    
    print(f"\n📝 Step 3: Train Logistic Regression")
    clf = LogisticRegression(max_iter=1000, random_state=42)
    clf.fit(X_train, y_train)
    
    # Evaluate
    y_pred = clf.predict(X_test)
    accuracy = np.mean(y_pred == y_test)
    print(f"   Test Accuracy: {accuracy:.2%}")
    
    # Detailed report
    print("\n📊 Classification Report:")
    print(classification_report(y_test, y_pred, target_names=unique_labels))
    
    # Visualize confusion matrix
    plt.figure(figsize=(8, 6))
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=unique_labels, yticklabels=unique_labels)
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.title('Traditional ML: Confusion Matrix\n(BoW + Logistic Regression)')
    plt.tight_layout()
    plt.savefig('output_text_traditional_ml.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_text_traditional_ml.png")
    
    # Show most important features per class
    print("\n📝 Most Important Words per Category:")
    for idx, label in enumerate(unique_labels):
        coefs = clf.coef_[idx]
        top_indices = np.argsort(coefs)[-5:][::-1]
        idx_to_word = {v: k for k, v in vectorizer.vocabulary.items()}
        top_words = [idx_to_word.get(i, 'N/A') for i in top_indices if i < len(idx_to_word)]
        print(f"   {label:12s}: {', '.join(top_words)}")
    
    return clf, vectorizer, unique_labels


def demo_neural_approach():
    """Demonstrate neural network approach."""
    print("\n" + "="*60)
    print("NEURAL NETWORK: Learning Feature Interactions")
    print("="*60)
    
    # Prepare data
    texts = [text for text, _ in SAMPLE_DATA]
    labels = [label for _, label in SAMPLE_DATA]
    
    unique_labels = sorted(set(labels))
    label_to_idx = {label: idx for idx, label in enumerate(unique_labels)}
    y = np.array([label_to_idx[label] for label in labels])
    
    # One-hot encode labels
    y_onehot = np.zeros((len(y), len(unique_labels)))
    y_onehot[np.arange(len(y)), y] = 1
    
    # Vectorize
    vectorizer = BagOfWordsVectorizer(max_features=50)
    X = vectorizer.fit_transform(texts)
    
    print("\n📝 Key Difference: Neural networks can learn feature interactions")
    print("   While BoW treats each word independently, neural networks can")
    print("   learn that combinations like 'disk' + 'full' = hardware issue")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_onehot, test_size=0.3, random_state=42
    )
    y_test_labels = np.argmax(y_test, axis=1)
    
    print("\n🧠 Network Architecture:")
    print(f"   Input ({X.shape[1]}) -> Hidden (16, ReLU) -> Output ({len(unique_labels)}, Softmax)")
    
    print("\n📈 Training Neural Network...")
    nn = SimpleNeuralTextClassifier(
        input_size=X.shape[1],
        hidden_size=16,
        output_size=len(unique_labels),
        lr=0.1
    )
    nn.train(X_train, y_train, epochs=500, verbose=True)
    
    # Evaluate
    y_pred = nn.predict(X_test)
    accuracy = np.mean(y_pred == y_test_labels)
    print(f"\n   ✨ Test Accuracy: {accuracy:.2%}")
    
    # Visualize
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    # Training loss
    axes[0].plot(nn.losses, 'b-', linewidth=1)
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Cross-Entropy Loss')
    axes[0].set_title('Neural Network Training Loss')
    axes[0].grid(True, alpha=0.3)
    
    # Confusion matrix
    cm = confusion_matrix(y_test_labels, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Greens', ax=axes[1],
                xticklabels=unique_labels, yticklabels=unique_labels)
    axes[1].set_xlabel('Predicted')
    axes[1].set_ylabel('Actual')
    axes[1].set_title('Neural Network: Confusion Matrix')
    
    plt.tight_layout()
    plt.savefig('output_text_neural_network.png', dpi=150)
    plt.close()
    print("\n   ✅ Saved: output_text_neural_network.png")
    
    return nn


def explain_evolution_to_transformers():
    """Explain how this connects to modern LLMs."""
    print("\n" + "="*60)
    print("FROM BOW TO TRANSFORMERS: The Evolution")
    print("="*60)
    
    explanation = """
    ┌─────────────────────────────────────────────────────────────────┐
    │              EVOLUTION OF TEXT REPRESENTATION                    │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  1. BAG OF WORDS (What we just demo'd)                          │
    │     ├── Pros: Simple, interpretable                              │
    │     ├── Cons: Loses word order, no semantics                     │
    │     └── "cat sits mat" = "mat sits cat"                          │
    │                                                                  │
    │  2. TF-IDF (Improvement on BoW)                                  │
    │     ├── Weights words by importance                              │
    │     ├── Rare words get higher weight                             │
    │     └── Still no word order or semantics                         │
    │                                                                  │
    │  3. WORD EMBEDDINGS (Word2Vec, GloVe)                           │
    │     ├── Dense vector representation                              │
    │     ├── Captures semantic similarity                             │
    │     │   king - man + woman ≈ queen                               │
    │     └── Fixed embedding (same word = same vector always)         │
    │                                                                  │
    │  4. RECURRENT NEURAL NETWORKS (LSTM, GRU)                       │
    │     ├── Processes sequences in order                             │
    │     ├── Captures context and dependencies                        │
    │     └── Limitation: Sequential (slow), long-range issues         │
    │                                                                  │
    │  5. TRANSFORMERS (Current State-of-the-Art)                     │
    │     ├── Self-attention: parallel processing                      │
    │     ├── Contextual embeddings (same word, different meanings)    │
    │     ├── Captures long-range dependencies                         │
    │     └── Foundation for GPT, BERT, LLaMA                          │
    │                                                                  │
    │  Connection to LangGraph Agent:                                  │
    │  ───────────────────────────────                                 │
    │  Our agent uses a Transformer-based LLM (GPT-4/Claude) that      │
    │  understands user queries at a deep semantic level, far beyond   │
    │  what BoW or simple neural networks can achieve.                 │
    │                                                                  │
    │  When a user asks: "My server's disk seems to be running out"    │
    │  The LLM understands:                                            │
    │  - "disk running out" → storage issue                            │
    │  - Context: likely needs monitoring or cleanup                    │
    │  - Should invoke: metrics checking tools                          │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(explanation)


def demo_live_classification():
    """Interactive demo of the trained classifier."""
    print("\n" + "="*60)
    print("LIVE CLASSIFICATION DEMO")
    print("="*60)
    
    # Train classifier
    texts = [text for text, _ in SAMPLE_DATA]
    labels = [label for _, label in SAMPLE_DATA]
    
    unique_labels = sorted(set(labels))
    label_to_idx = {label: idx for idx, label in enumerate(unique_labels)}
    y = np.array([label_to_idx[label] for label in labels])
    
    vectorizer = BagOfWordsVectorizer(max_features=50)
    X = vectorizer.fit_transform(texts)
    
    clf = LogisticRegression(max_iter=1000, random_state=42)
    clf.fit(X, y)
    
    # Test examples
    test_queries = [
        "The router keeps losing connection to the network",
        "Disk showing SMART errors and making clicking sounds", 
        "Someone is trying to hack into the system",
        "The monitoring application keeps crashing",
        "Unable to reach the backup server",
    ]
    
    print("\n📝 Testing with new queries:\n")
    
    for query in test_queries:
        X_test = vectorizer.transform([query])
        prediction = clf.predict(X_test)[0]
        probabilities = clf.predict_proba(X_test)[0]
        
        print(f"   Query: '{query}'")
        print(f"   └── Predicted: {unique_labels[prediction].upper()}")
        print(f"   └── Confidence: ", end="")
        for label, prob in zip(unique_labels, probabilities):
            print(f"{label}:{prob:.0%} ", end="")
        print("\n")


def main():
    """Run all text classification demonstrations."""
    print("\n" + "🧠"*30)
    print("\n   TEXT CLASSIFICATION DEMONSTRATION")
    print("   Traditional ML vs Neural Networks")
    print("\n" + "🧠"*30)
    
    # Run demonstrations
    demo_traditional_ml()
    demo_neural_approach()
    explain_evolution_to_transformers()
    demo_live_classification()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_text_traditional_ml.png")
    print("   - output_text_neural_network.png")
    print("\n💡 Key takeaways:")
    print("   1. BoW is simple but loses context and word order")
    print("   2. Neural networks can learn feature interactions")
    print("   3. Modern LLMs (Transformers) understand deep semantics")
    print("   4. This is how our LangGraph agent understands queries!\n")


if __name__ == "__main__":
    main()


