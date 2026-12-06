import os
import sys
import asyncio
import time

from pathlib import Path

from dotenv import load_dotenv
from langchain.mcp import MCPAdapter
from langchain_core.messages import HumanMessage

from fast_router import (
    build_fast_router,
    route_question,
)


# 1. Configure project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

sys.path.insert(
    0,
    str(PROJECT_ROOT / "04_mcp_multi_agent"),
)


# 2. Reuse existing agents
from specialist_agents import llm, build_agents
from supervisor_agent import build_supervisor_graph


MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8000/mcp",
)


# 3. Execute the original supervisor workflow
async def execute_supervisor(graph, question):

    initial_state = {
        "question": question,
        "next_agent": "",
        "task": "",
        "results": [],
        "steps": 0,
        "final_answer": "",
    }

    result = await graph.ainvoke(
        initial_state
    )

    return {
        "route": "supervisor",
        "answer": result["final_answer"],
        "specialist_executions": len(
            result["results"]
        ),
    }


# 4. Execute a specialist directly
async def execute_specialist(
    agents,
    route,
    question,
):

    agent = agents[route]

    result = await agent.ainvoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        },
        config={"recursion_limit": 30},
    )

    return {
        "route": route,
        "answer": result["messages"][-1].content,
        "specialist_executions": 1,
    }


# 5. Execute the optimized workflow
async def execute_optimized(
    agents,
    graph,
    router,
    question,
):

    routing_start = time.perf_counter()

    decision = await route_question(
        router,
        question,
    )

    routing_latency = (
        time.perf_counter() - routing_start
    )

    if decision.route == "supervisor":

        result = await execute_supervisor(
            graph,
            question,
        )

    else:

        result = await execute_specialist(
            agents,
            decision.route,
            question,
        )

    result["routing_reason"] = decision.reason

    result["routing_latency_seconds"] = (
        routing_latency
    )

    return result


# 6. Run the interactive application
async def main():

    async with MCPAdapter(
        MCP_SERVER_URL
    ) as adapter:

        tools = await adapter.list_tools()

        agents = build_agents(tools)

        graph = build_supervisor_graph(agents)

        router = build_fast_router(llm)

        print("Optimized Financial AI Agent")
        print("Type 'exit' to quit.\n")

        while True:

            question = input("You: ").strip()

            if question.lower() == "exit":
                break

            if not question:
                continue

            start = time.perf_counter()

            try:

                result = await execute_optimized(
                    agents,
                    graph,
                    router,
                    question,
                )

                elapsed = (
                    time.perf_counter() - start
                )

                print(
                    f"\nSelected route: "
                    f"{result['route']}"
                )

                print(
                    f"Routing reason: "
                    f"{result['routing_reason']}"
                )

                print(
                    f"Routing latency: "
                    f"{result['routing_latency_seconds']:.2f}s"
                )

                print(
                    f"Specialist executions: "
                    f"{result['specialist_executions']}"
                )

                print(f"\n{result['answer']}")

                print(
                    f"\nTotal latency: {elapsed:.2f}s\n"
                )

            except Exception as error:

                print(f"Execution failed: {error}")


if __name__ == "__main__":

    asyncio.run(main())