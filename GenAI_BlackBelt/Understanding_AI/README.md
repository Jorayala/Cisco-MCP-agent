# 🧠 Understanding AI - GenAI Black Belt Assessment

## Topic 1: AI Knowledge (40 points)

This directory contains comprehensive study materials and practical demonstrations for the **AI Knowledge** assessment criterion.

---

## 📋 Assessment Criteria

> **Understanding of AI, Machine Learning, and Deep Learning:** Demonstrate a comprehensive grasp of AI principles, including the distinctions and relationships between AI, machine learning, and deep learning. Exhibit proficiency in applying these concepts to solve complex real-world problems.

---

## 📚 Contents

### Documentation

| File | Description |
|------|-------------|
| `AI_ML_DL_Comprehensive_Guide.md` | **Main Study Document** - Exhaustive guide covering all AI/ML/DL concepts, relationships, and real-world applications |

### Practical Demonstrations

| Demo | File | Concepts Covered |
|------|------|------------------|
| Demo 1 | `demo_1_ml_basics.py` | Supervised vs Unsupervised Learning |
| Demo 2 | `demo_2_neural_network.py` | Neural Networks from scratch + PyTorch |
| Demo 3 | `demo_3_text_classification.py` | NLP: Traditional ML vs Neural approaches |
| Demo 4 | `demo_4_time_series.py` | Time Series Forecasting (connects to Cisco TSM) |
| Demo 5 | `demo_5_embeddings.py` | Embeddings & Semantic Search (RAG foundation) |

---

## 🚀 Quick Start

```bash
# Navigate to this directory
cd GenAI_BlackBelt/Understanding_AI

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run any demo
python demo_1_ml_basics.py
python demo_2_neural_network.py
python demo_3_text_classification.py
python demo_4_time_series.py
python demo_5_embeddings.py
```

---

## 🎯 Key Learning Points

### 1. The AI Hierarchy

```
AI (Artificial Intelligence)
└── ML (Machine Learning) 
    └── DL (Deep Learning)
        └── Generative AI / LLMs
```

### 2. When to Use What

| Scenario | Best Approach |
|----------|---------------|
| Small data, interpretability needed | Traditional ML (Random Forest, SVM) |
| Large data, complex patterns | Deep Learning (CNN, Transformers) |
| No labeled data | Unsupervised Learning (Clustering) |
| Sequential decisions | Reinforcement Learning |
| Text/Image generation | Generative AI (LLMs, Diffusion) |

### 3. Connection to This Project

The Cisco MCP Agent demonstrates all three levels:
- **AI**: LangGraph agent architecture for reasoning and tool orchestration
- **ML**: Cisco Time Series Model for metric forecasting
- **DL**: LLM (GPT-4/Claude) powering natural language understanding

---

## 📊 Demo Outputs

Each demo generates visualization files:

| Demo | Output Files |
|------|--------------|
| Demo 1 | `output_supervised_classification.png`, `output_supervised_regression.png`, `output_unsupervised_clustering.png` |
| Demo 2 | `output_nn_from_scratch.png`, `output_nn_pytorch.png` |
| Demo 3 | `output_text_traditional_ml.png`, `output_text_neural_network.png` |
| Demo 4 | `output_timeseries_components.png`, `output_timeseries_forecasting.png` |
| Demo 5 | `output_embeddings_visualization.png`, `output_embeddings_heatmap.png` |

---

## 💡 Presentation Tips

When presenting to the panel:

1. **Start with the hierarchy** - Show the AI → ML → DL relationship
2. **Use real examples** - Connect each concept to network/IT scenarios
3. **Show code demos** - Run the appropriate demo for practical illustration
4. **Connect to your project** - Explain how these concepts are used in the Cisco MCP Agent

### Example Talking Points

> "Speaking of the difference between supervised and unsupervised learning, I have this small implementation that demonstrates both approaches with a visual comparison..."

> "To illustrate how neural networks learn, here's a from-scratch implementation that shows backpropagation step by step..."

> "This time series demo is directly relevant to how our Cisco Time Series Model works for metric forecasting..."

---

## 📖 Study Order

1. Read `AI_ML_DL_Comprehensive_Guide.md` completely
2. Run `demo_1_ml_basics.py` - understand supervised vs unsupervised
3. Run `demo_2_neural_network.py` - grasp how neural networks learn
4. Run `demo_3_text_classification.py` - see NLP evolution
5. Run `demo_4_time_series.py` - connect to Cisco TSM
6. Run `demo_5_embeddings.py` - understand RAG foundation

---

## ✅ Self-Assessment Questions

Before the panel, make sure you can answer:

1. What is the relationship between AI, ML, and Deep Learning?
2. When would you choose traditional ML over Deep Learning?
3. Explain supervised vs unsupervised learning with examples
4. How does backpropagation work?
5. What are Transformers and why are they important?
6. How does your Cisco MCP Agent use AI/ML/DL concepts?
7. What is the bias-variance tradeoff?
8. What are embeddings and how do they enable RAG?

*All answers are in `AI_ML_DL_Comprehensive_Guide.md`*

---

*Last Updated: December 2024*


