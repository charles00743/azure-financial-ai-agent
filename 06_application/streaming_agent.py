
import os
import sys
import time
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from langchain.mcp import MCPAdapter


# 1. Configure project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "04_mcp_multi_agent"),
)

load_dotenv(PROJECT_ROOT / ".env")

from specialist_agents import build_agents
from supervisor_agent import build_supervisor_graph


MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8000/mcp",
)


# 2. Stream real financial agent events
async def stream_financial_agent(question: str):

    request_id = str(uuid4())
    start_time = time.perf_counter()

    final_answer = ""
    specialist_results = []

    # 3. Emit the initial event
    yield {
        "type": "status",
        "content": "Connecting to financial MCP server...",
        "request_id": request_id,
    }

    # 4. Discover financial tools
    async with MCPAdapter(MCP_SERVER_URL) as adapter:

        tools = await adapter.list_tools()

        yield {
            "type": "status",
            "content": f"Discovered {len(tools)} financial tools.",
        }

        # 5. Build specialist agents and supervisor
        agents = build_agents(tools)

        graph = build_supervisor_graph(agents)

        initial_state = {
            "question": question,
            "next_agent": "",
            "task": "",
            "results": [],
            "steps": 0,
            "final_answer": "",
        }

        yield {
            "type": "status",
            "content": "Supervisor analyzing your request...",
        }

        # 6. Stream workflow updates and model messages
        async for part in graph.astream(
            initial_state,
            stream_mode=["updates", "messages"],
            version="v2",
        ):

            mode = part["type"]
            data = part["data"]

            # 7. Process graph state updates
            if mode == "updates":

                for node_name, update in data.items():

                    if not isinstance(update, dict):
                        continue

                    if "next_agent" in update:

                        next_agent = update["next_agent"]

                        if next_agent == "finish":

                            yield {
                                "type": "status",
                                "content": "Generating final answer...",
                            }

                        else:

                            yield {
                                "type": "agent_start",
                                "agent": next_agent,
                                "task": update.get("task", ""),
                            }

                    if "results" in update:

                        new_results = update["results"]

                        for item in new_results[
                            len(specialist_results):
                        ]:

                            yield {
                                "type": "agent_end",
                                "agent": item["agent"],
                                "task": item["task"],
                            }

                        specialist_results = new_results

                    if "final_answer" in update:

                        final_answer = update["final_answer"]

            # 8. Stream only the final answer tokens
            elif mode == "messages":

                message_chunk, metadata = data

                node_name = metadata.get(
                    "langgraph_node"
                )

                if node_name != "finish":
                    continue

                content = message_chunk.content

                if isinstance(content, str):

                    if content:

                        yield {
                            "type": "token",
                            "content": content,
                        }

                elif isinstance(content, list):

                    for block in content:

                        if (
                            isinstance(block, dict)
                            and block.get("type") == "text"
                        ):

                            yield {
                                "type": "token",
                                "content": block.get("text", ""),
                            }

    # 9. Return the authoritative final result
    yield {
        "type": "final",
        "answer": final_answer,
        "request_id": request_id,
        "specialist_executions": len(specialist_results),
        "execution_time_seconds": round(
            time.perf_counter() - start_time,
            3,
        ),
        "specialist_results": specialist_results,
    }

    yield {
        "type": "done",
    }
