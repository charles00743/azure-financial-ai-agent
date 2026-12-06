import json
import asyncio
import time

from pathlib import Path
from statistics import mean

from langchain.mcp import MCPAdapter
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
)

from token_tracker import TokenTracker

from fast_router import ROUTER_PROMPT

from optimized_agent import (
    MCP_SERVER_URL,
    llm,
    build_agents,
    build_supervisor_graph,
    build_fast_router,
)

from benchmark_latency import TEST_CASES


# 1. Configure benchmark parameters
BASE_DIR = Path(__file__).resolve().parent

RESULT_PATH = (
    BASE_DIR
    / "results"
    / "cost_benchmark.json"
)

REPEATS = 1


# 2. Execute the supervisor with token tracking
async def run_supervisor(
    graph,
    question,
    config,
):

    initial_state = {
        "question": question,
        "next_agent": "",
        "task": "",
        "results": [],
        "steps": 0,
        "final_answer": "",
    }

    result = await graph.ainvoke(
        initial_state,
        config=config,
    )

    return {
        "route": "supervisor",
        "answer": result["final_answer"],
        "specialist_executions": len(
            result["results"]
        ),
    }


# 3. Execute the optimized agent
async def run_optimized(
    agents,
    graph,
    router,
    question,
    config,
):

    decision = await router.ainvoke(
        [
            SystemMessage(
                content=ROUTER_PROMPT
            ),
            HumanMessage(
                content=question
            ),
        ],
        config=config,
    )

    if decision.route == "supervisor":

        return await run_supervisor(
            graph,
            question,
            config,
        )

    agent = agents[decision.route]

    result = await agent.ainvoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        },
        config=config,
    )

    return {
        "route": decision.route,
        "answer": result["messages"][-1].content,
        "specialist_executions": 1,
    }


# 4. Measure a single agent request
async def measure_request(
    mode,
    agents,
    graph,
    router,
    test_case,
    repeat,
):

    tracker = TokenTracker()

    config = {
        "callbacks": [tracker],
        "recursion_limit": 50,
    }

    question = test_case["question"]

    start = time.perf_counter()

    if mode == "baseline":

        result = await run_supervisor(
            graph,
            question,
            config,
        )

    else:

        result = await run_optimized(
            agents,
            graph,
            router,
            question,
            config,
        )

    latency = time.perf_counter() - start

    usage = tracker.summary()

    record = {
        "id": test_case["id"],
        "repeat": repeat,
        "mode": mode,
        "question": question,
        "route": result["route"],
        "answer": result["answer"],
        "expected_answer": (
            test_case["expected_answer"]
        ),
        "latency_seconds": latency,
        "specialist_executions": (
            result["specialist_executions"]
        ),
        **usage,
        "model_call_records": tracker.records,
    }

    print(
        f"  {mode:10s} | "
        f"Calls: {usage['llm_calls']} | "
        f"Tokens: {usage['total_tokens']} | "
        f"Cost: ${usage['estimated_cost_usd']:.6f} | "
        f"Latency: {latency:.2f}s"
    )

    if not usage["usage_complete"]:

        print(
            "  WARNING: Token usage may be incomplete."
        )

    return record


# 5. Aggregate results
def summarize(results):

    summary = {}

    for mode in ["baseline", "optimized"]:

        selected = [
            item
            for item in results
            if item["mode"] == mode
        ]

        summary[mode] = {
            "requests": len(selected),
            "mean_llm_calls": mean(
                item["llm_calls"]
                for item in selected
            ),
            "mean_input_tokens": mean(
                item["input_tokens"]
                for item in selected
            ),
            "mean_output_tokens": mean(
                item["output_tokens"]
                for item in selected
            ),
            "mean_total_tokens": mean(
                item["total_tokens"]
                for item in selected
            ),
            "mean_cost_usd": mean(
                item["estimated_cost_usd"]
                for item in selected
            ),
            "total_cost_usd": sum(
                item["estimated_cost_usd"]
                for item in selected
            ),
            "mean_latency_seconds": mean(
                item["latency_seconds"]
                for item in selected
            ),
            "incomplete_usage_requests": sum(
                not item["usage_complete"]
                for item in selected
            ),
        }

    baseline = summary["baseline"]

    optimized = summary["optimized"]

    complete = all(
        item["usage_complete"]
        for item in results
    )

    summary["comparison"] = {
        "usage_complete": complete,
    }

    if complete:

        baseline_tokens = baseline[
            "mean_total_tokens"
        ]

        baseline_cost = baseline[
            "mean_cost_usd"
        ]

        if baseline_tokens > 0:

            summary["comparison"][
                "token_reduction_percent"
            ] = (
                1
                - optimized["mean_total_tokens"]
                / baseline_tokens
            ) * 100

        if baseline_cost > 0:

            summary["comparison"][
                "cost_reduction_percent"
            ] = (
                1
                - optimized["mean_cost_usd"]
                / baseline_cost
            ) * 100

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

                modes = (
                    ["baseline", "optimized"]
                    if repeat % 2 == 1
                    else ["optimized", "baseline"]
                )

                for mode in modes:

                    result = await measure_request(
                        mode,
                        agents,
                        graph,
                        router,
                        test_case,
                        repeat,
                    )

                    results.append(result)

    summary = summarize(results)

    print("\n--- Cost Benchmark Summary ---")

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