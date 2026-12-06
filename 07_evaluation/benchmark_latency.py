import json
import asyncio
import time
import math

from pathlib import Path
from statistics import mean, median

from langchain.mcp import MCPAdapter

from optimized_agent import (
    MCP_SERVER_URL,
    llm,
    build_agents,
    build_supervisor_graph,
    build_fast_router,
    execute_supervisor,
    execute_optimized,
)


# 1. Configure benchmark parameters
BASE_DIR = Path(__file__).resolve().parent

RESULT_PATH = (
    BASE_DIR / "results" / "latency_benchmark.json"
)

REPEATS = 2


# 2. Define benchmark questions
TEST_CASES = [
    {
        "id": "latency_001",
        "question": (
            "Calculate 99% one-day VaR for a EUR "
            "1 million portfolio with 2% daily volatility."
        ),
        "expected_route": "risk",
        "expected_answer": 46526.96,
    },
    {
        "id": "latency_002",
        "question": (
            "Calculate 99% one-day Expected Shortfall "
            "for a EUR 1 million portfolio "
            "with 2% daily volatility."
        ),
        "expected_route": "risk",
        "expected_answer": 53304.28,
    },
    {
        "id": "latency_003",
        "question": (
            "Calculate a European call price "
            "with S=100, K=100, T=1, "
            "r=0.05 and sigma=0.2."
        ),
        "expected_route": "pricing",
        "expected_answer": 10.4506,
    },
    {
        "id": "latency_004",
        "question": (
            "What is the Expected Shortfall confidence "
            "level under the Basel internal models approach?"
        ),
        "expected_route": "regulatory",
        "expected_answer": 97.5,
    },
    {
        "id": "latency_005",
        "question": (
            "Retrieve the Basel ES confidence level, "
            "then calculate one-day ES for a EUR "
            "1 million portfolio with 2% daily volatility."
        ),
        "expected_route": "supervisor",
        "expected_answer": 46756.06,
    },
]


# 3. Measure execution latency
async def measure_execution(
    mode,
    agents,
    graph,
    router,
    test_case,
    repeat,
):

    start = time.perf_counter()

    if mode == "baseline":

        result = await execute_supervisor(
            graph,
            test_case["question"],
        )

    else:

        result = await execute_optimized(
            agents,
            graph,
            router,
            test_case["question"],
        )

    latency = time.perf_counter() - start

    record = {
        "id": test_case["id"],
        "repeat": repeat,
        "mode": mode,
        "question": test_case["question"],
        "expected_answer": test_case["expected_answer"],
        "expected_route": test_case["expected_route"],
        "actual_route": result["route"],
        "answer": result["answer"],
        "latency_seconds": latency,
        "specialist_executions": (
            result["specialist_executions"]
        ),
        "routing_latency_seconds": result.get(
            "routing_latency_seconds",
            0.0,
        ),
    }

    print(
        f"  {mode:10s} | "
        f"Route: {result['route']:12s} | "
        f"Latency: {latency:.2f}s | "
        f"Specialists: "
        f"{result['specialist_executions']}"
    )

    return record


# 4. Calculate the nearest-rank percentile
def percentile(values, p):

    ordered = sorted(values)

    index = math.ceil(
        p * len(ordered)
    ) - 1

    return ordered[max(0, index)]


# 5. Aggregate benchmark results
def summarize(results):

    summary = {}

    for mode in ["baseline", "optimized"]:

        selected = [
            item
            for item in results
            if item["mode"] == mode
        ]

        latencies = [
            item["latency_seconds"]
            for item in selected
        ]

        summary[mode] = {
            "requests": len(selected),
            "mean_latency": mean(latencies),
            "p50_latency": median(latencies),
            "p95_latency": percentile(
                latencies, 0.95
            ),
            "min_latency": min(latencies),
            "max_latency": max(latencies),
            "mean_specialist_executions": mean(
                item["specialist_executions"]
                for item in selected
            ),
        }

    baseline_mean = summary[
        "baseline"
    ]["mean_latency"]

    optimized_mean = summary[
        "optimized"
    ]["mean_latency"]

    summary["comparison"] = {
        "speedup": (
            baseline_mean / optimized_mean
        ),
        "latency_reduction_percent": (
            (baseline_mean - optimized_mean)
            / baseline_mean
            * 100
        ),
    }

    optimized_results = [
        item
        for item in results
        if item["mode"] == "optimized"
    ]

    summary["comparison"]["routing_accuracy"] = mean(
        item["actual_route"] == item["expected_route"]
        for item in optimized_results
    )

    return summary


# 6. Run the benchmark
async def main():

    results = []

    async with MCPAdapter(
        MCP_SERVER_URL
    ) as adapter:

        tools = await adapter.list_tools()

        agents = build_agents(tools)

        graph = build_supervisor_graph(agents)

        router = build_fast_router(llm)

        for repeat in range(1, REPEATS + 1):

            for test_case in TEST_CASES:

                print(
                    f"\n[{test_case['id']}] "
                    f"Repeat {repeat}"
                )

                # Alternate execution order
                modes = (
                    ["baseline", "optimized"]
                    if repeat % 2 == 1
                    else ["optimized", "baseline"]
                )

                for mode in modes:

                    result = await measure_execution(
                        mode,
                        agents,
                        graph,
                        router,
                        test_case,
                        repeat,
                    )

                    results.append(result)

    summary = summarize(results)

    print("\n--- Latency Benchmark Summary ---")

    print(
        json.dumps(
            summary,
            indent=4,
        )
    )

    RESULT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with RESULT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            {
                "summary": summary,
                "results": results,
            },
            file,
            indent=4,
        )

    print(f"\nResults saved to: {RESULT_PATH}")


if __name__ == "__main__":

    asyncio.run(main())