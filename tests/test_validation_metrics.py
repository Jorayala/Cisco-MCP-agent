"""
Validation Tests for Cisco MCP Agent App

This module contains tests to validate the performance and accuracy of:
1. RAG System (document retrieval and answer quality)
2. Agent Tool Selection (correct tool for each query)
3. Forecasting Service (prediction quality)
4. Response Time (latency metrics)

These tests generate metrics for the technical presentation.
"""

import asyncio
import httpx
import time
import json
import logging
from typing import Dict, List, Any
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Configuration
BACKEND_URL = "http://localhost:8002"  # Docker maps 8002:8000
CTS_SERVICE_URL = "http://localhost:8004"

# ============================================================================
# TEST DATA
# ============================================================================

# RAG Test Cases: Query -> Expected topics in answer
RAG_TEST_CASES = [
    {
        "query": "What is a server profile in Intersight?",
        "expected_keywords": ["server", "profile", "configuration", "policy"],
        "category": "concept"
    },
    {
        "query": "How does authentication work in Intersight API?",
        "expected_keywords": ["api", "key", "signature", "authentication"],
        "category": "technical"
    },
    {
        "query": "What is an EPG in ACI?",
        "expected_keywords": ["endpoint", "group", "policy", "network"],
        "category": "concept"
    },
    {
        "query": "How to create a tenant in ACI?",
        "expected_keywords": ["tenant", "create", "api", "policy"],
        "category": "how-to"
    },
    {
        "query": "What is the MCP protocol?",
        "expected_keywords": ["model", "context", "protocol", "tool"],
        "category": "concept"
    }
]

# Tool Selection Test Cases: Query -> Expected tool
TOOL_SELECTION_TEST_CASES = [
    {
        "query": "How many servers are in Intersight?",
        "expected_tool": "get_intersight_servers",
        "category": "status"
    },
    {
        "query": "Show me the alarms",
        "expected_tool": "get_intersight_alarms",
        "category": "status"
    },
    {
        "query": "What is the ACI health score?",
        "expected_tool": "get_aci_health_score",
        "category": "status"
    },
    {
        "query": "Predict CPU for next 2 hours",
        "expected_tool": "forecast_resource_usage",
        "category": "prediction"
    },
    {
        "query": "Detect anomalies in memory",
        "expected_tool": "detect_anomaly_mcp",
        "category": "anomaly"
    },
    {
        "query": "List all tenants in ACI",
        "expected_tool": "get_aci_tenants",
        "category": "status"
    },
    {
        "query": "What contracts exist?",
        "expected_tool": "get_aci_contracts",
        "category": "status"
    },
    {
        "query": "How do I configure boot policies?",
        "expected_tool": "ask_rag",
        "category": "documentation"
    }
]

# Forecast Test Cases
FORECAST_TEST_CASES = [
    {
        "resource_type": "cpu",
        "horizon_hours": 2,
        "expected_trend": ["increasing", "decreasing", "stable"]
    },
    {
        "resource_type": "memory",
        "horizon_hours": 2,
        "expected_trend": ["increasing", "decreasing", "stable"]
    }
]


# ============================================================================
# TEST FUNCTIONS
# ============================================================================

async def test_rag_quality() -> Dict[str, Any]:
    """
    Test RAG system quality by checking keyword presence in answers.
    
    Returns:
        Dictionary with RAG evaluation metrics
    """
    logger.info("=" * 60)
    logger.info("🔍 Testing RAG System Quality")
    logger.info("=" * 60)
    
    results = {
        "total_tests": len(RAG_TEST_CASES),
        "passed": 0,
        "failed": 0,
        "details": [],
        "avg_response_time_ms": 0,
        "keyword_hit_rate": 0
    }
    
    total_keywords = 0
    matched_keywords = 0
    total_time = 0
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        for i, test_case in enumerate(RAG_TEST_CASES, 1):
            logger.info(f"\n📋 Test {i}/{len(RAG_TEST_CASES)}: {test_case['query'][:50]}...")
            
            start_time = time.time()
            
            try:
                # Call the agent with the RAG query
                response = await client.post(
                    f"{BACKEND_URL}/custom/ask",
                    json={
                        "question": test_case["query"],
                        "thread_id": f"test-rag-{i}-{int(time.time())}"
                    }
                )
                
                elapsed_ms = (time.time() - start_time) * 1000
                total_time += elapsed_ms
                
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "").lower()
                    
                    # Check for expected keywords
                    keywords_found = []
                    for keyword in test_case["expected_keywords"]:
                        if keyword.lower() in answer:
                            keywords_found.append(keyword)
                            matched_keywords += 1
                        total_keywords += 1
                    
                    # Calculate score for this test
                    score = len(keywords_found) / len(test_case["expected_keywords"])
                    passed = score >= 0.5  # At least 50% keywords found
                    
                    if passed:
                        results["passed"] += 1
                        logger.info(f"   ✅ PASSED (score: {score:.2f}, time: {elapsed_ms:.0f}ms)")
                    else:
                        results["failed"] += 1
                        logger.warning(f"   ❌ FAILED (score: {score:.2f})")
                    
                    results["details"].append({
                        "query": test_case["query"],
                        "category": test_case["category"],
                        "passed": passed,
                        "score": round(score, 2),
                        "keywords_found": keywords_found,
                        "keywords_expected": test_case["expected_keywords"],
                        "response_time_ms": round(elapsed_ms, 0),
                        "tools_used": data.get("tools_used", [])
                    })
                else:
                    results["failed"] += 1
                    logger.error(f"   ❌ HTTP Error: {response.status_code}")
                    
            except Exception as e:
                results["failed"] += 1
                logger.error(f"   ❌ Error: {str(e)}")
    
    # Calculate aggregate metrics
    results["avg_response_time_ms"] = round(total_time / len(RAG_TEST_CASES), 0)
    results["keyword_hit_rate"] = round(matched_keywords / total_keywords * 100, 1) if total_keywords > 0 else 0
    results["pass_rate"] = round(results["passed"] / results["total_tests"] * 100, 1)
    
    logger.info(f"\n📊 RAG Results: {results['passed']}/{results['total_tests']} passed ({results['pass_rate']}%)")
    logger.info(f"📊 Keyword Hit Rate: {results['keyword_hit_rate']}%")
    logger.info(f"📊 Avg Response Time: {results['avg_response_time_ms']}ms")
    
    return results


async def test_tool_selection() -> Dict[str, Any]:
    """
    Test that the agent selects the correct tool for each query type.
    
    Returns:
        Dictionary with tool selection accuracy metrics
    """
    logger.info("\n" + "=" * 60)
    logger.info("🔧 Testing Tool Selection Accuracy")
    logger.info("=" * 60)
    
    results = {
        "total_tests": len(TOOL_SELECTION_TEST_CASES),
        "correct_selections": 0,
        "incorrect_selections": 0,
        "details": [],
        "accuracy_by_category": {}
    }
    
    category_stats = {}
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        for i, test_case in enumerate(TOOL_SELECTION_TEST_CASES, 1):
            logger.info(f"\n📋 Test {i}/{len(TOOL_SELECTION_TEST_CASES)}: {test_case['query'][:50]}...")
            
            start_time = time.time()
            
            try:
                response = await client.post(
                    f"{BACKEND_URL}/custom/ask",
                    json={
                        "question": test_case["query"],
                        "thread_id": f"test-tool-{i}-{int(time.time())}"
                    }
                )
                
                elapsed_ms = (time.time() - start_time) * 1000
                
                if response.status_code == 200:
                    data = response.json()
                    tools_used = data.get("tools_used", [])
                    
                    # Check if expected tool was used
                    correct = test_case["expected_tool"] in tools_used
                    
                    # Update category stats
                    category = test_case["category"]
                    if category not in category_stats:
                        category_stats[category] = {"correct": 0, "total": 0}
                    category_stats[category]["total"] += 1
                    
                    if correct:
                        results["correct_selections"] += 1
                        category_stats[category]["correct"] += 1
                        logger.info(f"   ✅ CORRECT: Used {test_case['expected_tool']}")
                    else:
                        results["incorrect_selections"] += 1
                        logger.warning(f"   ❌ INCORRECT: Expected {test_case['expected_tool']}, got {tools_used}")
                    
                    results["details"].append({
                        "query": test_case["query"],
                        "category": category,
                        "expected_tool": test_case["expected_tool"],
                        "tools_used": tools_used,
                        "correct": correct,
                        "response_time_ms": round(elapsed_ms, 0)
                    })
                else:
                    results["incorrect_selections"] += 1
                    logger.error(f"   ❌ HTTP Error: {response.status_code}")
                    
            except Exception as e:
                results["incorrect_selections"] += 1
                logger.error(f"   ❌ Error: {str(e)}")
    
    # Calculate accuracy by category
    for category, stats in category_stats.items():
        results["accuracy_by_category"][category] = round(
            stats["correct"] / stats["total"] * 100, 1
        ) if stats["total"] > 0 else 0
    
    results["overall_accuracy"] = round(
        results["correct_selections"] / results["total_tests"] * 100, 1
    )
    
    logger.info(f"\n📊 Tool Selection Results: {results['correct_selections']}/{results['total_tests']} correct ({results['overall_accuracy']}%)")
    logger.info(f"📊 Accuracy by Category: {results['accuracy_by_category']}")
    
    return results


async def test_forecast_service() -> Dict[str, Any]:
    """
    Test the CTS forecasting service directly.
    
    Returns:
        Dictionary with forecasting service metrics
    """
    logger.info("\n" + "=" * 60)
    logger.info("🔮 Testing Forecast Service")
    logger.info("=" * 60)
    
    results = {
        "service_available": False,
        "tests_run": 0,
        "tests_passed": 0,
        "details": [],
        "avg_inference_time_ms": 0
    }
    
    total_time = 0
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # First check if service is available
        try:
            health_response = await client.get(f"{CTS_SERVICE_URL}/health")
            if health_response.status_code == 200:
                results["service_available"] = True
                logger.info("✅ CTS Service is available")
            else:
                logger.warning("⚠️ CTS Service health check failed")
                return results
        except Exception as e:
            logger.error(f"❌ Cannot connect to CTS Service: {e}")
            return results
        
        # Generate test data
        import random
        test_history = [60 + random.uniform(-5, 5) for _ in range(288)]  # 24h at 5min
        
        for i, test_case in enumerate(FORECAST_TEST_CASES, 1):
            logger.info(f"\n📋 Forecast Test {i}/{len(FORECAST_TEST_CASES)}: {test_case['resource_type']}")
            
            results["tests_run"] += 1
            start_time = time.time()
            
            try:
                response = await client.post(
                    f"{CTS_SERVICE_URL}/forecast",
                    json={
                        "history": test_history,
                        "horizon": test_case["horizon_hours"] * 12,  # 5min intervals
                        "frequency": "5min"
                    }
                )
                
                elapsed_ms = (time.time() - start_time) * 1000
                total_time += elapsed_ms
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Validate response structure
                    has_mean = "mean" in data and len(data["mean"]) > 0
                    has_quantiles = "quantiles" in data
                    
                    if has_mean and has_quantiles:
                        results["tests_passed"] += 1
                        logger.info(f"   ✅ PASSED: Generated {len(data['mean'])} predictions in {elapsed_ms:.0f}ms")
                    else:
                        logger.warning(f"   ⚠️ PARTIAL: Missing fields in response")
                    
                    results["details"].append({
                        "resource_type": test_case["resource_type"],
                        "horizon_hours": test_case["horizon_hours"],
                        "predictions_generated": len(data.get("mean", [])),
                        "has_quantiles": has_quantiles,
                        "inference_time_ms": round(elapsed_ms, 0),
                        "model_version": data.get("model_version", "unknown")
                    })
                else:
                    logger.error(f"   ❌ HTTP Error: {response.status_code}")
                    
            except Exception as e:
                logger.error(f"   ❌ Error: {str(e)}")
    
    if results["tests_run"] > 0:
        results["avg_inference_time_ms"] = round(total_time / results["tests_run"], 0)
        results["pass_rate"] = round(results["tests_passed"] / results["tests_run"] * 100, 1)
    
    logger.info(f"\n📊 Forecast Results: {results['tests_passed']}/{results['tests_run']} passed")
    logger.info(f"📊 Avg Inference Time: {results['avg_inference_time_ms']}ms")
    
    return results


async def test_response_times() -> Dict[str, Any]:
    """
    Measure end-to-end response times for different query types.
    
    Returns:
        Dictionary with latency metrics
    """
    logger.info("\n" + "=" * 60)
    logger.info("⏱️  Testing Response Times")
    logger.info("=" * 60)
    
    test_queries = [
        {"query": "How many servers?", "type": "simple_status"},
        {"query": "Predict CPU for 2 hours", "type": "forecast"},
        {"query": "What is an EPG?", "type": "rag"},
        {"query": "Show system summary", "type": "complex_status"}
    ]
    
    results = {
        "tests_run": len(test_queries),
        "latencies": {},
        "avg_latency_ms": 0,
        "p50_latency_ms": 0,
        "p95_latency_ms": 0,
        "details": []
    }
    
    all_latencies = []
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        for i, test in enumerate(test_queries, 1):
            logger.info(f"\n📋 Latency Test {i}/{len(test_queries)}: {test['type']}")
            
            start_time = time.time()
            
            try:
                response = await client.post(
                    f"{BACKEND_URL}/custom/ask",
                    json={
                        "question": test["query"],
                        "thread_id": f"test-latency-{i}-{int(time.time())}"
                    }
                )
                
                elapsed_ms = (time.time() - start_time) * 1000
                all_latencies.append(elapsed_ms)
                
                results["latencies"][test["type"]] = round(elapsed_ms, 0)
                
                if response.status_code == 200:
                    logger.info(f"   ✅ Completed in {elapsed_ms:.0f}ms")
                else:
                    logger.warning(f"   ⚠️ HTTP {response.status_code} in {elapsed_ms:.0f}ms")
                
                results["details"].append({
                    "query_type": test["type"],
                    "query": test["query"],
                    "latency_ms": round(elapsed_ms, 0),
                    "status_code": response.status_code
                })
                
            except Exception as e:
                logger.error(f"   ❌ Error: {str(e)}")
    
    if all_latencies:
        sorted_latencies = sorted(all_latencies)
        results["avg_latency_ms"] = round(sum(all_latencies) / len(all_latencies), 0)
        results["min_latency_ms"] = round(min(all_latencies), 0)
        results["max_latency_ms"] = round(max(all_latencies), 0)
        results["p50_latency_ms"] = round(sorted_latencies[len(sorted_latencies) // 2], 0)
        results["p95_latency_ms"] = round(sorted_latencies[int(len(sorted_latencies) * 0.95)], 0)
    
    logger.info(f"\n📊 Latency Results:")
    logger.info(f"   Avg: {results['avg_latency_ms']}ms")
    logger.info(f"   P50: {results['p50_latency_ms']}ms")
    logger.info(f"   P95: {results['p95_latency_ms']}ms")
    
    return results


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

async def run_all_tests() -> Dict[str, Any]:
    """
    Run all validation tests and generate comprehensive report.
    """
    logger.info("\n" + "=" * 80)
    logger.info("🚀 CISCO MCP AGENT APP - VALIDATION TEST SUITE")
    logger.info("=" * 80)
    logger.info(f"📅 Test Run: {datetime.now().isoformat()}")
    logger.info(f"🔗 Backend URL: {BACKEND_URL}")
    logger.info(f"🔗 CTS Service URL: {CTS_SERVICE_URL}")
    logger.info("=" * 80)
    
    all_results = {
        "timestamp": datetime.now().isoformat(),
        "backend_url": BACKEND_URL,
        "cts_service_url": CTS_SERVICE_URL,
        "tests": {}
    }
    
    # Run all test suites
    try:
        all_results["tests"]["rag_quality"] = await test_rag_quality()
    except Exception as e:
        logger.error(f"RAG tests failed: {e}")
        all_results["tests"]["rag_quality"] = {"error": str(e)}
    
    try:
        all_results["tests"]["tool_selection"] = await test_tool_selection()
    except Exception as e:
        logger.error(f"Tool selection tests failed: {e}")
        all_results["tests"]["tool_selection"] = {"error": str(e)}
    
    try:
        all_results["tests"]["forecast_service"] = await test_forecast_service()
    except Exception as e:
        logger.error(f"Forecast tests failed: {e}")
        all_results["tests"]["forecast_service"] = {"error": str(e)}
    
    try:
        all_results["tests"]["response_times"] = await test_response_times()
    except Exception as e:
        logger.error(f"Response time tests failed: {e}")
        all_results["tests"]["response_times"] = {"error": str(e)}
    
    # Generate summary
    logger.info("\n" + "=" * 80)
    logger.info("📊 FINAL SUMMARY")
    logger.info("=" * 80)
    
    summary = {
        "rag_pass_rate": all_results["tests"].get("rag_quality", {}).get("pass_rate", "N/A"),
        "rag_keyword_hit_rate": all_results["tests"].get("rag_quality", {}).get("keyword_hit_rate", "N/A"),
        "tool_selection_accuracy": all_results["tests"].get("tool_selection", {}).get("overall_accuracy", "N/A"),
        "forecast_pass_rate": all_results["tests"].get("forecast_service", {}).get("pass_rate", "N/A"),
        "avg_response_time_ms": all_results["tests"].get("response_times", {}).get("avg_latency_ms", "N/A")
    }
    
    all_results["summary"] = summary
    
    logger.info(f"📈 RAG Pass Rate: {summary['rag_pass_rate']}%")
    logger.info(f"📈 RAG Keyword Hit Rate: {summary['rag_keyword_hit_rate']}%")
    logger.info(f"📈 Tool Selection Accuracy: {summary['tool_selection_accuracy']}%")
    logger.info(f"📈 Forecast Service Pass Rate: {summary['forecast_pass_rate']}%")
    logger.info(f"📈 Avg Response Time: {summary['avg_response_time_ms']}ms")
    
    # Save results to file
    output_file = f"validation_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    logger.info(f"\n💾 Results saved to: {output_file}")
    logger.info("=" * 80)
    
    return all_results


if __name__ == "__main__":
    # Run all tests
    results = asyncio.run(run_all_tests())
    
    # Print summary for presentation
    print("\n" + "=" * 60)
    print("📊 METRICS FOR PRESENTATION")
    print("=" * 60)
    
    summary = results.get("summary", {})
    print(f"""
╔══════════════════════════════════════════════════════════╗
║  CISCO MCP AGENT APP - VALIDATION RESULTS                ║
╠══════════════════════════════════════════════════════════╣
║  RAG System                                              ║
║    • Pass Rate: {str(summary.get('rag_pass_rate', 'N/A')).rjust(6)}%                             ║
║    • Keyword Hit Rate: {str(summary.get('rag_keyword_hit_rate', 'N/A')).rjust(6)}%                    ║
╠══════════════════════════════════════════════════════════╣
║  Agent Tool Selection                                    ║
║    • Accuracy: {str(summary.get('tool_selection_accuracy', 'N/A')).rjust(6)}%                              ║
╠══════════════════════════════════════════════════════════╣
║  Forecasting Service                                     ║
║    • Pass Rate: {str(summary.get('forecast_pass_rate', 'N/A')).rjust(6)}%                             ║
╠══════════════════════════════════════════════════════════╣
║  Performance                                             ║
║    • Avg Response Time: {str(summary.get('avg_response_time_ms', 'N/A')).rjust(6)} ms                  ║
╚══════════════════════════════════════════════════════════╝
    """)

