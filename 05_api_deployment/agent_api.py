
import os
import sys
import asyncio
import logging
import time

from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from pydantic import BaseModel, Field, ConfigDict
from dotenv import load_dotenv

from langchain.mcp import MCPAdapter

from financial_api import app

load_dotenv()


# 1. Configure project module paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "04_mcp_multi_agent")
)


# 2. Import existing multi-agent components
from specialist_agents import build_agents
from supervisor_agent import build_supervisor_graph


# 3. Configure application settings
MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8000/mcp"
)

REQUEST_TIMEOUT = 120

app.title = "Azure Financial AI Agent API"
app.description = (
    "Financial calculations, regulatory RAG "
    "and multi-agent orchestration"
)


# 4. Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# 5. Define chat request model
class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    question: str = Field(
        min_length=1,
        max_length=10000,
        description="Financial question for the AI agent"
    )


# 6. Define specialist result model
class SpecialistResult(BaseModel):

    agent: str
    task: str
    answer: str


# 7. Define chat response model
class ChatResponse(BaseModel):

    request_id: str
    answer: str
    specialist_executions: int
    execution_time_seconds: float
    specialist_results: list[SpecialistResult]


# 8. Execute the financial multi-agent system
async def run_financial_agent(question: str):

    async with MCPAdapter(MCP_SERVER_URL) as adapter:

        # Discover available MCP tools
        tools = await adapter.list_tools()

        # Initialize specialist agents
        agents = build_agents(tools)

        # Build supervisor workflow
        graph = build_supervisor_graph(agents)

        # Initialize workflow state
        initial_state = {
            "question": question,
            "next_agent": "",
            "task": "",
            "results": [],
            "steps": 0,
            "final_answer": ""
        }

        # Execute supervisor workflow
        result = await graph.ainvoke(
            initial_state,
            config={"recursion_limit": 30}
        )

        return result


# 9. Define chat endpoint
@app.post(
    "/chat",
    response_model=ChatResponse
)
async def chat(request: ChatRequest):

    request_id = str(uuid4())

    start_time = time.perf_counter()

    logger.info(
        "Request started: %s",
        request_id
    )

    try:

        # Limit the total execution time
        async with asyncio.timeout(REQUEST_TIMEOUT):

            result = await run_financial_agent(
                request.question
            )

        elapsed_time = (
            time.perf_counter() - start_time
        )

        logger.info(
            "Request completed: %s | Duration: %.2fs",
            request_id,
            elapsed_time
        )

        return ChatResponse(
            request_id=request_id,
            answer=result["final_answer"],
            specialist_executions=result["steps"],
            execution_time_seconds=round(
                elapsed_time, 3
            ),
            specialist_results=result["results"]
        )

    except TimeoutError as exc:

        logger.warning(
            "Request timed out: %s",
            request_id
        )

        raise HTTPException(
            status_code=504,
            detail="Agent execution timed out."
        ) from exc

    except Exception as exc:

        logger.exception(
            "Request failed: %s",
            request_id
        )

        raise HTTPException(
            status_code=500,
            detail="Financial agent execution failed."
        ) from exc
