#!/usr/bin/env python3
"""
Demo 4: LLM Deployment Strategies
==================================

This script covers LLM deployment considerations:
- API vs self-hosted
- Optimization techniques
- Scalability considerations

Author: AI Knowledge Demo
"""

import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)


def compare_deployment_options():
    """Compare different deployment options."""
    print("\n" + "="*60)
    print("DEPLOYMENT OPTIONS COMPARISON")
    print("="*60)
    
    comparison = """
    ┌─────────────────────────────────────────────────────────────────┐
    │              LLM DEPLOYMENT OPTIONS                              │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  OPTION 1: API SERVICES (OpenAI, Anthropic, Google)             │
    │  ═══════════════════════════════════════════════════            │
    │                                                                  │
    │  How it works:                                                   │
    │  Your App ──HTTP──> API Endpoint ──> LLM ──> Response           │
    │                                                                  │
    │  Pros:                        Cons:                              │
    │  ✓ No infrastructure          ✗ Data leaves your env            │
    │  ✓ Latest models              ✗ Per-token costs                 │
    │  ✓ High availability          ✗ Rate limits                     │
    │  ✓ Scales automatically       ✗ Vendor dependency               │
    │                                                                  │
    │  Cost: ~$0.01-0.03 per 1K tokens (GPT-4)                        │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  OPTION 2: SELF-HOSTED (Open Source Models)                     │
    │  ═══════════════════════════════════════════                    │
    │                                                                  │
    │  How it works:                                                   │
    │  Your App ──> Your GPU Server ──> LLaMA/Mistral ──> Response    │
    │                                                                  │
    │  Pros:                        Cons:                              │
    │  ✓ Data stays private         ✗ GPU infrastructure cost         │
    │  ✓ No per-token cost          ✗ Maintenance burden              │
    │  ✓ Full control               ✗ May be less capable             │
    │  ✓ Customizable               ✗ Scaling is your problem         │
    │                                                                  │
    │  Cost: GPU rental ~$1-5/hour (A100) + engineering time          │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  OPTION 3: HYBRID                                                │
    │  ═════════════════                                               │
    │                                                                  │
    │  Use different models for different tasks:                       │
    │  - Simple: Local 7B model (cheap, fast)                         │
    │  - Complex: GPT-4 API (expensive, capable)                      │
    │  - Embeddings: Local model (high volume)                        │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(comparison)


def visualize_cost_comparison():
    """Visualize cost comparison between options."""
    print("\n" + "="*60)
    print("COST COMPARISON")
    print("="*60)
    
    # Simulated costs at different scales
    requests_per_day = np.array([100, 1000, 10000, 100000, 1000000])
    avg_tokens = 2000  # tokens per request
    
    # API costs (per 1K tokens)
    gpt4_cost = requests_per_day * avg_tokens / 1000 * 0.03  # $0.03/1K
    gpt35_cost = requests_per_day * avg_tokens / 1000 * 0.002  # $0.002/1K
    
    # Self-hosted costs (fixed + variable)
    # Assume A100 can handle ~100 req/hour at 7B
    gpu_cost_per_hour = 3.0
    hours_per_day = 24
    
    # Scale GPUs based on load
    gpus_needed = np.ceil(requests_per_day / (100 * 24))
    self_hosted_cost = gpus_needed * gpu_cost_per_hour * hours_per_day
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Daily cost comparison
    ax = axes[0]
    ax.loglog(requests_per_day, gpt4_cost, 'r-o', label='GPT-4 API', linewidth=2)
    ax.loglog(requests_per_day, gpt35_cost, 'b-o', label='GPT-3.5 API', linewidth=2)
    ax.loglog(requests_per_day, self_hosted_cost, 'g-o', label='Self-Hosted (7B)', linewidth=2)
    ax.set_xlabel('Requests per Day')
    ax.set_ylabel('Daily Cost ($)')
    ax.set_title('Daily Cost by Request Volume')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Crossover analysis
    ax = axes[1]
    crossover_point = np.argmin(np.abs(gpt35_cost - self_hosted_cost))
    
    ax.fill_between(requests_per_day[:crossover_point+1], 0, 1, 
                    alpha=0.3, color='blue', label='API cheaper')
    ax.fill_between(requests_per_day[crossover_point:], 0, 1, 
                    alpha=0.3, color='green', label='Self-hosted cheaper')
    ax.axvline(x=requests_per_day[crossover_point], color='red', linestyle='--',
               label=f'Crossover: ~{int(requests_per_day[crossover_point]):,} req/day')
    ax.set_xlabel('Requests per Day')
    ax.set_xlim(100, 1000000)
    ax.set_xscale('log')
    ax.set_title('Cost Efficiency Zone\n(GPT-3.5 vs Self-Hosted 7B)')
    ax.legend()
    ax.set_yticks([])
    
    plt.tight_layout()
    plt.savefig('output_deployment_cost.png', dpi=150)
    plt.close()
    print("   ✅ Saved: output_deployment_cost.png")


def optimization_techniques():
    """Explain optimization techniques for deployment."""
    print("\n" + "="*60)
    print("OPTIMIZATION TECHNIQUES")
    print("="*60)
    
    techniques = """
    ┌─────────────────────────────────────────────────────────────────┐
    │              OPTIMIZATION TECHNIQUES                             │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  1. QUANTIZATION                                                 │
    │  ════════════════                                                │
    │  Reduce model precision to decrease memory and increase speed   │
    │                                                                  │
    │  Precision    Memory      Speed       Quality                    │
    │  FP32         100%        1x          Baseline                   │
    │  FP16         50%         1.5-2x      ~Same                      │
    │  INT8         25%         2-3x        Slight loss               │
    │  INT4         12.5%       3-4x        Noticeable loss           │
    │                                                                  │
    │  Tools: bitsandbytes, GPTQ, AWQ, GGUF                           │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  2. BATCHING                                                     │
    │  ═══════════                                                     │
    │  Process multiple requests together                              │
    │                                                                  │
    │  Static batching:  Wait for N requests, process together        │
    │  Continuous:       Add new requests as others complete          │
    │                                                                  │
    │  Benefit: Better GPU utilization, higher throughput             │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  3. KV-CACHE OPTIMIZATION                                        │
    │  ═════════════════════════                                       │
    │  Store computed key/value pairs to avoid recomputation          │
    │                                                                  │
    │  PagedAttention (vLLM):                                         │
    │  - Manage KV-cache like virtual memory                          │
    │  - Up to 24x better throughput                                  │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  4. SPECULATIVE DECODING                                         │
    │  ════════════════════════                                        │
    │  Use small model to propose, large model to verify              │
    │                                                                  │
    │  Draft (7B) proposes 5 tokens → Main (70B) verifies in parallel │
    │  Speedup: 2-3x when draft model is accurate                     │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  5. CACHING & PROMPT OPTIMIZATION                                │
    │  ═════════════════════════════════                               │
    │  - Cache embeddings for common prompts                          │
    │  - Minimize system prompt length                                 │
    │  - Use prompt compression techniques                             │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(techniques)


def serving_frameworks():
    """Compare serving frameworks."""
    print("\n" + "="*60)
    print("SERVING FRAMEWORKS")
    print("="*60)
    
    frameworks = """
    ┌─────────────────────────────────────────────────────────────────┐
    │              SERVING FRAMEWORKS COMPARISON                       │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                  │
    │  VLLM                                                            │
    │  ────                                                            │
    │  • PagedAttention for efficient memory                          │
    │  • Continuous batching                                           │
    │  • OpenAI-compatible API                                         │
    │  Best for: High-throughput production                            │
    │                                                                  │
    │  python -m vllm.entrypoints.openai.api_server \\                │
    │      --model meta-llama/Llama-2-7b-chat-hf                       │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  TEXT GENERATION INFERENCE (TGI)                                 │
    │  ────────────────────────────────                                │
    │  • HuggingFace native                                            │
    │  • Easy Docker deployment                                        │
    │  • Good documentation                                            │
    │  Best for: Quick setup, HF ecosystem                             │
    │                                                                  │
    │  docker run --gpus all \\                                        │
    │      ghcr.io/huggingface/text-generation-inference:latest \\    │
    │      --model-id meta-llama/Llama-2-7b-chat-hf                   │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  OLLAMA                                                          │
    │  ──────                                                          │
    │  • Simple CLI interface                                          │
    │  • Automatic model management                                    │
    │  • Great for development                                         │
    │  Best for: Local development, prototyping                        │
    │                                                                  │
    │  ollama run llama2                                               │
    │                                                                  │
    │  ─────────────────────────────────────────────────────────────  │
    │                                                                  │
    │  LLAMA.CPP                                                       │
    │  ─────────                                                       │
    │  • Pure C++ implementation                                       │
    │  • CPU-optimized (also GPU)                                      │
    │  • GGUF quantized models                                         │
    │  Best for: Edge deployment, CPU inference                        │
    │                                                                  │
    └─────────────────────────────────────────────────────────────────┘
    """
    print(frameworks)


def main():
    """Run all deployment demonstrations."""
    print("\n" + "🤖"*30)
    print("\n   LLM DEPLOYMENT DEMONSTRATION")
    print("   Practical Deployment Strategies")
    print("\n" + "🤖"*30)
    
    compare_deployment_options()
    visualize_cost_comparison()
    optimization_techniques()
    serving_frameworks()
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n📁 Generated files:")
    print("   - output_deployment_cost.png")
    print("\n💡 Key takeaways:")
    print("   1. API for low volume, self-hosted for high volume")
    print("   2. Quantization trades quality for speed/memory")
    print("   3. vLLM/TGI are best for production serving")
    print("   4. Hybrid approaches offer best of both worlds\n")


if __name__ == "__main__":
    main()


